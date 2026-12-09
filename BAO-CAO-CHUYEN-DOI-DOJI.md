# Doji lên `v3.0.1`, quy tắc "v4 thắng": cần chuyển đổi những gì

> **Quy ước tên:** `v3.0.1` là nhánh/tag `v3.0.1` của 7 repo v4 trong `D:/temp7/v4` (nền để Doji lên). **Không phải** `v3.5` hay `v35`: đó là phiên bản code của Doji (nhánh `deploy/doji`, repo `ngo-backend`, `ngo-frontend`).

> Quy tắc: khi Doji và `v3.0.1` trùng chức năng mà khác nhau, **lấy `v3.0.1`**. Doji chuyển đổi dữ liệu, cấu hình và client cho khớp. Không giữ hành vi cũ của Doji sau cờ, trừ khi Doji yêu cầu.
> Nguồn: `BAO-CAO-RA-SOAT-DOJI.md` mục 2 và `BAO-CAO-GIAI-CONFLICT-DOJI.md` (101 điểm). Do AI đọc code, **chưa người duyệt, chưa chạy thật**. Cột "Xác nhận" ghi cái cần Doji hoặc dev kiểm.

## 1. Chuyển đổi dữ liệu (cần script, phần lớn chưa có)

Đây là nhóm rủi ro nhất: quên chuyển thì mất dữ liệu hoặc lỗi lúc chạy. Đều cần chạy thử trên bản sao DB Doji trước.

| # | Dữ liệu | Chuyển từ, sang | Nguồn | Xác nhận |
|---|---|---|---|---|
| 1 | Tài xế của xe | `CarEntity.driver` dạng chuỗi (kèm tel, email xe) sang bản ghi `DriverEntity`. Xe không có driver sẽ lỗi null khi backend gọi `car.driver.email` | be-rfa U17, fe-rfa-b U21 | Doji có xe nào đang lưu tài xế dạng chuỗi không, có dùng `CarEntity.email` không |
| 2 | Bàn giao công việc | `hand-over` cũ (có `to`, `title`) sang `hand-over` mới cộng `hand-over-history`. `from` đổi sang `UserEntity`, `reason` bắt buộc (gán mặc định cho bản cũ) | be-rfa U18, fe-rfa-b U47, fe-settings U-22 | Doji có đang dùng bàn giao và có bản đang hiệu lực không |
| 3 | Chữ ký cá nhân | **Không cần chuyển**: dev xác nhận Doji không dùng ký số | fe-rfa-b U20 | Đã chốt (dev) |
| 4 | Tệp đính kèm | Tệp ở SharePoint sang file service của v3.0.1 (`TYPE_UPLOAD` theo từng app) | fe-rfa-a U07, fe-core U13 | Tệp Doji hiện nằm SharePoint hay Backend |
| 5 | Cấu hình thông báo chung của quy trình | `allowNotifyPeopleOrGroup`, `withPeopleOrGroup`, `approversOfFollowingSteps` sang 3 bộ khóa theo sự kiện (Approved, Rejected, Return); v3.0.1 bỏ hẳn `allowNotifyPeopleOrGroup`. FE v3.0.1 lưu có giữ khóa cũ nên không mất khi lưu, nhưng backend v3.0.1 không đọc nữa | fe-rfa-b U38, fe-settings U-12 | Doji đã cấu hình ở workflow nào, gửi ở sự kiện nào |
| 6 | Mẫu email thu hồi | Mã `TASK_RECALL` sang `TASK_REVOKE` | fe-settings U-11 | Doji có mẫu email thu hồi tùy biến không |
| 7 | Ca làm việc | Ca Doji chỉ có `pnl`, v3.0.1 đổi cách gắn và bỏ tham số `pnl` ở `getRemindDate/getEndDate/getDueDate` | be-core U21, fe-settings U-10, rà soát mục 2.6 | Doji có nhiều phòng ban `isPnl:true` không |
| 8 | Nhóm và quy trình | Copy `displayName` sang `description` cho nhóm trống; đặt `category` mặc định cho quy trình cũ | fe-settings U-04, U-12 | Quy trình cũ gán vào nhóm yêu cầu nào |
| 9 | Dữ liệu tham chiếu | `ReferenceData.permission`; "Dừng hoạt động" thực chất là `deleted:true`; báo cáo phòng họp đọc `eForm[0]` thay vì `additional` | rà soát mục 2.4 | Chưa kiểm sâu, cần mở lại code |
| 10 | Tài liệu hướng dẫn | v3.0.1 đọc bảng DB `UserManualDocEntity` qua `GET /guide-manuals`, không đọc SharePoint. Tài liệu cũ cần script import | fe-core U22 | Tài liệu `/data/UserManual` của Doji có cần giữ không |
| 11 | Field entity Doji thêm | `disableSendEmail`, `syncStatus`, `autoCreate`, `HAS_RECALL_TASK`: dữ liệu cũ vẫn nằm trong DB nhưng v3.0.1 bỏ field. Không mất dữ liệu, chỉ mất tác dụng | be-core U30 | Doji còn dùng trường nào trong bốn trường này |

## 2. Phân quyền và vai trò

| # | Việc | Nguồn |
|---|---|---|
| 1 | Role Doji gán trực tiếp cho user: dev chốt dùng luôn bản mới của v3.0.1 (gán qua nhóm tự sinh), cần gán lại role cho user hiện có | fe-settings U-05 |
| 2 | `ManageHandOver` v3.0.1 vẫn dùng nên không cần map; gán `AccessAdminPage` cho role đang quản trị Org, User, Group; xử lý quyền mới `ManageOnLeave` | fe-settings U-23 |
| 3 | Người chỉ có `ManageDepartmentInformation` nhưng không có `ManageOrganizationStructure` cần gán thêm quyền | fe-settings U-02 |
| 4 | Nút Hủy: `runningCancel` làm người duyệt và admin mất nút Hủy. Nút "Phê duyệt lại" sang quyền bước `runningRevokeCurrentTaskMode` | rà soát mục 2.8 |
| 5 | Admin xử lý hộ (groupAdmin) theo v3.0.1, cần đối chiếu groupAdmin đã gán ở Doji | be-rfa U2 |

## 3. AppSetting cần seed cho Doji

| AppSetting | Việc | Nguồn |
|---|---|---|
| `TYPE_UPLOAD` | Đặt cho từng app, thiếu thì Attachment không chạy | fe-core U13 |
| `DASHBOARD_RFA_VERSION` | Đặt `v1` thay cho `OLD_DASHBOARD_RFA` | rà soát mục 2.3 |
| `UPCOMING_*_BEFORE_HOURS` | Thay cho `..._BEFORE_DAYS` (nhân 24) của job `overdue-mail`, nếu không job đọc rỗng | be-rfa U27 |
| `ENABLE_REPORTS_CAR_BOOKING` | Mảng 4 URL `RFA_CAR_REPORT_*`, thiếu thì mất hết tile báo cáo xe | fe-rfa-b U24 |
| `EXPORT_EFORM_MERGE_FIELD_CONFIG` | Mẫu in chữ ký theo tên bước hỏng nếu không có v3.0.1 hỗ trợ | fe-rfa-b U44 |
| `INDEX_ROW_NEED_IMPORT_DEPARTMENT`, `SITE_RELATIVE_URL_TEMPLATE_IMPORT_EXCEL_DEPARTMENT` | Đặt mẫu Excel import đơn vị mới | fe-settings U-03 |
| `SHOW_BTN_SHARE`, `HOME` | Không đặt thì ẩn nút Chia sẻ, trang chủ báo lỗi | rà soát mục 2.8 |
| `ENABLED_REALTIME_SOCKET`, `WEBSOCKET_METHOD`, `SOCKETIO_CONNECTION_PATHS` | v3.0.1 chỉ đọc `ENABLED_REALTIME_SOCKET`, **không đọc** `ENABLE_WEB_SOCKET` của Doji. Realtime còn chưa nối ở 4 chỗ (xem mục 7) | fe-core U02 |
| Mọi AppSetting tạo mới | Bắt buộc có `dataType` | be-core U7 |
| `ACTIVE_CHECKBOX_TODO`, `HELP_URL`, `APP_LOGO_RFA` | v3.0.1 không đọc các khóa này. Cần quyết định bỏ hay thay bằng cách khác | rà soát mục 2.3, 2.7 |

## 4. Biến môi trường và triển khai

| Việc | Nguồn |
|---|---|
| Backend: hai tiến trình `backend-core` (28290) và `backend-rfa` (28291); nginx hoặc gateway chia route theo hai cổng; `ensureIndexes:false` ở rfa | be-core U4 |
| Frontend: khai báo `VITE_BACKEND_API_CORE`, `VITE_BACKEND_API_RFA` và các biến `VITE_*` mới; thêm `VITE_URL_PDF_WORKER_FILE` (Joi của v3.0.1 bắt buộc). `VITE_REQUEST_TIMEOUT` mặc định đã là 300000 nên không cần khai báo | fe-core U01, U35 |
| Build xuất `rfa.aspx` chỉ khi chạy script `build:rfa` hoặc `buildonprem` (script `build` thì không); cổng 26017 sang 26117, script deploy đổi theo; `@ngo/core` sang npm 2.4.13 | fe-core U35, rà soát mục 2.5 |
| `DIGI_SIGN_EXCHANGE=digisign` cho worker ký số Doji | be-core U31 |
| Tùy chọn, chỉ khi muốn giữ hành vi cũ: `CURRENT_USER_CACHE_TTL=600` (env thật). `REFRESH_TOKEN_LIFETIME` là **hằng số cứng** `'14d'` trong `login.controller.ts:36`, đổi phải sửa code | be-core U2, U1 |

## 5. Client và code Doji phải sửa cho khớp v3.0.1

| Việc | Nguồn |
|---|---|
| Org, User, Group của v3.0.1 nằm ở app `frontend-admin`, không còn ở `frontend-rfa` (thư mục org-chart trong frontend-rfa v3.0.1 là mã chết). Link và redirect chéo giữa `/rfa` và `/admin` cần kiểm | fe-settings U-01, U-02 |
| FE Doji gọi `getDocsManual`, `removeDocsManual`, `/groups/getDataGroups`, `/digi-sign/sign`: các route này không còn (404). `users/getDataUsers` đổi body (phân trang bị bỏ qua), `attachments/rename` bắt buộc `uuid`, `recall-workflow` mất, thay bằng Revoke | rà soát mục 2.2 |
| `/auth/login` trả 404 thay 401 khi user không tồn tại, `AuthGuard` trả 406 cho lỗi token hết hạn; response login là union (có 2FA). Mobile, add-in Outlook, FE onprem cần xử lý | be-core U1, U2 |
| `WorkShiftService.getRemindDate/getEndDate/getDueDate` bỏ tham số `pnl`. Code RFA và AM của Doji gọi chữ ký cũ nên không biên dịch | rà soát mục 2.6 |
| Frontend Doji dùng `rfa-detail-new`, v3.0.1 dùng `rfa-detail`: màn chi tiết phiếu cần rà riêng, **chưa rà** | rà soát mục 2.11 |

## 6. Doji sẽ mất khi lấy v3.0.1 (cần PM Doji chấp nhận)

| Tính năng mất | Nguồn |
|---|---|
| Đăng nhập khách ngoài tổ chức (nhánh Guest) | be-core U2 |
| Định dạng số 2 số lẻ mặc định; sắp xếp danh sách chọn người theo `jobLevel` | rà soát mục 2.7 |
| `disableSendEmail`, `RelatedItem.autoCreate` (cả dữ liệu đã lưu) | rà soát mục 2.7 |
| Tự đăng xuất khi idle, logo HTML tùy biến `APP_LOGO_RFA`, nút Phê duyệt lại trên mobile | rà soát mục 2.7 |
| Mã phiếu có `[region]`, trang chủ cũ (banner và biểu đồ tròn), lọc xuất bản mẫu và chặn xóa mẫu đã xuất bản | be-rfa U24, fe-rfa-b U10, fe-settings U-08 |
| Nút Đánh giá xe, zoom khi ký PDF, dấu mờ khi tải PDF đính kèm, lịch phòng họp ẩn chưa duyệt (v3.0.1 đang bị bug, xem mục 7) | fe-rfa-b U24, fe-core U15, fe-rfa-a U06, be-rfa U16 |

Danh sách đầy đủ 101 điểm ở `BAO-CAO-GIAI-CONFLICT-DOJI.md` mục 5. Mục này chỉ nêu các điểm lấy được từ phát hiện lớn và cột "Cách làm" của agent.

## 7. Chặn hoặc ngoài phạm vi

- **DMS, AM, HOME, TVTL, TVTL-TT:** `v3.0.1` không có. Doji có 64 file frontend ngoài RFA gọi backend. Quy tắc "v3.0.1 thắng" không giải quyết được, cần chốt Doji có dùng không.
- **Lỗi sẵn có trên v3.0.1, không phải do merge:** lọc phòng họp đã duyệt bị comment; realtime thông báo chưa nối (`socketIO` không được cấp); import role `new-import-excel` tạo role không có quyền; `EXPORT_E_FORM_FOLLOW_UUID` thiếu tiền tố `VITE_` nên luôn tắt.
- **Điểm bảo mật trên v3.0.1 cần soi:** `/integration-request/sync` public với `secretKey` hardcode, nhiều route thiếu `@Permissions`, `users/find-one` lộ `twoFactorSecret`, mỗi lần ghi User, Group, Role, AppSetting xóa toàn bộ Redis. Lấy v3.0.1 là lấy cả các điểm này.

## 8. Thứ tự làm đề xuất

1. Lấy config prod và bản sao DB Doji (chặn mọi bước dưới).
2. Chốt phạm vi DMS, AM, TVTL.
3. Seed AppSetting và env (mục 3, 4): rẻ, dựng được môi trường chạy.
4. Viết script migrate dữ liệu (mục 1) và chạy thử trên bản sao. Ưu tiên xe, bàn giao, chữ ký, đính kèm.
5. Sửa client Doji còn lại (mục 5), gán lại quyền (mục 2).
6. Gửi PM Doji danh sách mục 6 để chấp nhận.
7. Test hồi quy theo `BAO-CAO-CUM-VA-TEST-DOJI.md`.

## 9. Giới hạn

- **Tên cờ mới theo quy ước AppSetting hiện có.** Enum `AppSettingCode` dùng tên IN HOA, gạch dưới, tiền tố theo miền (`WORKFLOW_`, `RFA_`, `PEOPLEPICKER_`...), hậu tố `_ENABLED` cho cờ bật tắt (ví dụ `RFA_GENERATOR_CODE_BSH_ENABLED`), đọc bằng `getSettingAsBoolean`. Các cờ đề xuất trong báo cáo giải conflict theo đúng quy ước này, **không chứa tên khách hàng** và chưa có trong code.
- Số liệu và tên khóa đã được kiểm lại lần 2 theo code (xem `BAO-CAO-GIAI-CONFLICT-DOJI.md`); lần 2 sửa khá nhiều chỗ sai của lần 1.
- Danh sách lấy từ báo cáo rà soát và đề xuất giải conflict của agent. Báo cáo rà soát đã được phát hiện sai ở 7 dòng, nên danh sách này có thể thiếu hoặc thừa.
- Chưa kiểm sâu mục 1.9 (`ReferenceData.permission`, báo cáo phòng họp) và các điểm "Suy luận".
- Chưa có số ngày cho từng mục chuyển đổi. Chưa biết khối lượng dữ liệu Doji.
- Chưa có config prod, nên chưa biết AppSetting nào Doji đã đặt thật.
