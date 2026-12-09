# So sánh tính năng "Thu hồi" (Phê duyệt lại): Doji và `v3.0.1`

> Quy ước: **Doji** = nhánh `deploy/doji` (`ngo-backend`, `ngo-frontend`; các báo cáo cũ gọi là v3/v35). **`v3.0.1`** = tag `v3.0.1` của 7 repo trong `D:/temp7/v4` (các báo cáo cũ gọi là v4).
> Nguồn: đọc code trực tiếp. **Chưa chạy thử**, chưa có người duyệt.

## 1. Cùng một việc

Người đã duyệt một bước tự mở lại task của mình (về `IN_PROGRESS`), đồng thời xóa mềm các task ở bước sau. Nút hiển thị là "Phê duyệt lại" ở cả hai bên.

## 2. Bảng so sánh

| # | Hạng mục | Doji | `v3.0.1` | Ghi chú |
|---|---|---|---|---|
| 1 | Route | `POST /workflow-actions/recall-workflow` | `POST /workflow-actions/revoke-workflow` | Payload và Joi giống hệt (`workflowTaskIdOfUser`, `stepDeactive`, `comment`). FE cũ gọi BE mới là 404 |
| 2 | Service BE | `WorkflowRecallService.recallWorkflow` | `WorkflowRevokeService.revokeWorkflow` | Cấu trúc gần như trùng |
| 3 | Mảng action của task | Ghi đè, chỉ còn đúng 1 action `RECALL_TASK` | Đặt `REVOKE_TASK` lên đầu, giữ các action cũ khác (lọc bỏ `REVOKE_TASK` cũ) | `v3.0.1` không mất lịch sử action |
| 4 | `completedDate` | Xóa về `null` | Không xóa (chỉ xóa `completedBy`) | Task mở lại vẫn mang ngày hoàn thành cũ |
| 5 | Cập nhật người đang xử lý | Không | Có: `updateUserHandle` | |
| 6 | Đẩy realtime | Không (thông báo riêng, xem mục 4) | Có: `sendMessageWebsoket` | |
| 7 | Enum action | `WorkflowActionType.RECALL_TASK` (`recall-task`) | `REVOKE_TASK` (`revoke-task`); `RECALL_TASK` vẫn còn trong enum | Dữ liệu cũ trong DB vẫn là `recall-task` |
| 8 | Log hoạt động | `RFAActivityLogType.RECALL_TASK` | `TASK_REVOKE` | Log cũ không khớp giá trị mới |
| 9 | Mẫu mail | `EmailTemplate.TASK_RECALL` | `TASK_REVOKE` | Mẫu trong DB Doji phải đổi hoặc clone |
| 10 | Action thông báo | `NotifAction.HAS_RECALL_TASK` | `HAS_REVOKE_TASK` | Thông báo cũ có thể hiện thiếu chữ |
| 11 | Cờ bật nút (FE) | AppSetting `RFA_SHOW_RECALL_BUTTON` | Không dùng; thay bằng quyền bước `runningRevokeCurrentTaskMode` | Mặc định quyền này trả `false`: chưa cấu hình thì không ai thấy nút |
| 12 | Nơi tính điều kiện hiện nút | `ActionBar.tsx` (`showRecallButton`, dòng ~1196) | `RFARevokeModal.checkShowRevokeButton`, `ActionBar` gọi qua `ref` | |
| 13 | Chặn khi có task hỗ trợ | Chặn nếu có support task **chưa xóa** (`!deleted`, kể cả đã hoàn thành) có `parentId` thuộc task của vòng hiện tại từ bước hiện tại trở đi (`ActionBar.tsx:1225-1237`) | Chặn nếu **trong cả workflow** có support task `REQUEST_TO_SUPPORT` và `DRAFT` (không lọc vòng, không lọc `deleted`); hoặc support task `DRAFT` thuộc bước hiện tại | Doji chặn cả support đã xong; `v3.0.1` chỉ chặn support đang mở nhưng phạm vi rộng hơn (cả workflow) |
| 14 | Chặn khi có `pingpongTasks` | **Có** (`ActionBar.tsx:1225-1236`, Bug 96943/97649) | Không thấy trong `ActionBar` và `RFARevokeModal` | **Mất bản sửa lỗi của Doji** |
| 15 | Hiện lý do thu hồi trên task đang xử lý | **Có** (`99.WorkflowStage.tsx:998`, Bug 97311) | Không | Xem mục 3 |
| 16 | Thu hồi trên mobile | Có (`00.RFAMobileDetail.tsx:1523`, `03.ButtonAction.tsx`) | Không thấy ở frontend-rfa/core | |
| 17 | Reload sau khi thu hồi | `TODO`, `MY_REQUEST` | thêm `TODO_REQUEST` | |
| 18 | Báo lỗi "tờ trình đã được xử lý" | `message.error` của antd | `messageCtx.message(...)` | Đổi khóa dịch |

## 2b. Logic chọn "task được thu hồi" và "task bị đóng" (so từng nhánh)

Doji: `ActionBar.showRecallButton` (hiện nút) và `RFARecallModal.checkShowRevokeButton` (kiểm lại lúc bấm). `v3.0.1`: `RFARevokeModal.checkShowRevokeButton` dùng cho cả hai việc.

| Tình huống | Doji | `v3.0.1` | Khác? |
|---|---|---|---|
| Đang có bước active, mọi task của bước đó chưa ai duyệt (`DRAFT`/`IN_PROGRESS`, outcome `DRAFT`) | Thu hồi task đã duyệt của user ở bước trước; đóng **mọi** task của bước hiện tại | Giống | Không |
| Đang có bước active, đã có người duyệt trong bước (duyệt song song) | Thu hồi task đã duyệt của user trong bước hiện tại; không đóng task nào | Giống | Không |
| Không còn bước active, mọi task bước cuối đã duyệt | Thu hồi task đã duyệt của user ở bước cuối | Giống | Không |
| Không còn bước active, bước cuối chưa ai duyệt | Thu hồi ở bước trước; đóng task bước cuối có `status` khác `DRAFT` | Giống | Không |
| Task hỗ trợ **đã hoàn thành** (chưa xóa), thuộc bước hiện tại trở đi, vòng hiện tại | **Chặn** (nút ẩn) | **Không chặn** (nút hiện) | Khác: Doji chặn cả hỗ trợ đã xong, `v3.0.1` chỉ chặn hỗ trợ đang mở |
| Task hỗ trợ **đang mở** (`REQUEST_TO_SUPPORT`, `DRAFT`) thuộc bước hiện tại | **Chặn** | **Chặn** | Giống |
| Task hỗ trợ **đang mở** nhưng thuộc bước trước, hoặc vòng cũ | **Không chặn** | **Chặn** (quét cả workflow, không lọc vòng và bước) | Khác: `v3.0.1` chặn rộng hơn |
| Có task yêu cầu bổ sung (`pingpongTasks`, `REQUEST_TO_UPDATE`) chưa xóa, thuộc bước hiện tại trở đi, vòng hiện tại | **Chặn** (nút ẩn), nhưng hộp thoại và server không kiểm lại | **Không chặn** (nút hiện) | Khác: `v3.0.1` cho thu hồi dù đang có yêu cầu bổ sung |
| Người đã duyệt, cờ/quyền chưa cấu hình | Thấy nút nếu cờ `RFA_SHOW_RECALL_BUTTON` bật, không cần quyền từng bước | **Không thấy nút** nếu không có `runningRevokeCurrentTaskMode = HAS_PERMISSION` ở task nào của bước liên quan | Khác: Doji quyết định bằng cờ toàn cục, `v3.0.1` bằng quyền từng bước. Mặc định quyền là `false` nên chưa cấu hình thì ẩn nút với mọi người |
| Người đã duyệt, quyền đã gán, cờ `RFA_SHOW_RECALL_BUTTON` tắt | **Không thấy nút** | Thấy nút (cờ không còn được đọc) | Khác: cờ cũ mất tác dụng ở `v3.0.1` |

Kết luận: phần chọn task nào được thu hồi và task nào bị đóng **giống hệt**. Khác nhau chỉ ở điều kiện chặn (support, pingpong) và điều kiện hiện nút (cờ hay quyền).

Cả hai bên đều **không kiểm ở BE** việc có support hay pingpong; điều kiện chặn chỉ nằm ở FE. BE chỉ kiểm người gọi là người duyệt (`checkApprover`) và trạng thái các task sẽ bị đóng.

## 3. Điểm cần lưu ý khi lên `v3.0.1`

1. **Thứ tự action đã đổi.** Doji lấy `last(task.action)` để thấy `RECALL_TASK` (mảng chỉ có 1 phần tử). `v3.0.1` đặt `REVOKE_TASK` ở **đầu** mảng. Nếu port Bug 97311 nguyên văn (`last(...)`), nó sẽ không bắt được `REVOKE_TASK`; phải dùng `first(...)` hoặc `find(...)`, và kiểm kiểu `REVOKE_TASK` thay vì `RECALL_TASK`.
2. **Mất kiểm `pingpongTasks`.** Cần port vào `RFARevokeModal.checkShowRevokeButton`.
3. **Nút phụ thuộc cấu hình quyền.** Doji phải gán quyền `runningRevokeCurrentTaskMode` cho từng bước trong workflow config, nếu không nút không hiện.
4. **Dữ liệu cũ** (xem mục 5).
5. **Lỗi sẵn có ở cả hai bên:** toàn hàm thu hồi bọc trong `try/catch` chỉ ghi log. Lỗi 403 hay "task đã đổi" vẫn trả 200 cho FE.

## 4. Thông báo và email đi kèm

- `sendMailRecallTask` có ở cả hai bên; chỉ khác mẫu (`TASK_RECALL` và `TASK_REVOKE`).
- `NotifAction.HAS_RECALL_TASK` có ở Doji; `v3.0.1` có `HAS_REVOKE_TASK` (khóa dịch `notification-rfa-revoke-request`).

## 5. Việc dữ liệu và cấu hình

| Việc | Lý do |
|---|---|
| Đổi `emailtemplates.code` hoặc clone mẫu `TASK_RECALL` thành `TASK_REVOKE` | Nếu thiếu, mail thu hồi không gửi hoặc sai |
| `updateMany` `notifies.notifAction`: `HAS_RECALL_TASK` thành `HAS_REVOKE_TASK` (tùy chọn) | Thông báo cũ hiện thiếu chữ; sẽ tự hết hạn theo số ngày lưu |
| Log `RECALL_TASK` cũ | Không khớp enum/filter mới; migrate hoặc chấp nhận hiển thị thiếu |
| Gán quyền `runningRevokeCurrentTaskMode` ở workflow config | Nếu không, nút ẩn với mọi người |
| Kiểm khóa dịch `notification-rfa-revoke-request` | Thông báo mới cần tiêu đề |

## 6. Đề xuất

- **Chiến lược:** lấy `v3.0.1` làm nền (NEN) và **port thêm** hai bản sửa lỗi của Doji: chặn `pingpongTasks` (Bug 96943/97649) và hiện lý do thu hồi (Bug 97311, nhớ dùng `first/find`).
- **Cần PM Doji xác nhận:** Doji có chấp nhận nút hiện theo quyền từng bước thay cho cờ toàn cục không; có cần thu hồi trên mobile không (v3.0.1 không có).
- **Cần test:** thu hồi khi có task hỗ trợ, khi có pingpong, khi đang ở bước cuối, khi phiếu đã hoàn thành; kiểm mail và thông báo sau thu hồi.

## 7. Chưa kiểm

- Mobile của `v3.0.1`: chỉ tìm bằng từ khóa, chưa đọc từng file.
- Dữ liệu thật của Doji: chưa đếm số bản ghi `RECALL_TASK` hay `HAS_RECALL_TASK`.
- Chưa chạy lại luồng thu hồi trên môi trường nào.
