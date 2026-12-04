# So sánh chức năng app RFA và Core: v35 (deploy/doji) với v4 (v2.0.16)

File này tổng hợp theo **chức năng**: logic nào được thêm, bỏ hay thay đổi giữa v35 (bản Doji) và v4. Bổ sung cho [logic-diff.md](logic-diff.md) (theo repo và theo luồng quy trình, người duyệt, ký số). Các phần đã có ở file đó (luồng approve/return/reject/recall, tính người duyệt, ký số, `request.dal.ts`) chỉ được nhắc ngắn.

Phạm vi: app RFA (backend `libs/rfa`, `jobs/rfa-jobs`, frontend `01.libs/01.rfa`) và Core (backend `00.core*`, frontend `01.core`). Không gồm các module chỉ có ở v35 (am, dms, tvtl, intranet, `clients/*`).

## Đọc báo cáo này thế nào

- Mỗi nhóm do một AI đọc code và đối chiếu commit của Doji (từ 08/10/2024) rồi viết. **Chưa chạy thử và chưa có dev xác nhận.** Kết luận về hành vi là suy ra từ đọc mã.
- Nhãn: **[DOJI]** là commit của `deploy/doji`, **[V4]** là v4 làm thêm hoặc viết lại, **[?]** là chưa xác định được.
- Trạng thái chức năng: **THÊM** (chỉ có ở v4), **BỎ** (v35 có, v4 không có), **ĐỔI** (cả hai có nhưng logic khác), **KHÔNG ĐỔI**.
- Lõi v35 chỉ có 25 commit không-merge của Doji sau mốc tách. Một số commit Doji sau 18/04/2025 không so được với `v3/main` cục bộ.

## Kết luận chung

1. **Phần Doji tự sửa rất ít, và phần lớn đã có sẵn trong v4.** Phiếu lõi, bộ chọn người, thông báo, đặt xe, phòng họp, bàn giao: Doji không có commit riêng hoặc v4 đã mang sang. Chênh lệch lớn chủ yếu là v4 làm thêm hoặc viết lại.
2. **Có một số thứ Doji có mà v4 không có**, dễ mất khi merge (bảng bên dưới). Dễ mất nhất: in ảnh chữ ký theo tên bước (Ticket 91809), chuỗi phiếu liên kết `idsRelatedItems`, cờ clone phiếu, nút chọn người nhanh ở PeoplePicker.
3. **Nhiều cờ cấu hình của Doji còn được khai báo ở v4 nhưng không còn code đọc**, nên bật cũng không có tác dụng: `ACTIVE_CHECKBOX_TODO`, `OLD_DASHBOARD_RFA`, `ENABLE_ONLY_CLONE_MAINCONTENT_RFA`, `SHOW_BTN_IN_SUGGESTION_GROUP_PEOPLE_PICKER`. `EXPORT_EFORM_MERGE_FIELD_CONFIG` không còn trong code v4.
4. **v4 chuyển nhiều hằng số cứng sang AppSetting nhưng không thấy seed**: `CUSTOM_STATUS_VALIDATE_ROOM`, `STATUS_IN_REPORT_CAR`, `CUSTOM_STATUS_IN_REPORT_CAR`, `ENABLE_REPORTS_CAR_BOOKING`, `FORM_TEMPLATE_MEETING_ID`, `ENABLED_REALTIME_SOCKET`, `DIGI_SIGN_EXCHANGE`, và Attachment cần `TYPE_UPLOAD`/`TYPE_PREVIEW` theo app. Thiếu thì chức năng hỏng im lặng (Attachment tắt hẳn, ký số ném lỗi, báo cáo xe không chạy).
5. **Vận hành đổi mạnh ở v4:** job nhắc việc chỉ gửi khi hôm nay có `WorkShift` (Doji đang dùng lịch Thứ 2–6 cứng), nhiều job mới, hàng đợi mail, tiến trình ký số tách riêng (`IS_DIGISIGN_JOB=YES`), `apps/api` chỉ chạy RFA.
6. **v4 có nhiều lỗi và nghi vấn mới** cần dev xác nhận trước khi lấy làm nền (danh sách bên dưới), trong đó có vài lỗi bảo mật.

## Bảng tổng hợp chức năng

### THÊM ở v4 (v35 không có)

| Nhóm | Chức năng |
|---|---|
| Phiếu | Đã đọc/chưa đọc (`request_users_viewed`), thêm tab danh sách, quick-filter theo cấu hình, reload bằng websocket, xuất Word, VPP/DTR, recycle bin cho mẫu và loại phiếu, `block-cancel-in-step`, xoá giá trị trường ẩn, clone có hộp thoại và `CLONE_REMOVE_FIELDS` |
| Thiết lập | Vòng đời Hoạt động/Dừng/Xoá vĩnh viễn (`active-*`, `deactive-*`, `delete-*`, `check-can-delete-*`, thùng rác); SLA theo quy tắc, step-jump theo quy tắc (`END_PROCESS`, `RETURN_REQUESTER`), dừng/tiếp tục, API/webhook/ECM; kiêm nhiệm, chuyển phòng ban, đổi quản lý trực tiếp, import có so sánh dữ liệu |
| Báo cáo | 4 báo cáo mới: Xác nhận công CBNV, KPI/HTCV, Điều động công tác, IT Ticket; xuất Excel ở server (vượt `MAX_EXPORT_LIMIT_REPORT` thì đẩy sang dịch vụ .NET và gửi mail) |
| Thông báo | `HAS_REVOKE_TASK`, `REMOVE_SHARE`, `NO_ACTION`, `EXPORT_DATA_EXCEL_FILE`, `SUBMIT_NEXT_APPROVERS`; phân trang, đếm chưa đọc, ghi kép sang `notification_user_states` |
| Mở rộng | `DriverEntity` (màn lái xe, đổi lái xe theo lần đặt, kiểm tra trùng lịch tài xế); bàn giao viết lại (chọn lọc, xem trước, rollback, bàn giao quy trình mẫu và nhóm); nghỉ phép; văn phòng phẩm (`19.StationaryList`); liên thông (`save-status-integration`) |
| Jobs | 9 job: xuất Excel, nhắc hoàn ứng, tạo chứng thư số, nhắc vật tư tháng, đẩy trạng thái liên thông, 3 job đồng bộ báo cáo, cập nhật người đang xử lý |
| Core backend | Login có 2FA/kiểm tra thiết bị, phiên đơn, LDAP/Keycloak/Teams/Power Automate, vòng đời user/phòng ban/nhóm, 3 kho lưu trữ (SharePoint, MinIO, Azure) |
| Core frontend | Đa kho tệp (MinIO, Azure, WOPI), Preview PDF theo range kèm watermark, chatbot, import/export Excel, SessionProvider, ~140 `AppSettingCode` mới |

### BỎ ở v4 (v35 có, v4 không có) và có thể mất khi merge

| Mục | Ghi chú |
|---|---|
| Chuỗi phiếu liên kết `idsRelatedItems` | [DOJI] 21/05/2025. v4 chỉ link 1-1; field `status` trong API liên kết phiếu cũng bị bỏ |
| Clone phiếu theo cờ | [DOJI] 3 cờ toàn cục và cờ request type; v4 dùng `options` bắt buộc từ frontend |
| In ảnh chữ ký theo tên bước | [DOJI] Ticket 91809, `EXPORT_EFORM_MERGE_FIELD_CONFIG`; v4 theo UUID bước và setting này không còn |
| Nút "Chọn nhóm / Chọn người", "Thêm toàn bộ", `showAllOrgchart` | [DOJI] commit `05f0a95967` |
| Nút "Thêm người dùng" trên cây tổ chức, user nháp AD (`syncStatus='draft'`) | [DOJI] Ticket 92488 |
| Chặn thu hồi khi có yêu cầu hỗ trợ hoặc pingpong, hiển thị lý do thu hồi, thu hồi trên mobile | [DOJI] Bug 96943/97649, 97311 |
| Nhánh `modeBrief` trong `getTasksInStep` | [DOJI] Bug 83532 (lỗi hiện đôi bước VP CEO) |
| Key cột ngày `format` | v4 đổi thành `formatDate`, cấu hình Doji không còn tác dụng; [DOJI] Task 113900 |
| `syncStatus`, `disableSendEmail`, `RelatedItemEntity.autoCreate` | Mất cả entity lẫn validation |
| `POST /users/clear-cache-by-login-name` | Dùng cho Room web |
| Xoá user khỏi nhóm bằng Excel, cờ `DISABLE_UPDATE_HOD_ORCHART`, `IS_SHOW_IMPORT_EXCEL` | |
| `formatDecimalNumber` (định dạng tiền VN cố định), cảnh báo preview đuôi file lạ (`isPreviewSupportedExtension`), `RFAStatusRender` | Core frontend |
| Thông báo `HAS_RECALL_TASK`, mẫu mail `TASK_RECALL`, 3 mã AM | v4 đổi sang `REVOKE`; mẫu mail của Doji không đổi tên thì v4 ghi `NO_ACTION` |
| Job email CTHS 23:00 (`tnt-api`), job TVTL-TT, AM, DMS | Không có trong 7 repo v4 |

### ĐỔI logic (đáng chú ý)

| Chức năng | v35 | v4 |
|---|---|---|
| Uỷ quyền | Khớp loại yêu cầu **hoặc** quy trình | Khớp loại yêu cầu **và** quy trình (`getValidSettings` đổi `\|\|` thành `&&`) |
| Trùng lịch xe và phòng | Chạm đầu mút là trùng | Cho đặt liền kề và loại phiếu Huỷ |
| Job nhắc họp | Cửa sổ 20/10 phút | Cửa sổ 25–30 phút, thêm link phiếu; có thể gửi hai lần |
| Job nhắc quá hạn | Cron cứng Thứ 2–6 | Chỉ gửi khi hôm nay có `WorkShift`; setting đổi từ ngày sang giờ |
| Job tự bỏ qua task quá hạn | Trả lại/từ chối xong vẫn gọi duyệt tiếp | v4 sửa lỗi này; `hoursSkip=0` thành bỏ qua ngay |
| Ca làm việc | Theo tổ chức | Theo đơn vị và người/nhóm |
| `getData` loại yêu cầu | Lọc theo tổ chức và trạng thái xuất bản | Bỏ hai bộ lọc này |
| Dashboard | `OLD_DASHBOARD_RFA` | `DASHBOARD_RFA_VERSION` (chỉ `'v1'` là bố cục cũ); bố cục mới bỏ ô Nháp, "chờ huỷ", thẻ pháp chế RFC |
| Số đếm sidebar | Không cache | Cache 30 giây theo user |
| Xuất Excel báo cáo | Client (SheetJS) | Server |
| Bảng JSON e-form | Ảo hoá lưới (từ 20 dòng) | Phân trang 15 dòng |
| Mã phiếu `generateCode` | `[REGION]` dùng `regionCode` | `otherCode`; lọc `deleted` nên số phiếu đã xoá có thể bị cấp lại |
| Quyền xem phiếu | Như cũ | Thêm `c15` (AdminRFA hoặc admin nhóm của loại/nhóm phiếu) |
| `rename` tệp | Đổi tên | `moveTo(..., Overwrite)`: đổi sang tên đã có sẽ ghi đè tệp khác |
| Watermark | Đọc app-setting `PREVIEW_ENABLE_SHOW_WATERMARK` | Tham số `?showWatermark` |
| App-setting | Xoá mềm | Xoá cứng; `getAll` không lọc `deleted` nên bản ghi đã xoá mềm của Doji hiện lại |
| Realtime | socket.io client | RabbitMQ; **chưa nối vào UI** (`useRealtimeMessage` không nơi nào gọi) |
| `getDataUsers` | Có phạm vi admin-PnL, `roleList`, lọc `roles`/`pnls` | Mất các phần này |

### KHÔNG ĐỔI logic

`document`, `document-task`, `request-migrate`, enum `customStatus`, iPad, DMS (frontend), Dataroom, office-support (backend), compilation todo, `13.notification`. Điều kiện nghiệp vụ của các danh sách việc cần xử lý giống nhau từng dòng (v4 đổi cách đếm và sort).

## Lỗi và nghi vấn của v4 cần dev xác nhận

| Mục | Mô tả |
|---|---|
| Uỷ quyền | `docs.forEach(async ...)` không `await` trước `batch.execute()`, nên việc cấp quyền SharePoint cho người được uỷ quyền có thể không chạy |
| `activeRequestCategories` | Đặt các loại yêu cầu con `deleted: true` (nghi lỗi) |
| `getAllSubDepartment` | Mất `?.` nên mã phòng ban không tồn tại sẽ ném TypeError |
| Danh sách phiếu | `hasNext` bỏ `lookupFirst` (sai khi lọc `additional.*`); `type=AllRequest` dùng trường `viewer` không có thật và bỏ qua điều kiện quyền |
| Job tự huỷ phiếu | Kiểu huỷ số 4 có lỗi ưu tiên toán tử |
| Job VPP hàng tháng | Cron mặc định `* 6 * * *`, không thấy chống gửi lặp, có thể gửi khoảng 60 mail mỗi người trong ngày nhắc |
| `/start/:id` | Dùng `return` thay vì `throw` 403 |
| `car.search` | Vẫn `$regex` trên các trường không còn |
| `RFAListTPBank` | Báo xoá thành công bằng `StatusMessage.ERROR` |
| `BookingAll.tsx` dòng 341 | Chuỗi hỏng `'C? ngày'` |
| `UpdatePositionDigitalSignModal` | Gọi `preview` không truyền `appName` (URL ra `appName=undefined`) |
| `02.todoForPm`, `18.search-for-pm`, `02.rfa-listing-for-pm` | Không thấy route hoặc hằng `*_FOR_PM` (có thể là mã chưa dùng) |
| Báo cáo | Lệch quyền frontend/backend ở 3 báo cáo Nhóm yêu cầu, Xác nhận công, IT Ticket |

## Lỗi bảo mật cần xử lý

| Mục | Mô tả |
|---|---|
| v4 | `AuthService.login` dùng `console.log` ghi cả mật khẩu |
| v4 | `/notifications/sync-to-optimized` và `/reset-and-sync` không có `@Permissions`, mọi user đăng nhập đều gọi được |
| v4 | `/deactive-account` là `@Public`; `integration-request/sync` là `@Public` dùng khoá chia sẻ viết cứng trong code |
| v4 | `integration.service` luôn tắt kiểm tra TLS khi gọi API tạo DMS qua https (v35 chỉ tắt khi bật `ENABLE_HTTPS_AGENT`) |
| Cả hai | `encrypt` ký số chỉ là XOR với khoá hard-code; secret Azure AD hard-code trong `auth.guard` |
| v35 | Ghi log nguyên SOAP ký số kèm mật khẩu đã giải mã và PDF; gọi CMC qua http |
| v4 | `removeSignature` được gắn lại `@Permissions(ManageUser)` (Doji từng bỏ ở commit `9b9bd633fc`): người không có `ManageUser` dùng được ở v35 nhưng bị chặn ở v4 |

## Câu hỏi cần hỏi người nắm Doji

- Mẫu mail thu hồi của Doji có đổi sang `TASK_REVOKE` được không (nếu không, v4 ghi `NO_ACTION`)?
- Doji có nhập `WorkShift` chưa (nếu chưa, các mail nhắc dừng khi lên v4)?
- Doji còn dùng cờ nào trong số các cờ đã khai báo nhưng không còn code đọc ở v4?
- Cron nhắc quá hạn cứng Thứ 2–6, job email CTHS, `AppOfficeAddin`, `DATAROOM_APP_ENABLED` có phải yêu cầu riêng của Doji không?
- Có cần giữ cách đặt trùng lịch xe/phòng theo biên cũ không?

## Đính chính so với `logic-diff.md`

- v4 **vẫn có** chuẩn hoá bảng TinyMCE (bản legacy, trùng v35), chỉ bỏ toolbar mobile của Doji. Nút chụp ảnh nằm ở `TinyHeader` của Attachment, không phải editor. Câu "v4 thiếu chuẩn hoá bảng TinyMCE" ở `logic-diff.md` chưa đúng.
- `EXPORT_EFORM_MERGE_FIELD_CONFIG` chỉ xử lý ở frontend, không có ở backend của cả hai bản.

---

# Chi tiết theo nhóm chức năng

## RFA: Phiếu lõi

Phạm vi: tạo, sửa, lưu nháp, xoá, nhân bản, đánh số mã, trạng thái, điều kiện ẩn/hiện, trang chi tiết, danh sách, quick-filter, loại/nhóm phiếu khi tạo, e-form, mẫu tài liệu, liên kết phiếu, bình luận, đính kèm, đã đọc/chưa đọc. Đọc code, chưa chạy thử. Luồng quy trình (start/approve/return/reject/cancel/recall), tính người duyệt, ký số, `request.dal` đã có báo cáo riêng nên chỉ nhắc ngắn.

Nguồn: `v35` = `D:\temp7\ngo-backend` (`libs/rfa`) và `D:\temp7\ngo-frontend` (`01.libs/01.rfa/src`), nhánh deploy/doji. `v4` = `D:\temp7\v4\backend-rfa` (`libs/rfa`) và `D:\temp7\v4\frontend-rfa`. Nhãn: [DOJI] là commit từ 2024-10-08 (kèm hash), [V4] là v4 làm thêm hoặc viết lại, [?] chưa chắc.

### Tóm tắt

- Phần phiếu lõi của Doji rất ít commit (backend 6 commit chạm phiếu: `e737236c43`, `c99d175a36`, `e47518e60a`, `1256282e05`, `569fc834cb`, `647bf1c696`; frontend vài commit: `883b0c46ac`, `d56dba8f43`, `6636d87809`, `8996e03b5c`, `775f9d690d`, `c03fe380ec`, `b2c8527643`, `8d5eb21901`). Phần lớn chênh lệch nhìn thấy là v4 viết thêm.
- Hầu hết thứ Doji thêm vào phiếu lõi **đã có sẵn trong v4**: "tạo phiếu từ phiếu đã duyệt" (`CONFIG_CREATE_RFA_FROM_RFA`, nút `createBTER`), `deleted-request-follow-config` (`CONFIG_DELETED_REQUEST`), khoá đổi loại phiếu khi có phiếu con (`item1..item10`), sửa sort todo, bắt nhập hạn xử lý theo quyền hiển thị. v4 còn mở rộng các tính năng này.
- Chỉ có ở v35 và có thể mất khi lấy nguyên v4: chuỗi phiếu liên kết `idsRelatedItems`, trường `status` trả về trong API liên kết phiếu, key `format` của cột ngày trong cấu hình danh sách, nhánh `modeBrief` của `getTasksInStep` (Bug 83532, lỗi hiện đôi bước VP CEO), nút thu hồi trên mobile, cờ clone `ENABLE_ONLY_CLONE_MAINCONTENT_RFA`/`DISABLE_CLONE_WF_RFA`/`ENABLE_CLONE_RFA_WITH_FILE`.
- Lệch hợp đồng API giữa FE/BE hai bản: `clone-request` của v4 bắt buộc `options{newTitle,cloneFiles,cloneWorkflow}` (FE v35 chỉ gửi `requestId` thì 400). `create-request-from-request` của v4 nhận thêm `currentStep`, `task`, `file`. `getButtonDetail` chỉ có ở BE v4 và FE v4 chưa gọi.
- v4 làm thêm nhiều ở trang chi tiết: tải loại phiếu theo nhóm khi chọn nhóm, tiêu đề mặc định có merge `[requestedDepartment]`, đổi người trình thì tính lại quy trình và tự điền chi nhánh, xoá giá trị trường bị ẩn, lưu kèm trình (`ARRAY_REQUEST_TYPE_SAVE_WITH_SUBMIT`), cảnh báo quy trình chưa lưu, đơn đặt hàng VPP, xuất Word, tải file lên DTR.
- Quyền xem phiếu v4 thêm nhánh `c15` (AdminRFA hoặc admin nhóm của loại/nhóm phiếu). Nút Huỷ v4 đổi điều kiện (bỏ kiểm `LIST_DISABLE_CATEGORY_FOR_VIEW_RFA`, thêm `BLOCK_CANCEL_IN_STEP`). Mã phiếu v4 bỏ qua phiếu đã xoá khi tính số kế tiếp.
- Mới hẳn ở v4: bảng `request_users_viewed` (đã đọc/chưa đọc), tab danh sách Processed/Processing/Upcoming/AllRequest, danh sách `02.rfa-listing-for-pm`, quick-filter theo cấu hình, reload danh sách qua websocket, cột chia sẻ (share log).
- Không đổi về logic: `document`, `document-task`, `request-migrate`, `comment`, `eform-comment`, entity `e-form` (chỉ đổi import/package), `RfaCustomStatus`/`customStatus` (enum giữ nguyên, chỉ thêm `ITTicketStatus` cho báo cáo).

### Bảng chức năng

| Chức năng | Trạng thái | v35 làm gì | v4 làm gì | Nhãn | Hệ quả khi merge |
|---|---|---|---|---|---|
| Tạo phiếu (`createRFA`) | ĐỔI nhỏ | `addOne(omit(rfa,['dataGencode']))`, tạo thư mục SharePoint, sinh mã ngay nếu loại phiếu không có `genCodeAtSteps` | `omit(rfa,['additional'])` (không ghi `additional` lúc tạo, trừ khi `cloneRFA=true`), ghi activity log người trình, log thời gian từng bước. Sinh mã giữ nguyên | [V4] | `dataGencode` không còn bị lọc ở v4 (chưa chắc có gây lỗi khi `addOne`). `additional` chỉ được điền sau bởi `saveAdditionalInfo` |
| Sửa phiếu (`updateRFA`, `PATCH /:id`) | ĐỔI nhỏ | Đổi loại hoặc phòng ban thì sinh lại mã | Như v35, thêm tham số `$fields`, ghi activity log khi đổi người trình | [V4] | Tương thích ngược |
| Lưu thông tin phụ (`saveAdditionalInfo`) | ĐỔI | Gom `additionalConfig` của e-form vào `request.additional` | Dùng `set` để ghi `additional` lồng nhau. So với `TEMPLATE_CODE_BY_TYPE_CONFIG`, nếu trường dùng để sinh mã đổi thì **sinh lại mã**, trừ khi phiếu Draft và loại phiếu cấu hình `genCodeAtSteps` | [V4] | Phiếu đang soạn có thể đổi mã khi sửa trường e-form. Doji chưa có logic này |
| Đánh số mã (`generateCode`) | ĐỔI | `[REGION]` = `regionCode`. Truy vấn số lớn nhất không lọc `deleted`. Dùng `paginate`, sắp xếp theo `counter` | `[REGION]` = `otherCode` của phòng ban. Thêm `deleted:{$ne:true}` ở mọi nhánh. Nhánh `[PNL]/năm` sắp xếp theo `counterCode` (trước là `counter`). Dùng `findAll` kèm `fields` | [V4] (đã ghi ở logic-diff, mục `generateCode`) | Phiếu đã xoá không còn giữ số, số có thể cấp lại. Mẫu mã có `[REGION]` sẽ ra giá trị khác. Cần xác nhận với Doji |
| Xoá phiếu (`deleted-request-follow-config`) | KHÔNG ĐỔI (v4 bổ sung nhỏ) | `deleted:true`, rồi nếu có app-setting `CONFIG_DELETED_REQUEST` thì cập nhật phiếu liên quan theo điều kiện. FE `deleteItemsFollowConfig` | Như v35, bọc `try/catch` trống quanh phần config, FE hiện thông báo kèm số phiếu | [DOJI] `e737236c43` (BE), `883b0c46ac`, `6636d87809` (FE). v4 có sẵn | Không mất. `deletedRequest` không kiểm quyền ở cả hai (chưa chắc có chủ ý) |
| Quyền bấm xoá | ĐỔI | Admin PNL thiếu `RFADeleteAllItemInMyPNL` chỉ xoá phiếu người trình là mình | Thêm điều kiện: được xoá nếu là `createdBy` hoặc `requester`. Ở danh sách nháp: chỉ chặn nếu vừa không phải người tạo vừa không phải người trình | [V4] | Người tạo hộ có thể xoá ở v4, v35 thì không |
| Khôi phục phiếu | KHÔNG ĐỔI (không có) | Không có chức năng khôi phục phiếu | Không có cho phiếu. v4 chỉ thêm thùng rác (`RecycleBinService`) cho request-type, form-template, category | [V4] | Không ảnh hưởng phiếu |
| Nhân bản phiếu (`clone-request`) | ĐỔI | Chỉ nhận `requestId`. Đọc 3 cờ toàn cục và 2 cờ loại phiếu (`enableCloneOnlyMainContent`, `disableCloneWorkflow`). Chỉ người tạo/người trình/người được chia sẻ (khác Draft) | Joi bắt buộc `options{newTitle,cloneFiles,cloneWorkflow}`. FE có `CloneModal` (đặt tiêu đề, tick copy file, copy quy trình). Cho phép `AdminRFA` hoặc admin nhóm loại/nhóm. Xoá các trường trong `CLONE_REMOVE_FIELDS`. Bước cần chọn lại người duyệt (`needRepickApprover`) bị xoá `approver`. File chính loại `autoCreated`, xoá `pos`. Chỉ copy file khi `cloneFiles` | [DOJI] cờ clone, [V4] viết lại | FE v35 với BE v4: 400. Cờ Doji không còn tác dụng. Mặc định tick copy file của `CloneModal` đọc `enableCloneOnlyMainContent` ngược nghĩa v35 (đã ghi ở logic-diff) |
| Tạo phiếu từ phiếu đã duyệt (`create-request-from-request`, `CONFIG_CREATE_RFA_FROM_RFA`) | ĐỔI (v4 mở rộng) | Ticket 92281: điều kiện `evaluateConfig` và tiêu đề khớp, tạo phiếu mới, copy field, cập nhật phiếu gốc (`fieldUpdate...`), tạo related item, copy e-form và file. Cột `item1..item10`, `usersCreatedRequest1..5` trên phiếu gốc để khoá việc tạo lại | Có toàn bộ phần trên, thêm: `condition.createDMS` (tạo DMS), `urlGetRequestType`/`urlCreateAPI` (tạo phiếu sang site khác, gửi file lịch sử), `condition.workflow` (map approver theo `uuid` bước), `pickAdditionalForGenCode`. Joi nới `idBTA`, `title` thành optional, nhận `currentStep`, `task`, `file`. `typeSetting` thêm 4 cờ chia sẻ | [DOJI] `e737236c43`, `883b0c46ac`, `d56dba8f43` rồi [V4] mở rộng | FE v35 gọi được BE v4 (trường mới optional). Ngược lại FE v4 gửi `currentStep`/`task`/`file` tới BE v35: Zod bỏ qua trường lạ nên không lỗi, nhưng các tính năng `createDMS`/`urlCreateAPI`/map workflow không chạy |
| Chuỗi phiếu liên kết `idsRelatedItems` | BỎ ở v4 | Khi `condition.relatedItem` lưu mảng phiếu tổ tiên vào `idsRelatedItems` và tạo related item cho cả chuỗi | Chỉ tạo 1 link phiếu mới và phiếu nguồn, không có field | [DOJI] `c99d175a36`, `e47518e60a`, `1256282e05` | Mất chuỗi liên kết nếu lấy v4 |
| Liên kết phiếu (`related-item`) | ĐỔI | Payload phiếu liên quan trả thêm `status` (Bug 92430). `RelatedItemEntity.autoCreate` có trong core | Bỏ `status` khỏi payload. Thêm tìm theo `keyword` (mã, tiêu đề, số `counter`). Khi bật `enableSearchCondition` thêm điều kiện `referrers`. Entity `RelatedItemEntity` ở core-entity v4 **không có `autoCreate`** | [DOJI] `569fc834cb`, [V4] | Nếu FE cần `status` của phiếu liên kết thì mất (chưa chắc FE có đọc). `autoCreate: true` mà code v4 vẫn ghi sẽ không được lưu hoặc bị bỏ qua tuỳ cấu hình MikroORM (chưa chắc) |
| Khoá đổi loại/nhóm phiếu khi có phiếu con (`item1..10`) | KHÔNG ĐỔI | `disableSelectRequestType` ẩn ô chọn nhóm và loại nếu có `item1..10` | Có, thêm điều kiện `selectedType.status !== 'Closed'` | [DOJI] `d56dba8f43` | Không mất |
| Chọn loại phiếu khi tạo | ĐỔI | Lấy toàn bộ loại phiếu rồi lọc ở client. Quick-filter dùng `paginate` | `getActiveRequestTypes` nhận `rqTypeQuery{rqTypeId,rqCategoryId,rqTypePrefix}`: FE chỉ tải loại theo nhóm khi chọn nhóm, và tìm riêng loại của phiếu đang mở. Ẩn loại có `status==='Closed'`. Entity thêm `disableWith`, `disableWithDepartments`: người hoặc đơn vị bị loại **không thấy** loại này (`(c1\|\|c2\|\|c3) && !c4 && !c5`) | [V4] | Loại phiếu có `disableWith*` ở v4 sẽ ẩn với đối tượng bị chặn. Dữ liệu Doji chưa có các field này |
| Tiêu đề mặc định | THÊM ở v4 | `defaultTitleOfRequest` chỉ gán khi phiếu chưa có `id` | Gán cả khi phiếu Draft, đổi loại/đơn vị trình thì cập nhật. Hỗ trợ token `[requestedDepartment]` (`applyMergeFieldsToRFATitle`) | [V4] | Tên tiêu đề có thể đổi khi đổi đơn vị trình |
| Đổi người trình / đơn vị trình khi soạn | THÊM ở v4 | Chỉ cập nhật người trình | Đặt cờ `isRequesterChanged`, lấy lại user đầy đủ, tự điền `chi_nhanh` vào e-form (`handleAutoFillBranch`), tính lại workflow theo đơn vị mới, cho phép lưu workflow khi tạo mới có đổi người trình | [V4] | Cần backend v4 (tính người duyệt) |
| Quy trình khi soạn phiếu (trang chi tiết) | THÊM ở v4 | Quy trình lấy từ `workflowRules`, người duyệt do FE điền | FE tính người duyệt theo rule/vai trò/cấp bậc/HoD, SLA theo `slaMode`, bỏ bước trùng approver (`removeDuplicateSteps`), ẩn bước chỉ tới được qua `stepJumpRules` không thoả điều kiện, copy người duyệt bước khác | [V4] (đã ghi ở báo cáo tính người duyệt) | Nhắc để biết, không làm lại |
| Điều kiện sửa e-form (`canEditEform`) | ĐỔI | Theo quyền workflow `runningEditRfaInfo`, `canEditAt`, người tạo/người trình khi Draft/Returned/Cancelled | Thêm: Returned và là người tạo/trình được sửa khi không có template; **AdminRFA** sửa được khi đang edit hoặc Draft; `isVisibleAtCurrentStep` (kiểm `availableAt` của e-form: bước hiện tại, Draft, InUpdating, InReturning, và luôn cho các trạng thái Rejected/Approved/Cancelled) | [V4] | Hành vi sửa e-form khác. Admin RFA ở v4 có thể sửa mà Doji thì không |
| Ẩn trường và xoá giá trị trường bị ẩn | THÊM ở v4 | Trường ẩn bởi `visibleByExpression` vẫn giữ dữ liệu cũ | Khi lưu, xoá giá trị các trường có `clearValueWhenHiddenField` đang bị ẩn. Khi xuất e-form, làm rỗng các trường bị ẩn (`getHiddenInternalNames`) | [V4] | Số liệu ẩn không còn xuất ra PDF |
| Lưu kèm trình (`ARRAY_REQUEST_TYPE_SAVE_WITH_SUBMIT`) | THÊM ở v4 | Không có | Với loại phiếu có trong cấu hình, lưu và lưu workflow ngay cả khi phiếu mới chưa có id | [V4] | Cần thiết lập app-setting nếu muốn dùng |
| Cảnh báo quy trình chưa lưu, hiển thị danh sách lỗi trường | THÊM ở v4 | Không có | `WARN_UNSAVED_WORKFLOW_CHANGES` cảnh báo khi rời tab Workflow đang sửa dở. Khối "Danh sách các trường bị lỗi nhập liệu" | [V4] | Chỉ giao diện |
| Nút hành động theo chính sách trên server (`GET /detail/button/:id`) | THÊM ở v4 | Nút tính hoàn toàn ở FE (`ActionBar`) | BE có `RequestButtonPolicy` 28 chính sách (lưu, xoá, nhân bản, chia sẻ, huỷ, trình...), sắp xếp theo `ORDER_BUTTON`, lọc theo `LIST_BUTTON_ENABLE`, nhãn từ i18n. Gọi API này cũng **ghi đã đọc** | [V4] | FE rfa v4 chưa gọi API này (grep không thấy), chưa chắc ứng dụng nào dùng. Có thể là phần cho mobile/app ngoài |
| Nút Huỷ | ĐỔI | Ẩn nút khi category nằm trong `LIST_DISABLE_CATEGORY_FOR_VIEW_RFA` | Bỏ kiểm đó. Phiếu `Cancelled`/`Rejected` không hiện nút. Nếu có điều kiện `runningCancel`: chỉ người trình thấy nút, ẩn ở bước cấu hình `BLOCK_CANCEL_IN_STEP`. Phiếu `Approved` không hiện nếu chưa cấu hình cho huỷ. Backend: huỷ được cả khi workflow `RETURNED` | [V4] | Phiếu Doji ở category bị loại khỏi danh sách xem vẫn thấy nút Huỷ ở v4 |
| Quyền xem phiếu (`checkPermissionView`) | ĐỔI | `c1..c14` (người tạo, người trình, viewers, referrers, người được uỷ quyền, admin, PNL, phòng ban, `ViewAllRequest`, xe, phòng họp) | Thêm `c15`: `AdminRFA` hoặc user thuộc `groupAdmin` của loại phiếu hoặc nhóm phiếu. Truy vấn chỉ lấy `fields` cần thiết. Break quyền thư mục SharePoint thêm group admin loại/nhóm và `sysadmins`, thêm thư mục `comments` | [V4] | Admin nhóm có thể xem mọi phiếu của nhóm mình |
| Đã đọc / chưa đọc | THÊM ở v4 | Không có (chỉ có Zod `saveUsersViewedRequest` do Doji copy nhưng không có route) | Entity `RequestUsersViewed` (bảng `request_users_viewed`), API `save-users-viewed-request`, `request-users-viewed/*`. Mở chi tiết (`getButtonDetail`, FE `updateUsersViewedRequest`) ghi đã đọc. Danh sách in đậm dòng chưa đọc, `request.dal` trộn `usersViewed` theo bảng riêng. Cờ `SCREENS_ALLOW_UNREAD_ONLY` | [V4] | Cần migrate/khởi tạo bảng mới. Phiếu cũ mặc định chưa đọc nếu chưa có bản ghi |
| Tab danh sách phiếu | THÊM ở v4 | Draft, WaitingForApproval, Approved, Shared, Transferred, RequestApprovalAll, All | Thêm Upcoming, Processed, Processing, AllRequest, WaitingForReimbursement. Danh sách VPP (`RFA_VPP_CATEGORY_MY`) có nút chọn nhiều phiếu "tạo đơn đặt hàng" (cùng công ty) | [V4] | Phụ thuộc `request.dal` v4 (đã có báo cáo) |
| Danh sách: cột, sort, làm mới | ĐỔI | `format` (Doji Task 113900) định dạng ngày cho cột bất kỳ ở `RFAList`, `SearchList`. Sort todo sửa lỗi `convertSort`. Nhận biết reload qua `ReloadList.MY_REQUEST` | Key đổi thành **`formatDate`** (khác tên). Có sort todo fix. Thêm websocket `RELOAD_LIST` tự nạp lại, cột chia sẻ (`ShareLogCell`, `share-log-utils`) | [DOJI] `8996e03b5c`, `b2c8527643`; [V4] | Cấu hình `format` của Doji sẽ không tác dụng với v4, phải đổi sang `formatDate` trong listing-config |
| Quick-filter | ĐỔI | Form cố định: từ khoá, nhóm, loại, đơn vị trình. Loại phiếu `paginate` theo PNL | Dựng từ `filterConfigs` của listing-config: thêm trạng thái, người dùng (`RFAPeoplePicker`), ẩn từng ô theo trang (`LIST_PAGE_HIDDEN_CATEGORY/REQUEST_TYPE/REQUESTED_DEPARTMENT/REQUESTED_STATUS/KEY_WORD`). Nhóm lấy từ `requestCategoryService`. Debounce 500 ms | [V4] | Cần cấu hình `filterConfigs` cho từng trang, nếu thiếu thì ô trống |
| Danh sách `02.rfa-listing-for-pm` | THÊM ở v4 (nghi chưa dùng) | Không có | Bản sao danh sách dành cho PM: `MY_RFA_ALL_FOR_PM`, `MY_RFA_APPROVED_FOR_PM`. Gọi `getAllMyRequest` thêm `path` | [V4] | **Chưa chắc**: không thấy `RFA_URLS.*_FOR_PM` định nghĩa trong repo nào và không thấy route, có thể là mã chưa dùng hoặc thiếu hằng ở gói khác |
| Danh sách mobile, hiển thị phiếu cũ (`OldVer`) | BỎ ở v4 | `01.RFAListOldVer`, `02.RFAListFilterFormOldVer`, `00.RFADetailOldVersion` còn trong v35 nhưng **không có import** (mã chết). Dùng cờ `ENABLE_CURRENT_STEP_IN_LISTING`, `ISCASPER`, `ISSHOW_ORGANIZATION`, `RFARELATEDITEMS_ON_HEADER` | Đã xoá các file này | [V4] | Không ảnh hưởng chức năng đang chạy. Cờ vẫn còn trong enum core v4 |
| Chi tiết: hiển thị task theo vòng ở bước (`getTasksInStep`) | BỎ ở v4 | Chế độ `modeBrief`: lấy task cùng vòng **hoặc** task vòng khác có kết quả `RETURNED`. Chế độ khác chỉ cùng vòng | Luôn chỉ lấy `task.round === step.round`. Phần trả lại được xử lý riêng qua `enableReturnTaskInWftStage` | [DOJI] `c03fe380ec` (Bug 83532, hiện đôi bước VP CEO) | Có thể tái phát lỗi hiện đôi bước VP CEO ở tab tóm tắt. Chưa chắc vì v4 xử lý khác |
| Hạn xử lý ẩn nhưng vẫn bắt nhập | KHÔNG ĐỔI | Chỉ bắt nhập `dueDate` khi người dùng có quyền hiển thị (`configStepDuedateModeDisplay`) | Có y hệt | [DOJI] `775f9d690d` (Bug 117452) | Không mất |
| Chi tiết mobile (`03.rfa-mobile-detail`) | ĐỔI | Nút "Phê duyệt lại" (thu hồi) theo `showRecallButton` | Bỏ thu hồi mobile. Thêm: ghi đè quyền sysadmin (`applySysAdminRunningOverrides`), lọc e-form `hideFromSelectList`, tiêu đề mặc định có merge, gọi `breakPermissionAfterStartWorkflow`/`sendEmailAfterStartWorkflow` | [DOJI] `8d5eb21901` (thu hồi mobile); [V4] | Mất thu hồi trên mobile nếu lấy v4 (đã ghi ở báo cáo luồng) |
| Chi tiết: đơn đặt hàng VPP, tải file lên DTR, xuất Word, `DocumentTemplateModal`, `field-security` | THÊM ở v4 | Không có (`VPPOrderCard`, `UploadFileToDTR`, `DocumentTemplateModal`) | Nút tạo đơn VPP từ danh sách; `uploadFileToDTR` (`CONFIG_UPLOAD_FILE_TO_DTR`); chọn định dạng xuất `pdf/image/docx` và mẫu in theo tên (`checkExistExportTemplateName`); chọn mẫu tài liệu đề xuất (`export-rfa-follow-document-template`); `field-security` lọc trường nhạy cảm ở lịch sử hoạt động | [V4] | Cần backend v4 |
| Xuất e-form (`exportEForm`) | ĐỔI | `exportedType` pdf hoặc image. Merge field: `rfaCode`, `rfaTitle`, `rfaRequester`, ... `submissionDate` | Thêm `docx`; merge field: `rfaRequesterJobTitle`, `dept`, `referrers`, `submissionDateFull`, `submissionDateWithTime`, `jobTitle_sendTo` (chức danh người duyệt cuối), `listUserApproved`, dữ liệu ảnh ký theo bước; tắt watermark/QR theo loại phiếu (`CONFIG_EXPORT_DISABLE_WATERMARK_QRCODE_BY_REQUESTTYPE`); xuất theo trường (`EXPORT_EFORM_BY_FIELD`); làm rỗng trường ẩn; ô chứa file thì in tên file | [DOJI] chỉ có Ticket 91809 phía FE (in ảnh chữ ký theo `stepName`), [V4] | Biểu mẫu xuất của Doji dùng khoá chữ ký theo tên bước sẽ không khớp, v4 dùng UUID bước (đã ghi ở logic-diff) |
| E-form backend, eform-comment | KHÔNG ĐỔI | CRUD, `paginate`, `count` | Giống, thêm `POST e-forms/findAll` có kiểm quyền xem từng phiếu (403 nếu có phiếu không được xem) | [V4] | Không mất |
| Thiết lập eform (`eform-setting`) | ĐỔI nhỏ | Cấu hình hiển thị | Thêm `mappingRules` (`sourceField`,`target`,`map`) dùng cho tích hợp sang DMS | [V4] | Cần chạy migrate nếu dùng |
| Mẫu tài liệu (`form-template`, `proposal-document-template`) | ĐỔI | CRUD | Thêm `get-data` (lọc theo PNL, deleted, keyword), `deactive/active/delete` (xoá mềm, xoá cứng qua thùng rác), `deleted-in-table-mongodb`. Khi dừng một form-template thì **gỡ khỏi `eforms` của mọi loại phiếu** đang dùng. Active/deactive/delete form-template đang gắn quyền `ManageCategory` (không phải `ManageEForm`) | [V4] | Bấm "dừng" mẫu e-form ở v4 sẽ tự gỡ khỏi các loại phiếu. Quyền `ManageCategory` có vẻ nhầm (chưa chắc có chủ ý) |
| Loại / nhóm phiếu (`request-type`, `request-category`) | ĐỔI | CRUD, lọc theo PNL | `getData` bỏ lọc PNL, thêm lọc đã xoá, `modifiedBy`, từ khoá theo mã/tiền tố/tên. `active/deactive/delete` (không xoá được loại đã có phiếu). Nhóm thêm `groupAdmin`. Loại thêm: `groupAdmin`, `users`, `presentationCode`, `allowChangePresentationCode`, `permissionChangeRequester`, `applyPermissionChangeRequester`, `fileFormatAttachment`, `fileFormatMainDocument`, `folderSyncDTR`, `userGroupRequester`, `userGroupNeedShareWithRequester`, `autoApproveRequestToCancel` | [V4] | Cần migrate field mới. `presentationCode` hiện chỉ thấy ở giao diện cài đặt, **chưa thấy logic dùng** ở BE |
| Đổi người trình (`changeRequester`) | KHÔNG ĐỔI (nhỏ) | Gửi mail theo `workEmail` hoặc `loginName` | Thêm cờ `DISABLE_SEND_MAIL_BY_LOGIN_NAME` (không dùng `loginName` làm email) | [V4] | Tương thích |
| Bình luận (`comment`) | ĐỔI nhỏ | CRUD, mail nhắc | Thêm `POST /comments/findAll` (kiểm quyền xem phiếu) và `/count`. Populate thêm `requestType, category, requester, requestedDepartment, referrers` khi gửi mail nhắc | [V4]. Doji `a6aa15016a` (loading khi đăng trao đổi) sửa chủ yếu ở core | Chưa chắc loading khi đăng ở v4 có đủ như Doji (chỉ thấy `RFACommentBox` có state `loading`) |
| Tài liệu, tài liệu của task (`document`, `document-task`), `request-migrate` | KHÔNG ĐỔI | CRUD | Chỉ đổi import gói (`@ngo/backend`) | | Không có gì phải port |
| Trạng thái / `customStatus` | KHÔNG ĐỔI | Enum `RfaStatus`, `RfaCustomStatus` cố định. Bước cuối duyệt xoá `customStatus` trừ đặt xe/phòng họp (logic-diff) | Enum giữ nguyên, thêm `ITTicketStatus`, `IDocumentBorrowStatus`. Duyệt bước cuối luôn lấy `nextData.status` (logic-diff) | | `customStatus` không còn bị xoá ở bước cuối (đã ghi ở logic-diff) |
| Điều kiện (condition) ẩn/hiện/bắt buộc nút theo bước | ĐỔI | Bộ điều kiện cũ | Thêm `block-cancel-in-step`, quyền `runningCopyStep`, `configCopyStepModeInvoke`, `runningRevokeCurrentTaskMode`, huỷ được khi workflow `RETURNED` | [V4] | `runningCopyStep` và `runningRevokeCurrentTaskMode` là quyền mới, phải gán cho bước (thu hồi mặc định không ai) |
| Đếm sidebar | ĐỔI nhỏ | Mỗi lần gọi tính lại | Cache 30 giây theo user, gộp các lần gọi song song; thêm dashboard tài liệu mượn | [V4] | Số đếm có thể trễ tối đa 30 giây |

### Chi tiết các chức năng đổi logic

**Mã phiếu và lưu phiếu nháp.** `generateCode` ở v4 thêm điều kiện bỏ phiếu đã xoá và đổi cách lấy số lớn nhất:

```
// v35
const query = [{ _id: { $ne: rfa._id } }, { code: { $exists: true, $nin: ['-', 'N/A'] } }]
// v4
{ code: { $exists: true, $nin: ['-', 'N/A'] }, deleted: { $ne: true } }
```

Ở nhánh `[REGION]` v35 dùng `regionCode`, v4 dùng `otherCode` (`const region = rfa.requestedDepartment?.otherCode`). Ở nhánh mã theo PNL/năm v4 sắp xếp theo `counterCode` thay vì `counter`. Điểm đáng chú ý nhất là `saveAdditionalInfo` của v4: nó trích các khoá `[additional:xxx]` từ mẫu `TEMPLATE_CODE_BY_TYPE_CONFIG`, so sánh giá trị mới và cũ (`hasChanges`), nếu đổi và không thuộc trường hợp "Draft + `genCodeAtSteps`" thì gọi lại `generateCode`:

```
const onlyGenCodeWhenStartWf = request?.status === RfaStatus.Draft && !!request?.requestType.genCodeAtSteps?.length;
if (isChanged && !onlyGenCodeWhenStartWf) { ... generateCode({ ...tempReq, additional }) ... }
```

Hệ quả: v4 cho mã phiếu "theo dữ liệu e-form" cập nhật khi người dùng sửa; v35 chỉ sinh mã lúc tạo hoặc khi đổi loại/phòng ban. `createRFA` v4 không còn lọc `dataGencode` mà lọc `additional` (chưa chắc có tác dụng phụ).

**Tạo phiếu từ phiếu đã duyệt.** Doji (`e737236c43`) thêm API `POST /requests/create-request-from-request`, hàm `createdNewRequestFromRequest(idBTA, title)` và `evaluateConfig` (đánh giá điều kiện AND/OR lồng nhau, các toán tử `includes/ne/eq/gt/lt/exist/notIncludes`). Phía FE thêm `funcConfig` và nút `creatBTER`. v4 giữ nguyên lõi này và mở rộng:

```
createdNewRequestFromRequest(idCurrentRFA, title, currentStep?, task?, file?)
...
if (condition?.createDMS) { ... createDMSFromRFA(latestRequest) ... }
const rqType = !condition.urlGetRequestType ? findById(...) : axios.get(`${condition.urlGetRequestType}/...`)
```

Tức v4 cho tạo sang site khác (`urlCreateAPI`), tạo DMS, map người duyệt theo `uuid` bước. Chuỗi liên kết thì khác: Doji thêm `idsRelatedItems` vào request (commit `c99d175a36`) và tạo related item cho cả tổ tiên khi `condition.relatedItem` bật; v4 chỉ tạo một link (`if (condition?.relatedItem && !condition?.urlCreateAPI)`), nên nếu khách Doji dựa vào chuỗi liên kết thì sẽ mất.

**Nhân bản phiếu.** FE v35 gọi `requestService.cloneRequest(id, requestCancelByJob, token)` không có hộp thoại, BE v35 quyết định theo cờ app-setting và cờ loại phiếu:

```
if (requestType.enableCloneOnlyMainContent !== undefined) { ... } else if (enableOnlyCloneMainContent) { ... }
if (requestType.disableCloneWorkflow !== undefined) { if (...) temp.workflow = null } else if (disableCloneWorkflow) temp.workflow = null
```

v4 chuyển quyết định cho người dùng: `cloneRequestValidation` bắt buộc `options`, `CloneModal` hiển thị tiêu đề, "copy file", "copy quy trình"; BE chỉ làm theo `options.cloneFiles` và `options.cloneWorkflow`. v4 bổ sung quyền cho admin và các bước làm sạch dữ liệu (`CLONE_REMOVE_FIELDS`, reset `needRepickApprover`, loại file `autoCreated`).

**Trang chi tiết: tạo và sửa phiếu.** Có ba nhóm khác biệt lớn ở `00.RFADetail.tsx` (3999 dòng ở v35, 5614 dòng ở v4):

1. Tải loại phiếu: v35 tải hết rồi lọc, v4 chỉ tải loại theo nhóm đã chọn (`changeRqTypeWhenChangeRqCategory`, comment "do không get all rqType khi mở phiếu nữa"). Backend hỗ trợ bằng `rqTypeQuery`.
2. Điều kiện sửa e-form (`canEditEform`): v4 thêm các nhánh:

```
const c1 = curRFA?.id && curRFA.status === RfaStatus.Returned && isCreatedOrRequester;
const c8 = (isAdminRFA && isEditing) || (curRFA?.status === RfaStatus.Draft && isAdminRFA);
```

và hàm kiểm `availableAt` của từng e-form (`isVisibleAtCurrentStep`).
3. Khi lưu: v4 xoá giá trị trường ẩn có `clearValueWhenHiddenField`, hợp nhất dữ liệu VPP (`vppOrderData`), cho lưu workflow nếu đổi người trình, và lưu kèm trình theo `ARRAY_REQUEST_TYPE_SAVE_WITH_SUBMIT`. Sau khi xoá phiếu, nếu màn đang mở không có cơ chế mở lại bằng `?itemId` thì về `MY_RFA_DRAFT`.

**Nút Huỷ và quyền xem.** Nút Huỷ ở `ActionBar` v35 ẩn khi category nằm trong `LIST_DISABLE_CATEGORY_FOR_VIEW_RFA`. v4 xoá điều kiện đó và dùng cấu hình quyền: nếu workflow có `runningCancel`, chỉ người trình thấy nút, ẩn tại bước nằm trong `BLOCK_CANCEL_IN_STEP`. Quyền xem phiếu v4 thêm `c15`:

```
const c15 = currentUser.canAccessAny([PermissionType.AdminRFA]) ||
  rfa?.requestType?.groupAdmin?.users?.getItems()?.map((e) => e.id).includes(currentUser.dbUser.id) || rfa?.category?.groupAdmin?.users... 
```

kèm việc break quyền thư mục SharePoint gán Edit/Read cho group admin và `sysadmins`.

**Đã đọc / chưa đọc.** v35 không có khái niệm này (chỉ có `usersViewed` Zod mồ côi từ commit `e737236c43`, không có route). v4 tách ra bảng `request_users_viewed` ("để tránh các action update đè nhau") và đồng thời vẫn ghi cột `usersViewed` cũ trên phiếu. `request.dal` v4 hợp nhất hai nguồn qua `mergeUsersViewedToRequests`. Hệ quả khi merge: cần bảng mới, và logic hiển thị in đậm ở FE phụ thuộc BE v4.

**Cột ngày ở danh sách.** Doji (`8996e03b5c`) đọc `colConfig.format` và render `dayjs(...).format(format)`. v4 đã làm một cơ chế tương tự nhưng key là `formatDate`:

```
const isDateType = colValues[c]?.formatDate;
displayValue = rawValue ? dayjs(rawValue).format(colValues[c]?.formatDate) : '';
```

Cấu hình `listing-config` của Doji dùng `format` sẽ không hiển thị đúng ngày ở v4. Ngoài ra `SearchList` của v4: cần kiểm riêng (chưa đọc kỹ).

**Quick-filter.** v35 là form cố định 4 ô (từ khoá, nhóm, loại, đơn vị trình). v4 đọc `filterConfigs` của từng trang, mỗi ô có thể bị ẩn bằng app-setting `LIST_PAGE_HIDDEN_*` (theo đường dẫn trang), thêm ô trạng thái và ô người dùng, và dùng `requestCategoryService.findAll`.

**Liên kết phiếu.** Doji thêm `status: req?.status` vào đối tượng trả về của `RfaRelatedItemService` (commit `569fc834cb`, Bug 92430) và thêm `autoCreate` vào `RelatedItemEntity` ở core. v4 bỏ `status` và core-entity v4 không có `autoCreate`. v4 thêm tìm theo từ khoá và (khi `enableSearchCondition`) thêm `{ referrers: { $in: samePermsAsCurrentUsers } }`.

**Mẫu tài liệu và loại phiếu (thiết lập).** v4 chuyển sang mô hình "hoạt động / dừng / xoá vĩnh viễn" (xoá vĩnh viễn đưa vào `RecycleBin`). Dừng một `form-template` gỡ nó khỏi `eforms` của mọi loại phiếu:

```
requestType.docs.map((rule) => this.requestTypeService.updateOne(rule.id, { eforms: rule.eforms?.filter((e) => !items.includes(e.id)) }))
```

Đây là điểm dễ gây bất ngờ: dừng mẫu e-form sẽ làm các loại phiếu mất liên kết với mẫu đó.

### Chỉ có ở v35 (có thể mất)

- Chuỗi phiếu liên kết `idsRelatedItems` [DOJI] `c99d175a36`, `e47518e60a`, `1256282e05`.
- Trường `status` trong payload liên kết phiếu và `autoCreate` ở `RelatedItemEntity` core [DOJI] `569fc834cb`.
- Key `format` của cột danh sách (v4 dùng `formatDate`) [DOJI] `8996e03b5c`.
- Nhánh `modeBrief` trong `getTasksInStep` (lọc task `RETURNED` khác vòng) [DOJI] `c03fe380ec` (Bug 83532).
- Nút thu hồi ("Phê duyệt lại") ở chi tiết mobile [DOJI] `8d5eb21901`.
- Cờ clone `ENABLE_ONLY_CLONE_MAINCONTENT_RFA`, `DISABLE_CLONE_WF_RFA`, `ENABLE_CLONE_RFA_WITH_FILE`, và cờ loại phiếu `enableCloneOnlyMainContent`/`disableCloneWorkflow` đọc ở BE.
- Nút Huỷ bị ẩn theo `LIST_DISABLE_CATEGORY_FOR_VIEW_RFA` (v4 bỏ điều kiện).
- File mã chết (không có import): `00.RFADetailOldVersion.tsx`, `01.RFAListOldVer.tsx`, `02.RFAListFilterFormOldVer.tsx`, `01.RFATodoListOldVer.tsx`; cờ `ENABLE_CURRENT_STEP_IN_LISTING`, `ISCASPER`, `ISSHOW_ORGANIZATION`, `RFARELATEDITEMS_ON_HEADER` chỉ còn dùng ở mã chết. Có thể bỏ qua.
- Modal `RFARecallModal` (thay bằng `RFARevokeModal` ở v4, luồng thu hồi đã có báo cáo riêng).
- `DigitalSignModal`, `digital-sign/*` (báo cáo ký số đã nêu).

### Chỉ có ở v4

- Server tính nút: `RequestButtonPolicy` (28 chính sách) và API `GET /requests/detail/button/:id`, `detail/workflow/:id`, `detail/workflow-rounds/:id`, `POST getById`, `check-status`.
- Bảng đã đọc: `request_users_viewed` và 4 API.
- Tab danh sách: Upcoming, Processed, Processing, AllRequest, WaitingForReimbursement; quick-filter theo cấu hình; reload qua websocket; cột chia sẻ; danh sách PM (chưa chắc dùng).
- Nhân bản có hộp thoại và `CLONE_REMOVE_FIELDS`.
- Tạo phiếu từ phiếu: `createDMS`, `urlCreateAPI`, `urlGetRequestType`, `condition.workflow`, `pickAdditionalForGenCode`, `create-rfa-from-rfa-other-site`, `sync-file-from-request-approved-other-site`.
- Đơn đặt hàng VPP (`VPPOrderCard`, `ID_REQUEST_TYPE_STATIONERY_ORDER`, `has-order-stationery`), thanh toán (`change-payment-status`), mượn trả tài liệu, `update-position-sign`.
- Tải file lên DTR, xuất Word, chọn mẫu in theo tên, merge field xuất mới.
- Mở phiếu bằng URL: `REQUEST_TYPE` (tạo với loại cho sẵn), `RFA_CREATE`, `activeTab`.
- `disableWith`, `disableWithDepartments`, `groupAdmin`, `presentationCode` và các field khác ở loại/nhóm phiếu; thùng rác cho mẫu và loại.
- Điều kiện `block-cancel-in-step`, quyền `runningCopyStep`, `runningRevokeCurrentTaskMode`, `configCopyStepModeInvoke`.
- Cache đếm sidebar 30 giây.

### Chưa chắc / chưa đọc

- `createRFA` v4 lọc `additional` thay vì `dataGencode` (có thể là lỗi hoặc chủ ý, chưa chạy thử).
- `RelatedItemEntity.autoCreate` không có ở core-entity v4 nhưng code v4 vẫn ghi `autoCreate: true`. Chưa kiểm cách MikroORM xử lý.
- FE v4 có dùng `status` trong liên kết phiếu hay không (đã bỏ ở BE v4).
- `02.rfa-listing-for-pm`: không thấy hằng `RFA_URLS.*_FOR_PM` và route nên chưa rõ có chạy.
- `getButtonDetail` ở BE v4 có ai gọi không (FE rfa v4 chưa gọi).
- `SearchList` (07.search) và `02.todo`/`02.todoForPm`: chỉ kiểm phần `format`/sort, không đọc hết. `request.dal` đã có báo cáo riêng.
- `presentationCode` chỉ thấy trên giao diện cài đặt loại phiếu, chưa thấy BE dùng.
- Các modal chi tiết (`SharedModal`, `ExternalShareModal`, `TransferModal`, `StampModal`, `SyncDR*`, `UploadDataroom`, `MainDocHistoryModal`, `DigiSignStatusModal`): chênh lệch dòng nhiều nhưng không đọc logic từng modal (nhiều phần chỉ là định dạng và đổi i18n mặc định).
- `request-car`, `request-meeting`, `hand-over`, `office-support` (phiếu đặt xe, họp, bàn giao) không thuộc phạm vi phiếu lõi, không đọc.
- Báo cáo trên đọc diff bỏ qua khoảng trắng, một số chênh lệch nhỏ (đổi `paginate` sang `findAll`, populate theo `fields`) coi là tối ưu hiệu năng, không ghi chi tiết.


---

## RFA: Thiết lập và cấu hình

Phạm vi: màn thiết lập (FE `pages/06.setting`), cấu hình quy trình (`08.workflow-config`, `09.workflow-stage`), backend `libs/rfa` (workflow-setting, workflow-rule, request-type, request-category, form-template, proposal-document-template, eform-setting, listing-config, export-setting, delegation-setting, hand-over, on-leave), phần lõi user/group/department/role/app-setting/workshift ở `00.core*`, và danh sách cờ app setting. Không lặp phần xử lý quy trình, tính người duyệt, ký số (đã có báo cáo riêng).

Cách đọc: đã đọc code diff thật (`git diff --no-index -w`), không chạy thử. Nhãn: **[DOJI]** = commit `deploy/doji` từ 2024-10-08 (đã kiểm `git log`), **[V4]** = v4 làm thêm/viết lại, **[?]** = chưa kiểm được nguồn.

### Tóm tắt

- v4 là tập mở rộng của v35 ở phần thiết lập: mọi mã app setting backend của v35 (229 mã `APPSETTINGS_CODE`) đều còn ở v4, v4 thêm 54 mã backend và khoảng 140 mã frontend; mô hình cấu hình bước (`IJsonWorkflowConfig`) của v35 là tập con của v4 (chỉ đổi `jumpSetting_approved/returned` từ chuỗi sang mảng).
- **Vòng đời dữ liệu thiết lập đổi hẳn.** v35 chỉ có "xoá mềm" (`deleted:true`, không kiểm tra) ở hầu hết danh mục, riêng tài liệu mẫu có thêm Draft/Published/Archived. v4 thống nhất 3 trạng thái: **Hoạt động / Dừng hoạt động (`deleted:true`) / Xoá vĩnh viễn** (xoá thật + đẩy vào thùng rác `RecycleBin`), có endpoint `active-*`, `deactive-*`, `delete-*`, `check-can-delete-*` và chặn xoá khi đã có dữ liệu tham chiếu (quy trình, nhóm yêu cầu, loại yêu cầu, user, group, phòng ban, e-form, tài liệu mẫu).
- **Org chart, Groups, Users chuyển sang `frontend-admin` (07.admin)**, route RFA `RFA_SETTING_ORG_CHART/GROUPS/USER` không còn trong `RFA.tsx` của v4 (bản sao trong `frontend-rfa` là mã chết). Quyền vào chuyển sang `AccessAdminPage`/`ManageOrganizationStructure`. Role Doji chỉ có `ManageUser`, `ManageGroup` có thể mất menu (theo `logic-diff.md`, chưa chạy thử).
- Mất ở v4 trong nhóm user/group/org: chọn "tài khoản tạo trên AD" (user nháp `syncStatus='draft'`), nút "Thêm người dùng" ngay trên cây tổ chức [DOJI 92488], cờ `DISABLE_UPDATE_HOD_ORCHART`/`IS_SHOW_IMPORT_EXCEL`, xoá user khỏi nhóm bằng Excel, cột "Job level" khi xuất Excel user [DOJI] (chưa chắc).
- Thêm ở v4: người dùng kiêm nhiệm/chuyển phòng ban/đổi quản lý trực tiếp, import có bước "so sánh dữ liệu" (`compare-data-import`) cho user/group/phòng ban/role/app setting/reference/i18n/on-leave, tài khoản ký số nội bộ/VNPay trong màn user, app setting có kiểu dữ liệu (STRING/NUMBER/BOOLEAN/DATE/JSON).
- Cấu hình quy trình v4 thêm: SLA theo quy tắc (`slaMode`/`slaRules`), chuyển bước theo quy tắc (`stepJumpRules`, đích `END_PROCESS`, `RETURN_REQUESTER`), nhiều bước đích (`jumpSetting_*` là mảng, `approved_extra/return_extra`), tuỳ chỉnh nhãn/nút từng hộp thoại (`settingButton`, nhãn EN), dừng/tiếp tục phê duyệt (`updateMode`, `supplementaryRequestHandlingMethod`), cách tính thời gian xử lý, thiết lập ECM (mượn/trả, lưu trữ), tích hợp API/webhook (`settingIntegration`), kiểm tra điều kiện (`settingAllowValidate`), validate điều kiện quy tắc ở backend.
- Chuyển nghĩa đáng chú ý khi merge: ủy quyền theo loại yêu cầu/quy trình đổi từ `OR` sang `AND` (v4 chặt hơn); `getData` loại yêu cầu bỏ lọc theo tổ chức (pnl) và trạng thái xuất bản; `activeRequestCategories` ở v4 đặt các loại yêu cầu con thành `deleted:true` (có vẻ lỗi, xem phần chi tiết).
- Mã Doji chưa/không còn đọc ở v4: `ACTIVE_CHECKBOX_TODO`, `OLD_DASHBOARD_RFA`, `EXPORT_EFORM_MERGE_FIELD_CONFIG` (không còn ở enum v4 lẫn mã), `RFA_SHOW_RECALL_BUTTON`, `SHOW_BTN_IN_SUGGESTION_GROUP_PEOPLE_PICKER`, `EXTEND_DEADLINE_URGEN`, `TMS_ICON_CLOCK_NOT_LATE` (xem bảng cờ).

### Bảng chức năng/màn thiết lập

| Chức năng | Trạng thái | v35 làm gì | v4 làm gì | Nhãn | Hệ quả khi merge |
|---|---|---|---|---|---|
| Quy trình (workflow-setting) danh sách | ĐỔI + THÊM | Lọc theo từ khoá/nhóm/tổ chức; xoá = `update({deleted:true})`; `DELETE /:id` | Lọc theo nhóm yêu cầu (tính cả quy trình nằm trong quy tắc của loại thuộc nhóm đó), bộ lọc Hoạt động/Dừng, sắp xếp mặc định theo ngày tạo, cột người sửa; `POST deactive-workflow-setting`, `active-workflow-setting`, `delete-workflow-setting`, `deleted-in-table-mongodb`; dừng thì gỡ quy trình khỏi các quy tắc chọn quy trình; xoá vĩnh viễn bị chặn nếu đã có phiếu dùng (`workflow.config.idTemplate`), tạo index ngầm; ghi thùng rác | V4 | FE v35 gọi `DELETE /:id` vẫn chạy nhưng không có kiểm tra tham chiếu; không có màn dừng/hoạt động |
| Quy trình: tạo/sửa (validate) | THÊM | Joi `config: Joi.object()` | Joi kiểm tra từng điều kiện của `rulesSelectApprover`, `slaRules`, `stepJumpRules` phải đủ trường, toán tử, giá trị (BETWEEN cho phép thiếu 1 đầu); lỗi trả 400 | V4 | FE v35 gửi điều kiện rỗng sẽ bị 400 |
| Quy trình: đổi phòng ban kiêm nhiệm của người duyệt | THÊM | Không có | `POST change-approve-with-dep-infor` (quyền `ManageUser`) cập nhật `approverWithDepInfos.selectedDepartment` trong quy trình khi user đổi phòng kiêm nhiệm (gọi từ `updateUser` ở core) | V4 | Cần cả FE admin lẫn core v4 |
| Quy tắc chọn quy trình (workflow-rule) | ĐỔI | Khớp theo `pnl` của người dùng + loại yêu cầu; `applyRule` trả `ApplyRuleV2Result{settings, defaultSettings}`; keyword không escape | Khớp theo `request.requestType` trực tiếp; `applyRule(payload, isCheckPnl, idWfSetting)` lọc theo quy trình mặc định; biểu thức điều kiện dùng `buildExpressionParser` và bọc try/catch (lỗi => điều kiện sai); keyword tìm không dấu (`buildAccentInsensitiveRegex`); thêm `POST findAll`; FE: điều kiện chọn người (PeoplePicker), phòng ban (DepartmentPicker), `DATETIMEORIGIN`; mở thẳng từ tab Quy trình của loại yêu cầu | V4 | Kiểu trả về `applyRule` đổi: FE/BE phải đồng bộ; v35 `ApplyRuleV2Result` không còn ở v4 [?] |
| Nhóm yêu cầu (request-category) | THÊM | Xoá mềm `deleted:true` không kiểm tra | `deactive-categories` (dừng luôn các loại yêu cầu con), `active-categories`, `check-can-delete-categories` (không còn phiếu thuộc nhóm hoặc loại con), `delete-categories` (xoá nhóm + loại con, ghi thùng rác), tự sinh `itemOrder` khi tạo, trường `groupAdmin` (nhóm quản trị), giới hạn dung lượng file (`MAX_SIZE_FILE_REQUEST_CATEGORY_SETTING`) | V4 | `activeRequestCategories` v4 đặt loại yêu cầu con `deleted:true` (xem Chi tiết) |
| Loại yêu cầu (request-type) | THÊM + ĐỔI | `getData` lọc theo `pnl`, `pnls`, `publishingStatuses`; sửa/xoá qua update | `getData` bỏ lọc theo tổ chức/trạng thái xuất bản, lọc `deleted`, tìm theo code/prefix/title, sort đa cột; `deactive/active/delete-request-type` (xoá bị chặn nếu đã có phiếu), `check-exist-export-template-name` (trùng tên mẫu xuất theo hướng giấy), `findAll`; trường mới: `disableWith`, `disableWithDepartments` (ẩn loại với user/nhóm/đơn vị), `userGroupRequester`, `userGroupNeedShareWithRequester`, `groupAdmin`, `folderSyncDTR`, `fileFormatMainDocument/Attachment`, `presentationCode`/`allowChangePresentationCode`, `applyPermissionChangeRequester`/`permissionChangeRequester`, `autoApproveRequestToCancel`; màn chi tiết tách tab Chung/Biểu mẫu/Phân quyền/Quy trình/Tích hợp; `getActiveRequestTypes` loại những loại bị `disableWith*` với người dùng và nhận `rqTypeQuery` | V4 | v35 màn lọc theo tổ chức/xuất bản không còn tác dụng ở BE v4 |
| E-form (form-template) | THÊM | Danh sách + chi tiết, xoá/sửa qua update | `getData` phân trang server, `deactive/active/delete-form-template`, `deleted-in-table-mongodb(id,isStop)` (dừng hoặc xoá, đồng thời gỡ e-form khỏi `eforms` của các loại yêu cầu), preview card + preview code, `findAll` | V4 | |
| Cấu hình e-form (eform-setting) | THÊM | Chỉ thực thể cơ bản | Thêm `mappingRules` (ánh xạ id sang text khi tích hợp), dùng ở `integration.service` | V4 | |
| Mẫu tài liệu (proposal-document-template) | ĐỔI | Vòng đời Draft / Published / Archived (nút Đăng, Lưu trữ, Về nháp trên danh sách) | Hoạt động / Dừng / Xoá: `deactive/active/delete-document-template`; dừng hoặc xoá thì gỡ mẫu khỏi loại yêu cầu đang dùng; vẫn gán `status:Draft` khi lưu (tồn dư) | V4 | Mất khái niệm Published/Archived |
| Mẫu xuất dữ liệu e-form (export-setting) | THÊM | Không có thực thể; Doji dùng app setting JSON `EXPORT_EFORM_MERGE_FIELD_CONFIG` (theo `templateId` rồi theo tên bước) để gộp `completedDate_step…`, `completedBy_step…`, `sign_step…` | Thực thể `export-settings` (theo loại yêu cầu + `uuid` mẫu xuất): ánh xạ `fieldMerge` sang giá trị kiểu `field`/`table`/`function`, kiểu bảng (font, màu, tự đánh số); `POST /`, `PUT`, `GET detail/:requestTypeId/:uuid` (quyền `ManageRequestType`); FE `ExportDataSettingsModal`; chữ ký/ngày duyệt theo **uuid bước** nhờ `EXPORT_E_FORM_FOLLOW_UUID` + `FILTER_STEP_UUID_EXPORT_EFORM` | V4 (thay thế [DOJI 91809]) | Cách cấu hình khác hẳn: bước chọn theo uuid thay vì tên; cần chuyển cấu hình Doji sang export-setting |
| Listing-config (cấu hình danh sách/sidebar) | ĐỔI NHẸ | Entity trong `libs/rfa` | Entity chuyển lên lõi; validation thêm `selectFields`, `populateFields`; quyền do `ListingConfigPermissionService` (theo `logic-diff.md`) | V4 | |
| Ủy quyền (workflow-delegation-setting) | ĐỔI logic | Một cài đặt ủy quyền khớp khi `checkForType \|\| checkForSetting` (loại yêu cầu HOẶC quy trình) | `checkForType && checkForSetting` (phải khớp cả hai nếu cả hai đều được cấu hình); gửi mail ủy quyền không chờ (`await` bỏ); batch SharePoint gom theo site, cache client SP; dùng `count/findAll` | V4 | Ủy quyền cấu hình cả loại và quy trình sẽ hẹp hơn |
| Org chart | CHUYỂN + THÊM | `OrgChart` trong rfa: cây phòng ban, kiểm tra `checkDepartmentHaveUsers`, `softDeleteDepartment`, import Excel phòng ban, cờ `DISABLE_UPDATE_HOD_ORCHART`, `IS_SHOW_IMPORT_EXCEL`; [DOJI] nút "Thêm người dùng" mở `UserDetail` ngay tại phòng ban | Trong admin: `check-can-deactive/delete-department`, `deactive/active/delete-department`, `add/update-department-detail`, chuyển phòng ban (`transfer-department`), gán user sang phòng ban mới, thêm người kiêm nhiệm, chuyển user từ phòng khác, đổi quản lý trực tiếp (`change-direct-manager`), thêm/gỡ nhóm vào phòng ban, import phòng ban/user vào phòng ban kèm `validateImport*` + modal xác nhận, cây dựng bằng `get-data-dep-org-chart-render`; quyền `ManageOrganizationStructure` | V4 + [DOJI] mất | Không thấy nút "Thêm người dùng" ở org chart v4 admin; cờ HOD không còn đọc |
| Nhóm người dùng (groups) | CHUYỂN + ĐỔI | Xoá nhóm: chặn nếu còn user trong nhóm, nếu không `deleted:true`; import Excel xoá user khỏi nhóm; import nhóm SharePoint | `check-can-deactive/delete-groups` (đối chiếu quy trình, task, phiếu, e-form, loại yêu cầu...), `deactive/active/delete-groups`, `add-or-update-group`, `add-users-to-groups`, `delete-users-out-groups` (thao tác trên danh sách, không còn modal Excel), import có `compare-data-import`, `find-all-department-of-group` | V4 | v35 xoá user khỏi nhóm bằng Excel bị bỏ |
| Người dùng (users) | CHUYỂN + THÊM | Danh sách, chi tiết, import/export Excel (Doji: bool true/false/rỗng, thêm cột Job level, user nháp AD); xoá = `update({deleted:true, groups:[]})` không kiểm tra; modal tạo tài khoản chữ ký | `check-can-deactive-users` (còn task chờ xử lý hoặc là người duyệt trong quy trình), `check-can-delete-users` (còn phiếu, loại yêu cầu, e-form, tài liệu...), `deactive-users` (`deleted:true`, `groups:[]`, đồng bộ SharePoint), `active-users`, `delete-users` (xoá thật user + principal, thùng rác), thẻ phòng ban kiêm nhiệm, thẻ ký số (nội bộ `ENABLE_INTERNAL_ACCOUNT`, VNPay `ENABLE_VNPAY_ACCOUNT`, chứng thư số), `ENABLE_MANAGE_USER_NOT_IN_AD` (tạo user ngoài AD), `HIDE_USER_DETAIL_TYPE_SELECT`, avatar DocLib, import có `compare-data-import` | V4 | Mất chọn user nháp AD; xem chi tiết |
| Vai trò (roles) | ĐỔI | `import-excel-roles`, lịch sử role | `new-import-excel` (xem trước thay đổi, xác nhận), `get-all-roles`, `remove-roles`, modal lịch sử/so sánh thay đổi (`DisplayChange`), danh sách quyền theo vai trò, quyền báo cáo mới (`ViewAllBusinessTripReport`, `ViewAllKPIEvaluationReport`, `ViewAllWorkConfirmationReport`, `ViewITTicketReport`) | V4 | Role Doji thiếu quyền mới (`AccessAdminPage`...) |
| Cài đặt ứng dụng (app-settings) | THÊM | Chuỗi thuần, import Excel ghi thẳng, phân trang | Có kiểu dữ liệu STRING/NUMBER/BOOLEAN/DATE/JSON (trình soạn JSON), sắp xếp, xoá có xác nhận, import có `compare-data-import` + `INDEX_ROW_NEED_IMPORT_APP_SETTINGS`, `get-one`, `android-version`, `ios-version`, `check-animation-loading-enabled`; cờ phân trang đổi `SIMPLE_PAGINATION_IN_REPORT` sang `SIMPLE_PAGINATION` (cờ cũ vẫn còn trong enum, v4 dùng 18 nơi) | V4 | |
| Ca làm việc (workshift) | ĐỔI | Ca theo tổ chức (`pnl`), có ngày nghỉ; `getDueDate(pnl, hours)`, `getEndDate(pnl,...)`, `getRemindDate(pnl,...)` | Ca theo `department` + `principals` (người/nhóm áp dụng), bỏ tham số pnl; `MIN_REMAIN_MINUTES_WHEN_OVERDUE = 30`; thêm `get-actual-end-date-report-complete`; FE: ca sáng/chiều/tối/đêm, ngày làm việc/buổi, validate bắt buộc giờ | V4 | Dữ liệu ca v35 (theo pnl) cần migrate; công thức hạn xử lý đổi (đã thuộc báo cáo quy trình) |
| Bàn giao (hand-over) | THÊM LỚN | Chỉ `change-approver`, `paginate` (service 124 dòng) | Service 1.384 dòng: `get-data`, `from-users`, `requests`, `preview-change-approver-requests`, `change-approver-specified-requests`, `change-requester`, `change-workflow`, `preview-change-workflow`, `workflows`, `share-requests`, `:id/touch`, thêm `hand-over-history`; FE thêm modal tạo/chi tiết/lịch sử, tab quy trình và nhóm/vai trò; cờ quyền `CanAccessHandOver` | V4 ([DOJI] đã có cờ quyền trong 92281 nhưng không dùng thêm) | Ảnh hưởng quy trình đã chạy (đổi người duyệt hàng loạt, ký) |
| Nghỉ phép (on-leave) | THÊM | Không có | Màn `22.on-leave` (route `RFA_SETTING_ONLEAVE`): số ngày phép còn lại theo người và tháng, import Excel có `compare-data-import`, quyền `ManageOnLeave`, API `get-remainingDays` dùng cho trường e-form (`GET_REMAININGDAYS_USER`), cột `SHOW_COLUMN_ON_LEAVE` khi xuất | V4 | Cần quyền mới `ManageOnLeave` |
| Danh mục tham chiếu (reference-data) | ĐỔI | `paginate`, `import-excel-reference` | `get-data` phân trang server, `find-one`, `findAll`, `compare-data-import`, `get-data-stationary`, `get-list-data-filter-dms`; xuất Excel; mẫu import tải từ SharePoint (`SITE_RELATIVE_URL_TEMPLATE_IMPORT_EXCEL_REFERENCE_DATA`) | V4 ([DOJI 101552] chủ yếu định dạng/ cấu trúc lại danh sách [?]) | |
| Song ngữ (bilingual/i18n) | ĐỔI NHẸ | `importExcel` | thêm `compare-data-import` và `import-excel`, `INDEX_ROW_NEED_IMPORT_I18NS` | V4 | |
| Mẫu email quy trình (workflow-email) | ĐỔI NHẸ | `get-data`, `get-data-by-code` | thêm `get-all-email-template`; BE v4 có `workflow-send-email` (`send-mail-approver`, `send-mail-for-driver`) | V4 | |
| Phòng dữ liệu (data-rooms), Pnl (03.Organization), Activity logs, Company stamp | KHÔNG ĐỔI / ĐỔI NHẸ | CRUD cơ bản | Gần như giữ; company stamp, filter app-setting/bilingual/reference giữ nguyên (file `same`); v4 thêm `DISABLE_ACTIVITY_LOG_IN_SIDEBAR_SETTING` | | |
| Cấu hình quy trình: SLA (08.workflow-config) | THÊM | Thời hạn cố định mỗi bước (`dueDate`, `slaHour` ở modal Thêm bước) | `slaMode: 'predefined' \| 'rule-based'`; `slaRules[]` (điều kiện, `slaValue` giờ) với `SlaRuleDetail`; `processingTimeCalculationMethod` (tính cả/loại trừ/tính lại thời gian chờ cung cấp thông tin); `changeDeadlineRequestToChange`, `requestToChangeDuedate` | V4 | Cần FE+BE v4 (backend validate `slaRules`) |
| Cấu hình quy trình: chuyển bước (step-jump) | THÊM | `StepJumpSetting`: `jumpSetting_approved/returned` là 1 bước (chuỗi) | Mảng bước đích, `approved_extra/return_extra`, `return_requester_returned`, `stepJumpRules[]` (điều kiện, `action` approved/rejected/returned/keep_decision/request_to_update/resume, `targetStepUuid` hoặc `END_PROCESS`, `RETURN_REQUESTER`, `emailTemplate`, `customStatus`, `keepDefaultStatus`, `percentComplete`); `emailSetting_resume`, `status_resume` | V4 ([DOJI 96942] sửa lỗi chuyển bước ở FE `99.WorkflowStage`, đã có ở v4) | Dữ liệu v35 (chuỗi) cần đọc được dưới dạng mảng |
| Cấu hình quy trình: nút/hộp thoại | THÊM | Nhãn nút cơ bản | `settingButton` theo từng nút (phê duyệt, từ chối, trả lại, bổ sung, hỗ trợ, bảo lưu, quyết định, tạo bản sao): tắt upload, bật chia sẻ, ẩn ô ý kiến, bắt buộc ý kiến; nhãn EN; `hiddenPopupApproved`; `hideApproverStep`; modal `SettingInterfaceApprovalModal` | V4 | |
| Cấu hình quy trình: dừng/tiếp tục, bổ sung | THÊM | Không có | `updateMode` (`stop-approval`, `stop-with-user-request-update`, `resume-approval`), `supplementaryRequestHandlingMethod`, theo bước trên/dưới | V4 | Logic xử lý ở báo cáo quy trình |
| Cấu hình quy trình: tích hợp/webhook/validate | THÊM | Không có | `settingIntegration` (`apiStarts`/`apiCancels`, `apiConfig`), `INTEGRATION_METHOD_WHEN_APPRVOAL_IS_COMPLETED` (kafka/rabbitmq), `API_CONFIG_WHEN_ACTION`, `WEB_HOOKS_AFTER_REQUEST_INTEGATION_ECM_COMPLETE`; `settingAllowValidate` + `ENABLE_CONFIG_CHECKBOX_VALIDATE_ACTION` | V4 | |
| Cấu hình quy trình: ECM | THÊM | Không có | `WorkflowConfigStepSettingECM`: vị trí lưu trữ (import/cập nhật), mượn/trả (xuất kho, gia hạn, nhắc, kiểm tra thời gian, tài liệu đang mượn/đã trả), cờ `ENABLE_ECM_SETTINGS` | V4 | Chỉ bật khi dùng ECM |
| Cấu hình quy trình: người duyệt trống từ bước 2 | THÊM | Không có | `ALLOW_EMPTY_APPROVER_FROM_STEP2` + `needToReselectApprover`: cho lưu quy trình khi bước từ 2 chưa có người duyệt, người trình chọn lại | V4 | Phần tính người duyệt xem báo cáo riêng |
| Cấu hình quy trình: phạm vi sử dụng | THÊM | `UsedByDepartmentAndUserGroup` | `usedByDepartments`, `usedByUserOrGroup`, `dontUsedByUserOrGroup`, `limitApproverByRole` | V4 | |
| Cấu hình quy trình theo phiếu (09.workflow-stage) | KHÔNG ĐỔI về nghiệp vụ, v4 ôm trọn bản sửa Doji | Thêm bước/xoá/sao chép bước đang chạy; hiện thời hạn | Giữ; [DOJI 117452] chỉ bắt nhập hạn khi bước có quyền `configStepDuedateModeDisplay` (có ở v4); [DOJI 96942] (`firstTask` khi RETURNED) có ở v4; thêm `runningCopyStep`, `NUMBER_OF_STEPS_TAKEN`, `modeBrief` | | Không mất |

### Bảng cờ cấu hình (app setting)

Tổng kết đối chiếu: enum FE `AppSettingCode` v35 540 mã, v4 678 mã; enum BE `APPSETTINGS_CODE` (`libs/rfa/consts`) v35 229, v4 283. Chỉ-v35 FE: 3 mã (đều ở module AM, không thuộc rfa). Chỉ-v35 BE: 0 mã. Bảng gồm mọi cờ chỉ-v35 và cờ "đã khai báo ở cả hai nhưng v4 không còn đọc" (do Doji dùng), rồi các cờ chỉ-v4 liên quan thiết lập.

| Cờ | Chỉ ở | Điều khiển gì | Ghi chú |
|---|---|---|---|
| `RFA_SHOW_RECALL_BUTTON` | v35 (FE) | Hiện nút thu hồi (recall) ở thanh nút phiếu; chỉ frontend kiểm | [DOJI 90736, 2025-03]. v4 thay bằng revoke (`TASK_REVOKE`, `revoke-workflow`), không dùng cờ này; mã không còn trong enum v4 |
| `EXTEND_DEADLINE_URGEN` | v35 (FE, AM) | Số giờ mặc định khi gia hạn công việc "gấp" (`dayjs().add(x \|\| 24,'hour')`) ở chi tiết assignment | Thuộc module AM, ngoài RFA; v4 có `ENABLE_FEATURES_EXTEND_DEADLINE` [?] không tương đương hoàn toàn |
| `TMS_ICON_CLOCK_NOT_LATE` | v35 (FE, AM) | Đổi nền/biểu tượng đồng hồ thời hạn khi chưa trễ ở `DueDateRender` | [DOJI 88466, 2025-02]; ngoài RFA; v4 bỏ hẳn mã |
| `ACTIVE_CHECKBOX_TODO` | v35 dùng; v4 chỉ khai báo, không còn đọc | Bật cột checkbox chọn nhiều ở danh sách "Cần xử lý" (ngoài mobile) | v4 thay bằng `ENABLE_TODO_APPROVE_MULTIPLE` + `SHOW_TABLE_CHECKBOX_FOR_PATHS`. Mất nếu giữ cờ cũ |
| `OLD_DASHBOARD_RFA` | v35 dùng; v4 chỉ khai báo | Bật giao diện dashboard RFA cũ (`isOldDashboard`) | v4 dùng `DASHBOARD_RFA_VERSION` (chuỗi phiên bản) |
| `ENABLE_ONLY_CLONE_MAINCONTENT_RFA` | cả hai khai báo; v35 dùng ở BE | Khi clone phiếu chỉ nhân bản nội dung chính (BE `request.service.ts` v35) | v4 khai báo nhưng không đọc; v4 chuyển thành thuộc tính theo loại yêu cầu (`enableCloneOnlyMainContent`, `disableCloneWorkflow`) và `CLONE_REMOVE_FIELDS` |
| `EXPORT_EFORM_MERGE_FIELD_CONFIG` | v35 (chuỗi, đọc bằng `getSettingAsObject`, không có trong enum) | JSON: theo `templateId` e-form, từng bước theo tên (`stepName`) liệt kê trường gộp chữ ký/ngày/người duyệt khi xuất phiếu | [DOJI 91809]. v4 thay bằng export-setting + `EXPORT_E_FORM_FOLLOW_UUID`; chuỗi này không còn trong code v4 |
| `SHOW_BTN_IN_SUGGESTION_GROUP_PEOPLE_PICKER` | v35 dùng; v4 không đọc | Hiện nút chọn toàn bộ user trong nhóm ở PeoplePicker | [DOJI 05f0a95967]. v4 làm cách khác: `ENABLE_CHECKBOX_PEOPLE_PICKER`, `COUNT_WARNING_SELECT_ALL_USER_IN_GROUP` |
| `DISABLE_UPDATE_HOD_ORCHART` | v35 dùng ở org chart; v4 không đọc | Tắt sửa trưởng phòng trực tiếp ở cột user trên org chart | v4 bỏ cùng logic |
| `IS_SHOW_IMPORT_EXCEL` | v35 dùng 5 nơi (org chart các module); v4 không đọc | Hiện nút Import Excel ở org chart | v4 luôn dùng `INDEX_ROW_NEED_IMPORT_*` |
| `RECALL_TASK` / `TASK_RECALL` (hằng BE) | v35 (BE consts) | Mã hành động task thu hồi | v4 có `TASK_REVOKE` |
| `ENABLE_TODO_APPROVE_MULTIPLE`, `DASHBOARD_RFA_VERSION` | v4 | Phê duyệt nhiều phiếu từ danh sách / chọn phiên bản dashboard | thay cho 2 cờ Doji ở trên |
| `ALLOW_EMPTY_APPROVER_FROM_STEP2` | v4 | Cho phép bước từ 2 trở đi chưa có người duyệt khi lưu quy trình (kèm chọn lại khi trình) | BE + FE; xem phần cấu hình quy trình |
| `AUTO_APPROVE_WHEN_APPROVER_IS_REQUESTER_DESCRIPTION` | v4 | Nội dung mô tả khi tự duyệt vì người duyệt trùng người trình | Đi cùng `autoApproveWhenApproverIsRequester` (trong cấu hình bước) |
| `DEFAULT_CHECKED_SETTING_APPROVAL_MODAL`, `ENABLE_CONFIG_CHECKBOX_VALIDATE_ACTION` | v4 | Mặc định chọn sẵn và bật checkbox kiểm tra điều kiện trong modal thiết lập nút | `SettingInterfaceApprovalModal` |
| `ENABLE_ECM_SETTINGS`, `ENABLE_APPROVAL_DEPARTMENTS_IN_WORKFLOW_TAB` | v4 | Hiện khối thiết lập ECM và danh sách phòng ban duyệt trong tab quy trình | |
| `FIELDS_RULE_WORKFLOW` | v4 (`AppSettingCodeRFA`) | Danh sách trường được dùng làm điều kiện quy tắc người duyệt | FE |
| `DISABLE_STEP_CONFIG_RETURN_FOR_ADMIN` | v4 | Admin không thấy cấu hình bước khi trả lại | |
| `UUIDS_STEPS`, `UUID_STEP_RESTART_WORKFLOW`, `EXPORT_E_FORM_FOLLOW_UUID`, `FILTER_STEP_UUID_EXPORT_EFORM` | v4 | Nhận diện bước theo uuid cho xuất e-form, trình lại | Thay cho nhận diện theo tên (Doji) |
| `CLONE_REMOVE_FIELDS` (BE) | v4 | JSON mảng trường bị xoá khi clone phiếu | |
| `LIST_BUTTON_ENABLE`, `ORDER_BUTTON` (BE) | v4 | Danh sách và thứ tự nút chức năng hiển thị | `button.policy.ts` |
| `ENABLE_MANAGE_USER_NOT_IN_AD`, `ENABLE_INTERNAL_ACCOUNT`, `ENABLE_VNPAY_ACCOUNT`, `HIDDEN_VNPAY_DIGITAL_CREDENTIALS_SETTING`, `HIDE_USER_DETAIL_TYPE_SELECT`, `DOC_LIB_AVATAR_USER`, `SITE_SERVER_RELATIVE_AVATAR_USER` | v4 | Quản lý user ngoài AD, tài khoản ký số nội bộ/VNPay, ẩn ô chọn loại, nguồn avatar | Phần user ở admin |
| `INDEX_ROW_NEED_IMPORT_{USER,GROUP,DEPARTMENT,ROLE,REFERENCE_DATA,I18NS,APP_SETTINGS,ON_LEAVE}` | v4 | Số dòng bắt đầu dữ liệu của file Excel import | Thay cho dòng cố định |
| `SITE_RELATIVE_URL_TEMPLATE_IMPORT_EXCEL_*` (USER, DEPARTMENT, ROLE, REFERENCE_DATA, APP_SETTINGS, EMAIL, DOCUMENT_TYPE), `TEMPLATE_IMPORT_EXCEL_*_INFO` | v4 | Đường dẫn SharePoint của file mẫu Excel import | Thiếu cờ thì nút tải mẫu lỗi (chưa chắc) |
| `LIST_VALUE_MEAN_TRUE_IMPORT_EXCEL`, `LIMIT_COUNT_EXPORT_EXCEL`, `MAX_EXPORT_LIMIT_REPORT` | v4 | Giá trị được hiểu là true khi import; giới hạn dòng xuất Excel/báo cáo | |
| `ENABLE_GET_WORKSHIFT_EFORM`, `GET_REMAININGDAYS_USER`, `SHOW_COLUMN_ON_LEAVE` | v4 | Lấy ca làm việc, số ngày phép còn lại vào e-form; cột nghỉ phép khi xuất | Đi cùng ca làm việc, on-leave |
| `COUNT_WARNING_SELECT_ALL_USER_IN_GROUP`, `ENABLE_CHECKBOX_PEOPLE_PICKER`, `NOT_SEARCH_GROUP_SYSTEM_CREATED`, `PEOPLE_PICKER_EXPAND_DEP_BY_PARENT_HIERARCHY`, `ENABLE_PEOPLEPICKER_RECENT_CACHE` | v4 | Hành vi PeoplePicker (chọn cả nhóm có cảnh báo, ẩn nhóm hệ thống, mở rộng phòng ban theo cây, cache gần đây) | |
| `MAX_SIZE_FILE_REQUEST_CATEGORY_SETTING`, `ECM_INVALID_CHARACTER`, `ECM_INVALID_NAMES`, `ALLOW_DUPLICATE_FILE_NAME`, `FILE_FORMAT_DISABLE_PREVIEW`, `SUPPORTED_ONLYOFFICE_EXTENSIONS` | v4 | Giới hạn dung lượng theo nhóm yêu cầu, ký tự/tên file bị cấm, cho trùng tên, định dạng xem trước | |
| `CUSTOM_STATUS_CAN_RESUBMIT_CANCELLED_REQUEST`, `ENABLE_BTN_CREATE_VERSION_REQUEST_AUTO_CANCEL`, `OFF_MAIL_REQUEST_CANCELED`, `RETURN_DISABLE_EFORM`, `RFA_CAN_SEND_SHARE_MAIL`, `DISABLE_SEND_MAIL_BY_LOGIN_NAME`, `LIST_MAIL_ONLY_SEND_NOTIF`, `DISABLE_NOTIFICATION_WITH_APP` | v4 | Trình lại sau hủy, tạo phiên bản khi tự hủy, tắt mail khi hủy, khoá e-form khi trả, gửi mail chia sẻ, danh sách đăng nhập tắt mail, tắt thông báo app | Chủ yếu thuộc luồng xử lý |
| `UPCOMING_DUE_JOB_SEND_MAIL_BEFORE_HOURS`, `UPCOMING_OVER_DUE_JOB_SEND_MAIL_BEFORE_HOURS`, `CHUNK_SIZE_JOB_MAIL_NOTIFICATION_REQUEST_PROCESSED`, `DELAY_TIME_JOB_MAIL_NOTIFICATION_REQUEST_PROCESSED` | v4 (BE) | Tham số job nhắc sắp hạn/quá hạn và gửi mail đã xử lý | Ảnh hưởng job (đã nêu ở báo cáo job) |
| `API_ONLY_OFFICE`, `ENCRYPT_FILE_EXTENSIONS`, `TYPE_UPLOAD`, `TYPE_PREVIEW`, `SIZE_CHUNK_UPLOAD`, `UPLOAD_CONCURRENCY`, `CONCURRENT_CHUNK_UPLOAD`, `MAX_SIZE_UPLOAD_NORMAL`, `SPEED_UPLOAD_CONFIG`, `CUSTOM_API_PREFIX(_PATHS)` | v4 | Cấu hình tải lên/xem trước tệp, tiền tố API | Hạ tầng |
| `CONFIG_EXPORT_DISABLE_WATERMARK_QRCODE_BY_REQUESTTYPE`, `CONFIG_WIDTH_IMAGE_SIGN_IN_EXPORT_RFA`, `SIZE_SIGN_EXPORT_PDF`, `LIST_LOGIN_NAME_EXPORT_PDF_SIGN`, `ENABLE_SIGN_EXPORT`, `ENABLE_EXPORT_WITH_FOOTER`, `ENABLE_PREVIEW_WITH_WATERMARK_QR`, `RFA_ENABLE_PRINT_PDF`, `RFA_DOWN_LOAD_PDF_FILE_STATUS`, `RENDER_EXTEND_TEMPLATE_EXPORT_EFORM`, `EXPORT_EFORM_BY_FIELD`, `PADDING_BOTTOM_IN_EXPORT_HISTORY_*` | v4 | Xuất PDF/mẫu e-form: watermark/QR, kích cỡ chữ ký, chân trang, in, trạng thái cho phép tải | Liên quan export-setting |
| `AppSettingCodeRFA` (FE rfa v4): `LIST_PAGE_HIDDEN_{CATEGORY,REQUEST_TYPE,REQUESTED_DEPARTMENT,REQUESTED_STATUS,KEY_WORD}`, `HIDE_ATTACHMENT_REQUEST_TYPE_CODES_WHEN_CANCEL`, `HIDDEN_CONFIG_POSITION_REQUESTER`, `HIDDEN_DETAIL_ERROR_MESSAGE`, `HIDE_DASHBOARD_UPCOMING_BOX`, `IT_TICKET_CATEGORY_IDS`, `WARN_UNSAVED_WORKFLOW_CHANGES`, `VNPAY_SIGN_COUNTDOWN`, `NOTIFY_EXCHANGE_TAB_MENTION_ONLY`, `URL_VPP_CATEGORY`, `ID_CATEGORY_VPP`... | v4 | Enum FE riêng của rfa (v35 không có); ẩn bộ lọc danh sách, cảnh báo thay đổi chưa lưu, đếm ngược ký VNPay... | |
| `ENABLE_RFA_SEARCH`, `ENABLE_HIGHLIGHT_UNVIEWED_REQUEST`, `SCREENS_ALLOW_UNREAD_ONLY`, `ENABLE_REALTIME_LIST_RELOAD`, `ENABLED_REALTIME_SOCKET`, `DISABLE_ACTIVITY_LOG_IN_SIDEBAR_SETTING`, `MASTER_DATA_CACHED_INFOS`, `IS_BLOCK_MOBILE` | v4 | Tìm kiếm, tô đậm phiếu chưa xem, realtime, cache dữ liệu danh mục, chặn mobile | Hạ tầng/hiển thị |
| Các mã v4 khác (VPP, xe, họp, công tác, KPI, IT ticket, báo cáo) như `BUSINESS_TRIP_CATEGORY_CODE`, `KPI_EVALUATION_CATEGORY_CODE`, `WORK_CONFIRMATION_CATEGORY_CODE`, `ID_REQUEST_TYPE_ADVANCE`, `MONTHLY_SUPPLIES_REMINDER_CONFIG`, `BORROW_DOCUMENT_NEAR_DUE_DAYS`, `ECM_BORROWED_DOCUMENTS_PATH`... | v4 | Cấu hình loại phiếu đặc thù cho báo cáo công tác, KPI, xác nhận công việc, mượn tài liệu ECM | Chỉ liên quan khi dùng các nghiệp vụ đó |
| Toàn bộ 191 mã chỉ-v4 (FE+BE, đã gộp) | v4 | Bảng trên chỉ liệt kê nhóm liên quan thiết lập; phần còn lại là mã giao diện/thông báo/xe/họp/AM | Có thể xuất lại bằng cách so hai enum `AppSettingCode` và `APPSETTINGS_CODE` |

Không có cờ nào bị **đổi tên** hoàn toàn giữa hai bên theo đối chiếu giá trị chuỗi (mọi mã chung đều giữ nguyên giá trị). Có cờ **đổi nghĩa/thay thế**: `SIMPLE_PAGINATION_IN_REPORT` thành `SIMPLE_PAGINATION` ở app setting, `ENABLE_ONLY_CLONE_MAINCONTENT_RFA` sang thuộc tính loại yêu cầu, `ACTIVE_CHECKBOX_TODO` sang `ENABLE_TODO_APPROVE_MULTIPLE`, `OLD_DASHBOARD_RFA` sang `DASHBOARD_RFA_VERSION`, `DISABLE_EDIT_COMMENT/DISABLE_DELETE_COMMENT` (v4) song song với `COMMENT_EDIT_DISABLED/COMMENT_REMOVE_DISABLED` (cả hai tồn tại ở v4; chưa rõ mã nào đang được đọc).

### Chi tiết các chức năng đổi logic

**1. Vòng đời dữ liệu thiết lập (Hoạt động / Dừng / Xoá)**
- v35: xoá = `update({deleted:true})` từng bản ghi ở FE (loại yêu cầu, nhóm yêu cầu, quy trình, user `groups:[]`, nhóm chỉ chặn nếu còn user, phòng ban chặn nếu còn user). Tài liệu mẫu có thêm Draft/Published/Archived với 3 nút chuyển trạng thái.
- v4: mỗi danh mục có 3 thao tác ở BE. Dừng = `deleted:true` + `modified`; Hoạt động = `deleted:false`; Xoá = xoá thật + `recycleBinService.addAll` (ngoại lệ: user xoá thật cả `principal`). Kiểm tra trước khi dừng/xoá:
  - Quy trình: xoá bị chặn nếu có phiếu chưa xoá dùng `workflow.config.idTemplate`; dừng/xoá gỡ quy trình khỏi `settings` của quy tắc chọn quy trình.
  - Loại yêu cầu: `delete-request-type` trả `false` nếu còn phiếu thuộc loại đó.
  - Nhóm yêu cầu: `check-can-delete-categories` đếm phiếu theo nhóm hoặc loại con.
  - User/Group: `check-can-deactive-*` (còn task đang xử lý, là người duyệt trong quy trình, nằm trong thiết lập quy trình) và `check-can-delete-*` (thêm phiếu, loại yêu cầu, e-form `rfa/dms/am`, tài liệu `docs`, assignment).
  - E-form và tài liệu mẫu: dừng/xoá thì gỡ khỏi `eforms`/mẫu tài liệu ở các loại yêu cầu đang dùng.
- **Nghi vấn lỗi v4** (`request-category.service.ts`, `activeRequestCategories`): khi chuyển nhóm yêu cầu sang Hoạt động, câu lệnh cập nhật loại yêu cầu con dùng `$set: { deleted: true }` thay vì `false`. Nên các loại con vẫn dừng sau khi bật lại nhóm (hoặc sinh dữ liệu dừng nhầm). Chưa chạy thử; cần dev xác nhận.
- Các thông báo lỗi ở `activeWorkflowSetting`, `deactive/activeRequestType`, `activeFormTemplate` đều ghi "dừng hoạt động nhóm yêu cầu" (sao chép nhãn) nên log gây nhầm, không ảnh hưởng nghiệp vụ.
- Hệ quả merge: nếu giữ FE v35 trên BE v4, thao tác xoá vẫn chạy (`PUT deleted:true`) nhưng bỏ qua kiểm tra; ngược lại FE v4 trên BE v35 sẽ gọi các endpoint `deactive/active/delete/check-can-*` không tồn tại.

**2. User, Group, Org chart: chuyển sang admin**
- Vị trí và quyền: v35 route `/rfa/setting/org-chart|groups|users` trong `RFA.tsx`; v4 bỏ 3 route, màn nằm ở `frontend-admin/07.admin/pages/public/06.setting`; điều kiện vào `AccessAdminPage`, org chart cần `ManageOrganizationStructure`.
- User ngoài AD: v35 trong `UserDetail` khi tạo mới liệt kê user `syncStatus:'draft'` ("Tài khoản tạo trên AD") để chọn và kích hoạt (`syncStatus:'active', manualCreated:true`); `syncStatus` còn ở entity user, validation, `user.service` v35. v4 xoá trường `syncStatus` ở entity (không còn trong lõi), thay bằng cờ `ENABLE_MANAGE_USER_NOT_IN_AD` mở khối tạo/quản lý user ngoài AD (`createUserNotInAd`, `action-user-non-ad`...). Hệ quả: user nháp do job AD của Doji không còn cách chọn trên giao diện [?: chưa đọc job đồng bộ AD v4].
- Import/export user: v35 import trực tiếp (`importDataUsers`), [DOJI 91366] cột bool nhận `true`/`false`/rỗng ba trạng thái, export có cột "Job level" và "Allow Manage Signature" [DOJI]. v4 import qua `validateImportUserToDepartment` / `compareDataImport` / modal xác nhận lỗi, dòng bắt đầu theo `INDEX_ROW_NEED_IMPORT_USER`; chỗ đọc bool của `ImportExcelUserModal` v4 là `=== 'true' ? true : false` (không còn ba trạng thái); xuất Excel dựa trên danh sách cột cấu hình, không thấy `jobLevel` (chưa chắc).
- Kiểm tra xoá: v35 cho xoá hàng loạt không kiểm tra (đặt `deleted:true`, `groups:[]`); v4 có `check-can-deactive-users`, `deactive-users` (đồng bộ SharePoint, xoá nhóm), `active-users`, `check-can-delete-users`, `delete-users`.
- Ký số trong màn user: v35 `CreateSignatureAccountModal` + `digiSignAccountService.add/update/deleteSignAccount`; v4 tách thẻ `DigiSignUserCard` (chữ ký ảnh), `DigiSignInternalCard` (`createDigisignInternalAccout`), `DigiSignVnpayCard`, `DigiCertSettingForm`, cờ `ENABLE_INTERNAL_ACCOUNT`, `ENABLE_VNPAY_ACCOUNT`, `MANAGE_SIGNATURE`; API `update-digi-sign`. Chi tiết ký số xem báo cáo riêng.
- Org chart: v35 sửa user trong cây (cột HOD bị khoá nếu `DISABLE_UPDATE_HOD_ORCHART`), [DOJI 92488] mở `UserDetail` từ phòng ban. v4 chuyển sang mô hình thêm kiêm nhiệm/chuyển phòng, `departmentInfo` trên user, `changeDirectManager`, `assignUsersToNewDepartment`, tạo/sửa `add/update-department-detail`; không thấy nút thêm user nhanh theo kiểu Doji.
- Group: v35 chặn xoá nhóm còn user rồi `deleted:true`; xoá user khỏi nhóm bằng file Excel (`importExcelDelUserInGroup`). v4 dùng `delete-users-out-groups` và danh sách thành viên (`UserListCard`), thêm `add-or-update-group`, import có so sánh, `find-all-department-of-group`.

**3. Cấu hình quy trình (08.workflow-config)**
- Mô hình dữ liệu bước v4 chỉ mở rộng, không bỏ trường nào của v35. Điểm duy nhất đổi kiểu: `jumpSetting_approved/returned` từ `string` sang `string[]`. Cần đọc tương thích khi dữ liệu v35 vào v4 (FE v4 phải chấp nhận chuỗi cũ; chưa kiểm).
- Lưu và validate: FE `validateClauses`/`isClauseValueEmpty` chặn điều kiện rỗng khi lưu quy tắc; BE `validateRuleClauses` lặp lại ở Joi tạo/sửa `workflow-setting` (400 nếu rỗng). v35 không có kiểm tra nào.
- SLA: `slaMode` mặc định `'predefined'` (dùng `dueDate` cố định mỗi bước); `rule-based` dùng `slaRules`. Thêm bước/copy bước cũ dùng `stepSLA_above/below`.
- Chuyển bước: `StepJumpRule.action` gồm approved, rejected, returned, keep_decision, request_to_update, resume; đích `END_PROCESS` hoặc `RETURN_REQUESTER` hoặc uuid bước; `percentComplete` cho trường hợp đồng thuận.
- Thiết lập hộp thoại: `settingButton` khoá/mở upload, chia sẻ, ý kiến theo từng nút, cộng nhãn song ngữ; các trường `disableCommentWFActions`, `disableShareWFActions`, `wfActionToDisableUpload`, `ignoreApprover` ở loại yêu cầu vẫn còn ở cả hai.
- Quyền xem cấu hình bước theo phiếu: [DOJI 117452] giữ nguyên ở v4.

**4. Mẫu xuất e-form (thay Doji bằng export-setting)**
- v35 dùng app setting `EXPORT_EFORM_MERGE_FIELD_CONFIG`, tìm bước theo **tên** (`stepName`, lấy `stepWorkflow` lớn nhất) để đặt `completedDate_step…`, `completedBy_step…`, `sign_step…` chỉ khi task `APPROVED`.
- v4: khi `EXPORT_E_FORM_FOLLOW_UUID` bật, mọi bước đã `APPROVED/AUTO_APPROVED` sinh `completedDate_step_<uuid>`, `completedBy_step_<uuid>`, `jobTitle_completedBy_step_<uuid>`, `sign_step_<uuid>` (nhiều người cùng bước được gom thành nhóm); mapping trường mẫu theo loại yêu cầu nằm ở `export-settings`.
- Hệ quả: tên trường trong mẫu Word Doji (theo tên bước) không tự khớp; cần dựng lại mẫu theo uuid hoặc giữ nhánh cũ.

**5. Ủy quyền**
- Đổi `||` sang `&&` trong `getValidSettings`: v35 coi cài đặt khớp nếu loại yêu cầu HOẶC quy trình khớp; v4 yêu cầu khớp cả hai (khi một trong hai không được cấu hình, vế đó mặc định đúng). Người dùng đã ủy quyền theo quy trình mà phiếu khác loại sẽ không còn khớp.

**6. Workshift**
- Ca theo tổ chức (pnl) thành ca theo đơn vị và người/nhóm (`principals`); hàm tính hạn bỏ tham số pnl và có ngưỡng `MIN_REMAIN_MINUTES_WHEN_OVERDUE = 30`. Cần dữ liệu ca v4; v35 ca theo pnl không tự map (chưa thấy script).

**7. Loại yêu cầu: bộ lọc**
- `RequestTypeService.getData` v35: bắt buộc lọc `pnl ∈ listPnls`, hỗ trợ `pnls`, `publishingStatuses`; v4: không lọc theo pnl/status, lọc `deleted`, sort tuỳ ý, phân trang tuỳ chọn. Người quản trị nhiều tổ chức trước đây chỉ thấy loại của tổ chức mình, nay thấy tất cả (chưa kiểm phía quyền).

### Chỉ có ở v35 (có thể mất)

- Mô hình Draft / Published / Archived cho tài liệu mẫu (nút Đăng, Lưu trữ, Về nháp).
- Chọn "Tài khoản tạo trên AD" (user nháp) khi tạo user; trường `syncStatus` ở entity/validation user.
- Nút "Thêm người dùng" trên cây tổ chức [DOJI 92488]; cờ `DISABLE_UPDATE_HOD_ORCHART`, `IS_SHOW_IMPORT_EXCEL`.
- Xoá user khỏi nhóm bằng Excel (`importExcelDelUserInGroup`).
- Cột "Job level" khi xuất Excel user [DOJI d71f3b6e85] và bool ba trạng thái khi import user [DOJI 91366] (chưa chắc phần xuất).
- Cấu hình `EXPORT_EFORM_MERGE_FIELD_CONFIG` theo tên bước [DOJI 91809] (v4 đổi sang uuid).
- Nút chọn toàn bộ user trong nhóm qua `SHOW_BTN_IN_SUGGESTION_GROUP_PEOPLE_PICKER` [DOJI 05f0a95967] (v4 có cơ chế khác).
- Các cờ `RFA_SHOW_RECALL_BUTTON`, `ACTIVE_CHECKBOX_TODO`, `OLD_DASHBOARD_RFA`, `EXTEND_DEADLINE_URGEN`, `TMS_ICON_CLOCK_NOT_LATE`, `ENABLE_ONLY_CLONE_MAINCONTENT_RFA` (v4 khai báo nhưng không đọc). Hai cờ AM (`EXTEND_DEADLINE_URGEN`, `TMS_ICON_CLOCK_NOT_LATE`) nằm ngoài RFA.
- Ca làm việc gắn tổ chức (`pnl`) và lọc loại yêu cầu theo tổ chức/xuất bản.
- Ba route `RFA_SETTING_ORG_CHART/GROUPS/USER` trong `RFA.tsx` (v4 đã bỏ khỏi router RFA).
- Các hằng BE `RECALL_TASK`, `TASK_RECALL`.

### Chỉ có ở v4

- Vòng đời Hoạt động / Dừng / Xoá và các endpoint `active-*`, `deactive-*`, `delete-*`, `check-can-delete-*` cho: quy trình, loại yêu cầu, nhóm yêu cầu, e-form, mẫu tài liệu, user, group, phòng ban; thùng rác (`RecycleBinService`).
- Export-setting (mẫu xuất theo loại yêu cầu) và `check-exist-export-template-name`.
- Hand-over mở rộng (đổi người trình/người duyệt/quy trình hàng loạt, chia sẻ phiếu, lịch sử).
- On-leave (ngày phép), workflow-send-email, `request-users-viewed`, `integration-request`, `request-sign-vnpay` (controller riêng).
- Cấu hình quy trình: SLA theo quy tắc, chuyển bước theo quy tắc, `END_PROCESS`/`RETURN_REQUESTER`, dừng/tiếp tục, nhãn và nút từng hộp thoại, tích hợp API/webhook, ECM, cách tính thời gian xử lý, `copyApproverOfStep`, `submitReviewInformation*` (gửi thông tin soát xét cho người ngoài), `autoAddFileExportEformWhenApproval`, `typeSignDigital`, `disableQuickSignDigital`.
- Loại yêu cầu: ẩn theo người/đơn vị (`disableWith*`), nhóm quản trị, đồng bộ folder DTR, định dạng file, đổi người trình, tự duyệt yêu cầu hủy.
- Import Excel có xem trước/so sánh cho user, group, phòng ban, role, app setting, reference-data, i18n, on-leave; mẫu import cấu hình qua app setting.
- App setting có kiểu dữ liệu và trình soạn JSON.
- Org chart mới: kiêm nhiệm, chuyển phòng, đổi quản lý, gán nhóm vào phòng ban.
- Quyền mới: `ManageOnLeave`, `AccessAdminPage`, `AdminRFA`, `ManageRequestType`... (xem `logic-diff.md`).

### Chưa chắc / chưa đọc

- Chưa chạy thử; mọi kết luận suy từ đọc code/diff. Nghi vấn `activeRequestCategories` ghi `deleted:true` cho loại yêu cầu con cần dev xác nhận.
- Chưa đọc từng dòng: `workflow-email` FE/BE, `data-rooms`, `activity-logs`, `bilingual`, `reference-data` (Doji 101552 trông như cấu trúc lại/định dạng, chưa xác định có đổi logic), `company-stamp` (file giống nhau).
- Chưa kiểm FE v4 có đọc được chuỗi cũ của `jumpSetting_approved/returned` (v35) hay không.
- Chưa đọc job AD của Doji để biết user nháp `syncStatus='draft'` có còn được sinh ra; ở v4 trường đã bị xoá khỏi entity lõi.
- Xuất Excel user v4 có cột `jobLevel` hay không (cột do cấu hình `columns`, không thấy tham chiếu trực tiếp).
- Mã `COMMENT_EDIT_DISABLED/COMMENT_REMOVE_DISABLED` và `DISABLE_EDIT_COMMENT/DISABLE_DELETE_COMMENT` ở v4 cùng tồn tại; chưa đối chiếu mã nào đang được đọc.
- Phần `ListingConfigPermissionService` và hậu quả quyền lên menu thiết lập lấy từ `logic-diff.md`, chưa tự đọc lại.
- Danh sách cờ chỉ-v4 sau ký tự `PEOPLE_PICKER...` (nhóm I-Z) mô tả theo tên và nơi dùng đầu tiên, chưa đọc từng chỗ dùng; mô tả ở bảng cờ là suy luận từ tên và vị trí gọi nên có thể lệch nhẹ.


---

## RFA: Việc cần xử lý, báo cáo, dashboard, tìm kiếm, thông báo, uỷ quyền

Phạm vi đã đọc: FE `02.todo`, `02.todoForPm`, `03.report`, `04.workflow-delegation`, `05.dashboard`, `07.search`, `13.notification`, `16.rfa-compilation-todo`, `18.search-for-pm` (v35: `D:\temp7\ngo-frontend\01.libs\01.rfa\src`, v4: `D:\temp7\v4\frontend-rfa\01.libs\01.rfa\src`) cùng `frontend-core/components/notification`; BE `libs/rfa/src/{services,controllers}/{report,count-sidebar,notification,workflow-delegation-setting,compilation-todo-view}` và `entities/notification`. Không lặp lại phần truy vấn danh sách việc cần xử lý đã có trong `logic-diff.md`.

Nhãn: **[DOJI]** = commit deploy/doji từ 2024-10-08; **[V4]** = chỉ có ở v4 (v2.0.16); **[?]** = chưa rõ nguồn.

### Tóm tắt

- **[DOJI] trong nhóm này rất ít.** Chỉ có: `cfd16f15f3` (2024-10-08, thêm `NotifAction.REMOVE_APPROVE` + mail khi xoá người duyệt; v4 CÓ giữ), `8d38c20284` (Ticket 90736, recall phê duyệt, thêm `NotifAction.HAS_RECALL_TASK` và template mail `TASK_RECALL`; v4 KHÔNG còn mã này, thay bằng `HAS_REVOKE_TASK`/`TASK_REVOKE`), `b2c8527643` (sửa sort config của todo list; v4 có cùng logic), `6636d87809` (thêm populate `item1` ở todo list; v4 không thấy), `8996e03b5c` (Task 113900, cột ngày giờ có `format` ở Tìm kiếm và danh sách phiếu; v4 dùng khoá khác `formatDate` ở danh sách phiếu và KHÔNG format ở Tìm kiếm).
- **Báo cáo: v4 thêm 4 báo cáo mới** (Xác nhận công CBNV, Đánh giá KPI/HTCV, Điều động công tác, IT Ticket) và chuyển xuất Excel của 7+ báo cáo cũ từ "client tự dựng file" sang "server, vượt ngưỡng thì đẩy sang dịch vụ .NET và gửi mail". v35 chỉ có các báo cáo cũ.
- **Phân quyền báo cáo đổi:** v4 đổi quyền xem 3 báo cáo "Nhóm yêu cầu theo năm/tháng/ngày gần đây" ở BE từ `ViewAllCategoryReport/ViewCategoryReport` sang `ViewAllFAReport/ViewFAReport`, nhưng FE v4 vẫn kiểm theo quyền cũ, nên menu và API lệch nhau. Người dùng Doji chỉ được cấp quyền Category sẽ thấy menu mà bị 403.
- **Dashboard:** v4 thay `OLD_DASHBOARD_RFA` (boolean) bằng `DASHBOARD_RFA_VERSION` (`'v1'` = bố cục cũ). Bố cục "mới" của v4 khác hẳn bố cục "mới" của v35 (4 thẻ + biểu đồ vòng, bỏ ô Nháp, bỏ widget báo cáo pháp chế RFC, bỏ khối "chờ huỷ").
- **Số đếm sidebar/dashboard:** v4 cache 30 giây theo người dùng, gộp query trùng, giới hạn 4 aggregate song song; đếm dashboard của "Tờ trình của tôi" đi qua `getMyRequests(countOnly)` thay vì `requestService.count` trực tiếp. Badge có thể trễ tối đa 30 giây.
- **Thông báo:** v4 bỏ `HAS_RECALL_TASK`, thêm `HAS_REVOKE_TASK`, `REMOVE_SHARE`, `NO_ACTION`, `EXPORT_DATA_EXCEL_FILE`, `SUBMIT_NEXT_APPROVERS` (FE thêm `DRIVER_DISPATCH_EVENT_EMAIL`); realtime đổi từ socket.io client sang RabbitMQ; có phân trang và đếm chưa đọc; ghi kép sang bảng `notification_user_states`. Template mail không có `notifAction` thì v35 bỏ qua, v4 vẫn tạo thông báo `NO_ACTION`.
- **Uỷ quyền:** logic cấu hình giống nhau; v4 sửa `getValidSettings` từ `||` sang `&&` (đã ghi ở báo cáo trước), thêm kiểm tra bắt buộc ở form, gộp cấp quyền SharePoint theo site. Nghi vấn lỗi trong v4: `docs.forEach(async ...)` không được await trước `batch.execute()` nên cấp quyền đọc cho người được uỷ quyền có thể không chạy.
- **Tìm kiếm / Compilation todo / `13.notification`:** Compilation todo và `13.notification` gần như không đổi (chỉ khác khoảng trắng). Tìm kiếm v4 viết lại phần hiển thị, thêm xuất Excel có ngưỡng và job nền, tô sáng từ khoá, in đậm phiếu chưa xem.
- **Mã chết / mồ côi:** v35 có `01.RFATodoListOldVer.tsx` và `02.RFATodoFilterFormOldVer.tsx` không được import ở đâu (v4 xoá). v4 có `02.todoForPm` và `18.search-for-pm` nhưng không thấy route nào import và các hằng `RFA_URLS.*_FOR_PM` không được định nghĩa ở v4 (chưa chắc, có thể ở repo khác).

### Bảng chức năng

| Chức năng | Trạng thái | v35 làm gì | v4 làm gì | Nhãn | Hệ quả khi merge |
|---|---|---|---|---|---|
| Danh sách Việc cần xử lý (FE `02.todo`) | ĐỔI + THÊM | Lưới cũ (thuộc tính `freeze/textAlign/allowSorting`), tick chọn theo `ACTIVE_CHECKBOX_TODO`, xuất Excel client giới hạn theo `LIMIT_MONTH_EXPORT_TODO`, cột `delegatedApprover`, `limitedDate`, `typeApproveReview` | Bảng antd (`fixed/align/sorter`). Thêm: phê duyệt hàng loạt (`ENABLE_TODO_APPROVE_MULTIPLE`, chỉ hiện khi mọi dòng chọn cùng loại phiếu, task `in-progress`, bước không `embeddedDigitalSignature`); tick theo `SHOW_TABLE_CHECKBOX_FOR_PATHS`; in đậm tiêu đề phiếu chưa xem (`showViewed` + `usersViewed`); nút sao chép link; tô sáng từ khoá; nhãn nút "Đã phê duyệt/trả lại/từ chối..." theo `buttonLabelSetting` của bước (có bản `_en`); cột `supportStatus`; tự tải lại khi nhận socket `RELOAD_LIST` (debounce 3 giây) | [V4] | Ba cờ cấu hình đổi tên: `ACTIVE_CHECKBOX_TODO` → `SHOW_TABLE_CHECKBOX_FOR_PATHS`, `LIMIT_MONTH_EXPORT_TODO` → `LIMIT_COUNT_EXPORT_EXCEL` (cờ `ACTIVE_CHECKBOX_TODO` vẫn còn khai báo ở core v4 nhưng todo list v4 không đọc nữa). Doji phải khai báo lại cờ mới. Cần `RequestUsersViewedService` và socket |
| Xuất Excel Việc cần xử lý | ĐỔI | Client dựng file, chặn theo số tháng | Component `06.ExportExcelButton`: dưới ngưỡng `LIMIT_COUNT_EXPORT_EXCEL` thì xuất ngay; vượt ngưỡng mở modal, tạo bản ghi `ExportData` (kèm tuỳ chọn gửi email) rồi BE chạy job nền | [V4] | Cần entity/dịch vụ `ExportData`, job nền và `EXPORT_PDF_URL_NODE` (xem báo cáo workflow-task) |
| Sort cấu hình todo `b2c8527643` | KHÔNG ĐỔI | `convertSort?.length ? convertSort : config.sort` | Cùng logic | [DOJI] đã có ở v4 | Không ảnh hưởng |
| populate `item1` (`6636d87809`, xoá phiếu) | BỎ ở v4 (chưa thấy) | Thêm `'item1'` vào danh sách field | Không thấy `'item1'` trong todo list v4 | [DOJI] | Nếu Doji dùng `item1` để hiển thị sau khi xoá phiếu thì mất (chưa chắc) |
| Todo cho PM (`02.todoForPm`) | THÊM (mồ côi) | Không có | 5 file: danh sách, form lọc, modal duyệt, modal chuyển xử lý (`assignWorkflowTasks`), danh sách đã xử lý, dùng URL `*_FOR_PM` | [V4] | [?] Chưa thấy route import. Không ảnh hưởng nếu không bật |
| Tìm kiếm (`07.search`) | ĐỔI + THÊM | Từ khoá lấy từ `headerCtx.keyword`; xuất Excel client theo `limitMonthExport`; cột ngày dùng `format` (Doji 8996e03b5c) | Từ khoá lấy từ `useHeader().filterValues` (dùng chung với ô tìm trên header); tô sáng từ khoá; in đậm phiếu chưa xem; sao chép số/ký hiệu và link; xuất Excel theo ngưỡng + job nền (như todo); hiển thị cột `additional.matchedAssignments.length`; giá trị object chỉ hiện `.value` | [V4]; mất [DOJI] ở phần `format` | Cột ngày giờ cấu hình bằng `format` trong listing-config sẽ hiện chuỗi ISO thô ở Tìm kiếm v4 (Doji 8996e03b5c). Ở `01.RFAList` v4 dùng `formatDate` chứ không phải `format`, nên cấu hình cũ cũng không ăn |
| Tìm kiếm cho PM (`18.search-for-pm`) | THÊM (mồ côi) | Không có | `SearchListForPM`, form lọc | [V4] | [?] Chưa thấy route |
| Số đếm sidebar | ĐỔI | `Promise.all` toàn bộ listing có `countingKey`, không cache | Cache 30 giây theo user (`cache-manager`), gộp request đang bay, chỉ nạp field cần, bỏ list trùng chữ ký (type+queryFrom+filter), tối đa 4 aggregate đồng thời | [V4] | Số trễ tối đa 30 giây sau khi duyệt; cần `CACHE_MANAGER` (khai báo `@Optional`, không có cache thì chạy như cũ) |
| Số đếm dashboard | ĐỔI | Tờ trình của tôi đếm bằng `requestService.count({...})` với điều kiện viết tay | Đếm bằng `requestService.getMyRequests(type, countOnly)` (cùng logic với danh sách); thêm `waitingForReimbursement` (Chờ hoàn ứng); thêm API `GET document-borrow-dashboard` (tài liệu mượn: `borrowing/nearDue/overdue`) | [V4] | Số trên dashboard khớp danh sách hơn. Chưa kiểm từng điều kiện có tương đương tuyệt đối với v35 (v35 loại `customStatus` của Rejected/Returned, v4 lọc theo `status` qua danh sách "Tất cả") |
| Báo cáo (BE) | THÊM + ĐỔI | 19 endpoint báo cáo cũ | Giữ 19 endpoint cũ, thêm 4 báo cáo mới, 5 endpoint xuất bất đồng bộ, 3 cặp `sync` | [V4] | Xem bảng báo cáo |
| Dashboard (FE) | ĐỔI | `OLD_DASHBOARD_RFA` true: bố cục cũ; false: banner + hai hộp | `DASHBOARD_RFA_VERSION`: `'v1'` giữ bố cục cũ; còn lại (kể cả để trống): `DashboardContent` | [V4] | Xem bảng dashboard. Đổi cờ khi merge, nếu không Doji đổi giao diện |
| Thông báo (BE) | ĐỔI | Xem bảng loại thông báo | Xem bảng loại thông báo | [V4]; có 2 mã [DOJI] | Cần di dữ liệu template mail (`notifAction`) |
| Thông báo (FE `13.notification`, core `NotificationCard`) | KHÔNG ĐỔI ở rfa; ĐỔI ở core | `NotifycationContentRFA` | Cùng nội dung; `NotificationCard` ở frontend-core viết lại (khoảng 590 dòng đổi, thêm tab theo app, cuộn vô hạn, đồng bộ qua socket) | [V4] | Chưa đọc kỹ `NotificationCard` (chưa chắc về chi tiết) |
| Uỷ quyền (BE `workflow-delegation-setting`) | ĐỔI nhẹ | `getValidSettings`: `checkForType || checkForSetting`; cấp quyền SharePoint tuần tự từng phiếu | `&&`; `count` thay `paginate`; gộp theo site và dùng chung client SP; gửi mail không chờ; chỉ nạp field cần | [V4] | Xem mục chi tiết (nghi vấn race) |
| Uỷ quyền (FE `04.workflow-delegation`) | ĐỔI nhẹ | Form lưu ngay | Thêm kiểm tra bắt buộc (người uỷ quyền, người được uỷ quyền, từ ngày), thêm lọc theo từ khoá loại phiếu (`keywordRequestType`), đổi tên file có số thứ tự | [V4] | Không ảnh hưởng nghiệp vụ |
| Compilation todo (`16`, BE `compilation-todo-view`) | KHÔNG ĐỔI | — | Chỉ đổi import và tên gói | — | Không ảnh hưởng |

### Bảng báo cáo và dashboard

Mọi báo cáo kiểm `checkPermissionViewReport`: người dùng phải có báo cáo đó trong `IN_USE_REPORTS`; nếu cờ trống chỉ 6 báo cáo đầu (SLA tổng hợp, SLA quá hạn, trạng thái phiếu, trạng thái task, loại RFA, phát sinh RFA) được bật. Báo cáo mới của v4 phải thêm vào `IN_USE_REPORTS`. Quản trị hệ thống luôn qua (trừ FA control sheet, Legal và IT Ticket ở menu FE).

| Báo cáo | v35 | v4 | Khác biệt cách tính |
|---|---|---|---|
| SLA tổng hợp (`slaSummary/:type`, biểu đồ + danh sách) | Có; xuất Excel client: gọi lại API `type=data` rồi `xlsx` ở trình duyệt | Có; xuất qua `POST sla-summary/export` (server) | Pipeline `workflow-tasks`: v4 tách điều kiện của task lên trước `$lookup requests` (`splitMatchByStage`) và bỏ join `request-categories`/`departments` không dùng. Kết quả không đổi, nhanh hơn. Bộ lọc `pnl` chấp nhận cả chuỗi id lẫn ObjectId. **FE v4 bỏ ô chọn "Organization (PnL)"** ở form lọc, vẫn tự gán PnL của user hiện tại khi vào trang |
| SLA quá hạn (`getDataSLAViolateReports`) | Có | Có + xuất `sla-violated/export` | (1) Giữ điều kiện hạn xử lý của người dùng: v35 ghi đè `dueDate: {$exists:true}` làm mất bộ lọc hạn người dùng nhập, v4 gộp `...query.dueDate` + `$exists`. (2) Điều kiện áp giới hạn số tháng mặc định (`LIMITED_NUMBER_OF_MONTHS_GET_REPORT`) đảo: v35 áp khi KHÔNG có `page/pageSize`, v4 áp khi CÓ `pageSize` (chưa chắc ý đồ). (3) Tách `$match` trước `$lookup`. (4) Bỏ ô PnL ở form lọc FE |
| Trạng thái phiếu (`statusReports`, `request-status-chart`, `export-data-status-report`) | Có | Có, thêm cột "Nhóm yêu cầu" ở danh sách và file xuất | Lọc `pnl` sửa lỗi: v35 `JSON.parse` rồi `new ObjectId(item)` trên cả object, v4 lấy `id/_id` hợp lệ. Sort mặc định `created` giảm dần (v35 `_id`). Xuất vượt ngưỡng thì chạy bất đồng bộ qua .NET. Bỏ ô PnL ở form lọc FE |
| Trạng thái task (`data-task-status-report`, export) | Có | Có, thêm cột Nhóm yêu cầu, Loại yêu cầu (FE) | `buildQueryForTaskStatusReport`: bỏ điều kiện `$nin: []` khi không có phiếu bị ẩn; thay `request._id exists` bằng `request: {$ne: null}`; sort mặc định theo `request` (FK) thay `request._id`. Xuất file không còn bị giới hạn số tháng (v35 áp `LIMITED_NUMBER_OF_MONTHS_GET_REPORT` cả khi xuất, v4 thêm cờ `isExport` để bỏ). Pipeline đếm riêng không join request nếu không cần. Task trỏ tới phiếu đã xoá (mồ côi) vẫn nằm trong danh sách v4 (`$unwind` giữ preserve) |
| Loại RFA (`rfa-type-report/:type`) và Phát sinh RFA (`arisingReport/:type`) | Có | Có + xuất `request-type/export`, `request-arising/export` | Cùng cách đếm; tối ưu pipeline; bỏ ô PnL ở FE |
| Báo cáo pháp chế (`legal-tasks`) và checker (`checker-report`, dashboard RFC) | Có | Có | Không đổi logic (chỉ đổi import) |
| RFA / RFC control sheet | Có | Có | Không đổi logic (RFA control: đổi định dạng) |
| FA control sheet | Có; xuất Excel client | Có + `POST fa-control-sheet/export` | Xuất luôn đi đường bất đồng bộ (không có nhánh đồng bộ), gửi mail khi xong |
| Nhóm yêu cầu theo năm / tháng / ngày gần đây | Có; quyền `ViewAllCategoryReport/ViewCategoryReport` | Có; **BE** kiểm `ViewAllFAReport/ViewFAReport`, **FE** vẫn kiểm Category | Biểu đồ theo năm: bỏ nhóm không còn trong DB thay vì làm hỏng cả biểu đồ. Lệch quyền FE/BE (xem chi tiết) |
| Thời gian RFA (`rfaTime/:type`) | Có | Có | Không đổi logic |
| Chi tiết báo cáo (`report-detail`) | Có | Có | Không đổi logic |
| Tem / dấu (`08.stamp`) | FE | FE | Chưa đọc phần BE; FE chỉ đổi giao diện |
| **Xác nhận công CBNV** (`WORK_DAY_APPROVAL`) | Không có | **Mới** | Bảng đồng bộ `report-work-confirmation-data`. Nguồn: phiếu có `category` = mã trong `WORK_CONFIRMATION_CATEGORY_CODE`, không phải nháp. Mỗi dòng: mã NV, họ tên, phòng ban, giờ bắt đầu/kết thúc, ngày công, lý do, xác nhận, ngày duyệt, người duyệt, trạng thái. Người duyệt = `completedBy` của task hoàn thành mới nhất có `outcome` approved/auto-approved. Đồng bộ: lần đầu xoá và nạp toàn bộ; các lần sau chỉ phiếu `modified` trong [lần sync cuối − 1 giờ, hiện tại]. Có job `sync-work-confirmation-report.ts`, API `sync` / `sync-status`. Quyền BE: `ViewAllItemsInReport` hoặc `ViewAllWorkConfirmationReport`, dữ liệu giới hạn theo phòng ban được gán (gồm phòng ban con) |
| **Đánh giá KPI/HTCV** (`KPI_EVALUATION`) | Không có | **Mới** | Bảng `report-kpi-evaluation-data`, cùng cơ chế đồng bộ; nguồn eform có `list_emp` (CBNV chính thức, xếp loại KPI A/B/C) và `list_emp1` (CBNV khác); category theo `KPI_EVALUATION_CATEGORY_CODE`; quyền `ViewAllKPIEvaluationReport`; job `sync-kpi-evaluation-report.ts` |
| **Điều động công tác** (`BUSINESS_TRIP`) | Không có | **Mới** | Bảng `report-business-trip-data`; nguồn eform (`type_ct` hình thức, `medium` phương tiện, `address`, `fromDate/toDate`, `daysOff`, danh sách người đi `list`/`list1`); category theo `BUSINESS_TRIP_CATEGORY_CODE`; bộ lọc: số ký hiệu, tên/mã NV, phòng ban, người duyệt, hình thức, phương tiện, khoảng ngày đi/đến/duyệt, tháng công tác; quyền `ViewAllBusinessTripReport`; job `sync-business-trip-report.ts` |
| **IT Ticket** (`IT_TICKET`) | Không có | **Mới** | Tính trực tiếp trên `requests` (không bảng đồng bộ). Phiếu không nháp/không huỷ, thuộc `IT_TICKET_CATEGORY_IDS`. Đếm theo `customStatus`: Chờ duyệt, Chờ tiếp nhận, Đang xử lý, Hoàn thành, Chuyển nhà cung cấp, Từ chối, Đóng; "vi phạm SLA" = phiếu đang chờ duyệt có task chưa xong quá `dueDate`. Lọc theo ngày trình, phòng ban trình, loại phiếu, mức độ ưu tiên (đọc từ trường eform bắt đầu `muc_do`). Quyền: `ViewAllITTicketReport` (xem tất cả) hoặc `ViewITTicketReport` (chỉ phòng ban được gán và phòng ban con) |
| Xuất Excel (chung) | Client dựng `.xlsx` (hoặc stream trong tiến trình BE cho vài báo cáo) | Đếm trước; nếu số dòng > `MAX_EXPORT_LIMIT_REPORT` (mặc định 5000) thì trả `{async:true}` và gọi dịch vụ .NET `API_EXPORT_REQUEST/ReportExport`, file lưu SharePoint thư mục `REPORT_EXPORT_SP_FOLDER/<loginName>`, mail báo xong; dưới ngưỡng thì trả file ngay | [V4]. Cần dịch vụ .NET, cấu hình SharePoint, template mail thành công/thất bại. Nếu thiếu `API_EXPORT_REQUEST` hoặc `REPORT_EXPORT_SP_FOLDER` thì hàm async thoát lặng lẽ, người dùng không nhận file |

Dashboard:

| Mục | v35 | v4 | Khác biệt |
|---|---|---|---|
| Cờ chọn giao diện | `OLD_DASHBOARD_RFA` (boolean). true: bố cục cũ (biểu đồ tròn theo nhóm yêu cầu + hai khung đếm) | `DASHBOARD_RFA_VERSION`; chỉ giá trị `'v1'` là bố cục cũ. Khi trống: `DashboardContent` | Cờ cũ vẫn còn trong danh sách key nhưng không đọc nữa. Doji đang để `OLD_DASHBOARD_RFA` nào thì khi sang v4 cần map thành `v1` hoặc để trống |
| Bố cục cũ (v35 `OLD`=true / v4 `'v1'`) | Biểu đồ tròn số phiếu theo nhóm yêu cầu (`getDataCategoryReport`); khung "Công việc hôm nay": Cần xử lý, Sắp tới lượt, Chờ phê duyệt, Chờ huỷ (ẩn nếu tắt `ENABLE_COUNT_WAITING_CANCELLATION`); khung "Tờ trình của tôi": Đã duyệt, Từ chối, Trả lại, Đã huỷ, Nháp, Được chia sẻ; thẻ báo cáo pháp chế RFC nếu có quyền `ViewLegalRfcReportDashboard` | Giống nhau | Không đổi |
| Bố cục mới (v35 `OLD`=false) | Banner + lời chào + avatar; hộp "Công việc hôm nay" (Cần xử lý, Chờ phê duyệt, Sắp tới lượt); hộp "Tờ trình của tôi" (Nháp, Đã duyệt, Được chia sẻ, Trả lại, Từ chối, Đã huỷ); vẫn có thẻ pháp chế RFC | Thành phần: `HelloUser`, `RequestCardList` (4 thẻ: Cần rà soát/phê duyệt, Sắp tới lượt xử lý (ẩn nếu `HIDE_DASHBOARD_UPCOMING_BOX`), Mới được chia sẻ, Chờ phê duyệt), `DoughnutChartDashboard` + `StatusList` (5 trạng thái: Chờ duyệt, Đã duyệt, Từ chối, Trả lại, Đã huỷ) | v4 bỏ ô Nháp, bỏ "Chờ huỷ", bỏ thẻ pháp chế RFC (chỉ còn ở `'v1'`), liên kết "Sắp tới lượt" đến `RFA_FOR_APPROVAL_UPCOMING` (bố cục cũ v1 vẫn dẫn tới `RFA_FOR_APPROVAL_FOLLOWING`). Cờ `RFA_DASHBOARD_CONFIG` (ghi đè đường dẫn) vẫn dùng ở cả hai bên, nhưng thẻ "Cần xử lý" và "Được chia sẻ/Chờ phê duyệt" của v4 bố cục mới dùng đường dẫn cố định |
| Thêm ở v4 | — | `Box.tsx` còn nhưng không dùng; tiêu đề tab "Trang chủ" | — |

### Bảng loại thông báo

Nguồn: `entities/notification/notification.entity.ts` (v35) và `NotifAction` + `RFANotifAction` (v4, định nghĩa cả ở `backend-core-entity/libs/99.core-shared/src/consts/index.ts`).

| Loại (`NotifAction`) | v35 | v4 | Nhãn | Ghi chú |
|---|---|---|---|---|
| `SUBMIT_REQUEST`, `RE_SUBMIT_REQUEST`, `NEED_PROCESS`, `NEED_SUPPORT`, `RESPON_SUPPORT`, `REQUEST_FOR_SUPPLEMENT`, `SUPPLEMENT_SUPMITTED`, `HAS_REJECTED`, `HAS_RETURNED`, `HAS_APPROVED`, `HAS_COMPLETED`, `HAS_CANCELED`, `HAS_CANCELED_REQUESTER`, `NEED_APPROVAL_CANCEL`, `ASSIGN_CHECKER`, `HAS_SHARED`, `HAS_TAGGED`, `ACCESS_REQUEST` | Có | Có | KHÔNG ĐỔI | |
| `REMOVE_APPROVE` ("Bạn đã bị xoá khỏi bước phê duyệt") | Có | Có | [DOJI] `cfd16f15f3` | v4 giữ |
| `HAS_RECALL_TASK` ("... đã phê duyệt lại phiếu", key `notification-rfa-recall-request`) | Có | **Không có** | [DOJI] `8d38c20284` (Ticket 90736) | v4 bỏ |
| `HAS_REVOKE_TASK` (key `notification-rfa-revoke-request`) | Không | Có | [V4] | Thay thế cho recall. Mail template đổi `TASK_RECALL` → `TASK_REVOKE` |
| `REMOVE_SHARE` ("Loại bỏ khỏi danh sách được chia sẻ") | Không | Có | [V4] | Thông báo huỷ chia sẻ |
| `NO_ACTION` | Không | Có | [V4] | Dùng khi template mail không có `notifAction`. v35 trường hợp này ghi log và bỏ qua; v4 vẫn tạo thông báo |
| `EXPORT_DATA_EXCEL_FILE` | Không | Có | [V4] | Thông báo khi file xuất Excel nền hoàn tất |
| `SUBMIT_NEXT_APPROVERS` | Không | Có | [V4] | Thông báo cho người duyệt các bước sau khi trình (`workflow-start.service.ts`, template `TASK_SUBMIT_NEXT_APPROVERS`) |
| `DRIVER_DISPATCH_EVENT_EMAIL` | Không | Có (chỉ định nghĩa FE `notification-rfa.ts`) | [V4] | Task 108652, thông báo điều xe |
| `CAR_*` (6 mã), `METTING_*` (4 mã), `REMIND_MEETING_SCHEDULE` | Có | Có | KHÔNG ĐỔI | |
| AM (frontend-core `notification-am.ts`) | 28 mã, gồm `AM_PLAN_CREATED_FROM_ASSIGNMENT`, `AM_RISK_ISSUE_CREATED`, `AM_RISK_ISSUE_UPDATED` | 25 mã, **thiếu 3 mã trên** | [V4] bỏ | Chưa kiểm ai gửi 3 mã này ở v35; v4 có thêm `notification-pm.ts`, `notification-ecm.ts`, `notification-store.ts` (loại thông báo cho PM, ECM, kho) |

### Chi tiết các chức năng đổi logic

**1. Quyền xem báo cáo Nhóm yêu cầu (Category).** BE v4 `checkPermissionViewReport` cho `CATEGORY_BY_YEAR/MONTH/RECENT_DATE` kiểm `ViewAllItemsInReport, ViewAllFAReport, ViewFAReport`. v35 kiểm `ViewAllItemsInReport, ViewAllCategoryReport, ViewCategoryReport`. FE v4 `ReportWrapper` vẫn kiểm Category. Hệ quả: tài khoản chỉ có quyền Category sẽ thấy menu nhưng gọi API bị 403; tài khoản chỉ có quyền FA ngược lại gọi được API nhưng không thấy menu. Nên chốt một bên khi merge (nhiều khả năng là lỗi sao chép trong v4, chưa chắc).

**2. Lệch quyền báo cáo mới giữa FE và BE.** FE v4 cho báo cáo Xác nhận công thêm `ViewAllTaskStatusReport`; BE chỉ nhận `ViewAllItemsInReport` hoặc `ViewAllWorkConfirmationReport`. Người chỉ có quyền task-status thấy menu nhưng bị 403. Với IT Ticket, FE loại quản trị hệ thống khỏi lối tắt (cần quyền IT Ticket thật), BE v4 vẫn cho quản trị hệ thống qua.

**3. Phân quyền theo PnL ở báo cáo.** `buildQueryPermissionForRequest` và `buildQueryPermissionForTask`: v35 `return;` (không trả điều kiện quyền) khi `getDpmCodeCanFilterOfUser` trả rỗng, v4 trả điều kiện quyền gốc. v4 thêm điều kiện `pnl in <PnL người dùng chọn ở client>` vào danh sách `$or` quyền. Cách người gọi xử lý `undefined` của v35 chưa kiểm (chưa chắc là "không giới hạn"). Có thể làm người thấy nhiều/ít dữ liệu hơn so với v35.

**4. Xuất Excel client → server (mô hình mới của v4).** Quy trình: FE gọi endpoint xuất; BE đếm bản ghi; ≤ `MAX_EXPORT_LIMIT_REPORT` (mặc định 5000) trả file ngay (`Content-Disposition`); vượt thì ghi nhận và gọi dịch vụ .NET `ReportExport` (truyền Mongo URI, tên DB, token SharePoint, `query` dạng JSON, tiêu đề cột, `columnKeys`, thông tin mail). File upload SharePoint thư mục theo `loginName`, mail báo khi xong. FE hiện thông báo "Dữ liệu quá lớn, đang xử lý, bạn sẽ nhận email". Các endpoint xuất của trạng thái phiếu, trạng thái task và 3 báo cáo mới còn gửi thêm `columnKeys` để .NET biết cột. Riêng FA control sheet luôn đi nhánh bất đồng bộ. Tại Việc cần xử lý và Tìm kiếm cơ chế khác: dùng `ExportData` + job nền (ngưỡng `LIMIT_COUNT_EXPORT_EXCEL`).

**5. Đồng bộ báo cáo ba loại (Xác nhận công, KPI, Điều động).** Chạy theo hai đường: nút "đồng bộ" trong màn hình (`POST .../sync`, hiển thị `sync-status`) và job `jobs/rfa-jobs/src/app/jobs/sync-*.ts`. Dữ liệu báo cáo không tính từ `requests` lúc xem mà đọc bảng đã đồng bộ, nên số liệu trễ đến lần đồng bộ cuối. Lịch chạy job: chưa đọc (chưa chắc).

**6. Số đếm sidebar có cache.** `CountSidebarService.getCountSidebar`: khoá `count-sidebar:<userId>` TTL 30 giây; nếu đang có lượt tính của cùng user thì trả cùng kết quả. Tránh quá tải khi nhiều người mở cùng lúc, nhưng người vừa duyệt xong có thể thấy badge cũ tối đa 30 giây. Đếm dùng chung chữ ký (type + queryFrom + filter), hai cấu hình trùng chỉ chạy một lần.

**7. Thông báo: gửi và hiển thị.**
- Cách gửi: v35 và v4 đều lấy `notifAction` từ tham số hoặc từ template mail trong DB (`WorkflowEmail.notifAction`); phiếu của app con (xe, phòng họp) ưu tiên action của template. Vì vậy mã `HAS_RECALL_TASK` ở v35 nằm trong dữ liệu template `TASK_RECALL`; khi sang v4 template tương ứng phải đổi sang `TASK_REVOKE`/`HAS_REVOKE_TASK`, nếu không v4 ghi `NO_ACTION`.
- Đẩy di động (OneSignal): v35 tiêu đề lấy từ `NotifActionDisplay[action]`; v4 lấy từ `options.title` và bỏ qua nếu app nằm trong `DISABLE_NOTIFICATION_WITH_APP`; khoá i18n "số" đổi từ `...-<app>-request-couter` sang `...-request-couter`.
- Đọc/chưa đọc: hành động `seen/unseen/hide/show` giống nhau. Khi cập nhật thông báo của phiếu đã có: v35 đặt cờ cập nhật nếu `!notif.seen`; v4 đặt nếu `!notif.hideNotif` (ghi chú trong code: muốn hiện lại thông báo đã duyệt/từ chối cần xử lý thêm).
- API danh sách (`getNotifies`): v35 trả mảng; v4 nếu có `skip/limit` (limit 1-100) trả `{items, hasMore, totalUnread, appCounts}`, không truyền thì trả mảng như cũ.
- Realtime: v35 nếu `ENABLE_WEB_SOCKET` thì kết nối `socket.io-client` tới `URL_API_BACKEND_ROOT/.../websocket` và phát `subscribe` với `send-notification`. v4 nếu có `environment.socketIoExchange` thì publish RabbitMQ `RELOAD_NOTI` cho danh sách user; ngoài ra `RequestService.sendMessageWebsoket` phát `RELOAD_LIST` tới người xem/người liên quan để màn Việc cần xử lý tự tải lại.
- Ghi kép (`dualWriteToOptimized`) sang bảng `notification_user_states` khi bật cờ "dùng bảng tối ưu" (task 113262), để cờ `seen/hideNotif` hai bảng không lệch.

**7b. Mất [DOJI] ở thông báo:** `HAS_RECALL_TASK` (và `TASK_RECALL`) không còn. Nếu muốn giữ nút/luồng recall của Doji (endpoint recall-workflow) thì phải giữ mã hoặc ánh xạ sang REVOKE.

**8. Uỷ quyền.** (a) `getValidSettings`: `&&` thay `||` (đã nêu ở báo cáo trước). (b) Cấp quyền đọc SharePoint cho người được uỷ quyền (`addAndUpdateDelegation`): v35 tuần tự từng phiếu, mỗi phiếu một batch (có `await`); v4 nhóm phiếu theo `siteContentUrl`, dùng chung client SP, nhưng trong vòng lặp `docs.forEach(async ...)` không được await rồi `batch.execute()` ngay, nên các lệnh `roleAssignments.add` có thể chưa được đưa vào batch lúc thực thi. Nghi vấn lỗi chưa chạy thật (chưa chắc). (c) `sendEmailDelegation` không còn `await`. (d) Kiểm "đã được uỷ quyền" dùng `count` thay vì `paginate`. FE thêm bắt buộc nhập các trường chính.

**9. Tìm kiếm.** Hai bản dùng cùng loại truy vấn `MyRequestsType.Search` ở BE (không có service tìm kiếm riêng); khác biệt nằm ở FE như bảng. Lưu ý v4 truyền `requestedDepartment` bằng mã phòng ban và đọc từ khoá từ ngữ cảnh header; v35 dùng `headerCtx.keyword`.

### Chỉ có ở v35 (có thể mất)

- Mã thông báo `HAS_RECALL_TASK` và template `TASK_RECALL` [DOJI 8d38c20284].
- Định dạng ngày cho cột cấu hình ở Tìm kiếm (`format`) [DOJI 8996e03b5c]; ở `01.RFAList` v4 dùng khoá `formatDate` khác.
- populate `item1` ở todo list [DOJI 6636d87809].
- Bố cục dashboard "mới" của v35 (banner, hai hộp có ô Nháp, thẻ RFC pháp chế trong bố cục mới).
- Cờ `OLD_DASHBOARD_RFA`, `ACTIVE_CHECKBOX_TODO`, `LIMIT_MONTH_EXPORT_TODO`.
- Ô chọn "Organization (PnL)" ở form lọc 5 báo cáo (SLA tổng hợp, SLA quá hạn, trạng thái phiếu, loại RFA, phát sinh RFA).
- 3 mã thông báo AM: `AM_PLAN_CREATED_FROM_ASSIGNMENT`, `AM_RISK_ISSUE_CREATED`, `AM_RISK_ISSUE_UPDATED`.
- Hai file chết `01.RFATodoListOldVer.tsx`, `02.RFATodoFilterFormOldVer.tsx` (không mất chức năng).
- Cột `delegatedApprover`, `limitedDate`, `typeApproveReview` trong phần xuất Excel của Việc cần xử lý (v4 chuyển sang `06.ExportExcelButton`; chưa so từng cột).

### Chỉ có ở v4

- 4 báo cáo mới: Xác nhận công CBNV, Đánh giá KPI/HTCV, Điều động công tác, IT Ticket; 3 bảng đồng bộ (`report-work-confirmation-data`, `report-kpi-evaluation-data`, `report-business-trip-data`), bảng lịch sử `report-sync-history`, 3 job đồng bộ; quyền mới `ViewAllWorkConfirmationReport`, `ViewAllKPIEvaluationReport`, `ViewAllBusinessTripReport`, `ViewAllITTicketReport`, `ViewITTicketReport`; cờ `*_CATEGORY_CODE`, `IT_TICKET_CATEGORY_IDS`.
- Xuất Excel bất đồng bộ qua .NET cho báo cáo (cờ `MAX_EXPORT_LIMIT_REPORT`, `API_EXPORT_REQUEST`, `REPORT_EXPORT_SP_FOLDER`) và job `ExportData` cho Việc cần xử lý, Tìm kiếm (`LIMIT_COUNT_EXPORT_EXCEL`).
- Phê duyệt hàng loạt ở Việc cần xử lý (`ENABLE_TODO_APPROVE_MULTIPLE`).
- Cột "Trạng thái soát xét" (`supportStatus`), nhãn nút theo bước, in đậm phiếu chưa xem, sao chép link, tự tải lại bằng socket.
- Cache và gộp query số đếm sidebar; đếm "Chờ hoàn ứng"; `GET document-borrow-dashboard`.
- Thông báo: `HAS_REVOKE_TASK`, `REMOVE_SHARE`, `NO_ACTION`, `EXPORT_DATA_EXCEL_FILE`, `SUBMIT_NEXT_APPROVERS`, `DRIVER_DISPATCH_EVENT_EMAIL`; phân trang và đếm chưa đọc; RabbitMQ; bảng tối ưu; cờ `DISABLE_NOTIFICATION_WITH_APP`; thông báo PM/ECM/kho ở frontend-core.
- Dashboard bố cục mới (`DashboardContent`), cờ `DASHBOARD_RFA_VERSION`, `HIDE_DASHBOARD_UPCOMING_BOX`.
- `02.todoForPm`, `18.search-for-pm` (mồ côi).

### Chưa chắc / chưa đọc

- Quyền Category bị đổi sang FA ở BE v4: chưa rõ cố ý hay lỗi.
- Hành vi cũ của v35 khi `getDpmCodeCanFilterOfUser` trả rỗng (`return;` ở `buildQueryPermissionFor*`) khi người gọi nhận `undefined`: chưa đọc người gọi.
- Điều kiện giới hạn số tháng ở SLA quá hạn đảo từ "không phân trang" sang "có `pageSize`": chưa rõ ý đồ.
- Lỗi `forEach(async)` ở cấp quyền SharePoint uỷ quyền (v4): chưa chạy thật.
- Số đếm dashboard Rejected/Returned của v4 (qua `getMyRequests` loại `All` + `status`) có thật sự giống điều kiện v35 (có `customStatus: $nin`) hay không: chưa kiểm `request.dal.ts`.
- Lịch chạy của 3 job `sync-*-report.ts`, nội dung template mail xuất bất đồng bộ và dịch vụ .NET `ReportExport`: chưa đọc.
- Báo cáo Tem/dấu (`08.stamp`) phía BE; `NotificationCard.tsx` (frontend-core) chi tiết đọc/chưa đọc, tab, cuộn vô hạn: chưa đọc kỹ.
- `02.todoForPm` và `18.search-for-pm` có được dùng ở đâu không (hằng URL `*_FOR_PM` không tìm thấy trong v4).
- Cấu hình thực tế của Doji (giá trị `OLD_DASHBOARD_RFA`, `IN_USE_REPORTS`, template mail `TASK_RECALL`) không có trong mã nguồn nên chưa biết ảnh hưởng thực tế.


---

## RFA: Nghiệp vụ mở rộng (xe, phòng họp, văn phòng, bàn giao, tích hợp)

Phạm vi đọc: v35 = `ngo-backend/libs/rfa`, `jobs/rfa-jobs`, `ngo-frontend/01.libs/01.rfa/src` (deploy/doji); v4 = `backend-rfa`, `backend-core`, `frontend-rfa`. Với FE đã chạy prettier (copy ở scratchpad, không sửa clone) để loại nhiễu định dạng trước khi so.

Nhãn: **[DOJI]** = commit deploy/doji từ 2024-10-08; **[V4]** = chỉ có ở v4; **[?]** = không rõ nguồn.

### Tóm tắt

- **Doji gần như không đụng nhóm này.** Từ 2024-10-08 không có commit Doji nào về xe, phòng họp, văn phòng, bàn giao, nghỉ phép, iPad, DMS. Chỉ có 2 mục Doji chạm nhóm này: Bug 91358 (modal tạo chữ ký trên màn hình nhỏ) và Ticket 91809 (in chữ ký ảnh theo tên bước). Cả hai đều có nguy cơ mất khi chuyển sang v4 (xem mục "Chỉ có ở v35").
- **Đặt xe đổi mô hình tài xế.** v35 lưu `driver` (chuỗi) + `tel` + `email` ngay trên xe, tên tài xế còn có thể tự điền từ tài khoản người dùng. v4 có entity `DriverEntity` (collection `drivers`), xe trỏ tới tài xế, có màn quản lý tài xế, đổi tài xế theo từng lần đặt (tài xế hệ thống hoặc thuê ngoài), và kiểm tra trùng lịch tài xế. Dữ liệu xe cũ cần migrate.
- **Quy tắc kiểm tra trùng lịch (xe, phòng) đổi biên.** v35 coi hai khoảng thời gian chạm đầu mút là trùng (`isSameOrBefore`). v4 so ở độ phân giải phút với `isBefore` nên đặt liền kề (A kết thúc 10:00, B bắt đầu 10:00) được phép. v4 còn loại phiếu Huỷ khỏi kiểm tra và loại chính phiếu đang sửa.
- **v4 chuyển nhiều hằng số cứng thành AppSetting nhưng không thấy seed.** Phòng họp: trạng thái "đã đăng ký" lấy từ `CUSTOM_STATUS_VALIDATE_ROOM` (v35 cứng `Registered`). Báo cáo xe: lấy từ `STATUS_IN_REPORT_CAR` + `CUSTOM_STATUS_IN_REPORT_CAR` (v35 cứng `Approved` / `Waiting_For_Evaluate`). Màn báo cáo đặt xe chỉ hiện ô báo cáo có trong `ENABLE_REPORTS_CAR_BOOKING`. Job nhắc họp cần `FORM_TEMPLATE_MEETING_ID`. Thiếu setting thì chức năng im lặng hỏng, không báo lỗi.
- **Bàn giao viết lại hoàn toàn.** v35: một dòng `{title, from, to, reason}` (kiểu Principal), lưu xong là thay ngay mọi task đang xử lý + phiếu chưa sinh task từ A sang B. v4: `{from (User), reason bắt buộc, history[]}` + entity `hand-over-history`, bàn giao có chọn lọc theo nhóm (phiếu đã tạo xong, chưa xong, sẽ duyệt, quy trình mẫu, nhóm, role), có xem trước, rollback, ghi activity log, phân quyền `CanAccessHandOver` (người thường chỉ thấy bản ghi của mình).
- **Nghỉ phép chỉ lưu số ngày phép còn lại, không đổi người duyệt** (v4 mới, `on-leave`). Không có code nào thay approver theo kỳ nghỉ. Chỉ hiện số ngày còn lại trên form khi bật `GET_REMAININGDAYS_USER`. Muốn "nghỉ thì chuyển duyệt" phải dùng Bàn giao.
- **Văn phòng phẩm, tích hợp liên thông, job là phần mới của v4.** Danh mục VPP (reference data loại "Văn phòng phẩm", import Excel), cờ `hasOrderStationery` trên phiếu mua VPP, job nhắc VPP hàng tháng, job đồng bộ trạng thái liên thông mỗi 2 giờ. Có một số điểm nghi vấn chất lượng (cron mặc định, khoá bí mật cứng, TLS).
- **iPad, DMS (FE), Dataroom (BE rfa), office-support (BE): không đổi logic.** Chỉ đổi đường dẫn import (`rfa-detail-new` thành `rfa-detail`), thay `antd message` bằng `useMessage`, định dạng. Có 1 lỗi hiển thị mới ở v4 (xoá thành công báo màu lỗi).

### Bảng chức năng

| Chức năng | Trạng thái | v35 làm gì | v4 làm gì | Nhãn | Hệ quả khi merge |
|---|---|---|---|---|---|
| Tài xế của xe (schema) | ĐỔI | `car.driver` chuỗi, `tel`, `email` bắt buộc (Joi required) | `car.driver` ManyToOne `DriverEntity` (nullable), bỏ `tel`/`email`; Joi `driver` là id chuỗi | [V4] | Cần migrate: tạo Driver từ chuỗi cũ rồi gán id. Snapshot xe trong e-form (`carPicker`) của phiếu cũ vẫn là chuỗi, BE báo cáo đã đọc được cả hai dạng |
| Quản lý tài xế | THÊM | Không có; chọn người dùng ở form xe thì tự điền tên, sđt, email | Entity `drivers` (fullName, email, phoneNumber), CRUD `/driver`, màn "Danh sách lái xe" trong cài đặt xe | [V4] | Cần route/menu mới `RFA_CAR_SETTING_DRIVER_LIST`; quyền xem như cài đặt xe |
| Đổi tài xế khi đặt xe | THÊM | Không có | Modal `ModalChangeDriver`: chọn tài xế hệ thống (chỉ liệt kê tài xế rảnh trong khung giờ qua `/driver/get-driver-can-change`) hoặc nhập tay "lái xe thuê" (tên, sđt, email) | [V4] | Phụ thuộc BE `driver` |
| Kiểm tra trùng lịch tài xế | THÊM | Không có | `/driver/check-exists-driver` chặn khi gửi phiếu nếu tài xế đã có phiếu khác (không Huỷ) trùng giờ; thông báo "Lái xe [name] đã trùng lịch" | [V4] | Chỉ chạy ở FE lúc gửi (RFADetail); BE `workflow-start/approve` không gọi lại (chưa thấy) |
| Kiểm tra trùng lịch xe | ĐỔI | Trùng nếu chạm đầu mút (`isSameOrBefore`); FE lọc xe bận cũng vậy; không loại phiếu Huỷ ở FE | BE: `isBefore(...,'minute')` + nhánh bằng nhau; FE `ModalCarPicker`: `startA < endB && startB < endA`, loại `Cancelled` | [V4] | Cùng một xe có thể đặt liền kề trong v4 mà v35 chặn |
| Kiểm tra trùng phòng họp | ĐỔI | Trùng nếu chạm đầu mút; chỉ xét phiếu có `customStatus = Registered` (cứng); không loại phiếu Huỷ | Biên chặt (liền kề được phép); xét phiếu có `customStatus = CUSTOM_STATUS_VALIDATE_ROOM`; loại phiếu Huỷ, loại chính `requestId`; bỏ điều kiện bắt buộc `approved: true` khi truy vấn lịch sử phòng | [V4] | Phải tạo setting `CUSTOM_STATUS_VALIDATE_ROOM`, nếu thiếu thì không bao giờ báo trùng (chưa chắc, xem mục cuối) |
| Tìm phòng trống theo giờ | ĐỔI | So với khoảng giờ truyền thẳng | Ghép `dayMeeting` + HH:mm của query rồi so; loại phiếu Huỷ | [V4] | Cùng ý nghĩa, biên khác |
| Đặt phòng lặp lại | ĐỔI | Có lặp ngày/tuần/tháng; start date mặc định hôm nay | Cùng bộ quy tắc; start date mặc định theo ngày họp; đổi ngày họp thì tính lại `repeatDate` và `historyUsingRoom` cho mọi phòng; hàm text, `getWeekOfMonth` dồn sang `meetingRequestService` | [V4] | Chỉ là logic FE và dữ liệu e-form (`repeat`, `historyUsingRoom`), không cần đổi schema BE |
| Nhắc lịch họp (job) | ĐỔI | Chạy mỗi phút; gửi khi còn đúng 20 hoặc 10 phút (`diff%10===0`, `<30`); không lọc mẫu e-form; không có link | Cron 5 phút; gửi khi còn 25–30 phút; chỉ lấy e-form có `eformTemplate = FORM_TEMPLATE_MEETING_ID`; lọc ngày bằng regex theo ngày UTC; thêm link "click here" vào phiếu | [V4] | Cần `FORM_TEMPLATE_MEETING_ID`; mẫu email cần key `rfa_link_click_here` nếu muốn có link |
| Báo cáo xe (điều kiện lấy phiếu) | ĐỔI | Cứng: `status = Approved` hoặc `customStatus = Waiting_For_Evaluate` | Đọc `STATUS_IN_REPORT_CAR`, `CUSTOM_STATUS_IN_REPORT_CAR` | [V4] | Phải tạo 2 setting; thiếu thì báo cáo rỗng (chưa chắc) |
| Màn báo cáo đặt xe | ĐỔI | Luôn hiện 4 ô báo cáo | Chỉ hiện ô có URL trong `ENABLE_REPORTS_CAR_BOOKING`; báo cáo tình hình xử lý bỏ cột icon, bỏ bộ lọc "Đánh giá"; báo cáo lịch lấy tài xế từ `carPicker[0].driver.fullName` | [V4] | Thiếu setting thì menu báo cáo trống |
| Dữ liệu báo cáo xe/phòng (hình dạng) | ĐỔI | Aggregate `$lookup` đầy đủ + `$unwind`; FE đọc `record.additional.dataEform` | Aggregate `$lookup` dạng pipeline có `$project` (nhẹ hơn); FE đọc `record.eForm[0].dataEform`; thêm `getDataBookingSchedule` (`POST requests/booking-car`) | [V4] | FE v4 và BE v4 phải đi cặp |
| Danh sách / loại xe | ĐỔI/THÊM | Không có loại xe | Trường `loaixe` (reference `DANH_SACH_LOAI_XE`) lọc xe theo `type` ("Xe dành cho lãnh đạo" / "Xe dành cho CBNV"); BE `car.search` nhận `query.type`; thêm `POST /cars/findAll`; lịch đặt xe sắp xếp theo tên, mặc định hiện 3 ngày (v35: 5) | [V4] | Cần dữ liệu reference loại xe |
| Bộ lọc số người khi chọn xe | BỎ | Lọc theo `numberSeat >= numberPeople` | Ô số người bị `disabled` và không còn lọc ghế | [V4] | Người dùng v4 phải tự xem số ghế |
| Huỷ phiếu đặt xe | KHÔNG ĐỔI (về ý nghĩa xe) | Gửi mail huỷ khi category = `ID_CATEGORY_CAR_BOOKING` | Giống; thêm `cancelWorkflowByEcm`, đọc `CONFIG_DELETED_REQUEST` có `catch` log | [DOJI] 647bf1c696 vẫn còn ở v4 | Xem báo cáo workflow |
| Danh mục phòng họp, yêu cầu họp (entity) | KHÔNG ĐỔI | `MeetingRoom`, `MeetingRequest` | Giống; `fetchListMeetingRoom` chỉ chọn một số field | [V4] chỉ tối ưu | Không ảnh hưởng dữ liệu |
| Báo cáo họp (bộ lọc người yêu cầu) | ĐỔI (sửa lỗi) | FE gửi `requester` còn BE đọc `requesters` nên bộ lọc không tác dụng | FE gửi `requesters` đúng với BE | [V4] | Hành vi đúng hơn |
| Văn phòng hỗ trợ (office-support) | KHÔNG ĐỔI | CRUD `SupportOffice` | Giống (BE chỉ khác import/định dạng); FE đổi tên file có số thứ tự, giao diện filter | [V4] chỉ cấu trúc | Không cần xử lý |
| Danh mục VPP | THÊM | Không có | FE `19.StationaryList`: danh sách/chi tiết/lọc mặt hàng VPP (reference data loại "Văn phòng phẩm": mã, đơn vị, đơn giá, VAT, quy cách, xuất xứ, ảnh, active), import/export Excel | [V4] | Cần route, quyền listing config |
| Đơn mua VPP (`hasOrderStationery`) | THÊM | Không có | Khi gửi phiếu thuộc `ID_REQUEST_TYPE_STATIONERY_ORDER`, tự đánh dấu `hasOrderStationery` + `requestRef` lên các phiếu nguồn (`vppOrderTable.sourceRequestIds`); API `update-has-order-stationery`, `delete-has-order-stationery`; lọc danh sách theo cờ | [V4] | Phiếu cũ không có cờ; clone phiếu VPP có plan sửa riêng |
| Nhắc VPP hàng tháng (job) | THÊM | Không có | `MonthlySuppliesReminder`: theo `MONTHLY_SUPPLIES_REMINDER_CONFIG` (ngày 1–28, loại phiếu, người nhận), lùi về ngày có `WorkShift`, gửi mail mẫu `MONTHLY_SUPPLIES_REMINDER` | [V4] | Cần email template, WorkShift, cấu hình; xem rủi ro cron |
| Bàn giao (mô hình) | ĐỔI | `title`, `from`, `to` (Principal), `reason` tuỳ chọn; Joi | `from` (User), `reason` bắt buộc, `history` (OneToMany); validate bằng zod; `ManageHandOver` hoặc `CanAccessHandOver` | [V4] | Collection `hand-over` cùng tên nhưng khác cấu trúc, cần migrate |
| Bàn giao (thao tác) | ĐỔI | Lưu bản ghi → FE gọi `change-approver {from,to}`: thay approver mọi task `in-progress` hoặc `REQUEST_TO_UPDATE`+`DRAFT` và đổi trong workflow, viewers, upcomingApprovers của phiếu | `change-approver` cũ chỉ còn task `IN_PROGRESS`; thêm bàn giao có chọn phiếu (`change-approver-specified-requests`, hoán đổi thành viên nhóm khi bước giao cho nhóm), đổi người tạo (`change-requester`), chia sẻ phiếu đã xong (`share-requests`), bàn giao quy trình mẫu (`preview-change-workflow`, `change-workflow`), hoán đổi vị trí ký, bỏ qua trùng task, rollback, `addHandoverActivityLog` | [V4] | FE bàn giao phải theo v4; hành vi "gõ một lần đổi hết" của v35 không còn nguyên |
| Lịch sử bàn giao | THÊM | Không có | `hand-over-history` (category, to, danh sách request, count, items quy trình/nhóm/role, content) | [V4] | |
| Phân quyền bàn giao | ĐỔI | `ManageHandOver` cho mọi thao tác ghi | `ManageHandOver` hoặc `CanAccessHandOver`; không phải quản lý thì chỉ thấy bản ghi `from = mình` | [V4] | Cấp thêm `CanAccessHandOver` |
| Nghỉ phép (`on-leave`) | THÊM | Không có | `onLeavePerson`, `remainingDays`, `monthOff`; import/export Excel; `get-remainingDays` cho form | [V4] | Không tác động người duyệt (xem Chi tiết) |
| iPad version (FE) | KHÔNG ĐỔI | 26 file | Sau khi chuẩn hoá: chỉ đổi đường dẫn import, `message` sang `useMessage`, định dạng | — | v4 có 1 lỗi: xoá thành công vẫn hiện trạng thái ERROR (`RFAListTPBank`) |
| Chữ ký người dùng (12.signature) | ĐỔI | `user.signatures[]` (kèm department), upload thẳng SharePoint, xoá chữ ký, giới hạn thêm chữ ký theo kiêm nhiệm | Làm việc trên `DigiSignAccount` (nhiều loại ký: INTERNAL, CMC, khác), ảnh qua `fileService`, lưu từng tài khoản (`signature-save.ts` báo thành công/thất bại từng cái); không còn nút xoá | [V4] | Mô hình dữ liệu khác, cần xem báo cáo ký số |
| In chữ ký ảnh theo tên bước (Ticket 91809) | CÓ THỂ MẤT | Setting `EXPORT_EFORM_MERGE_FIELD_CONFIG` (templateId, danh sách bước theo tên, merge field `completedDate_step`/`completedBy_step`/`sign_step`) | Không có setting này; có cơ chế khác theo UUID bước (`EXPORT_E_FORM_FOLLOW_UUID`, `FILTER_STEP_UUID_EXPORT_EFORM`) thêm `jobTitle_completedBy` | [DOJI] 5111da8ec5 (+ d39aee77ce, 44c91080f9) | Biểu mẫu Doji đang dùng tên bước sẽ không in được chữ ký; cần chuyển cấu hình sang UUID hoặc port |
| Modal tạo chữ ký màn hình nhỏ (Bug 91358) | KHÔNG RÕ | Doji sửa `03.CreateSignatureModal` | v4 viết lại toàn bộ modal bằng `fileService` | [DOJI] c9cc956903 | Chưa chắc lỗi còn ở v4 |
| DMS (FE 50.dms) | KHÔNG ĐỔI | 19 file | Chỉ import, `useMessage`, thêm enum `DMSConfigLinkUrl` (`?url=`, `?url_redirect=`), `appName` | [V4] | |
| Tạo DMS từ RFA (BE integration) | ĐỔI | Lấy user từ request; chỉ chuyển `mainDocuments` | Nhận `user` tham số; thêm `mappingRules` (map giá trị e-form sang `issuingUnit`); `ENABLE_SIGN_EXPORT` đẩy PDF đã ký (`pdfFiles`, `exportPDFSign`) không watermark/lịch sử; lọc lịch sử auto-return/auto-cancel; tên hành động lấy từ i18n | [V4] | Nhãn i18n thiếu thì rơi về chuỗi rỗng |
| Dataroom (BE rfa) | KHÔNG ĐỔI | Controller/service/entity | Chỉ import | — | `libs/dataroom` (xuất cấu trúc thư mục, báo cáo số file) chỉ có ở v35, v4 không có |
| Liên thông (integration-request) | THÊM | Không có | Entity `integration-request` + `POST /integration-request/sync` (`@Public`, khoá `secretKey`); job `save-status-integration` 2 giờ/lần đẩy trạng thái phiếu liên thông về site gốc; API `create-rfa-from-rfa-other-site`, `create-rfa-integration`, `sync-file-from-request-approved-other-site` | [V4] | Khoá bí mật nằm cứng trong code (xem Chưa chắc) |
| `misc.controller` | ĐỔI | `healthcheck` ping Mongo mỗi lần; có `postcheck-delay` chờ 30 giây | Healthcheck có cache 5 giây + gộp lời gọi; bỏ `postcheck-delay` | [V4] | Nếu hạ tầng gọi `postcheck-delay` thì sẽ 404 |

### Chi tiết các chức năng đổi logic

**1. Tài xế (xe)**
- v35 `CarEntity`: `driver: string` (bắt buộc), `tel`, `email` (bắt buộc). Form xe có người chọn "tài khoản" và khi chọn thì `driver = fullName`, `tel = workPhone`, `email = workEmail`. Tìm kiếm xe có `$regex` trên `driver`, `tel`, `email`.
- v4: `driver` là `DriverEntity` (`fullName`, `email`, `phoneNumber`). Form xe chọn tài xế từ danh sách và hiển thị sđt, email dạng chỉ đọc. Joi cập nhật xe bỏ `required` ở các trường (cập nhật từng phần).
- Lỗi/nghi vấn ở v4: `CarService.search` vẫn tìm `$regex` trên `driver`, `tel`, `email` trong khi các trường này không còn, tìm theo tên tài xế sẽ không ra kết quả. Xuất Excel báo cáo xe còn `c.car?.driver || ''` (đối tượng) ở cột "Lái xe" khi không có `account` (chưa chắc có in ra `[object Object]`), còn bảng dùng `driver?.fullName`.
- Phần BE báo cáo (lọc `driver.fullName`) đã có sẵn ở cả hai, nghĩa là snapshot lẫn lộn chuỗi/đối tượng đã được xử lý.

**2. Kiểm tra trùng lịch (xe, phòng)**
- Xe (BE `validateCarPicker`): v35 trùng khi `start <= end` và `end >= start` ở các nhánh (đầu mút chạm là trùng). v4: `isBefore(..., 'minute')` ba nhánh + nhánh "cùng giờ đi và cùng giờ về". Điều kiện trạng thái xét phiếu: `Approved` hoặc `customStatus` thuộc `listStatusFindCar` (giữ nguyên).
- Phòng (BE `validateRoomPicker`): v4 thêm (a) bỏ chính phiếu `requestId`, (b) `customStatusValidate` từ setting, (c) chỉ so khi hai khoảng nằm cùng ngày, (d) biên chặt. Nhánh cuối dùng `||` (cùng giờ kết thúc hoặc cùng giờ bắt đầu) trong khi các nhánh trước dùng `&&`; ở `searchMeetingRoom` nhánh đó không có điều kiện cùng ngày vì so cả ngày giờ (chưa chắc có sai sót).
- FE `ModalCarPicker` v4 loại xe có phiếu `Cancelled` (v35 không loại ở lọc FE).

**3. Nhắc họp**
- v35 nhắc đúng khi còn 20 và 10 phút (mỗi phút kiểm tra, chia hết 10, dưới 30). Có `console.log('test')`.
- v4 chạy 5 phút/lần, gửi khi còn 25–30 phút: mỗi cuộc họp có thể nhận 1 mail hoặc nhiều hơn (cron 5 phút, cửa sổ 6 phút, chưa chắc có lặp 2 lần).
- v4 lọc ngày bằng `^YYYY-MM-DD` theo `toISOString()` (UTC), lệch múi giờ có thể sai ngày với cuộc họp sáng sớm (chưa chắc). Nếu `FORM_TEMPLATE_MEETING_ID` chưa đặt thì `new ObjectId(undefined)` sinh id ngẫu nhiên và không có cuộc họp nào khớp, nhắc họp tắt âm thầm (chưa chắc).

**4. Bàn giao**
- v35 `HandOverService.changeApprover(from,to)`: lấy task của `from` ở `in-progress` hoặc (`REQUEST_TO_UPDATE` và `DRAFT`), gọi `changeApprover` từng task (bỏ qua lỗi), rồi `changeFutureTasks` quét tối đa 1000 phiếu có `viewers = from` thay id trong `workflow.config[last].steps[].approver/approverWithDepInfos`, `viewers`, `upcomingApprovers`. Không ghi lịch sử riêng (chỉ nội dung "Handed over from X" trong lịch sử task).
- v4: giữ `changeApprover` nhưng chỉ `IN_PROGRESS`, thêm các thao tác theo danh mục: DONE (người tạo, status Approved, trừ phiếu đã chia sẻ), NOT_DONE (Returned/WaitingForApproval/RequestToUpdate), WILL_APPROVE (task DRAFT theo cả principal cá nhân và nhóm, hoặc `upcomingApprovers`), xử lý theo chunk 10–20, kiểm tra trùng task người nhận (Bug 117551), nhóm: hoán đổi thành viên nhóm thay vì từng task (Bug 117553, PLAN-116879), ghi log bàn giao (Bug 117595), bàn giao quy trình mẫu bằng quét/đổi cấu hình (`hand-over-workflow.util.ts`). Phân trang theo `modified`.
- Hệ quả: `{title,from,to}` cũ không có chỗ trong schema mới; `to` chuyển sang từng dòng `hand-over-history`.

**5. Nghỉ phép**
- Chỉ có entity, import/export Excel, API `get-remainingDays`, màn danh sách; đọc số ngày còn lại để hiển thị trên e-form nghỉ phép khi bật `GET_REMAININGDAYS_USER`. Không có chỗ nào đọc `OnLeaveEntity` để chuyển người duyệt hay tự bàn giao.

**6. Báo cáo/aggregate xe và họp**
- Tối ưu hiệu năng: bỏ các `$lookup`/`$unwind` category, requestType, departments; thêm `$project`; `getBookingMeeting` chạy hai aggregate song song; `$unwind additional` thành `preserveNullAndEmptyArrays: true` (v35 `$unwind` thường nên phiếu không có e-form bị loại, v4 giữ lại, số đếm có thể khác).
- FE đọc dữ liệu từ `eForm[0]` thay vì `additional`.

**7. Chữ ký người dùng**
- Từ danh sách chữ ký gắn phòng ban của người dùng sang tài khoản ký số theo loại; `signature-save.ts` tách xử lý INTERNAL/CMC (gọi `updateSignAccountImage` từng tài khoản) và nhóm còn lại (`updateDigiSignatures`), trả về `saved/failed`.
- Giá trị `HISTORY_SIGN_REGISTRATION_FORM` (chặn thêm chữ ký theo số phòng ban) không còn dùng ở màn này.

**8. Tạo DMS từ RFA**
- Chi tiết thay đổi ở bảng. Điểm cần lưu ý: v4 luôn tạo agent theo URL (https dùng `rejectUnauthorized: false`) thay vì phụ thuộc `ENABLE_HTTPS_AGENT`, nghĩa là tắt kiểm tra chứng chỉ khi gọi API tạo PDF qua https (suy ra từ code, chưa chạy thử).

### Chỉ có ở v35 (có thể mất)

- **Ticket 91809 [DOJI]**: in chữ ký ảnh theo tên các bước đã thiết lập (`EXPORT_EFORM_MERGE_FIELD_CONFIG` trong `request-service.ts`, FE). v4 không có key này (đã grep toàn bộ `frontend-rfa`, `backend-*`, `frontend-core`).
- **Bug 91358 [DOJI]**: sửa modal tạo chữ ký ở màn hình bé; file đã bị viết lại ở v4, chưa kiểm chứng.
- Tự điền tên, sđt, email tài xế từ tài khoản người dùng khi tạo xe.
- Bộ lọc số người khi chọn xe (lọc theo số ghế).
- Nút xoá chữ ký trong `SignatureMenuItem`/`SignatureListModal`; điều kiện chặn thêm chữ ký theo kiêm nhiệm.
- `change-approver` bao gồm task `REQUEST_TO_UPDATE` đang `DRAFT` (v4 chỉ `IN_PROGRESS`).
- Mô hình bàn giao một bước `{title, from, to}`.
- `libs/dataroom` BE (xuất cấu trúc thư mục SharePoint, báo cáo số file, báo cáo quyền) [?]: không phải Doji, chỉ có ở v35.
- `POST misc/postcheck-delay` (chờ 30 giây).
- Nhắc họp ở mốc đúng 20 và 10 phút.

### Chỉ có ở v4

- Driver (entity, controller, service, FE danh sách lái xe, `ModalChangeDriver`, kiểm tra trùng tài xế).
- Loại xe (`loaixe`, `ECarType`), `POST cars/findAll`, `POST requests/booking-car`.
- `hand-over-history`, `hand-over-workflow.util`, các route bàn giao mới, `CanAccessHandOver`.
- `on-leave` (entity, controller, service, FE import/export, `get-remainingDays`).
- Danh mục VPP FE (`19.StationaryList`), `update-has-order-stationery` / `delete-has-order-stationery`, job `monthly-supplies-reminder` (kèm `services/monthly-supplies-reminder/helpers`).
- `integration-request` (entity, controller, service), job `save-status-integration`.
- Chuyển nút "Đăng ký phòng họp" <-> "Đăng ký xe" giữa hai sidebar (`DISABLE_SIDEBAR_MEETINGROOM`), cài đặt `ENABLE_REPORTS_CAR_BOOKING`, `DISABLED_ADD_TIME`, `DISABLE_BUTTON_HISTORY_CAR_DETAIL`.
- Hàm `removeVietnameseTones`, `buildAccentInsensitiveRegex` (BE `utils/misc.ts`).
- Cache healthcheck.
- Lỗi nhỏ ở v4 cần tránh khi lấy code: `RFAListTPBank` báo "Xoá thành công?" bằng `StatusMessage.ERROR`; `ModalCarPicker` báo lỗi chọn xe bằng `StatusMessage.SUCCESS`; `BookingAll.tsx` dòng 341 chuỗi hỏng `'C? ngày'` (dòng 281, 566 là `'Cả ngày'`, so sánh nhãn "Cả ngày" không khớp).

### Chưa chắc / chưa đọc

- Chưa chạy code. Mọi kết luận về hành vi (biên trùng lịch, cron, TLS) suy ra từ đọc mã.
- **Cron `MonthlySuppliesReminder`**: mặc định trong mã là `'* 6 * * *'` (mỗi phút trong giờ 6), trong khi `PLAN-110903.md` ghi mặc định `*/10 * * * *`. Job chỉ so ngày (không so giờ) và không thấy cơ chế chống gửi lặp, nên nếu không đặt `CRON_MONTHLY_SUPPLIES_REMINDER` có thể gửi nhiều lần trong ngày gửi. Chưa chắc vì chưa đọc cấu hình triển khai.
- **Khoá `secretKey` liên thông** (`435750470357505f495841505f03010303`) nằm cứng ở cả job và controller, endpoint `@Public`; có `console.log` in khoá. Cần xem lại trước khi dùng thật.
- **Thiếu setting thì hành vi gì**: `CUSTOM_STATUS_VALIDATE_ROOM`, `STATUS_IN_REPORT_CAR`, `CUSTOM_STATUS_IN_REPORT_CAR`, `FORM_TEMPLATE_MEETING_ID` đều lấy qua `getValueByKey`; không thấy seed trong `libs/rfa/src/seeds`. Chưa kiểm tra seed của `backend-core` hoặc dữ liệu Mongo.
- **Driver trùng lịch ở BE**: `checkExistsDriver` chỉ thấy gọi từ FE (`RFADetail`); `workflow-start/approve` chỉ gọi `validateCarPicker`/`validateRoomPicker`, không kiểm tra tài xế. Chưa quét hết các đường gọi khác.
- `validateRoomPicker` khi gọi từ `workflow-approve` không truyền `requestId`, nên chính phiếu đang duyệt có thể bị tính như phiếu khác (chưa chắc, có thể chặn do `customStatus`).
- FE v35 `50.dms`, `dataroom` FE (`06.setting/15.data-rooms`), `commons/misc/const.ts` (98 dòng khác) chỉ đối chiếu ở mức tổng quát; `01.DmsShareModal`, `04.DmsAssignTaskModal` còn ~20 dòng khác sau chuẩn hoá, chưa đọc từng dòng (phần lớn nhiều khả năng là `useMessage`/import).
- Các job v4 khác (`alert-request-advance`, `sync-*-report`, `create-cert`, `update-user-handle-request`, `export-data`) thuộc nhóm khác, không đọc ở báo cáo này.
- `integration.service` (khoảng 225 dòng khác) chỉ đọc phần tạo DMS và lịch sử workflow; không so sát phần còn lại của luồng `createRfaIntegration`.
- Backend core (`backend-core-entity`, `backend-core-lib`) chỉ xem `misc.controller`; kiểu `GetReportCarPayload` chuyển sang `@ngo/backend-entity` (không đổi logic).


---

## RFA: Jobs nền, email, tích hợp, entry point

Phạm vi đã đọc: `jobs/rfa-jobs` (cả 2 bên, đọc toàn bộ từng job), `jobs/core-jobs`, `clients/*`, `libs/rfa/services/{email,integration,notification}`, `core-service/email` (v35: `libs/00.core-service`; v4: `backend-core-lib`), `apps/api` (main, module, env), nginx/ecosystem/Dockerfile. Doji (nhánh `deploy/doji`, từ 2024-10-08) chỉ có 1 commit đụng `jobs/*`: `2190d858b2` (2025-02-10, Ticket 88467, đổi cron sang Thứ 2-6). Phần mail của Doji nằm ở `cfd16f15f3` (mail khi xoá người phê duyệt), `8d38c20284` (mail thu hồi `TASK_RECALL`) và `098050283b` (2026-11-18, gom API xử lý quy trình, thêm khoảng 67 dòng `workflow-sendemail`). Không có commit Doji nào đụng `clients/tnt-api`, `apps/api`, `integration.service`.

Quy ước nhãn: [DOJI] = commit deploy/doji từ 2024-10-08; [V4] = chỉ có ở v4; [?] = chưa chắc.

### Tóm tắt

- **Lịch nhắc việc đổi hẳn** (đã có ở báo cáo trước, đã kiểm lại): v35 chạy cố định Thứ 2-6 lúc 7h và 16h (cả "sắp đến hạn" lẫn "quá hạn" gửi chung ở cả 2 lần). v4 tách làm hai: "sắp đến hạn" chạy mỗi giờ, "quá hạn" chạy 7h hằng ngày; cả hai chỉ gửi khi hôm nay có `WorkShift`. Thêm: v4 chỉ lấy task `IN_PROGRESS` (v35 lấy mọi trạng thái trừ `COMPLETED`/`DRAFT`, tức gồm cả đang chờ bổ sung, hỗ trợ, tạm dừng).
- **Hệ quả lớn nhất của `hasWorkshift`**: Các job v4 (nhắc quá hạn, sắp đến hạn, mail phòng họp cho bộ phận hỗ trợ, `notificationNeedToHandleMail`, `alert-request-advance`, và chọn ngày của `monthly-supplies-reminder`) thoát im lặng nếu bảng `WorkShift` không có bản ghi cho hôm nay. Doji dùng lịch Thứ 2-6 cứng nên chưa phụ thuộc bảng này. Nếu Doji không nhập lịch làm việc thì sau khi lên v4 toàn bộ mail nhắc việc sẽ ngừng mà không báo lỗi.
- **Job tự bỏ qua task quá hạn (`skip-task-overdue`) đổi logic đáng kể**: v4 sửa lỗi v35 (khi `outcomeAfterSkip` là trả lại/từ chối, v35 vẫn gọi tiếp `approve` trên cùng task), thêm ngoại lệ `hoursSkip = 0` (bỏ qua ngay), tính thời gian ân hạn từ `dueDate` của task thay vì từ "bây giờ", và lấy ghi chú theo setting `RETURN_NOTE`/`REJECTED_NOTE`/`CANCEL_NOTE`.
- **Job chỉ có ở v4 (9 job)**: xuất Excel nền, nhắc hoàn ứng, tạo chứng thư số nội bộ, nhắc vật tư hằng tháng, đẩy trạng thái liên thông, 3 job đồng bộ báo cáo, cập nhật người đang xử lý. Hai job rủi ro: `monthly-supplies-reminder` có cron mặc định `* 6 * * *` (mỗi phút trong giờ 6h, dễ gửi nhiều lần nếu không đặt `CRON_MONTHLY_SUPPLIES_REMINDER`); `save-status-integration` gọi HTTP với khoá chia sẻ cố định trong code.
- **Chỉ có ở v35**: không mất job RFA nào (cả 5 job RFA và consumer ký số còn ở v4). Mất là các job của app khác (TVTL-TT email đổi CTHS 23:00, AM/DMS/TVTL jobs, clients D365/HRM/ESB của khách khác) và nút gọi tay `overdue-date-mail` (controller có ở cả hai nhưng KHÔNG đăng ký trong module nào, nên chết ở cả hai).
- **Consumer ký số CMC được viết lại**: v35 chỉ gọi CMC cứng 1 URL, lỗi thì `Nack(requeue)` mãi mãi; v4 có 2 loại ký (CMC theo setting + ký nội bộ qua dịch vụ PDF), giới hạn số lần ký lại (mặc định 3), gửi mail báo lỗi cho admin và người ký, ghi activity log, tạo DMS sau khi ký xong. Triển khai v4 phải chạy tiến trình riêng `IS_DIGISIGN_JOB=YES`, không còn gộp chung với jobs nhắc việc.
- **Email lõi đổi mạnh**: v4 thêm hàng đợi gửi mail (RabbitMQ/ServiceBus qua `EMAIL_QUEUE_ENABLED`, fallback gửi thẳng), `EMAIL_WHITELIST` (lọc người nhận), gửi theo chunk, `LIST_MAIL_ONLY_SEND_NOTIF` (chỉ tạo thông báo, không gửi mail), `SHOW_NOT_AVAILABLE`, `DISABLE_SEND_MAIL_BY_LOGIN_NAME`, Power Automate theo từng bước, webhook thông báo ECM. Enum `EmailTemplate`: bớt 1 (`TASK_RECALL`), thêm 10 mã mới (kể cả `TASK_REVOKE` thay chỗ).
- **Tích hợp**: v4 luôn tắt kiểm tra chứng chỉ TLS khi gọi API tạo DMS qua https (v35 chỉ khi bật `ENABLE_HTTPS_AGENT`); thêm `integration-request/sync` (public, dùng khoá chung cố định), tạo RFA từ phiếu mượn ECM, webhook ECM, ký xong thì tạo DMS.
- **Entry point**: v35 là một monolith bật DMS/AM/TVTL/TVTL-TT/Intranet/Dataroom theo env và seed core+dms+am, cổng theo `PORT` (mặc định 26293). v4 chỉ RFA, cổng cố định 28291, seed chỉ RFA; seed core do backend-core (28290) làm; cần `BACKEND_API_CORE`/`BACKEND_API_RFA`. nginx, healthcheck, ecosystem đều đổi theo.

### Bảng job

| Job | Trạng thái | v35: lịch + làm gì | v4: lịch + làm gì | Nhãn | Hệ quả |
|---|---|---|---|---|---|
| `OverDueMail` mail "sắp đến hạn" (`UPCOMING_DUE_JOB_EMAIL_TEMPLATE`) | ĐỔI | `CRON_SEND_MAIL` hoặc mặc định Thứ 2-6 lúc 7h, và `CRON_SEND_MAIL_SECOND` hoặc mặc định Thứ 2-6 lúc 16h; cả hai chạy chung hàm `handleSendMail`. Cần `ENABLE_SEND_OVERDUE_MAIL`. Chọn task status không thuộc COMPLETED/DRAFT, outcome DRAFT, `dueDate` từ bây giờ đến hết ngày (hôm nay cộng `UPCOMING_DUE_JOB_SEND_MAIL_BEFORE_DAYS`, mặc định 1). Gom theo người duyệt, mỗi lần 5 người, 1 mail/người | `CRON_SEND_MAIL` hoặc mặc định mỗi giờ. Điều kiện: `ENABLE_SEND_OVERDUE_MAIL` bật VÀ hôm nay có WorkShift. Chọn task status chỉ `IN_PROGRESS`, `dueDate` trong (bây giờ, bây giờ + `UPCOMING_DUE_JOB_SEND_MAIL_BEFORE_HOURS`, mặc định 1 giờ). Mẫu mail có thêm `[rfa_due_date]` (có giờ) | [DOJI] cron Thứ 2-6 (2190d858b2); [V4] phần còn lại | Cửa sổ 1 giờ + chạy mỗi giờ nên không lặp; nhưng nếu đặt setting HOURS lớn hơn 1 sẽ gửi lặp mỗi giờ (không thấy cơ chế chống trùng). Task đang chờ bổ sung/hỗ trợ không còn nhận mail |
| `OverDueMail` mail "quá hạn" (`TASK_OVERDUE`) | ĐỔI | Cùng hàm trên, chạy 7h và 16h Thứ 2-6: task có `dueDate` < bây giờ và > cuối ngày hôm qua (`UPCOMING_OVER_DUE_JOB_SEND_MAIL_BEFORE_DAYS`, mặc định 1). Mỗi lần chạy gửi cả "sắp đến hạn" lẫn "quá hạn" nên một việc có thể nhận mail 2 lần trong ngày | `CRON_SEND_MAIL_SECOND` hoặc mặc định 7h hằng ngày (kể cả cuối tuần nếu có WorkShift). Task `IN_PROGRESS` có `dueDate` trong (bây giờ - `UPCOMING_OVER_DUE_JOB_SEND_MAIL_BEFORE_HOURS` (mặc định 24 giờ), bây giờ). Cần `ENABLE_SEND_OVERDUE_MAIL` và có WorkShift | [V4] | Setting đổi tên DAYS thành HOURS; giá trị DAYS đã cấu hình trên Doji không còn tác dụng. Mất lần nhắc 16h |
| `OverDueMail` mail lịch phòng họp cho bộ phận hỗ trợ (`SERVICE_MEETING_ROOM`) | ĐỔI NHẸ | 7h hằng ngày (`CRON_SEND_MAIL_SERVICE_MEETING`). Với mỗi phiếu đặt họp lấy eform `requestSupport[].requestEmail`, gửi mẫu cho từng email hỗ trợ (qua nodemailer trực tiếp) | Như v35 nhưng thoát nếu hôm nay không có WorkShift | [V4] | Không có WorkShift thì bộ phận hỗ trợ không nhận mail |
| `NotificationNeedToHandleMail` (tổng hợp "việc cần xử lý") | ĐỔI | Thứ 2-6 lúc 15h (cũ là mỗi ngày 15h, [DOJI] đổi). Cần `ENABLE_MAIL_NOTIFICATION_REQUEST_PROCESSED`. Lấy mọi task `IN_PROGRESS`, loại các loại phiếu/nhóm trong `LIST_DISABLE_REQUEST_TYPE_FOR_VIEW_RFA`/`LIST_DISABLE_CATEGORY_FOR_VIEW_RFA`. Gom theo người duyệt (user hoặc cả nhóm), gửi 1 mail bảng danh sách (`TEMPLATE_NOTIFICATION_REQUEST_PROCESSED`), nghỉ 2 giây giữa các người | `CRON_NOTIFICATION_NEED_TO_HANDLE_MAIL` hoặc mặc định 7h hằng ngày. Thêm điều kiện có WorkShift. Chia danh sách người nhận thành khối `CHUNK_SIZE_JOB_MAIL_NOTIFICATION_REQUEST_PROCESSED` (mặc định 10), nghỉ `DELAY_TIME_JOB_MAIL_NOTIFICATION_REQUEST_PROCESSED` ms (mặc định 5000) | [DOJI] Thứ 2-6 15h; [V4] đổi giờ, workshift, chunk | Giờ gửi chuyển từ 15h sang 7h. Phải đặt env nếu Doji muốn giữ 15h |
| `SkipTaskOverDue` (tự bỏ qua/duyệt task quá hạn) | ĐỔI LOGIC | `0 */30 6-18 * * *` (mỗi 30 phút, 6h-18h, cả cuối tuần). Cần `ENABLE_JOB_AUTO`. Lấy task `dueDate < now`, status không thuộc COMPLETED/DRAFT, outcome DRAFT. Bước phải bật `skipStepWhenOutOfDate` và `hoursSkip` khác 0. Tính `getDueDate(hoursSkip giờ làm việc kể từ BÂY GIỜ)`, nếu nhỏ hơn now+7h thì xử lý. Nếu `outcomeAfterSkip` là RETURNED thì trả lại, REJECTED thì từ chối, rồi LUÔN gọi tiếp duyệt (`approveWorkflow`) trên cùng task (không có `else`). Ghi chú lấy `APPROVER_NOTE` | Cron lấy từ `CRON_SKIP_TASK_OVERDUE` (mặc định giữ nguyên). Điều kiện bước: `hoursSkip` khác null; `hoursSkip = 0` nghĩa là bỏ qua ngay khi quá hạn. Thời gian ân hạn tính từ `dueDate` của task, theo lịch của đơn vị/nhóm/phòng ban người duyệt. Không có outcome thì mặc định APPROVED. Chia nhánh rõ (return, reject, approve, không gọi chồng). Ghi chú riêng: `RETURN_NOTE` (mặc định "Auto return"), `REJECTED_NOTE` ("Auto reject"), `APPROVER_NOTE`; cờ `isJobAuto=true` truyền vào return/reject. Log đầy đủ thay vì nuốt lỗi | [V4] (Doji không sửa file này) | Cùng cấu hình bước nhưng hành vi khác. Trên Doji bước trả lại/từ chối thực tế vẫn bị duyệt thêm; v4 dừng đúng. Bước đặt `hoursSkip = 0` trước đây bị bỏ qua, nay sẽ bỏ qua ngay (chú ý) |
| `AutoCancelOverDue` (tự huỷ phiếu) | ĐỔI NHẸ | `50 23 * * *` (23:50 hằng ngày). Với loại phiếu bật `autoCancelRequest` và có `autoCancelRequestSettings`: lấy tối đa 1000 phiếu chưa Approved/Draft/Cancelled, `isMigrated != true`; kiểm 5 kiểu mốc (1: từ lúc trình; 2: sau khi bước được chọn duyệt xong; 3: sau khi bị trả lại; 4: sau khi ở trạng thái cần cập nhật; 5: từ khi bắt đầu vòng mới). Quá `timeCancelRequest` ngày thì gọi `cancelWorkflow`. Ghi chú cố định "Auto cancelled!" | Cùng lịch và 5 kiểu mốc. Ghi chú lấy từ setting `CANCEL_NOTE`. Kiểu 4 thêm `ENABLE_CANCEL_REQUEST_TASK_DRAF_FOR_REQUEST_TO_UPDATE`: tính theo task có outcome DRAFT và theo `workflowCancelRequest`/`idTemplate` | [V4] | Kiểu mốc 4 có lỗi ưu tiên toán tử (`a && b && c && cờ ? x : true`): khi cờ tắt bộ lọc luôn đúng nên khớp mọi task của phiếu, khiến kiểu 4 huỷ theo `request.modified` thay vì theo bước đã chọn (suy từ code, chưa chạy thử). Cần xem lại trước khi dùng kiểu 4 |
| `RemindMeetingSchedule` (nhắc lịch họp) | ĐỔI | Mỗi phút. Cần `ENABLE_JOB_REMIND_MEETING_SCHEDULE`. Lấy mọi eform có `timeMeeting.dayMeeting` từ hôm nay trở đi (quét mọi eform có trường này, không lọc mẫu form). Gửi mẫu `REMIND_MEETING_SCHEDULE` cho người tạo phiếu khi còn đúng 10 hoặc 20 phút tới giờ họp (chia hết 10, dưới 30) | Mỗi 5 phút. Lọc theo mẫu form họp `FORM_TEMPLATE_MEETING_ID` và ngày họp bằng hôm nay (so chuỗi ngày dạng UTC ISO, có thể lệch múi giờ [?]). Không kiểm WorkShift. Gửi khi còn 25 đến 30 phút, thêm khoá `[rfa_link_click_here]` | [V4] | v4 có thể gửi 2 lần nếu 2 lần chạy cách nhau 5 phút cùng nằm trong khoảng 25-30 [?]. Cần đặt `FORM_TEMPLATE_MEETING_ID`, nếu không job không chọn được eform nào |
| `DigiSignService` consumer ký số CMC (RabbitMQ) | ĐỔI LỚN | Chỉ nạp khi có `RABBIT_MQ_URL`. Exchange `DIGI_SIGN_EXCHANGE` (mặc định `digisign`, x-consistent-hash), routing key `22`, queue cố định `sign`. Chỉ ký kiểu CMC: gọi SOAP tới URL CMC viết cứng trong code. Lỗi (kể cả lỗi tạm) thì trả `Nack(requeue=true)` vô hạn. Báo lỗi chỉ ghi log và đánh Fail, không mail | Chỉ nạp khi có `RABBIT_MQ_URL` VÀ `DIGI_SIGN_EXCHANGE` (mặc định rỗng). Queue = `DIGI_SIGN_QUEUE` (mặc định `sign`). 2 loại: CMC (URL lấy từ setting `API_ESIGN_SERVER_CMC`, kiểm URL hợp lệ, lấy vị trí chữ ký qua dịch vụ `getPositions`/`getSizePage`) và INTERNAL (gửi PDF + chứng thư .pfx của user tới dịch vụ ký PDF cấu hình trong `ENCRYPT_URL_DIGI_SIGN_PDF`). Số lần ký lại tối đa `MAX_COUNT_RE_SIGN_CKS` (mặc định 3), hết lượt thì Fail. Fail thì ghi activity log và gửi mail `DIGITAL_SIGNATURE_RABBIT` tới `LIST_EMAIL_ADMIN_SENDMAIL_SIGN` cộng email người ký. Dùng lại file đã ký ở thư mục `signed`. Sau khi bước cuối ký xong và loại phiếu bật `creatDms` thì tạo DMS | [V4] | Phải đặt `DIGI_SIGN_EXCHANGE` rõ ràng (Doji đang dựa vào mặc định `digisign`). Phải chạy riêng process (xem "Entry point"). Ký nội bộ trong code dùng mật khẩu và serial chứng thư cố định chứ không lấy từ setting (rủi ro bảo mật, không ghi giá trị ở đây) |
| `ExportData` xuất Excel nền | THÊM ở v4 | Không có | Mỗi ngày 00:00. Lấy các bản ghi xuất dữ liệu trạng thái `IS_PROCESSING`; gọi API `URL_EXPORT_EXCEL_API` (timeout 180s) dựng file xlsx theo cấu hình cột của màn hình, tải lên SharePoint, đánh `DONE`. Nếu `isSentEmail` thì gửi mail `EXPORT_DATA_EXCEL_FILE` kèm file cho người yêu cầu | [V4] | Người dùng phải chờ đến nửa đêm mới nhận file. Lỗi: `if (!config) return` thoát cả vòng khi một màn hình thiếu cấu hình, bỏ qua các bản ghi sau |
| `AlertRequestAdvance` nhắc hoàn ứng | THÊM ở v4 | Không có | 7h hằng ngày, chỉ khi có WorkShift. Lấy eform có `return_time` trong khoảng [hôm nay - `DAY_ALERT_REQUEST_ADVANCE` ngày, hôm nay], phiếu thuộc loại `ID_REQUEST_TYPE_ADVANCE` và chưa có phiếu hoàn ứng (`item1` không tồn tại). Gửi mẫu `REMIND_REQUEST_ADVANCE` cho người yêu cầu (`requester.workEmail`) | [V4] | Cần tạo mẫu mail `REMIND_REQUEST_ADVANCE` và 2 setting, nếu không job ném lỗi "không có email template" (bị nuốt, không gửi) |
| `CreateCert` tạo chứng thư số nội bộ | THÊM ở v4 | Không có | Chỉ chạy trong tiến trình `IS_DIGISIGN_JOB=YES`. `CRON_JOBS_CREATE_CERT` hoặc mặc định 00:00. Cần `ENABLE_INTERNAL_ACCOUNT`. Với mỗi user (theo lô 40): tạo chứng thư .pfx dùng chung, tạo ảnh chữ ký mặc định, tải lên SharePoint (`SP_URL`), tạo tài khoản ký số nội bộ; `ENABLE_INTERNAL_DEPARTMENT_ACCOUNT` cho tài khoản theo phòng ban | [V4] | Cần SharePoint + dịch vụ ký PDF. Không bật `ENABLE_INTERNAL_ACCOUNT` thì job thoát |
| `MonthlySuppliesReminder` nhắc vật tư tháng | THÊM ở v4 | Không có | `CRON_MONTHLY_SUPPLIES_REMINDER` hoặc mặc định `* 6 * * *`. Cấu hình JSON `MONTHLY_SUPPLIES_REMINDER_CONFIG` (`enable`, `day` 1-28, `requestTypeId`, `principalIds`, `simulateDate` chỉ dùng QA). Ngày gửi thật = ngày `day`, hoặc lùi tối đa 14 ngày tới ngày gần nhất có WorkShift. Nếu hôm nay trùng thì gửi mẫu `MONTHLY_SUPPLIES_REMINDER` (có link tạo phiếu) cho người nhận, chia lô 5 | [V4] | Cron mặc định `* 6 * * *` chạy mỗi phút từ 6:00 đến 6:59; không có chống gửi trùng nên đúng ngày gửi mỗi người có thể nhận khoảng 60 mail. Phải đặt `CRON_MONTHLY_SUPPLIES_REMINDER` (ví dụ `0 6 * * *`) |
| `SaveStatusIntegration` đẩy trạng thái liên thông | THÊM ở v4 | Không có | Mỗi 2 giờ, không có cờ bật/tắt. Lấy phiếu "liên thông" (có `clonedByReqId`, `item1`, `drUrl`) được sửa trong ngày. Nhóm theo `drUrl`, POST `{drUrl}/rfa/integration-request/sync` kèm danh sách `{idOrigin,id,status}` và một khoá chung cố định | [V4] | Đối tác nhận ở endpoint `integration-request/sync`. Khoá chung viết cứng trong code ở cả 2 đầu (và `console.log` ra); gọi http/https không cấu hình TLS agent |
| `SyncWorkConfirmationReport`, `SyncKPIEvaluationReport`, `SyncBusinessTripReport` | THÊM ở v4 | Không có | Mỗi 12 giờ (env `CRON_SYNC_*_REPORT`). Đồng bộ theo `ReportSyncHistoryEntity`: lần đầu xoá và dựng lại toàn bộ bảng dữ liệu báo cáo (phiếu không phải Draft, lọc theo category của setting), các lần sau chỉ xử lý phiếu `modified` từ (lần thành công trước - 1 giờ). Người chạy: `SYSTEM_USER_ID` | [V4] | Báo cáo xác nhận công / KPI / điều động công tác đọc từ bảng đã đồng bộ nên số liệu chậm tối đa 12 giờ |
| `UpdateUserHandleRequest` | THÊM ở v4 | Không có | 22:00 hằng ngày (cờ `ENABLE_JOB_UPDATE_USER_HANDLE` đang bị comment nên luôn chạy). Duyệt phiếu không phải Draft (giới hạn theo `JOB_UPDATE_USER_HANDLE_LIMIT_CREATE` ngày sửa gần nhất), tính lại `currentHandler` và `processedBy` từ các task rồi ghi vào phiếu (lô 25) | [V4] | Ghi lại hàng loạt phiếu mỗi đêm; hai trường này chỉ có ở entity v4 |
| Controller `overdue-date-mail/send-mail` (gọi tay) | KHÔNG ĐỔI (chết ở cả hai) | `OverdueDateMailController` gọi `handleSendMail()` | Như v35 | | Cả hai bên đều không đăng ký `controllers` trong `AppModule` nên endpoint không tồn tại; nginx v35 có route tới 26295 còn v4 đã bỏ |
| `core-jobs` `OverDateNotificationLimits` | KHÔNG ĐỔI | Mỗi phút: người dùng đặt khung giờ giới hạn nhận thông báo; ngoài khung giờ thì gửi bù mail đã giữ rồi xoá bản ghi giới hạn | Như v35 (chỉ thêm 1 dòng log) | | v4 core-jobs chạy ở cổng 26297, thêm xác thực Azure OIDC cho DB |
| `clients/tnt-api` | KHÁC HẲN (tên giống, nội dung khác) | Job `SendEmailChangeCTHS` 23:00: gửi mail/thông báo cho thủ thư và chủ sở hữu về hồ sơ tài liệu (CTHS) được tạo/xoá trong ngày (app TVTL-TT) | Job `SyncJob`: đồng bộ phòng ban, nhóm, người dùng từ API ngoài (README ghi nguồn OOS/Outsystems, tên hàm ghi iHRP), cron `SYNC_DEP/GROUP/USER_CRON_JOB` (mặc định `11 11 1 1 *` UTC+7, tức gần như không chạy nếu không đặt env) | [V4] | v4 không có TVTL-TT nên mất mail 23:00. Đồng bộ nhân sự là tính năng mới, cổng 26289 |
| `clients/thadico-api` | THÊM ở v4 | Không có | Đồng bộ phòng ban, nhóm, người dùng từ iHRP Thadico: phòng ban 12h và 20h, người dùng 13h30 và 21h30 (UTC+7), nhận thêm sự kiện RabbitMQ `SYNC-USER` (theo README) | [V4] | Chỉ dùng cho khách Thadico |

Ghi chú: `RemindMeetingSchedule` v4 không dùng WorkShift, chỉ cần `ENABLE_JOB_REMIND_MEETING_SCHEDULE`, mẫu form họp và ngày hôm nay. Các job v4 có kiểm WorkShift (đã grep): `overdue-mail` (3 hàm: sắp đến hạn, quá hạn, mail phòng họp cho bộ phận hỗ trợ), `notificationNeedToHandleMail`, `alert-request-advance`, `monthly-supplies-reminder` (dùng để chọn ngày gửi).

### Email và mẫu email

**Enum `EmailTemplate`** (rfa `consts/index.ts`, so từng mã): v35 54 mã, v4 63 mã.
- Bỏ ở v4: `TASK_RECALL` (đổi tên thành `TASK_REVOKE`, cùng ý nghĩa thu hồi phê duyệt: gửi cho người xử lý các task bị đóng; đã nêu ở báo cáo trước).
- Mã mới ở v4 (9 mã, ngoài `TASK_REVOKE`): `TASK_SUBMIT_NEXT_APPROVERS` (báo người duyệt các bước sau khi trình), `TASK_PROGRESS_STEP_N` (báo tiến độ theo bước), `DIGITAL_SIGNATURE_RABBIT` (báo ký số thất bại), `EXPORT_DATA_EXCEL_FILE` (xuất Excel nền xong), `REPORT_EXPORT_SUCCESS` và `REPORT_EXPORT_FAIL_EMAIL` (xuất báo cáo), `REMIND_REQUEST_ADVANCE` (nhắc hoàn ứng), `MONTHLY_SUPPLIES_REMINDER` (nhắc vật tư tháng), `DRIVER_DISPATCH_EVENT_EMAIL` (điều xe). Nội dung mẫu nằm trong DB (collection mẫu email), không tìm thấy seed trong repo cho các mã này. Môi trường Doji phải tạo thêm các mẫu này (hoặc tính năng sẽ báo "không có email template").
- Mẫu cũ trong DB của Doji theo mã `TASK_RECALL` cần ánh xạ sang `TASK_REVOKE`.

**Dịch vụ gửi lõi `CoreEmailService`** [V4] (v35 sửa khoảng 44 dòng, v4 thêm khoảng 371 dòng):
- v35: lấy cấu hình SMTP (hoặc API NetCore khi `SEND_MAIL_USE_API_NETCORE`), gửi nodemailer kiểu "bắn rồi bỏ" (không đợi, không trả kết quả).
- v4: `EMAIL_WHITELIST` (setting JSON): nếu có, chỉ giữ người nhận nằm trong danh sách (to/cc/bcc) và log những người bị loại; dùng để chặn mail ở môi trường thử. Nếu lọc xong không còn người nhận thì chỉ log, luồng vẫn tiếp tục (nodemailer sẽ báo lỗi và bị bắt).
- v4: `EMAIL_QUEUE_ENABLED` + `EMAIL_QUEUE_NAME`: đẩy mail vào hàng đợi RabbitMQ hoặc Azure ServiceBus (chọn theo setting `INTEGRATION_METHOD_WHEN_APPRVOAL_IS_COMPLETED`, dùng chung với luồng tích hợp, và `RABBITMQ_INTEGRATION_APPROVED_ROUTING_KEY` làm routing key). Bộ nhận `EmailQueueSubscriberService` tự đăng ký khi khởi động ở mọi tiến trình có nạp core services, kéo mỗi lần `EMAIL_QUEUE_BATCH_SIZE` (mặc định 3), cách `EMAIL_QUEUE_BATCH_DELAY_MS` (mặc định 7000 ms). Đẩy hàng đợi lỗi thì gửi trực tiếp. Có truyền `callback` hoặc `skipQueue` thì bỏ qua hàng đợi.
- v4: gửi theo chunk (`SEND_EMAIL_CHUNK_SETTING`, mặc định 100 người/chunk, nghỉ 100.000 ms giữa chunk), tên người gửi theo `MAIL_SENT_NAME_CONFIG`, trả `SendMailResponse` (SUCCESS/FAIL/IN_QUEUE). Hàm gửi nay `await`; danh sách trên 100 người sẽ giữ request khoảng 100 giây giữa các chunk (suy từ code, chưa chạy).
- v4: `EmailNotificationLogService` (log mail PENDING/SUCCESS/FAILED, có retry) có sẵn nhưng chỉ ghi khi caller truyền `logOptions`; code RFA đã đọc không truyền nên log này chưa dùng cho mail RFA. Constructor `CoreEmailService` v4 bắt buộc có `EmailNotificationLogService`; `SendMessageQueue` là `@Optional`.

**Dịch vụ email RFA `EmailService`** [V4] (khoảng 600 dòng):
- `DISABLE_SEND_MAIL_BY_LOGIN_NAME`: bật thì không dùng `loginName` làm địa chỉ dự phòng khi user không có `workEmail` (mail ủy quyền, mail thông báo cá nhân, mail trong luồng; v35 luôn dự phòng).
- `LIST_MAIL_ONLY_SEND_NOTIF` (JSON danh sách mã mẫu): mẫu nằm trong danh sách thì chỉ tạo thông báo trong app, không gửi mail, và cho phép không có bản ghi mẫu mail miễn mã nằm trong danh sách.
- `SHOW_NOT_AVAILABLE`: ô trống trong mẫu mail hiện "Không có". Lỗi: ở mail thông báo dataroom, biểu thức `value || showNotAvailable ? 'Không có' : ''` làm mọi giá trị có thật bị thay bằng "Không có" (chỉ ảnh hưởng mẫu `TEMPLATE_UPLOAD_DATAROOM_NOTIFICATION`).
- Link trong mail: `RFA_MAIL_OPEN_FORM_URL` (mặc định `?url=/rfa/rfa-detail`) cộng `&activeTab=Exchange` khi có bình luận; thêm link tới màn mượn ECM (`[link_ecm_tai_day]`).
- Khoá thay mẫu mới: `rfa_submission_for_approval_date`, `rfa_counter`, `current_step_name`, `current_step_approve`, `eform_description`, `link_ecm_*`; `FIELD_EFORM_EMAIL` (ánh xạ khoá tuỳ ý từ dữ liệu eform; giá trị có thể là hàm JS dạng chuỗi chạy bằng `new Function`, cần giới hạn quyền sửa setting).
- Tuỳ chọn đính kèm theo nhóm (file chính, file đính kèm, file trong eform), người thực hiện tuỳ chỉnh (`customUser`), mail "chia sẻ thông tin để xem xét" (`sendMailShareReviewInformation`, đính kèm bản PDF xuất theo mẫu), mail chia sẻ phiếu có thêm kiểu "gỡ chia sẻ" (`sendWhenRemove`).
- Người nhận: nguyên tắc không đổi (người duyệt, người yêu cầu, referrers, người được chia sẻ), v4 thêm người duyệt các bước sau khi trình (`TASK_SUBMIT_NEXT_APPROVERS`) và thông báo ECM song song (xem Tích hợp).

**Power Automate**:
- v35: sau khi tạo task, POST từng người duyệt (loginName) tới URL `URL_POWER_AUTOMATE` (thiếu setting thì dùng URL Logic App mặc định viết cứng trong code, có ở cả hai bên); loại trùng theo loginName; link phiếu dạng `#/rfa-detail/{id}`.
- v4: vẫn làm như vậy khi không bật Power Automate theo bước. Khi bật `allowSendPowerAutomate` ở cấu hình luồng: mỗi bước có `notiStepsPowerAutomate` chỉ định mẫu mail riêng, thân mail dựng từ mẫu rồi đổi sang Markdown gửi qua Power Automate, bước không có mẫu thì bỏ qua; không loại trùng người; nếu có `URL_CREATE_NOTIF_ECM_FROM_RFA` thì tạo thêm thông báo ECM qua webhook (`disableSendMail=true`). Link phiếu dạng `?url=/rfa/rfa-detail/{id}`. Phiếu mượn ECM (`disableSendMail`) và luồng `disabledSendMailApprove` bỏ qua hẳn. Người nhận vẫn là các approver (hoặc checker).

**Thông báo (`NotificationRFAService`)** [V4]: đẩy cập nhật realtime qua RabbitMQ (`SOCKET_IO_EXCHANGE`, thay cho `socket.io-client` + `ENABLE_WEB_SOCKET` của v35), ghi kép sang bảng thông báo tối ưu, `DISABLE_NOTIFICATION_WITH_APP` (tắt thông báo theo app), mẫu không có hành động thì vẫn tạo thông báo với `NO_ACTION` (v35 bỏ qua), có phân trang kèm đếm chưa đọc.

### Tích hợp

- **API tạo DMS từ RFA** (`IntegrationService.createDMSFromRFA` gọi `API_CREATE_DMS_FROM_RFA`): v4 đổi cách dựng dữ liệu: có `mappingRules` ánh xạ giá trị eform sang đơn vị ban hành (`issuingUnit`); nếu bật `ENABLE_SIGN_EXPORT` và phiếu có PDF đã ký thì gửi bản PDF đã ký (không đóng dấu mờ, không kèm lịch sử) thay vì file chính; lịch sử phê duyệt bỏ các hành động tự động (auto-return, auto-cancel) và lấy nhãn hành động theo bảng i18n; tham số người thực hiện truyền vào được (để dùng từ job ký số). v4 gọi hàm này từ consumer ký số sau khi ký xong.
- **Cờ `ENABLE_HTTPS_AGENT` và `rejectUnauthorized:false`** [V4, giảm an toàn]: v35 chỉ gắn `https.Agent({rejectUnauthorized:false})` khi `ENABLE_HTTPS_AGENT` bật. v4 bỏ cờ này ở `callAPICreateDMS`: URL bắt đầu `https://` thì luôn tắt kiểm tra chứng chỉ TLS, `http://` dùng agent thường. Ở `request-integration.service.callWebhooks` (webhook tạo RFA từ ECM) v4 vẫn đọc cờ `ENABLE_HTTPS_AGENT` như v35. Ở `WorkflowTaskService.callWebhooks` và `callWebhooksAfterCompletedApprove` không có agent riêng (dùng mặc định axios, tức có kiểm tra chứng chỉ).
- **Webhook ECM** (v4): sau khi phiếu hoàn thành duyệt, ngoài `WEB_HOOKS_AFTER_REQUEST_COMPLETED` (có ở v35), v4 gọi thêm `WEB_HOOKS_AFTER_REQUEST_INTEGATION_ECM_COMPLETE`. Ở đoạn này giá trị `true` bị đặt nhầm vào mảng của `Promise.all` thay vì làm tham số `internal`, nên header `x-internal-key` không được gửi cho webhook sau duyệt (trái ý định của code; chưa chắc ECM có yêu cầu header này). `WorkflowTaskService.callWebhooks` thì luôn gửi `x-internal-key`.
- **Tạo RFA từ phiếu mượn ECM** (v4, mới): `POST request/create-rfa-integration` (decorator `@Job`, gọi nội bộ bằng khoá `x-internal-key` = `INTERNAL_API_KEY_JOB`). Tạo phiếu nháp và eform theo loại phiếu, mẫu, quy trình ECM chỉ định, liên kết (`ECM_BOR`), tự trình duyệt với người dùng chỉ định rồi gọi lại webhook `apiCallbackUrl` kèm `{rfaId, id, userId, phieuMuonId}`. Bỏ qua mail/Power Automate mặc định cho approver (ECM tự báo).
- **Thông báo ECM** (v4, mới): khi chia sẻ phiếu hoặc trình duyệt, gọi webhook `URL_CREATE_NOTIF_ECM_FROM_RFA`. Lỗi webhook bị nuốt, không làm hỏng luồng.
- **Liên thông giữa đơn vị** (v4, mới): `IntegrationRequestController POST integration-request/sync` (`@Public`) nhận `{list,secretKey}` rồi tạo/cập nhật bản ghi `IntegrationRequest`; khoá kiểm tra là chuỗi cố định trong code, không phải cấu hình, và còn bị `console.log` ra. Cặp với job `SaveStatusIntegration`. Coi là điểm yếu bảo mật nếu bật liên thông.
- **Ký số**: xem hàng `DigiSignService` ở bảng job.
- **Đồng bộ nhân sự**: xem `tnt-api`, `thadico-api`. v35 có `shb-api` (ESB 12h/20h), `amv-api` (D365 mỗi 30 phút), `namlong-api` (HRM 23h) cho khách khác, mất khi chuyển sang v4.

### Entry point và triển khai

| Mục | v35 `apps/api` | v4 `backend-rfa/apps/api` | Hệ quả khi triển khai |
|---|---|---|---|
| Module nạp | `CoreModule` + `RFAModule`; thêm DMS, AM, TVTL, TVTL-TT, Intranet, Dataroom nếu env `DMS_APP_ENABLED`/`AM_APP_ENABLED`/`TVTL_APP_ENABLED`/`TVTL_TT_APP_ENABLED`/`INTRANET_APP_ENABLED`/`DATAROOM_APP_ENABLED` = `YES` (kèm route `/dms`, `/am`...) | Chỉ `CoreModule` + `RFAModule`. File `environments/index.ts` rỗng, các cờ trên bị bỏ | Doji dùng AM (KHCV) nên không thể gộp chung vào một API như cũ; AM, DMS... phải chạy ở dịch vụ khác. Route `/api/am/...`, `/api/dms/...` trên cùng host sẽ không còn trừ khi có nginx hoặc dịch vụ khác chuyển tiếp |
| Seed khi khởi động | `coreSeed` + `rfaSeed` + `dmsSeed` (nếu bật) + `amSeed` (nếu bật) | Chỉ `rfaSeed` | Dữ liệu seed core phải do `backend-core` (cổng 28290, gọi `coreSeed`) chạy. Nếu chỉ triển khai RFA API thì không có seed core |
| Cổng | `PORT` (mặc định 26293) | Cố định 28291 (dòng `coreEnvironment.port` bị comment) | Biến `PORT` không còn tác dụng. nginx v4 `proxy_pass` tới 28291. Healthcheck đổi từ `/api/misc/healthcheck` sang `/api/rfa/misc/healthcheck` |
| Gọi giữa dịch vụ | Không cần (monolith) | `crossServiceProvider.initialize({ backendApiCoreUrl: BACKEND_API_CORE, backendApiRfaUrl: BACKEND_API_RFA })`, `CrossService.callCoreApi/callRfaApi` kèm header `fx-authorization` chuyển tiếp | Phải đặt hai biến này, nếu không các lệnh gọi chéo ném "Chưa initialize() cho core url". Đã thấy `CrossService` chỉ được inject ở `misc.controller` (chưa chắc có luồng nghiệp vụ khác dùng) |
| Kết nối DB | `ensureIndexes: true`, chỉ dùng chuỗi kết nối | `ensureIndexes: false` ở API (jobs vẫn `true`), hỗ trợ Azure managed identity/OIDC (`AZURE_AUTHEN_BY_MANAGER_IDENTITY`, `DB_URL_OIDC`) | API không tự tạo index; phải để job hoặc script tạo, nếu không truy vấn chậm trên DB mới |
| Cấu hình môi trường | `process.env` trực tiếp, secrets qua vault `eofficev3` | `getEnv`, vault `eofficev4` (`PROVIDER`, `KEY_VAULT_NAME`) | Cần chuyển mount-path vault |
| Tiến trình job | Cùng container API: `ecosystem.config.js` chạy `rfav2` + `core-jobs` + `rfav2-jobs` (tắt bằng `RFA_JOBS_DISABLED`), cộng `dms`, `am`, `tnt`, `vin`, `namlong`, `shb`, `amv` theo cờ | Container riêng (`Dockerfile-job`, `ecosystem.job.config.js`), chỉ khởi động khi `RFA_APP_ENABLED=YES`; tên tiến trình `rfav2-jobs` hoặc `rfav2-digi-sign-jobs` khi `IS_DIGISIGN_JOB=YES`. `core-jobs`, `thadico-api`, `tnt-api` nằm ở repo backend-core | Cần ít nhất 2 container job cho RFA (nhắc việc và ký số), cộng core-jobs. Thiếu `RFA_APP_ENABLED=YES` thì container job không chạy gì. Đã bỏ route nginx `/api/overdue-date-mail/` (vốn chết) |
| Chế độ digisign | Gộp trong `rfa-jobs` | `IS_DIGISIGN_JOB=YES` thì `jobs = [CreateCert]`, `services = [DigiSignService]` (loại hẳn mọi job nhắc việc); ngược lại không nạp `DigiSignService` | Hai process loại trừ nhau. Mô hình v4 cần 2 deployment cùng image |
| Cổng jobs | 26295 (rfa-jobs), 26297 (core-jobs) | 26295 (rfa-jobs), 26297 (core-jobs), 26289 (tnt-api) | Không đổi |
| Phụ thuộc build | Mã core/RFA nằm cùng repo (`@ngo-backend/*`) | Core là gói npm `@ngo/backend` 0.7.73 và `@ngo/backend-entity` 0.2.24 (import `@ngo/backend/dist/ts`) | Phải truy cập được registry/artefact của hai gói; sửa core không còn nằm trong repo RFA |

### Chi tiết các chức năng đổi logic

**1. Mail sắp đến hạn / quá hạn (`OverDueMail` + `OverDueWorkflowTask` + `JobMailService`)**
- v35: một hàm `handleSendMail` gọi tuần tự `exec('overdueDate')` rồi `exec('dueDate')`, chạy ở 7h và 16h (Thứ 2-6 sau [DOJI] 2190d858b2). Mỗi lần chạy cả hai loại nên task "đến hạn trong hôm nay" nhận mail cả lúc 7h và lúc 16h.
- v4: hai hàm riêng. `handleSendMailUpcomingDue` đặt cửa sổ `[now, now + N giờ]` (N = `..._BEFORE_HOURS`, mặc định 1), `handleSendMailUpcomingOverDue` đặt cửa sổ `[now - M giờ, now]` (M mặc định 24). Cả hai: `status = IN_PROGRESS`, `outcome = DRAFT`.
- Thêm điều kiện: `ENABLE_SEND_OVERDUE_MAIL` + có `WorkShift` hôm nay. Lý do bỏ qua được log ra (v35 nuốt im lặng).
- Dữ liệu gửi kèm: v4 thêm "hạn xử lý" (`[rfa_due_date]`, `DD/MM/YYYY HH:mm`) vào bảng trong mẫu.
- Mẫu `UPCOMING_DUE_JOB_EMAIL_TEMPLATE` v4 có lọc `deleted != true`; mẫu `TASK_OVERDUE` thì không lọc (giống v35).
- `JobMailService` v4 thêm `EMAIL_WHITELIST` (bản sao logic của CoreEmailService, nhưng gửi thẳng qua nodemailer, không qua hàng đợi; khi không còn người nhận chỉ log và vẫn gọi `sendMail`, sẽ lỗi và bị bắt).
- Người nhận không đổi: mỗi người duyệt (user, hoặc từng thành viên khi là nhóm) một mail gom các phiếu của họ, gửi theo `workEmail`.

**2. Bỏ qua task quá hạn (`SkipTaskOverDue`)** như bảng trên. Khi chạy hai bản song song: cùng bước `skipStepWhenOutOfDate` với `outcomeAfterSkip=RETURNED` thì v35 trả lại rồi cố duyệt (kết quả thực tế phụ thuộc trạng thái task sau khi trả lại; lỗi bị nuốt), v4 chỉ trả lại. `isJobAuto=true` được truyền cho return/reject ở v4 để nghiệp vụ biết là tự động (chưa đọc hàm đích nên không rõ tác động cụ thể).

**3. Nhắc họp (`RemindMeetingSchedule`)**: v35 gửi khi còn 10 và 20 phút (2 mail/cuộc, chạy mỗi phút); v4 gửi một lần khoảng 25-30 phút trước (chạy mỗi 5 phút), chỉ cho eform thuộc mẫu form họp và ngày hôm nay, có link phiếu. Người nhận vẫn là người tạo phiếu (`createdBy.workEmail`).

**4. Mail tổng hợp việc cần xử lý**: giờ gửi từ 15h Thứ 2-6 thành 7h các ngày có WorkShift; chia khối và nghỉ theo setting. Điều kiện chọn người và danh sách không đổi.

**5. Ký số (`DigiSignService`)**: v35 xử lý một kiểu CMC, thất bại thì Nack requeue ngay (không giới hạn lần thử, không báo ai). v4: đếm `countSign`, đủ `MAX_COUNT_RE_SIGN_CKS` thì dừng; thất bại sau cùng thì đánh `Fail`, ghi activity log `SIGN_REQUEST`, gửi mail mẫu `DIGITAL_SIGNATURE_RABBIT` cho `LIST_EMAIL_ADMIN_SENDMAIL_SIGN` cộng người ký. Có nhánh ký nội bộ, lấy vị trí chữ ký tự động qua dịch vụ ngoài, dùng lại bản đã ký ở `signed/`, và sau bước cuối tạo DMS nếu loại phiếu `creatDms`. Tài khoản ký tìm theo `username` và `type` (v35 chỉ theo `username`).

**6. Hàng đợi email**: xem phần Email. Tác động vận hành: nếu `EMAIL_QUEUE_ENABLED` bật, mail từ mọi process (API và jobs) chuyển sang hàng đợi và chỉ gửi khi có process nào đó đang đăng ký bộ nhận (mọi process có core services đều đăng ký), tốc độ mặc định khoảng 3 mail mỗi 7 giây (chậm khi gửi hàng loạt; chỉnh `EMAIL_QUEUE_BATCH_SIZE`/`EMAIL_QUEUE_BATCH_DELAY_MS`).

**7. Xuất dữ liệu Excel nền** là chức năng mới; chạy một lần/ngày lúc 00:00 xử lý bản ghi `IS_PROCESSING` do API tạo.

### Chỉ có ở v35 (có thể mất)

- Nhắc việc cố định Thứ 2-6 theo yêu cầu Doji (ticket 88467): mất vì v4 dùng `WorkShift` thay lịch cứng (rủi ro nếu không có lịch làm việc).
- Lần nhắc "sắp đến hạn/quá hạn" lúc 16h; nhắc họp ở mốc 10 và 20 phút trước; tổng hợp "việc cần xử lý" lúc 15h; nhắc quá hạn tính theo ngày (`..._BEFORE_DAYS`); nhắc áp dụng cả task đang chờ bổ sung/hỗ trợ/tạm dừng.
- Consumer ký số kiểu "thử lại vô hạn" và việc đăng ký consumer chỉ cần `RABBIT_MQ_URL` (mặc định exchange `digisign`).
- `ENABLE_HTTPS_AGENT` điều khiển việc tắt kiểm tra TLS cho API tạo DMS.
- Mẫu mail `TASK_RECALL` và toàn bộ luồng recall (đổi tên sang revoke ở v4).
- Job `SendEmailChangeCTHS` (TVTL-TT 23:00), jobs AM (nhắc deadline, báo cáo tiến độ, tuần), DMS (hiệu lực, nhắc phản hồi, mail công văn), TVTL (nhắc phiếu mượn): thuộc app ngoài RFA nên không có trong `backend-rfa`.
- Clients của khách khác: `amv-api` (D365 mỗi 30 phút, xoá job quá hạn, đếm lượt xem), `namlong-api` (HRM, quyền hết hạn, hiệu lực tài liệu, 23h), `shb-api` (ESB 12h/20h, 13h30/21h30), `vin-api`.
- Seed core + dms + am chạy chung với API; bật module theo env trong một process.
- Gọi tay `overdue-date-mail` (chết ở cả hai nên không tính là mất thực sự).

### Chỉ có ở v4

- 9 job: `ExportData`, `AlertRequestAdvance`, `CreateCert`, `MonthlySuppliesReminder`, `SaveStatusIntegration`, `SyncWorkConfirmationReport`, `SyncKPIEvaluationReport`, `SyncBusinessTripReport`, `UpdateUserHandleRequest` (xem bảng).
- Cron đặt qua env: `CRON_NOTIFICATION_NEED_TO_HANDLE_MAIL`, `CRON_JOBS_CREATE_CERT`, `CRON_SYNC_*_REPORT`, `CRON_MONTHLY_SUPPLIES_REMINDER`, `CRON_SKIP_TASK_OVERDUE`; cờ `IS_DIGISIGN_JOB`, `SP_URL`.
- Hàng đợi email, `EMAIL_WHITELIST`, `EmailNotificationLog`, `LIST_MAIL_ONLY_SEND_NOTIF`, `SHOW_NOT_AVAILABLE`, `FIELD_EFORM_EMAIL`, `DISABLE_SEND_MAIL_BY_LOGIN_NAME`, `RFA_MAIL_OPEN_FORM_URL`.
- Webhook và tích hợp ECM, `integration-request`, tạo RFA từ phiếu mượn, DMS từ PDF đã ký, ánh xạ `issuingUnit`.
- Ký số: CMC theo setting, ký nội bộ, lấy vị trí chữ ký tự động, giới hạn số lần ký, mail báo lỗi.
- Realtime qua RabbitMQ thay socket client; bảng thông báo tối ưu; `DISABLE_NOTIFICATION_WITH_APP`.
- Entry point là dịch vụ RFA riêng, cổng 28291, `crossServiceProvider`, xác thực Azure OIDC cho Mongo/Cosmos, vault `eofficev4`.
- `thadico-api` (iHRP), `tnt-api` đổi thành đồng bộ nhân sự (OOS).

### Chưa chắc / chưa đọc

- Nội dung các mẫu mail trong DB (`TASK_REVOKE`, 9 mã mới, `REMIND_MEETING_SCHEDULE`...) không có trong repo; chưa đối chiếu.
- Bảng `WorkShift` của Doji có được nhập cho từng ngày làm việc hay không: chưa kiểm dữ liệu. `count` của `hasWorkshift` không lọc theo đơn vị (`pnl`), chỉ kiểm có bản ghi nào hôm nay.
- Các điểm suy từ đọc code mà chưa chạy thử: lỗi ưu tiên toán tử của `AutoCancelOverDue` kiểu 4 (v4); nhắc họp có thể gửi 2 lần (v4); lệch múi giờ khi so chuỗi ngày họp theo UTC ISO (v4); `monthly-supplies-reminder` gửi nhiều lần do cron mặc định; thiếu `x-internal-key` ở webhook sau duyệt; chunk gửi mail nghỉ 100 giây giữa các khối.
- `clients/tnt-api`: README ghi nguồn OOS (Outsystems) nhưng tên hàm ghi iHRP; chưa đọc kỹ endpoint thật. Mô tả "đồng bộ từ iHRP" khớp hơn với `thadico-api`.
- `isJobAuto=true` trong return/reject (v4): chưa đọc hàm đích để biết chính xác tác động (chưa chắc có bỏ qua gửi mail hay không).
- `ExportData` phụ thuộc dịch vụ ngoài `URL_EXPORT_EXCEL_API`; chưa xác định dịch vụ nào.
- Chưa đọc sâu: các điểm gọi webhook ngoài còn lại trong `request.service`; nội dung `DigiSignAccountService.createCertificate`; `message-processing.service` của core (nhận hàng đợi nội bộ).
- Chưa kiểm tra biến môi trường thực tế của môi trường Doji (cron env nào đang đặt); các kết luận dựa trên giá trị mặc định trong code.


---

## Core backend

Phạm vi đọc: v35 `libs/00.core`, `libs/00.core-service`, `libs/00.core-shared` (branch deploy/doji) so với v4 `backend-core` (controller), `backend-core-lib` (service, guard, shared), `backend-core-entity` (entity, env). Nhãn nguồn: [DOJI] = chỉ có ở deploy/doji, không có ở nhánh `v3/main` cục bộ; [V4] = v4 tự thêm/đổi; [?] = không xác định được nguồn (ví dụ có ở cả `v3/main` lẫn Doji).

Cách xác minh nguồn gốc: `git log --no-merges --since=2024-10-08` trên lõi v35 cho 25 commit. Đã kiểm từng SHA với `v3/main` cục bộ (mốc 2025-04-18, commit 9d87841f0): chỉ a349e12c55 là tổ tiên của `v3/main`; 24 SHA còn lại không phải tổ tiên. Tuy nhiên **nội dung** nhiều commit phòng ban (`searchDeparmentInfo`, `getAllUserInDepartmentsRecursion`, `ManageDepartmentInformation`) và sắp xếp `jobLevel` (principal) đã nằm trong `v3/main` dưới SHA khác, nên gán [?] (dùng chung v3 và Doji), không gán [DOJI]. Các mục **không có trong `v3/main`** (`disableSendEmail`, `syncStatus`, `autoCreate`, `clearCacheByLoginName`, bỏ `@Permissions` ở `removeSignature`, bỏ nhánh `TMS_PLAN`, `allowManageSignature` khi import, `level` khi import phòng ban) mới là [DOJI]. Lưu ý: `v3/main` cục bộ chỉ tới 2025-04-18 nên các commit Doji sau mốc này (syncStatus tháng 5/2025, clear-cache tháng 12/2025) không có cách so; v4 là nhánh phát triển sau (2026) nên có thể đã lấy lại một phần.

### Tóm tắt

- **Cụm phòng ban/cơ cấu tổ chức có mặt ở v4 gần nguyên văn** (nguồn [?], vì nội dung đã có trong `v3/main`): `searchDeparmentInfo`, `getAllHigherCode`, `getAllSubDepartment`, `updateKeyFieldsOfDepartment` (đồng bộ lại `departmentInfo` kiêm nhiệm của user), `checkDepartmentHaveUsers`, `softDeleteDepartment`, `getDataOrgExportExcel`, `getAllUserInDepartmentsRecursion`, quyền `ManageDepartmentInformation`; riêng `level` khi import phòng ban là [DOJI] và v4 đã có. Các route `/departments/...` cùng tên còn nguyên. Rủi ro nhỏ: v4 `getAllSubDepartment` mất `?.` nên gọi với mã không tồn tại sẽ ném TypeError (v35 trả `[]`).
- **Chỉ có ở Doji và bị mất/đảo ở v4 (cần port lại hoặc chốt bỏ)** [DOJI]: (1) `UserEntity.syncStatus` và `disableSendEmail` không còn trong entity và `updateUserValidation`; (2) `POST /users/clear-cache-by-login-name` + `clearCacheByLoginName` (commit cho Room web, màn Phân quyền phòng họp); (3) `RelatedItemEntity.autoCreate` và việc Doji bỏ nhánh `TMS_PLAN` ở related-item; (4) `removeSignature` bị gắn lại `@Permissions(ManageUser)`; (5) import Excel user cũ không còn `syncStatus: 'active'`, `manualCreated: true`, `allowManageSignature`. Ngoài ra sắp xếp `jobLevel` (số) ở people picker/`parsePrincipalIdsToUsers` có ở cả `v3/main` và Doji nhưng v4 đã đổi ([?]).
- **Xác thực viết lại hoàn toàn**: login trả cấu trúc khác (`isTemp`, `matchDevice`, 2FA, kiểm tra thiết bị), refresh token 7 ngày thành 14 ngày, user không có trong DB trả 404 thay 401, thêm LDAP/Keycloak/Teams/Power Automate/App token/Job key, phiên đơn (client phải gọi `/user-session/create` rồi gửi `x-session-id`). `AuthGuard` v4 dựng `CurrentUser` khác (khớp loginName không phân biệt hoa thường, thêm `idsCurrentAndParentDepartment`).
- **`getDataUsers` đổi hợp đồng và mất phạm vi quản trị theo PnL**: v35 giới hạn admin-PnL chỉ thấy user thuộc PnL của mình, trả `roleList` từng user, lọc theo `roles`/`pnls`; v4 bỏ cả ba (đổi sang aggregate, thêm lọc `deleted`, `exportExcel`, quyền theo listing-config).
- **Người dùng/phòng ban/nhóm có vòng đời đầy đủ ở v4**: kiểm tra trước khi ngừng/xoá (`check-can-*`), ngừng hoạt động (soft), kích hoạt lại, xoá cứng có sao lưu vào thùng rác. Ngừng/xoá phòng ban còn sửa trực tiếp collection `request-types` của RFA (ghép nối chéo ứng dụng).
- **Tệp đính kèm**: `rename` đổi từ cập nhật tiêu đề/`FileLeafRef` sang `moveTo(..., Overwrite)` theo `uuid` (đổi sang tên đã có sẽ ghi đè), `download` đổi từ đọc cả buffer sang stream, watermark chuyển từ app-setting sang tham số `showWatermark`, thêm cache PDF, upload chunk/base64; ba backend lưu trữ chạy theo **route riêng** (`attachments-minio`, `attachments-azure-storage`, `attachments-azure-file-storage`), không tự chuyển trong route `attachments`.
- **Cấu hình/cache**: app-setting bắt buộc `dataType`, xoá cứng (có thùng rác) thay soft delete, cache `getAll` phụ thuộc cờ app-setting `ENABLE_MASTER_DATA_CACHE` (mặc định tắt, nên không còn cache mặc định như v35); `listing-config`/`sidebar-configs`/`view-configs`/`master-data-*` là mới hoàn toàn.
- **Rủi ro bảo mật mới ở v4 cần xử lý khi merge**: `AuthService.login` ghi log nguyên body đăng nhập (kể cả mật khẩu) bằng `console.log`; `/notifications/sync-to-optimized` và `/reset-and-sync` không có `@Permissions` (bất kỳ user đăng nhập nào cũng drop/dựng lại collection `notification_user_states`); `/deactive-account` (`GET /:id`, `POST /create`) là `@Public`; `Auth2FaController` chưa thấy đăng ký vào `controllers[]`.
- **Hằng/env**: `isEnvTruly` vẫn export ở `backend-core-lib` (chỉ mất export ở `backend-core-entity` `99.core-shared`); `digiSignExchange` mất mặc định `'digisign'` (mặc định `''`, Doji phải đặt `DIGI_SIGN_EXCHANGE`); số biến env từ khoảng 38 lên khoảng 120 (ước lượng, hai file env trùng một phần), đọc qua `getEnv()` (hỗ trợ dấu gạch ngang khi `ENV_USE_DASH`).

### Bảng chức năng

| Chức năng | Trạng thái | v35 làm gì | v4 làm gì | Nhãn | Hệ quả khi merge |
|---|---|---|---|---|---|
| Login `/auth/login` (đầu vào, xác minh mật khẩu) | ĐỔI | Gọi `pnp.web.currentUser.get()` bằng tài khoản SharePoint để xác thực; domain chỉ dùng nếu client gửi; user không có trong DB: 401 | Cùng cách xác thực SP, thêm `isMobile/deviceId/deviceName`, `spFba:false`, domain mặc định từ env (`SP_DOMAIN`/`DOMAIN_LOGIN`); user không có trong DB: 404 | [V4] | Khi 2FA và kiểm tra thiết bị tắt, v4 vẫn trả `accessToken`/`refreshToken` (thêm `isTemp:false`, `matchDevice:true`) nên FE v35 vẫn đăng nhập được; khi bật 2FA/thiết bị thì trả `temporaryToken` hoặc `matchDevice:false` và FE v35 vỡ. |
| Token + refresh | ĐỔI | Access 15 phút, refresh 7 ngày; `refresh-token` chỉ kiểm tra user còn trong DB | Access 15 phút, refresh 14 ngày; `refresh-token` vẫn không kiểm tra 2FA/phiên | [V4] | Phiên đăng nhập kéo dài gấp đôi. |
| 2FA (TOTP) | THÊM ở v4 | Không có | Bật bằng `IS_TWO_FACTOR_AUTHENTICATION`; login trả `temporaryToken` (10 phút) + QR lần đầu (secret lưu vào user, QR hết hạn 6 tháng, gửi email mẫu `QR_CODE_2FA`); `POST /auth2fa/verify-otp` (window 2) đổi lấy token; `POST /auth/reset-qr` (quyền ManageUser) | [V4] | Cần `JWT_SECRET_KEY` + mẫu email. **Cảnh báo**: `Auth2FaController` (route `/auth2fa/verify-otp`) chưa thấy đăng ký trong `controllers[]`/module của `backend-core`, nên bước xác thực OTP có thể không hoạt động nếu không có chỗ đăng ký khác (chưa chắc; có handler `verify-otp` thứ hai ở `AuthController`, chỉ khi có `JWT_SECRET_KEY`). Tên ứng dụng trong QR là chuỗi cứng của khách khác (`GTEL`). |
| Kiểm tra thiết bị (mobile) | THÊM ở v4 | Không có | `DEVICE_VERIFICATION` + `isMobile` + `deviceId`: `UsersDeviceService.checkDevice`, sai thiết bị trả `matchDevice:false` | [V4] | Mặc định tắt. |
| Phiên đơn / đăng xuất | THÊM ở v4 | Không có phiên phía server (JWT thuần) | `SINGLE_SESSION_ENABLED=YES`: `POST /user-session/create` (409 nếu đã có phiên, hoặc force), `SessionGuard` bắt buộc header `x-session-id` ở mọi route trừ `@SkipSessionCheck/@Public/@Job/...`, lưu Mongo + Redis (TTL `SESSION_TTL_HOURS`); `logout`, `logout-all` | [V4] | Bật là FE phải gửi `x-session-id`, nếu không bị 401 `SessionRequired`. |
| Login LDAP/cookie `/auth/*` | THÊM ở v4 | Không có | `AuthController` (chỉ đăng ký khi có `JWT_SECRET_KEY`): `login` (LDAP, passport-ldapauth), `refresh`, `check-session`, `enable-2fa`, `verify-otp` (cookie `refresh_token`) | [V4] | Trùng đường dẫn `auth/login` với `LoginController`. Có `console.log` mật khẩu. |
| `AuthGuard` (các chế độ) | ĐỔI | Outlook (OBO qua Graph), `jwtKey` (token tự ký, issuer `eOffice v3` hoặc token cũ có `ExpiredTime`), hoặc token Graph (`/me`, fallback guest qua `/users`) | Thêm: `@Job` (header `x-internal-key`), `@AppAuth`, `@PowerAutomateAuth`, Teams, Keycloak (userinfo), `jwtSecretKey`; xác minh Graph bằng JWKS khi có `tenantId`; TTL token tuỳ chỉnh (`CUSTOM_ACCESS_TOKEN_TTL` dưới 1 giờ); chặn lại endpoint `@Public` theo setting `PROTECTED_PUBLIC_ENDPOINTS`; cache `CurrentUser` Redis (fallback bộ nhớ) | [V4] | Bỏ fallback guest bằng Graph `/users`, thay bằng quy tắc `#EXT#`. Cả hai bản còn secret Azure AD mặc định cứng trong code (không dán ở đây). |
| Dựng `CurrentUser` | ĐỔI | Khớp `loginName` chính xác (và chữ thường); cache bộ nhớ; user không có: 401 body rỗng | Khớp regex không phân biệt hoa thường, cắt khoảng trắng, nếu có `#` lấy phần sau; thêm `idsCurrentAndParentDepartment` (gồm cả phòng ban kiêm nhiệm); user không có: 401 kèm message | [V4] | Doji có commit đặt `tenant: 'common'` cứng ở nhánh Outlook ("Back lai code cu"); v4 viết lại nhánh này, cần test lại Outlook. |
| Tạo/sửa user | ĐỔI | `POST /users` (`addOne`), `PATCH /users/:id` (sysadmin hoặc admin PnL) | Giữ cả hai, thêm `POST /users/add-user` (tự gắn nhóm `Eoffice All Users` + nhóm phòng ban, đẩy lên SharePoint) và `POST /users/update-user` (xoá cache user; nếu `departmentInfo` đổi `jobTitle/directManager/employeeCode` thì gọi RFA `workflow-settings/change-approve-with-dep-infor`) | [V4] | Doji thêm field `syncStatus`, `disableSendEmail` không có trong v4. |
| Import Excel user | ĐỔI | `POST /users/importExcel`: khớp theo `loginName`, đặt `syncStatus:'active'`, `manualCreated:true`, truyền `allowManageSignature` (chỉ khi là boolean) | Giữ route cũ nhưng thân hàm là bản trước Doji (không `syncStatus`, `manualCreated` lấy từ dữ liệu). Thêm luồng mới `POST /users/compare-data-import` + `/import-excel` (`UserImportExcelService`): khớp theo `id`, nhóm phòng ban lấy theo `allUserGroup`, hỗ trợ kiêm nhiệm (`departmentInfo`), `type: contact`, `pnl` = phòng ban `isPnl` đầu tiên | [DOJI] [V4] | Luồng mới truyền `...item` nên `allowManageSignature` vẫn vào nếu file có; `syncStatus` không còn ở luồng nào. |
| Ngừng hoạt động / kích hoạt / xoá user | THÊM ở v4 | Chỉ `deleted` thủ công | `check-can-deactive-users` (chặn nếu còn task draft, cấu hình workflow, request-type tham chiếu), `deactive-users` (soft, `groups:[]`, gỡ khỏi SP), `active-users`, `check-can-delete-users` (form template, assignment, plan...), `delete-users` (xoá cứng, lưu thùng rác, gỡ SP) | [V4] | Thêm chức năng; cần quyền ManageUser. |
| `getDataUsers` (danh sách quản trị user) | ĐỔI | Body `{pageIndex,pageSize,filterValues,roleType}`; admin PnL chỉ thấy user trong PnL của mình; lọc `roles`, `pnls`, `groups`, `department`, `typeUser`; trả `roleList` mỗi user | Body `{filterValues,options{offset,limit,orderBy},exportExcel}`; aggregate Mongo, lọc `deleted`, `typeUser`; không phạm vi PnL, không `roleList` (có `get-roles-user` riêng); quyền qua `assertCanView('/settings/users',[ManageUser])` thay `@Permissions` | [V4] | FE v35 vỡ; admin PnL thấy toàn bộ user nếu listing-config cho phép. |
| `paginate` / `findAll` / `find-one` user | ĐỔI | `paginate` trực tiếp | Thêm `findAll`, `find-one`; `paginate`/`findAll` đi qua `MasterDataCacheService` (khi bật) và `stripPII` | [V4] | Cache PII đã có ở báo cáo khác. |
| Cơ cấu tổ chức (cây phòng ban) | KHÔNG ĐỔI + THÊM | Hàm Doji (đệ quy mã cha/con, cập nhật mã/tên/mã cha toàn cây, kiểm tra user kể cả kiêm nhiệm, soft delete, export Excel) | Giữ các hàm này, thêm `getAllSubDepartmentAggregate` (`$graphLookup`), `transferDepartment`, `addDepartmentDetail/updateDepartmentDetail`, org chart mới (`search-department-in-new-chart`, `get-data-dep-org-chart-render`), export có `viceHeadOfDepartment` | [?] (chung v3/main và Doji) + [V4] | Dùng được; chỉ cần test `getAllSubDepartment` với mã không tồn tại. |
| Ngừng/xoá phòng ban | THÊM ở v4 | `check-department-have-users`, `soft-delete-department` (Doji) | Thêm `check-can-deactive-department`, `check-can-delete-department`, `deactive-department` (soft, gỡ nhóm khỏi user, đóng request-type chỉ còn phòng ban đó), `active-department`, `delete-department` (xoá cứng + thùng rác), `assign-users-to-new-department` | [V4] | Hai luồng xoá cùng tồn tại (soft của Doji và cứng của v4). Cần thống nhất UI gọi cái nào. |
| Quyền theo phòng ban con | ĐỔI | `ManageDepartmentInformation` cho các route Doji; `get-all-sub-department` là `@Permissions` | `get-all-sub-department(-aggregate)` kiểm tra bằng listing-config `/settings/org-chart`; `idsCurrentAndParentDepartment` trong `CurrentUser` | [V4] | Quyền ở route `get-all-sub-department` đổi cơ chế. |
| Nhóm (group) | THÊM ở v4 | `getDataGroups` (ManageGroup), `addGroupSharepoint`, `importExcelDelUserInGroup`, `addUsersToSPGroups` | Route `get-data-groups` (kiểm tra listing-config), thêm `get-data-detail`, `add-users-to-groups`, `delete-users-out-groups`, `check-can-*`, `deactive/active/delete-groups`, `compare-data-import`, `import-excel`, `add-or-update-group` | [V4] | Đổi route đã có ở báo cáo route. `spLoginNamePrefix` mặc định thống nhất `i:0#.f\|membership\|`. |
| Vai trò (role) | THÊM ở v4 | CRUD vai trò | Thêm `get-all-roles`, `new-import-excel`, `remove-roles`; `RoleSubscriber` xoá cache khi đổi vai trò | [V4] | Không xung đột. |
| Đồng bộ nguồn ngoài (Azure AD / iHRP) | THÊM ở v4 | Không có trong lõi | `AzureAdSyncService` (Graph, một chiều, dry-run, khớp `azureObjectId`/`loginName`, user mới vào phòng ban gốc) nằm trong lib nhưng **không thấy controller/job gọi** trong `backend-core`; iHRP là job riêng ở `clients/tnt-api`, `clients/thadico-api` (không thuộc lõi) | [V4] | Không ảnh hưởng Doji trừ khi bật; cần xác nhận điểm kích hoạt. |
| Người chọn (people picker) / `principals/search` | ĐỔI | `search` sắp theo `jobLevel` (số trước, rỗng sau) rồi `loginName`; `showUsersInGroupOfPrincipal` chốt sắp theo `fullName`; `parsePrincipalIdsToUsers` sắp theo `jobLevel` số + `loginName`, không loại trùng | `search` không có `$sort`; `showUsersInGroupOfPrincipal` sắp theo `jobLevelSort` rồi `loginName` (không còn `fullName`); `parsePrincipalIdsToUsers` loại trùng theo `id`, sắp `orderBy(jobLevel)` theo chuỗi | [?] (có ở v3/main và Doji, v4 đã đổi) | Thứ tự người trong gợi ý/nhóm khác Doji; `jobLevel` "10" xếp trước "2" ở `parsePrincipalIdsToUsers`. |
| Đính kèm: upload | ĐỔI | `POST /attachments/upload`; file lớn upload chunk 10MB; giữ nguyên tên | Thêm `uploadChunk`, `uploadChunk-base64`, `upload-to-dtr`, `get-tree-dtr`, `full-permissions`, `dataUpdateElastic`; tên `decodeURIComponent` | [V4] | Không vỡ FE v35 cho `upload`. |
| Đính kèm: rename | ĐỔI | Cập nhật list item (`Title` + `FileLeafRef`) | `getFileById(uuid).moveTo(newPath, Overwrite)`; `uuid` bắt buộc | [V4] | Đổi sang tên đã có sẽ ghi đè tệp khác; `Title` không còn cập nhật. FE v35 không gửi `uuid` nên lỗi 400. |
| Đính kèm: remove | ĐỔI | Xoá song song | Thêm gỡ chỉ mục Elastic nếu có `dataRemoveFileElastic`, xoá cache PDF | [V4] | Không vỡ. |
| Đính kèm: download | ĐỔI | Đọc cả file vào buffer, `Content-Disposition` dùng `encodeURIComponent` | Stream trực tiếp (`getCombinedStream`), dùng `encodeURI` cho tên | [V4] | Tên có ký tự đặc biệt có thể hiển thị khác. |
| Đính kèm: preview/convert PDF + watermark | ĐỔI | Watermark bật/tắt theo app-setting `PREVIEW_ENABLE_SHOW_WATERMARK` | `convert2pdf` chỉ đóng watermark khi `?showWatermark=true`; thêm cache PDF trên đĩa, stream PDF từ SP/on-prem; nhánh MinIO vẫn đọc setting cũ | [V4] | Nếu FE không gửi `showWatermark` thì không bao giờ đóng watermark. |
| Quyền tệp | THÊM ở v4 | Không kiểm tra quyền tệp | `@AttachmentPermission(action)` + `AttachmentPermissionService`: gọi webhook theo `ATTACHMENT_PERMISSION_URL` (chưa cấu hình thì cho qua), cache 30 giây; chỉ áp dụng ở controller Azure Blob (10 chỗ), Azure File (10), MinIO (13) và `attachments-sp-session` (1); **không áp dụng** ở `attachments` (SharePoint, 0 chỗ, đã grep không giới hạn) | [V4] | Doji dùng SharePoint nên không bị chặn thêm. |
| Kho lưu trữ (SharePoint vs MinIO/Azure) | THÊM ở v4 | SharePoint (`attachments`) | Thêm `attachments-minio`, `attachments-azure-storage`, `attachments-azure-file-storage`, `attachments-sp-session`, `attachments-wopi`, kho theo phiên bản | [V4] | Route riêng, FE chọn route; bật module theo env (`MINIO_*`, `AZURE_*`). |
| Cấu hình `app-setting` | ĐỔI | `value` chuỗi bắt buộc, `getAll` cache `CacheInterceptor` khoá `app-settings`, xoá = soft delete | `value` bất kỳ, `dataType` bắt buộc, `dataType==='DATE'` chuyển `Date`; thêm `get-one` (ép kiểu theo `dataType`), `android-version`, `ios-version` (public), `compare-data-import`, `import-excel`; xoá = hard delete + thùng rác; quyền thêm `ECM*AppSetting`; cache qua `MasterDataCacheService` (cờ `ENABLE_MASTER_DATA_CACHE`) | [V4] | `getAll` v4 là `paginate({}, {})` không lọc `deleted` (các hàm `getValueByKey*` thì có lọc, không có filter toàn cục trong `EntityBase`). Dữ liệu Doji đã xoá mềm bằng v35 (`deleted:true`) sẽ **hiện lại** ở màn quản trị/FE đọc `getAll`; cần dọn dữ liệu hoặc thêm filter khi merge. Cache tắt thì chậm hơn v35. |
| Mẫu email (`workflow-email`) | THÊM ở v4 | CRUD | Thêm `get-all-email-template` | [V4] | Không vỡ. |
| Gửi email lõi | ĐỔI | Giới hạn giờ nhận (`ENABLE_OVER_DATE_NOTIFICATION_LIMITS`), gửi qua Netcore hoặc NodeMailer | Giữ logic giờ nhận; thêm `EMAIL_WHITELIST` (lọc người nhận), hàng đợi (`EMAIL_QUEUE_ENABLED` + RabbitMQ), chunk, log gửi, callback; constructor cần `EmailNotificationLogService` | [V4] | DI bắt buộc thêm provider. `disableSendEmail` của Doji không có tác dụng ở email (v35 cũng chỉ lưu field). |
| Thông báo | ĐỔI | `getNotifiesByUser` đọc bảng `notifications` | Thêm bảng tối ưu `notification_user_states` (cờ `NOTIFICATION_USE_OPTIMIZED_TABLE`, mặc định tắt), `table-mode`, `sync-to-optimized`, `reset-and-sync` | [V4] | Đã kiểm: controller không có `@Permissions` ở cấp class lẫn method, nên `sync-to-optimized` và `reset-and-sync` (drop cả collection `notification_user_states` khi không có `userId`) mở cho mọi user đăng nhập. |
| Nhật ký hoạt động | ĐỔI + BỎ (`log-add-in`) | `POST /activity-logs/log-add-in` (`@Public`, ghi log bằng user hệ thống); `paginate` không giới hạn người xem | Bỏ `log-add-in`; `paginate` ép `createdBy` = người dùng hiện tại nếu không có `parentId` (trừ sysadmin), nếu có `parentId` hỏi webhook `ACTIVITY_LOG_VIEW_PERMISSION_WEBHOOK`; lịch sử dự án chỉ cho người có quyền; thêm `login-logs`; `log-mobile` thành `@Public` | [V4] | Add-in đang gọi `log-add-in` sẽ 404. |
| Ca làm việc (workshift) | ĐỔI | Tra theo `pnl`; `getDueDate` không có ca thì trả `undefined` | Tra theo `principals` (user, nhóm) rồi `department` và các phòng ban cha, rồi `pnl`; không có ca thì tính theo giờ lịch (`start + hours`); `getEndDate/getRemindDate` tự tìm phòng ban `isPnl` đang hoạt động; thêm `get-actual-end-date-report-complete` (`NUMBER_OF_BACKDATE_DAYS`) | [V4] | Cần dữ liệu ca có `department/principals`. `getEndDate` tra `department`, `getRemindDate` còn tra `pnl` (không nhất quán). |
| Ký số tài khoản | ĐỔI | `removeSignature(signature,userId)` không có `@Permissions` (Doji) | `removeSignature(signature, appName, userId)`; gắn lại `@Permissions(ManageUser)`; thêm tài khoản nội bộ/VNPAY, `check-valid-digital-cert` | [DOJI] | Người dùng thường mất khả năng xoá chữ ký (lỗi Doji đã sửa ở commit 9b9bd633fc bị quay lại). |
| Liên kết hồ sơ (related-item) | ĐỔI | Doji bỏ nhánh `TMS_PLAN` (không dựng `?plan=`), trả thêm `autoCreate` | Giữ nhánh `TMS_PLAN`, không có `autoCreate`; thêm `check-permission-*` | [DOJI] | FE Doji dùng `autoCreate` sẽ không nhận. |
| Tài liệu hướng dẫn | BỎ (route cũ) + THÊM | `users/getDocsManual`, `removeDocsManual` | Thay bằng `guide-manuals` (`GET /`, `DELETE /`, `GET /:id/download`, `POST /upload`) | [V4] | `GuideModal` FE v35 vỡ. |
| Hằng/env (core-shared) | ĐỔI | Khoảng 38 biến, `isEnvTruly` export | Khoảng 120 biến, đọc qua `getEnv` (hỗ trợ `ENV_USE_DASH`); `isEnvTruly` giữ export ở lib, mất ở entity | [V4] | `digiSignExchange` rỗng: `DigiSignService` ném lỗi "Missing RabbitMQ exchange configuration" nên không tạo được yêu cầu ký; riêng `POST /digi-sign/enqueue/:id` gọi `publish(environment.digiSignExchange, ...)` không kiểm tra, publish tới exchange rỗng (default exchange) và message bị bỏ im lặng. Doji phải đặt `DIGI_SIGN_EXCHANGE` (v35 mặc định `digisign`). Chi tiết bên dưới. |
| Xoá `POST /users/clear-cache-by-login-name` | BỎ | Route cho ứng dụng ngoài (Room web) xoá cache `CurrentUser` theo `loginName` (`loginNameArray`) | Không có route; chỉ xoá cache trong `updateUser`/`PATCH /users/:id` | [DOJI] | Room web phân quyền phòng họp gọi route này sẽ 404; cần port lại hoặc đổi cách gọi. |
| Xoá `POST /activity-logs/log-add-in` | BỎ | Route `@Public` cho add-in ghi log bằng user hệ thống | Không có | [?] | Add-in còn gọi sẽ 404 (đã có ở báo cáo route). |
| Xoá `syncStatus`, `disableSendEmail` | BỎ | Hai field trên `UserEntity` + `updateUserValidation` (ticket 92488 và 90732) | Không có cả field lẫn validation; zod loại bỏ khi gửi lên | [DOJI] | Mất "thêm nhanh user ở cơ cấu tổ chức" (nếu FE dựa vào `syncStatus`) và cờ tắt email (nếu FE/ứng dụng khác dựa vào). |
| Xoá `RelatedItemEntity.autoCreate` | BỎ | Field + trả `autoCreate` trong `getRelatedItems` | Không có | [DOJI] | FE Doji hiển thị liên kết "tự tạo" mất cờ. |
| Xoá `users/getDocsManual`, `removeDocsManual`, `groups/getDataGroups` | BỎ | Route cũ | Thay bằng `guide-manuals`, `groups/get-data-groups` | [V4] | Đã có ở báo cáo route. |
| Phân quyền `@Permissions`, `db` (backup/restore/health-check, `@Public`), `JoiValidationPipe`/`ErrorInterceptor`, i18n, mã lỗi | KHÔNG ĐỔI (gom một dòng) | `PermissionsGuard` đọc metadata `permissions`; `db` public | Giống (chỉ đổi import; `JoiValidationPipe`/`ErrorInterceptor` đã có ở báo cáo khác); v4 thêm guard quyền tệp và quyền listing-config | - | Giữ rủi ro `db` public ở cả hai bên. |

### Chi tiết các chức năng đổi logic

#### 1. Đăng nhập, 2FA, phiên (ĐỔI lớn, [V4])

v35 `LoginController.login` chỉ xác minh tài khoản bằng SharePoint rồi phát JWT:

```ts
await pnp.web.currentUser.get();      // đăng nhập SP thành công = hợp lệ
... return { accessToken (15m), refreshToken (7d) }
```

v4 thêm ba nhánh trước khi phát token:

```ts
if (environment.deviceVerification && data.isMobile && data.deviceId && data.deviceName) { /* checkDevice -> {matchDevice:false} */ }
if (environment.isTwoFactorAuthentication) { /* return { isTemp:true, temporaryToken, isTwoFactorEnabled, qrCodeUrl } */ }
return { matchDevice:true, isTemp:false, accessToken, refreshToken /* 14d */ }
```

Khác biệt người dùng thấy: nếu bật 2FA, lần đầu nhận mã QR (đồng thời gửi email mẫu `QR_CODE_2FA`, secret lưu vào user, QR hết hạn 6 tháng) và phải gọi `/auth2fa/verify-otp`. Admin có `POST /auth/reset-qr`. Phiên đơn không nằm trong `login`: client phải gọi `POST /user-session/create` sau khi có token (409 nếu đã có phiên hoạt động chưa quá TTL), rồi gửi `x-session-id` ở mọi request (`SessionGuard`, bật khi `SINGLE_SESSION_ENABLED=YES`). Validate phiên ưu tiên Redis, rơi về Mongo; tự gia hạn.

Điểm cần chú ý:
- `AuthService.login` (luồng LDAP `/auth/login` của `AuthController`) có `console.log('Login with user:', data)` nên mật khẩu đi vào log; `verifyOtp` ghi cả secret 2FA qua `activityLogService.checkLogMobile`. Cần xoá khi merge.
- `LoginController` và `AuthController` cùng khai báo `POST auth/login`; `AuthController` chỉ được đăng ký khi có `JWT_SECRET_KEY` (xem `module.ts`) nên khi bật biến này có hai handler cùng đường dẫn, kết quả phụ thuộc thứ tự đăng ký (chưa chắc).
- `Auth2FaController` được định nghĩa nhưng grep toàn `backend-core` không thấy đăng ký vào `controllers[]` hay module; README lõi vẫn ghi `/auth2fa/verify-otp`. Chưa chắc có đăng ký ở chỗ khác.
- Tên ứng dụng trong QR có hai kiểu: `eOffice (...)` (login) và `GTEL (...)` (`reset-qr`, `generate2FASecret`): chuỗi của khách khác nằm cứng trong lõi.

#### 2. `AuthGuard` và `CurrentUser` (ĐỔI, [V4])

v35: Outlook (OBO) / `jwtKey` / Graph. Thứ tự quyết định ở v4:

```
@Public (trừ endpoint nằm trong setting PROTECTED_PUBLIC_ENDPOINTS) -> qua
@Job: header x-internal-key == INTERNAL_API_KEY_JOB
@PowerAutomateAuth, @AppAuth (token ứng dụng, tra ApplicationsIntegration)
header fx-authorization-type = Outlook|Teams -> OBO + Graph
ENABLE_KEYCLOAK_AUTHENTICATION -> Keycloak userinfo
jwtKey -> token tự ký ("eOffice v3" hoặc token cũ có ExpiredTime)
jwtSecretKey -> jwt.verify
mặc định -> token Graph (xác minh JWKS nếu có tenantId)
```

`getCurrentUser` v4 tìm user bằng regex không phân biệt hoa thường, cắt khoảng trắng, nếu `loginName` chứa `#` thì lấy phần sau `#` (xử lý `user#EXT#...`), cộng thêm `idsCurrentAndParentDepartment` (id phòng ban hiện tại + kiêm nhiệm + cha). Cache `CurrentUser` ưu tiên Redis, dựng lại hàm `canAccessAny*` mỗi lần đọc. `CUSTOM_ACCESS_TOKEN_TTL` (nhỏ hơn 1 giờ) chỉ áp dụng cho token Graph. User nghỉ (`deleted`) vẫn bị chặn như v35 (`deleted: {$ne:true}`), nhưng thông báo lỗi khác (401 kèm message "User: ... not found in db" thay vì body rỗng). Phân quyền `@Permissions` không đổi logic.

#### 3. Người dùng (ĐỔI)

`getDataUsers` v35 (ý chính):

```ts
if (!currentUser.isSystemAdmin && currentUser.adminOfPnLs.length) query.pnl = { $in: adminOfPnLs.map(p => p.id) };
// ... lọc roles/pnls ... trả { ...item, roleList }
```

v4 không còn đoạn giới hạn PnL, không lọc `roles/pnls`, không trả `roleList`; thay bằng aggregate với lookup phòng ban/người sửa, `$sort`/`$skip`/`$limit` trước lookup, `exportExcel`, `deleted` (một giá trị `'true'` chỉ lấy đã nghỉ, `'false'` chỉ lấy hoạt động, mặc định lấy `deleted != true` cộng `deleted==true && canActive==true`). Người dùng nghỉ vẫn xem được trong danh sách quản trị khi lọc `deleted`. Quyền: `assertCanView('/settings/users', [ManageUser])`.

`convertDataUsers` (import Excel) v35 sau Doji:

```ts
manualCreated: true, deleted: item.deleted, allowManageSignature: item.allowManageSignature, syncStatus: 'active'
...(isBoolean(userUpdate.allowManageSignature) ? { allowManageSignature: userUpdate.allowManageSignature } : {})
```

v4 `user.service.ts#convertDataUsers` (đường `/users/importExcel`) trở về bản trước Doji (`manualCreated: userUpdate.manualCreated`, không `syncStatus`, không `allowManageSignature`). Luồng mới `UserImportExcelService.convertDataUsers` (`/users/import-excel`) khớp theo `id` (không phải `loginName`), dựng `departmentInfo` kiêm nhiệm từ nhiều dòng cùng `loginName`+`code`, đặt `type: contact`, `manualCreated: true`, đặt `pnl` bằng phòng ban `isPnl` đầu tiên tìm thấy (`findOne`, không dùng `pnlCode` từ file như v35), và lấy nhóm phòng ban theo `allUserGroup` (v35 theo tên `code_name`).

Vòng đời: `deactive-users` đặt `deleted:true`, `groups:[]` và gỡ user khỏi nhóm SP; `delete-users` xoá cứng user + principal, lưu bản sao vào `recycle-bin`. Các route `getAllUserNotInAd`, `createUserNotInAd`, `staffDirectory`, `getADInfo`, `updateAvatar` giữ nguyên; v4 thêm `uploadAvatar`, `eoffice-upload-avatar`, `submit-avatar`, `updatePhoneNumbers`.

#### 4. Phòng ban (KHÔNG ĐỔI phần Doji, THÊM phần mới)

Hàm Doji ở v4 gần như giống từng dòng; khác biệt đáng chú ý:

- `getAllSubDepartment`: v35 kiểm tra `curDepartment?.id`; v4 `findAll` rồi `resultDepartment[0]` và `if (!curDepartment.id ...)` (không `?.`) nên TypeError nếu không tìm thấy mã.
- Truy vấn kiêm nhiệm từ `departmentInfo: { $elemMatch: { departmentId: { $in } } }` đổi sang `departmentInfo: { departmentId: { $in } }` (chưa chắc tương đương trên dữ liệu thật).
- `getDataOrgExportExcel` v4 thêm `headOfDepartment.loginName`, `viceHeadOfDepartment`.
- Luồng ngừng/xoá phòng ban v4 đều làm sạch `request-types` (đặt `status='Closed'` nếu phòng ban cuối cùng bị ngừng/xoá).

#### 5. Tệp đính kèm (ĐỔI)

`rename`:

```ts
// v35
await item.update({ Title: newName, FileLeafRef: newName });
// v4
await pnp.web.getFileById(uuid).moveTo(`${folderPath}/${newName}`, MoveOperations.Overwrite);
```

`convert2pdf` v35 đọc `PREVIEW_ENABLE_SHOW_WATERMARK`; v4 dùng `showWatermark === 'true'` (controller nhận query `showWatermark`). Cache PDF đặt trên đĩa (`PDF_CACHE_DIR`, TTL, chống tải trùng), bị xoá khi `remove` (cả hai dạng encode). `download` v35 `StreamableFile(buffer)`, v4 `getCombinedStream(res, ...)` stream, tên tệp `encodeURI`.

`AttachmentPermissionGuard` chỉ chặn khi handler có `@AttachmentPermission(...)`; request multipart mà handler không đăng ký `AttachmentPermissionInterceptor` thì bị chặn 403 (không fail-open). Cache quyền 30 giây theo user/app/action/tệp (riêng ECM Download bỏ qua cache để ghi log từng lần tải). Chưa cấu hình URL thì cho qua, gọi webhook lỗi thì từ chối.

#### 6. Cấu hình hệ thống (ĐỔI)

App-setting: `value` đổi từ `z.string().min(1)` sang `z.any()`, `dataType: z.string()` bắt buộc (FE v35 không gửi thì 400). Xoá: v35 `updateOne(id,{deleted:true})`; v4 `deleteById` = xoá cứng sau khi lưu bản sao `recycle-bin`. `getAll` v4 dùng `MasterDataCacheService` với cờ app-setting `ENABLE_MASTER_DATA_CACHE`; khi cờ tắt (mặc định) không cache, có chống gọi trùng đồng thời (`getAllInFlight`). Các bảng danh mục (`listing-config`, `sidebar-configs`, `view-configs`, `master-data-versions`, `master-data-usage`, `recent-search`) là mới. `UserSubscriber`/`GroupSubscriber` xoá cache `users:` sau mỗi lần ghi.

#### 7. Hằng và env

- `isEnvTruly`: còn `export` ở `backend-core-lib/.../00.core-shared/src/environments/index.ts`; mất `export` ở `backend-core-entity/.../99.core-shared`. Nơi nào import qua `@ngo/backend` vẫn dùng được.
- `digiSignExchange`: v35 `(DIGI_SIGN_EXCHANGE ?? '') || 'digisign'`; v4 `DIGI_SIGN_EXCHANGE ?? ''`. Module chỉ khai báo exchange khi có giá trị; `DigiSignService` ném lỗi "Missing RabbitMQ exchange configuration" khi rỗng (không tạo được yêu cầu ký), còn `digi-sign.controller` `POST /digi-sign/enqueue/:id` gọi `publish(environment.digiSignExchange, ...)` không kiểm tra nên message tới exchange rỗng bị bỏ im lặng. Doji cần đặt `DIGI_SIGN_EXCHANGE=digisign` nếu đang dựa vào mặc định.
- Cờ đổi hành vi: `JWT_SECRET_KEY` (bật `AuthController` + `JwtStrategy`), `IS_TWO_FACTOR_AUTHENTICATION`, `DEVICE_VERIFICATION`, `SINGLE_SESSION_ENABLED` (chỉ nhận đúng `YES`) + `SESSION_TTL_HOURS` (24), `ENABLE_KEYCLOAK_AUTHENTICATION` (+ `KEYCLOAK_DOMAIN/REALM` có mặc định trỏ tên miền cụ thể), `REDIS_URL`/`REDIS_CLUSTER` (cache user, phiên, master data), `RABBIT_MQ_URL` + `DIGI_SIGN_EXCHANGE`/`DOCUMENTS_EXCHANGE`/`SOCKET_IO_EXCHANGE`, `MINIO_*`, `AZURE_*` (blob/file/service bus/web pubsub/language), `ELASTIC_SEARCH_URL`, `MONGO_OPERATOR_BLACKLIST`, `INTERNAL_API_KEY_JOB`, `CACHE_TYPE`, `AZURE_API_AUDIENCE`/`ALLOWED_APP_CLIENT_IDS`/`POWER_AUTOMATE_API_AUDIENCE`, `LDAP_CONFIG_SERVER_*`, `ENV_USE_DASH`.
- Mặc định đáng chú ý: `minioEndpoint` mặc định một địa chỉ IP nội bộ, `minioAccessKey`/`minioSecretKey` có giá trị mặc định giả. Chỉ ghi nhận, không dán giá trị.
- `AppSettingKey`/`PermissionType`: khoảng 134 mục enum mới, không mục nào của v35 bị xoá hay đổi giá trị; `SYSTEM_USER_ID` chuyển sang `@ngo/backend-entity`. Quyền Doji `ManageDepartmentInformation` còn nguyên.

### Chỉ có ở v35 (có thể mất)

1. `UserEntity.syncStatus` + `updateUserValidation.syncStatus`: Doji ticket 92488 (thêm nhanh người dùng tại màn hình cơ cấu tổ chức) đặt `syncStatus:'active'` khi tạo/cập nhật qua import. v4 không có field nên zod loại bỏ, DB không lưu. [DOJI]
2. `UserEntity.disableSendEmail` + `updateUserValidation.disableSendEmail`: Doji ticket 90732 (tắt nhận email thông báo). Ở v35 lõi chỉ có entity + validation; grep toàn `libs/` và `apps/` v35 chỉ thấy hai chỗ này nên việc đọc cờ nằm ngoài lõi hoặc ở FE (chưa chắc). v4 không có field. [DOJI]
3. `POST /users/clear-cache-by-login-name` + `UserService.clearCacheByLoginName` (commit fb7dfe5c33, Room web Phân quyền phòng họp). v4 không có route này; cache `CurrentUser` chỉ được xoá trong `updateUser`/`update`, không có route cho bên ngoài gọi. [DOJI]
4. `RelatedItemEntity.autoCreate` + trả `autoCreate` trong `getRelatedItems`; Doji bỏ nhánh `TMS_PLAN` (v4 giữ lại). [DOJI]
5. `removeSignature` không cần quyền `ManageUser` (commit 9b9bd633fc); v4 gắn lại quyền. [DOJI]
6. Sắp xếp theo `jobLevel` trong `PrincipalDAL.search` (commit 39fa57aee6) và `parsePrincipalIdsToUsers` (commit 6ffa3be428; Doji bỏ loại trùng theo `workEmail`). Logic này có cả ở `v3/main` nên nguồn [?]; v4 đã đổi như bảng.
7. Import Excel user ở route `/users/importExcel`: `syncStatus:'active'`, `manualCreated:true` khi cập nhật, `allowManageSignature` theo file. [DOJI]
8. Route cũ: `POST /activity-logs/log-add-in` (public), `users/getDocsManual`, `users/removeDocsManual`, `groups/getDataGroups` (đã có ở báo cáo route). [?]
9. Phạm vi admin-PnL trong `getDataUsers`, `roleList` theo user, lọc `roles/pnls`. [?] (không rõ là chủ ý của Doji hay của bản v3 gốc).
10. Mặc định `digiSignExchange='digisign'` và mặc định `spLoginNamePrefix='i:0#.w|fanxipan'` ở một điểm của `group.service` (đã có ở báo cáo khác).

### Chỉ có ở v4

- Xác thực: LDAP, Keycloak, Teams, Power Automate, App token, Job key, 2FA, kiểm tra thiết bị, phiên đơn, `@SkipSessionCheck`, `PROTECTED_PUBLIC_ENDPOINTS`.
- Người dùng: `add-user`/`update-user`, `deactive/active/delete-users` kèm `check-can-*`, `compare-data-import`/`import-excel`, `change-direct-manager`, `validateImportUserToDepartment`, `add-departmentInfo`, `update-digi-sign`, `get-roles-user`, `count`, `findAll`/`find-one`.
- Phòng ban/nhóm/vai trò: vòng đời đầy đủ (ngừng/kích hoạt/xoá cứng + thùng rác), `transfer-department`, org chart mới, export, `AzureAdSyncService` (chưa thấy nơi gọi), nhập Excel nhóm/vai trò.
- Tệp: MinIO, Azure Blob, Azure File, SP session, WOPI, cache PDF, quyền tệp bằng webhook, nhãn Purview, `full-permissions`, `get-tree-dtr`, `upload-to-dtr`, nhật ký ECM upload.
- Cấu hình: `listing-config`, `sidebar-configs`, `view-configs`, `master-data-versions/usage`, `recent-search`, `recycle-bin`, `guide-manuals`, import Excel app-setting/i18n/reference-data, `MasterDataCacheService`.
- Thông báo/email/log: bảng thông báo tối ưu, hàng đợi email (RabbitMQ), `EMAIL_WHITELIST`, log gửi email, `login-logs`, kiểm soát truy cập log theo webhook, realtime socket, presence.
- Bảo mật request: `MongoOperatorBlacklistMiddleware`.
- Ca làm việc: `get-actual-end-date-report-complete`, ca theo user/nhóm/phòng ban.

### Chưa chắc / chưa đọc

- `Auth2FaController` có được đăng ký ở đâu không (grep `backend-core` không thấy); hai handler `POST auth/login` có xung đột khi `JWT_SECRET_KEY` được đặt hay không.
- `LocalStrategy` (LDAP) được đăng ký như `APP_INTERCEPTOR` trong `module.ts` thay vì provider/strategy chuẩn: có thể là lỗi cấu hình, chưa chạy thử.
- `UserEntity.disableSendEmail` có được đọc ở FE hoặc ứng dụng khác ngoài lõi hay không.
- `AzureAdSyncService`: chưa tìm thấy controller/job kích hoạt trong `backend-core`.
- `deactive-account` (`GET /:id`, `POST /create`, đều `@Public`): nghiệp vụ chính xác (có vẻ lưu cờ vô hiệu hoá theo `userId`); chưa kiểm tra nơi tiêu thụ.
- Các nhánh `importDataExcel` phòng ban (tạo nhóm SP, trưởng phòng, `otherGroups`), `GroupService` import, `PrincipalService.searchAdvance`, chi tiết `ListingConfigPermissionService`: chưa so từng dòng.
- `getAllSubDepartmentAggregate` và việc đổi `$elemMatch` sang khớp mảng đơn giản: chưa chạy thử trên dữ liệu Doji.
- `reference-data`, `i18n`, `user-favourite`, `role` service: chỉ đọc danh sách route, chưa so thân hàm.
- `JoiValidationPipe`/`ErrorInterceptor` và secret client Azure cứng: đã có ở báo cáo khác, không lặp.


---

## Core frontend

Phạm vi: v35 `D:\temp7\ngo-frontend\01.libs\01.core\src` (branch deploy/doji) so với v4 `D:\temp7\v4\frontend-core\src` (v2.0.16, package `@ngo/core` 2.4.13). Cách làm: đọc code hai bên, `git diff --no-index -w`, đọc 44 commit Doji lên core từ 2024-10-08 (`git log --since=2024-10-08 -- 01.libs/01.core`) rồi kiểm từng thay đổi Doji xem v4 có chưa. Nhãn: [DOJI] = Doji tự thêm sau 2024-10-08 (có commit), [V4] = v4 thêm, [?] = chưa rõ nguồn.

### Tóm tắt

- **v4 đã chứa phần lớn thay đổi Doji ở bộ chọn**: `canSelectAllUsersInGroup`, `DEFAULT_ACTION_TRIGGER_POPOVER_PEOPLE_PICKER` (click/hover), `alwaysExpandRoot`, `excludeCode`, `mouseEnterDelay || 1`, các hàm `departmentService` (`updateKeyFieldsOfDepartment` dạng object, `getAllSubDepartment`, `getAllHigherCode`, `getAllUserInDepartmentsRecursion`, `getDataOrgExportExcel`...) đều có ở v4. Điều không còn: nút "Chọn nhóm / Chọn người" gắn cờ `SHOW_BTN_IN_SUGGESTION_GROUP_PEOPLE_PICKER` (enum còn nhưng không code nào đọc), nút "Thêm toàn bộ" ở orgchart theo `ENABLE_GET_ALL_USER_ORG_CHART_BTN` (v4 không đọc cờ này).
- **Doji mất khi lên v4, có commit chứng minh** [DOJI]: (1) định dạng số tiền cố định kiểu VN `1.234,56` bất kể ngôn ngữ (`formatDecimalNumber`, 2026-07..09); (2) cảnh báo "định dạng file không hỗ trợ preview" và chặn gọi API preview với đuôi file không xem được (`isPreviewSupportedExtension`, 2026-11); (3) tuỳ chọn "Không nhận thông báo email" (`disableSendEmail`); (4) 3 mã thông báo AM + `HAS_RECALL_TASK`; (5) 3 AppSettingCode (`EXTEND_DEADLINE_URGEN`, `RFA_SHOW_RECALL_BUTTON`, `TMS_ICON_CLOCK_NOT_LATE`); (6) chip trạng thái RFAStatusRender trong liên kết; (7) `setLoading` khi đăng trao đổi, `autoCreate` khóa xoá item liên kết, `toolbarRightShrinkable` của PageContainer, `syncStatus` ở user.
- **Báo cáo trước ghi sai/thiếu, đã kiểm chứng lại**: (a) v4 **vẫn có** chuẩn hoá bảng khi dán trong TinyMCE (hàm `legacyNormalizePastedTables` chạy khi cờ `KEEP_TABLE_COLUMN_WIDTH_ENABLED` tắt, y hệt v35) và thêm chế độ giữ tỉ lệ cột; riêng nhánh `paperSize==='A4'` bỏ chuẩn hoá bảng. (b) "nút chụp ảnh" nằm ở **Attachment `TinyHeader`** (chế độ compact), không phải trình soạn thảo TinyMCE; v4 bỏ nút này ở TinyHeader nhưng `NormalHeader` vẫn có. (c) Realtime v4 bật bằng **AppSetting `ENABLED_REALTIME_SOCKET`**; `config.ENABLE_SOCKET_IO` chỉ được khai báo, core không đọc. (d) `UploadScheduler` mặc định concurrency **3** (`UPLOAD_CONCURRENCY`), không phải 4. (e) `showAllOrgchart` là prop cũ từ 2022, chỉ lib AM (v35-only) truyền, không phải Doji.
- **Rủi ro lớn nhất khi dùng core v4 với app v35**: `Attachment` v4 bắt buộc prop `appName` và đọc `TYPE_UPLOAD` / `TYPE_PREVIEW` từ AppSetting theo `appName`; nếu thiếu cấu hình thì `svc` = undefined và Attachment **không hoạt động** (chỉ `console.error`). v35 gọi `<Attachment useBackendService={boolean}>` không có `appName`; prop boolean này v4 không còn.
- **Realtime v4 chưa được nối vào UI (đã kiểm chứng)**: commit `d8cf914` (2026-01-27) gỡ `socketIO` khỏi `PreparedDataProvider`, nhưng `notification-data-context.tsx` và `frontend-rfa` (`Sidebar.tsx`, `01.RFAList.tsx`) vẫn `const { socketIO } = usePreparedData()` (nhận `undefined`, không có lỗi chạy vì Vite không kiểm kiểu). Đồng thời không nơi nào trong core, frontend-rfa, frontend-admin gọi `useRealtimeMessage(...)`. Kết quả: socket kết nối và đẩy tin vào `realtimeManager` (bộ đệm 50 tin) nhưng không ai đọc, chuông thông báo và danh sách RFA không tự reload từ socket như v35. Nên coi là lỗi dở dang của v4 (chưa chạy thử trên môi trường thật).
- **ServiceBase v35 có lỗi mà v4 đã sửa**: sau khi refresh token (mã 20003), v35 gọi lại `this.post(options)` và `this.patch(options)` (truyền options vào vị trí body, mất payload); v4 gọi `this.post(data, options)`. v4 thêm `put`, `delete`, header `fx-authorization-type`, `x-session-id`, mã lỗi 60001/60002 (session) và 406.
- **Đăng nhập v4 thêm 4 cách** (LDAP+2FA/QR-OTP, Keycloak/OIDC, MSAL Teams, MSAL ssoSilent+memory cache), nhưng **cách nào chạy do app shell chọn** (`frontend-rfa/02.apps/01.main/src/index.tsx`: MSAL chỉ khi không bật LDAP/Keycloak/GET_TOKEN_URL), không phải do core. `SessionProvider` (đăng nhập một thiết bị) chỉ được bọc trong nhánh MSAL, LDAP/Keycloak không có.
- Phần còn lại là v4 thêm: đa kho lưu trữ, chunk/UploadScheduler, preview PdfRange/OnlyOffice/WOPI/watermark, bảng JSON phân trang 15 dòng, VirtualDefTable, DateTime có chặn ngày/tính hạn theo ca, chatbot, import/export Excel, cache người chọn gần đây, hover card Avatar.

### Bảng chức năng

| Chức năng | Trạng thái | v35 làm gì | v4 làm gì | Nhãn | Hệ quả khi merge |
|---|---|---|---|---|---|
| Đăng nhập MSAL | ĐỔI logic | `acquireTokenSilent`, lỗi thì `acquireTokenRedirect`; cache `localStorage`; authority theo tenant | Sao lưu khoá `msal.*` (`msalBackup`) một lần lúc khởi động; khôi phục khi focus tab và trong ping 10 phút; `forceRefresh` khi server báo 20003; nhánh `ssoSilent` + `memoryStorage` nếu `USE_MSAL_SSOSILENT_AND_MEMORY_CACHE`; tái dùng `window.__MSAL_PCA__` do shell tạo; `IS_COMMON` dùng authority `common`; lưu `USER_LOGIN_NAME` | [V4] | Phải test popup/redirect; shell app phải khởi tạo MSAL giống `frontend-rfa/.../index.tsx` |
| Đăng nhập LDAP + 2FA (QR/OTP) | THÊM ở v4 | Không có | `contexts/login-ldap.tsx`: nhập user/pass, kiểm 2FA, hiện QR kích hoạt hoặc ô OTP, `checkSession` lúc mở, `renewToken` chạy mỗi 1 phút (comment ghi 5 phút) | [V4] | Cần backend `authService` (login/2FA/renew). Không có `setTokenRefresher` cho nhánh này |
| Đăng nhập Keycloak/OIDC | THÊM ở v4 | Không có | `login-keycloak/*` dùng `react-oidc-context`, `signinRedirect`, đăng xuất `signoutRedirect`; config có `KEYCLOAK_*` (kể cả `KEYCLOAK_CLIENT_SECRET` đọc từ biến môi trường build, nằm trong bundle trình duyệt) | [V4] | Chỉ cần nếu Doji dùng; nên xem lại việc để secret ở FE |
| MSAL Teams / Office add-in | ĐỔI logic | add-in dùng `BACKEND_API` thẳng | Thêm `msalTeams.tsx`; add-in dùng biến theo app | [V4] | Chỉ ảnh hưởng nếu dùng Teams/Outlook add-in |
| Đăng nhập một thiết bị (SessionProvider) | THÊM ở v4 | Không có | Cờ `SINGLE_SESSION_ENABLED`: tạo/kiểm session, hộp thoại "Tài khoản đang được sử dụng" (mã 60000/409) cho phép đá thiết bị kia, đồng bộ `SESSION_ID` giữa các tab qua `storage`, modal "Phiên đăng nhập đã hết hạn" khi 60001/60002. Chỉ bọc trong nhánh MSAL | [V4] | Cần backend `userSessionService`. Mặc định tắt (env) nên không đổi hành vi nếu không bật |
| Hết phiên / token | ĐỔI logic | 20003 → refresh, thử lại 5 lần cách 3 giây; lỗi khác chỉ `console.log` | Giữ cơ chế refresh; thêm 406 + `ENABLE_LOGIN_KEYCLOAK` → xoá `sessionStorage`, `window.confirm("Hết phiên đăng nhập. Bạn có muốn reload trang không?")` một lần; 60001/60002 → xoá sessionId, gọi handler | [V4] | "Hỏi reload" chỉ xảy ra với Keycloak bật, không phải mọi nhánh |
| ServiceBase: gọi API/lỗi/retry | ĐỔI logic | timeout cứng 300000 ms; `fx-request-id` = timestamp; thiếu `put`/`delete`; **retry sau refresh token làm mất body** (`this.post(options)`); `setConfig` ghi đè baseUrl mỗi lần | timeout `config.REQUEST_TIMEOUT`; `fx-request-id` = uuid; thêm `fx-authorization-type`, `x-session-id`; baseUrl theo instance, `setConfig` chỉ nhận lần đầu; `customApiPrefix/customApiPaths` chèn prefix vào URL (trừ localhost); retry đúng `post(data, options)` | [V4] | Hạ tầng đã có báo cáo riêng; điểm mới: lỗi mất payload của v35 được sửa |
| PeoplePicker: chọn mọi user trong nhóm | ĐỔI logic | Cần prop `canSelectAllUsersInGroup` và cờ `SHOW_BTN_IN_SUGGESTION_GROUP_PEOPLE_PICKER`; bấm nhóm trong gợi ý hiện 2 nút "Chọn nhóm" / "Chọn người"; "Chọn người" gọi `principalService.paginate` rồi gộp user vào danh sách | Cần `canSelectAllUsersInGroup`; **không** đọc cờ SHOW_BTN; `onClickSelectAllUsersInGroup`: đếm user (`userService.getCount`), 0 người thì báo nhóm trống, > `COUNT_WARNING_SELECT_ALL_USER_IN_GROUP` (mặc định 5) thì hỏi xác nhận, rồi thay nhóm bằng thành viên (`principalService.getUserInGroup`). Thêm `canSelectUsersInGroupSetting`, `showModalGroupPicker` (modal `UserInGroupPicker`) | [DOJI] gốc, [V4] viết lại | Cùng mục đích, khác thao tác: v4 thay luôn nhóm bằng thành viên, không còn lựa chọn giữ nhóm ngay ở gợi ý |
| PeoplePicker: click/hover xem thông tin | KHÔNG ĐỔI | Setting `DEFAULT_ACTION_TRIGGER_POPOVER_PEOPLE_PICKER` = click/hover, mặc định hover; delay `|| 1` | Cùng setting, cùng mặc định, cùng delay | [DOJI] (v4 đã gộp) | Không phải làm gì |
| PeoplePicker: orgchart | BỎ ở v4 (nút Thêm toàn bộ, showAllOrgchart) | Modal cây phòng ban tải lười; `showAllOrgchart` (mặc định chỉ hiện phòng ban của user, admin hệ thống thấy gốc); nút "Thêm toàn bộ" (đủ user của phòng ban đang chọn) khi bật `ENABLE_GET_ALL_USER_ORG_CHART_BTN` và `multiple` + type User | Viết lại (1187 dòng): `departmentCodes`, `principalIds`, `notShowChildDep` (chế độ chỉ xem), `isCodeEnabled`, `PEOPLE_PICKER_EXPAND_DEP_BY_PARENT_HIERARCHY`; luôn tải gốc + phòng ban được truyền. **Không** có nút "Thêm toàn bộ" và không đọc `ENABLE_GET_ALL_USER_ORG_CHART_BTN` | [?] gốc, [V4] viết lại | Mất "Thêm toàn bộ". `showAllOrgchart` mất (7 màn hình AM của v35 truyền `showAllOrgchart={false}`) |
| PeoplePicker: cache gần đây, giới hạn | THÊM ở v4 | Không có | `ENABLE_PEOPLEPICKER_RECENT_CACHE` (lưu tối đa 10, localStorage), `maxCount`, `displayLimit`, `blackListUsers`, `includeDeleted`, `peoplePickerCustomSearch`, `ENABLE_CHECKBOX_PEOPLE_PICKER`, `NOT_SEARCH_GROUP_SYSTEM_CREATED` | [V4] | Tuỳ chọn, mặc định tắt |
| DepartmentPicker | KHÔNG ĐỔI | `alwaysExpandRoot`, `excludeCode`, `iconSuffixTTTVTL` | Có `alwaysExpandRoot`, `excludeCode` (+ `includeCode`), file `02.NameAvatar`; viết lại 1252 dòng | [DOJI] đã có ở v4 | Riêng `iconSuffixTTTVTL` không thấy ở v4 (chưa kiểm hết) |
| Avatar | THÊM ở v4 | Popover click/hover theo setting; con trỏ tay khi có popover | Cùng phần Doji; thêm hover card liên hệ (email, điện thoại, Teams), danh sách user trong nhóm, `useSpImageUrl` (ảnh SharePoint có xác thực) | [DOJI] + [V4] | Không mất gì |
| Attachment: chọn kho lưu trữ | THÊM ở v4 | `ATMTokenService` hoặc `ATMSPCustomService` (nếu prop boolean `useBackendService`) hoặc `ATMSPService` (pnp, nếu có `sp`) | Theo AppSetting `TYPE_UPLOAD[appName]`: SharePoint BE/Session/FE, MinIO (FE/BE), Azure Blob (SAS/BE), Azure File (SAS/BE). Thiếu cấu hình = Attachment không chạy | [V4] | Phải khai báo `TYPE_UPLOAD`/`TYPE_PREVIEW` cho Doji và truyền `appName` ở mọi chỗ gọi |
| Attachment: upload, chunk, quota | ĐỔI logic | Tuần tự bằng `reduce`; file ≤ 30MB đẩy một lần, lớn hơn chia khúc; tham số `earlyThrow` (chỉ để test, không caller nào truyền) | `UploadScheduler` (concurrency `UPLOAD_CONCURRENCY` mặc định 3, retry 1 lần, huỷ theo nhóm); ngưỡng `MAX_SIZE_UPLOAD_NORMAL` (30MB), `SIZE_CHUNK_UPLOAD` (15MB), `SPEED_UPLOAD_CONFIG`; `uploadBulk`; tham số `mappingType`, `uploadLog`; ATMItem thêm hash, OCR, nhãn Purview, đã ký số, trạng thái preview | [V4] | Chữ ký `ATMService.upload/download/getPreviewUrl` đổi, code gọi trực tiếp service sẽ vỡ. Không tìm thấy logic "quota dung lượng" ở cả hai bên |
| Attachment: kiểm tra tên/loại file | KHÔNG ĐỔI | `FileRejectionModal` có sẵn chuỗi ký tự và tên cấm | Đọc `ECM_INVALID_CHARACTER`/`ECM_INVALID_NAMES`; nếu setting không có thì rơi về chuỗi cứng cũ; thêm `ALLOW_DUPLICATE_FILE_NAME` theo app | [V4] | Hành vi mặc định giống v35 |
| Attachment: nút chụp ảnh ở TinyHeader | BỎ ở v4 | `TinyHeader` hiện nút camera (`onCapture`), ẩn khi `captureDisabled` | `TinyHeader` không còn camera và bỏ `captureDisabled`; `NormalHeader` vẫn có nút chụp | [?] | Người dùng chế độ compact mất chụp webcam |
| Preview file | ĐỔI logic | `FilePreview` gọi `getPreviewUrl`, lỗi thì `message.warning`; ngoài ra `Preview` chỉ render khi `isPreviewSupportedExtension`; mỗi lần mở một file không hỗ trợ thì cảnh báo (effect theo `visible/currentItem`, sửa bug 118214) | `PdfRangeTransport` (probe `Range: bytes=0-65535`, chunk 256KB/512KB/1MB theo cỡ file), OnlyOffice, WOPI (`OfficeServerWithAdmin`/`OfficeServer`), video blob, `PreviewUnavailable` (nút tải), `showWatermark`. Cảnh báo không hỗ trợ chỉ ở effect `[]` (mount) trong `FilePreview` và chuỗi tiếng Việt cứng cho OnlyOffice | [V4] | v4 vẫn gọi API preview cho đuôi lạ; danh sách "hỗ trợ" v4 thiếu `txt` (v35 có `txt`). Với OnlyOffice thì dùng `SUPPORTED_ONLYOFFICE_EXTENSIONS`. Bug "bấm lại không báo" của Doji có thể quay lại (chưa chạy thử) |
| Tải xuống | ĐỔI logic | zip tên theo `Date.now()` | Thêm tiến độ theo file, `appName/itemId`, QR + watermark nội dung, `disableDownload`, danh sách phiên bản và khôi phục file xoá (`DeletedATMItem`) | [V4] | Cần backend tương ứng |
| Bảng JSON trong form (Json.tsx) | ĐỔI logic | `< 20` dòng hoặc có cột ATTACHMENT: bảng HTML đầy đủ (cao tối đa 500, cuộn); `>= 20` dòng: lưới ảo hoá `VariableSizeGrid` (react-window) + `AutoSizer` | Luôn bảng HTML, **phân trang 15 dòng** (thanh phân trang chỉ hiện khi > 15 dòng), ô loading khi đổi trang, lỗi validate tự nhảy tới trang chứa dòng lỗi; tổng làm tròn theo số lẻ lớn nhất (`getMaxDecimalLength`) để tránh sai số float | [V4] | Người dùng thấy phân trang thay vì cuộn dài; bảng rất lớn không còn ảo hoá cuộn |
| DefTable danh sách | THÊM ở v4 | Wrapper nhỏ (136 dòng), icon loading thương hiệu theo ngôn ngữ | 593 dòng: tự co cột theo container, lưu độ rộng trong localStorage, skeleton loading, `VirtualDefTable` (react-window, div-based, resize cột, chọn shift-click) và `VirtualizedDefTable` (antd virtual) là tuỳ chọn; DefTable mặc định vẫn phân trang | [V4] | Phải dùng đúng component nếu muốn bảng ảo hoá |
| Import/Export Excel | THÊM ở v4 | `import-export.ts` ở bảng JSON (copy/paste, xuất) | `import-excel-template/*`, `export-data/*`, `DownloadTemplate`, template theo `TEMPLATE_IMPORT_EXCEL_*`, `LIMIT_COUNT_EXPORT_EXCEL`; bảng JSON thêm tra phòng ban theo mã | [V4] | Cần endpoint `excel-template`, `export-data` |
| TinyMCE | ĐỔI logic | Dán: bỏ `width`, ép `width:100%` + `table-layout:fixed`; toolbar mobile hiện nếu truyền `toolbar` (Doji 8d5eb21901) | Giữ nguyên chuẩn hoá cũ khi `KEEP_TABLE_COLUMN_WIDTH_ENABLED` tắt; bật thì giữ tỉ lệ cột (`preservetable`); thêm `maxSize` ảnh (mặc định 2MB, báo `message_tinymce_imageTooLarge`), `paperSize='A4'`, plugin `pagebreak`; **toolbar mobile luôn ẩn** | [V4] | Mất tinh chỉnh mobile của Doji (toolbar hiện trên mobile, style cuộn toolbar). Bảng dán vào chế độ A4 không chuẩn hoá |
| Thông báo: nạp và hiển thị | ĐỔI logic | Backend trả toàn bộ mảng; UI cắt 25 mục × hệ số "xem thêm" | `getNotifiesByUserPaged(skip, limit)`: nạp 100, `loadMore` 30; `hasMore`, `unreadCount` theo app, tổng chưa đọc cho chuông; nếu backend trả mảng (v35) thì coi như hết (không có loadMore) | [V4] | Tương thích ngược với backend v35, nhưng mất giới hạn 25 mục |
| Thông báo realtime | ĐỔI logic | `header-context` tự `io(...)` tại `<BACKEND_API>/websocket` khi AppSetting `ENABLE_WEB_SOCKET`; nghe `onMessage` → `reloadNoti` | `useRealtimeSocket` (bật bằng `ENABLED_REALTIME_SOCKET`): hỏi backend `getConnectionInfo()` rồi nối Azure Web PubSub hoặc Socket.IO (query `userId`, tối đa 5 lần nối lại), đẩy vào `realtimeManager` (đệm tối đa 50 tin chưa có handler), nghe sự kiện `message`; `useRealtimeMessage('reload-noti', ...)` | [V4] | Backend phải phát `message` và có endpoint connection info (backend v35 phát `onMessage`). Tin đến chỉ vào `realtimeManager`, không có người nghe (đã kiểm chứng, xem Tóm tắt) |
| Chatbot | THÊM ở v4 | Không có | `components/chatbot/*` (Page, Window, Input, Message, Sidebar, Context) | [V4] | Độc lập, cần backend chatbot |
| Số trong form (Number) | ĐỔI logic | Ưu tiên `precision`: nhập tự do, chấp nhận cả `.` và `,` làm dấu thập phân (dấu cuối cùng thắng); chỉ-đọc dùng `toFixed(số lẻ trong numeralFormat)`; min/max mặc định ±MAX_SAFE_INTEGER | Ưu tiên `numeralFormat` bằng `numeral` (theo locale UI vi/en-gb), cắt chuỗi gõ ở 15 ký tự; nhánh `precision` định dạng theo `language` (vi: `.` nghìn, `,` thập phân); thêm `clearWhenFieldsChange`, `disabled` | [DOJI] vs [V4] | Cùng giá trị 1234.5, UI tiếng Anh: v4 ra `1,234.5`, v35 chỉ-đọc ra `1234.5` (không phân cách) |
| Tổng cuối bảng, Calculator | ĐỔI logic | `formatDecimalNumber(value, "0,0.[00]")`: ép `.` nghìn, `,` thập phân bất kể locale | `numeral(...).format(numeralFormat \|\| "0,0")` theo locale; nhánh precision tự ghép chuỗi theo `language`; v4 mặc định `0,0` (không có phần lẻ) còn v35 `0,0.[00]` | [DOJI] vs [V4] | Doji (task 112114, 2026-07 và "format tiền" 2026-09) mất định dạng tổng |
| `formatDecimalNumber` | BỎ ở v4 | Hàm trong `utils/format-utils.ts` | Không có; thay bằng `formatNumberForDisplay`, `getInputNumberProps` (chỉ chạy khi `NUMBER_THOUSANDS_SEP`) cho cột bảng | [DOJI] | Chỗ gọi ở v35 core hoặc lib khác cần đổi |
| Ngày giờ (DateTime field) | THÊM ở v4 | 209 dòng: min/max, daysBefore/AfterBlock | 618 dòng: `disabledDateConfig` (`compareTo`, `granularity`, `isAfterIfPresent/isBeforeIfPresent`, theo dòng khi trong bảng JSON), chặn giờ phút nhỏ hơn ngày đi, tính hạn từ giờ làm việc theo ca (user/phòng ban), `clearWhenFieldsChange`, `updateWhenFieldChane`, `hourDefault` | [V4] | Chủ yếu thêm; cần master-data ca làm việc |
| Hằng/enum thông báo | ĐỔI logic | `HAS_RECALL_TASK='HAS_RECALL_TASK'`, 3 mã AM | `HAS_REVOKE_TASK`, `REMOVE_SHARE`, `NO_ACTION`, `DRIVER_DISPATCH_EVENT_EMAIL`; **giá trị chuỗi đổi** nên bản ghi cũ trong DB có action `HAS_RECALL_TASK` không còn map (hiện icon/nội dung undefined) | [DOJI]/[V4] | Cần map cả hai mã; dữ liệu cũ phải xử lý |
| Liên kết yêu cầu: trạng thái | BỎ ở v4 (chip RFAStatusRender) | `RFAStatusRender`: chip icon+màu cho RFA/Task/đặt xe/họp, đặt cạnh tiêu đề | Core chỉ in nhãn trạng thái chữ qua `renderStatusRFA/renderStatusTMS` cho RFA/TMS; `RFAStatusRender` không còn; item `autoCreate` không bị khoá xoá | [DOJI] | Mất chip màu và trạng thái đặt xe/họp |
| Bình luận | KHÔNG ĐỔI | `setLoading` truyền từ ngoài, bật/tắt khi gửi | Không có `setLoading`; nút gửi tự đổi sang biểu tượng loading (`sending`) | [DOJI] | Callers truyền `setLoading` sẽ bị bỏ qua |
| NotificationLimitsModal | BỎ ở v4 | Checkbox "Không nhận thông báo email" (`disableSendEmail`): ép khung cả ngày, ẩn các ô giờ | Không có; user entity cũng không có trường này; backend v4 (backend-core*, backend-rfa) cũng không có `disableSendEmail` | [DOJI] | Mất cả FE lẫn BE; cần port cả hai |
| PageContainer | BỎ ở v4 (prop toolbarRightShrinkable) | `toolbarRightShrinkable` thêm `min-w-0` cho vùng nút bên phải | Prop bị bỏ; thêm `toolbarBottomLeft`, `renderQuickFilter`, `filterForm`, `noneBorderHeader`, `loading` | [DOJI] | Màn "Phiếu giao việc đã giao" có thể tràn thanh công cụ |
| AppSettingCode | ĐỔI logic | 540 mã; 3 mã Doji chỉ v35 | 678 mã (thêm 141, thiếu 3) | [DOJI]/[V4] | Xem mục chỉ có ở v35 |
| `user.ts` | BỎ ở v4 (disableSendEmail, syncStatus) | Thêm `disableSendEmail`, `syncStatus` (thêm nhanh user ở màn cơ cấu tổ chức) | ~100 dòng field mới, không có hai trường trên | [DOJI] | Cần port nếu giữ chức năng |
| Phần còn lại (style/props nhỏ) | KHÔNG ĐỔI | `Language`, `AlertProcessing`, `FullModal`, `DataGrid`, `FocusableLink`, `ListButtons`, `customize-filter` (chênh nhỏ) | Cùng logic | | Không cần xử lý |

### Chi tiết các chức năng đổi logic

**1. Định dạng số tiền (Doji) và Number/Footer/Calculator**

Doji thêm `formatDecimalNumber` vì `numeral.locale()` đổi theo ngôn ngữ UI, nên cùng số tiền hiện khác nhau:

```ts
export const formatDecimalNumber = (value: number, template?: string): string => {
  if (value === undefined || value === null || Number.isNaN(value)) return "";
  const prevLocale = numeral.locale();
  numeral.locale("en");
  const raw = numeral(value).format(template);
  numeral.locale(prevLocale);
  return raw.replace(/[,.]/g, (m) => (m === "," ? "." : ","));   // luôn "1.234,56"
};
```

v4 chỉ dùng `numeral(...)` theo locale đã đặt trong `I18nProvider`/`prepare-i18n` (`vi` hoặc `en-gb`). Với tiếng Việt kết quả trùng ý Doji, với tiếng Anh thì thành `1,234.56`. Phần tổng của bảng: Doji dùng `numeralFormat` hoặc `precision` → `0,0.00`; v4 `Footer.tsx` nhánh precision tự ghép chuỗi, nhánh còn lại `numeral(...).format(numeralFormat || '0,0')`, tức mất phần lẻ nếu cột không khai `numeralFormat`.

Ô nhập `Number.tsx`: v4 giữ mẫu `if (userTyping && input !== '0') vvv = input`, đúng đoạn mà Doji đã phải sửa ở commit `2fe8d0ecaa` ("fix lỗi bị chặn nhập số lần đầu") và `4bf9b1313e` ("Ấn Enter bị mất số"). Khả năng các lỗi này tái phát ở v4: chưa chạy thử nên chưa chắc.

**2. Chọn mọi user trong nhóm (PeoplePicker)**

v35 (commit `05f0a95967`):

```tsx
const useSelectAllUsersInGroup = showBtnInSuggestionGroupPeoplePicker && canSelectAllUsersInGroup && multiple && !type;
// bấm nhóm trong gợi ý => hiện 2 nút: "Chọn nhóm" (onSelectFunc) và "Chọn người"
// "Chọn người": principalService.paginate({ user: { $in: listUserIdInGroup } }, { populate: ['user'] })
```

v4: `const useSelectAllUsersInGroup = canSelectAllUsersInGroup && multiple && !type;` và `onClickSelectAllUsersInGroup` kiểm số lượng, hộp xác nhận khi vượt `COUNT_WARNING_SELECT_ALL_USER_IN_GROUP` (mặc định 5), rồi thay nhóm bằng thành viên. Người dùng Doji không còn thấy hai nút, không còn cách "giữ nguyên nhóm" ngay tại ô gợi ý khi đã bật cờ. Cờ `SHOW_BTN_IN_SUGGESTION_GROUP_PEOPLE_PICKER` chỉ còn trong enum.

**3. Orgchart**

v35 `PeoplePickerOrgChartRender.fetchData`:

```ts
if (departmentCode) query.parentCode = departmentCode;
else if (!showAllOrgchart) { currentUser.isSystemAdmin ? query.parentCode = '' : query.code = currentUser.pnl?.code || ''; }
else query.parentCode = '';
```

v4 bỏ `showAllOrgchart`, dựng cây từ `departmentCodes`/`principalIds` hoặc gốc. Nút "Thêm toàn bộ" (`onSubmitAll` → `getAllUserInDpm`, kèm sửa `getAllUserInDepartmentsRecursion` của Doji `bfa23567fb`) hiện ở v35 khi `ENABLE_GET_ALL_USER_ORG_CHART_BTN`, v4 không còn. Hàm service `getAllUserInDepartmentsRecursion` vẫn có ở v4 nhưng orgchart không gọi (chưa kiểm hết các nơi gọi khác).

**4. Preview file không hỗ trợ**

v35 (commits `e67a9d3fca`, `284c3ebca1`, `d855d69025`):

```tsx
useEffect(() => {
  if (visible && currentItem && !isPreviewSupportedExtension(currentItem.extension)) {
    onLoad();
    message.warning(t(`${I18N_NS.COMMON}-message-preview-unsupported`, 'Định dạng file {{ext}} không hỗ trợ preview. Vui lòng tải xuống!', { ext }));
  }
}, [currentItem, visible, onLoad, t]);
```

`isPreviewSupportedExtension` chỉ cho photo, vector, pdf, docx, dotx, txt, pptx, xlsx, xltx, csv và Preview không gọi `getPreviewUrl` cho đuôi khác. v4: `FilePreview` vẫn gọi `getPreviewUrl`, cảnh báo nằm trong effect có deps `[]` (chạy lúc mount) và danh sách (photo, vector, docx, dotx, pdf, xlsx, xltx, pptx, csv, video) **không có `txt`**; `Preview.show` còn trả về im lặng nếu item bị lọc (offline hoặc ngoài danh sách khi `USE_SP_ONPREMISE`). Với `TypePreview.OnlyOffice`, đuôi ngoài `SUPPORTED_ONLYOFFICE_EXTENSIONS` hiện `message.warning("Định dạng tệp không được OnlyOffice hỗ trợ.")` (cứng tiếng Việt, không i18n) rồi không mở.

**5. Attachment: chọn dịch vụ lưu**

```tsx
// v35: prop boolean
else if (useBackendService) svc = new ATMSPCustomService(siteServerRelativeUrl);
else if (sp) svc = new ATMSPService(pnp, siteServerRelativeUrl, sp);
// v4: enum theo app từ AppSetting
const useBackendService = (settings.getSetting(AppSettingCode.TYPE_UPLOAD) as Record<string, BackendServiceType>)?.[appName];
// không khớp: console.error("[Attachment] TYPE_UPLOAD không được hỗ trợ cho app ...") và return undefined
```

v4 chỉ rơi về `ATMSPService` khi `useBackendService === BackendSharepointFE` và có `sp`. Nếu AppSetting của Doji không có `TYPE_UPLOAD` cho app, Attachment tắt hẳn. `appName: AppName` là prop bắt buộc ở v4.

**6. ServiceBase**

Lỗi v35 khi token hết hạn: `catchError` trả `true` rồi `return this.post(options)` và `this.patch(options)`: body bị thay bằng options, request thử lại sai payload. v4: `this.post(data, options)`. Điều này làm v4 an toàn hơn, nhưng cũng đổi hành vi: v35 thất bại âm thầm sau refresh, v4 gửi lại thật.

**7. Realtime**

```ts
// v35 header-context.tsx
socket = io(origin(BACKEND_API), { path: `${tail(BACKEND_API)}/websocket`, reconnectionAttempts: 1 });
socket.on('onMessage', () => setReloadNoti(true));
// v4 useRealtimeSocket.ts
const info = await realtimeSocketService.getConnectionInfo();   // webPubSub | socketIo(paths[])
socket.on('message', (data) => realtimeManager.dispatch(data)); // query: { userId }
```

Sự kiện đổi từ `onMessage` sang `message`; cách bật đổi từ `ENABLE_WEB_SOCKET` sang `ENABLED_REALTIME_SOCKET` (cả hai là AppSetting trong DB). Backend v35 (`WebSocket.service.ts`) emit `onMessage`. `notification-data-context.tsx` v4 vẫn `socketIO.on('onMessage', ...)` với `socketIO` lấy từ `usePreparedData()` mà context không cung cấp (xem Tóm tắt).

**8. TinyMCE**

```ts
const normalizeTables = keepTableColumnWidth ? normalizePastedTables : legacyNormalizePastedTables;
// legacy = đúng logic v35: removeAttribute('width'); style.width='100%'; tableLayout='fixed'; td.width='auto'
toolbar: tools.length > 0 && !isMobile ? tools.join(' | ') : false,   // v35: !isMobile || có mảng toolbar
```

### Chỉ có ở v35 (có thể mất)

| Mục | Nhãn | Tác dụng | Ghi chú |
|---|---|---|---|
| `utils/preview-support.ts` (`isPreviewSupportedExtension`) | [DOJI] | Giới hạn đuôi file xem trước, báo cảnh báo mỗi lần | Port hoặc thay bằng setting; v4 có enum `FILE_FORMAT_DISABLE_PREVIEW` nhưng chưa có code đọc |
| `components/related-item/RFAStatusRender.tsx` + icon | [DOJI] | Chip trạng thái màu cho RFA/Task/đặt xe/họp | `renderStatusRFA` của v4 chỉ trả nhãn chữ |
| `formatDecimalNumber` | [DOJI] | Định dạng VN cố định | Dùng ở Footer, NativeFooter, Calculator |
| `disableSendEmail` (NotificationLimitsModal + user.ts) | [DOJI] | Không nhận email thông báo | Backend v4 cũng không có trường |
| `HAS_RECALL_TASK`, `AM_PLAN_CREATED_FROM_ASSIGNMENT`, `AM_RISK_ISSUE_CREATED`, `AM_RISK_ISSUE_UPDATED` | [DOJI] | Thông báo phê duyệt lại, AM tạo kế hoạch/rủi ro | Enum và icon `notification-icon.tsx` |
| `AppSettingCode`: `EXTEND_DEADLINE_URGEN`, `RFA_SHOW_RECALL_BUTTON`, `TMS_ICON_CLOCK_NOT_LATE` | [DOJI] | Cờ gia hạn gấp, nút phê duyệt lại, màu đồng hồ TMS | Còn được `01.rfa/.../ActionBar.tsx`, `03.am/...DueDateRender.tsx`, `04.GeneralTabDetail.tsx` đọc, v4 core và `frontend-rfa` không đọc |
| `SHOW_BTN_IN_SUGGESTION_GROUP_PEOPLE_PICKER` (hành vi) | [DOJI] | Hai nút Chọn nhóm / Chọn người | Enum có ở v4 nhưng không dùng |
| Nút "Thêm toàn bộ" orgchart theo `ENABLE_GET_ALL_USER_ORG_CHART_BTN` | [?] | Thêm mọi user của phòng ban | v4 bỏ UI |
| `showAllOrgchart`, `clickedGroupId` | [?] | Giới hạn cây phòng ban theo user | 7 màn hình AM truyền `showAllOrgchart={false}` |
| Nút camera ở `TinyHeader` | [?] | Chụp webcam trong Attachment compact | `NormalHeader` v4 còn |
| `setLoading` ở Comment | [DOJI] | Truyền trạng thái loading khi đăng trao đổi | v4 có spinner trong nút |
| `autoCreate` ở related-item (khoá nút xoá) | [DOJI] | Item tự tạo không được xoá | v4 không có |
| `toolbarRightShrinkable` ở PageContainer | [DOJI] | Sửa tràn thanh công cụ | v4 bỏ prop |
| `syncStatus` ở `user.ts` | [DOJI] | Trạng thái đồng bộ khi thêm nhanh user | v4 không có |
| Toolbar TinyMCE trên mobile + style cuộn | [DOJI] | Hiện toolbar mobile khi truyền `toolbar` | v4 ẩn hẳn trên mobile |
| `earlyThrow` trong `ATMService.upload` | [?] | Cờ test lỗi upload | Không caller nào truyền |
| `DocumentSign.tsx` đầy đủ, `GuideModal` đọc `LINK_USER_MANUAL`/SharePoint | [?] | Ký số, hướng dẫn | Đã nêu ở báo cáo trước (phụ lục ký số); không đọc lại |

### Chỉ có ở v4

| Nhóm | Nội dung | Ghi chú |
|---|---|---|
| Đăng nhập | LDAP + 2FA/QR-OTP, Keycloak/OIDC, MSAL Teams, ssoSilent + memory cache, sao lưu khoá MSAL, `IS_COMMON`, `SessionProvider` một thiết bị, `AccessDeniedSimple` | Chọn nhánh nằm ở shell app. `IS_LOGIN_POPUP` chỉ khai báo, không code nào đọc |
| ServiceBase | `put`, `delete`, uuid request id, `x-session-id`, `fx-authorization-type`, custom API prefix/paths, 406, 60001/60002, `REQUEST_TIMEOUT` | |
| Lưu trữ file | SharePoint Session, MinIO, Azure Blob/File, chunk/session upload, `UploadScheduler`, lịch sử phiên bản, khôi phục, ATMItem mở rộng (hash, OCR, Purview, ký số) | Cần `TYPE_UPLOAD` |
| Xem file | `PdfRangeTransport`, OnlyOffice, WOPI, video blob, `PreviewUnavailable`, watermark (`showWatermark`, `ENABLE_PREVIEW_WITH_WATERMARK_QR`), `ViewDocument` | Cần `TYPE_PREVIEW`, dịch vụ OnlyOffice/WOPI |
| Bảng | Bảng JSON phân trang 15 dòng, `VirtualDefTable`, `VirtualizedDefTable`, co cột tự động, `use-number-formatted-columns` (cờ `NUMBER_THOUSANDS_SEP`) | |
| Form | `clearWhenFieldsChange`, DateTime nâng cao (chặn ngày, tính hạn theo ca), `custom-functions`, `eform-function`, `CalculatorDefault`, tìm không dấu ở Choice | |
| Editor | `KEEP_TABLE_COLUMN_WIDTH_ENABLED`, `paperSize` A4, `maxSize` ảnh, `pagebreak` | |
| Bộ chọn | `UserInGroupPicker`, `useRecentPeoplePicker`, `canSelectUsersInGroupSetting`, `showModalGroupPicker`, `departmentCodes/principalIds/notShowChildDep`, `02.NameAvatar`, hover card Avatar | |
| Thông báo/realtime | Phân trang `loadMore`, `unreadCount`, `useRealtimeSocket` (Azure Web PubSub/Socket.IO), `realtimeManager`, `useRealtimeMessage`, `use-presence`, `message-context`, `listing-context` | |
| Khác | Chatbot, import/export Excel, `master-data`, `listing-config`, `view-configs`, `recent-search`, `guide-manual` (backend), `useSpImageUrl` | |
| AppSettingCode mới (141) | Ví dụ `TYPE_UPLOAD`, `TYPE_PREVIEW`, `MAX_SIZE_UPLOAD_NORMAL`, `SIZE_CHUNK_UPLOAD`, `UPLOAD_CONCURRENCY`, `SPEED_UPLOAD_CONFIG`, `ECM_INVALID_CHARACTER`, `ECM_INVALID_NAMES`, `ALLOW_DUPLICATE_FILE_NAME`, `ENCRYPT_FILE_EXTENSIONS`, `SUPPORTED_ONLYOFFICE_EXTENSIONS`, `ENABLED_REALTIME_SOCKET`, `ENABLE_PEOPLEPICKER_RECENT_CACHE`, `ENABLE_CHECKBOX_PEOPLE_PICKER`, `COUNT_WARNING_SELECT_ALL_USER_IN_GROUP`, `KEEP_TABLE_COLUMN_WIDTH_ENABLED`, `TABLE_COLUMN_RESIZE_ENABLED`, `CUSTOM_API_PREFIX`, `SP_URL`, `LIMIT_COUNT_EXPORT_EXCEL` | Cờ đổi hành vi người dùng khi bật: `TYPE_UPLOAD/TYPE_PREVIEW` (bắt buộc), `KEEP_TABLE_COLUMN_WIDTH_ENABLED`, `ENABLED_REALTIME_SOCKET`, `ENABLE_PEOPLEPICKER_RECENT_CACHE`, `ALLOW_DUPLICATE_FILE_NAME`. Một số mã chỉ có enum, không code đọc: `FILE_FORMAT_DISABLE_PREVIEW`, `SHOW_BTN_IN_SUGGESTION_GROUP_PEOPLE_PICKER` |

### Chưa chắc / chưa đọc

- Số liệu "concurrency 4" ở báo cáo trước khác với code (mặc định 3); các service Azure/MinIO có thể dùng giá trị khác qua setting, chưa đọc từng service.
- Realtime: đã kiểm chứng bằng code (commit gỡ `socketIO`, không ai gọi `useRealtimeMessage`), chưa chạy thử trên môi trường thật. Backend v4 phát sự kiện nào (`message` hay `onMessage`) chưa đọc.
- Bug số của Doji (`input !== '0'`, Enter mất số) có tái phát ở v4 hay không: chỉ suy ra từ code, chưa chạy.
- `txt` thiếu trong danh sách xem trước v4: chưa xác nhận người dùng thực sự bị cảnh báo hay vẫn xem được qua nhánh OnlyOffice/SP.
- `iconSuffixTTTVTL` ở DepartmentPicker và nhánh `fromTTTVTL` ở FormField (khách TVTL): grep chưa thấy ở v4, chưa đọc đủ.
- Chưa đọc: toàn bộ logic Avatar hover card, `UserInGroupPicker`, các service Azure/MinIO/chunk từng dòng, `ExcelPreview`, `OnlyOfficePreview`, chatbot, import/export Excel, `master-data-context`, `use-presence`, `customize-filter` (nhánh datepicker/rangepicker), `Choice.tsx` (cây `parentIdField` có ở v4 theo grep, chưa so hành vi).
- Backend: chưa kiểm backend v35 có hiểu `findAll`, `getNotifiesByUserPaged`, `getConnectionInfo`, các endpoint `auth/*` của v4; chỉ xác nhận `getNotifiesByUserPaged` chấp nhận phản hồi dạng mảng.
- `KEYCLOAK_CLIENT_SECRET` là biến build của FE (đọc từ `import.meta.env`), không có giá trị trong báo cáo này; việc có nên để ở FE là câu hỏi bảo mật chưa đánh giá.


---

