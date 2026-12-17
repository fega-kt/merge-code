# Cụm chức năng, ảnh hưởng chéo và danh sách ca test: Doji lên `v3.0.1`

> **Quy ước tên:** `v3.0.1` là nhánh/tag `v3.0.1` của 7 repo v4 trong `D:/temp7/v4` (nền để Doji lên). **Không phải** `v3.5` hay `v35`: đó là phiên bản code của Doji (nhánh `deploy/doji`, repo `ngo-backend`, `ngo-frontend`).

> Làm tiếp từ `BAO-CAO-RA-SOAT-DOJI.md` (611 mục). Gom mục vào cụm bằng luật từ khóa trên tên và mô tả, nên **có thể xếp nhầm vài mục**. Ca test là **bản nháp sinh từ dữ liệu rà soát**, chưa sinh từ SRS và chưa có người duyệt. Cần đối chiếu SRS khi chạy qua AI-delivery.

## 1. Các cụm chức năng và thứ tự merge đề xuất

Thứ tự đi từ nền tảng đến nghiệp vụ, để cụm sau luôn có cụm trước làm chỗ dựa. Cột "Test (ngày)" là ước lượng cho phần **không gồm conflict**.

| Thứ tự | Cụm | Mới | Cập nhật (conflict/tương thích) | Bỏ | Mới không tắt được | Test (ngày) | Lý do đặt ở vị trí này |
|---|---|---|---|---|---|---|---|
| 1 | Hạ tầng, build, env, deploy | 3 | 2 (1/1) | 0 | 1 | 0.4–0.9 | Nền chạy được trước (env, build, hai backend). Không có thì không test được gì |
| 2 | Cài đặt hệ thống, AppSetting, ca làm việc, đa ngôn ngữ | 6 | 12 (5/7) | 3 | 3 | 1.2–3.0 | AppSetting, ca làm việc, seed: mọi cụm sau đọc cấu hình từ đây |
| 3 | Người dùng, tổ chức, nhóm, vai trò, quyền | 29 | 18 (12/6) | 8 | 21 | 1.9–4.3 | Người dùng, tổ chức, quyền: cụm sau cần role đúng để test |
| 4 | Đăng nhập và xác thực | 18 | 4 (2/2) | 7 | 5 | 1.4–3.4 | Đăng nhập: cần để vào hệ thống test |
| 5 | Đính kèm, tệp và lưu trữ | 26 | 12 (5/7) | 9 | 6 | 1.8–4.2 | Đính kèm: phiếu, ký số, mượn trả đều dùng |
| 6 | Ký số và chữ ký | 15 | 12 (8/4) | 10 | 5 | 1.4–3.3 | Ký số phụ thuộc đính kèm |
| 7 | Thông báo, email và realtime | 6 | 10 (6/4) | 6 | 2 | 1.1–2.8 | Thông báo, email: luồng duyệt gọi |
| 8 | Loại yêu cầu, e-form, biểu mẫu, danh mục | 15 | 13 (7/6) | 3 | 9 | 1.4–3.5 | Loại yêu cầu, e-form: phiếu và quy trình dựa vào |
| 9 | Cấu hình quy trình và quy tắc | 10 | 7 (0/7) | 7 | 3 | 1.3–3.2 | Cấu hình quy trình: luồng duyệt đọc |
| 10 | Luồng duyệt: các hành động | 39 | 31 (13/18) | 17 | 13 | 2.5–5.6 | Luồng duyệt: lõi nghiệp vụ, rủi ro cao nhất |
| 11 | Phiếu RFA: chi tiết, tạo, nhân bản, chia sẻ, liên kết | 14 | 23 (11/12) | 4 | 9 | 1.6–3.8 | Phiếu RFA: dựa vào quy trình đã chạy |
| 12 | Danh sách, tìm kiếm, todo, sidebar, mobile | 24 | 15 (6/9) | 8 | 13 | 1.8–4.2 | Danh sách, todo, sidebar: dựa vào phiếu và quy trình |
| 13 | Bàn giao và ủy quyền | 4 | 8 (3/5) | 3 | 3 | 1.1–2.7 | Bàn giao, ủy quyền: dựa vào quy trình |
| 14 | Đặt xe | 8 | 6 (4/2) | 7 | 4 | 1.1–2.8 | Đặt xe: có migrate tài xế |
| 15 | Phòng họp | 2 | 6 (4/2) | 1 | 0 | 0.4–0.9 | Phòng họp |
| 16 | Mượn trả tài liệu, DMS/ECM và tích hợp ngoài | 15 | 6 (1/5) | 3 | 5 | 1.4–3.4 | Mượn trả, DMS/ECM, tích hợp ngoài |
| 17 | Báo cáo và dashboard | 25 | 16 (10/6) | 7 | 7 | 1.7–4.1 | Báo cáo: đọc dữ liệu của mọi cụm trên, làm sau |
| 18 | Job nền | 1 | 2 (0/2) | 0 | 0 | 0.4–0.9 | Job nền: chạy sau cùng, cần dữ liệu và cấu hình đủ |
| 19 | Giao diện chung và tiện ích | 10 | 7 (3/4) | 4 | 9 | 0.7–1.5 | Giao diện chung, tiện ích |
| 20 | Khác | 16 | 6 (0/6) | 2 | 11 | 1.5–3.5 | Khác (nghỉ phép, enum, loading, tiện ích nhỏ) |
| | **Tổng** | | | | | **26–62** | |

Tổng test các cụm: khoảng 26–62 ngày công. Cộng seed cấu hình, env/build, duyệt kết quả (9–13 ngày) thì ra khoảng 35–75 ngày, tức khoảng 7–15 tuần một người.

**Ước lượng này rộng hơn và cao hơn mức 25–43 ngày (5–9 tuần) ghi ở mục 8 của `BAO-CAO-RA-SOAT-DOJI.md`.** Mức cũ là ước từ trên xuống, mức này tính từ dưới lên theo công thức giả định: mỗi cụm 0.3–0.7 ngày cố định, mỗi mục 0.03–0.06 ngày, thêm 0.5–1.5 ngày nếu cụm có migrate. Cả hai đều là giả định, chưa đo. Nên dùng khoảng **7–15 tuần, giữa khoảng 10 tuần**, cho tới khi có số đo thật từ lát dọc. Chưa gồm giải conflict, 109 mục bỏ, DMS/AM.

## 2. Ảnh hưởng chéo giữa các chức năng

Mỗi cụm: các chức năng khác có thể bị ảnh hưởng khi cụm này đổi (lấy từ cột "Chức năng khác cần test" của rà soát, cả mục conflict lẫn tương thích). Đây là danh sách để test hồi quy.

### 2.1. Hạ tầng, build, env, deploy

| Mục | Loại | Tính năng đổi | Chức năng khác cần test |
|---|---|---|---|
| BE RFA:U34 | tương thích | Bootstrap `apps/api` / `app.module` | Không bật OIDC thì như cũ. Cần kiểm biến môi trường khi triển khai. |
| FE Core:U35 | conflict | App shell build (Vite/package/css) | Pipeline build/deploy Doji, `REDIRECT_URL`, URL trang đăng nhập, font. |

### 2.2. Cài đặt hệ thống, AppSetting, ca làm việc, đa ngôn ngữ

| Mục | Loại | Tính năng đổi | Chức năng khác cần test |
|---|---|---|---|
| BE Core:U4 | conflict | Kiến trúc API, index, kết nối DB | Cấu hình nginx hoặc gateway chia route core và rfa; pm2 hoặc Dockerfile; mọi API RFA; bất cứ chức năng DMS, AM, TVTL Doji đang dùng. |
| BE Core:U7 | conflict | Cài đặt hệ thống `app-settings` | Màn cài đặt hệ thống (tạo, sửa, import Excel `importExcel`), mọi nơi gọi `getValueByKey`, `getValueByKeyAsBoolean` (chuỗi true, yes, 1 vẫn như cũ). |
| BE Core:U12 | conflict | Dữ liệu tham chiếu | Màn danh mục tham chiếu mọi app; xóa, sửa danh mục đang dùng; import Excel danh mục; cache `reference-data`. |
| BE Core:U21 | conflict | Ca làm việc `WorkShift` | RFA `workflow.service.ts` (tính hạn xử lý), AM `assignment.service.ts` (nhắc việc), job thông báo, API `workshift/get-enddate`, `get-remind-date`. |
| BE Core:U22 | tương thích | API ca làm việc (hợp đồng endpoint) | Màn cấu hình ca làm việc; mọi FE gọi tính hạn xử lý, nhắc việc. |
| BE Core:U28 | tương thích | I18n | Màn quản lý bản dịch, import i18n, hiển thị ngôn ngữ. |
| BE Core:U33 | tương thích | Khóa `AppSettingKey` mới | Rà từng khóa mới theo nhóm: ký số, preview, email queue, cache, websocket (xem bảng 1). |
| BE Core:U35 | tương thích | Index `ActivityLogEntity` | Tìm kiếm nhật ký theo `type`, `action` với dữ liệu lớn. |
| FE Core:U28 | tương thích | DatePicker/Language/FocusableLink/PageContainer | Chọn ngôn ngữ, header trang, DatePicker. |
| FE RFA-B:U36 | tương thích | ReferenceData | Trường chọn danh mục ở eForm (`05.FormGenerators` dùng `PermissionFilteredReferenceService`). Cần cột `permission` trong entity reference-data (xem N38). |
| FE Settings/Admin:U-10 | conflict | Ca làm việc | `workshift.service getValidShifts`, tính SLA và giờ làm việc, nghỉ phép. |
| FE Settings/Admin:U-19 | tương thích | Cấu hình hệ thống (App Settings) | Mọi nơi đọc `settings.getSetting*`, AppSettingsImportExcelModal. |

### 2.3. Người dùng, tổ chức, nhóm, vai trò, quyền

| Mục | Loại | Tính năng đổi | Chức năng khác cần test |
|---|---|---|---|
| BE Core:U9 | conflict | Dữ liệu màn Admin user và group | Màn danh sách người dùng và nhóm ở RFA, DMS, AM, TVTL (`group-service.ts`, `user-service.ts`); xuất Excel danh sách. |
| BE Core:U10 | tương thích | `departments/get-all-sub-department` | Màn sơ đồ tổ chức, chọn phòng ban con; nơi gọi `getAllSubDepartment` (đệ quy lấy user phòng ban, chuyển phòng ban). |
| BE Core:U11 | conflict | Xóa principal | Xóa user, nhóm ở màn quản trị; dữ liệu principal đã xóa mềm còn trong truy vấn nếu không lọc `deleted`. |
| BE Core:U14 | conflict | Cây phòng ban và nhóm | `departments/search-department-in-chart`, `getAllUserInDepartmentsRecursion`, `getAllUserInDepartments`; cây cơ cấu tổ chức RFA (chọn user theo phòng ban, kiêm nhiệm). |
| BE Core:U15 | conflict | Import phòng ban và nhóm | Import Excel phòng ban và nhóm; màn sửa nhóm, phòng ban sau import; nhóm `Eoffice All Users` có tồn tại cho user mới. |
| BE Core:U20 | conflict | Tách `UserService` thành 3 service | Thêm, sửa, xóa, import, export user (ticket 91366, 92488 của Doji); gán ký số; mọi nơi inject `UserService`. |
| BE Core:U24 | conflict | Subscriber User, Group, Role, AppSetting | Mọi thao tác ghi user, group, role, app-setting (độ trễ, cache `CurrentUser`); nếu dùng chung Redis với dịch vụ khác. |
| BE Core:U27 | conflict | Người yêu thích `user-favourite` | Màn danh bạ yêu thích, chọn người nhận nhanh. |
| BE Core:U34 | tương thích | Quyền hệ thống mới | Màn phân quyền role: danh sách quyền mới xuất hiện; role Doji cần được cấp quyền mới nếu dùng màn mới. |
| BE Core:U36 | tương thích | Subscriber audit (`EntitySubscriber`) | Lịch sử thay đổi role (`audits/*`), audit user, group. |
| BE RFA:U2 | conflict | Người quản trị (`groupAdmin`, `AdminRFA`) xử lý hộ | Nút duyệt/từ chối/trả lại trên chi tiết phiếu (N1 button policy), `workflow-actions` approve/reject/return/cancel, validation yêu cầu `requestId`. Hành vi đổi: admin loại phiếu có thể duyệt hộ, Doji phải rà `groupAdmin` đã gán. |
| FE Core:U11 | tương thích | Field People/Department/Hyperlink/Boolean/Tag/Rate/Text | Form có field phụ thuộc nhau, nhập text có khoảng trắng đầu cuối. |
| FE Core:U18 | tương thích | DepartmentPicker | Field Department, lọc phòng ban. |
| FE Core:U32 | conflict | Các service core (User/Role/Group/Department/Principal/AppSetting/...) | Màn quản lý user/nhóm/phòng ban/role, tạo user, import Excel. |
| FE RFA-A:U05 | conflict | Hướng dẫn sử dụng trong Header | `Header.tsx`, `DocManual.tsx`; dữ liệu HDSD Doji lưu SharePoint không tự chuyển sang `DocManual`. |
| FE RFA-B:U42 | tương thích | `PermissionData.getPermissionMapForUid` | Mọi nơi gọi `getPermissionMapForUid` (nút bước, `99.WorkflowStage`, `ActionBar`). |
| FE Settings/Admin:U-01 | conflict | Cơ cấu tổ chức - màn chính | Menu RFA Sidebar (ADMIN_URLS.ORG_CHART), DepartmentPicker/PeoplePicker, `getAllSubDepartment`, ListingConfig theo pathName. |
| FE Settings/Admin:U-08 | conflict | Mẫu văn bản | `RFA_PROPOSAL_TEMPLATES`, tab tài liệu mẫu trong loại yêu cầu, RFADetail chọn mẫu. |

### 2.4. Đăng nhập và xác thực

| Mục | Loại | Tính năng đổi | Chức năng khác cần test |
|---|---|---|---|
| BE Core:U1 | conflict | Đăng nhập `POST /auth/login` và `refresh-token` | Mọi client gọi `/auth/login` và `/auth/refresh-token` (mobile, add-in Outlook, FE onprem `contexts/onprem.tsx`); FE Doji web không thấy gọi trực tiếp. |
| BE Core:U2 | conflict | `AuthGuard` luồng xác thực | Toàn bộ API (guard toàn cục); cơ chế FE xử lý 401 hoặc 406 để làm mới token; đổi role, group có hiệu lực chậm tới 30 phút; `getCurrentUser`, `getPermissions`; đăng nhập khách ngoài tổ chức (Guest). |
| BE Core:U32 | tương thích | `DBController` (mongorestore, public) | Sao lưu, khôi phục DB; nếu cấu hình chặn công khai thì kiểm tra không làm hỏng backup tự động. |
| FE Core:U29 | tương thích | AccessDenied | Trang từ chối truy cập, đăng xuất MSAL. |

### 2.5. Đính kèm, tệp và lưu trữ

| Mục | Loại | Tính năng đổi | Chức năng khác cần test |
|---|---|---|---|
| BE Core:U19 | conflict | Đính kèm: đổi tên, upload, watermark | Đổi tên file đính kèm ở mọi app; xóa file; upload; xem trước có watermark. |
| BE RFA:U19 | tương thích | Phân quyền SharePoint cho thư mục phiếu | Chỉ mở rộng quyền thư mục. Test tạo phiếu, break permission, chia sẻ, upload bình luận. Chưa đọc hết. |
| BE RFA:U31 | tương thích | Entity `RequestEntity`, `RequestType`, `WorkflowTask`, `Attachment`,… | Chỉ thêm field optional; MikroORM Mongo không cần migrate. Riêng `idsRelatedItems` bị bỏ (xem R3). Test tạo/sửa loại phiếu, phiếu, task. |
| FE Core:U12 | tương thích | Field Attachment (eForm) | Đính kèm trong eForm, xuất PDF kèm lịch sử. |
| FE Core:U13 | conflict | Attachment component và manager | `AttachmentCard`, `MainDocCard`, `DigitalSignModal`, `WorkflowStageDetailTask`, comment Input/Item, field Attachment eForm, GuideModal. |
| FE Core:U14 | tương thích | Preview/PreviewToolbar/PdfViewer | Xem trước PDF/Office, `ViewDocument`, tải file. |
| FE Core:U27 | conflict | TinyMCE | Soạn thảo trên mobile, field RichText eForm, dán bảng. |
| FE Core:U34 | tương thích | sp-download | Tải nhiều tệp đính kèm. |
| FE Core:U37 | tương thích | Icon/style của picker, table, attachment, related-item | Chỉ giao diện. |
| FE RFA-A:U06 | conflict | Đính kèm: cờ tải PDF | Tab Đính kèm trong chi tiết phiếu; `AttachmentCard.tsx`; nghiệp vụ tải PDF kèm dấu mờ/lịch sử cho đính kèm. |
| FE RFA-A:U07 | conflict | Tab Đính kèm: tải xuống | `RFAAtmTab.tsx`; upload/tải ở `AttachmentCard`; mọi file đã lưu SharePoint của Doji; cần BE file service v3.0.1. |
| FE RFA-B:U33 | tương thích | Xem trước tệp (FilePreview) | Xem file PDF ở chi tiết phiếu, `attachment-sp-service`, `FilePreview`. |

### 2.6. Ký số và chữ ký

| Mục | Loại | Tính năng đổi | Chức năng khác cần test |
|---|---|---|---|
| BE Core:U6 | conflict | Nhật ký hoạt động `activity-logs` | Màn lịch sử hoạt động ở RFA, DMS, AM (gọi `activity-logs/paginate`), `log-mobile` từ mobile, add-in Office ghi log. |
| BE Core:U16 | conflict | Ký số: tài khoản và ảnh chữ ký | Màn quản lý chữ ký số cá nhân, quản trị tài khoản ký số, `digi-sign-accounts/*`, luồng ký ở RFA. |
| BE Core:U31 | conflict | Chữ ký queue ký số và exchange | Luồng ký số RFA (`can-sign-document`, `enqueue/:id`), worker ký số (RabbitMQ), `digi-sign/paginate`. |
| BE RFA:U30 | tương thích | Job ký số (`digi-sign.service`) | Chỉ mở rộng loại ký; cần test ký số nội bộ hiện có của Doji, `digi-sign` ở core, `check-status-digital-sign`. |
| FE Core:U15 | conflict | DocumentSign phụ: PageNav, SignPicker, PositionEditor | Modal ký số RFA (`DigitalSignModal`), chọn chữ ký. |
| FE Core:U33 | conflict | DigiSignAccountService/DigiSignService | `SignPicker`, `DigitalSignModal`, `DigiSignStatusModal`, cấu hình tài khoản ký. |
| FE RFA-A:U02 | conflict | Ký số nhúng (nút "Ký số") | Bước `embeddedDigitalSignature` trong quy trình; `digiSignService.canSign/sign`; phiếu có bước ký số đang chạy. |
| FE RFA-A:U03 | tương thích | Ký nhanh (`QuickSign`) | Màn ký số trong `UpdatePositionDigitalSignModal` (gọi QuickSign). |
| FE RFA-A:U04 | conflict | Thẻ tài liệu ký số | `DigitalSigningCard.tsx`, `convertPdf` ở `06.MainDocCard`, tải file ký. Key `RFA_DOWN_LOAD_PDF_FILE_STATUS` Doji chưa có. |
| FE RFA-B:U08 | tương thích | Đóng dấu, Danh mục, Thời gian xử lý, RFA/RFC Control Sheet, Pháp chế | Các màn `08.stamp`, `12.category`, `14.rfa-time`, `10/11.*control-sheet`, `09.legal`. |
| FE RFA-B:U20 | conflict | Chữ ký cá nhân | `01.SignatureListModal`, `03.CreateSignatureModal`, xuất PDF có chữ ký (`request-service` `HISTORY_SIGN_REGISTRATION_FORM`), ký số, `signatureAccountService`. |
| FE RFA-B:U48 | tương thích | Thay `antd message` bằng `useMessage()` | Mọi thông báo thành công/lỗi, các màn Doji tự viết giữ `message` antd cũ thì khác kiểu hiển thị. |

### 2.7. Thông báo, email và realtime

| Mục | Loại | Tính năng đổi | Chức năng khác cần test |
|---|---|---|---|
| BE Core:U17 | conflict | Gửi mail (`EmailService`) | Mọi chức năng gửi mail (workflow RFA, nhắc việc, QR 2FA); gửi mail nhiều người nhận; thông báo push. |
| BE Core:U18 | conflict | Thông báo `getNotifiesByUser` | Chuông thông báo, `notifications/get-notifies-by-user`, đánh dấu đã đọc, thông báo từng app RFA, DMS, AM. |
| BE RFA:U11 | conflict | Thông báo (`NotificationService`) | Test chuông thông báo, đánh dấu đã xem/ẩn (`seen`/`hideNotif`), tiêu đề thông báo trên FE, mọi nơi gọi `notificationService` sau hành động workflow. |
| BE RFA:U27 | conflict | Job `overdue-mail` | Khóa cấu hình đổi từ DAYS sang HOURS: giá trị Doji đang đặt sẽ không còn tác dụng (rơi về mặc định 1). Lịch gửi mail đổi. Test thông báo đến hạn/quá hạn (Doji vừa làm UC04 và bug 118984 trên job này), `ENABLE_SEND_OVERDUE_MAIL`, `SENT_FOLLOW_REQUEST_TYPE`. |
| BE RFA:U28 | tương thích | Job `notificationNeedToHandleMail` | Giờ gửi mail đổi từ 15h sang 7h; phụ thuộc bảng `WorkShift` có dữ liệu. Test mail nhắc việc cần xử lý. |
| FE Core:U02 | conflict | Realtime thông báo | Chuông thông báo (`notification-data-context`), RFA `Sidebar.tsx` (reload list), `RFAList.tsx`, `PreparedDataProvider`. |
| FE Core:U03 | tương thích | Notification FE | `NotificationCard`, `notification-data-context` (core và rfa), badge chuông. |
| FE Core:U04 | conflict | NotificationLimitsModal | Màn cấu hình giới hạn thông báo, gửi email thông báo theo user, `UserEntity`. |
| FE RFA-A:U25 | tương thích | Header: chuông thông báo, menu người dùng | `Header.tsx`; `useNotificationData` (core); mở phiếu từ thông báo (N23). |
| FE Settings/Admin:U-25 | tương thích | Thông báo thao tác màn cài đặt | Các màn cài đặt RFA dùng message. |

### 2.8. Loại yêu cầu, e-form, biểu mẫu, danh mục

| Mục | Loại | Tính năng đổi | Chức năng khác cần test |
|---|---|---|---|
| BE RFA:U23 | conflict | Loại phiếu: lấy danh sách | Doji lọc loại phiếu theo `pnl` của người dùng sẽ không còn. Test màn chọn loại phiếu, quản lý loại phiếu, tạo phiếu. |
| FE Core:U05 | conflict | FormGenerator | Mọi màn eForm RFA Doji (tạo/chi tiết phiếu), in/xuất PDF, validate khi submit. |
| FE Core:U06 | tương thích | FormField/UniversalField | Form có field ẩn/hiện điều kiện, i18n placeholder. |
| FE Core:U07 | conflict | NumberField/CalculatorField | Mọi field Number/Calculator trong eForm, tổng cột bảng JSON, báo cáo số tiền (`formatVND`). |
| FE RFA-A:U16 | tương thích | Form động (`FormGenerators`) | `05.FormGenerators.tsx`, nơi gọi `validateMainForm` (lưu, gửi ở `00.RFADetail`, ActionBar). |
| FE RFA-B:U06 | conflict | Loại phiếu và Phát sinh | `ArisingTypeReport`, `RFAAraisingReport`, i18n trạng thái. |
| FE RFA-B:U45 | tương thích | `request-type` model | Màn cấu hình loại yêu cầu, tạo phiếu. Cần cột mới ở BE (ngoài vùng FE). |
| FE Settings/Admin:U-02 | conflict | Org - form thông tin đơn vị | Chọn trưởng đơn vị/người phụ trách trong workflow (headOfDepartment), cây phòng ban. |
| FE Settings/Admin:U-13 | conflict | Loại yêu cầu - danh sách/lọc/sắp xếp | RFADetail dropdown loại yêu cầu, `ReoderRequestTypeListModal`, xuất Excel loại yêu cầu. |
| FE Settings/Admin:U-16 | tương thích | Nhóm yêu cầu - sắp xếp thứ tự | Danh sách nhóm yêu cầu và dropdown tạo tờ trình. |
| FE Settings/Admin:U-17 | tương thích | Loại yêu cầu - danh sách E-Form con | `EFormList`, `ReorderDetailPart`, chọn e-form khi tạo tờ trình. |
| FE Settings/Admin:U-18 | conflict | E-Form - danh sách và chi tiết | RFADetail render e-form (form-generator), `EFormList` trong loại yêu cầu, tích hợp mapping. |
| FE Settings/Admin:U-20 | tương thích | Danh mục dùng chung | Màn Reference data, nơi dropdown dùng reference data. |

### 2.9. Cấu hình quy trình và quy tắc

| Mục | Loại | Tính năng đổi | Chức năng khác cần test |
|---|---|---|---|
| BE Core:U29 | tương thích | Mail template `workflow-emails` | Màn quản lý mẫu mail, gửi mail dùng template, gửi bug report. |
| BE RFA:U32 | tương thích | Điều kiện/enum workflow-permission | Chỉ thêm, điều kiện `runningRecall` của Doji xem R1. Test phân quyền hành động theo bước. |
| FE RFA-B:U15 | tương thích | Thêm bước trên/dưới | Thêm bước trên/dưới khi chạy (`02.WorkflowDetail`), `settingAddStep` đã lưu. Dữ liệu `returnMode_*` Doji đã lưu theo giá trị sai sẽ được đọc theo đúng khóa. |
| FE RFA-B:U16 | tương thích | Quyền của bước | Cấu hình quyền bước, nút Hủy phiếu (`RunningRequestToCancel`), `CancelDefaultCondition`. |
| FE RFA-B:U50 | tương thích | `activity-log`, `workflow-service`, `workflow.ts` | `loadWorkflowTask`, nhật ký hoạt động. |
| FE Settings/Admin:U-09 | tương thích | Quy tắc nghiệp vụ | `WorkflowRuleWrapper`, `03.WorkflowRuleChoiceField`, RFADetail áp dụng rule. |
| FE Settings/Admin:U-21 | tương thích | Song ngữ | i18n-service, nạp bản dịch theo màn hình. |

### 2.10. Luồng duyệt: các hành động

| Mục | Loại | Tính năng đổi | Chức năng khác cần test |
|---|---|---|---|
| BE Core:U30 | conflict | Field entity lõi | Mọi màn đọc ghi User, Department, Group, Notification, ký số, mục liên quan, cài đặt. |
| BE RFA:U1 | conflict | Giữ quyết định (keep-decision) | Route `POST /workflow-actions/keep-decision`, `workflow.controller` gửi mail `sendMailAfterWfAction('keep-decision')`, trạng thái hiển thị `customStatus`, tab Đang xử lý (updateUserHandle). |
| BE RFA:U3 | tương thích | Duyệt: chọn lại người duyệt bước kế | Chỉ kích hoạt khi bước cấu hình `needRepickApprover`. Test `workflow-tasks/check-next-step-need-repick-approver`, `approve` có bước kế chọn người. |
| BE RFA:U4 | tương thích | Duyệt: bỏ qua trùng / hợp nhất task | Thêm field `jobAction` (optional) trên task; test job `skip-task-overdue`, `auto-cancel-overdue`, hiển thị lịch sử task. |
| BE RFA:U6 | tương thích | Duyệt/Từ chối: kết quả bước tiếp theo theo quy tắc nhảy | Doji không đặt `stepJumpRules` thì hành vi như cũ. Test từ chối ở bước `reject-then-stop`, trả lại về người trình, `customStatus` sau từ chối/trả lại (workflow.service.ts dòng 620-640), `stepJumpSetting`. |
| BE RFA:U7 | conflict | Hành động workflow: thay đổi hợp đồng API | FE v35 của Doji nếu không gửi `requestId` thì bị từ chối (admin check). Test mọi route `workflow-actions` (approve/reject/return/request-to-change/support/cancel/keep-decision) với FE nào dùng. |
| BE RFA:U8 | tương thích | Trình phiếu (start) | Test `POST /workflow-actions/start-workflow` (v3.0.1 vẫn nhận `rfaRelatedItemsId`), tạo phiếu liên kết, gửi mail chia sẻ, `startWorkflow` với loại phiếu Doji có nhiều bước. |
| BE RFA:U9 | conflict | Hủy phiếu | Do `CarEntity.driver` đổi kiểu (U17), phiếu đặt xe cũ không có driver thì `car.driver.email` lỗi. Test hủy phiếu đặt xe, `workflow-sendemail` mail điều xe, `auto-cancel-overdue`. |
| BE RFA:U10 | tương thích | Yêu cầu thay đổi / hỗ trợ | Doji không cấu hình khóa mới thì như cũ. Test request-to-change, apply-change, request-support, duyệt khi còn task `REQUEST_TO_UPDATE`. |
| BE RFA:U26 | tương thích | Job `skip-task-overdue` | Test bước `skipStepWhenOutOfDate` trên phiếu Doji. |
| BE RFA:U33 | tương thích | Enum/consts mới | Chỉ thêm. Cần seed AppSetting/mẫu mail mới nếu tính năng tương ứng dùng. |
| FE RFA-A:U01 | conflict | Thu hồi sang "Phê duyệt lại" (Revoke) | Nút Phê duyệt lại trong `ActionBar.tsx`; `workflowActionsService.recallWorkflow`; quyền bước của mọi quy trình Doji (phải thêm `runningRevokeCurrentTaskMode`, nếu không nút có thể mất). |
| FE RFA-A:U08 | tương thích | Tài liệu chính: "Tạo từ mẫu" | `06.MainDocCard.tsx`; `RFA_ENABLE_PRINT_PDF`, `ENABLE_EXPORT_WITH_FOOTER`; `fileFormatAttachment`. |
| FE RFA-A:U14 | tương thích | Tab quy trình (WorkflowDetail) | `02.WorkflowDetail.tsx`; đổi người trình rồi xem quy trình; cần BE có endpoint `loadWorkflowTask`; mất chọn theo thể loại (xem R08). |
| FE RFA-A:U23 | tương thích | Modal duyệt/từ chối trong todo | `03.RFATodoApproveModal.tsx`; luồng duyệt từ todo và từ chi tiết. |
| FE RFA-A:U29 | conflict | Mobile: gọi API gửi quy trình | Gửi/trình lại phiếu trên mobile; phân quyền sau gửi và email thông báo; BE phải có hai endpoint này (Doji FE đã khai báo hai hàm ở `workflow-service`, nhưng cần BE khớp). |
| FE RFA-A:U31 | tương thích | ActionBar: xuất lịch sử/eForm | `ActionBar.tsx`, `RFADetailButtons.tsx`, xuất eForm/lịch sử. |
| FE RFA-B:U14 | conflict | Cấu hình quy trình: trang chính, bước | `01.WorkflowConfig`, `02.WorkflowConfigStep`, `03.1/03.2`, lưu và mở lại workflow cũ của Doji, tạo bước thêm. Khi lưu từ UI v3.0.1 sẽ ghi thêm khóa mới vào JSON cấu hình. |
| FE RFA-B:U17 | tương thích | Cấu hình hành động eForm (10.ConfigEformActionModal) | Modal giao diện phê duyệt, nút hành động trên `ActionBar`. |
| FE RFA-B:U18 | tương thích | Quy tắc chuyển bước cũ (05.StepJumpSetting) | `WorkflowActionModal` chọn bước khi duyệt/trả lại, `StepJumpSetting`, `StepJumpRuleList`. |
| FE RFA-B:U19 | conflict | Sơ đồ tiến trình phê duyệt | `99.WorkflowStage`, `01.WorkflowStageDetailTask`, thu hồi task (RECALL_TASK), màn chi tiết phiếu, mobile detail. |
| FE RFA-B:U30 | tương thích | Hỗ trợ văn phòng | `17.office-support`. |
| FE RFA-B:U32 | conflict | Hộp thoại hành động phê duyệt (WorkflowActionModal) | Duyệt/Từ chối/Trả lại/Yêu cầu bổ sung/Bảo lưu trong `ActionBar`, mobile `03.ButtonAction`, quy trình có chọn người duyệt kế tiếp, hội đồng biểu quyết. Khác biệt 2736 dòng so với Doji nên mọi tùy biến Doji trong file này sẽ bị ghi đè. |
| FE RFA-B:U35 | tương thích | Nút chung và hiển thị | Mọi nút xuất Excel ở danh sách. |
| FE RFA-B:U38 | conflict | Mô hình cấu hình quy trình | Gửi thông báo khi duyệt/từ chối/trả lại (`workflow-approve.service`, `workflow-sendemail.service`), `02.WorkflowTemplateDetail`, mọi workflow Doji đã cấu hình thông báo chung (xem R14). |
| FE RFA-B:U39 | conflict | `workflow-rule-service` (chọn người duyệt FE) | Chọn người duyệt khi tạo phiếu (`00.RFADetail`), bước dùng `otherHODs`, `directManager`, `headOfDepartment`, quy tắc `rule`. Tùy biến Doji trong file này sẽ bị ghi đè. |
| FE RFA-B:U40 | tương thích | `workflow-actions-service` | Nút hành động duyệt/trả lại gọi service này. |
| FE RFA-B:U41 | tương thích | `workflow-task` (model/service) | Hội đồng biểu quyết, `WorkflowActionModal`, sơ đồ tiến trình. |
| FE RFA-B:U43 | tương thích | `func-config` (cấu hình hành động eForm) | Hành động eForm sau duyệt (`ConfigEformActionModal`). |
| FE Settings/Admin:U-11 | conflict | Mẫu email quy trình | Thu hồi tờ trình và email thu hồi, `workflow-sendemail.service`. |
| FE Settings/Admin:U-12 | conflict | Cấu hình quy trình - chi tiết | `workflow-sendemail/approve/reject/cancel.service`, `WorkflowConfig`, tạo tờ trình chọn quy trình theo nhóm yêu cầu. |

### 2.11. Phiếu RFA: chi tiết, tạo, nhân bản, chia sẻ, liên kết

| Mục | Loại | Tính năng đổi | Chức năng khác cần test |
|---|---|---|---|
| BE Core:U25 | conflict | Pipe và interceptor chung | Màn hiển thị lỗi validate form; log dung lượng lớn; mọi API trả lỗi 4xx. |
| BE Core:U38 | tương thích | `HEALTHCHECK` và cache `related-items/settings` | Màn mục liên quan, `related-items/settings`, giám sát healthcheck của load balancer. |
| BE RFA:U14 | conflict | Danh sách phiếu (`request.dal`) | Tab Đang/Đã xử lý phụ thuộc job N38 phải chạy trước. Test mọi danh sách phiếu, sắp xếp tiếng Việt, tìm kiếm. |
| BE RFA:U22 | tương thích | Bình luận | Test bình luận, đếm bình luận trên chi tiết phiếu. |
| BE RFA:U24 | conflict | Sinh mã phiếu `generateCode` / nhân bản | Mọi loại phiếu Doji có mẫu mã chứa `[region]` sẽ sinh mã khác (có thể trùng/lệch số thứ tự). Test tạo phiếu, nhân bản, tạo bản sao, tờ trình liên thông. |
| FE Core:U20 | conflict | Comment | Tab trao đổi/bình luận phiếu RFA, gửi kèm tệp. |
| FE Core:U21 | conflict | RelatedItem | `RFARelatedItems`, thêm/xóa phiếu liên quan, tải tất cả. |
| FE RFA-A:U10 | tương thích | Chia sẻ phiếu | `SharedModal.tsx`, `ShareCard.tsx`, `requestService.shareToRelatedItems`. |
| FE RFA-A:U11 | tương thích | Thẻ Chia sẻ trong chi tiết | `ShareCard.tsx` và gỡ người chia sẻ. |
| FE RFA-A:U12 | tương thích | Hộp thoại URL phiếu | `ShowURLModal.tsx`; nút copy link ở danh sách (N17). |
| FE RFA-A:U13 | conflict | Phiếu không đủ quyền / chi tiết phiếu liên quan | `01.DetailWithoutPermission.tsx`, `RelatedItemDetail.tsx`; cần cấu hình `relatedItemSettings` loại DMS có `detailUrl`, thiếu thì link DMS hỏng. |
| FE RFA-A:U17 | conflict | Tạo/gửi phiếu (`RFADetail`) | `00.RFADetail.tsx`, `ActionBar.tsx` (dòng ~2083, 2132), mobile `00.RFAMobileDetail.tsx` (~2298); khóa i18n `require-*` đổi sang `fields-error-*` (bản dịch Doji tùy biến sẽ không khớp); toàn bộ luồng tạo, lưu, gửi, trình lại, hủy. |
| FE RFA-A:U18 | tương thích | Lịch sử hoạt động | `RFATabHistoryDetail.tsx`, `field-security.ts`, `ActivityLogFilter`, `ActivityRFADetail`. |
| FE RFA-A:U20 | tương thích | Mở phiếu từ URL `itemId` | `01.RFAList.tsx`; link thông báo/mail mở phiếu theo `itemId`; màn hình nào dùng `item1` ngay sau mở. |
| FE RFA-A:U24 | tương thích | Tìm kiếm phiếu (`SearchList`) | `07.search/01.SearchList.tsx`; `ENABLE_RFA_SEARCH`; `DISABLE_REQUEST_ACCESS_RFA`; xuất Excel. |
| FE RFA-A:U28 | tương thích | Chi tiết Mobile (`RFAMobileDetail`) | `00.RFAMobileDetail.tsx`; quyền admin RFA trên mobile; loại phiếu có `hideFromSelectList`. |
| FE RFA-B:U04 | conflict | Trạng thái phiếu | `StatusReport`, `RequestStatusChart` (vẫn dựng Excel FE), lọc theo trạng thái. |
| FE RFA-B:U34 | tương thích | Bình luận (RFAComment) | Tab bình luận chi tiết phiếu, đếm số comment. |
| FE RFA-B:U44 | conflict | `request-service` (phần đã có) | Xuất PDF/in phiếu có chữ ký theo bước, mẫu eForm Doji dùng merge field `sign_step_N`, xuất lịch sử duyệt, `usersViewed`, `paymentStatus`, `updatePositionSign`. |
| FE Settings/Admin:U-04 | conflict | Nhóm - danh sách và chi tiết | Chọn nhóm trong PeoplePicker, quy trình chọn nhóm, ImportExcel nhóm, `groupService`. |
| FE Settings/Admin:U-05 | conflict | Người dùng - danh sách và chi tiết | Đăng nhập lần đầu/đồng bộ AD, xuất Excel user, người duyệt thay thế (`secretaries`), nhóm tự sinh `allUserGroup`. |
| FE Settings/Admin:U-06 | tương thích | Phân quyền (Roles) - chi tiết | `roles.service`, `canAccessAny`, báo cáo KPI/công tác/IT ticket lọc theo đơn vị, RoleList. |
| FE Settings/Admin:U-07 | tương thích | Phân quyền - Lịch sử | `audit.controller`, RoleList. |

### 2.12. Danh sách, tìm kiếm, todo, sidebar, mobile

| Mục | Loại | Tính năng đổi | Chức năng khác cần test |
|---|---|---|---|
| BE Core:U13 | conflict | Tìm kiếm người và nhóm (people-picker) | `principals/search`, `search-advance`; mọi people-picker ở RFA, DMS, AM (chọn người xử lý, người nhận). |
| BE RFA:U13 | conflict | Việc cần xử lý (todo) / Sắp tới / Giao việc | Test tab Todo, Sắp tới, Giao việc, `my-todo-tasks-home-page`, `POST /workflow-tasks/todo`, task hỗ trợ `originApprover`. Chưa đọc hết thân aggregate. |
| BE RFA:U15 | tương thích | Đếm badge sidebar | Test badge sidebar, `count-sidebar` route, `listing-configs` (cùng tên bảng). |
| FE Core:U19 | conflict | Avatar | Avatar trong danh sách, comment, people picker, đầu trang. |
| FE Core:U23 | tương thích | DefTable | Mọi danh sách dùng DefTable (RFA list, todo, setting), độ rộng cột. |
| FE Core:U24 | tương thích | Sidebar core | Sidebar RFA (`Sidebar.tsx`), thu gọn menu. |
| FE Core:U25 | conflict | DropdownSelectField | Dropdown có tìm kiếm trong bộ lọc/biểu mẫu, bản dịch nhãn. |
| FE Core:U26 | tương thích | customize-filter | Bộ lọc danh sách RFA. |
| FE RFA-A:U15 | tương thích | Khung thông tin chung (`BriefAndTabs`) | `01.BriefAndTabs.tsx`; chọn thể loại/loại phiếu ở form tạo; `hideExchangeTab`. |
| FE RFA-A:U21 | tương thích | Danh sách: cấu hình cột ngày | Cột ngày trong `RFAList` (cấu hình listing hiện hữu của Doji). Bảng đầu vào ghi sai (bản lập theo v2.0.16). |
| FE RFA-A:U22 | conflict | Danh sách việc cần xử lý (todo) | `02.todo/01.RFATodoList.tsx`, `06.ExportExcelButton`, duyệt hàng loạt; Doji phải đổi cấu hình `ACTIVE_CHECKBOX_TODO` sang hai key mới. |
| FE RFA-A:U30 | tương thích | iPad: danh sách (`RFAListTPBank`) | `11.ipad-version/03.Lists/RFAListTPBank.tsx`; chỉ lệch kiểu hiển thị thông báo. |
| FE Settings/Admin:U-23 | conflict | Sidebar Cài đặt RFA - cổng quyền | `Sidebar.tsx` RFA, RFA.tsx route gate, App.tsx `/admin/*`. |
| FE Settings/Admin:U-24 | tương thích | Trang chủ Home (portal) | `Header`, `HomeContent`, `HomeContentOption2`, `APP_LINK_HOME_CUSTOM`. |
| FE Settings/Admin:U-26 | tương thích | Phân trang và lọc chung | `RFAList`, `SLASummaryReport`, list cài đặt. |

### 2.13. Bàn giao và ủy quyền

| Mục | Loại | Tính năng đổi | Chức năng khác cần test |
|---|---|---|---|
| BE RFA:U18 | conflict | Bàn giao công việc | Dữ liệu `hand-over` cũ (from là principal) cần migrate; `reason` bắt buộc làm bản ghi cũ không hợp lệ. Test màn bàn giao, `change-approver`, todo ủy quyền (N42), ủy quyền (U20). |
| BE RFA:U20 | tương thích | Ủy quyền phê duyệt | Test ủy quyền phê duyệt, tìm việc ủy quyền. |
| FE RFA-A:U27 | tương thích | Sidebar: nhóm "Bàn giao", nút Tạo mới | `Sidebar.tsx`; role Doji có `ManageHandOver` vẫn thấy Bàn giao (điều kiện là OR); trang Bàn giao trong `RFA.tsx`. |
| FE RFA-B:U11 | tương thích | Ủy quyền: danh sách và xuất Excel | `01.WorkflowDelegation` xuất Excel. |
| FE RFA-B:U12 | tương thích | Ủy quyền: form tạo/sửa | Tạo/sửa ủy quyền, `workflowDelegationSettingService`, quyền `CanDelegation`, lọc quy trình theo PnL. |
| FE RFA-B:U13 | tương thích | Ủy quyền: form lọc | `03WorkflowDelegationFilterForm`. |
| FE RFA-B:U47 | conflict | `hand-over` service | Màn bàn giao, `hand-over-history`, API `/hand-over`. Dữ liệu `title`, `to` Doji dùng không còn trên model FE. |
| FE Settings/Admin:U-22 | conflict | Bàn giao công việc (Handover) | `hand-over.controller` (15 endpoint), `change-approver`, `WorkflowActionModal` người thay thế, delegation. |

### 2.14. Đặt xe

| Mục | Loại | Tính năng đổi | Chức năng khác cần test |
|---|---|---|---|
| BE RFA:U17 | conflict | Đặt xe | Dữ liệu `car` cũ có `driver` là chuỗi phải migrate sang tham chiếu `driver` (cần thêm bản ghi tài xế, N18). Test đặt xe, booking-car, mail hủy phiếu (U9), `car.service` tìm theo `driver` (regex trên chuỗi), báo cáo xe, mail điều xe (N15). |
| FE RFA-B:U21 | conflict | Danh sách xe (CarList, CarDetail, Filter) | `CarList`, `CarDetail`, quản lý xe, API car. Cần dữ liệu Driver cho xe cũ, `CarEntity.email` không còn. |
| FE RFA-B:U22 | tương thích | Lịch xe tổng (BookingAll) | `BookingAll`, mở phiếu theo `ITEM_ID`. Nếu Doji chưa đặt `NUMBER_DISPLAY_DATE_CAR` thì mặc định đổi từ 5 sang 3. |
| FE RFA-B:U23 | conflict | Thẻ/chọn xe | `CarCard`, `DescriptionCard`, `ModalCarPicker`, `FilterCar`, form phiếu đặt xe, `ModalTimeBooking`. |
| FE RFA-B:U24 | conflict | Báo cáo đặt xe (Trạng thái xử lý, Đánh giá, Lịch) | `BookingReport`, `ReportProcessingStatus`, `ReportEvaluation`, `ReportSchedule`, setting `ENABLE_REPORTS_CAR_BOOKING`. |
| FE RFA-B:U25 | tương thích | Sidebar đặt xe | `14.carbooking/Sidebar`, `01.settings/Sidebar`, quyền `checkPermissionViewSettingCar`. |

### 2.15. Phòng họp

| Mục | Loại | Tính năng đổi | Chức năng khác cần test |
|---|---|---|---|
| BE RFA:U16 | conflict | Đặt phòng họp | Test màn đặt phòng họp, lịch phòng, job `remind-meeting-schedule` (U29). Đây là lỗi hồi quy của v3.0.1 (lịch chưa duyệt vẫn hiện). |
| BE RFA:U29 | tương thích | Job `remind-meeting-schedule` | Thời điểm nhắc có thể trễ tối đa 5 phút. Test nhắc lịch họp. |
| FE RFA-B:U26 | conflict | Lịch phòng họp (MeetingRoomList) | `MeetingRoomList`, `RFADetail`, quyền xem phiếu. Doji dùng modal `newRFAModalRef`, v3.0.1 mở theo cách khác. |
| FE RFA-B:U27 | conflict | Tạo phòng họp | `MeetingRoomCreateModal`, hiển thị ảnh phòng cũ đã lưu ở SharePoint (kiểm tra URL ảnh). |
| FE RFA-B:U28 | conflict | Báo cáo phòng họp | `ReportProcessingStatus`, `ReportEvaluation`, `ReportMeeting`, API `getReportMeetingProcessingStatus` (tham số `requesters` cần BE v3.0.1). Dữ liệu cũ của Doji chỉ có trong `additional` thì báo cáo trống. |
| FE RFA-B:U29 | tương thích | Họp lặp | `MeetingRepeatModal`, `MeetingTimeRange`, form đặt phòng. |

### 2.16. Mượn trả tài liệu, DMS/ECM và tích hợp ngoài

| Mục | Loại | Tính năng đổi | Chức năng khác cần test |
|---|---|---|---|
| BE Core:U3 | tương thích | Khởi động API (`main.ts`) | Gọi API từ FE khác miền; tải PDF theo Range; seed dữ liệu RFA/DMS/AM (xem R14); reverse proxy timeout. |
| BE Core:U8 | tương thích | Quyền ECM bổ sung cho CRUD vai trò, danh mục, mail | Màn quản lý vai trò, danh mục, mẫu mail: kiểm role Doji không bị cấp nhầm quyền ECM. |
| BE RFA:U5 | tương thích | Duyệt xong: tạo DMS + webhook | Doji không dùng `embeddedDigitalSignature` thì y nguyên. Test duyệt bước cuối, `createDMSFromRFA`, webhook sau duyệt, phiếu có DMS (`dmsId`). |
| BE RFA:U12 | conflict | Tạo hồ sơ DMS từ RFA (`createDMSFromRFA`) | Khi `disableMoveFile` bật thì file đính kèm vào DMS đổi. Test duyệt xong tạo DMS (U5), `request.service.ts:1011`, job ký số tạo DMS (U30), `delete-dms-from-rfa`. |
| FE RFA-B:U31 | tương thích | DMS chi tiết, chia sẻ, giao việc | `50.dms` (DMS Doji ở lib `@ngo/dms` riêng, cấu trúc khác). |
| FE Settings/Admin:U-14 | tương thích | Loại yêu cầu - Tạo DMS | Tạo văn bản DMS khi tờ trình được duyệt. |

### 2.17. Báo cáo và dashboard

| Mục | Loại | Tính năng đổi | Chức năng khác cần test |
|---|---|---|---|
| BE Core:U23 | conflict | Import role (`new-import-excel`) | Import và tạo role, kiểm tra quyền sau import, `roles/get-all-roles`. |
| BE Core:U37 | tương thích | Danh sách service export và `ServiceBase` | Mọi service kế thừa `ServiceBase` ở RFA, DMS, AM (biên dịch, ghi đè trùng tên `findAll`). |
| BE RFA:U21 | tương thích | Báo cáo FA Control Sheet / SLA / trạng thái | Test báo cáo FA Control Sheet, báo cáo trạng thái phiếu, SLA, xuất Excel lớn. |
| FE Core:U10 | conflict | Bảng JSON (Json.tsx, native-table, import-export) | Bảng JSON trong eForm, nhập/xuất Excel bảng, dán user theo chunk, tổng cột. |
| FE Core:U16 | conflict | PeoplePicker | Mọi chỗ chọn người (RFA form field People, bước duyệt, chia sẻ); AM dùng `showAllOrgchart` ở 12 file không có ở nền mới. |
| FE Core:U17 | conflict | PeoplePickerOrgChartRender | Modal chọn từ sơ đồ tổ chức, tìm user/nhóm. |
| FE RFA-A:U09 | tương thích | Chọn mẫu xuất eForm | `SelectLayoutExportModal.tsx`, `PreviewExportModal.tsx`, nút Xuất trong `ActionBar`/mobile `ButtonAction`; thư mục mẫu `.../landscape`, `.../portrait` trên SharePoint. |
| FE RFA-B:U01 | tương thích | Trang danh sách báo cáo (ReportWrapper) | Màn `/rfa/report`, từng quyền `ViewAll*Report`, AppSetting `IN_USE_REPORTS`, quyền của role Doji. |
| FE RFA-B:U02 | conflict | SLA tổng hợp | `SLASummaryReport`, nút Xuất Excel, quyền `ViewAllSLASummary`/`ViewSLASummary`, BE endpoint `sla-summary/export`. |
| FE RFA-B:U03 | conflict | SLA vi phạm | `01.SLAViolatedList`, `02.SLAViolatedListFilterForm`, quyền SLA vi phạm. |
| FE RFA-B:U05 | conflict | Trạng thái công việc | `TaskStatusReport`, `TaskStatusReportFilterForm`, endpoint BE tương ứng. |
| FE RFA-B:U07 | conflict | FA Control Sheet sang `13.rfa-control` | `FaControlSheet`, quyền `ViewAllFAReport`/`ViewFAReport`, route báo cáo FA. |
| FE RFA-B:U09 | tương thích | Giao diện panel bộ lọc báo cáo | Mọi `*FilterForm` báo cáo (hiển thị trên di động, rộng 1/3 màn). |
| FE RFA-B:U10 | conflict | Dashboard RFA | Trang chủ `/rfa`, `countSidebarService.getCountDashboard`, `ENABLE_COUNT_WAITING_CANCELLATION`, thẻ pháp chế `LEGAL_RFC_DASHBOARD`. Phải đặt `DASHBOARD_RFA_VERSION=v1` nếu Doji muốn giữ giao diện cũ (v3.0.1 không còn đọc `OLD_DASHBOARD_RFA`). |
| FE Settings/Admin:U-03 | conflict | Org - Import Excel đơn vị | Endpoint `/departments/import-excel` và `import-excel-from-tt-tvtl` (BE v3.0.1 vẫn còn). |
| FE Settings/Admin:U-15 | tương thích | Loại yêu cầu - tài liệu mẫu và mẫu xuất | `DocumentTemplateList`, `ExportTemplateList`. |

### 2.18. Job nền

| Mục | Loại | Tính năng đổi | Chức năng khác cần test |
|---|---|---|---|
| BE Core:U5 | tương thích | Job nền `core-jobs` | Gửi thông báo vượt hạn (`over-date-notification-limits`); log nhiều hơn; cấu hình pm2 và Dockerfile-job (xem R16). |
| BE RFA:U25 | tương thích | Job `auto-cancel-overdue` | Không cấu hình `CANCEL_NOTE` thì dùng mặc định rỗng/dự phòng (chưa xác minh chuỗi dự phòng). Test hủy tự động phiếu quá hạn. |

### 2.19. Giao diện chung và tiện ích

| Mục | Loại | Tính năng đổi | Chức năng khác cần test |
|---|---|---|---|
| FE Core:U01 | conflict | ServiceBase (HTTP client) | Mọi service gọi API (core, rfa), đăng nhập, `setConfig` trong mount.tsx, xử lý lỗi 406/60001, upload/download. |
| FE Core:U22 | conflict | GuideModal | Header RFA (nút hướng dẫn), quản lý tài liệu hướng dẫn/video. |
| FE Core:U30 | tương thích | PreparedDataProvider/prepare-* | Khởi động app, i18n, SharePoint context (`sp.baseUrl`). |
| FE Core:U31 | tương thích | HeaderProvider | `SearchList`, notification-data-context, thanh tìm kiếm header. |
| FE RFA-A:U19 | tương thích | Khung modal và thẻ (`RFAFullModal`, `RFACard`, `ContentCard`) | Các màn dùng `RFAFullModal`/`RFACard` (chi tiết phiếu, thẻ trong `97.rfa-card-custom`). |
| FE RFA-A:U26 | conflict | ClientLogo | `ClientLogo.tsx`, `Header.tsx`, cấu hình `QUICK_LINK`; logo tùy biến Doji mất (xem R11). |
| FE RFA-B:U37 | tương thích | Textarea, RfaCustomModal | Mọi nơi dùng `Textarea`. |

### 2.20. Khác

| Mục | Loại | Tính năng đổi | Chức năng khác cần test |
|---|---|---|---|
| BE Core:U26 | tương thích | Bộ đếm số tự tăng | Sinh mã số tự tăng ở RFA, DMS, AM (số văn bản, mã phiếu). |
| FE Core:U08 | tương thích | DateTimeField | Form có ngày giờ (đặt xe, phòng họp), lịch làm việc. |
| FE Core:U09 | tương thích | ChoiceField | Field Choice dùng cây, lọc phụ thuộc. |
| FE Core:U36 | tương thích | constants (enum) cập nhật | Code import enum bị bỏ từ `@ngo/core`. |
| FE RFA-B:U46 | tương thích | `RFAStatusRender` | Danh sách phiếu, sơ đồ tiến trình, báo cáo trạng thái. |
| FE RFA-B:U49 | tương thích | `common-models` | Layout cột 5 ở form. |

## 3. Danh sách ca test (bản nháp)

Quy ước sinh ca test:
- **conflict:** test hành vi Doji so với nền, kết quả đúng chờ chốt theo SRS khi giải conflict; kèm hồi quy các chức năng bị ảnh hưởng.
- **tương thích:** hồi quy các chức năng bị ảnh hưởng với config Doji.
- **mới tắt được:** hai ca, cờ tắt (giữ hành vi hiện tại của Doji) và cờ bật (tính năng mới chạy).
- **mới không tắt được:** ca hồi quy theo ảnh hưởng đã ghi. Mục ghi "không ảnh hưởng" thì chỉ cần smoke.
- **bỏ:** ca xác nhận Doji không còn phụ thuộc phần bị mất.
- Ưu tiên: P1 cho conflict và mục không tắt được có ảnh hưởng thật, P2 cho mục tắt một phần và tương thích, P3 cho phần còn lại.

### 3.1. Hạ tầng, build, env, deploy

| Mã ca | Mục | Loại | Ca test | Ưu tiên |
|---|---|---|---|---|
| C18-001 | BE Core:N50 | Cờ tắt | Hạ tầng module bật theo env, `getEnv`/`ENV_USE_DASH`, Cosmos OIDC: tắt (Module nạp theo env: Redis (`REDIS_URL`), Elasticsearch, MinIO, Azure Blob/File, `JwtModule` thứ hai khi có…). Hành vi giống Doji hiện tại. | P2 |
| C18-002 | BE Core:N50 | Cờ bật | Hạ tầng module bật theo env, `getEnv`/`ENV_USE_DASH`, Cosmos OIDC: bật. Tính năng mới chạy đúng, không ảnh hưởng chức năng khác. Không bắt buộc đổi nếu không đặt env mới; phải rà danh sách env v3.0.1 khi dựng môi trường Doji vì thiếu env làm… | P2 |
| C18-003 | BE RFA:U34 | Hồi quy | Bootstrap `apps/api` / `app.module` với config Doji: Không bật OIDC thì như cũ. Cần kiểm biến môi trường khi triển khai. | P2 |
| C18-004 | FE Core:N06 | Hồi quy | Bootstrap tách mount.tsx, reload khi ChunkLoadError, thứ tự provider: Đổi luồng khởi động; `VITE_BACKEND_API_RFA` và `VITE_BACKEND_API_CORE` bắt buộc (Joi), env Doji chỉ có `VITE_BACKEND_API` sẽ lỗi build. | P1 |
| C18-005 | FE Core:N38 | Cờ tắt | Env/cờ runtime FE mới: tắt (`REQUEST_TIMEOUT` mặc định 300000. `IS_LOGIN_POPUP` và `ENABLE_SOCKET_IO` chỉ khai báo trong config.ts, không…). Hành vi giống Doji hiện tại. | P2 |
| C18-006 | FE Core:N38 | Cờ bật | Env/cờ runtime FE mới: bật. Tính năng mới chạy đúng, không ảnh hưởng chức năng khác. Đổi cấu hình/build: env Doji phải thêm `BACKEND_API_CORE/RFA/DMS/AM/TVTL/TVTLTT`, `URL_PDF_WORKER_FILE`. | P2 |
| C18-007 | FE Core:U35 | Hồi quy conflict | Với config Doji, kiểm App shell build (Vite/package/css): Doji hiện làm "Xuất `default.aspx`, cổng 26017, build theo ~80 thư mục env, `@ngo/core` là workspace.", nền làm "Xuất `rfa.aspx`, `assetsDir:'rfa'`, cổng 26117, Joi env, `copyCore.js`, `@ngo/core` npm 2.4.13, font theo `FONT_FAMILY`.". Kết quả đúng theo SRS sau khi chốt cách xử lý. | P1 |
| C18-008 | FE Core:U35 | Hồi quy chéo | Test lại: Pipeline build/deploy Doji, `REDIRECT_URL`, URL trang đăng nhập, font. | P1 |

### 3.2. Cài đặt hệ thống, AppSetting, ca làm việc, đa ngôn ngữ

| Mã ca | Mục | Loại | Ca test | Ưu tiên |
|---|---|---|---|---|
| C16-001 | BE Core:N28 | Cờ tắt | Phiên bản và mức sử dụng master data: tắt (AppSetting `MASTER_DATA_USAGE_VALIDATION_CONFIG` (khai báo trong consts, đọc ở `master-data-usage.service`).…). Hành vi giống Doji hiện tại. | P2 |
| C16-002 | BE Core:N28 | Cờ bật | Phiên bản và mức sử dụng master data: bật. Tính năng mới chạy đúng, không ảnh hưởng chức năng khác. Đổi luồng nghiệp vụ: sửa hoặc xóa reference-data đang được dùng bị chặn (xem U12). Thêm entity… | P2 |
| C16-003 | BE Core:N45 | Cờ tắt | Lớp cache dữ liệu chủ (`MasterDataCacheService`): tắt (AppSetting `ENABLE_MASTER_DATA_CACHE` mặc định tắt (lỗi đọc cũng coi là tắt). TTL env `MASTER_DATA_CACHE_TTL`…). Hành vi giống Doji hiện tại. | P2 |
| C16-004 | BE Core:N45 | Cờ bật | Lớp cache dữ liệu chủ (`MasterDataCacheService`): bật. Tính năng mới chạy đúng, không ảnh hưởng chức năng khác. Khi tắt không đổi. Khi bật mà không có Redis: nhiều pod có thể trả dữ liệu cũ. | P2 |
| C16-005 | BE Core:N48 | Hồi quy | Healthcheck có cache 5 giây và chống gọi dồn: Không đổi luồng; chỉ khác độ trễ phản ánh sức khỏe tối đa 5 giây. | P1 |
| C16-006 | BE Core:U4 | Hồi quy conflict | Với config Doji, kiểm Kiến trúc API, index, kết nối DB: Doji hiện làm "Một `apps/api` chạy chung core, rfa, dms, am, tvtl; `ensureIndexes:true`.", nền làm "`backend-core` (cổng 28290) chỉ core, `backend-rfa` (cổng 28291, `ensureIndexes:false`) chạy RFA; nhánh OIDC Cosmos khi…". Kết quả đúng theo SRS sau khi chốt cách xử lý. | P1 |
| C16-007 | BE Core:U4 | Hồi quy chéo | Test lại: Cấu hình nginx hoặc gateway chia route core và rfa; pm2 hoặc Dockerfile; mọi API RFA; bất cứ chức năng DMS, AM, TVTL Doji đang dùng. | P1 |
| C16-008 | BE Core:U7 | Hồi quy conflict | Với config Doji, kiểm Cài đặt hệ thống `app-settings`: Doji hiện làm "`value` là chuỗi bắt buộc, quyền `ManageAppSetting`; `getValueByKey*` dùng `paginate`.", nền làm "`value:any` và `dataType` bắt buộc ở validation tạo, sửa; thêm quyền `ECMAdd/Edit/DeleteAppSetting` (OR với quyền cũ);…". Kết quả đúng theo SRS sau khi chốt cách xử lý. | P1 |
| C16-009 | BE Core:U7 | Hồi quy chéo | Test lại: Màn cài đặt hệ thống (tạo, sửa, import Excel `importExcel`), mọi nơi gọi `getValueByKey`, `getValueByKeyAsBoolean` (chuỗi true, yes, 1 vẫn như cũ). | P1 |
| C16-010 | BE Core:U12 | Hồi quy conflict | Với config Doji, kiểm Dữ liệu tham chiếu: Doji hiện làm "`appType` là chuỗi bất kỳ, không `permission[]`, sửa và xóa không kiểm sử dụng.", nền làm "`appType` là enum `ReferenceAppType` (rfa, dms, tms, tvtl, tt-tvtl, tvtl-tt, ecm), thêm `permission[]`,…". Kết quả đúng theo SRS sau khi chốt cách xử lý. | P1 |
| C16-011 | BE Core:U12 | Hồi quy chéo | Test lại: Màn danh mục tham chiếu mọi app; xóa, sửa danh mục đang dùng; import Excel danh mục; cache `reference-data`. | P1 |
| C16-012 | BE Core:U21 | Hồi quy conflict | Với config Doji, kiểm Ca làm việc `WorkShift`: Doji hiện làm "`getDueDate(pnl, hours)`, `getRemindDate(pnl, endDate, days)`, `getEndDate(pnl, startDate, days)` tìm ca theo pnl.", nền làm "`getDueDate(pnl, hours, customStartTime, user, group, department, listTimeRangeUsed)` tìm ca theo user, group,…". Kết quả đúng theo SRS sau khi chốt cách xử lý. | P1 |
| C16-013 | BE Core:U21 | Hồi quy chéo | Test lại: RFA `workflow.service.ts` (tính hạn xử lý), AM `assignment.service.ts` (nhắc việc), job thông báo, API `workshift/get-enddate`, `get-remind-date`. | P1 |
| C16-014 | BE Core:U22 | Hồi quy | API ca làm việc (hợp đồng endpoint) với config Doji: Màn cấu hình ca làm việc; mọi FE gọi tính hạn xử lý, nhắc việc. | P2 |
| C16-015 | BE Core:U28 | Hồi quy | I18n với config Doji: Màn quản lý bản dịch, import i18n, hiển thị ngôn ngữ. | P2 |
| C16-016 | BE Core:U33 | Hồi quy | Khóa `AppSettingKey` mới với config Doji: Rà từng khóa mới theo nhóm: ký số, preview, email queue, cache, websocket (xem bảng 1). | P2 |
| C16-017 | BE Core:U35 | Hồi quy | Index `ActivityLogEntity` với config Doji: Tìm kiếm nhật ký theo `type`, `action` với dữ liệu lớn. | P2 |
| C16-018 | BE Core:R15 | Xác nhận phần bị mất | Client API riêng khách hàng AMV, Namlong, SHB, VIN: Doji không còn phụ thuộc. Mất: Mất 4 client API (nhiều khả năng Doji không dùng, suy luận) và cờ pm2 tương ứng. | P2 |
| C16-019 | BE RFA:N14 | Hồi quy | Kích hoạt / ngừng / xóa vĩnh viễn master data + thùng rác: Đổi luồng nghiệp vụ: xóa master data chuyển từ xóa mềm sang xóa vật lý kèm thùng rác, kèm thêm route. Dữ liệu đã xóa mềm ở Doji vẫn nằm trong DB. Chưa đọc kỹ thân hàm xóa. | P1 |
| C16-020 | FE Core:N40 | Smoke | Logger/SW: sw-cache.js có kiểm tra HEAD: không ảnh hưởng luồng Doji, chỉ cần smoke. | P3 |
| C16-021 | FE Core:U28 | Hồi quy | DatePicker/Language/FocusableLink/PageContainer với config Doji: Chọn ngôn ngữ, header trang, DatePicker. | P2 |
| C16-022 | FE Core:R23 | Xác nhận phần bị mất | WorkShiftService.checkExist: Doji không còn phụ thuộc. Mất: Hàm kiểm tra trùng mã ca và trường `pnl` (schema WorkShift đổi). | P2 |
| C16-023 | FE RFA-A:N42 | Cờ tắt | Nạp ngày phép còn lại, ca làm việc: tắt (`ENABLE_GET_WORKSHIFT_EFORM`, `GET_REMAININGDAYS_USER` (mặc định tắt) ở `05.FormGenerators`.). Hành vi giống Doji hiện tại. | P2 |
| C16-024 | FE RFA-A:N42 | Cờ bật | Nạp ngày phép còn lại, ca làm việc: bật. Tính năng mới chạy đúng, không ảnh hưởng chức năng khác. Không áp dụng; bật thì cần dịch vụ `onLeaveService`, `workshiftService`. | P2 |
| C16-025 | FE RFA-B:U36 | Hồi quy | ReferenceData với config Doji: Trường chọn danh mục ở eForm (`05.FormGenerators` dùng `PermissionFilteredReferenceService`). Cần cột `permission` trong entity reference-data (xem N38). | P2 |
| C16-026 | FE Settings/Admin:U-10 | Hồi quy conflict | Với config Doji, kiểm Ca làm việc: Doji hiện làm "Ca theo `pnl`, kiểm trùng `workshiftService.checkExist`, ngày nghỉ `DayType` day/about-day.", nền làm "Ca theo `department` và `principals`, bỏ `checkExist`, ngày nghỉ chỉ FromDate-ToDate; BE vẫn còn nhánh fallback `pnl`…". Kết quả đúng theo SRS sau khi chốt cách xử lý. | P1 |
| C16-027 | FE Settings/Admin:U-10 | Hồi quy chéo | Test lại: `workshift.service getValidShifts`, tính SLA và giờ làm việc, nghỉ phép. | P1 |
| C16-028 | FE Settings/Admin:U-19 | Hồi quy | Cấu hình hệ thống (App Settings) với config Doji: Mọi nơi đọc `settings.getSetting*`, AppSettingsImportExcelModal. | P2 |
| C16-029 | FE Settings/Admin:R-14 | Xác nhận phần bị mất | Ca làm việc: ngày nghỉ loại "Ngày": Doji không còn phụ thuộc. Mất: Loại ngày nghỉ đơn lẻ trong form cấu hình. | P2 |

### 3.3. Người dùng, tổ chức, nhóm, vai trò, quyền

| Mã ca | Mục | Loại | Ca test | Ưu tiên |
|---|---|---|---|---|
| C15-001 | BE Core:N30 | Cờ tắt | Quản trị cơ cấu tổ chức (API): tắt (Đã xác nhận các route: `active-department`, `deactive-department`, `check-can-deactive-department`,…). Hành vi giống Doji hiện tại. | P2 |
| C15-002 | BE Core:N30 | Cờ bật | Quản trị cơ cấu tổ chức (API): bật. Tính năng mới chạy đúng, không ảnh hưởng chức năng khác. Thêm nhiều route mới (đổi route/API); luồng cũ của Doji (`soft-delete-department`, `import-excel`) vẫn còn… | P2 |
| C15-003 | BE Core:N31 | Hồi quy | Quản trị người dùng (API): Thêm route; entity user có thêm trường (xem U30) và mất `disableSendEmail`, `syncStatus` (xem R7). Doji chưa gọi các route này. | P1 |
| C15-004 | BE Core:N32 | Hồi quy | Ảnh đại diện và số điện thoại người dùng: Thêm route mới, Doji không gọi. | P1 |
| C15-005 | BE Core:N33 | Hồi quy | Quản trị nhóm (API): Thêm route mới; route cũ `getDataGroups` bị đổi tên (xem R5). | P1 |
| C15-006 | BE Core:N35 | Cờ tắt | Principal: truy vấn mới và cache: tắt (Đã xác nhận `principals/find-principal-by-user`, `get-user-in-group`, `get-users-and-groups-in-dpm`,…). Hành vi giống Doji hiện tại. | P2 |
| C15-007 | BE Core:N35 | Cờ bật | Principal: truy vấn mới và cache: bật. Tính năng mới chạy đúng, không ảnh hưởng chức năng khác. Thêm route mới. `principals/findAll` không có `@Permissions` (xem N44). | P2 |
| C15-008 | BE Core:N43 | Hồi quy | Che dữ liệu cá nhân khi tra cứu user (`stripPII`): Đổi luồng nghiệp vụ và giao diện: màn Doji dựa vào số điện thoại, mã nhân viên, nhóm của người khác cho non-admin (danh bạ, chọn người) sẽ mất dữ liệu. Không có cờ tắt. | P1 |
| C15-009 | BE Core:N44 | Hồi quy | Endpoint truy vấn tự do không `@Permissions`: Thêm route đọc tự do (rủi ro bảo mật), không đổi luồng Doji. | P1 |
| C15-010 | BE Core:U9 | Hồi quy conflict | Với config Doji, kiểm Dữ liệu màn Admin user và group: Doji hiện làm "`getDataUsers` quyền `ManageUser`; `groups/getDataGroups` quyền `ManageGroup`, body `filterValues`, `page`, `pageSize`;…", nền làm "`getDataUsers` bỏ `@Permissions`, dùng `assertCanView('/settings/users', [ManageUser])` (quyền dự phòng giữ hành vi…". Kết quả đúng theo SRS sau khi chốt cách xử lý. | P1 |
| C15-011 | BE Core:U9 | Hồi quy chéo | Test lại: Màn danh sách người dùng và nhóm ở RFA, DMS, AM, TVTL (`group-service.ts`, `user-service.ts`); xuất Excel danh sách. | P1 |
| C15-012 | BE Core:U10 | Hồi quy | `departments/get-all-sub-department` với config Doji: Màn sơ đồ tổ chức, chọn phòng ban con; nơi gọi `getAllSubDepartment` (đệ quy lấy user phòng ban, chuyển phòng ban). | P2 |
| C15-013 | BE Core:U11 | Hồi quy conflict | Với config Doji, kiểm Xóa principal: Doji hiện làm "`ManageUser` hoặc `ManageGroup`, xóa cứng (`principalService.delete`).", nền làm "Vẫn `@Permissions` nhưng thêm kiểm `isSystemAdmin`, xóa mềm (`softDelete`) và xóa cache `principals:`.". Kết quả đúng theo SRS sau khi chốt cách xử lý. | P1 |
| C15-014 | BE Core:U11 | Hồi quy chéo | Test lại: Xóa user, nhóm ở màn quản trị; dữ liệu principal đã xóa mềm còn trong truy vấn nếu không lọc `deleted`. | P1 |
| C15-015 | BE Core:U14 | Hồi quy conflict | Với config Doji, kiểm Cây phòng ban và nhóm: Doji hiện làm "`searchDepartmentInChart` giới hạn 20 kết quả bằng `paginate`; có `getAllUserInDepartmentsRecursion` với…", nền làm "`searchDepartmentInChart` dùng `findAll` không giới hạn, thêm tham số `departmentCodesAndPrefix`;…". Kết quả đúng theo SRS sau khi chốt cách xử lý. | P1 |
| C15-016 | BE Core:U14 | Hồi quy chéo | Test lại: `departments/search-department-in-chart`, `getAllUserInDepartmentsRecursion`, `getAllUserInDepartments`; cây cơ cấu tổ chức RFA (chọn user theo phòng ban, kiêm nhiệm). | P1 |
| C15-017 | BE Core:U15 | Hồi quy conflict | Với config Doji, kiểm Import phòng ban và nhóm: Doji hiện làm "Import tạo group phòng ban với `manualCreated:true`; `groups.importNewData` tự tạo nhóm `Eoffice All Users` khi chưa…", nền làm "Import đặt `manualCreated:false`, không còn tự tạo `Eoffice All Users` trong group import (tạo ở luồng thêm user, đồng…". Kết quả đúng theo SRS sau khi chốt cách xử lý. | P1 |
| C15-018 | BE Core:U15 | Hồi quy chéo | Test lại: Import Excel phòng ban và nhóm; màn sửa nhóm, phòng ban sau import; nhóm `Eoffice All Users` có tồn tại cho user mới. | P1 |
| C15-019 | BE Core:U20 | Hồi quy conflict | Với config Doji, kiểm Tách `UserService` thành 3 service: Doji hiện làm "Một `UserService` chứa mọi logic (có tùy biến Doji: `allowManageSignature`, `syncStatus`, `manualCreated`).", nền làm "Tách `UserActionService`, `UserBaseService`, `UserActionToGroupService` (theo bảng); import user viết lại, giữ…". Kết quả đúng theo SRS sau khi chốt cách xử lý. | P1 |
| C15-020 | BE Core:U20 | Hồi quy chéo | Test lại: Thêm, sửa, xóa, import, export user (ticket 91366, 92488 của Doji); gán ký số; mọi nơi inject `UserService`. | P1 |
| C15-021 | BE Core:U24 | Hồi quy conflict | Với config Doji, kiểm Subscriber User, Group, Role, AppSetting: Doji hiện làm "Không xóa cache toàn cục sau khi thay đổi.", nền làm "Subscriber gọi `MasterDataCacheService.resetAll()`: `cacheManager.reset()` và xóa mọi khóa Redis bằng `keys('*')` sau…". Kết quả đúng theo SRS sau khi chốt cách xử lý. | P1 |
| C15-022 | BE Core:U24 | Hồi quy chéo | Test lại: Mọi thao tác ghi user, group, role, app-setting (độ trễ, cache `CurrentUser`); nếu dùng chung Redis với dịch vụ khác. | P1 |
| C15-023 | BE Core:U27 | Hồi quy conflict | Với config Doji, kiểm Người yêu thích `user-favourite`: Doji hiện làm "`userId` tùy chọn theo bảng.", nền làm "Aggregate có `$unwind: '$favUser'` và `$unwind: '$favUser.department'` bắt buộc, người chưa gán phòng ban bị loại (đã…". Kết quả đúng theo SRS sau khi chốt cách xử lý. | P1 |
| C15-024 | BE Core:U27 | Hồi quy chéo | Test lại: Màn danh bạ yêu thích, chọn người nhận nhanh. | P1 |
| C15-025 | BE Core:U34 | Hồi quy | Quyền hệ thống mới với config Doji: Màn phân quyền role: danh sách quyền mới xuất hiện; role Doji cần được cấp quyền mới nếu dùng màn mới. | P2 |
| C15-026 | BE Core:U36 | Hồi quy | Subscriber audit (`EntitySubscriber`) với config Doji: Lịch sử thay đổi role (`audits/*`), audit user, group. | P2 |
| C15-027 | BE Core:R5 | Xác nhận phần bị mất | Lấy dữ liệu nhóm cho màn Admin: Doji không còn phụ thuộc. Mất: Mất route cũ (FE Doji 404) và hình dạng body cũ. | P2 |
| C15-028 | BE Core:R8 | Xác nhận phần bị mất | Sắp xếp người dùng theo `jobLevel` ở people-picker: Doji không còn phụ thuộc. Mất: Kết quả tìm người không còn theo cấp bậc. | P2 |
| C15-029 | BE RFA:U2 | Hồi quy conflict | Với config Doji, kiểm Người quản trị (`groupAdmin`, `AdminRFA`) xử lý hộ: Doji hiện làm "Duyệt/từ chối/trả lại chỉ cho người duyệt thật; Doji không có biến `isAdmin` ở các service workflow.", nền làm "Duyệt/từ chối/trả lại: `isApprover = checkApprover hoặc isAdmin` với `isAdmin` là thuộc `requestType.groupAdmin` hoặc…". Kết quả đúng theo SRS sau khi chốt cách xử lý. | P1 |
| C15-030 | BE RFA:U2 | Hồi quy chéo | Test lại: Nút duyệt/từ chối/trả lại trên chi tiết phiếu (N1 button policy), `workflow-actions` approve/reject/return/cancel, validation yêu cầu `requestId`. Hành vi đổi: admin loại phiếu có thể duyệt hộ, Doji… | P1 |
| C15-031 | FE Core:N18 | Cờ tắt | UserInGroupPicker + useRecentPeoplePicker: tắt (Cache gần đây bật bằng AppSetting `ENABLE_PEOPLEPICKER_RECENT_CACHE` (PeoplePicker.tsx:381), mặc định tắt.…). Hành vi giống Doji hiện tại. | P2 |
| C15-032 | FE Core:N18 | Cờ bật | UserInGroupPicker + useRecentPeoplePicker: bật. Tính năng mới chạy đúng, không ảnh hưởng chức năng khác. Chỉ đổi giao diện nếu truyền prop; AppSetting cảnh báo `COUNT_WARNING_SELECT_ALL_USER_IN_GROUP`. | P2 |
| C15-033 | FE Core:N19 | Hồi quy | NameAvatar (phòng ban): Đổi giao diện nếu bật prop. | P1 |
| C15-034 | FE Core:U11 | Hồi quy | Field People/Department/Hyperlink/Boolean/Tag/Rate/Text với config Doji: Form có field phụ thuộc nhau, nhập text có khoảng trắng đầu cuối. | P2 |
| C15-035 | FE Core:U18 | Hồi quy | DepartmentPicker với config Doji: Field Department, lọc phòng ban. | P2 |
| C15-036 | FE Core:U32 | Hồi quy conflict | Với config Doji, kiểm Các service core (User/Role/Group/Department/Principal/AppSetting/...): Doji hiện làm "Endpoint dạng `/getDataGroups`; `checkExist` ở workshift.", nền làm "Endpoint `/get-data-groups`, thêm `getUserAndGroupInDpm`, `batchUpdateOrdering`, `getAllParentCode`; `isExistLoginName`…". Kết quả đúng theo SRS sau khi chốt cách xử lý. | P1 |
| C15-037 | FE Core:U32 | Hồi quy chéo | Test lại: Màn quản lý user/nhóm/phòng ban/role, tạo user, import Excel. | P1 |
| C15-038 | FE RFA-A:N27 | Hồi quy | Tiêu đề tự viết hoa; tiêu đề mặc định ghép theo phòng ban: Đổi luồng nhập tiêu đề (tiêu đề đổi theo phòng ban). | P1 |
| C15-039 | FE RFA-A:N30 | Cờ tắt | Cờ "Lưu cùng khi gửi", không chờ phân quyền PMS: tắt (`ARRAY_REQUEST_TYPE_SAVE_WITH_SUBMIT` và `NON_AWAIT_BREAK_PMS_REQUEST`; key đã khai báo ở Doji (core) nhưng…). Hành vi giống Doji hiện tại. | P2 |
| C15-040 | FE RFA-A:N30 | Cờ bật | Cờ "Lưu cùng khi gửi", không chờ phân quyền PMS: bật. Tính năng mới chạy đúng, không ảnh hưởng chức năng khác. Không áp dụng. | P2 |
| C15-041 | FE RFA-A:U05 | Hồi quy conflict | Với config Doji, kiểm Hướng dẫn sử dụng trong Header: Doji hiện làm "`GuideModal('UserManual')`; mục trợ giúp mở `HELP_URL`.", nền làm "`DocManual` (Popover, thư mục theo route, tải lên/xóa tài liệu); `HELP_URL` không còn được đọc.". Kết quả đúng theo SRS sau khi chốt cách xử lý. | P1 |
| C15-042 | FE RFA-A:U05 | Hồi quy chéo | Test lại: `Header.tsx`, `DocManual.tsx`; dữ liệu HDSD Doji lưu SharePoint không tự chuyển sang `DocManual`. | P1 |
| C15-043 | FE RFA-B:N25 | Hồi quy | `SysAdminPermissionOverride`: Đổi luồng nghiệp vụ và quyền: admin RFA tự được thêm/xóa bước, đổi/xóa người duyệt trên bước chưa hoàn tất, sửa thông tin phiếu; riêng copy bước bị gỡ. | P1 |
| C15-044 | FE RFA-B:U42 | Hồi quy | `PermissionData.getPermissionMapForUid` với config Doji: Mọi nơi gọi `getPermissionMapForUid` (nút bước, `99.WorkflowStage`, `ActionBar`). | P2 |
| C15-045 | FE RFA-B:R13 | Xác nhận phần bị mất | `UsedByDepartmentAndUserGroup`, `UsersOrGroupsChosenSubmitWF`: Doji không còn phụ thuộc. Mất: Không mất gì. | P2 |
| C15-046 | FE Settings/Admin:N-01 | Cờ tắt | App Admin tách riêng `/admin/*`: tắt (Chỉ vào được khi sysadmin hoặc có quyền `AccessAdminPage` (App.tsx dòng 33-36); không có AppSetting tắt. Mặc…). Hành vi giống Doji hiện tại. | P2 |
| C15-047 | FE Settings/Admin:N-01 | Cờ bật | App Admin tách riêng `/admin/*`: bật. Tính năng mới chạy đúng, không ảnh hưởng chức năng khác. Thêm app triển khai mới (frontend-admin), đổi route (Org/User/Group từ `/rfa/settings/*` sang `/admin/*`),… | P2 |
| C15-048 | FE Settings/Admin:N-03 | Hồi quy | Hướng dẫn sử dụng (Admin): Đổi giao diện trong app Admin; nơi lưu file tài liệu/video chưa đọc. | P1 |
| C15-049 | FE Settings/Admin:N-04 | Cờ tắt | Đổi màu giao diện tại chỗ (Admin): tắt (`ChangeColorTheme` luôn render trong Admin.tsx; màu đọc từ AppSetting `LEFT_NAV_*`, `HEADING_COLOR`,…). Hành vi giống Doji hiện tại. | P2 |
| C15-050 | FE Settings/Admin:N-04 | Cờ bật | Đổi màu giao diện tại chỗ (Admin): bật. Tính năng mới chạy đúng, không ảnh hưởng chức năng khác. Đổi giao diện, chỉ trong app Admin. | P2 |
| C15-051 | FE Settings/Admin:N-08 | Hồi quy | Org: thêm đơn vị cùng cấp/cấp dưới trên UI: Đổi luồng nghiệp vụ (Doji chỉ import Excel), đổi API, thêm trường department (`viceHeadOfDepartment`, `managers`, `documentManagementPrincipal`, `deactive`; Mongo nên chỉ nullable). | P1 |
| C15-052 | FE Settings/Admin:N-09 | Hồi quy | Org: dừng/chuyển hoạt động/xóa vĩnh viễn đơn vị: Đổi luồng nghiệp vụ và API (endpoint mới ở backend-core); tab/bộ lọc "không hoạt động"; thêm trường `deactive`. | P1 |
| C15-053 | FE Settings/Admin:N-10 | Hồi quy | Org: kiêm nhiệm: Đổi luồng nghiệp vụ, đổi API (BE mới). | P1 |
| C15-054 | FE Settings/Admin:N-11 | Cờ tắt | Org: import CBNV hàng loạt vào đơn vị: tắt (Cần AppSetting `INDEX_ROW_NEED_IMPORT_USER`, `IS_CHANGE_EXCEL_TEMP`,…). Hành vi giống Doji hiện tại. | P2 |
| C15-055 | FE Settings/Admin:N-11 | Cờ bật | Org: import CBNV hàng loạt vào đơn vị: bật. Tính năng mới chạy đúng, không ảnh hưởng chức năng khác. Đổi API (`validateImportUserToDepartment`), thêm AppSetting mới. | P2 |
| C15-056 | FE Settings/Admin:N-12 | Hồi quy | Org: điều chuyển CBNV từ đơn vị khác về: Đổi luồng nghiệp vụ, đổi API. | P1 |
| C15-057 | FE Settings/Admin:N-13 | Hồi quy | Org: thêm/gỡ nhóm khỏi đơn vị: Đổi luồng nghiệp vụ, đổi API (BE mới). | P1 |
| C15-058 | FE Settings/Admin:N-14 | Hồi quy | Org: chuyển CBNV sang đơn vị mới khi dừng/xóa: Đổi luồng nghiệp vụ, đổi API. | P1 |
| C15-059 | FE Settings/Admin:N-15 | Hồi quy | Org: chuyển CBNV sang quản lý trực tiếp khác: Đổi luồng nghiệp vụ, đổi API. | P1 |
| C15-060 | FE Settings/Admin:N-17 | Cờ tắt | Org: Phó đơn vị, Quản lý, Người phụ trách VB: tắt (Chỉ trường `documentManagementPrincipal` ẩn được bằng AppSetting `DISABLE_DOCUMENT_MANAGEMENT_PRINCIPAL` (mặc…). Hành vi giống Doji hiện tại. | P2 |
| C15-061 | FE Settings/Admin:N-17 | Cờ bật | Org: Phó đơn vị, Quản lý, Người phụ trách VB: bật. Tính năng mới chạy đúng, không ảnh hưởng chức năng khác. Thêm trường entity department (nullable); đổi giao diện form đơn vị. | P2 |
| C15-062 | FE Settings/Admin:N-19 | Hồi quy | Nhóm: dừng/chuyển hoạt động/xóa vĩnh viễn: Đổi luồng nghiệp vụ, đổi API; nhóm Doji đã xóa mềm hiện ở tab không hoạt động. | P1 |
| C15-063 | FE Settings/Admin:N-26 | Hồi quy | User: dừng/chuyển hoạt động/xóa vĩnh viễn: Đổi luồng nghiệp vụ, đổi API; user Doji đã xóa mềm hiện ở tab "không hoạt động". | P1 |
| C15-064 | FE Settings/Admin:N-28 | Hồi quy | User: xem quyền trong hệ thống (modal): Đổi giao diện, đổi API; không còn chọn role trực tiếp (xem R-10). | P1 |
| C15-065 | FE Settings/Admin:N-30 | Hồi quy | User: thẻ Phòng ban kiêm nhiệm / thông tin phòng ban: Đổi giao diện; cấu trúc dữ liệu kiêm nhiệm cần đối chiếu với `departmentInfo`/`other*` của Doji. | P1 |
| C15-066 | FE Settings/Admin:N-32 | Hồi quy | Role: field "Đơn vị được xem dữ liệu": Thêm quyền mới (4 quyền xem báo cáo, role Doji phải được cấp nếu dùng), đổi giao diện, đổi logic lọc dữ liệu báo cáo ở BE rfa. | P1 |
| C15-067 | FE Settings/Admin:U-01 | Hồi quy conflict | Với config Doji, kiểm Cơ cấu tổ chức - màn chính: Doji hiện làm "Cây và panel tại `/rfa/settings/org-chart`, cổng `ManageOrganizationStructure` (RFA.tsx dòng 203).", nền làm "Viết lại ở `frontend-admin` `/admin/org-chart`, cổng sysadmin hoặc `ManageOrganizationStructure`; RFA.tsx v3.0.1 không còn…". Kết quả đúng theo SRS sau khi chốt cách xử lý. | P1 |
| C15-068 | FE Settings/Admin:U-01 | Hồi quy chéo | Test lại: Menu RFA Sidebar (ADMIN_URLS.ORG_CHART), DepartmentPicker/PeoplePicker, `getAllSubDepartment`, ListingConfig theo pathName. | P1 |
| C15-069 | FE Settings/Admin:U-08 | Hồi quy conflict | Với config Doji, kiểm Mẫu văn bản: Doji hiện làm "`paginate`, `PublishingStatus`, chọn pnl, xóa mềm chỉ khi DRAFT.", nền làm "`getData`, dừng/chuyển hoạt động, xóa vĩnh viễn; chi tiết vẫn gán `status = DRAFT`.". Kết quả đúng theo SRS sau khi chốt cách xử lý. | P1 |
| C15-070 | FE Settings/Admin:U-08 | Hồi quy chéo | Test lại: `RFA_PROPOSAL_TEMPLATES`, tab tài liệu mẫu trong loại yêu cầu, RFADetail chọn mẫu. | P1 |
| C15-071 | FE Settings/Admin:R-01 | Xác nhận phần bị mất | Route Org/User/Group trong RFA: Doji không còn phụ thuộc. Mất: URL cũ không còn; muốn vào `/admin/*` phải triển khai frontend-admin và có sysadmin hoặc `AccessAdminPage` (menu RFA hiện theo `ManageUser/Group` nhưng route main App đòi… | P2 |
| C15-072 | FE Settings/Admin:R-02 | Xác nhận phần bị mất | Thêm nhanh user AD `syncStatus='draft'`: Doji không còn phụ thuộc. Mất: Nút thêm nhanh user AD từ cơ cấu tổ chức; user draft đã tạo không còn được xử lý. | P2 |
| C15-073 | FE Settings/Admin:R-05 | Xác nhận phần bị mất | Kiểm tra phạm vi PnL và field `pnl`: Doji không còn phụ thuộc. Mất: Ô chọn Tổ chức `pnl` và thông báo chặn theo PnL ở thao tác thêm nhóm/user. | P2 |
| C15-074 | FE Settings/Admin:R-07 | Xác nhận phần bị mất | Sắp xếp thứ tự thành viên trong nhóm: Doji không còn phụ thuộc. Mất: Không còn chỉnh thứ tự thành viên nhóm trên UI, trong khi BE vẫn dùng dữ liệu thứ tự đã lưu. | P2 |
| C15-075 | FE Settings/Admin:R-13 | Xác nhận phần bị mất | Ca làm việc: `pnl` và kiểm trùng ca: Doji không còn phụ thuộc. Mất: Không còn thấy/sửa `pnl` của ca cũ trên UI và không còn chặn trùng ca. | P2 |

### 3.4. Đăng nhập và xác thực

| Mã ca | Mục | Loại | Ca test | Ưu tiên |
|---|---|---|---|---|
| C01-001 | BE Core:N1 | Cờ tắt | Đăng nhập 2 lớp Google Authenticator (TOTP): tắt (Cờ env `IS_TWO_FACTOR_AUTHENTICATION` mặc định false điều khiển LoginController trả `temporaryToken` hoặc QR.…). Hành vi giống Doji hiện tại. | P2 |
| C01-002 | BE Core:N1 | Cờ bật | Đăng nhập 2 lớp Google Authenticator (TOTP): bật. Tính năng mới chạy đúng, không ảnh hưởng chức năng khác. Không áp dụng khi giữ mặc định. Nếu bật `JWT_SECRET_KEY` thì trùng `POST /auth/login` giữa AuthController và… | P2 |
| C01-003 | BE Core:N2 | Hồi quy | Ghi log secret 2FA dạng plaintext: Không đổi luồng. Rủi ro bảo mật: secret TOTP và dữ liệu LDAP bị ghi ra log, chỉ phát sinh khi bật nhánh `JWT_SECRET_KEY`. | P1 |
| C01-004 | BE Core:N3 | Cờ tắt | Xác thực thiết bị đăng nhập mobile: tắt (Env `DEVICE_VERIFICATION` mặc định false; chỉ kiểm khi request login có `isMobile`, `deviceId`, `deviceName`.…). Hành vi giống Doji hiện tại. | P2 |
| C01-005 | BE Core:N3 | Cờ bật | Xác thực thiết bị đăng nhập mobile: bật. Tính năng mới chạy đúng, không ảnh hưởng chức năng khác. Nếu bật: đổi luồng đăng nhập mobile (có thể trả `matchDevice:false`) và dùng entity `users-device` (Mongo tự… | P2 |
| C01-006 | BE Core:N4 | Cờ tắt | Phiên đăng nhập đơn (single session): tắt (Env `SINGLE_SESSION_ENABLED` phải bằng đúng chuỗi `YES`, mặc định tắt; TTL env `SESSION_TTL_HOURS` mặc định…). Hành vi giống Doji hiện tại. | P2 |
| C01-007 | BE Core:N4 | Cờ bật | Phiên đăng nhập đơn (single session): bật. Tính năng mới chạy đúng, không ảnh hưởng chức năng khác. Nếu bật: đổi luồng (đăng nhập nơi khác đá phiên cũ, mã lỗi 60000 đến 60002) và FE phải tích hợp kiểm phiên… | P2 |
| C01-008 | BE Core:N5 | Cờ tắt | Đăng nhập LDAP (passport-ldapauth): tắt (Env `LDAP_CONFIG_SERVER_URL`, `_BIND_DN`, `_BIND_CREDENTIALS`, `_SEARCH_BASE`, `_SEARCH_FILTER`.…). Hành vi giống Doji hiện tại. | P2 |
| C01-009 | BE Core:N5 | Cờ bật | Đăng nhập LDAP (passport-ldapauth): bật. Tính năng mới chạy đúng, không ảnh hưởng chức năng khác. Không ảnh hưởng nếu không bật `AuthController`; luôn có thêm một provider thừa. | P2 |
| C01-010 | BE Core:N6 | Cờ tắt | Xác thực Keycloak, JWT nội bộ `JWT_SECRET_KEY`, app ngoài, Power Automate: tắt (Keycloak: env `ENABLE_KEYCLOAK_AUTHENTICATION` mặc định false (kèm `KEYCLOAK_DOMAIN`). JWT nội bộ: nhánh…). Hành vi giống Doji hiện tại. | P2 |
| C01-011 | BE Core:N6 | Cờ bật | Xác thực Keycloak, JWT nội bộ `JWT_SECRET_KEY`, app ngoài, Power Automate: bật. Tính năng mới chạy đúng, không ảnh hưởng chức năng khác. Doji giữ nhánh Graph hoặc `JWT_KEY` thì không đổi nếu không đặt env mới. Thêm entity… | P2 |
| C01-012 | BE Core:N7 | Cờ tắt | Chặn endpoint `@Public` theo cấu hình, TTL token tùy chỉnh: tắt (AppSetting `PROTECTED_PUBLIC_ENDPOINTS` (JSON mảng, không đặt thì rỗng, không chặn; so khớp `path.includes`).…). Hành vi giống Doji hiện tại. | P2 |
| C01-013 | BE Core:N7 | Cờ bật | Chặn endpoint `@Public` theo cấu hình, TTL token tùy chỉnh: bật. Tính năng mới chạy đúng, không ảnh hưởng chức năng khác. Không áp dụng (mặc định tắt). Nếu cấu hình: so khớp `includes` rộng, có thể chặn nhầm route công khai. Đây là… | P2 |
| C01-014 | BE Core:N8 | Cờ tắt | Guard toàn cục kiểm quyền và nhãn Purview cho đính kèm: tắt (`AttachmentPermissionGuard` và `AttachmentPurviewLabelGuard` luôn là `APP_GUARD` nhưng chỉ tác dụng với…). Hành vi giống Doji hiện tại. | P2 |
| C01-015 | BE Core:N8 | Cờ bật | Guard toàn cục kiểm quyền và nhãn Purview cho đính kèm: bật. Tính năng mới chạy đúng, không ảnh hưởng chức năng khác. Hai guard luôn chạy (thêm truy vấn AppSetting mỗi request có decorator). Request multipart tới handler có… | P2 |
| C01-016 | BE Core:N12 | Hồi quy | Upload chunk qua SharePoint session: Thêm route mới; Doji FE cũ không gọi nên không đổi hành vi (đổi route/API ở mức bổ sung). | P1 |
| C01-017 | BE Core:U1 | Hồi quy conflict | Với config Doji, kiểm Đăng nhập `POST /auth/login` và `refresh-token`: Doji hiện làm "Đăng nhập qua SharePoint (pnp), user không có thì trả 401, refresh token 7 ngày, response chỉ có `accessToken` và…", nền làm "User không có trả 404, refresh 14 ngày (`REFRESH_TOKEN_LIFETIME`), response là union (`matchDevice`, `isTemp`,…". Kết quả đúng theo SRS sau khi chốt cách xử lý. | P1 |
| C01-018 | BE Core:U1 | Hồi quy chéo | Test lại: Mọi client gọi `/auth/login` và `/auth/refresh-token` (mobile, add-in Outlook, FE onprem `contexts/onprem.tsx`); FE Doji web không thấy gọi trực tiếp. | P1 |
| C01-019 | BE Core:U2 | Hồi quy conflict | Với config Doji, kiểm `AuthGuard` luồng xác thực: Doji hiện làm "Guard 340 dòng: header Outlook, `JWT_KEY` tự ký, Graph token, có nhánh Guest user, lỗi trả 401, cache `CurrentUser` TTL…", nền làm "Guard 1036 dòng: thêm Teams, Keycloak, `JWT_SECRET_KEY`, AppAuth, Power Automate, `@Job`; bỏ Guest; lỗi hết hạn hoặc…". Kết quả đúng theo SRS sau khi chốt cách xử lý. | P1 |
| C01-020 | BE Core:U2 | Hồi quy chéo | Test lại: Toàn bộ API (guard toàn cục); cơ chế FE xử lý 401 hoặc 406 để làm mới token; đổi role, group có hiệu lực chậm tới 30 phút; `getCurrentUser`, `getPermissions`; đăng nhập khách ngoài tổ chức (Guest). | P1 |
| C01-021 | BE Core:U32 | Hồi quy | `DBController` (mongorestore, public) với config Doji: Sao lưu, khôi phục DB; nếu cấu hình chặn công khai thì kiểm tra không làm hỏng backup tự động. | P2 |
| C01-022 | BE Core:R1 | Xác nhận phần bị mất | Xóa cache `CurrentUser` theo loginName: Doji không còn phụ thuộc. Mất: Mất khả năng xóa cache chủ động; đổi role, group có hiệu lực chậm tới 30 phút; app gọi route này sẽ nhận 404. | P2 |
| C01-023 | BE Core:R2 | Xác nhận phần bị mất | Ghi log add-in công khai: Doji không còn phụ thuộc. Mất: Mất đường ghi log từ add-in chưa đăng nhập; add-in gọi route này sẽ nhận 404. | P2 |
| C01-024 | BE Core:R12 | Xác nhận phần bị mất | Nhánh tra Guest user và 401 rỗng trong `AuthGuard`: Doji không còn phụ thuộc. Mất: Mất khả năng đăng nhập bằng tài khoản khách (Guest) qua token Graph. | P2 |
| C01-025 | BE RFA:N6 | Hồi quy | Xác thực Power Automate cho duyệt/từ chối: Chỉ thêm route, không đổi route cũ nên Doji chạy như cũ. Ai muốn dùng bản có guard phải cấu hình phía Power Automate. | P1 |
| C01-026 | FE Core:N01 | Cờ tắt | Single-session (SessionProvider): tắt (Env `VITE_SINGLE_SESSION_ENABLED=YES`; mặc định tắt (so sánh với "YES"), khi tắt `SessionProvider` đặt Active…). Hành vi giống Doji hiện tại. | P2 |
| C01-027 | FE Core:N01 | Cờ bật | Single-session (SessionProvider): bật. Tính năng mới chạy đúng, không ảnh hưởng chức năng khác. Nếu bật: thêm API/entity user-session phía BE (mã 60000/60001/60002/409), đổi luồng đăng nhập. Nếu để tắt thì… | P2 |
| C01-028 | FE Core:N02 | Cờ tắt | Đăng nhập LDAP/on-prem form + 2FA TOTP: tắt (Env `VITE_ENABLE_LOGIN_LDAP=YES` (mount.tsx:72); mặc định tắt. `login-ldap.tsx` có `setInterval` tự gia hạn…). Hành vi giống Doji hiện tại. | P2 |
| C01-029 | FE Core:N02 | Cờ bật | Đăng nhập LDAP/on-prem form + 2FA TOTP: bật. Tính năng mới chạy đúng, không ảnh hưởng chức năng khác. Chỉ ảnh hưởng nếu bật: đổi luồng đăng nhập, cần endpoint BE `/auth/login`, `/verify-otp`, `/refresh`. Doji… | P2 |
| C01-030 | FE Core:N03 | Cờ tắt | Đăng nhập Keycloak (OIDC): tắt (Env `VITE_ENABLE_LOGIN_KEYCLOAK=YES` cùng `VITE_KEYCLOAK_AUTHORITY/CLIENT_ID/CLIENT_SECRET`; mặc định tắt. Ưu…). Hành vi giống Doji hiện tại. | P2 |
| C01-031 | FE Core:N03 | Cờ bật | Đăng nhập Keycloak (OIDC): bật. Tính năng mới chạy đúng, không ảnh hưởng chức năng khác. Chỉ ảnh hưởng khi bật (đổi luồng đăng nhập, 406 xóa sessionStorage). | P2 |
| C01-032 | FE Core:N04 | Smoke | MSAL Teams SSO: không ảnh hưởng luồng Doji, chỉ cần smoke. | P3 |
| C01-033 | FE Core:N05 | Cờ tắt | Khởi tạo MSAL sớm, cache bộ nhớ/ssoSilent, khôi phục token: tắt (Khởi tạo sớm chạy cố định khi có `GRAPH_APP_ID`+`TENANT` và không LDAP/Keycloak/`GET_TOKEN_URL` (index.tsx).…). Hành vi giống Doji hiện tại. | P2 |
| C01-034 | FE Core:N05 | Cờ bật | Khởi tạo MSAL sớm, cache bộ nhớ/ssoSilent, khôi phục token: bật. Tính năng mới chạy đúng, không ảnh hưởng chức năng khác. Đổi luồng khởi động Doji: gọi `acquireTokenRedirect` trước khi mount nếu chưa có account; mount lỗi thì… | P2 |
| C01-035 | FE Core:N31 | Smoke | Utils mới (token-resolver, safe-decode-uri, convert-list-screen-name,…: không ảnh hưởng luồng Doji, chỉ cần smoke. | P3 |
| C01-036 | FE Core:U29 | Hồi quy | AccessDenied với config Doji: Trang từ chối truy cập, đăng xuất MSAL. | P2 |
| C01-037 | FE Core:R01 | Xác nhận phần bị mất | Tự động đăng xuất khi không hoạt động (RFA shell): Doji không còn phụ thuộc. Mất: Tự thoát khi idle ở shell RFA: AppSetting bật nhưng không có tác dụng. | P2 |
| C01-038 | FE Core:R02 | Xác nhận phần bị mất | Outlook Office Add-in trong shell: Doji không còn phụ thuộc. Mất: Giao diện add-in Outlook và build add-in. | P2 |
| C01-039 | FE Core:R24 | Xác nhận phần bị mất | Phụ thuộc @bryntum (AM) ở root: Doji không còn phụ thuộc. Mất: Thư viện Gantt/Taskboard cho AM. | P2 |
| C01-040 | FE Settings/Admin:N-05 | Cờ tắt | Header Admin (Thiết lập, Home, đăng xuất, logo): tắt (Nút theo quyền; URL/logo/màu từ AppSetting `HOME_URL`, `SIGN_OUT_URL`, `ADMIN_SET_LOGO_SVG`,…). Hành vi giống Doji hiện tại. | P2 |
| C01-041 | FE Settings/Admin:N-05 | Cờ bật | Header Admin (Thiết lập, Home, đăng xuất, logo): bật. Tính năng mới chạy đúng, không ảnh hưởng chức năng khác. Đổi giao diện; Doji chưa có `HOME_URL`, `ADMIN_SET_LOGO_SVG` nên cần cấu hình. | P2 |
| C01-042 | FE Settings/Admin:N-25 | Cờ tắt | User: cấp lại mật khẩu non-AD: tắt (Nút nằm trong khối `enableManageUserOutAd` (cùng cờ `ENABLE_MANAGE_USER_NOT_IN_AD`); gọi `op=ResetPassword`.). Hành vi giống Doji hiện tại. | P2 |
| C01-043 | FE Settings/Admin:N-25 | Cờ bật | User: cấp lại mật khẩu non-AD: bật. Tính năng mới chạy đúng, không ảnh hưởng chức năng khác. Không áp dụng nếu để tắt. | P2 |
| C01-044 | FE Settings/Admin:R-08 | Xác nhận phần bị mất | Nút Xác thực tên nhóm SharePoint: Doji không còn phụ thuộc. Mất: Nút xác thực thủ công. | P2 |

### 3.5. Đính kèm, tệp và lưu trữ

| Mã ca | Mục | Loại | Ca test | Ưu tiên |
|---|---|---|---|---|
| C02-001 | BE Core:N9 | Cờ tắt | Lưu trữ đính kèm MinIO: tắt (`MinioModule` chỉ nạp khi có env `MINIO_SERVERS` hoặc `MINIO_SINGLE`. `AttachmentMinIOController`…). Hành vi giống Doji hiện tại. | P2 |
| C02-002 | BE Core:N9 | Cờ bật | Lưu trữ đính kèm MinIO: bật. Tính năng mới chạy đúng, không ảnh hưởng chức năng khác. Doji dùng SharePoint nên không bị đụng. Thêm nhiều route mới và entity `minio-server-mappings` (đổi… | P2 |
| C02-003 | BE Core:N10 | Cờ tắt | Lưu trữ Azure Blob: tắt (`AzureBlobStorageModule` chỉ nạp khi có env `AZURE_STORAGE_CONNECTION_STRING_DEFAULT` hoặc…). Hành vi giống Doji hiện tại. | P2 |
| C02-004 | BE Core:N10 | Cờ bật | Lưu trữ Azure Blob: bật. Tính năng mới chạy đúng, không ảnh hưởng chức năng khác. Không ảnh hưởng nếu không cấu hình; chỉ thêm route mới. | P2 |
| C02-005 | BE Core:N11 | Cờ tắt | Lưu trữ Azure File Share: tắt (`AzureFileStorageModule` nạp theo nhóm env `AZURE_FILE_STORAGE_*`; khóa AppSetting…). Hành vi giống Doji hiện tại. | P2 |
| C02-006 | BE Core:N11 | Cờ bật | Lưu trữ Azure File Share: bật. Tính năng mới chạy đúng, không ảnh hưởng chức năng khác. Không ảnh hưởng nếu không cấu hình; chỉ thêm route mới. | P2 |
| C02-007 | BE Core:N13 | Hồi quy | WOPI / OnlyOffice xem sửa Office: Thêm route công khai mới và rủi ro bảo mật do secret mặc định cứng. Không đổi luồng Doji. | P1 |
| C02-008 | BE Core:N14 | Cờ tắt | Xem PDF tối ưu và watermark QR: tắt (`stream-pdf` luôn mount, quyền qua `URL_CHECK_PERMISSION_ATTACHMENT[appName]` (trống thì cho phép).…). Hành vi giống Doji hiện tại. | P2 |
| C02-009 | BE Core:N14 | Cờ bật | Xem PDF tối ưu và watermark QR: bật. Tính năng mới chạy đúng, không ảnh hưởng chức năng khác. Thêm route `stream-pdf` và cache PDF; không đổi luồng Doji khi không bật cờ. | P2 |
| C02-010 | BE Core:N15 | Cờ tắt | Tải trực tiếp từ storage: tắt (AppSetting `DIRECT_DOWNLOAD_URL`; không đặt thì `getDirectDownloadUrl` trả null (tắt). Hạn dùng AppSetting…). Hành vi giống Doji hiện tại. | P2 |
| C02-011 | BE Core:N15 | Cờ bật | Tải trực tiếp từ storage: bật. Tính năng mới chạy đúng, không ảnh hưởng chức năng khác. Không áp dụng khi không đặt. | P2 |
| C02-012 | BE Core:N16 | Hồi quy | Dịch vụ `file` hợp nhất và phiên bản file: Thêm route và entity (Mongo tự tạo), Doji không gọi. | P1 |
| C02-013 | BE Core:N17 | Cờ tắt | Giới hạn song song upload và dọn file tạm: tắt (Env `UPLOAD_PART_CONCURRENCY` mặc định 16 (`upload-part-limits.ts`), `temp-file-sweeper`, `semaphore` luôn…). Hành vi giống Doji hiện tại. | P2 |
| C02-014 | BE Core:N17 | Cờ bật | Giới hạn song song upload và dọn file tạm: bật. Tính năng mới chạy đúng, không ảnh hưởng chức năng khác. Không đổi luồng; chỉ giới hạn tài nguyên upload-part (route mới). | P2 |
| C02-015 | BE Core:N18 | Cờ tắt | Log và kiểm tra toàn vẹn file upload ECM: tắt (AppSetting `ENABLE_ECM_UPLOAD_FILE_LOG` và `ECM_UPLOAD_FILE_LOG_CONFIG`; khi không đọc được thì…). Hành vi giống Doji hiện tại. | P2 |
| C02-016 | BE Core:N18 | Cờ bật | Log và kiểm tra toàn vẹn file upload ECM: bật. Tính năng mới chạy đúng, không ảnh hưởng chức năng khác. Không áp dụng khi tắt. | P2 |
| C02-017 | BE Core:N40 | Hồi quy | Đồng bộ Azure AD sang User: Không chạy được tự động nếu không có nơi gọi. Thêm cột `azureObjectId` và index unique (Mongo `ensureIndexes:true` tự tạo khi khởi động). | P1 |
| C02-018 | BE Core:U19 | Hồi quy conflict | Với config Doji, kiểm Đính kèm: đổi tên, upload, watermark: Doji hiện làm "`attachments/rename` chỉ cần `fileServerRelativeUrl`, `newName`, `siteServerRelativeUrl`.", nền làm "`rename` bắt buộc thêm `uuid` (zod); `remove` gọi ES; thêm `uploadChunk`, `uploadPreviewImage` kiểm…". Kết quả đúng theo SRS sau khi chốt cách xử lý. | P1 |
| C02-019 | BE Core:U19 | Hồi quy chéo | Test lại: Đổi tên file đính kèm ở mọi app; xóa file; upload; xem trước có watermark. | P1 |
| C02-020 | BE Core:R4 | Xác nhận phần bị mất | Tài liệu HDSD qua SharePoint: Doji không còn phụ thuộc. Mất: Mất hai route cũ (FE Doji 404); mất lưu trữ HDSD trên SharePoint (đổi nơi lưu). | P2 |
| C02-021 | BE RFA:N12 | Cờ tắt | Tự duyệt hủy + đồng bộ DTR + định dạng tên file: tắt (Cờ theo từng loại phiếu: `autoApproveRequestToCancel`, `folderSyncDTR`, `fileFormatMainDocument/Attachment`,…). Hành vi giống Doji hiện tại. | P2 |
| C02-022 | BE RFA:N12 | Cờ bật | Tự duyệt hủy + đồng bộ DTR + định dạng tên file: bật. Tính năng mới chạy đúng, không ảnh hưởng chức năng khác. Không áp dụng. Thêm field RequestType và `RequestEntity.urlDTR` (optional). | P2 |
| C02-023 | BE RFA:N23 | Cờ tắt | Cấu hình xuất file (`export-settings`): tắt (Controller `export-settings` có; chỉ tác động khi loại phiếu có cấu hình xuất;…). Hành vi giống Doji hiện tại. | P2 |
| C02-024 | BE RFA:N23 | Cờ bật | Cấu hình xuất file (`export-settings`): bật. Tính năng mới chạy đúng, không ảnh hưởng chức năng khác. Thêm entity/route; không ảnh hưởng nếu không cấu hình. | P2 |
| C02-025 | BE RFA:N32 | Cờ tắt | Tự đính kèm file xuất eForm khi duyệt / xóa khi trả: tắt (Cờ `autoAddFileExportEformWhenApproval` theo bước; `handleAutoAddFile` gọi khi duyệt.). Hành vi giống Doji hiện tại. | P2 |
| C02-026 | BE RFA:N32 | Cờ bật | Tự đính kèm file xuất eForm khi duyệt / xóa khi trả: bật. Tính năng mới chạy đúng, không ảnh hưởng chức năng khác. Không áp dụng. | P2 |
| C02-027 | BE RFA:U19 | Hồi quy | Phân quyền SharePoint cho thư mục phiếu với config Doji: Chỉ mở rộng quyền thư mục. Test tạo phiếu, break permission, chia sẻ, upload bình luận. Chưa đọc hết. | P2 |
| C02-028 | BE RFA:U31 | Hồi quy | Entity `RequestEntity`, `RequestType`, `WorkflowTask`, `Attachment`,… với config Doji: Chỉ thêm field optional; MikroORM Mongo không cần migrate. Riêng `idsRelatedItems` bị bỏ (xem R3). Test tạo/sửa loại phiếu, phiếu, task. | P2 |
| C02-029 | BE RFA:R2 | Xác nhận phần bị mất | `shareOutside` + `requestTaskAttachments` trong payload các hành động workflow: Doji không còn phụ thuộc. Mất: `requestTaskAttachments` khi gửi qua payload hành động sẽ bị bỏ/từ chối; hàm `runAfterWfAction`, `runExtrasAfterWfAction`, `updateReferrersAndNotify` không còn (không tìm thấy… | P2 |
| C02-030 | FE Core:N14 | Hồi quy | ImageUploadCropper: Đổi giao diện upload ảnh ở màn đó. | P1 |
| C02-031 | FE Core:N21 | Cờ tắt | Đính kèm đa kho lưu trữ (BackendServiceType): tắt (AppSetting `TYPE_UPLOAD` dạng object theo `appName` chọn kho (9 loại, gồm `BackendSharepointSession` mới).…). Hành vi giống Doji hiện tại. | P2 |
| C02-032 | FE Core:N21 | Cờ bật | Đính kèm đa kho lưu trữ (BackendServiceType): bật. Tính năng mới chạy đúng, không ảnh hưởng chức năng khác. Đổi luồng/API đính kèm: Doji phải đặt `TYPE_UPLOAD` (và `TYPE_PREVIEW`) cho từng `appName`, nếu không file… | P2 |
| C02-033 | FE Core:N22 | Cờ tắt | Upload lớn: UploadScheduler, chunk, UploadWithAttribute: tắt (AppSetting `UPLOAD_CONCURRENCY` (mặc định 3), `SIZE_CHUNK_UPLOAD`, `SPEED_UPLOAD_CONFIG` (mặc định 1.4),…). Hành vi giống Doji hiện tại. | P2 |
| C02-034 | FE Core:N22 | Cờ bật | Upload lớn: UploadScheduler, chunk, UploadWithAttribute: bật. Tính năng mới chạy đúng, không ảnh hưởng chức năng khác. Đổi luồng upload; cần endpoint upload-session BE. | P2 |
| C02-035 | FE Core:N23 | Cờ tắt | OnlyOffice preview, PreviewUnavailable, ViewDocument, ExportSettingModal: tắt (Preview chọn engine theo AppSetting `TYPE_PREVIEW`; OnlyOffice dùng `SUPPORTED_ONLYOFFICE_EXTENSIONS`,…). Hành vi giống Doji hiện tại. | P2 |
| C02-036 | FE Core:N23 | Cờ bật | OnlyOffice preview, PreviewUnavailable, ViewDocument, ExportSettingModal: bật. Tính năng mới chạy đúng, không ảnh hưởng chức năng khác. Thêm route và đổi giao diện preview; cần cấu hình OnlyOffice nếu dùng. | P2 |
| C02-037 | FE Core:N24 | Hồi quy | fileService (qua BE) + spImageService/useSpImageUrl: Đổi route/API: thay truy cập SharePoint trực tiếp bằng API `core/file`, `core/sp-image`; BE phải có các route này. | P1 |
| C02-038 | FE Core:U12 | Hồi quy | Field Attachment (eForm) với config Doji: Đính kèm trong eForm, xuất PDF kèm lịch sử. | P2 |
| C02-039 | FE Core:U13 | Hồi quy conflict | Với config Doji, kiểm Attachment component và manager: Doji hiện làm "Prop `useBackendService` (boolean) chọn kho; 14 file RFA, 64 file module khác dùng.", nền làm "`appName` bắt buộc, kho theo `TYPE_UPLOAD`/`TYPE_PREVIEW`, thêm `scheduler`, `uploadLog`, watermark; manager viết lại.". Kết quả đúng theo SRS sau khi chốt cách xử lý. | P1 |
| C02-040 | FE Core:U13 | Hồi quy chéo | Test lại: `AttachmentCard`, `MainDocCard`, `DigitalSignModal`, `WorkflowStageDetailTask`, comment Input/Item, field Attachment eForm, GuideModal. | P1 |
| C02-041 | FE Core:U14 | Hồi quy | Preview/PreviewToolbar/PdfViewer với config Doji: Xem trước PDF/Office, `ViewDocument`, tải file. | P2 |
| C02-042 | FE Core:U27 | Hồi quy conflict | Với config Doji, kiểm TinyMCE: Doji hiện làm "Toolbar tùy chỉnh trên mobile (`!isMobile` hoặc `toolbar` có phần tử), scss wrap.", nền làm "`toolbar: tools.length > 0 && !isMobile` (TinyMCE.tsx:329): mobile mất toolbar dù truyền `toolbar`; thêm `maxSize`,…". Kết quả đúng theo SRS sau khi chốt cách xử lý. | P1 |
| C02-043 | FE Core:U27 | Hồi quy chéo | Test lại: Soạn thảo trên mobile, field RichText eForm, dán bảng. | P1 |
| C02-044 | FE Core:U34 | Hồi quy | sp-download với config Doji: Tải nhiều tệp đính kèm. | P2 |
| C02-045 | FE Core:U37 | Hồi quy | Icon/style của picker, table, attachment, related-item với config Doji: Chỉ giao diện. | P2 |
| C02-046 | FE Core:R05 | Xác nhận phần bị mất | Thư mục env theo khách hàng: Doji không còn phụ thuộc. Mất: Cấu hình build/chạy của Doji; phải tạo lại env theo schema mới. | P2 |
| C02-047 | FE Core:R07 | Xác nhận phần bị mất | Chặn trước và cảnh báo preview file không hỗ trợ: Doji không còn phụ thuộc. Mất: Cảnh báo trước khi mở file đuôi không hỗ trợ. | P2 |
| C02-048 | FE Core:R12 | Xác nhận phần bị mất | TinyMCE toolbar tùy chỉnh trên mobile: Doji không còn phụ thuộc. Mất: Toolbar trên mobile và scss wrap. | P2 |
| C02-049 | FE Core:R19 | Xác nhận phần bị mất | GuideModal lưu tệp qua @pnp/sp: Doji không còn phụ thuộc. Mất: Đường dẫn tài liệu hướng dẫn cũ trên SharePoint. | P2 |
| C02-050 | FE RFA-A:N07 | Hồi quy | Tạo tài liệu chính từ mẫu (hộp thoại tên tệp): Đổi giao diện luồng tạo tài liệu từ mẫu (Doji chỉ tick dropdown). Không cần quyền mới. | P1 |
| C02-051 | FE RFA-A:N43 | Cờ tắt | In PDF, chân trang, xuất theo mẫu: tắt (`RFA_ENABLE_PRINT_PDF`, `ENABLE_EXPORT_WITH_FOOTER` (mặc định false) ở `06.MainDocCard`.). Hành vi giống Doji hiện tại. | P2 |
| C02-052 | FE RFA-A:N43 | Cờ bật | In PDF, chân trang, xuất theo mẫu: bật. Tính năng mới chạy đúng, không ảnh hưởng chức năng khác. Không áp dụng. | P2 |
| C02-053 | FE RFA-A:N44 | Cờ tắt | Định dạng file đính kèm theo loại phiếu: tắt (Ưu tiên `selectedType.fileFormatAttachment` (trường trên loại phiếu), không có thì dùng…). Hành vi giống Doji hiện tại. | P2 |
| C02-054 | FE RFA-A:N44 | Cờ bật | Định dạng file đính kèm theo loại phiếu: bật. Tính năng mới chạy đúng, không ảnh hưởng chức năng khác. Thêm trường trên entity loại phiếu (cần migrate nếu muốn dùng); nếu để trống thì hành vi như Doji. | P2 |
| C02-055 | FE RFA-A:U06 | Hồi quy conflict | Với config Doji, kiểm Đính kèm: cờ tải PDF: Doji hiện làm "`downloadPdfWithWflHistoryEnable` và `downloadPdfWithWatermarkEnabled` bật theo trạng thái phiếu (khác Nháp, không…", nền làm "Mã cứng `false` ở `AttachmentCard` (dòng 293-294); `DigitalSigningCard` vẫn theo cấu hình.". Kết quả đúng theo SRS sau khi chốt cách xử lý. | P1 |
| C02-056 | FE RFA-A:U06 | Hồi quy chéo | Test lại: Tab Đính kèm trong chi tiết phiếu; `AttachmentCard.tsx`; nghiệp vụ tải PDF kèm dấu mờ/lịch sử cho đính kèm. | P1 |
| C02-057 | FE RFA-A:U07 | Hồi quy conflict | Với config Doji, kiểm Tab Đính kèm: tải xuống: Doji hiện làm "Tải qua SharePoint (`download(url, sp, files)`).", nền làm "Tải qua `fileService.downloadFile(AppName.RFA, ...)`; upload gắn `appName`.". Kết quả đúng theo SRS sau khi chốt cách xử lý. | P1 |
| C02-058 | FE RFA-A:U07 | Hồi quy chéo | Test lại: `RFAAtmTab.tsx`; upload/tải ở `AttachmentCard`; mọi file đã lưu SharePoint của Doji; cần BE file service v3.0.1. | P1 |
| C02-059 | FE RFA-B:N22 | Cờ tắt | Reset quy trình theo trường; tự thêm file xuất eForm: tắt (Cờ theo bước `resetWfWithFields`, `autoAddFileExportEformWhenApproval`; `convertEformFilesToPdf` Doji đã có…). Hành vi giống Doji hiện tại. | P2 |
| C02-060 | FE RFA-B:N22 | Cờ bật | Reset quy trình theo trường; tự thêm file xuất eForm: bật. Tính năng mới chạy đúng, không ảnh hưởng chức năng khác. Không bật thì không ảnh hưởng. | P2 |
| C02-061 | FE RFA-B:U33 | Hồi quy | Xem trước tệp (FilePreview) với config Doji: Xem file PDF ở chi tiết phiếu, `attachment-sp-service`, `FilePreview`. | P2 |
| C02-062 | FE RFA-B:R16 | Xác nhận phần bị mất | Banner SharePoint `bannerDashboard.png`, `Box`/`PieChart` (dashboard cũ): Doji không còn phụ thuộc. Mất: Cờ cũ `OLD_DASHBOARD_RFA` không còn tác dụng, phải đặt `DASHBOARD_RFA_VERSION=v1`. | P2 |
| C02-063 | FE RFA-B:R21 | Xác nhận phần bị mất | Thư mục `10.ParagraphEllipsis`: Doji không còn phụ thuộc. Mất: Đường dẫn import cũ không còn. | P2 |
| C02-064 | FE Settings/Admin:N-23 | Cờ tắt | User: field mới và upload avatar: tắt (Các field (`avatar`, `cellPhone`, `workPhone`, `dob`, `gender`, `joinDate`, `secretaries`) đã có sẵn trong…). Hành vi giống Doji hiện tại. | P2 |
| C02-065 | FE Settings/Admin:N-23 | Cờ bật | User: field mới và upload avatar: bật. Tính năng mới chạy đúng, không ảnh hưởng chức năng khác. Đổi giao diện; thêm AppSetting upload avatar (Doji chưa có). | P2 |
| C02-066 | FE Settings/Admin:N-24 | Cờ tắt | User Contact/Account không thuộc AD (non-AD, SOAP SharePoint): tắt (AppSetting `ENABLE_MANAGE_USER_NOT_IN_AD` (mặc định false thì ẩn khối); gọi cứng…). Hành vi giống Doji hiện tại. | P2 |
| C02-067 | FE Settings/Admin:N-24 | Cờ bật | User Contact/Account không thuộc AD (non-AD, SOAP SharePoint): bật. Tính năng mới chạy đúng, không ảnh hưởng chức năng khác. Không áp dụng nếu để tắt; khi bật cần dịch vụ SharePoint MembershipManager (Doji chỉ dùng ở module tvtl-tt). | P2 |
| C02-068 | FE Settings/Admin:N-39 | Cờ tắt | Loại yêu cầu: trường mới (định dạng file, mã hóa tờ trình, giới hạn tiêu đề,…: tắt (Mỗi trường là boolean/mảng nullable trên từng loại yêu cầu, mặc định rỗng thì không áp dụng.…). Hành vi giống Doji hiện tại. | P2 |
| C02-069 | FE Settings/Admin:N-39 | Cờ bật | Loại yêu cầu: trường mới (định dạng file, mã hóa tờ trình, giới hạn tiêu đề,…: bật. Tính năng mới chạy đúng, không ảnh hưởng chức năng khác. Không áp dụng nếu để rỗng; có ảnh hưởng RFADetail (MainDocCard, TitleAndTopbar, ActionBar). | P2 |
| C02-070 | FE Settings/Admin:N-40 | Cờ tắt | Loại yêu cầu: groupAdmin, userGroupRequester, chia sẻ, folderSyncDTR: tắt (Cấu hình theo từng loại, rỗng thì không dùng; `groupAdmin` cũng nằm ở nhóm yêu cầu và được…). Hành vi giống Doji hiện tại. | P2 |
| C02-071 | FE Settings/Admin:N-40 | Cờ bật | Loại yêu cầu: groupAdmin, userGroupRequester, chia sẻ, folderSyncDTR: bật. Tính năng mới chạy đúng, không ảnh hưởng chức năng khác. Thêm trường entity; thêm tích hợp DTR nếu bật. | P2 |
| C02-072 | FE Settings/Admin:R-11 | Xác nhận phần bị mất | Trạng thái xuất bản (Đang soạn/Xuất bản/Lưu trữ): Doji không còn phụ thuộc. Mất: Luồng xuất bản và lọc trạng thái; loại yêu cầu CLOSED không còn bị lọc khỏi dropdown tạo tờ trình. | P2 |

### 3.6. Ký số và chữ ký

| Mã ca | Mục | Loại | Ca test | Ưu tiên |
|---|---|---|---|---|
| C03-001 | BE Core:N36 | Cờ tắt | Ký số 3 nhà cung cấp (CMC, VNPay, nội bộ): tắt (Đã xác nhận `digi-sign/sign/:type` (enum `TypeSign`: cmc, vnpay, internal) và…). Hành vi giống Doji hiện tại. | P2 |
| C03-002 | BE Core:N36 | Cờ bật | Ký số 3 nhà cung cấp (CMC, VNPay, nội bộ): bật. Tính năng mới chạy đúng, không ảnh hưởng chức năng khác. Không tắt được tuyến `sign/:type`; thay `digi-sign/sign` của Doji (xem R6). Entity ký số có thêm trường (xem… | P2 |
| C03-003 | BE Core:N38 | Hồi quy | Thông báo mobile (OneSignal) và giới hạn: Thêm entity và tích hợp mobile, Doji không dùng. | P1 |
| C03-004 | BE Core:U6 | Hồi quy conflict | Với config Doji, kiểm Nhật ký hoạt động `activity-logs`: Doji hiện làm "`log-mobile` yêu cầu đăng nhập, `paginate` không giới hạn thêm, có `log-add-in` public.", nền làm "`log-mobile` thêm `@Public`; `paginate` non-admin bị ép lọc theo quyền (`checkQueryAccess`), ẩn log Dự án nếu không có…". Kết quả đúng theo SRS sau khi chốt cách xử lý. | P1 |
| C03-005 | BE Core:U6 | Hồi quy chéo | Test lại: Màn lịch sử hoạt động ở RFA, DMS, AM (gọi `activity-logs/paginate`), `log-mobile` từ mobile, add-in Office ghi log. | P1 |
| C03-006 | BE Core:U16 | Hồi quy conflict | Với config Doji, kiểm Ký số: tài khoản và ảnh chữ ký: Doji hiện làm "`removeSignature` không yêu cầu quyền (fix 9b9bd633fc cho user tự xóa chữ ký); chữ ký lưu qua cơ chế cũ.", nền làm "`removeSignature` yêu cầu `ManageUser`; ảnh chữ ký qua `fileService`; `updateSignAccount` nhận mảng và…". Kết quả đúng theo SRS sau khi chốt cách xử lý. | P1 |
| C03-007 | BE Core:U16 | Hồi quy chéo | Test lại: Màn quản lý chữ ký số cá nhân, quản trị tài khoản ký số, `digi-sign-accounts/*`, luồng ký ở RFA. | P1 |
| C03-008 | BE Core:U31 | Hồi quy conflict | Với config Doji, kiểm Chữ ký queue ký số và exchange: Doji hiện làm "`DIGI_SIGN_EXCHANGE` mặc định `digisign`; `/digi-sign/sign` luôn bỏ qua nếu không có exchange.", nền làm "Mặc định chuỗi rỗng; `DigiSignService.create` ném lỗi "Missing RabbitMQ exchange configuration for digital signing" nếu…". Kết quả đúng theo SRS sau khi chốt cách xử lý. | P1 |
| C03-009 | BE Core:U31 | Hồi quy chéo | Test lại: Luồng ký số RFA (`can-sign-document`, `enqueue/:id`), worker ký số (RabbitMQ), `digi-sign/paginate`. | P1 |
| C03-010 | BE Core:R6 | Xác nhận phần bị mất | Ký số một bước: Doji không còn phụ thuộc. Mất: Mất route cũ (FE Doji 404); phải gửi thêm `type`. | P2 |
| C03-011 | BE RFA:N9 | Cờ tắt | Vị trí ký trên PDF / thư mục `pdfFiles`: tắt (`ENABLE_SIGN_EXPORT` (getValueByKeyAsBoolean, không cấu hình = false) điều khiển đính PDF ký khi tạo DMS;…). Hành vi giống Doji hiện tại. | P2 |
| C03-012 | BE RFA:N9 | Cờ bật | Vị trí ký trên PDF / thư mục `pdfFiles`: bật. Tính năng mới chạy đúng, không ảnh hưởng chức năng khác. Thêm route, thêm field `AttachmentEntity.pos`. Doji đã có khái niệm `pdfFiles` (validation và quyền thư mục),… | P2 |
| C03-013 | BE RFA:N20 | Cờ tắt | Ký số VNPay: tắt (AppSetting `BASE_URL_VNPAY_FOR_DIGITAL_SIGNATURE`, `URL_VNPAY_FOR_DIGITAL_SIGNATURE_AUTH_LOGIN`,…). Hành vi giống Doji hiện tại. | P2 |
| C03-014 | BE RFA:N20 | Cờ bật | Ký số VNPay: bật. Tính năng mới chạy đúng, không ảnh hưởng chức năng khác. Thêm route không kiểm quyền; Doji cần cấu hình AppSetting nếu muốn dùng. | P2 |
| C03-015 | BE RFA:N39 | Cờ tắt | Pod ký số `create-cert.job`: tắt (Biến môi trường `IS_DIGISIGN_JOB=YES` thì pod chỉ chạy `CreateCert` (cron `cronJobsCreateCert`, mặc định nửa…). Hành vi giống Doji hiện tại. | P2 |
| C03-016 | BE RFA:N39 | Cờ bật | Pod ký số `create-cert.job`: bật. Tính năng mới chạy đúng, không ảnh hưởng chức năng khác. Thêm job/tích hợp: nếu Doji cần ký số CMC/VNPay thì phải triển khai thêm một pod job riêng với… | P2 |
| C03-017 | BE RFA:U30 | Hồi quy | Job ký số (`digi-sign.service`) với config Doji: Chỉ mở rộng loại ký; cần test ký số nội bộ hiện có của Doji, `digi-sign` ở core, `check-status-digital-sign`. | P2 |
| C03-018 | BE RFA:R10 | Xác nhận phần bị mất | In ảnh chữ ký theo tên bước `EXPORT_EFORM_MERGE_FIELD_CONFIG`: Doji không còn phụ thuộc. Mất: Không xác định được; bảng nêu v35 in chữ ký theo tên bước, v4 theo UUID bước, nhưng không có bằng chứng trong code hai cây hiện tại. | P2 |
| C03-019 | FE Core:N20 | Hồi quy | Ký số: UpdatePositionDocumentSign + PickSignatureModal: Đổi luồng nghiệp vụ ký số (đặt nhiều vị trí, đổi giữa luồng) và đổi API `digiSignAccountService` (xem U33); cần thêm AppSetting `SIGNATURE_INFO_IMG_GROUP` cho Doji. | P1 |
| C03-020 | FE Core:U15 | Hồi quy conflict | Với config Doji, kiểm DocumentSign phụ: PageNav, SignPicker, PositionEditor: Doji hiện làm "`DocumentSign` Konva dùng chung.", nền làm "`PageNav` thêm `allowScale` (mặc định ẩn zoom, PageNav.tsx:63), `SignPicker` bắt buộc `typeSignDigital`.". Kết quả đúng theo SRS sau khi chốt cách xử lý. | P1 |
| C03-021 | FE Core:U15 | Hồi quy chéo | Test lại: Modal ký số RFA (`DigitalSignModal`), chọn chữ ký. | P1 |
| C03-022 | FE Core:U33 | Hồi quy conflict | Với config Doji, kiểm DigiSignAccountService/DigiSignService: Doji hiện làm "`getSignAccount(userId)`, `updateSignAccount(accountId, entity)`, `validSigns()` không tham số.", nền làm "`getSignAccount(userId, type)`, `updateSignAccount(DigiSignAccountEntity[])`, `validSigns(type, userIds)` trả…". Kết quả đúng theo SRS sau khi chốt cách xử lý. | P1 |
| C03-023 | FE Core:U33 | Hồi quy chéo | Test lại: `SignPicker`, `DigitalSignModal`, `DigiSignStatusModal`, cấu hình tài khoản ký. | P1 |
| C03-024 | FE Core:R14 | Xác nhận phần bị mất | DocumentSign (Konva) cũ: Doji không còn phụ thuộc. Mất: Component ký 1 vị trí và API cũ; `DigitalSignModal` Doji phải viết lại. | P2 |
| C03-025 | FE Core:R18 | Xác nhận phần bị mất | UserService.getDocsManual và chữ ký cũ getDataUsers: Doji không còn phụ thuộc. Mất: API cũ trên `userService`; code Doji gọi chữ ký cũ phải sửa. | P2 |
| C03-026 | FE RFA-A:N01 | Cờ tắt | Thiết lập vị trí ký số, nút "Thiết lập vị trí ký": tắt (Không có AppSetting riêng. Nút hiện khi quy trình có bước ký số (`listStepsSign`) và phiếu Nháp/Hủy/Trả về;…). Hành vi giống Doji hiện tại. | P2 |
| C03-027 | FE RFA-A:N01 | Cờ bật | Thiết lập vị trí ký số, nút "Thiết lập vị trí ký": bật. Tính năng mới chạy đúng, không ảnh hưởng chức năng khác. Đổi giao diện và luồng ký số (thay `DigitalSignModal`); thêm cờ `allowRepositionSignature` vào cấu hình bước… | P2 |
| C03-028 | FE RFA-A:N02 | Cờ tắt | Ký số VNPay: màn chờ đếm ngược: tắt (Chỉ chạy khi bước có `typeSignDigital=VNPAY`. `VNPAY_SIGN_COUNTDOWN` chỉnh số giây; mặc định 180 khi không…). Hành vi giống Doji hiện tại. | P2 |
| C03-029 | FE RFA-A:N02 | Cờ bật | Ký số VNPay: màn chờ đếm ngược: bật. Tính năng mới chạy đúng, không ảnh hưởng chức năng khác. Thêm tích hợp VNPay (`requestSignVnpayService`) cần BE và tài khoản; Doji không dùng bước VNPay thì không… | P2 |
| C03-030 | FE RFA-A:N03 | Cờ tắt | Chọn loại tài khoản ký theo bước (CMC/VNPay/Nội bộ): tắt (Thuộc tính bước `typeSignDigital`; mặc định INTERNAL (`digiSignService.sign(..., TypeSign.INTERNAL)`). Không…). Hành vi giống Doji hiện tại. | P2 |
| C03-031 | FE RFA-A:N03 | Cờ bật | Chọn loại tài khoản ký theo bước (CMC/VNPay/Nội bộ): bật. Tính năng mới chạy đúng, không ảnh hưởng chức năng khác. Thêm trường `typeSignDigital` vào cấu hình bước (schema workflow step), đổi luồng ký sang modal mới; chữ ký… | P2 |
| C03-032 | FE RFA-A:N17 | Hồi quy | Sao chép đường dẫn và "Số, ký hiệu": Đổi giao diện danh sách (thêm icon copy). | P1 |
| C03-033 | FE RFA-A:U02 | Hồi quy conflict | Với config Doji, kiểm Ký số nhúng (nút "Ký số"): Doji hiện làm "`embeddedSignBtn` mở `DigitalSignModal`.", nền làm "`EmbeddedSignBtn` mở `UpdatePositionDigitalSignModal` chế độ embedded.". Kết quả đúng theo SRS sau khi chốt cách xử lý. | P1 |
| C03-034 | FE RFA-A:U02 | Hồi quy chéo | Test lại: Bước `embeddedDigitalSignature` trong quy trình; `digiSignService.canSign/sign`; phiếu có bước ký số đang chạy. | P1 |
| C03-035 | FE RFA-A:U03 | Hồi quy | Ký nhanh (`QuickSign`) với config Doji: Màn ký số trong `UpdatePositionDigitalSignModal` (gọi QuickSign). | P2 |
| C03-036 | FE RFA-A:U04 | Hồi quy conflict | Với config Doji, kiểm Thẻ tài liệu ký số: Doji hiện làm "Lấy tài liệu từ eForm đã nạp, có `PreviewDocument`.", nền làm "Gọi `eFormService.paginate`, tải PDF kèm lịch sử/dấu mờ theo `RFA_DOWN_LOAD_PDF_FILE_STATUS`, không còn dùng…". Kết quả đúng theo SRS sau khi chốt cách xử lý. | P1 |
| C03-037 | FE RFA-A:U04 | Hồi quy chéo | Test lại: `DigitalSigningCard.tsx`, `convertPdf` ở `06.MainDocCard`, tải file ký. Key `RFA_DOWN_LOAD_PDF_FILE_STATUS` Doji chưa có. | P1 |
| C03-038 | FE RFA-A:R06 | Xác nhận phần bị mất | Ký số nhúng `DigitalSignModal` (desktop và mobile): Doji không còn phụ thuộc. Mất: Ký số nhúng một bước trên mobile; chọn chức vụ ở modal cũ. | P2 |
| C03-039 | FE RFA-A:R14 | Xác nhận phần bị mất | Gộp phân quyền vào lời gọi duyệt ở `StampModal`: Doji không còn phụ thuộc. Mất: Việc break permission trong một lời gọi; nếu BE v3.0.1 hoặc chuỗi lỗi không khớp thì phân quyền sau duyệt lệch. | P2 |
| C03-040 | FE RFA-B:N18 | Cờ tắt | Tự duyệt khi người duyệt là người trình, ẩn popup đã duyệt, ẩn bước duyệt, thư…: tắt (Cờ theo bước `autoApproveWhenApproverIsRequester`, `hiddenPopupApproved`, `hideApproverStep`,…). Hành vi giống Doji hiện tại. | P2 |
| C03-041 | FE RFA-B:N18 | Cờ bật | Tự duyệt khi người duyệt là người trình, ẩn popup đã duyệt, ẩn bước duyệt, thư…: bật. Tính năng mới chạy đúng, không ảnh hưởng chức năng khác. Không bật thì không ảnh hưởng. | P2 |
| C03-042 | FE RFA-B:N20 | Cờ tắt | Ký số theo bước (CMC/VNPay/Nội bộ): tắt (AppSetting `ENABLE_MANAGE_DIGITAL` (mặc định tắt, Doji đã có), `ENABLE_VNPAY_ACCOUNT`,…). Hành vi giống Doji hiện tại. | P2 |
| C03-043 | FE RFA-B:N20 | Cờ bật | Ký số theo bước (CMC/VNPay/Nội bộ): bật. Tính năng mới chạy đúng, không ảnh hưởng chức năng khác. Không bật thì không hiện. Nếu bật: cần BE tài khoản ký số và dữ liệu `DigiSignAccount`. | P2 |
| C03-044 | FE RFA-B:N39 | Hồi quy | Service FE mới (ký số VNPay, ảnh ký số, nghỉ phép, cấu hình xuất file, lịch sử…: Phụ thuộc API BE mới (thêm API); không ảnh hưởng nếu BE không gọi. | P1 |
| C03-045 | FE RFA-B:U08 | Hồi quy | Đóng dấu, Danh mục, Thời gian xử lý, RFA/RFC Control Sheet, Pháp chế với config Doji: Các màn `08.stamp`, `12.category`, `14.rfa-time`, `10/11.*control-sheet`, `09.legal`. | P2 |
| C03-046 | FE RFA-B:U20 | Hồi quy conflict | Với config Doji, kiểm Chữ ký cá nhân: Doji hiện làm "`userData.signatures`, nút Tạo chữ ký mới, Xóa từng chữ ký, upload qua SharePoint (`data/UserSignatures`).", nền làm "Gom theo `DigiSignAccountEntity`, cập nhật ảnh theo tài khoản ký số (`digiSignAccountImageService`), upload…". Kết quả đúng theo SRS sau khi chốt cách xử lý. | P1 |
| C03-047 | FE RFA-B:U20 | Hồi quy chéo | Test lại: `01.SignatureListModal`, `03.CreateSignatureModal`, xuất PDF có chữ ký (`request-service` `HISTORY_SIGN_REGISTRATION_FORM`), ký số, `signatureAccountService`. | P1 |
| C03-048 | FE RFA-B:U48 | Hồi quy | Thay `antd message` bằng `useMessage()` với config Doji: Mọi thông báo thành công/lỗi, các màn Doji tự viết giữ `message` antd cũ thì khác kiểu hiển thị. | P2 |
| C03-049 | FE RFA-B:R06 | Xác nhận phần bị mất | Nút Tạo chữ ký mới, Xóa chữ ký, kiểm tra `HISTORY_SIGN_REGISTRATION_FORM`: Doji không còn phụ thuộc. Mất: Thao tác tạo/xóa chữ ký theo `userData.signatures` và logic giới hạn theo kiêm nhiệm. | P2 |
| C03-050 | FE RFA-B:R15 | Xác nhận phần bị mất | Tùy biến in chữ ký theo tên bước (`EXPORT_EFORM_MERGE_FIELD_CONFIG`): Doji không còn phụ thuộc. Mất:  | P2 |
| C03-051 | FE RFA-B:R18 | Xác nhận phần bị mất | Tạo xe/phòng từ ảnh qua SharePoint (`@pnp/sp`, `ensureFolder`,…: Doji không còn phụ thuộc. Mất: Ảnh mới không còn lưu vào thư viện SharePoint `data/*`, ảnh cũ ở SharePoint cần kiểm tra cách hiển thị. | P2 |
| C03-052 | FE Settings/Admin:N-29 | Cờ tắt | User: ký số 3 nhà cung cấp: tắt (Cờ `MANAGE_SIGNATURE`, `ENABLE_INTERNAL_ACCOUNT`, `ENABLE_VNPAY_ACCOUNT`,…). Hành vi giống Doji hiện tại. | P2 |
| C03-053 | FE Settings/Admin:N-29 | Cờ bật | User: ký số 3 nhà cung cấp: bật. Tính năng mới chạy đúng, không ảnh hưởng chức năng khác. Không áp dụng nếu để tắt; nhưng Doji đang dùng CMC nên phải bật `MANAGE_SIGNATURE` (xem R-09). VNPay/Internal… | P2 |
| C03-054 | FE Settings/Admin:N-48 | Hồi quy | E-Form: tab Design, Preview, PreviewCode: Đổi giao diện. | P1 |
| C03-055 | FE Settings/Admin:R-09 | Xác nhận phần bị mất | Tài khoản ký số CMC trong form user: Doji không còn phụ thuộc. Mất: Modal nhập username/mật khẩu/vai trò/unitSign; nếu không bật `MANAGE_SIGNATURE` thì mất giao diện quản lý CMC. | P2 |

### 3.7. Thông báo, email và realtime

| Mã ca | Mục | Loại | Ca test | Ưu tiên |
|---|---|---|---|---|
| C06-001 | BE Core:N21 | Cờ tắt | Realtime socket, presence, WebSocket module: tắt (`WebSocketModule.forRoot('/api/websocket')` luôn đăng ký ở `module.ts`. Chọn phương thức bằng AppSetting…). Hành vi giống Doji hiện tại. | P2 |
| C06-002 | BE Core:N21 | Cờ bật | Realtime socket, presence, WebSocket module: bật. Tính năng mới chạy đúng, không ảnh hưởng chức năng khác. Thêm route `/realtime-socket`, `/presence/*` và endpoint WebSocket (đổi route/API). Thay cho socket.io-client… | P2 |
| C06-003 | BE Core:N37 | Cờ tắt | Thông báo bảng tối ưu và endpoint đồng bộ: tắt (AppSetting `NOTIFICATION_USE_OPTIMIZED_TABLE` (mặc định false, cache 5 phút) chọn bảng…). Hành vi giống Doji hiện tại. | P2 |
| C06-004 | BE Core:N37 | Cờ bật | Thông báo bảng tối ưu và endpoint đồng bộ: bật. Tính năng mới chạy đúng, không ảnh hưởng chức năng khác. Không tắt được ba route; thêm entity `notification-user-state` và rủi ro bảo mật. Flag tắt thì luồng thông… | P2 |
| C06-005 | BE Core:N39 | Cờ tắt | Gửi mail qua hàng đợi và log mail: tắt (AppSetting `EMAIL_QUEUE_ENABLED` mặc định false (và cần `EMAIL_QUEUE_NAME`), chỉ dùng queue khi không có…). Hành vi giống Doji hiện tại. | P2 |
| C06-006 | BE Core:N39 | Cờ bật | Gửi mail qua hàng đợi và log mail: bật. Tính năng mới chạy đúng, không ảnh hưởng chức năng khác. Khi tắt không đổi; nhưng đường gửi mail đã đổi cho mọi trường hợp (xem U17). | P2 |
| C06-007 | BE Core:U17 | Hồi quy conflict | Với config Doji, kiểm Gửi mail (`EmailService`): Doji hiện làm "Gửi một lần, lỗi chỉ ghi log và vẫn đẩy push notification, không chia lô.", nền làm "Chia lô 100 người nhận, chờ 100 giây giữa các lô, lọc `EMAIL_WHITELIST`, tên người gửi `MAIL_SENT_NAME_CONFIG`, ném lỗi…". Kết quả đúng theo SRS sau khi chốt cách xử lý. | P1 |
| C06-008 | BE Core:U17 | Hồi quy chéo | Test lại: Mọi chức năng gửi mail (workflow RFA, nhắc việc, QR 2FA); gửi mail nhiều người nhận; thông báo push. | P1 |
| C06-009 | BE Core:U18 | Hồi quy conflict | Với config Doji, kiểm Thông báo `getNotifiesByUser`: Doji hiện làm "Không giới hạn số bản ghi, lọc theo `DAYS_ACTIVE_GET_NOTIFICATION`.", nền làm "Giới hạn tối đa 100 bản ghi, thêm `dualWriteToOptimized` (chỉ ghi khi bật `NOTIFICATION_USE_OPTIMIZED_TABLE`), bản có…". Kết quả đúng theo SRS sau khi chốt cách xử lý. | P1 |
| C06-010 | BE Core:U18 | Hồi quy chéo | Test lại: Chuông thông báo, `notifications/get-notifies-by-user`, đánh dấu đã đọc, thông báo từng app RFA, DMS, AM. | P1 |
| C06-011 | BE Core:R7 | Xác nhận phần bị mất | Trường người dùng `disableSendEmail`, `syncStatus`: Doji không còn phụ thuộc. Mất: Mất cờ tắt nhận mail của user (FE vẫn gửi nhưng BE không lưu) và mất `syncStatus='active'` của user thêm nhanh; dữ liệu cũ nằm trong DB nhưng không còn được đọc. | P2 |
| C06-012 | BE Core:R9 | Xác nhận phần bị mất | Thứ tự người nhận mail theo `jobLevel` số: Doji không còn phụ thuộc. Mất: Mất sắp xếp số theo cấp bậc và dữ liệu `user.pnl` trong danh sách người nhận. | P2 |
| C06-013 | BE Core:R13 | Xác nhận phần bị mất | Gọi socket.io-client từ BE: Doji không còn phụ thuộc. Mất: Mất luồng đẩy thông báo qua socket.io của Doji; phải cấu hình `WEBSOCKET_METHOD` để có realtime. | P2 |
| C06-014 | BE RFA:U11 | Hồi quy conflict | Với config Doji, kiểm Thông báo (`NotificationService`): Doji hiện làm "Tiêu đề lấy `NotifActionDisplay[notifAction]`; cờ cập nhật dùng `!notif.seen`; dùng socket.io-client.", nền làm "Tiêu đề lấy `options.title`; thiếu template thì gán `NO_ACTION` vẫn tạo thông báo; cờ cập nhật `!hideNotif`; có…". Kết quả đúng theo SRS sau khi chốt cách xử lý. | P1 |
| C06-015 | BE RFA:U11 | Hồi quy chéo | Test lại: Test chuông thông báo, đánh dấu đã xem/ẩn (`seen`/`hideNotif`), tiêu đề thông báo trên FE, mọi nơi gọi `notificationService` sau hành động workflow. | P1 |
| C06-016 | BE RFA:U27 | Hồi quy conflict | Với config Doji, kiểm Job `overdue-mail`: Doji hiện làm "Cron T2-T6 7h và T2-T6 16h; dùng `UPCOMING_DUE_JOB_SEND_MAIL_BEFORE_DAYS` và…", nền làm "Đổi sang giờ: `..._BEFORE_HOURS` (mail 1 mỗi giờ, mail 2 hằng ngày 7h), chỉ gửi khi hôm nay có `WorkShift`; tách hai…". Kết quả đúng theo SRS sau khi chốt cách xử lý. | P1 |
| C06-017 | BE RFA:U27 | Hồi quy chéo | Test lại: Khóa cấu hình đổi từ DAYS sang HOURS: giá trị Doji đang đặt sẽ không còn tác dụng (rơi về mặc định 1). Lịch gửi mail đổi. Test thông báo đến hạn/quá hạn (Doji vừa làm UC04 và bug 118984 trên job… | P1 |
| C06-018 | BE RFA:U28 | Hồi quy | Job `notificationNeedToHandleMail` với config Doji: Giờ gửi mail đổi từ 15h sang 7h; phụ thuộc bảng `WorkShift` có dữ liệu. Test mail nhắc việc cần xử lý. | P2 |
| C06-019 | BE RFA:R6 | Xác nhận phần bị mất | Đẩy thông báo realtime bằng socket.io-client: Doji không còn phụ thuộc. Mất: Thiếu `socketIoExchange` (RabbitMQ env) thì không có realtime; AppSetting `ENABLE_WEB_SOCKET` không còn tác dụng. | P2 |
| C06-020 | FE Core:N07 | Smoke | Presence (trạng thái online): không ảnh hưởng luồng Doji, chỉ cần smoke. | P3 |
| C06-021 | FE Core:N17 | Hồi quy | Bộ modal chuẩn Confirm/Def/FX/Notification: Đổi giao diện modal ở các màn RFA nền mới; không đụng modal antd tùy biến của Doji. | P1 |
| C06-022 | FE Core:U02 | Hồi quy conflict | Với config Doji, kiểm Realtime thông báo: Doji hiện làm "Socket.IO tới `BACKEND_API/websocket` khi AppSetting `ENABLE_WEB_SOCKET`, `onMessage` đặt `reloadNoti` ở…", nền làm "`useRealtimeSocket` bật bởi AppSetting `ENABLED_REALTIME_SOCKET`, lấy `core/realtime-socket/connection` (Web PubSub…". Kết quả đúng theo SRS sau khi chốt cách xử lý. | P1 |
| C06-023 | FE Core:U02 | Hồi quy chéo | Test lại: Chuông thông báo (`notification-data-context`), RFA `Sidebar.tsx` (reload list), `RFAList.tsx`, `PreparedDataProvider`. | P1 |
| C06-024 | FE Core:U03 | Hồi quy | Notification FE với config Doji: `NotificationCard`, `notification-data-context` (core và rfa), badge chuông. | P2 |
| C06-025 | FE Core:U04 | Hồi quy conflict | Với config Doji, kiểm NotificationLimitsModal: Doji hiện làm "Có checkbox `disableSendEmail` (#90732), field lưu vào user.", nền làm "Không còn checkbox và field; BE v3.0.1 không có `disableSendEmail` (grep rỗng ở backend-core/entity/rfa).". Kết quả đúng theo SRS sau khi chốt cách xử lý. | P1 |
| C06-026 | FE Core:U04 | Hồi quy chéo | Test lại: Màn cấu hình giới hạn thông báo, gửi email thông báo theo user, `UserEntity`. | P1 |
| C06-027 | FE Core:R09 | Xác nhận phần bị mất | Tắt email thông báo của user + trạng thái đồng bộ: Doji không còn phụ thuộc. Mất: Tùy chọn user tắt email thông báo và dữ liệu đã lưu. | P2 |
| C06-028 | FE Core:R17 | Xác nhận phần bị mất | Realtime cũ qua socket.io trong HeaderProvider: Doji không còn phụ thuộc. Mất: Khóa cấu hình cũ và cơ chế `reloadNoti`. | P2 |
| C06-029 | FE RFA-A:N23 | Cờ tắt | Mở tab "Trao đổi" khi bấm thông báo: tắt (`NOTIFY_EXCHANGE_TAB_MENTION_ONLY` (mặc định false): false thì HAS_TAGGED hoặc NO_ACTION đều mở tab Trao đổi;…). Hành vi giống Doji hiện tại. | P2 |
| C06-030 | FE RFA-A:N23 | Cờ bật | Mở tab "Trao đổi" khi bấm thông báo: bật. Tính năng mới chạy đúng, không ảnh hưởng chức năng khác. Đổi luồng thao tác khi bấm thông báo (mở thẳng tab Trao đổi). | P2 |
| C06-031 | FE RFA-A:U25 | Hồi quy | Header: chuông thông báo, menu người dùng với config Doji: `Header.tsx`; `useNotificationData` (core); mở phiếu từ thông báo (N23). | P2 |
| C06-032 | FE Settings/Admin:U-25 | Hồi quy | Thông báo thao tác màn cài đặt với config Doji: Các màn cài đặt RFA dùng message. | P2 |

### 3.8. Loại yêu cầu, e-form, biểu mẫu, danh mục

| Mã ca | Mục | Loại | Ca test | Ưu tiên |
|---|---|---|---|---|
| C14-001 | BE RFA:N11 | Cờ tắt | Ẩn loại phiếu theo phòng ban / người / nhóm: tắt (Field `RequestType.disableWith`, `disableWithDepartments` rỗng thì không lọc; tham số `rqTypeQuery` của…). Hành vi giống Doji hiện tại. | P2 |
| C14-002 | BE RFA:N11 | Cờ bật | Ẩn loại phiếu theo phòng ban / người / nhóm: bật. Tính năng mới chạy đúng, không ảnh hưởng chức năng khác. Không áp dụng. Cần migrate nếu muốn dùng (thêm field, tự động có khi lưu). | P2 |
| C14-003 | BE RFA:U23 | Hồi quy conflict | Với config Doji, kiểm Loại phiếu: lấy danh sách: Doji hiện làm "`getData` có lọc `listPnls`/`pnl` (Doji dòng 104).", nền làm "`getActiveRequestTypes` thêm `rqTypeQuery`, loại theo `disableWith*`; `getData` bỏ `listPnls`/`pnl`, thêm tab `deleted`.". Kết quả đúng theo SRS sau khi chốt cách xử lý. | P1 |
| C14-004 | BE RFA:U23 | Hồi quy chéo | Test lại: Doji lọc loại phiếu theo `pnl` của người dùng sẽ không còn. Test màn chọn loại phiếu, quản lý loại phiếu, tạo phiếu. | P1 |
| C14-005 | FE Core:N26 | Hồi quy | EformFunctionService: Chưa nối nên chưa ảnh hưởng. | P1 |
| C14-006 | FE Core:U05 | Hồi quy conflict | Với config Doji, kiểm FormGenerator: Doji hiện làm "Không có `appName`; props cũ.", nền làm "`appName` bắt buộc (FormGenerator.tsx:91), thêm `eformId`, `printPdf`, `enableSignExport`, `isExportApproved`,…". Kết quả đúng theo SRS sau khi chốt cách xử lý. | P1 |
| C14-007 | FE Core:U05 | Hồi quy chéo | Test lại: Mọi màn eForm RFA Doji (tạo/chi tiết phiếu), in/xuất PDF, validate khi submit. | P1 |
| C14-008 | FE Core:U06 | Hồi quy | FormField/UniversalField với config Doji: Form có field ẩn/hiện điều kiện, i18n placeholder. | P2 |
| C14-009 | FE Core:U07 | Hồi quy conflict | Với config Doji, kiểm NumberField/CalculatorField: Doji hiện làm "`formatDecimalNumber` cố định `.` nghìn `,` thập phân bất kể locale; parser nhận cả `,`/`.`; Calculator format theo…", nền làm "Format bằng `numeral` theo locale hiện hành (vi/en-gb), parser `numeral(v).value()`; nhánh `precision` format theo…". Kết quả đúng theo SRS sau khi chốt cách xử lý. | P1 |
| C14-010 | FE Core:U07 | Hồi quy chéo | Test lại: Mọi field Number/Calculator trong eForm, tổng cột bảng JSON, báo cáo số tiền (`formatVND`). | P1 |
| C14-011 | FE RFA-A:N45 | Cờ tắt | Form tạo mới `RFA_CREATE`, tham số URL: tắt (Query `REQUEST_TYPE`, `ACTIVE_TAB`; `POPULATE_FIELD_RFA` đã có ở core Doji. Chỉ dùng khi URL có tham số.). Hành vi giống Doji hiện tại. | P2 |
| C14-012 | FE RFA-A:N45 | Cờ bật | Form tạo mới `RFA_CREATE`, tham số URL: bật. Tính năng mới chạy đúng, không ảnh hưởng chức năng khác. Thêm route `RFA_CREATE` (đổi route nhưng không thay route cũ). | P2 |
| C14-013 | FE RFA-A:U16 | Hồi quy | Form động (`FormGenerators`) với config Doji: `05.FormGenerators.tsx`, nơi gọi `validateMainForm` (lưu, gửi ở `00.RFADetail`, ActionBar). | P2 |
| C14-014 | FE RFA-B:N33 | Cờ tắt | Danh mục Văn phòng phẩm (VPP): tắt (Route `/rfa/rfas/danh-muc-vpp` đăng ký luôn (RFA.tsx:322), không có quyền nào trong code; mục menu do…). Hành vi giống Doji hiện tại. | P2 |
| C14-015 | FE RFA-B:N33 | Cờ bật | Danh mục Văn phòng phẩm (VPP): bật. Tính năng mới chạy đúng, không ảnh hưởng chức năng khác. Doji không có thư mục `19.StationaryList`; thêm màn mới và dùng ReferenceData, cần dữ liệu danh mục VPP và… | P2 |
| C14-016 | FE RFA-B:N42 | Hồi quy | CRUD kích hoạt/ngừng/xóa cho danh mục: Phụ thuộc API BE; đổi hành vi nút xóa/ngừng ở màn quản trị danh mục (suy luận). | P1 |
| C14-017 | FE RFA-B:U06 | Hồi quy conflict | Với config Doji, kiểm Loại phiếu và Phát sinh: Doji hiện làm "Excel FE.", nền làm "Xuất server `exportRequestTypeReport`, `exportArisingReport` kèm map trạng thái i18n.". Kết quả đúng theo SRS sau khi chốt cách xử lý. | P1 |
| C14-018 | FE RFA-B:U06 | Hồi quy chéo | Test lại: `ArisingTypeReport`, `RFAAraisingReport`, i18n trạng thái. | P1 |
| C14-019 | FE RFA-B:U45 | Hồi quy | `request-type` model với config Doji: Màn cấu hình loại yêu cầu, tạo phiếu. Cần cột mới ở BE (ngoài vùng FE). | P2 |
| C14-020 | FE Settings/Admin:N-07 | Cờ tắt | Ẩn field form User theo `USER_HIDDEN_FIELDS`: tắt (AppSetting `USER_HIDDEN_FIELDS` (mảng JSON hoặc chuỗi JSON internalName). Mặc định rỗng thì không ẩn gì. Dùng…). Hành vi giống Doji hiện tại. | P2 |
| C14-021 | FE Settings/Admin:N-07 | Cờ bật | Ẩn field form User theo `USER_HIDDEN_FIELDS`: bật. Tính năng mới chạy đúng, không ảnh hưởng chức năng khác. Không áp dụng. | P2 |
| C14-022 | FE Settings/Admin:N-36 | Hồi quy | Loại yêu cầu: chi tiết 5 tab: Đổi giao diện. | P1 |
| C14-023 | FE Settings/Admin:N-37 | Hồi quy | Loại yêu cầu: dừng/chuyển hoạt động/xóa vĩnh viễn: Đổi luồng nghiệp vụ, đổi API; loại yêu cầu Doji đã xóa mềm hiện thành "dừng hoạt động". | P1 |
| C14-024 | FE Settings/Admin:N-42 | Hồi quy | Loại yêu cầu: cấu hình trường gộp từ tài liệu mẫu: Đổi giao diện; cần BE rfa tích hợp tài liệu mẫu. | P1 |
| C14-025 | FE Settings/Admin:N-45 | Hồi quy | E-Form con: checkbox Kiểu chính, Ẩn: Đổi giao diện. | P1 |
| C14-026 | FE Settings/Admin:N-47 | Hồi quy | E-Form: dừng/chuyển hoạt động/xóa vĩnh viễn: Đổi luồng nghiệp vụ, đổi API. | P1 |
| C14-027 | FE Settings/Admin:N-49 | Hồi quy | E-Form: nhân bản: Đổi giao diện. | P1 |
| C14-028 | FE Settings/Admin:N-50 | Cờ tắt | E-Form field: làm tròn, numeralTemplate, departmentCodeInclude: tắt (Thuộc tính tùy chọn trên từng field, không đặt thì không áp dụng. `departmentCodeInclude` xử lý trong…). Hành vi giống Doji hiện tại. | P2 |
| C14-029 | FE Settings/Admin:N-50 | Cờ bật | E-Form field: làm tròn, numeralTemplate, departmentCodeInclude: bật. Tính năng mới chạy đúng, không ảnh hưởng chức năng khác. Cần frontend-core v3.0.1 để form tờ trình render đúng. | P2 |
| C14-030 | FE Settings/Admin:N-51 | Cờ tắt | E-Form field ngày: chặn trước/sau, DATETIMEORIGIN: tắt (`daysBeforeBlock`, `daysAfterBlock` tùy chọn trên từng field; kiểu `DATETIMEORIGIN` mới (Doji không có).). Hành vi giống Doji hiện tại. | P2 |
| C14-031 | FE Settings/Admin:N-51 | Cờ bật | E-Form field ngày: chặn trước/sau, DATETIMEORIGIN: bật. Tính năng mới chạy đúng, không ảnh hưởng chức năng khác. Cần frontend-core và backend-core-lib v3.0.1 cho form-generator; không dùng thì không ảnh hưởng. | P2 |
| C14-032 | FE Settings/Admin:N-52 | Hồi quy | E-Form: kiểm tên trường tĩnh trùng, bắt buộc phân vùng: Đổi luồng lưu e-form (chặn lưu khi trùng). | P1 |
| C14-033 | FE Settings/Admin:U-02 | Hồi quy conflict | Với config Doji, kiểm Org - form thông tin đơn vị: Doji hiện làm "Chỉ cập nhật qua `update-key-fields-of-department`, quyền `ManageDepartmentInformation`.", nền làm "Tạo và sửa qua `add/update-department-detail`, quyền `ManageOrganizationStructure`, mã tự sinh.". Kết quả đúng theo SRS sau khi chốt cách xử lý. | P1 |
| C14-034 | FE Settings/Admin:U-02 | Hồi quy chéo | Test lại: Chọn trưởng đơn vị/người phụ trách trong workflow (headOfDepartment), cây phòng ban. | P1 |
| C14-035 | FE Settings/Admin:U-13 | Hồi quy conflict | Với config Doji, kiểm Loại yêu cầu - danh sách/lọc/sắp xếp: Doji hiện làm "Lọc "Trạng thái xuất bản" và Tổ chức; RFADetail loại bỏ loại yêu cầu `CLOSED` khỏi dropdown tạo tờ trình.", nền làm "Lọc "Tình trạng hoạt động" và từ khóa, bỏ pnl; v3.0.1 không còn lọc `CLOSED` khi tạo.". Kết quả đúng theo SRS sau khi chốt cách xử lý. | P1 |
| C14-036 | FE Settings/Admin:U-13 | Hồi quy chéo | Test lại: RFADetail dropdown loại yêu cầu, `ReoderRequestTypeListModal`, xuất Excel loại yêu cầu. | P1 |
| C14-037 | FE Settings/Admin:U-16 | Hồi quy | Nhóm yêu cầu - sắp xếp thứ tự với config Doji: Danh sách nhóm yêu cầu và dropdown tạo tờ trình. | P2 |
| C14-038 | FE Settings/Admin:U-17 | Hồi quy | Loại yêu cầu - danh sách E-Form con với config Doji: `EFormList`, `ReorderDetailPart`, chọn e-form khi tạo tờ trình. | P2 |
| C14-039 | FE Settings/Admin:U-18 | Hồi quy conflict | Với config Doji, kiểm E-Form - danh sách và chi tiết: Doji hiện làm "`paginate`, `status` Đang soạn/Xuất bản.", nền làm "`getData`, bỏ `status`, thêm `mappingRules` (`integration.service`).". Kết quả đúng theo SRS sau khi chốt cách xử lý. | P1 |
| C14-040 | FE Settings/Admin:U-18 | Hồi quy chéo | Test lại: RFADetail render e-form (form-generator), `EFormList` trong loại yêu cầu, tích hợp mapping. | P1 |
| C14-041 | FE Settings/Admin:U-20 | Hồi quy | Danh mục dùng chung với config Doji: Màn Reference data, nơi dropdown dùng reference data. | P2 |
| C14-042 | FE Settings/Admin:R-04 | Xác nhận phần bị mất | Cổng quyền `ManageDepartmentInformation`: Doji không còn phụ thuộc. Mất: Quyền này không còn quyết định nút trên FE mới; nút mới dùng `ManageOrganizationStructure` ở BE. | P2 |
| C14-043 | FE Settings/Admin:R-10 | Xác nhận phần bị mất | Chọn role trực tiếp cho user và các tùy biến form: Doji không còn phụ thuộc. Mất: Gán role trực tiếp trên form user. | P2 |
| C14-044 | FE Settings/Admin:R-12 | Xác nhận phần bị mất | 4 tùy chọn loại yêu cầu mất giao diện: Doji không còn phụ thuộc. Mất: Không còn chỗ cấu hình 4 tùy chọn; giá trị đã lưu của Doji vẫn có hiệu lực nhưng không sửa được trên UI. | P2 |

### 3.9. Cấu hình quy trình và quy tắc

| Mã ca | Mục | Loại | Ca test | Ưu tiên |
|---|---|---|---|---|
| C05-001 | BE Core:U29 | Hồi quy | Mail template `workflow-emails` với config Doji: Màn quản lý mẫu mail, gửi mail dùng template, gửi bug report. | P2 |
| C05-002 | BE RFA:N28 | Cờ tắt | Cấu hình bước: ~60 khóa mới: tắt (Khóa mới trong `WorkflowStepConfig` (v3.0.1 thêm nhiều thuộc tính mới so với Doji; không thuộc tính Doji nào…). Hành vi giống Doji hiện tại. | P2 |
| C05-003 | BE RFA:N28 | Cờ bật | Cấu hình bước: ~60 khóa mới: bật. Tính năng mới chạy đúng, không ảnh hưởng chức năng khác. Không áp dụng. Lưu ý: nhóm `status_*`, `jumpSetting_*`, `percentComplete_*`, `emailSetting_*` của Doji vẫn… | P2 |
| C05-004 | BE RFA:U32 | Hồi quy | Điều kiện/enum workflow-permission với config Doji: Chỉ thêm, điều kiện `runningRecall` của Doji xem R1. Test phân quyền hành động theo bước. | P2 |
| C05-005 | BE RFA:R7 | Xác nhận phần bị mất | Khóa cấu hình thông báo chung `allowNotifyPeopleOrGroup`, `withPeopleOrGroup`,…: Doji không còn phụ thuộc. Mất: Cấu hình thông báo đã lưu trong workflow của Doji với khóa cũ không còn tác dụng (không đọc), cần chuyển đổi dữ liệu cấu hình. | P2 |
| C05-006 | FE Core:N35 | Smoke | TextWithConditionalTooltip: không ảnh hưởng luồng Doji, chỉ cần smoke. | P3 |
| C05-007 | FE RFA-A:N41 | Cờ tắt | Tạo giao việc kèm điều kiện quyền: tắt (`CONFIG_CREATE_ASSIGNMENT_WITH_PERMISSION` (object điều kiện), mặc định rỗng.). Hành vi giống Doji hiện tại. | P2 |
| C05-008 | FE RFA-A:N41 | Cờ bật | Tạo giao việc kèm điều kiện quyền: bật. Tính năng mới chạy đúng, không ảnh hưởng chức năng khác. Không áp dụng. | P2 |
| C05-009 | FE RFA-A:N49 | Hồi quy | Nhãn trạng thái bước mới: Đổi giao diện trạng thái. | P1 |
| C05-010 | FE RFA-B:N09 | Cờ tắt | Rule Engine: Quy tắc SLA: tắt (Theo từng bước: `slaMode` chọn `predefined` hoặc `rule-based`; không đặt thì coi như `predefined`…). Hành vi giống Doji hiện tại. | P2 |
| C05-011 | FE RFA-B:N09 | Cờ bật | Rule Engine: Quy tắc SLA: bật. Tính năng mới chạy đúng, không ảnh hưởng chức năng khác. Giao diện cấu hình SLA bước đổi (thêm lựa chọn chế độ). Dữ liệu cũ (`dueDate`) giữ nguyên. | P2 |
| C05-012 | FE RFA-B:N14 | Hồi quy | Mở rộng toàn bộ bước (Expand all): Đổi giao diện cấu hình quy trình (thêm nút). | P1 |
| C05-013 | FE RFA-B:N24 | Cờ tắt | Điều kiện quyền mới của bước: tắt (Mỗi quyền có DefaultCondition (ví dụ runningCopyStep mặc định "không ai"); cấu hình trong…). Hành vi giống Doji hiện tại. | P2 |
| C05-014 | FE RFA-B:N24 | Cờ bật | Điều kiện quyền mới của bước: bật. Tính năng mới chạy đúng, không ảnh hưởng chức năng khác. Thêm quyền mới vào cấu hình quyền bước (`runningCopyStep`, `runningRevokeCurrentTaskMode`,… | P2 |
| C05-015 | FE RFA-B:U15 | Hồi quy | Thêm bước trên/dưới với config Doji: Thêm bước trên/dưới khi chạy (`02.WorkflowDetail`), `settingAddStep` đã lưu. Dữ liệu `returnMode_*` Doji đã lưu theo giá trị sai sẽ được đọc theo đúng khóa. | P2 |
| C05-016 | FE RFA-B:U16 | Hồi quy | Quyền của bước với config Doji: Cấu hình quyền bước, nút Hủy phiếu (`RunningRequestToCancel`), `CancelDefaultCondition`. | P2 |
| C05-017 | FE RFA-B:U50 | Hồi quy | `activity-log`, `workflow-service`, `workflow.ts` với config Doji: `loadWorkflowTask`, nhật ký hoạt động. | P2 |
| C05-018 | FE RFA-B:R09 | Xác nhận phần bị mất | Cấu hình hết hạn bước trong modal "Thiết lập bước": Doji không còn phụ thuộc. Mất: Vị trí cấu hình đổi; dữ liệu khóa vẫn giữ (khóa `skipStepWhenOutOfDate-uuid` còn dùng). | P2 |
| C05-019 | FE RFA-B:R14 | Xác nhận phần bị mất | Khóa thông báo chung `allowNotifyPeopleOrGroup`, `withPeopleOrGroup`,…: Doji không còn phụ thuộc. Mất: Quy trình Doji đã bật thông báo chung (nếu có) sẽ không còn gửi mail/thông báo cho người hoặc nhóm cấu hình, cần cấu hình lại. | P2 |
| C05-020 | FE RFA-B:R17 | Xác nhận phần bị mất | Thẻ Pháp chế (`CheckerReportCard`) và `waitingForCancellation` ở dashboard mới: Doji không còn phụ thuộc. Mất: Ở giao diện mới thẻ pháp chế và chờ hủy không hiện (nếu chạy bản v1 thì còn). | P2 |
| C05-021 | FE Settings/Admin:N-16 | Cờ tắt | Org: import đơn vị 2 bước có xem trước: tắt (Cần AppSetting `INDEX_ROW_NEED_IMPORT_DEPARTMENT` và `SITE_RELATIVE_URL_TEMPLATE_IMPORT_EXCEL_DEPARTMENT`…). Hành vi giống Doji hiện tại. | P2 |
| C05-022 | FE Settings/Admin:N-16 | Cờ bật | Org: import đơn vị 2 bước có xem trước: bật. Tính năng mới chạy đúng, không ảnh hưởng chức năng khác. Đổi API (`validateImportDepartment`), mẫu Excel mới, thêm AppSetting. | P2 |
| C05-023 | FE Settings/Admin:N-27 | Cờ tắt | User: import Excel 2 bước có so sánh: tắt (Cần `INDEX_ROW_NEED_IMPORT_USER`, `SITE_RELATIVE_URL_TEMPLATE_IMPORT_EXCEL_USER`, `ROOT_DOMAIN`,…). Hành vi giống Doji hiện tại. | P2 |
| C05-024 | FE Settings/Admin:N-27 | Cờ bật | User: import Excel 2 bước có so sánh: bật. Tính năng mới chạy đúng, không ảnh hưởng chức năng khác. Đổi API, mẫu Excel mới, thêm AppSetting; mẫu Excel cũ của Doji không dùng được. | P2 |
| C05-025 | FE Settings/Admin:N-58 | Cờ tắt | Song ngữ: import 2 bước, màn hình/thành phần: tắt (Cần `INDEX_ROW_NEED_IMPORT_I18NS`; có `03` và `06.BilingualImportExcelModal`.). Hành vi giống Doji hiện tại. | P2 |
| C05-026 | FE Settings/Admin:N-58 | Cờ bật | Song ngữ: import 2 bước, màn hình/thành phần: bật. Tính năng mới chạy đúng, không ảnh hưởng chức năng khác. Đổi API, mẫu Excel, thêm AppSetting. | P2 |
| C05-027 | FE Settings/Admin:U-09 | Hồi quy | Quy tắc nghiệp vụ với config Doji: `WorkflowRuleWrapper`, `03.WorkflowRuleChoiceField`, RFADetail áp dụng rule. | P2 |
| C05-028 | FE Settings/Admin:U-21 | Hồi quy | Song ngữ với config Doji: i18n-service, nạp bản dịch theo màn hình. | P2 |
| C05-029 | FE Settings/Admin:R-16 | Xác nhận phần bị mất | Mẫu email: `WorkflowEmailQuickFilter`, kiểm trùng theo `unidecode`: Doji không còn phụ thuộc. Mất: Thay đổi chi tiết ô lọc và quy tắc kiểm trùng (chưa xác định cụ thể). | P2 |
| C05-030 | FE Settings/Admin:R-17 | Xác nhận phần bị mất | Phân trang đơn giản `SIMPLE_PAGINATION`: Doji không còn phụ thuộc. Mất: Cờ `SIMPLE_PAGINATION` mất tác dụng ở list user, group, rule, reference-data (và list org/group/user đã chuyển sang Admin). | P2 |
| C05-031 | FE Settings/Admin:R-18 | Xác nhận phần bị mất | Import Excel 1 bước cũ (AppSettings, Bilingual, Reference, Roles): Doji không còn phụ thuộc. Mất: Mẫu Excel cũ không dùng được; phải seed các AppSetting `INDEX_ROW_NEED_IMPORT_*`. | P2 |

### 3.10. Luồng duyệt: các hành động

| Mã ca | Mục | Loại | Ca test | Ưu tiên |
|---|---|---|---|---|
| C04-001 | BE Core:U30 | Hồi quy conflict | Với config Doji, kiểm Field entity lõi: Doji hiện làm "Entity ở `libs/00.core-service/src/entities` (có `disableSendEmail`, `syncStatus`, `autoCreate`, `HAS_RECALL_TASK`).", nền làm "Entity chuyển sang `backend-core-entity`; thêm nhiều trường (User, Department, Group, Notification,…". Kết quả đúng theo SRS sau khi chốt cách xử lý. | P1 |
| C04-002 | BE Core:U30 | Hồi quy chéo | Test lại: Mọi màn đọc ghi User, Department, Group, Notification, ký số, mục liên quan, cài đặt. | P1 |
| C04-003 | BE Core:R11 | Xác nhận phần bị mất | Nhãn thông báo và email "thu hồi": Doji không còn phụ thuộc. Mất: Bản ghi thông báo và mẫu mail cũ dùng mã `HAS_RECALL_TASK`, `TASK_RECALL` mất nhãn hiển thị và không khớp template. | P2 |
| C04-004 | BE RFA:N1 | Cờ tắt | Button Policy phía BE (28 policy): tắt (Route `GET /requests/detail/button/:id` luôn có. AppSetting `LIST_BUTTON_ENABLE` (rỗng = hiện mọi nút hợp…). Hành vi giống Doji hiện tại. | P2 |
| C04-005 | BE RFA:N1 | Cờ bật | Button Policy phía BE (28 policy): bật. Tính năng mới chạy đúng, không ảnh hưởng chức năng khác. Đổi route/API và đổi giao diện: FE v3.0.1 lấy nút từ BE, FE Doji cũ tự tính nên không dùng route này. Phải seed… | P2 |
| C04-006 | BE RFA:N7 | Hồi quy | API chi tiết quy trình / tiện ích phiếu: Chỉ thêm route; không ảnh hưởng luồng Doji hiện tại. `check-status` không kiểm quyền. | P1 |
| C04-007 | BE RFA:N10 | Cờ tắt | Chia sẻ tự động theo nhóm người trình / theo bước: tắt (Cấu hình ở RequestType: `userGroupRequester` + `userGroupNeedShareWithRequester`,…). Hành vi giống Doji hiện tại. | P2 |
| C04-008 | BE RFA:N10 | Cờ bật | Chia sẻ tự động theo nhóm người trình / theo bước: bật. Tính năng mới chạy đúng, không ảnh hưởng chức năng khác. Không áp dụng (bật tắt được). Hành vi Doji (`autoShareRequestWith` share thẳng) được giữ khi không cấu hình. | P2 |
| C04-009 | BE RFA:N15 | Cờ tắt | Gửi email quy trình độc lập (`workflow-send-email`): tắt (`send-mail-approver`, `send-mail-for-driver` có; mẫu `DRIVER_DISPATCH_EVENT_EMAIL` chỉ dùng khi có điều xe;…). Hành vi giống Doji hiện tại. | P2 |
| C04-010 | BE RFA:N15 | Cờ bật | Gửi email quy trình độc lập (`workflow-send-email`): bật. Tính năng mới chạy đúng, không ảnh hưởng chức năng khác. Thêm route; Doji cần mẫu email `DRIVER_DISPATCH_EVENT_EMAIL` nếu dùng điều xe. | P2 |
| C04-011 | BE RFA:N16 | Cờ tắt | Thông báo: hành động mới + realtime AMQP: tắt (`DISABLE_NOTIFICATION_WITH_APP` (notification.service.ts:100) tắt thông báo theo app. Realtime chỉ publish…). Hành vi giống Doji hiện tại. | P2 |
| C04-012 | BE RFA:N16 | Cờ bật | Thông báo: hành động mới + realtime AMQP: bật. Tính năng mới chạy đúng, không ảnh hưởng chức năng khác. Thêm job/tích hợp: cần RabbitMQ env cho realtime; ghi đôi sang bảng tối ưu; thêm giá trị `NotifAction`. Xem… | P2 |
| C04-013 | BE RFA:N26 | Hồi quy | Thu hồi kiểu mới: Revoke: Đổi route/API và đổi quyền/mẫu: route, enum, `NotifAction.HAS_REVOKE_TASK`, mẫu `TASK_REVOKE`, điều kiện quyền `RunningRevokeTask*`. Role/mẫu email Doji dùng tên recall phải đổi tên. | P1 |
| C04-014 | BE RFA:N27 | Cờ tắt | Voting board / chọn lại người duyệt / sao chép bước: tắt (Route `get-voting-board-member`, `check-next-step-need-repick-approver`, `copy-step`, `load-workflow-task`,…). Hành vi giống Doji hiện tại. | P2 |
| C04-015 | BE RFA:N27 | Cờ bật | Voting board / chọn lại người duyệt / sao chép bước: bật. Tính năng mới chạy đúng, không ảnh hưởng chức năng khác. Thêm route và điều kiện quyền workflow mới; không đổi luồng Doji nếu không cấu hình bước. | P2 |
| C04-016 | BE RFA:N29 | Cờ tắt | Quy tắc chọn người duyệt (rule engine) + nhảy bước: tắt (Chỉ chạy khi bước có `rulesSelectApprover` hoặc `stepJumpRules`; rỗng thì giữ luồng cũ. Lưu ý:…). Hành vi giống Doji hiện tại. | P2 |
| C04-017 | BE RFA:N29 | Cờ bật | Quy tắc chọn người duyệt (rule engine) + nhảy bước: bật. Tính năng mới chạy đúng, không ảnh hưởng chức năng khác. Không áp dụng; nhưng đây là thay đổi lõi ở approve/reject/return nên cần test (xem U6). | P2 |
| C04-018 | BE RFA:N30 | Cờ tắt | Tự duyệt khi người duyệt = người trình: tắt (Cờ `autoApproveWhenApproverIsRequester` theo bước (workflow-approve.service.ts:357), mặc định tắt.). Hành vi giống Doji hiện tại. | P2 |
| C04-019 | BE RFA:N30 | Cờ bật | Tự duyệt khi người duyệt = người trình: bật. Tính năng mới chạy đúng, không ảnh hưởng chức năng khác. Không áp dụng. | P2 |
| C04-020 | BE RFA:N31 | Cờ tắt | Bỏ qua bước không có người xử lý / trùng người: tắt (Cờ `skipWhenNoHandler`, `skipWhenDuplicate` theo bước; `removeDuplicateSteps` luôn được gọi khi trình…). Hành vi giống Doji hiện tại. | P2 |
| C04-021 | BE RFA:N31 | Cờ bật | Bỏ qua bước không có người xử lý / trùng người: bật. Tính năng mới chạy đúng, không ảnh hưởng chức năng khác. Không áp dụng. Chưa xác nhận `removeDuplicateSteps` có xóa bước khi không đặt cờ (cần test). | P2 |
| C04-022 | BE RFA:U1 | Hồi quy conflict | Với config Doji, kiểm Giữ quyết định (keep-decision): Doji hiện làm "Chỉ hủy task con `REQUEST_TO_SUPPORT`, không đổi `customStatus` (workflow-keep-decision.service.ts Doji dòng 106).", nền làm "Hủy cả `REQUEST_TO_UPDATE`, ghi `customStatus` từ `stepJumpRules`, hỗ trợ `returnToRequester`, gọi `updateUserHandle`,…". Kết quả đúng theo SRS sau khi chốt cách xử lý. | P1 |
| C04-023 | BE RFA:U1 | Hồi quy chéo | Test lại: Route `POST /workflow-actions/keep-decision`, `workflow.controller` gửi mail `sendMailAfterWfAction('keep-decision')`, trạng thái hiển thị `customStatus`, tab Đang xử lý (updateUserHandle). | P1 |
| C04-024 | BE RFA:U3 | Hồi quy | Duyệt: chọn lại người duyệt bước kế với config Doji: Chỉ kích hoạt khi bước cấu hình `needRepickApprover`. Test `workflow-tasks/check-next-step-need-repick-approver`, `approve` có bước kế chọn người. | P2 |
| C04-025 | BE RFA:U4 | Hồi quy | Duyệt: bỏ qua trùng / hợp nhất task với config Doji: Thêm field `jobAction` (optional) trên task; test job `skip-task-overdue`, `auto-cancel-overdue`, hiển thị lịch sử task. | P2 |
| C04-026 | BE RFA:U6 | Hồi quy | Duyệt/Từ chối: kết quả bước tiếp theo theo quy tắc nhảy với config Doji: Doji không đặt `stepJumpRules` thì hành vi như cũ. Test từ chối ở bước `reject-then-stop`, trả lại về người trình, `customStatus` sau từ chối/trả lại (workflow.service.ts dòng 620-640), `stepJumpSetting`. | P2 |
| C04-027 | BE RFA:U7 | Hồi quy conflict | Với config Doji, kiểm Hành động workflow: thay đổi hợp đồng API: Doji hiện làm "Validation Doji có `requestTaskAttachments`, một số hành động nhận `shareOutside`.", nền làm "v3.0.1 thêm field (`approvers`, `stepApproved`, `createDms`, `requestToChangeDuedate`, `disableSendMail`, `stepReturn`,…". Kết quả đúng theo SRS sau khi chốt cách xử lý. | P1 |
| C04-028 | BE RFA:U7 | Hồi quy chéo | Test lại: FE v35 của Doji nếu không gửi `requestId` thì bị từ chối (admin check). Test mọi route `workflow-actions` (approve/reject/return/request-to-change/support/cancel/keep-decision) với FE nào dùng. | P1 |
| C04-029 | BE RFA:U8 | Hồi quy | Trình phiếu (start) với config Doji: Test `POST /workflow-actions/start-workflow` (v3.0.1 vẫn nhận `rfaRelatedItemsId`), tạo phiếu liên kết, gửi mail chia sẻ, `startWorkflow` với loại phiếu Doji có nhiều bước. | P2 |
| C04-030 | BE RFA:U9 | Hồi quy conflict | Với config Doji, kiểm Hủy phiếu: Doji hiện làm "Mail tài xế dùng `car.email` (Doji workflow-cancel.service.ts:206).", nền làm "Dùng `car.driver.email`; thêm quyền hủy cho `groupAdmin` và `AdminRFA`; `DISABLE_SEND_MAIL_BY_LOGIN_NAME` chặn…". Kết quả đúng theo SRS sau khi chốt cách xử lý. | P1 |
| C04-031 | BE RFA:U9 | Hồi quy chéo | Test lại: Do `CarEntity.driver` đổi kiểu (U17), phiếu đặt xe cũ không có driver thì `car.driver.email` lỗi. Test hủy phiếu đặt xe, `workflow-sendemail` mail điều xe, `auto-cancel-overdue`. | P1 |
| C04-032 | BE RFA:U10 | Hồi quy | Yêu cầu thay đổi / hỗ trợ với config Doji: Doji không cấu hình khóa mới thì như cũ. Test request-to-change, apply-change, request-support, duyệt khi còn task `REQUEST_TO_UPDATE`. | P2 |
| C04-033 | BE RFA:U26 | Hồi quy | Job `skip-task-overdue` với config Doji: Test bước `skipStepWhenOutOfDate` trên phiếu Doji. | P2 |
| C04-034 | BE RFA:U33 | Hồi quy | Enum/consts mới với config Doji: Chỉ thêm. Cần seed AppSetting/mẫu mail mới nếu tính năng tương ứng dùng. | P2 |
| C04-035 | BE RFA:R1 | Xác nhận phần bị mất | Thu hồi phê duyệt kiểu Recall: Doji không còn phụ thuộc. Mất: Route `recall-workflow` không còn (FE Doji gọi sẽ lỗi 404), mẫu email `TASK_RECALL` và khóa i18n `notification-rfa-recall-request` không còn dùng, điều kiện quyền `runningRecall`… | P2 |
| C04-036 | BE RFA:R4 | Xác nhận phần bị mất | Hành động `REMOVE_STEP` ("Remove round") hiển thị trong lịch sử: Doji không còn phụ thuộc. Mất: Nhãn lịch sử 'Remove round' đổi thành 'Approve round' cho bản ghi cũ. | P2 |
| C04-037 | FE Core:R13 | Xác nhận phần bị mất | Thông báo recall và thông báo AM: Doji không còn phụ thuộc. Mất: Key i18n và loại thông báo recall cũ; thông báo AM. | P2 |
| C04-038 | FE Core:R16 | Xác nhận phần bị mất | Nút chụp ảnh TinyHeader: Doji không còn phụ thuộc. Mất: Nút chụp ảnh ở chế độ tiny. | P2 |
| C04-039 | FE Core:R20 | Xác nhận phần bị mất | Thành viên enum core bị bỏ: Doji không còn phụ thuộc. Mất: Chỉ vỡ nếu code Doji import enum từ `@ngo/core`. | P2 |
| C04-040 | FE RFA-A:N04 | Hồi quy | Nút "Lưu (Admin)": Không có ảnh hưởng thực tế ở v3.0.1 (mã chết). Admin RFA lưu bằng nút Lưu thường (`isAdminRFA`). | P1 |
| C04-041 | FE RFA-A:N05 | Hồi quy | Nhân bản tờ trình: hộp thoại tùy chọn: Đổi giao diện và đổi API clone (tham số `options`, BE phải hỗ trợ); luồng nhân bản của Doji (không hỏi) đổi thành có hộp thoại. | P1 |
| C04-042 | FE RFA-A:N14 | Cờ tắt | Cột "Đã/Chưa tạo đơn đặt hàng" và nút "Tạo đơn đặt hàng": tắt (Cột theo listing config; nút chỉ ở trang `RFA_VPP_CATEGORY_MY` (`isVPPPage`).). Hành vi giống Doji hiện tại. | P2 |
| C04-043 | FE RFA-A:N14 | Cờ bật | Cột "Đã/Chưa tạo đơn đặt hàng" và nút "Tạo đơn đặt hàng": bật. Tính năng mới chạy đúng, không ảnh hưởng chức năng khác. Không áp dụng. | P2 |
| C04-044 | FE RFA-A:N18 | Hồi quy | Chữ "Đang hiển thị x tờ trình": Đổi giao diện (nhãn phân trang). | P1 |
| C04-045 | FE RFA-A:N24 | Cờ tắt | Cảnh báo thay đổi chưa lưu, chọn mẫu quy trình, mở rộng bước: tắt (Cảnh báo bằng `WARN_UNSAVED_WORKFLOW_CHANGES` (mặc định false). Checkbox "mở rộng toàn bộ" và Empty "chưa có…). Hành vi giống Doji hiện tại. | P2 |
| C04-046 | FE RFA-A:N24 | Cờ bật | Cảnh báo thay đổi chưa lưu, chọn mẫu quy trình, mở rộng bước: bật. Tính năng mới chạy đúng, không ảnh hưởng chức năng khác. Đổi giao diện tab quy trình. | P2 |
| C04-047 | FE RFA-A:N26 | Cờ tắt | Đổi người trình có phân quyền theo loại phiếu: tắt (Điều khiển bởi cờ loại phiếu `applyPermissionChangeRequester` + `permissionChangeRequester` (cần cấu hình…). Hành vi giống Doji hiện tại. | P2 |
| C04-048 | FE RFA-A:N26 | Cờ bật | Đổi người trình có phân quyền theo loại phiếu: bật. Tính năng mới chạy đúng, không ảnh hưởng chức năng khác. Thêm trường trên loại phiếu (cần migrate/BE hỗ trợ); đổi luồng cho phiếu Trả về/Hủy. | P2 |
| C04-049 | FE RFA-A:N31 | Cờ tắt | Cho phép bước 2 trở đi không có người duyệt: tắt (`ALLOW_EMPTY_APPROVER_FROM_STEP2` (mặc định false); đọc ở RFADetail, WorkflowActionModal, WorkflowConfig.). Hành vi giống Doji hiện tại. | P2 |
| C04-050 | FE RFA-A:N31 | Cờ bật | Cho phép bước 2 trở đi không có người duyệt: bật. Tính năng mới chạy đúng, không ảnh hưởng chức năng khác. Không áp dụng. | P2 |
| C04-051 | FE RFA-A:N32 | Cờ tắt | Tự bỏ bước trùng/không người xử lý, chọn người duyệt theo rule, SLA theo rule: tắt (`removeDuplicateSteps`, `resolveApproversOfMatchedRules` có trong `workflow-rule-service.ts`; hoạt động theo…). Hành vi giống Doji hiện tại. | P2 |
| C04-052 | FE RFA-A:N32 | Cờ bật | Tự bỏ bước trùng/không người xử lý, chọn người duyệt theo rule, SLA theo rule: bật. Tính năng mới chạy đúng, không ảnh hưởng chức năng khác. Đổi luồng nghiệp vụ gửi phiếu (bước bị loại tự động); thêm trường cấu hình bước/rule (cần BE và migrate dữ… | P2 |
| C04-053 | FE RFA-A:N38 | Cờ tắt | Chặn hủy phiếu tại bước chỉ định: tắt (`getBlockCancelStepUids` đọc `workflow.config.permissions.permissionNameMap.runningCancel` (điều kiện…). Hành vi giống Doji hiện tại. | P2 |
| C04-054 | FE RFA-A:N38 | Cờ bật | Chặn hủy phiếu tại bước chỉ định: bật. Tính năng mới chạy đúng, không ảnh hưởng chức năng khác. Nếu workflow Doji có cấu hình `runningCancel`, người duyệt/admin mất nút Hủy; cần rà cấu hình quyền của quy… | P2 |
| C04-055 | FE RFA-A:N47 | Cờ tắt | Todo: duyệt hàng loạt có điều kiện: tắt (`ENABLE_TODO_APPROVE_MULTIPLE` (mặc định false) và `SHOW_TABLE_CHECKBOX_FOR_PATHS` (mảng path, mặc định rỗng).). Hành vi giống Doji hiện tại. | P2 |
| C04-056 | FE RFA-A:N47 | Cờ bật | Todo: duyệt hàng loạt có điều kiện: bật. Tính năng mới chạy đúng, không ảnh hưởng chức năng khác. Không áp dụng. Lưu ý thay `ACTIVE_CHECKBOX_TODO` của Doji (xem R12). | P2 |
| C04-057 | FE RFA-A:U01 | Hồi quy conflict | Với config Doji, kiểm Thu hồi sang "Phê duyệt lại" (Revoke): Doji hiện làm "Nút theo `RFA_SHOW_RECALL_BUTTON` và `RFARecallModal`, tính ở `ActionBar.showRecallButton`.", nền làm "Nút theo quyền bước `runningRevokeCurrentTaskMode` trong workflow config và `RFARevokeModal.checkShowRevokeButton`;…". Kết quả đúng theo SRS sau khi chốt cách xử lý. | P1 |
| C04-058 | FE RFA-A:U01 | Hồi quy chéo | Test lại: Nút Phê duyệt lại trong `ActionBar.tsx`; `workflowActionsService.recallWorkflow`; quyền bước của mọi quy trình Doji (phải thêm `runningRevokeCurrentTaskMode`, nếu không nút có thể mất). | P1 |
| C04-059 | FE RFA-A:U08 | Hồi quy | Tài liệu chính: "Tạo từ mẫu" với config Doji: `06.MainDocCard.tsx`; `RFA_ENABLE_PRINT_PDF`, `ENABLE_EXPORT_WITH_FOOTER`; `fileFormatAttachment`. | P2 |
| C04-060 | FE RFA-A:U14 | Hồi quy | Tab quy trình (WorkflowDetail) với config Doji: `02.WorkflowDetail.tsx`; đổi người trình rồi xem quy trình; cần BE có endpoint `loadWorkflowTask`; mất chọn theo thể loại (xem R08). | P2 |
| C04-061 | FE RFA-A:U23 | Hồi quy | Modal duyệt/từ chối trong todo với config Doji: `03.RFATodoApproveModal.tsx`; luồng duyệt từ todo và từ chi tiết. | P2 |
| C04-062 | FE RFA-A:U29 | Hồi quy conflict | Với config Doji, kiểm Mobile: gọi API gửi quy trình: Doji hiện làm "Gộp một lệnh (`startWorkflow` xử lý quyền và mail).", nền làm "Gọi lẻ `breakPermissionAfterStartWorkflow` và `sendEmailAfterStartWorkflow` (`03.ButtonAction.tsx:511-512`,…". Kết quả đúng theo SRS sau khi chốt cách xử lý. | P1 |
| C04-063 | FE RFA-A:U29 | Hồi quy chéo | Test lại: Gửi/trình lại phiếu trên mobile; phân quyền sau gửi và email thông báo; BE phải có hai endpoint này (Doji FE đã khai báo hai hàm ở `workflow-service`, nhưng cần BE khớp). | P1 |
| C04-064 | FE RFA-A:U31 | Hồi quy | ActionBar: xuất lịch sử/eForm với config Doji: `ActionBar.tsx`, `RFADetailButtons.tsx`, xuất eForm/lịch sử. | P2 |
| C04-065 | FE RFA-A:R04 | Xác nhận phần bị mất | Nút "Phê duyệt lại" kiểu Thu hồi bật bằng `RFA_SHOW_RECALL_BUTTON`: Doji không còn phụ thuộc. Mất: Công tắc bằng AppSetting; nút chỉ hiện nếu quy trình có quyền revoke mới. | P2 |
| C04-066 | FE RFA-A:R05 | Xác nhận phần bị mất | Nút "Phê duyệt lại" trên Mobile: Doji không còn phụ thuộc. Mất: Chức năng phê duyệt lại trên mobile. | P2 |
| C04-067 | FE RFA-A:R07 | Xác nhận phần bị mất | Giao diện Chia sẻ trên Mobile và nút "Sao chép URL": Doji không còn phụ thuộc. Mất: Footer copy URL trong modal chia sẻ trên mobile (copy URL còn nơi khác). | P2 |
| C04-068 | FE RFA-A:R08 | Xác nhận phần bị mất | Chọn quy trình dạng cây theo thể loại: Doji không còn phụ thuộc. Mất: Nhóm quy trình theo thể loại khi chọn. | P2 |
| C04-069 | FE RFA-B:N07 | Cờ tắt | Rule Engine: Quy tắc chọn người duyệt (UI): tắt (Theo từng bước: `approverType` mặc định `fixed` (hành vi cũ), chọn `rule` mới dùng quy tắc…). Hành vi giống Doji hiện tại. | P2 |
| C04-070 | FE RFA-B:N07 | Cờ bật | Rule Engine: Quy tắc chọn người duyệt (UI): bật. Tính năng mới chạy đúng, không ảnh hưởng chức năng khác. Giao diện admin cấu hình quy trình đổi (thêm dropdown Chọn người xử lý). Dữ liệu quy tắc nằm trong JSON cấu… | P2 |
| C04-071 | FE RFA-B:N08 | Cờ tắt | Rule Engine: Quy tắc chuyển bước (StepJumpRule): tắt (Theo từng bước: `stepJumpRules` rỗng thì không áp dụng. Nút mở ở 03.2:860. Không có AppSetting tắt. Chạy song…). Hành vi giống Doji hiện tại. | P2 |
| C04-072 | FE RFA-B:N08 | Cờ bật | Rule Engine: Quy tắc chuyển bước (StepJumpRule): bật. Tính năng mới chạy đúng, không ảnh hưởng chức năng khác. Đổi giao diện cấu hình bước (thêm nút), đổi luồng nghiệp vụ nếu admin cấu hình; `WorkflowActionModal` có thêm… | P2 |
| C04-073 | FE RFA-B:N10 | Cờ tắt | Modal "Cài đặt giao diện phê duyệt": tắt (Modal luôn có (nút ở 03.2:825). Các phần con bật tắt bằng AppSetting `ENABLE_CONFIG_EFORM_MODAL_ACTION_RFA`…). Hành vi giống Doji hiện tại. | P2 |
| C04-074 | FE RFA-B:N10 | Cờ bật | Modal "Cài đặt giao diện phê duyệt": bật. Tính năng mới chạy đúng, không ảnh hưởng chức năng khác. Đổi giao diện admin: modal Cấu hình nút riêng của Doji (06.ButtonWorkflowConfig) không còn được dùng, nhãn… | P2 |
| C04-075 | FE RFA-B:N13 | Cờ tắt | Nút Nhân bản bước: tắt (Quyền bước `runningCopyStep` có điều kiện mặc định "không ai" (50.RunningCopyStepDefaultCondition) nên mặc…). Hành vi giống Doji hiện tại. | P2 |
| C04-076 | FE RFA-B:N13 | Cờ bật | Nút Nhân bản bước: bật. Tính năng mới chạy đúng, không ảnh hưởng chức năng khác. Nếu bật: thêm quyền mới `runningCopyStep`, `configCopyStepModeInvoke` vào cấu hình quyền bước; API… | P2 |
| C04-077 | FE RFA-B:N15 | Cờ tắt | Cách chọn người duyệt mới: tắt (Từng trường là tuỳ chọn theo bước: `approverType` mặc định `fixed`; `approvalDepartments` bật bằng AppSetting…). Hành vi giống Doji hiện tại. | P2 |
| C04-078 | FE RFA-B:N15 | Cờ bật | Cách chọn người duyệt mới: bật. Tính năng mới chạy đúng, không ảnh hưởng chức năng khác. Đổi giao diện cấu hình bước; thêm trường mới vào JSON cấu hình (không cần migrate nếu JSON). `withApi` thêm… | P2 |
| C04-079 | FE RFA-B:N16 | Cờ tắt | Tự bỏ qua bước: tắt (Cờ theo bước `skipWhenNoHandler`, `skipWhenDuplicate`, `skipWhenDuplicateRequester`; không đặt thì không bỏ…). Hành vi giống Doji hiện tại. | P2 |
| C04-080 | FE RFA-B:N16 | Cờ bật | Tự bỏ qua bước: bật. Tính năng mới chạy đúng, không ảnh hưởng chức năng khác. Không bật thì không ảnh hưởng. Lưu ý Doji dùng `01.rfa-detail-new` nên hàm lọc này không tự có trên màn Doji. | P2 |
| C04-081 | FE RFA-B:N17 | Cờ tắt | Cho chọn lại người duyệt: tắt (Cờ `needToReselectApprover`/`needRepickApprover` theo bước; `WorkflowActionModal` dùng…). Hành vi giống Doji hiện tại. | P2 |
| C04-082 | FE RFA-B:N17 | Cờ bật | Cho chọn lại người duyệt: bật. Tính năng mới chạy đúng, không ảnh hưởng chức năng khác. Không bật thì không ảnh hưởng. | P2 |
| C04-083 | FE RFA-B:N21 | Cờ tắt | Thiết lập thông tin trình rà soát: tắt (Cờ theo bước `setupSubmitReviewInformation` và các trường `submitReviewInformation*`; mặc định không đặt.). Hành vi giống Doji hiện tại. | P2 |
| C04-084 | FE RFA-B:N21 | Cờ bật | Thiết lập thông tin trình rà soát: bật. Tính năng mới chạy đúng, không ảnh hưởng chức năng khác. Không bật thì không ảnh hưởng. | P2 |
| C04-085 | FE RFA-B:N23 | Cờ tắt | Trạng thái và mẫu email tùy biến theo hành động: tắt (`customStatus` đã có ở Doji (37 file), `keepDefaultStatus` mới (Doji 0). Cấu hình nằm trong quy tắc chuyển…). Hành vi giống Doji hiện tại. | P2 |
| C04-086 | FE RFA-B:N23 | Cờ bật | Trạng thái và mẫu email tùy biến theo hành động: bật. Tính năng mới chạy đúng, không ảnh hưởng chức năng khác. Không bật thì không ảnh hưởng nhưng hiển thị trạng thái đi qua `RFAStatusRender` (đổi giao diện nếu có cấu… | P2 |
| C04-087 | FE RFA-B:N26 | Hồi quy | Sơ đồ tiến trình: vòng nháp: Đổi giao diện sơ đồ tiến trình; phụ thuộc màn chi tiết phiếu truyền prop (Doji dùng `01.rfa-detail-new` nên cần xem lại). | P1 |
| C04-088 | FE RFA-B:N27 | Cờ tắt | Ẩn người duyệt giả `PRINCIPAL_ID_N/A`: tắt (AppSetting `PRINCIPAL_ID_N/A`; không đặt thì không ẩn gì (01.WorkflowStageDetailTask.tsx:267,…). Hành vi giống Doji hiện tại. | P2 |
| C04-089 | FE RFA-B:N27 | Cờ bật | Ẩn người duyệt giả `PRINCIPAL_ID_N/A`: bật. Tính năng mới chạy đúng, không ảnh hưởng chức năng khác. Nếu dùng bước tự bỏ qua mà không đặt setting thì tên người duyệt giả vẫn hiển thị (đổi giao diện). | P2 |
| C04-090 | FE RFA-B:N37 | Hồi quy | Nút chung: Dừng/Chuyển hoạt động, Thêm dữ liệu, Custom, StepAction: Đổi giao diện. | P1 |
| C04-091 | FE RFA-B:N40 | Hồi quy | Hàm hỗ trợ trường người/đơn vị eForm cho quy tắc: Không có tác dụng nếu không dùng quy tắc. | P1 |
| C04-092 | FE RFA-B:U14 | Hồi quy conflict | Với config Doji, kiểm Cấu hình quy trình: trang chính, bước: Doji hiện làm "`loadData` dùng `paginate`, cờ lưu rời; Doji có `03.2` chứa cấu hình hết hạn bước.", nền làm "`findAll`, `dataForm` theo uuid, `approverType`/`rulesSelectApprover`/`skipStepWhenOutOfDate` đưa vào form chính…". Kết quả đúng theo SRS sau khi chốt cách xử lý. | P1 |
| C04-093 | FE RFA-B:U14 | Hồi quy chéo | Test lại: `01.WorkflowConfig`, `02.WorkflowConfigStep`, `03.1/03.2`, lưu và mở lại workflow cũ của Doji, tạo bước thêm. Khi lưu từ UI v3.0.1 sẽ ghi thêm khóa mới vào JSON cấu hình. | P1 |
| C04-094 | FE RFA-B:U17 | Hồi quy | Cấu hình hành động eForm (10.ConfigEformActionModal) với config Doji: Modal giao diện phê duyệt, nút hành động trên `ActionBar`. | P2 |
| C04-095 | FE RFA-B:U18 | Hồi quy | Quy tắc chuyển bước cũ (05.StepJumpSetting) với config Doji: `WorkflowActionModal` chọn bước khi duyệt/trả lại, `StepJumpSetting`, `StepJumpRuleList`. | P2 |
| C04-096 | FE RFA-B:U19 | Hồi quy conflict | Với config Doji, kiểm Sơ đồ tiến trình phê duyệt: Doji hiện làm "Hiển thị `actDescription` sau `RECALL_TASK` (99.WorkflowStage.tsx:998 của Doji), `isPrivateWith`.", nền làm "Không còn nhánh `RECALL_TASK` (grep không thấy), còn `isPrivateWith`; thêm nút Nhân bản bước, vòng nháp, ẩn người duyệt…". Kết quả đúng theo SRS sau khi chốt cách xử lý. | P1 |
| C04-097 | FE RFA-B:U19 | Hồi quy chéo | Test lại: `99.WorkflowStage`, `01.WorkflowStageDetailTask`, thu hồi task (RECALL_TASK), màn chi tiết phiếu, mobile detail. | P1 |
| C04-098 | FE RFA-B:U30 | Hồi quy | Hỗ trợ văn phòng với config Doji: `17.office-support`. | P2 |
| C04-099 | FE RFA-B:U32 | Hồi quy conflict | Với config Doji, kiểm Hộp thoại hành động phê duyệt (WorkflowActionModal): Doji hiện làm "Đọc `jumpSetting_*`, 3233 dòng; Doji không có `ACTION_TYPE_TO_OUTCOME`, `onValidation`, `departmentCodes`, `isAdmin`.", nền làm "4247 dòng, thêm `ACTION_TYPE_TO_OUTCOME`, `getVotingBoardMember`, tự duyệt khi người duyệt là người trình, repick…". Kết quả đúng theo SRS sau khi chốt cách xử lý. | P1 |
| C04-100 | FE RFA-B:U32 | Hồi quy chéo | Test lại: Duyệt/Từ chối/Trả lại/Yêu cầu bổ sung/Bảo lưu trong `ActionBar`, mobile `03.ButtonAction`, quy trình có chọn người duyệt kế tiếp, hội đồng biểu quyết. Khác biệt 2736 dòng so với Doji nên mọi tùy biến… | P1 |
| C04-101 | FE RFA-B:U35 | Hồi quy | Nút chung và hiển thị với config Doji: Mọi nút xuất Excel ở danh sách. | P2 |
| C04-102 | FE RFA-B:U38 | Hồi quy conflict | Với config Doji, kiểm Mô hình cấu hình quy trình: Doji hiện làm "Cờ rời; có khóa thông báo chung `allowNotifyPeopleOrGroup`, `withPeopleOrGroup`, `approversOfFollowingSteps`.", nền làm "Thêm hàng chục trường (N15 đến N23); khóa thông báo chung bị thay bằng 11 khóa theo sự kiện (`...Approved`,…". Kết quả đúng theo SRS sau khi chốt cách xử lý. | P1 |
| C04-103 | FE RFA-B:U38 | Hồi quy chéo | Test lại: Gửi thông báo khi duyệt/từ chối/trả lại (`workflow-approve.service`, `workflow-sendemail.service`), `02.WorkflowTemplateDetail`, mọi workflow Doji đã cấu hình thông báo chung (xem R14). | P1 |
| C04-104 | FE RFA-B:U39 | Hồi quy conflict | Với config Doji, kiểm `workflow-rule-service` (chọn người duyệt FE): Doji hiện làm "661 dòng, `getWfSettingByWfRuleBase` song song.", nền làm "1385 dòng (khác 1448 dòng), thêm `resolveApproversOfMatchedRules`, `principalOtherHODs`, `handleGetPrincipalsEform`,…". Kết quả đúng theo SRS sau khi chốt cách xử lý. | P1 |
| C04-105 | FE RFA-B:U39 | Hồi quy chéo | Test lại: Chọn người duyệt khi tạo phiếu (`00.RFADetail`), bước dùng `otherHODs`, `directManager`, `headOfDepartment`, quy tắc `rule`. Tùy biến Doji trong file này sẽ bị ghi đè. | P1 |
| C04-106 | FE RFA-B:U40 | Hồi quy | `workflow-actions-service` với config Doji: Nút hành động duyệt/trả lại gọi service này. | P2 |
| C04-107 | FE RFA-B:U41 | Hồi quy | `workflow-task` (model/service) với config Doji: Hội đồng biểu quyết, `WorkflowActionModal`, sơ đồ tiến trình. | P2 |
| C04-108 | FE RFA-B:U43 | Hồi quy | `func-config` (cấu hình hành động eForm) với config Doji: Hành động eForm sau duyệt (`ConfigEformActionModal`). | P2 |
| C04-109 | FE RFA-B:R02 | Xác nhận phần bị mất | Dựng Excel ở trình duyệt cho 5 báo cáo: Doji không còn phụ thuộc. Mất: Tùy biến định dạng Excel ở FE, xuất tức thời không phụ thuộc BE. | P2 |
| C04-110 | FE RFA-B:R07 | Xác nhận phần bị mất | Hiển thị `actDescription` sau `RECALL_TASK` (#97311): Doji không còn phụ thuộc. Mất: Mô tả lý do thu hồi task không hiện ở sơ đồ. | P2 |
| C04-111 | FE RFA-B:R10 | Xác nhận phần bị mất | Modal `StepJumpSetting` (`jumpSetting_approved/returned`): Doji không còn phụ thuộc. Mất: Doji không mất gì ở v3.0.1; `jumpSetting_*` không tự chuyển sang `stepJumpRules`. | P2 |
| C04-112 | FE RFA-B:R11 | Xác nhận phần bị mất | Modal `StepJumpSettingStartWf`: Doji không còn phụ thuộc. Mất: Admin không còn mở được màn thiết lập nhảy bước khi bắt đầu quy trình; dữ liệu `jumpSetting_*` đã lưu vẫn được BE `workflow-start.service` đọc. | P2 |
| C04-113 | FE RFA-B:R12 | Xác nhận phần bị mất | Modal "Cấu hình nút" `ButtonWorkflowConfigModal`: Doji không còn phụ thuộc. Mất: Giao diện riêng; dữ liệu `buttonLabelSetting.labelButton_*` giữ nguyên. | P2 |
| C04-114 | FE Settings/Admin:N-43 | Cờ tắt | Loại yêu cầu: tự phê duyệt yêu cầu hủy: tắt (Cờ `autoApproveRequestToCancel` nullable theo từng loại; BE `workflow-cancel.service` đọc. Mặc định rỗng là…). Hành vi giống Doji hiện tại. | P2 |
| C04-115 | FE Settings/Admin:N-43 | Cờ bật | Loại yêu cầu: tự phê duyệt yêu cầu hủy: bật. Tính năng mới chạy đúng, không ảnh hưởng chức năng khác. Thêm trường entity request-type. | P2 |
| C04-116 | FE Settings/Admin:N-44 | Hồi quy | Tự động hủy: gỡ bước không còn thuộc quy trình: Đổi hành vi giao diện cấu hình. | P1 |
| C04-117 | FE Settings/Admin:N-53 | Hồi quy | Quy trình: dừng/chuyển hoạt động/xóa, tab General (category bắt buộc): Đổi luồng nghiệp vụ, đổi API; quy trình Doji chưa có `category` phải chọn khi lưu lại; thêm trường (`customStatus`, `apiStarts`, `apiCancels`). | P1 |
| C04-118 | FE Settings/Admin:N-54 | Hồi quy | Quy trình: thông báo tách theo sự kiện (11 khóa): Đổi schema cấu hình quy trình (JSON `notification`); quy trình Doji đang cấu hình khóa cũ sẽ mất thông báo cho đến khi cấu hình lại (cần script chuyển khóa). | P1 |
| C04-119 | FE Settings/Admin:N-55 | Hồi quy | Quy trình: danh sách trường/bước lỗi khi lưu: Đổi giao diện. | P1 |
| C04-120 | FE Settings/Admin:N-57 | Hồi quy | Quy tắc nghiệp vụ: bắt buộc quy trình, kiểu DATETIMEORIGIN/DEPARTMENT: Đổi luồng nhập; quy tắc Doji thiếu quy trình có thể không lưu lại được. | P1 |
| C04-121 | FE Settings/Admin:U-11 | Hồi quy conflict | Với config Doji, kiểm Mẫu email quy trình: Doji hiện làm "Mã mẫu `TASK_RECALL`.", nền làm "Mã `TASK_REVOKE` (`workflow-revoke.service`), thêm `title`, `message`, `notificationType`.". Kết quả đúng theo SRS sau khi chốt cách xử lý. | P1 |
| C04-122 | FE Settings/Admin:U-11 | Hồi quy chéo | Test lại: Thu hồi tờ trình và email thu hồi, `workflow-sendemail.service`. | P1 |
| C04-123 | FE Settings/Admin:U-12 | Hồi quy conflict | Với config Doji, kiểm Cấu hình quy trình - chi tiết: Doji hiện làm "Nút Nhân bản inline, trường Tổ chức/Trạng thái, thông báo khóa chung `allowNotifyPeopleOrGroup`.", nền làm "Dropdown Nhân bản/Dừng/Chuyển hoạt động/Xóa, bỏ pnl/status, `category` bắt buộc, 11 khóa thông báo theo sự kiện.". Kết quả đúng theo SRS sau khi chốt cách xử lý. | P1 |
| C04-124 | FE Settings/Admin:U-12 | Hồi quy chéo | Test lại: `workflow-sendemail/approve/reject/cancel.service`, `WorkflowConfig`, tạo tờ trình chọn quy trình theo nhóm yêu cầu. | P1 |
| C04-125 | FE Settings/Admin:R-03 | Xác nhận phần bị mất | Đặt trưởng phòng bằng nút `markAsHOD` và cờ `DISABLE_UPDATE_HOD_ORCHART`: Doji không còn phụ thuộc. Mất: Nút đặt trưởng phòng nhanh; cờ mất tác dụng. | P2 |
| C04-126 | FE Settings/Admin:R-15 | Xác nhận phần bị mất | Quy trình: cột/bộ lọc `pnl`, Trạng thái, `allowNotifyPeopleOrGroup`: Doji không còn phụ thuộc. Mất: Cột/lọc `pnl`; cấu hình thông báo khóa cũ mất hiệu lực ở BE v3.0.1. | P2 |

### 3.11. Phiếu RFA: chi tiết, tạo, nhân bản, chia sẻ, liên kết

| Mã ca | Mục | Loại | Ca test | Ưu tiên |
|---|---|---|---|---|
| C07-001 | BE Core:N23 | Hồi quy | Lịch sử và gợi ý tìm kiếm gần đây: Thêm route và entity, Doji không gọi. | P1 |
| C07-002 | BE Core:N47 | Hồi quy | Kiểm quyền mục liên quan (related-items): Thêm route; entity setting có thêm trường bắt buộc, bản ghi cũ của Doji chưa có (xem U30, U38). | P1 |
| C07-003 | BE Core:U25 | Hồi quy conflict | Với config Doji, kiểm Pipe và interceptor chung: Doji hiện làm "Joi validation trả `details`; interceptor lỗi cũ.", nền làm "Theo bảng: `JoiValidationPipe` bỏ `details`, `ErrorInterceptor` gộp message, `TransformInterceptor` log `StartAPI` và…". Kết quả đúng theo SRS sau khi chốt cách xử lý. | P1 |
| C07-004 | BE Core:U25 | Hồi quy chéo | Test lại: Màn hiển thị lỗi validate form; log dung lượng lớn; mọi API trả lỗi 4xx. | P1 |
| C07-005 | BE Core:U38 | Hồi quy | `HEALTHCHECK` và cache `related-items/settings` với config Doji: Màn mục liên quan, `related-items/settings`, giám sát healthcheck của load balancer. | P2 |
| C07-006 | BE Core:R10 | Xác nhận phần bị mất | `RelatedItemEntity.autoCreate` và hiển thị trạng thái RFA ở mục liên quan: Doji không còn phụ thuộc. Mất: Mất đánh dấu mục liên quan tự tạo và hiển thị trạng thái RFA ở mục liên quan. | P2 |
| C07-007 | BE RFA:N8 | Cờ tắt | Phiếu mua sắm VPP / thanh toán / hoàn ứng: tắt (AppSetting `ID_REQUEST_TYPE_STATIONERY_ORDER`, `ID_REQUEST_TYPE_ADVANCE` (không cấu hình = không áp dụng);…). Hành vi giống Doji hiện tại. | P2 |
| C07-008 | BE RFA:N8 | Cờ bật | Phiếu mua sắm VPP / thanh toán / hoàn ứng: bật. Tính năng mới chạy đúng, không ảnh hưởng chức năng khác. Thêm cột `paymentStatus`, `hasOrderStationery` (optional) và route. Doji không cấu hình id loại phiếu thì… | P2 |
| C07-009 | BE RFA:N25 | Hồi quy | Theo dõi người đã xem phiếu: Thêm route và field phiếu (optional); danh sách phiếu gộp thêm dữ liệu này. | P1 |
| C07-010 | BE RFA:N35 | Cờ tắt | Job `alert-request-advance`: tắt (Cron `EVERY_DAY_AT_7AM` luôn đăng ký; chỉ chạy khi hôm nay có `WorkShift`; dùng `DAY_ALERT_REQUEST_ADVANCE`…). Hành vi giống Doji hiện tại. | P2 |
| C07-011 | BE RFA:N35 | Cờ bật | Job `alert-request-advance`: bật. Tính năng mới chạy đúng, không ảnh hưởng chức năng khác. Thêm job; Doji không có loại phiếu hoàn ứng cấu hình thì gần như không tác dụng. | P2 |
| C07-012 | BE RFA:N38 | Hồi quy | Job `update-user-handle-request`: Thêm job; ghi lại `currentHandler/processedBy` toàn bộ phiếu trong cửa sổ ngày. Tab Đang/Đã xử lý của danh sách phiếu (U14) phụ thuộc dữ liệu này. | P1 |
| C07-013 | BE RFA:U14 | Hồi quy conflict | Với config Doji, kiểm Danh sách phiếu (`request.dal`): Doji hiện làm "Doji lọc theo cách cũ, có `collation vi`.", nền làm "Thêm `buildGetMyRequestsQuery`, `handleGetQueryTypeDocument`, `cleanProjection`, `mergeUsersViewedToRequests`; một số…". Kết quả đúng theo SRS sau khi chốt cách xử lý. | P1 |
| C07-014 | BE RFA:U14 | Hồi quy chéo | Test lại: Tab Đang/Đã xử lý phụ thuộc job N38 phải chạy trước. Test mọi danh sách phiếu, sắp xếp tiếng Việt, tìm kiếm. | P1 |
| C07-015 | BE RFA:U22 | Hồi quy | Bình luận với config Doji: Test bình luận, đếm bình luận trên chi tiết phiếu. | P2 |
| C07-016 | BE RFA:U24 | Hồi quy conflict | Với config Doji, kiểm Sinh mã phiếu `generateCode` / nhân bản: Doji hiện làm "Biến `[region]` lấy `requestedDepartment.regionCode` (Doji dòng 1312).", nền làm "v3.0.1 lấy `requestedDepartment.otherCode` (dòng 2224); thêm `pickAdditionalForGenCode`; clone cần `options`.". Kết quả đúng theo SRS sau khi chốt cách xử lý. | P1 |
| C07-017 | BE RFA:U24 | Hồi quy chéo | Test lại: Mọi loại phiếu Doji có mẫu mã chứa `[region]` sẽ sinh mã khác (có thể trùng/lệch số thứ tự). Test tạo phiếu, nhân bản, tạo bản sao, tờ trình liên thông. | P1 |
| C07-018 | BE RFA:R3 | Xác nhận phần bị mất | Chuỗi phiếu liên kết tổ tiên `idsRelatedItems`: Doji không còn phụ thuộc. Mất: Phiếu liên kết mới không còn lưu chuỗi tổ tiên; dữ liệu `idsRelatedItems` cũ vẫn nằm trong DB nhưng không dùng. Tính năng liên kết do Doji bổ sung (ticket 92935) có thể bị ảnh… | P2 |
| C07-019 | FE Core:N16 | Hồi quy | AccessRequestModal: Chưa nối nên chưa ảnh hưởng. | P1 |
| C07-020 | FE Core:U20 | Hồi quy conflict | Với config Doji, kiểm Comment: Doji hiện làm "`requiredContent` không mặc định, báo `message.error`, loading #91985.", nền làm "`requiredContent` mặc định `true` (Input.tsx:45), `appName` bắt buộc (Doji có 5 chỗ dùng Comment), lỗi inline, sanitize…". Kết quả đúng theo SRS sau khi chốt cách xử lý. | P1 |
| C07-021 | FE Core:U20 | Hồi quy chéo | Test lại: Tab trao đổi/bình luận phiếu RFA, gửi kèm tệp. | P1 |
| C07-022 | FE Core:U21 | Hồi quy conflict | Với config Doji, kiểm RelatedItem: Doji hiện làm "Không `appName`; hiển thị trạng thái và khóa xóa theo Bug 92430.", nền làm "`appName` bắt buộc (RelatedItem.tsx:113), kiểm quyền qua `relatedItemService.checkPermission`, thêm `ECM/ECM_TL`; mất…". Kết quả đúng theo SRS sau khi chốt cách xử lý. | P1 |
| C07-023 | FE Core:U21 | Hồi quy chéo | Test lại: `RFARelatedItems`, thêm/xóa phiếu liên quan, tải tất cả. | P1 |
| C07-024 | FE Core:R11 | Xác nhận phần bị mất | Khóa xóa phiếu liên quan tự tạo: Doji không còn phụ thuộc. Mất: Không còn chặn xóa phiếu tự tạo; cột/field `autoCreate` ở BE nền mới. | P2 |
| C07-025 | FE RFA-A:N09 | Hồi quy | Danh sách phiếu dành cho PM: Nếu về sau gắn route: thêm route/màn hình mới; ở v3.0.1 không tác động tới Doji. | P1 |
| C07-026 | FE RFA-A:N12 | Cờ tắt | Cột "Chia sẻ bởi tôi / cho tôi": tắt (Cột tùy cấu hình danh sách (`colValues`); chỉ hiện khi listing config khai báo cột.). Hành vi giống Doji hiện tại. | P2 |
| C07-027 | FE RFA-A:N12 | Cờ bật | Cột "Chia sẻ bởi tôi / cho tôi": bật. Tính năng mới chạy đúng, không ảnh hưởng chức năng khác. Không áp dụng; nhưng cần thêm cột vào listing config nếu muốn dùng. | P2 |
| C07-028 | FE RFA-A:N25 | Cờ tắt | Cảnh báo cho kế toán; ẩn lỗi chi tiết: tắt (`OBJECT_MESSAGE_WARNINIG_ACCOUNTANT` (object, mặc định rỗng thì không hiện); `HIDDEN_DETAIL_ERROR_MESSAGE`…). Hành vi giống Doji hiện tại. | P2 |
| C07-029 | FE RFA-A:N25 | Cờ bật | Cảnh báo cho kế toán; ẩn lỗi chi tiết: bật. Tính năng mới chạy đúng, không ảnh hưởng chức năng khác. Không áp dụng. | P2 |
| C07-030 | FE RFA-A:N33 | Hồi quy | Ghi nhận "đã đọc", chữ đậm cho phiếu chưa đọc: Thêm API/ghi nhận trên entity request (mảng người đã xem) và đổi giao diện danh sách. | P1 |
| C07-031 | FE RFA-A:N34 | Hồi quy | Chia sẻ tới phiếu liên quan, có thanh tiến độ: Đổi luồng chia sẻ; cần API BE `shareToRelatedItems`. | P1 |
| C07-032 | FE RFA-A:N37 | Cờ tắt | Ẩn trường nhạy cảm trong lịch sử theo người xem: tắt (`buildFieldSecurityMap` + `visibleByExpression` (cấu hình trên trường eForm); trường không khai báo thì hiện…). Hành vi giống Doji hiện tại. | P2 |
| C07-033 | FE RFA-A:N37 | Cờ bật | Ẩn trường nhạy cảm trong lịch sử theo người xem: bật. Tính năng mới chạy đúng, không ảnh hưởng chức năng khác. Không áp dụng. | P2 |
| C07-034 | FE RFA-A:U10 | Hồi quy | Chia sẻ phiếu với config Doji: `SharedModal.tsx`, `ShareCard.tsx`, `requestService.shareToRelatedItems`. | P2 |
| C07-035 | FE RFA-A:U11 | Hồi quy | Thẻ Chia sẻ trong chi tiết với config Doji: `ShareCard.tsx` và gỡ người chia sẻ. | P2 |
| C07-036 | FE RFA-A:U12 | Hồi quy | Hộp thoại URL phiếu với config Doji: `ShowURLModal.tsx`; nút copy link ở danh sách (N17). | P2 |
| C07-037 | FE RFA-A:U13 | Hồi quy conflict | Với config Doji, kiểm Phiếu không đủ quyền / chi tiết phiếu liên quan: Doji hiện làm "Link DMS dựng từ `sp.webUrl/default.aspx?url=/dms/detail/:id`.", nền làm "Link DMS = `relatedItemSettings[DMS].detailUrl` + `?url=/dms/detail/:id`; báo "Item không tồn tại".". Kết quả đúng theo SRS sau khi chốt cách xử lý. | P1 |
| C07-038 | FE RFA-A:U13 | Hồi quy chéo | Test lại: `01.DetailWithoutPermission.tsx`, `RelatedItemDetail.tsx`; cần cấu hình `relatedItemSettings` loại DMS có `detailUrl`, thiếu thì link DMS hỏng. | P1 |
| C07-039 | FE RFA-A:U17 | Hồi quy conflict | Với config Doji, kiểm Tạo/gửi phiếu (`RFADetail`): Doji hiện làm "Thông điệp lỗi `require-*`; `startWorkflow(id, rfaRelatedItemsId)` gộp xử lý; nhánh `cancelByJob` giữ `breakPermission`.", nền làm "Thông điệp lỗi `fields-error-*` theo trường; thêm `PermissionFilteredReferenceService`, `applySysAdminConfigOverrides`;…". Kết quả đúng theo SRS sau khi chốt cách xử lý. | P1 |
| C07-040 | FE RFA-A:U17 | Hồi quy chéo | Test lại: `00.RFADetail.tsx`, `ActionBar.tsx` (dòng ~2083, 2132), mobile `00.RFAMobileDetail.tsx` (~2298); khóa i18n `require-*` đổi sang `fields-error-*` (bản dịch Doji tùy biến sẽ không khớp); toàn bộ luồng… | P1 |
| C07-041 | FE RFA-A:U18 | Hồi quy | Lịch sử hoạt động với config Doji: `RFATabHistoryDetail.tsx`, `field-security.ts`, `ActivityLogFilter`, `ActivityRFADetail`. | P2 |
| C07-042 | FE RFA-A:U20 | Hồi quy | Mở phiếu từ URL `itemId` với config Doji: `01.RFAList.tsx`; link thông báo/mail mở phiếu theo `itemId`; màn hình nào dùng `item1` ngay sau mở. | P2 |
| C07-043 | FE RFA-A:U24 | Hồi quy | Tìm kiếm phiếu (`SearchList`) với config Doji: `07.search/01.SearchList.tsx`; `ENABLE_RFA_SEARCH`; `DISABLE_REQUEST_ACCESS_RFA`; xuất Excel. | P2 |
| C07-044 | FE RFA-A:U28 | Hồi quy | Chi tiết Mobile (`RFAMobileDetail`) với config Doji: `00.RFAMobileDetail.tsx`; quyền admin RFA trên mobile; loại phiếu có `hideFromSelectList`. | P2 |
| C07-045 | FE RFA-A:R01 | Xác nhận phần bị mất | Bản chi tiết phiếu cũ (`RFADetailOldVersion`): Doji không còn phụ thuộc. Mất: Màn chi tiết phiên bản cũ nếu Doji đang dùng. | P2 |
| C07-046 | FE RFA-B:N11 | Hồi quy | Modal Nhân bản / Create a copy (3 card): Đổi giao diện cấu hình tích hợp liên thông; dữ liệu cấu hình bước giữ cấu trúc cũ (suy luận). | P1 |
| C07-047 | FE RFA-B:U04 | Hồi quy conflict | Với config Doji, kiểm Trạng thái phiếu: Doji hiện làm "Cột Loại yêu cầu, Excel FE, biểu đồ có `CancelledInProcessRequest` ở filter.", nền làm "Thêm cột Nhóm yêu cầu, xuất qua `exportDataStatusReport` (`export-data-status-report`) kèm `columnKeys`, biểu đồ thêm…". Kết quả đúng theo SRS sau khi chốt cách xử lý. | P1 |
| C07-048 | FE RFA-B:U04 | Hồi quy chéo | Test lại: `StatusReport`, `RequestStatusChart` (vẫn dựng Excel FE), lọc theo trạng thái. | P1 |
| C07-049 | FE RFA-B:U34 | Hồi quy | Bình luận (RFAComment) với config Doji: Tab bình luận chi tiết phiếu, đếm số comment. | P2 |
| C07-050 | FE RFA-B:U44 | Hồi quy conflict | Với config Doji, kiểm `request-service` (phần đã có): Doji hiện làm "2126 dòng; mã merge field chữ ký theo `EXPORT_EFORM_MERGE_FIELD_CONFIG` và `stepName`.", nền làm "2508 dòng (khác 822 dòng); khóa merge field dùng `uuidStep` trước `stepOrigin` (request-service.ts:1277,…". Kết quả đúng theo SRS sau khi chốt cách xử lý. | P1 |
| C07-051 | FE RFA-B:U44 | Hồi quy chéo | Test lại: Xuất PDF/in phiếu có chữ ký theo bước, mẫu eForm Doji dùng merge field `sign_step_N`, xuất lịch sử duyệt, `usersViewed`, `paymentStatus`, `updatePositionSign`. | P1 |
| C07-052 | FE Settings/Admin:U-04 | Hồi quy conflict | Với config Doji, kiểm Nhóm - danh sách và chi tiết: Doji hiện làm "Dùng `displayName` làm mô tả, URL `/rfa/settings/groups`, ListingConfig theo pathName cũ.", nền làm "Thêm `description`, `departments`, `app[]`, `unsignedName`, URL `/admin/groups`.". Kết quả đúng theo SRS sau khi chốt cách xử lý. | P1 |
| C07-053 | FE Settings/Admin:U-04 | Hồi quy chéo | Test lại: Chọn nhóm trong PeoplePicker, quy trình chọn nhóm, ImportExcel nhóm, `groupService`. | P1 |
| C07-054 | FE Settings/Admin:U-05 | Hồi quy conflict | Với config Doji, kiểm Người dùng - danh sách và chi tiết: Doji hiện làm "`02.UserDetail` tại `/rfa/settings/users`, gán role trực tiếp, nút thêm user draft, modal CMC.", nền làm "Viết lại `03.UserDetail` tại `/admin/users`, `userService.addUser/updateUser`, `addUser` tự thêm nhóm tự sinh của phòng…". Kết quả đúng theo SRS sau khi chốt cách xử lý. | P1 |
| C07-055 | FE Settings/Admin:U-05 | Hồi quy chéo | Test lại: Đăng nhập lần đầu/đồng bộ AD, xuất Excel user, người duyệt thay thế (`secretaries`), nhóm tự sinh `allUserGroup`. | P1 |
| C07-056 | FE Settings/Admin:U-06 | Hồi quy | Phân quyền (Roles) - chi tiết với config Doji: `roles.service`, `canAccessAny`, báo cáo KPI/công tác/IT ticket lọc theo đơn vị, RoleList. | P2 |
| C07-057 | FE Settings/Admin:U-07 | Hồi quy | Phân quyền - Lịch sử với config Doji: `audit.controller`, RoleList. | P2 |

### 3.12. Danh sách, tìm kiếm, todo, sidebar, mobile

| Mã ca | Mục | Loại | Ca test | Ưu tiên |
|---|---|---|---|---|
| C08-001 | BE Core:N22 | Cờ tắt | Tìm kiếm toàn văn Elasticsearch và log ES: tắt (Env `ELASTIC_SEARCH_URL`; không đặt thì module và `ElasticSearchController` không nạp, `AttachmentService`…). Hành vi giống Doji hiện tại. | P2 |
| C08-002 | BE Core:N22 | Cờ bật | Tìm kiếm toàn văn Elasticsearch và log ES: bật. Tính năng mới chạy đúng, không ảnh hưởng chức năng khác. Không áp dụng khi không đặt. Nếu bật: thêm tích hợp ES và entity `elastic-search-logs`. | P2 |
| C08-003 | BE Core:N25 | Hồi quy | Cấu hình danh sách (listing-config) ở core: Thêm quyền mới: role Doji phải được cấp 4 quyền ListingConfig nếu muốn dùng màn cấu hình. Các màn đã chuyển sang `assertCanView` giữ hành vi cũ nhờ quyền dự phòng (xem U9, U10). | P1 |
| C08-004 | BE Core:N26 | Hồi quy | Cấu hình hiển thị `view-configs` và menu `sidebar-configs`: Thêm entity `sidebar-configs`, `view-configs` và route mới; ghi menu không phân quyền (rủi ro bảo mật). Đổi giao diện menu chỉ khi FE mới đọc. | P1 |
| C08-005 | BE Core:N46 | Hồi quy | AppSetting công khai cho app mobile: Thêm route công khai và route mới (đổi route/API); không đổi luồng Doji. | P1 |
| C08-006 | BE Core:U13 | Hồi quy conflict | Với config Doji, kiểm Tìm kiếm người và nhóm (people-picker): Doji hiện làm "`PrincipalDAL.search` nhận `keyword, type, exclude, departmentCode`, sort theo `jobLevel` rồi `loginName`.", nền làm "Chữ ký mở rộng (`departmentCodes`, `limit`, `includes`, `includeDeleted`...), lookup thêm trường, bỏ sort `jobLevel` ở…". Kết quả đúng theo SRS sau khi chốt cách xử lý. | P1 |
| C08-007 | BE Core:U13 | Hồi quy chéo | Test lại: `principals/search`, `search-advance`; mọi people-picker ở RFA, DMS, AM (chọn người xử lý, người nhận). | P1 |
| C08-008 | BE RFA:N41 | Hồi quy | Tìm kiếm không dấu tiếng Việt ở BE: Đổi hành vi tìm kiếm: tìm theo từ khóa ở workflow-rule thành không phân biệt dấu. Doji không có các hàm này. | P1 |
| C08-009 | BE RFA:U13 | Hồi quy conflict | Với config Doji, kiểm Việc cần xử lý (todo) / Sắp tới / Giao việc: Doji hiện làm "Doji có `TodoType.Upcoming` và `buildUpcomingQuery`.", nền làm "v3.0.1 viết lại aggregate (`getUpComingTodo` trên bảng request, `buildTodoQuery(firstLoad)`, `TODO_CHECKER_STATUSES`).". Kết quả đúng theo SRS sau khi chốt cách xử lý. | P1 |
| C08-010 | BE RFA:U13 | Hồi quy chéo | Test lại: Test tab Todo, Sắp tới, Giao việc, `my-todo-tasks-home-page`, `POST /workflow-tasks/todo`, task hỗ trợ `originApprover`. Chưa đọc hết thân aggregate. | P1 |
| C08-011 | BE RFA:U15 | Hồi quy | Đếm badge sidebar với config Doji: Test badge sidebar, `count-sidebar` route, `listing-configs` (cùng tên bảng). | P2 |
| C08-012 | BE RFA:R8 | Xác nhận phần bị mất | `ListingConfigEntity` + controller trong lib RFA: Doji không còn phụ thuộc. Mất: Không mất dữ liệu (cùng bảng). Nếu Doji sửa entity riêng thì sửa đó mất. Chưa so từng field. | P2 |
| C08-013 | FE Core:N12 | Smoke | RecentSearch: không ảnh hưởng luồng Doji, chỉ cần smoke. | P3 |
| C08-014 | FE Core:N27 | Smoke | listingConfig/viewConfigs/sidebarConfig + ListingProvider: không ảnh hưởng luồng Doji, chỉ cần smoke. | P3 |
| C08-015 | FE Core:N29 | Smoke | Bảng ảo/kéo giãn cột (VirtualDefTable...): không ảnh hưởng luồng Doji, chỉ cần smoke. | P3 |
| C08-016 | FE Core:N30 | Hồi quy | Quick filter đầu bảng: Đổi giao diện danh sách RFA (bộ lọc nhanh). | P1 |
| C08-017 | FE Core:N39 | Cờ tắt | Shell: thu gọn sidebar trong iframe, chặn mobile, Module Federation: tắt (`initialCollapsed={window.top !== window.self}` cố định (không tắt). AppSetting `IS_BLOCK_MOBILE` mặc định…). Hành vi giống Doji hiện tại. | P2 |
| C08-018 | FE Core:N39 | Cờ bật | Shell: thu gọn sidebar trong iframe, chặn mobile, Module Federation: bật. Tính năng mới chạy đúng, không ảnh hưởng chức năng khác. Đổi giao diện: Doji chạy trong iframe SharePoint sẽ khởi động với sidebar/header thu gọn. | P2 |
| C08-019 | FE Core:U19 | Hồi quy conflict | Với config Doji, kiểm Avatar: Doji hiện làm "z-index popover 9999999999, union `DepartmentEntity`, `imageMobileService`.", nền làm "z-index 1060 `!important`, ảnh qua `useSpImageUrl` (BE core/sp-image) và `imageMobileService` vẫn còn…". Kết quả đúng theo SRS sau khi chốt cách xử lý. | P1 |
| C08-020 | FE Core:U19 | Hồi quy chéo | Test lại: Avatar trong danh sách, comment, people picker, đầu trang. | P1 |
| C08-021 | FE Core:U23 | Hồi quy | DefTable với config Doji: Mọi danh sách dùng DefTable (RFA list, todo, setting), độ rộng cột. | P2 |
| C08-022 | FE Core:U24 | Hồi quy | Sidebar core với config Doji: Sidebar RFA (`Sidebar.tsx`), thu gọn menu. | P2 |
| C08-023 | FE Core:U25 | Hồi quy conflict | Với config Doji, kiểm DropdownSelectField: Doji hiện làm "Namespace i18n `RFAS_TODO`.", nền làm "Namespace `RFA_DETAIL`, thêm `onSearchApi`, sắp theo `title`.". Kết quả đúng theo SRS sau khi chốt cách xử lý. | P1 |
| C08-024 | FE Core:U25 | Hồi quy chéo | Test lại: Dropdown có tìm kiếm trong bộ lọc/biểu mẫu, bản dịch nhãn. | P1 |
| C08-025 | FE Core:U26 | Hồi quy | customize-filter với config Doji: Bộ lọc danh sách RFA. | P2 |
| C08-026 | FE Core:R21 | Xác nhận phần bị mất | Avatar: union DepartmentEntity, displayName, imageMobileService: Doji không còn phụ thuộc. Mất: Union Department, `displayName`, z-index cũ. | P2 |
| C08-027 | FE RFA-A:N08 | Cờ tắt | Thẻ danh sách đề nghị mua VPP: tắt (`ID_REQUEST_TYPE_STATIONERY_ORDER` (id loại phiếu); mặc định rỗng thì thẻ không hiện. Nút "Tạo đơn đặt hàng"…). Hành vi giống Doji hiện tại. | P2 |
| C08-028 | FE RFA-A:N08 | Cờ bật | Thẻ danh sách đề nghị mua VPP: bật. Tính năng mới chạy đúng, không ảnh hưởng chức năng khác. Không áp dụng. | P2 |
| C08-029 | FE RFA-A:N10 | Hồi quy | Việc cần xử lý dành cho PM: Chỉ ảnh hưởng khi build chế độ remote app (thêm điểm expose cho app khác nhúng). Gọi `assignWorkflowTasks` và cấp/gỡ quyền thư mục RFA ở BE. | P1 |
| C08-030 | FE RFA-A:N11 | Hồi quy | Tìm kiếm dành cho PM: Không tác động Doji ở v3.0.1 vì không có đường vào. | P1 |
| C08-031 | FE RFA-A:N13 | Cờ tắt | Cột "Tình trạng thanh toán" có xác nhận: tắt (Cột `paymentStatus` chỉ dựng khi `colValues.paymentStatus` có trong listing config. Gọi…). Hành vi giống Doji hiện tại. | P2 |
| C08-032 | FE RFA-A:N13 | Cờ bật | Cột "Tình trạng thanh toán" có xác nhận: bật. Tính năng mới chạy đúng, không ảnh hưởng chức năng khác. Không áp dụng. | P2 |
| C08-033 | FE RFA-A:N15 | Cờ tắt | Danh sách nghỉ phép/OT/công tác: cột và loại cấu hình: tắt (Cột `shiffOff`, `absent_totalDate`, `reasonLeave` theo listing config; các key loại phiếu `OT_REQUEST_TYPE`,…). Hành vi giống Doji hiện tại. | P2 |
| C08-034 | FE RFA-A:N15 | Cờ bật | Danh sách nghỉ phép/OT/công tác: cột và loại cấu hình: bật. Tính năng mới chạy đúng, không ảnh hưởng chức năng khác. Không áp dụng. | P2 |
| C08-035 | FE RFA-A:N19 | Cờ tắt | Bộ lọc nhanh cấu hình được (QuickFilter): tắt (Mỗi ô ẩn bằng `LIST_PAGE_HIDDEN_{CATEGORY,REQUEST_TYPE,REQUESTED_DEPARTMENT,REQUESTED_STATUS,KEY_WORD}` (mặc…). Hành vi giống Doji hiện tại. | P2 |
| C08-036 | FE RFA-A:N19 | Cờ bật | Bộ lọc nhanh cấu hình được (QuickFilter): bật. Tính năng mới chạy đúng, không ảnh hưởng chức năng khác. Không áp dụng. | P2 |
| C08-037 | FE RFA-A:N20 | Cờ tắt | Sidebar động từ cấu hình: tắt (Gọi `sidebarConfigService.paginate({app: RFA})`; nếu không có bản ghi hoặc lỗi thì danh sách rỗng, vẫn dùng…). Hành vi giống Doji hiện tại. | P2 |
| C08-038 | FE RFA-A:N20 | Cờ bật | Sidebar động từ cấu hình: bật. Tính năng mới chạy đúng, không ảnh hưởng chức năng khác. Không áp dụng nếu không tạo bản ghi `SidebarConfig`. Cần BE v3.0.1 có entity/API `sidebar-config` (thêm… | P2 |
| C08-039 | FE RFA-A:N50 | Hồi quy | Icon lọc mới (Xóa lọc, Đóng bộ lọc): Đổi giao diện form lọc. | P1 |
| C08-040 | FE RFA-A:U15 | Hồi quy | Khung thông tin chung (`BriefAndTabs`) với config Doji: `01.BriefAndTabs.tsx`; chọn thể loại/loại phiếu ở form tạo; `hideExchangeTab`. | P2 |
| C08-041 | FE RFA-A:U21 | Hồi quy | Danh sách: cấu hình cột ngày với config Doji: Cột ngày trong `RFAList` (cấu hình listing hiện hữu của Doji). Bảng đầu vào ghi sai (bản lập theo v2.0.16). | P2 |
| C08-042 | FE RFA-A:U22 | Hồi quy conflict | Với config Doji, kiểm Danh sách việc cần xử lý (todo): Doji hiện làm "`DataGrid`; tick bằng `ACTIVE_CHECKBOX_TODO`.", nền làm "`DefTable`; `ACTIVE_CHECKBOX_TODO` không còn được đọc trong v3.0.1; tick theo `SHOW_TABLE_CHECKBOX_FOR_PATHS` và…". Kết quả đúng theo SRS sau khi chốt cách xử lý. | P1 |
| C08-043 | FE RFA-A:U22 | Hồi quy chéo | Test lại: `02.todo/01.RFATodoList.tsx`, `06.ExportExcelButton`, duyệt hàng loạt; Doji phải đổi cấu hình `ACTIVE_CHECKBOX_TODO` sang hai key mới. | P1 |
| C08-044 | FE RFA-A:U30 | Hồi quy | iPad: danh sách (`RFAListTPBank`) với config Doji: `11.ipad-version/03.Lists/RFAListTPBank.tsx`; chỉ lệch kiểu hiển thị thông báo. | P2 |
| C08-045 | FE RFA-A:R02 | Xác nhận phần bị mất | Danh sách/bộ lọc phiên bản cũ: Doji không còn phụ thuộc. Mất: Danh sách bản cũ nếu có route trỏ tới. | P2 |
| C08-046 | FE RFA-A:R03 | Xác nhận phần bị mất | Việc cần xử lý phiên bản cũ: Doji không còn phụ thuộc. Mất: Todo bản cũ nếu có route trỏ tới. | P2 |
| C08-047 | FE RFA-A:R10 | Xác nhận phần bị mất | Thanh tìm kiếm bật/tắt và ẩn bằng `HIDE_QUICK_SEARCH`: Doji không còn phụ thuộc. Mất: Biểu tượng kính lúp đóng/mở; công tắc ẩn ô tìm trong Header. | P2 |
| C08-048 | FE RFA-A:R12 | Xác nhận phần bị mất | Lưới Todo dạng `DataGrid`: Doji không còn phụ thuộc. Mất: Cột tick bật bằng `ACTIVE_CHECKBOX_TODO`; click cả dòng mở phiếu (chỉ còn link). | P2 |
| C08-049 | FE RFA-A:R13 | Xác nhận phần bị mất | Menu Sidebar "Trang chủ" và quyền `ManageOrganizationList`: Doji không còn phụ thuộc. Mất: Tên menu "Trang chủ"; các mục cài đặt/tổ chức trong Sidebar RFA (chuyển sang Admin). | P2 |
| C08-050 | FE RFA-B:N38 | Cờ tắt | Lọc tham chiếu theo quyền: tắt (`ReferenceData` và `PermissionFilteredReferenceService` chỉ lọc khi bản ghi có `permission`; rỗng thì hiển…). Hành vi giống Doji hiện tại. | P2 |
| C08-051 | FE RFA-B:N38 | Cờ bật | Lọc tham chiếu theo quyền: bật. Tính năng mới chạy đúng, không ảnh hưởng chức năng khác. Cần cột/quan hệ `permission` trên entity reference-data (`backend-core-entity` v3.0.1 có `permission`… | P2 |
| C08-052 | FE RFA-B:N43 | Cờ tắt | Cấu hình danh sách (listing-config) mở rộng: tắt (Các trường `ExportExcelType`, `quickFilterConfigs`, `showViewed`, `notShowSidebar`, `populateFields`,…). Hành vi giống Doji hiện tại. | P2 |
| C08-053 | FE RFA-B:N43 | Cờ bật | Cấu hình danh sách (listing-config) mở rộng: bật. Tính năng mới chạy đúng, không ảnh hưởng chức năng khác. Cấu hình listing của Doji không có trường mới nên giữ nguyên hành vi; dùng thì cần dữ liệu listing-config mới. | P2 |
| C08-054 | FE Settings/Admin:N-02 | Cờ tắt | Trang chủ Trung tâm quản trị: tắt (Thẻ lấy từ AppSetting `MANAGE_SECTION_LIST` (JSON), `ADMIN_PAGE_CONFIG`, `BACKGROUND_COLOR_ADMIN_PAGE`; thẻ…). Hành vi giống Doji hiện tại. | P2 |
| C08-055 | FE Settings/Admin:N-02 | Cờ bật | Trang chủ Trung tâm quản trị: bật. Tính năng mới chạy đúng, không ảnh hưởng chức năng khác. Đổi giao diện; Doji phải nhập JSON `MANAGE_SECTION_LIST` (mẫu trong `SampleData.tsx`). | P2 |
| C08-056 | FE Settings/Admin:N-06 | Hồi quy | Báo lỗi cấu hình khi JSON HOME sai: Đổi hành vi khi cấu hình sai; Doji phải có `HOME` JSON hợp lệ. | P1 |
| C08-057 | FE Settings/Admin:N-22 | Cờ tắt | Nhóm: ẩn nhóm tạo thủ công, cột Phân hệ: tắt (AppSetting `HIDE_GROUP_MANUAL_CREATED` (mặc định false là hiện); cột `app[]` và trường `description`,…). Hành vi giống Doji hiện tại. | P2 |
| C08-058 | FE Settings/Admin:N-22 | Cờ bật | Nhóm: ẩn nhóm tạo thủ công, cột Phân hệ: bật. Tính năng mới chạy đúng, không ảnh hưởng chức năng khác. Thêm trường entity group (`description`, `app`, `unsignedName`, `exceptation`). | P2 |
| C08-059 | FE Settings/Admin:N-31 | Hồi quy | Role: bảng mô tả quyền cơ bản: Đổi giao diện. | P1 |
| C08-060 | FE Settings/Admin:U-23 | Hồi quy conflict | Với config Doji, kiểm Sidebar Cài đặt RFA - cổng quyền: Doji hiện làm "Menu Org/User/Group, Dataroom chỉ sysadmin, handover `ManageHandOver`, không có `ManageOnLeave`.", nền làm "Org/User/Group trỏ `ADMIN_URLS`, Dataroom `ManageDataRoom`, handover thêm `CanAccessHandOver`, thêm `ManageOnLeave`,…". Kết quả đúng theo SRS sau khi chốt cách xử lý. | P1 |
| C08-061 | FE Settings/Admin:U-23 | Hồi quy chéo | Test lại: `Sidebar.tsx` RFA, RFA.tsx route gate, App.tsx `/admin/*`. | P1 |
| C08-062 | FE Settings/Admin:U-24 | Hồi quy | Trang chủ Home (portal) với config Doji: `Header`, `HomeContent`, `HomeContentOption2`, `APP_LINK_HOME_CUSTOM`. | P2 |
| C08-063 | FE Settings/Admin:U-26 | Hồi quy | Phân trang và lọc chung với config Doji: `RFAList`, `SLASummaryReport`, list cài đặt. | P2 |
| C08-064 | FE Settings/Admin:R-20 | Xác nhận phần bị mất | Home: đếm số liệu từng thẻ và banner cố định: Doji không còn phụ thuộc. Mất: Số liệu đếm trên từng thẻ trang chủ. | P2 |

### 3.13. Bàn giao và ủy quyền

| Mã ca | Mục | Loại | Ca test | Ưu tiên |
|---|---|---|---|---|
| C12-001 | BE RFA:N22 | Hồi quy | Hand-over-history: Thêm entity/collection mới; thêm route. Gắn với U18 (bàn giao viết lại). | P1 |
| C12-002 | BE RFA:N42 | Cờ tắt | Tab Todo ủy quyền theo bàn giao: tắt (Chỉ áp dụng khi FE gửi `filterValues.handoverFromUserId` hoặc `onlyFromPrincipalApprover` (validation…). Hành vi giống Doji hiện tại. | P2 |
| C12-003 | BE RFA:N42 | Cờ bật | Tab Todo ủy quyền theo bàn giao: bật. Tính năng mới chạy đúng, không ảnh hưởng chức năng khác. Không áp dụng. Cần FE v3.0.1 mới gửi tham số. | P2 |
| C12-004 | BE RFA:U18 | Hồi quy conflict | Với config Doji, kiểm Bàn giao công việc: Doji hiện làm "Entity `from`/`to` là `PrincipalEntity`, có `title`; controller 6 route.", nền làm "Viết lại: `from` là `UserEntity`, bỏ `title`/`to`, `reason` bắt buộc; 11 route mới; quyền `CanAccessHandOver`; có…". Kết quả đúng theo SRS sau khi chốt cách xử lý. | P1 |
| C12-005 | BE RFA:U18 | Hồi quy chéo | Test lại: Dữ liệu `hand-over` cũ (from là principal) cần migrate; `reason` bắt buộc làm bản ghi cũ không hợp lệ. Test màn bàn giao, `change-approver`, todo ủy quyền (N42), ủy quyền (U20). | P1 |
| C12-006 | BE RFA:U20 | Hồi quy | Ủy quyền phê duyệt với config Doji: Test ủy quyền phê duyệt, tìm việc ủy quyền. | P2 |
| C12-007 | FE RFA-A:N36 | Hồi quy | Tab Lịch sử: tải khi mở tab, nhãn bàn giao: Đổi giao diện tab lịch sử. | P1 |
| C12-008 | FE RFA-A:U27 | Hồi quy | Sidebar: nhóm "Bàn giao", nút Tạo mới với config Doji: `Sidebar.tsx`; role Doji có `ManageHandOver` vẫn thấy Bàn giao (điều kiện là OR); trang Bàn giao trong `RFA.tsx`. | P2 |
| C12-009 | FE RFA-B:N41 | Hồi quy | Service request/handover mở rộng: Thêm API BE v3.0.1; chỉ chạy khi màn gọi. | P1 |
| C12-010 | FE RFA-B:U11 | Hồi quy | Ủy quyền: danh sách và xuất Excel với config Doji: `01.WorkflowDelegation` xuất Excel. | P2 |
| C12-011 | FE RFA-B:U12 | Hồi quy | Ủy quyền: form tạo/sửa với config Doji: Tạo/sửa ủy quyền, `workflowDelegationSettingService`, quyền `CanDelegation`, lọc quy trình theo PnL. | P2 |
| C12-012 | FE RFA-B:U13 | Hồi quy | Ủy quyền: form lọc với config Doji: `03WorkflowDelegationFilterForm`. | P2 |
| C12-013 | FE RFA-B:U47 | Hồi quy conflict | Với config Doji, kiểm `hand-over` service: Doji hiện làm "`title`, `to` (hand-over.ts:7,15).", nền làm "Bỏ `title`, `to`, thêm `history` (HandoverHistoryEntity); thêm preview đổi người duyệt, đổi quy trình.". Kết quả đúng theo SRS sau khi chốt cách xử lý. | P1 |
| C12-014 | FE RFA-B:U47 | Hồi quy chéo | Test lại: Màn bàn giao, `hand-over-history`, API `/hand-over`. Dữ liệu `title`, `to` Doji dùng không còn trên model FE. | P1 |
| C12-015 | FE RFA-B:R08 | Xác nhận phần bị mất | Fallback `originalApprover = currentUser` khi ủy quyền: Doji không còn phụ thuộc. Mất: Không mất gì ở logic này; chỉ khác là thêm timeout 29999 ms. | P2 |
| C12-016 | FE RFA-B:R24 | Xác nhận phần bị mất | Trường `title`, `to` trên model bàn giao: Doji không còn phụ thuộc. Mất: Tiêu đề và người nhận bàn giao không còn trên model FE. | P2 |
| C12-017 | FE Settings/Admin:U-22 | Hồi quy conflict | Với config Doji, kiểm Bàn giao công việc (Handover): Doji hiện làm "`HandoverModal` tạo bản ghi from-to; entity `hand-over` có `from`, `to`, `title`, `reason`.", nền làm "4 tab, bàn giao tờ trình/quy trình/nhóm/role; entity `hand-over` chỉ còn `from`, `reason`, `to` chuyển sang…". Kết quả đúng theo SRS sau khi chốt cách xử lý. | P1 |
| C12-018 | FE Settings/Admin:U-22 | Hồi quy chéo | Test lại: `hand-over.controller` (15 endpoint), `change-approver`, `WorkflowActionModal` người thay thế, delegation. | P1 |
| C12-019 | FE Settings/Admin:R-19 | Xác nhận phần bị mất | Bàn giao: modal tạo nhanh from-to: Doji không còn phụ thuộc. Mất: Luồng tạo nhanh cặp from-to và dữ liệu `to` trên bản ghi `hand-over` cũ (v3.0.1 không còn field `to` ở entity). | P2 |

### 3.14. Đặt xe

| Mã ca | Mục | Loại | Ca test | Ưu tiên |
|---|---|---|---|---|
| C10-001 | BE RFA:N18 | Hồi quy | Quản lý Tài xế (`driver`): Thêm entity/collection mới `driver` (tự tạo, cần nhập dữ liệu tài xế), thêm route; liên quan U17 (xe tham chiếu tài xế). CRUD không kiểm quyền. | P1 |
| C10-002 | BE RFA:U17 | Hồi quy conflict | Với config Doji, kiểm Đặt xe: Doji hiện làm "`CarEntity.driver` là chuỗi, có `tel`, `email`; trùng lịch dùng `isSameOrBefore` (không cho đặt liền kề).", nền làm "`driver` là ManyToOne `DriverEntity`, bỏ `tel`/`email`; trùng lịch dùng `isBefore(..., 'minutes')` (cho phép liền kề);…". Kết quả đúng theo SRS sau khi chốt cách xử lý. | P1 |
| C10-003 | BE RFA:U17 | Hồi quy chéo | Test lại: Dữ liệu `car` cũ có `driver` là chuỗi phải migrate sang tham chiếu `driver` (cần thêm bản ghi tài xế, N18). Test đặt xe, booking-car, mail hủy phiếu (U9), `car.service` tìm theo `driver` (regex trên… | P1 |
| C10-004 | FE Core:R10 | Xác nhận phần bị mất | Nhãn trạng thái RFA/Đặt xe/Phòng họp ở Phiếu liên quan: Doji không còn phụ thuộc. Mất: Nhãn trạng thái đặt xe/phòng họp/archived ở phiếu liên quan. | P2 |
| C10-005 | FE RFA-A:N28 | Hồi quy | Kiểm tra tài xế trùng khi gửi phiếu đặt xe: Đổi luồng nghiệp vụ phiếu đặt xe (thêm API kiểm tra BE). | P1 |
| C10-006 | FE RFA-A:N40 | Hồi quy | Nút "Điều chỉnh" cho phiếu đặt xe: Dùng quyền AdminRFA sẵn có; đổi luồng nghiệp vụ phiếu xe (gửi lại quy trình). | P1 |
| C10-007 | FE RFA-B:N28 | Cờ tắt | Quản lý Lái xe: tắt (Route `RFA_CAR_SETTING_DRIVER_LIST` luôn đăng ký (CarRoutes.tsx:105); menu hiện theo…). Hành vi giống Doji hiện tại. | P2 |
| C10-008 | FE RFA-B:N28 | Cờ bật | Quản lý Lái xe: bật. Tính năng mới chạy đúng, không ảnh hưởng chức năng khác. Thêm entity `DriverEntity` (BE v3.0.1, Doji không có; cần migrate), thêm route và menu; quyền xem dùng chung… | P2 |
| C10-009 | FE RFA-B:N29 | Cờ tắt | Đổi tài xế theo chuyến: tắt (Modal nằm trong `DescriptionCard`, gọi `driverService` (`get-driver-can-change`, `check-exists-driver`);…). Hành vi giống Doji hiện tại. | P2 |
| C10-010 | FE RFA-B:N29 | Cờ bật | Đổi tài xế theo chuyến: bật. Tính năng mới chạy đúng, không ảnh hưởng chức năng khác. Cần entity Driver và API BE mới (thêm entity, đổi API); đổi giao diện thẻ xe. | P2 |
| C10-011 | FE RFA-B:N30 | Hồi quy | Chọn tài xế khi tạo xe; loại xe theo danh mục: Cần tạo danh mục dữ liệu "Danh sách loại xe" trong Doji, nếu thiếu thì ô chọn trống; `CarEntity.driver` đổi thành quan hệ DriverEntity (thêm cột, migrate); form phiếu đặt xe cần trường `loaixe`. | P1 |
| C10-012 | FE RFA-B:N31 | Cờ tắt | Menu chuyển nhanh Đặt xe và Phòng họp: tắt (Sidebar xe ẩn mục sang phòng họp khi `DISABLE_SIDEBAR_MEETINGROOM` bật (mặc định tắt nên hiện). Sidebar phòng…). Hành vi giống Doji hiện tại. | P2 |
| C10-013 | FE RFA-B:N31 | Cờ bật | Menu chuyển nhanh Đặt xe và Phòng họp: bật. Tính năng mới chạy đúng, không ảnh hưởng chức năng khác. Đổi giao diện: sidebar phòng họp luôn có mục sang Đặt xe dù Doji không dùng đặt xe. | P2 |
| C10-014 | FE RFA-B:N32 | Cờ tắt | Báo cáo đặt xe: tile theo `ENABLE_REPORTS_CAR_BOOKING`: tắt (AppSetting `ENABLE_REPORTS_CAR_BOOKING` phải là mảng URL (`Array.isArray`, BookingReport.tsx:22-25). Mặc định…). Hành vi giống Doji hiện tại. | P2 |
| C10-015 | FE RFA-B:N32 | Cờ bật | Báo cáo đặt xe: tile theo `ENABLE_REPORTS_CAR_BOOKING`: bật. Tính năng mới chạy đúng, không ảnh hưởng chức năng khác. Bắt buộc cấu hình setting này cho Doji (đúng định dạng mảng, không phải chuỗi JSON) nếu không báo cáo đặt xe… | P2 |
| C10-016 | FE RFA-B:U21 | Hồi quy conflict | Với config Doji, kiểm Danh sách xe (CarList, CarDetail, Filter): Doji hiện làm "Cột Tài khoản, populate `account`, `driver` là chuỗi, ảnh hiển thị trực tiếp.", nền làm "Populate `account`, `driver` (DriverEntity), chọn tài xế, ảnh qua `fileService.getBuffer`, cập nhật chỉ gửi `id` và…". Kết quả đúng theo SRS sau khi chốt cách xử lý. | P1 |
| C10-017 | FE RFA-B:U21 | Hồi quy chéo | Test lại: `CarList`, `CarDetail`, quản lý xe, API car. Cần dữ liệu Driver cho xe cũ, `CarEntity.email` không còn. | P1 |
| C10-018 | FE RFA-B:U22 | Hồi quy | Lịch xe tổng (BookingAll) với config Doji: `BookingAll`, mở phiếu theo `ITEM_ID`. Nếu Doji chưa đặt `NUMBER_DISPLAY_DATE_CAR` thì mặc định đổi từ 5 sang 3. | P2 |
| C10-019 | FE RFA-B:U23 | Hồi quy conflict | Với config Doji, kiểm Thẻ/chọn xe: Doji hiện làm "Ảnh URL, `driver` chuỗi, lọc theo form, có nút xóa từng khung giờ.", nền làm "Ảnh qua `fileService`, tài xế `fullName/phone` và đổi tài xế, `CarPicker` lọc `loaixe`, `FilterCar`…". Kết quả đúng theo SRS sau khi chốt cách xử lý. | P1 |
| C10-020 | FE RFA-B:U23 | Hồi quy chéo | Test lại: `CarCard`, `DescriptionCard`, `ModalCarPicker`, `FilterCar`, form phiếu đặt xe, `ModalTimeBooking`. | P1 |
| C10-021 | FE RFA-B:U24 | Hồi quy conflict | Với config Doji, kiểm Báo cáo đặt xe (Trạng thái xử lý, Đánh giá, Lịch): Doji hiện làm "Filter có ô "Đánh giá" (4 chỗ trong ReportProcessingStatusFilterForm), 4 tile cố định.", nền làm "Bỏ ô Đánh giá (không còn từ `evaluate`), filter Tailwind, tile theo `ENABLE_REPORTS_CAR_BOOKING`.". Kết quả đúng theo SRS sau khi chốt cách xử lý. | P1 |
| C10-022 | FE RFA-B:U24 | Hồi quy chéo | Test lại: `BookingReport`, `ReportProcessingStatus`, `ReportEvaluation`, `ReportSchedule`, setting `ENABLE_REPORTS_CAR_BOOKING`. | P1 |
| C10-023 | FE RFA-B:U25 | Hồi quy | Sidebar đặt xe với config Doji: `14.carbooking/Sidebar`, `01.settings/Sidebar`, quyền `checkPermissionViewSettingCar`. | P2 |
| C10-024 | FE RFA-B:R03 | Xác nhận phần bị mất | Bộ lọc "Đánh giá" của báo cáo đặt xe: Doji không còn phụ thuộc. Mất: Lọc báo cáo tình hình đặt xe theo đánh giá. | P2 |
| C10-025 | FE RFA-B:R04 | Xác nhận phần bị mất | Nút xóa từng khung giờ trong thẻ xe: Doji không còn phụ thuộc. Mất: Người dùng không xóa riêng từng khung giờ đã chọn ở thẻ xe. | P2 |
| C10-026 | FE RFA-B:R05 | Xác nhận phần bị mất | Cột "Tài khoản" trong danh sách xe: Doji không còn phụ thuộc. Mất: Không thấy tài khoản gán cho xe trong danh sách. | P2 |
| C10-027 | FE RFA-B:R20 | Xác nhận phần bị mất | Mở phiếu ở lịch xe/phòng bằng `newRFAModalRef.show()`: Doji không còn phụ thuộc. Mất: Cách mở modal chi tiết trực tiếp trên lịch. | P2 |
| C10-028 | FE RFA-B:R22 | Xác nhận phần bị mất | `FilterCar` gọi `handleFetchAPI` tự động: Doji không còn phụ thuộc. Mất: Lọc tự gọi API khi đổi điều kiện; luồng chọn xe phụ thuộc form phiếu. | P2 |
| C10-029 | FE RFA-B:R23 | Xác nhận phần bị mất | Trường `CarEntity.email`: Doji không còn phụ thuộc. Mất: Email xe không còn lưu/hiển thị, cột DB cũ mồ côi hoặc bị bỏ khi migrate. | P2 |

### 3.15. Phòng họp

| Mã ca | Mục | Loại | Ca test | Ưu tiên |
|---|---|---|---|---|
| C11-001 | BE Core:R14 | Xác nhận phần bị mất | Env `DATAROOM_APP_ENABLED` và seed chung RFA, DMS, AM trong core API: Doji không còn phụ thuộc. Mất: Mất seed DMS, AM tự chạy và cờ `DATAROOM_APP_ENABLED`; dữ liệu khởi tạo DMS, AM không còn được tạo. | P2 |
| C11-002 | BE RFA:U16 | Hồi quy conflict | Với config Doji, kiểm Đặt phòng họp: Doji hiện làm "`findRoomApproved` lọc lịch có `approved:true` (Doji dòng 174-190).", nền làm "Điều kiện `$elemMatch approved:true` bị comment, chỉ còn lịch sử dùng phòng không rỗng nên hiện cả lịch chưa duyệt…". Kết quả đúng theo SRS sau khi chốt cách xử lý. | P1 |
| C11-003 | BE RFA:U16 | Hồi quy chéo | Test lại: Test màn đặt phòng họp, lịch phòng, job `remind-meeting-schedule` (U29). Đây là lỗi hồi quy của v3.0.1 (lịch chưa duyệt vẫn hiện). | P1 |
| C11-004 | BE RFA:U29 | Hồi quy | Job `remind-meeting-schedule` với config Doji: Thời điểm nhắc có thể trễ tối đa 5 phút. Test nhắc lịch họp. | P2 |
| C11-005 | FE RFA-A:N06 | Cờ tắt | Đồng bộ tờ trình sang Dataroom: tắt (`CONFIG_UPLOAD_FILE_TO_DTR` (object điều kiện, đánh giá bằng `funcConfig.evaluateConfig`). Mặc định không cấu…). Hành vi giống Doji hiện tại. | P2 |
| C11-006 | FE RFA-A:N06 | Cờ bật | Đồng bộ tờ trình sang Dataroom: bật. Tính năng mới chạy đúng, không ảnh hưởng chức năng khác. Không áp dụng (tắt được). Nếu bật cần tích hợp Dataroom ở BE. | P2 |
| C11-007 | FE RFA-B:U26 | Hồi quy conflict | Với config Doji, kiểm Lịch phòng họp (MeetingRoomList): Doji hiện làm "Mở phiếu bằng `newRFAModalRef.show()`, `checkPermissionView`.", nền làm "Không còn `newRFAModalRef`; nạp `eFormService.paginate({request})` rồi gán `additional`; sắp phòng theo tên.". Kết quả đúng theo SRS sau khi chốt cách xử lý. | P1 |
| C11-008 | FE RFA-B:U26 | Hồi quy chéo | Test lại: `MeetingRoomList`, `RFADetail`, quyền xem phiếu. Doji dùng modal `newRFAModalRef`, v3.0.1 mở theo cách khác. | P1 |
| C11-009 | FE RFA-B:U27 | Hồi quy conflict | Với config Doji, kiểm Tạo phòng họp: Doji hiện làm "Upload ảnh qua SharePoint (`@pnp/sp`, `ensureFolder`).", nền làm "`fileService.upload` (`AppName.RFA`).". Kết quả đúng theo SRS sau khi chốt cách xử lý. | P1 |
| C11-010 | FE RFA-B:U27 | Hồi quy chéo | Test lại: `MeetingRoomCreateModal`, hiển thị ảnh phòng cũ đã lưu ở SharePoint (kiểm tra URL ảnh). | P1 |
| C11-011 | FE RFA-B:U28 | Hồi quy conflict | Với config Doji, kiểm Báo cáo phòng họp: Doji hiện làm "Lọc `requester` (1 người), đọc `request.additional` (ReportEvaluation.tsx:240).", nền làm "Lọc `requesters` (nhiều người), `cleanObject(filter)`, đọc `request.eForm[0]` (ReportEvaluation.tsx:260).". Kết quả đúng theo SRS sau khi chốt cách xử lý. | P1 |
| C11-012 | FE RFA-B:U28 | Hồi quy chéo | Test lại: `ReportProcessingStatus`, `ReportEvaluation`, `ReportMeeting`, API `getReportMeetingProcessingStatus` (tham số `requesters` cần BE v3.0.1). Dữ liệu cũ của Doji chỉ có trong `additional` thì báo cáo… | P1 |
| C11-013 | FE RFA-B:U29 | Hồi quy | Họp lặp với config Doji: `MeetingRepeatModal`, `MeetingTimeRange`, form đặt phòng. | P2 |
| C11-014 | FE Settings/Admin:N-56 | Cờ tắt | Cổng quyền menu Dataroom = ManageDataRoom: tắt (Menu: `(isSystemAdmin hoặc ManageDataRoom) và không bật DISABLE_DATAROOM_IN_SIDEBAR_SETTING` (cờ này Doji đã…). Hành vi giống Doji hiện tại. | P2 |
| C11-015 | FE Settings/Admin:N-56 | Cờ bật | Cổng quyền menu Dataroom = ManageDataRoom: bật. Tính năng mới chạy đúng, không ảnh hưởng chức năng khác. Đổi quyền: Doji chỉ cho sysadmin, v3.0.1 mở cho role có `ManageDataRoom`. | P2 |

### 3.16. Mượn trả tài liệu, DMS/ECM và tích hợp ngoài

| Mã ca | Mục | Loại | Ca test | Ưu tiên |
|---|---|---|---|---|
| C13-001 | BE Core:N19 | Cờ tắt | Tích hợp ECM (DMS v35) cho job: tắt (Controller `dmsv35-ecm-integration` gắn `@Job()` (header `x-internal-key` phải khớp env…). Hành vi giống Doji hiện tại. | P2 |
| C13-002 | BE Core:N19 | Cờ bật | Tích hợp ECM (DMS v35) cho job: bật. Tính năng mới chạy đúng, không ảnh hưởng chức năng khác. Thêm route nội bộ cho job, Doji không gọi. | P2 |
| C13-003 | BE Core:N34 | Hồi quy | Vai trò: lấy toàn bộ, import mới, xóa nhiều và quyền ECM: Thêm quyền ECM mới (thêm quyền, role Doji không cần cấp vì hoạt động theo OR với quyền cũ). `new-import-excel` có lỗi lọc role (xem U23). | P1 |
| C13-004 | BE Core:N41 | Cờ tắt | Kafka, Service Bus, hàng đợi tích hợp: tắt (Theo bảng: `ServiceBusModule` nạp khi có connection string; AppSetting…). Hành vi giống Doji hiện tại. | P2 |
| C13-005 | BE Core:N41 | Cờ bật | Kafka, Service Bus, hàng đợi tích hợp: bật. Tính năng mới chạy đúng, không ảnh hưởng chức năng khác. Nếu không cấu hình thì không chạy; chỉ thêm job và tích hợp khi bật (suy luận). | P2 |
| C13-006 | BE Core:U3 | Hồi quy | Khởi động API (`main.ts`) với config Doji: Gọi API từ FE khác miền; tải PDF theo Range; seed dữ liệu RFA/DMS/AM (xem R14); reverse proxy timeout. | P2 |
| C13-007 | BE Core:U8 | Hồi quy | Quyền ECM bổ sung cho CRUD vai trò, danh mục, mail với config Doji: Màn quản lý vai trò, danh mục, mẫu mail: kiểm role Doji không bị cấp nhầm quyền ECM. | P2 |
| C13-008 | BE RFA:N2 | Cờ tắt | Mượn / trả tài liệu: tắt (Chỉ kích hoạt khi bước workflow cấu hình `borrowedDocuments` và AppSetting `ECM_BORROWED_DOCUMENTS_PATH`;…). Hành vi giống Doji hiện tại. | P2 |
| C13-009 | BE RFA:N2 | Cờ bật | Mượn / trả tài liệu: bật. Tính năng mới chạy đúng, không ảnh hưởng chức năng khác. Thêm cột `documentBorrowStatus` (optional, không bắt buộc migrate), thêm route, tự tạo index Mongo trên… | P2 |
| C13-010 | BE RFA:N3 | Cờ tắt | Tích hợp API tự động theo hành động: tắt (`handleAutoIntegration` (workflow.service.ts) gom API từ AppSetting `API_CONFIG_WHEN_ACTION` cộng…). Hành vi giống Doji hiện tại. | P2 |
| C13-011 | BE RFA:N3 | Cờ bật | Tích hợp API tự động theo hành động: bật. Tính năng mới chạy đúng, không ảnh hưởng chức năng khác. Thêm job/tích hợp: nếu `API_CONFIG_WHEN_ACTION` của Doji có dữ liệu thì sẽ gọi cho mọi hành động. Cần rà biến… | P2 |
| C13-012 | BE RFA:N4 | Cờ tắt | Phiếu liên site (other-site): tắt (`create-rfa-from-rfa-other-site` có `@Permissions(RFAAdd)`; `sync-file-from-request-approved-other-site`…). Hành vi giống Doji hiện tại. | P2 |
| C13-013 | BE RFA:N4 | Cờ bật | Phiếu liên site (other-site): bật. Tính năng mới chạy đúng, không ảnh hưởng chức năng khác. Thêm route (một route không kiểm quyền). Doji không tạo phiếu liên site nên không bị ảnh hưởng nếu không cấu… | P2 |
| C13-014 | BE RFA:N5 | Cờ tắt | Hủy phiếu từ ECM + tờ trình tích hợp ECM: tắt (`cancel-by-ecm` và `create-rfa-integration` là `@Job` (chỉ job gọi); `delete-dms-from-rfa` không kiểm quyền.…). Hành vi giống Doji hiện tại. | P2 |
| C13-015 | BE RFA:N5 | Cờ bật | Hủy phiếu từ ECM + tờ trình tích hợp ECM: bật. Tính năng mới chạy đúng, không ảnh hưởng chức năng khác. Thêm route, một route xóa `dmsId` không kiểm quyền. Doji không bị ảnh hưởng nếu không có ECM gọi vào. | P2 |
| C13-016 | BE RFA:N24 | Hồi quy | Tờ trình liên thông + job `save-status-integration`: Thêm route công khai dùng secret hardcode (rủi ro bảo mật), thêm entity `IntegrationRequestEntity`, thêm job 2 giờ/lần. | P1 |
| C13-017 | BE RFA:N33 | Cờ tắt | Thông báo người duyệt qua Power Automate / ECM: tắt (Cờ `allowSendPowerAutomate`, `notiStepsPowerAutomate` trong notification setting; webhook…). Hành vi giống Doji hiện tại. | P2 |
| C13-018 | BE RFA:N33 | Cờ bật | Thông báo người duyệt qua Power Automate / ECM: bật. Tính năng mới chạy đúng, không ảnh hưởng chức năng khác. Không áp dụng. Cẩn thận nếu Doji đặt AppSetting này: email có thể bị thay bằng webhook. | P2 |
| C13-019 | BE RFA:N40 | Cờ tắt | Mapping giá trị eForm khi tạo hồ sơ DMS: tắt (`EformSetting.mappingRules` rỗng thì không map `issuingUnit`.). Hành vi giống Doji hiện tại. | P2 |
| C13-020 | BE RFA:N40 | Cờ bật | Mapping giá trị eForm khi tạo hồ sơ DMS: bật. Tính năng mới chạy đúng, không ảnh hưởng chức năng khác. Không áp dụng. Thêm field `mappingRules` (optional). | P2 |
| C13-021 | BE RFA:U5 | Hồi quy | Duyệt xong: tạo DMS + webhook với config Doji: Doji không dùng `embeddedDigitalSignature` thì y nguyên. Test duyệt bước cuối, `createDMSFromRFA`, webhook sau duyệt, phiếu có DMS (`dmsId`). | P2 |
| C13-022 | BE RFA:U12 | Hồi quy conflict | Với config Doji, kiểm Tạo hồ sơ DMS từ RFA (`createDMSFromRFA`): Doji hiện làm "Chỉ nhận `request`; file chính lấy từ `mainDocuments` (hoặc rỗng khi `disableMoveFile`).", nền làm "Nhận thêm `user` (chạy từ job); đính PDF ký (`exportPDFSign`) khi `ENABLE_SIGN_EXPORT`; map `issuingUnit`;…". Kết quả đúng theo SRS sau khi chốt cách xử lý. | P1 |
| C13-023 | BE RFA:U12 | Hồi quy chéo | Test lại: Khi `disableMoveFile` bật thì file đính kèm vào DMS đổi. Test duyệt xong tạo DMS (U5), `request.service.ts:1011`, job ký số tạo DMS (U30), `delete-dms-from-rfa`. | P1 |
| C13-024 | BE RFA:R9 | Xác nhận phần bị mất | Seed core/dms/am trong process api RFA: Doji không còn phụ thuộc. Mất: Khi chạy RFA độc lập, dữ liệu seed của core/dms/am không còn được seed từ pod RFA; phải đảm bảo core đã seed bởi dịch vụ khác. | P2 |
| C13-025 | FE Core:N36 | Hồi quy | Entity thông báo ECM/PM/Store, NotifyApp.ECM: Thêm i18n key mới nếu dùng `REMOVE_SHARE`/`NO_ACTION`. | P1 |
| C13-026 | FE Core:R03 | Xác nhận phần bị mất | Định tuyến đa phân hệ, điều hướng mặc định, trang demo: Doji không còn phụ thuộc. Mất: Toàn bộ phân hệ DMS, AM, HOME, TVTL, TVTL-TT cùng route; riêng 64 file ngoài RFA của Doji dùng `useBackendService`. | P2 |
| C13-027 | FE Core:R04 | Xác nhận phần bị mất | Xử lý link `url_redirect` của DMS: Doji không còn phụ thuộc. Mất: Link từ Outlook Web dạng `url_redirect` không còn được làm sạch. | P2 |
| C13-028 | FE RFA-A:N39 | Cờ tắt | Tạo phiếu liên thông và phiếu DMS từ RFA: tắt (`URL_DETAIL_RFA_OTHER` (mặc định rỗng); thông báo "Tạo phiếu DMS thành công" chỉ ở v3.0.1.). Hành vi giống Doji hiện tại. | P2 |
| C13-029 | FE RFA-A:N39 | Cờ bật | Tạo phiếu liên thông và phiếu DMS từ RFA: bật. Tính năng mới chạy đúng, không ảnh hưởng chức năng khác. Không áp dụng. | P2 |
| C13-030 | FE RFA-B:N12 | Cờ tắt | Cài đặt ECM theo bước: tắt (AppSetting `ENABLE_ECM_SETTINGS` (AppSettingCodeRFA), `getSettingAsBoolean` nên mặc định tắt (03.2:121, 901).). Hành vi giống Doji hiện tại. | P2 |
| C13-031 | FE RFA-B:N12 | Cờ bật | Cài đặt ECM theo bước: bật. Tính năng mới chạy đúng, không ảnh hưởng chức năng khác. Nếu bật: cần module ECM, `ecm.service` (Doji đã có ecm.service) và BE ECM; thêm cấu hình mượn/trả tài liệu. | P2 |
| C13-032 | FE RFA-B:N45 | Hồi quy | `DMSConfigLinkUrl`: Đổi route/liên kết: link DMS dạng `?url_redirect=` của Doji sẽ không còn chuyển hướng. | P1 |
| C13-033 | FE RFA-B:N46 | Hồi quy | Đếm tài liệu mượn cho dashboard sidebar: Chưa ảnh hưởng. | P1 |
| C13-034 | FE RFA-B:U31 | Hồi quy | DMS chi tiết, chia sẻ, giao việc với config Doji: `50.dms` (DMS Doji ở lib `@ngo/dms` riêng, cấu trúc khác). | P2 |
| C13-035 | FE Settings/Admin:U-14 | Hồi quy | Loại yêu cầu - Tạo DMS với config Doji: Tạo văn bản DMS khi tờ trình được duyệt. | P2 |

### 3.17. Báo cáo và dashboard

| Mã ca | Mục | Loại | Ca test | Ưu tiên |
|---|---|---|---|---|
| C09-001 | BE Core:N24 | Hồi quy | Xuất dữ liệu bất đồng bộ và mẫu Excel import chuẩn: Thêm route và entity mới; `upsert` không phân quyền (rủi ro bảo mật). Doji không gọi. | P1 |
| C09-002 | BE Core:U23 | Hồi quy conflict | Với config Doji, kiểm Import role (`new-import-excel`): Doji hiện làm "Doji chỉ có `import-excel-roles` cũ (role không đặt `type`).", nền làm "`new-import-excel` lưu `type: dataRole.type or 'rfa'` nhưng `getPermissions` của AuthGuard lọc `type: null` cho RFA nên…". Kết quả đúng theo SRS sau khi chốt cách xử lý. | P1 |
| C09-003 | BE Core:U23 | Hồi quy chéo | Test lại: Import và tạo role, kiểm tra quyền sau import, `roles/get-all-roles`. | P1 |
| C09-004 | BE Core:U37 | Hồi quy | Danh sách service export và `ServiceBase` với config Doji: Mọi service kế thừa `ServiceBase` ở RFA, DMS, AM (biên dịch, ghi đè trùng tên `findAll`). | P2 |
| C09-005 | BE Core:R16 | Xác nhận phần bị mất | Cấu hình `core-jobs` xuất ra `dist/core-jobs`: Doji không còn phụ thuộc. Mất: Mất việc chạy job cùng container bằng pm2; phải triển khai job bằng Dockerfile-job riêng. | P2 |
| C09-006 | BE RFA:N21 | Cờ tắt | Báo cáo mới + đồng bộ + xuất nền: tắt (Thêm `business-trip-report`, `kpi-evaluation-report`, `work-confirmation-report`, entity…). Hành vi giống Doji hiện tại. | P2 |
| C09-007 | BE RFA:N21 | Cờ bật | Báo cáo mới + đồng bộ + xuất nền: bật. Tính năng mới chạy đúng, không ảnh hưởng chức năng khác. Thêm entity/collection (4 collection báo cáo), thêm route báo cáo, thêm job. Quyền xem báo cáo mới cần cấp… | P2 |
| C09-008 | BE RFA:N34 | Cờ tắt | Job `export-data` (xuất Excel nền): tắt (Cron `EVERY_DAY_AT_MIDNIGHT` luôn đăng ký; thoát sớm nếu chưa có cấu hình/hàng đợi (`if (!config) return`).…). Hành vi giống Doji hiện tại. | P2 |
| C09-009 | BE RFA:N34 | Cờ bật | Job `export-data` (xuất Excel nền): bật. Tính năng mới chạy đúng, không ảnh hưởng chức năng khác. Thêm job; chỉ có tác dụng khi dùng xuất nền (N21). | P2 |
| C09-010 | BE RFA:N37 | Hồi quy | 3 job đồng bộ báo cáo: Thêm job chạy mỗi 12 giờ ghi vào 3 collection báo cáo mới; tốn tài nguyên. | P1 |
| C09-011 | BE RFA:U21 | Hồi quy | Báo cáo FA Control Sheet / SLA / trạng thái với config Doji: Test báo cáo FA Control Sheet, báo cáo trạng thái phiếu, SLA, xuất Excel lớn. | P2 |
| C09-012 | BE RFA:R5 | Xác nhận phần bị mất | Quyền báo cáo danh mục `ViewAllCategoryReport`, `ViewCategoryReport`: Doji không còn phụ thuộc. Mất: Bảng kiểm kê ghi role mất quyền là chưa chính xác: giá trị chuỗi quyền không đổi nên role đang gán vẫn truy cập được. Chỉ mất tên enum; code Doji tùy biến dùng tên cũ sẽ lỗi biên… | P2 |
| C09-013 | FE Core:N09 | Cờ tắt | ExportDataModal (xuất bất đồng bộ): tắt (AppSetting `LIMIT_COUNT_EXPORT_EXCEL` (số), mặc định 0: `count > limit` mở modal xuất job (Header RFA mount…). Hành vi giống Doji hiện tại. | P2 |
| C09-014 | FE Core:N09 | Cờ bật | ExportDataModal (xuất bất đồng bộ): bật. Tính năng mới chạy đúng, không ảnh hưởng chức năng khác. Đổi luồng nghiệp vụ xuất Excel (RFA list, todo, search) và thêm entity/job export-data ở BE. Doji phải đặt… | P2 |
| C09-015 | FE Core:N10 | Cờ tắt | Import Excel theo mẫu (ImportExcelModal, excelTemplateService): tắt (Không có cờ chung; mỗi màn tự dùng (9 file RFA gồm app settings, bilingual). Mẫu khai bằng AppSetting…). Hành vi giống Doji hiện tại. | P2 |
| C09-016 | FE Core:N10 | Cờ bật | Import Excel theo mẫu (ImportExcelModal, excelTemplateService): bật. Tính năng mới chạy đúng, không ảnh hưởng chức năng khác. Đổi giao diện/luồng import ở các màn cài đặt; cần BE excel-template và AppSetting mẫu. | P2 |
| C09-017 | FE Core:U10 | Hồi quy conflict | Với config Doji, kiểm Bảng JSON (Json.tsx, native-table, import-export): Doji hiện làm "Footer dùng `formatDecimalNumber(..., "0,0.[00]")`, `react-window`.", nền làm "`PAGE_SIZE = 15` (Json.tsx:82), `getMaxDecimalLength` (Json.tsx:141), Footer `numeral(...).format(... or '0,0')`,…". Kết quả đúng theo SRS sau khi chốt cách xử lý. | P1 |
| C09-018 | FE Core:U10 | Hồi quy chéo | Test lại: Bảng JSON trong eForm, nhập/xuất Excel bảng, dán user theo chunk, tổng cột. | P1 |
| C09-019 | FE Core:U16 | Hồi quy conflict | Với config Doji, kiểm PeoplePicker: Doji hiện làm "Có `showAllOrgchart`, query `$in`.", nền làm "Thêm `departmentCodes`, `principalIds`, `includeDeleted`, `maxCount`...; bỏ `showAllOrgchart`.". Kết quả đúng theo SRS sau khi chốt cách xử lý. | P1 |
| C09-020 | FE Core:U16 | Hồi quy chéo | Test lại: Mọi chỗ chọn người (RFA form field People, bước duyệt, chia sẻ); AM dùng `showAllOrgchart` ở 12 file không có ở nền mới. | P1 |
| C09-021 | FE Core:U17 | Hồi quy conflict | Với config Doji, kiểm PeoplePickerOrgChartRender: Doji hiện làm "Gọi tuần tự `department.paginate`, `user.panigateSearch`, `principal.paginate`; Doji lọc theo `showAllOrgchart`/`pnl`…", nền làm "Gọi `principalService.getUserAndGroupInDpm`, lọc `departmentCodes` (có `isCodeEnabled`), AppSetting…". Kết quả đúng theo SRS sau khi chốt cách xử lý. | P1 |
| C09-022 | FE Core:U17 | Hồi quy chéo | Test lại: Modal chọn từ sơ đồ tổ chức, tìm user/nhóm. | P1 |
| C09-023 | FE Core:R22 | Xác nhận phần bị mất | PeoplePicker.showAllOrgchart: Doji không còn phụ thuộc. Mất: Cách hiển thị toàn sơ đồ theo prop; các màn AM dùng prop này. | P2 |
| C09-024 | FE RFA-A:N16 | Cờ tắt | Xuất báo cáo theo loại: tắt (Cột nghỉ phép bật tắt bằng `SHOW_COLUMN_ON_LEAVE` (mặc định false). Menu xuất theo loại phiếu cấu hình qua…). Hành vi giống Doji hiện tại. | P2 |
| C09-025 | FE RFA-A:N16 | Cờ bật | Xuất báo cáo theo loại: bật. Tính năng mới chạy đúng, không ảnh hưởng chức năng khác. Thêm màn xuất/bộ cột mới; bản PM (`ExportByTypeForPM`) không có đường vào. | P2 |
| C09-026 | FE RFA-A:N21 | Cờ tắt | Sidebar: Tìm kiếm, Thông tin nghỉ phép, Thống kê nghỉ phép: tắt ("Tìm kiếm": `ENABLE_RFA_SEARCH` (mặc định tắt). "Thông tin nghỉ phép": quyền `ManageOnLeave`. "Thống kê nghỉ…). Hành vi giống Doji hiện tại. | P2 |
| C09-027 | FE RFA-A:N21 | Cờ bật | Sidebar: Tìm kiếm, Thông tin nghỉ phép, Thống kê nghỉ phép: bật. Tính năng mới chạy đúng, không ảnh hưởng chức năng khác. Quyền `ManageOnLeave`, `RFAViewList*` là quyền sẵn có; chỉ cấp cho role nếu muốn hiện. | P2 |
| C09-028 | FE RFA-A:N22 | Cờ tắt | Menu người dùng: "Yêu cầu xuất dữ liệu": tắt (Cùng điều kiện `ENABLE_OVER_DATE_NOTIFICATION_LIMITS` (Doji đã đọc key này); mặc định tắt.). Hành vi giống Doji hiện tại. | P2 |
| C09-029 | FE RFA-A:N22 | Cờ bật | Menu người dùng: "Yêu cầu xuất dữ liệu": bật. Tính năng mới chạy đúng, không ảnh hưởng chức năng khác. Không áp dụng; cần BE `exportDataService`. | P2 |
| C09-030 | FE RFA-A:N35 | Hồi quy | Xem trước và tải nhiều bản xuất: Đổi giao diện và API xuất eForm (nhận nhiều mẫu). | P1 |
| C09-031 | FE RFA-A:N48 | Cờ tắt | Xuất Excel chạy nền khi vượt hạn mức: tắt (`LIMIT_COUNT_EXPORT_EXCEL` (số; mặc định không cấu hình). Vượt hạn mức thì tạo `exportDataService.add` và gửi…). Hành vi giống Doji hiện tại. | P2 |
| C09-032 | FE RFA-A:N48 | Cờ bật | Xuất Excel chạy nền khi vượt hạn mức: bật. Tính năng mới chạy đúng, không ảnh hưởng chức năng khác. Không áp dụng; cần BE job xuất và mail khi bật. | P2 |
| C09-033 | FE RFA-A:U09 | Hồi quy | Chọn mẫu xuất eForm với config Doji: `SelectLayoutExportModal.tsx`, `PreviewExportModal.tsx`, nút Xuất trong `ActionBar`/mobile `ButtonAction`; thư mục mẫu `.../landscape`, `.../portrait` trên SharePoint. | P2 |
| C09-034 | FE RFA-B:N01 | Cờ tắt | Báo cáo Xác nhận công CBNV: tắt (AppSetting `IN_USE_REPORTS` (mảng mã báo cáo) phải chứa `WORK_DAY_APPROVAL`; quyền…). Hành vi giống Doji hiện tại. | P2 |
| C09-035 | FE RFA-B:N01 | Cờ bật | Báo cáo Xác nhận công CBNV: bật. Tính năng mới chạy đúng, không ảnh hưởng chức năng khác. Nếu bật: cần endpoint BE `data-work-day-approval-report`, `work-day-approval-report/sync` (có ở backend-rfa… | P2 |
| C09-036 | FE RFA-B:N02 | Cờ tắt | Báo cáo Đánh giá KPI / HTCV: tắt (`IN_USE_REPORTS` chứa `KPI_EVALUATION`; quyền `ViewAllKPIEvaluationReport` hoặc `ViewAllItemsInReport`. Mặc…). Hành vi giống Doji hiện tại. | P2 |
| C09-037 | FE RFA-B:N02 | Cờ bật | Báo cáo Đánh giá KPI / HTCV: bật. Tính năng mới chạy đúng, không ảnh hưởng chức năng khác. Nếu bật: cần BE `data-kpi-evaluation-report`, `kpi-evaluation-report/sync` và dữ liệu KPI (job/tích hợp). | P2 |
| C09-038 | FE RFA-B:N03 | Cờ tắt | Báo cáo Điều động công tác: tắt (`IN_USE_REPORTS` chứa `BUSINESS_TRIP`; quyền `ViewAllBusinessTripReport` hoặc `ViewAllItemsInReport`. Mặc…). Hành vi giống Doji hiện tại. | P2 |
| C09-039 | FE RFA-B:N03 | Cờ bật | Báo cáo Điều động công tác: bật. Tính năng mới chạy đúng, không ảnh hưởng chức năng khác. Nếu bật: cần BE `data-business-trip-report`, `business-trip-report/sync` và nguồn dữ liệu công tác. | P2 |
| C09-040 | FE RFA-B:N04 | Cờ tắt | Báo cáo IT Ticket: tắt (`IN_USE_REPORTS` chứa `IT_TICKET`; quyền `ViewITTicketReport`/`ViewAllITTicketReport`; route cũng bọc theo…). Hành vi giống Doji hiện tại. | P2 |
| C09-041 | FE RFA-B:N04 | Cờ bật | Báo cáo IT Ticket: bật. Tính năng mới chạy đúng, không ảnh hưởng chức năng khác. Nếu bật: role Doji phải được cấp quyền ViewITTicketReport hoặc ViewAllITTicketReport; phải cấu hình… | P2 |
| C09-042 | FE RFA-B:N05 | Hồi quy | 4 enum/URL báo cáo mới: Thêm route `/rfa/report/report-work-day-approval`, `-kpi-evaluation`, `-business-trip`, `-it-ticket` (đổi route, nhưng không ảnh hưởng nếu không bật báo cáo). | P1 |
| C09-043 | FE RFA-B:N06 | Cờ tắt | API đồng bộ và xuất báo cáo (FE service): tắt (Không có cờ riêng; chỉ chạy khi mở màn báo cáo. Xuất dùng endpoint `*/export` và có chế độ async khi dữ liệu…). Hành vi giống Doji hiện tại. | P2 |
| C09-044 | FE RFA-B:N06 | Cờ bật | API đồng bộ và xuất báo cáo (FE service): bật. Tính năng mới chạy đúng, không ảnh hưởng chức năng khác. Gắn với endpoint BE mới (`sla-summary/export`, `sla-violated/export`, `request-type/export`,… | P2 |
| C09-045 | FE RFA-B:U01 | Hồi quy | Trang danh sách báo cáo (ReportWrapper) với config Doji: Màn `/rfa/report`, từng quyền `ViewAll*Report`, AppSetting `IN_USE_REPORTS`, quyền của role Doji. | P2 |
| C09-046 | FE RFA-B:U02 | Hồi quy conflict | Với config Doji, kiểm SLA tổng hợp: Doji hiện làm "Select "Choose Organization" (PnL) và DepartmentPicker lọc theo PnL; Excel dựng bằng `xlsx` ở FE.", nền làm "Bỏ Select PnL (tự gán PnL của user), xuất qua `exportSLASummaryReport` (`sla-summary/export`), có thông báo async.". Kết quả đúng theo SRS sau khi chốt cách xử lý. | P1 |
| C09-047 | FE RFA-B:U02 | Hồi quy chéo | Test lại: `SLASummaryReport`, nút Xuất Excel, quyền `ViewAllSLASummary`/`ViewSLASummary`, BE endpoint `sla-summary/export`. | P1 |
| C09-048 | FE RFA-B:U03 | Hồi quy conflict | Với config Doji, kiểm SLA vi phạm: Doji hiện làm "Lọc PnL, Excel ở FE.", nền làm "Excel qua `exportSLAViolatedReport` (`sla-violated/export`), thêm cột Nhóm yêu cầu (`request.category.title`), bỏ lọc…". Kết quả đúng theo SRS sau khi chốt cách xử lý. | P1 |
| C09-049 | FE RFA-B:U03 | Hồi quy chéo | Test lại: `01.SLAViolatedList`, `02.SLAViolatedListFilterForm`, quyền SLA vi phạm. | P1 |
| C09-050 | FE RFA-B:U05 | Hồi quy conflict | Với config Doji, kiểm Trạng thái công việc: Doji hiện làm "Excel FE theo header cố định.", nền làm "Thêm cột Nhóm yêu cầu, xuất qua `exportDataTaskStatusReport` (`export-data-task-status-report`) kèm `columnKeys`, thông…". Kết quả đúng theo SRS sau khi chốt cách xử lý. | P1 |
| C09-051 | FE RFA-B:U05 | Hồi quy chéo | Test lại: `TaskStatusReport`, `TaskStatusReportFilterForm`, endpoint BE tương ứng. | P1 |
| C09-052 | FE RFA-B:U07 | Hồi quy conflict | Với config Doji, kiểm FA Control Sheet sang `13.rfa-control`: Doji hiện làm "Thư mục `13.fa-control-sheet`, Excel FE.", nền làm "Thư mục `13.rfa-control`, xuất server `fa-control-sheet/export` kèm `listI18n`.". Kết quả đúng theo SRS sau khi chốt cách xử lý. | P1 |
| C09-053 | FE RFA-B:U07 | Hồi quy chéo | Test lại: `FaControlSheet`, quyền `ViewAllFAReport`/`ViewFAReport`, route báo cáo FA. | P1 |
| C09-054 | FE RFA-B:U09 | Hồi quy | Giao diện panel bộ lọc báo cáo với config Doji: Mọi `*FilterForm` báo cáo (hiển thị trên di động, rộng 1/3 màn). | P2 |
| C09-055 | FE RFA-B:U10 | Hồi quy conflict | Với config Doji, kiểm Dashboard RFA: Doji hiện làm "Cờ `OLD_DASHBOARD_RFA` (bool) bật banner + pie cũ, mặc định tắt; Doji dùng `Dashboard.tsx` + `Box.tsx` có…", nền làm "Cờ đổi sang `DASHBOARD_RFA_VERSION`, `'v1'` giữ giao diện cũ, còn lại dùng `DashboardContent` mới; AppSetting…". Kết quả đúng theo SRS sau khi chốt cách xử lý. | P1 |
| C09-056 | FE RFA-B:U10 | Hồi quy chéo | Test lại: Trang chủ `/rfa`, `countSidebarService.getCountDashboard`, `ENABLE_COUNT_WAITING_CANCELLATION`, thẻ pháp chế `LEGAL_RFC_DASHBOARD`. Phải đặt `DASHBOARD_RFA_VERSION=v1` nếu Doji muốn giữ giao diện cũ… | P1 |
| C09-057 | FE RFA-B:R01 | Xác nhận phần bị mất | Bộ lọc "Organization" (PnL) trên báo cáo: Doji không còn phụ thuộc. Mất: Admin/SysAdmin nhiều PnL không chọn được PnL khác ở các báo cáo này. | P2 |
| C09-058 | FE RFA-B:R19 | Xác nhận phần bị mất | Báo cáo đặt phòng đọc `request.additional`: Doji không còn phụ thuộc. Mất: Phiếu họp cũ nếu chỉ có dữ liệu ở `additional` sẽ hiện trống ở báo cáo. | P2 |
| C09-059 | FE Settings/Admin:N-18 | Hồi quy | Org: bộ lọc cây, cột cấp bậc, xuất Excel cây: Đổi giao diện, đổi API (search-department-in-new-chart). | P1 |
| C09-060 | FE Settings/Admin:N-20 | Cờ tắt | Nhóm: import Excel tạo/cập nhật có so sánh: tắt (Cần AppSetting `INDEX_ROW_NEED_IMPORT_GROUP`; BE `group-import-excel.service` mới.). Hành vi giống Doji hiện tại. | P2 |
| C09-061 | FE Settings/Admin:N-20 | Cờ bật | Nhóm: import Excel tạo/cập nhật có so sánh: bật. Tính năng mới chạy đúng, không ảnh hưởng chức năng khác. Đổi API, mẫu Excel mới, thêm AppSetting. | P2 |
| C09-062 | FE Settings/Admin:N-21 | Cờ tắt | Nhóm: xuất Excel thành viên, cột thứ tự công việc: tắt (Cột thứ tự ẩn/hiện theo AppSetting `SHOW_FIELDS_ORDER_WORK_USER_LIST_CARD` (mặc định false); xuất Excel luôn…). Hành vi giống Doji hiện tại. | P2 |
| C09-063 | FE Settings/Admin:N-21 | Cờ bật | Nhóm: xuất Excel thành viên, cột thứ tự công việc: bật. Tính năng mới chạy đúng, không ảnh hưởng chức năng khác. Đổi giao diện (thêm nút xuất Excel). | P2 |
| C09-064 | FE Settings/Admin:N-33 | Cờ tắt | Role: import Excel xem trước, xóa nhóm quyền có xác nhận: tắt (Cần `INDEX_ROW_NEED_IMPORT_ROLE`; BE `roleService.newImportExcel` mới; `03.ImportExcelRoles` cũ đã bị gỡ.). Hành vi giống Doji hiện tại. | P2 |
| C09-065 | FE Settings/Admin:N-33 | Cờ bật | Role: import Excel xem trước, xóa nhóm quyền có xác nhận: bật. Tính năng mới chạy đúng, không ảnh hưởng chức năng khác. Đổi API, mẫu Excel mới, thêm AppSetting. | P2 |
| C09-066 | FE Settings/Admin:N-35 | Cờ tắt | Nghỉ phép: import Excel, xuất ngày phép: tắt (Theo N-34; cần `INDEX_ROW_NEED_IMPORT_ON_LEAVE`; `exportExcelUserList` trong `on-leave-service`.). Hành vi giống Doji hiện tại. | P2 |
| C09-067 | FE Settings/Admin:N-35 | Cờ bật | Nghỉ phép: import Excel, xuất ngày phép: bật. Tính năng mới chạy đúng, không ảnh hưởng chức năng khác. Như N-34, thêm AppSetting. | P2 |
| C09-068 | FE Settings/Admin:N-38 | Hồi quy | Loại yêu cầu: xuất Excel danh sách: Đổi giao diện (thêm nút). | P1 |
| C09-069 | FE Settings/Admin:N-41 | Hồi quy | Loại yêu cầu: thiết lập xuất dữ liệu: Thêm API/entity (export-setting, excel-template-field), đổi giao diện. | P1 |
| C09-070 | FE Settings/Admin:N-46 | Cờ tắt | Nhóm yêu cầu: dừng/chuyển hoạt động/xóa vĩnh viễn, xuất Excel, giới hạn ảnh: tắt (Phần hành động luôn có (`checkCanDeleteRequestCategories`, `deactiveRequestCategory`); giới hạn ảnh qua…). Hành vi giống Doji hiện tại. | P2 |
| C09-071 | FE Settings/Admin:N-46 | Cờ bật | Nhóm yêu cầu: dừng/chuyển hoạt động/xóa vĩnh viễn, xuất Excel, giới hạn ảnh: bật. Tính năng mới chạy đúng, không ảnh hưởng chức năng khác. Đổi luồng nghiệp vụ (xóa nhóm kéo theo xóa loại yêu cầu), đổi API, bỏ `pnl`. | P2 |
| C09-072 | FE Settings/Admin:U-03 | Hồi quy conflict | Với config Doji, kiểm Org - Import Excel đơn vị: Doji hiện làm "`OrgChartImportExcel` 1 bước, mẫu cũ.", nền làm "`ImportExcelDepartmentModal` 2 bước (`validateImportDepartment`), cần `INDEX_ROW_NEED_IMPORT_DEPARTMENT`, mẫu từ…". Kết quả đúng theo SRS sau khi chốt cách xử lý. | P1 |
| C09-073 | FE Settings/Admin:U-03 | Hồi quy chéo | Test lại: Endpoint `/departments/import-excel` và `import-excel-from-tt-tvtl` (BE v3.0.1 vẫn còn). | P1 |
| C09-074 | FE Settings/Admin:U-15 | Hồi quy | Loại yêu cầu - tài liệu mẫu và mẫu xuất với config Doji: `DocumentTemplateList`, `ExportTemplateList`. | P2 |
| C09-075 | FE Settings/Admin:R-06 | Xác nhận phần bị mất | Import Excel xóa người dùng khỏi nhóm: Doji không còn phụ thuộc. Mất: Nút/UI import xóa hàng loạt user khỏi nhóm (API vẫn còn). | P2 |
| C09-076 | FE Settings/Admin:R-21 | Xác nhận phần bị mất | Org: xuất Excel mẫu nhập phòng ban, cờ `IS_SHOW_IMPORT_EXCEL`: Doji không còn phụ thuộc. Mất: Nút xuất mẫu và cờ `IS_SHOW_IMPORT_EXCEL`. | P2 |

### 3.18. Job nền

| Mã ca | Mục | Loại | Ca test | Ưu tiên |
|---|---|---|---|---|
| C17-001 | BE Core:U5 | Hồi quy | Job nền `core-jobs` với config Doji: Gửi thông báo vượt hạn (`over-date-notification-limits`); log nhiều hơn; cấu hình pm2 và Dockerfile-job (xem R16). | P2 |
| C17-002 | BE RFA:N36 | Cờ tắt | Job `monthly-supplies-reminder`: tắt (AppSetting `MONTHLY_SUPPLIES_REMINDER_CONFIG` `{enable,day,requestTypeId,principalIds}`; thiếu hoặc `enable`…). Hành vi giống Doji hiện tại. | P2 |
| C17-003 | BE RFA:N36 | Cờ bật | Job `monthly-supplies-reminder`: bật. Tính năng mới chạy đúng, không ảnh hưởng chức năng khác. Không áp dụng (job vẫn đăng ký, chạy mỗi phút giờ 6h nhưng thoát sớm). | P2 |
| C17-004 | BE RFA:U25 | Hồi quy | Job `auto-cancel-overdue` với config Doji: Không cấu hình `CANCEL_NOTE` thì dùng mặc định rỗng/dự phòng (chưa xác minh chuỗi dự phòng). Test hủy tự động phiếu quá hạn. | P2 |

### 3.19. Giao diện chung và tiện ích

| Mã ca | Mục | Loại | Ca test | Ưu tiên |
|---|---|---|---|---|
| C19-001 | FE Core:N08 | Smoke | Chatbot AI (UI): không ảnh hưởng luồng Doji, chỉ cần smoke. | P3 |
| C19-002 | FE Core:N13 | Smoke | IframeCard/IframeModal: không ảnh hưởng luồng Doji, chỉ cần smoke. | P3 |
| C19-003 | FE Core:N15 | Hồi quy | Message/MessageProvider/useMessage: Đổi giao diện thông báo/loading có tiến độ. | P1 |
| C19-004 | FE Core:N25 | Hồi quy | guideManualService: Đổi API (`core/guide-manuals`); mất truy cập PnP trực tiếp (xem R19). | P1 |
| C19-005 | FE Core:N28 | Hồi quy | MasterDataProvider + masterDataVersionService: Chưa nối nên chưa ảnh hưởng. | P1 |
| C19-006 | FE Core:N32 | Cờ tắt | Hook/utility định dạng số: tắt (Env `VITE_NUMBER_THOUSANDS_SEP=YES`, mặc định tắt. Nhưng hook và hàm không có consumer ở core/rfa/admin nên…). Hành vi giống Doji hiện tại. | P2 |
| C19-007 | FE Core:N32 | Cờ bật | Hook/utility định dạng số: bật. Tính năng mới chạy đúng, không ảnh hưởng chức năng khác. Không ảnh hưởng hiện tại. | P2 |
| C19-008 | FE Core:N33 | Hồi quy | expr-utils: readNumber + hàm dayjs: Mở rộng biểu thức fieldConfig, không đổi cấu hình cũ. | P1 |
| C19-009 | FE Core:U01 | Hồi quy conflict | Với config Doji, kiểm ServiceBase (HTTP client): Doji hiện làm "`baseUrl` static ghi bởi `setConfig(BACKEND_API)`, timeout cố định 300000, `fx-request-id` từ timestamp, endpoint tương…", nền làm "`fx-request-id` uuid, thêm `x-session-id`, timeout `REQUEST_TIMEOUT`, `baseUrl` per-instance cộng `staticBaseUrl` chỉ…". Kết quả đúng theo SRS sau khi chốt cách xử lý. | P1 |
| C19-010 | FE Core:U01 | Hồi quy chéo | Test lại: Mọi service gọi API (core, rfa), đăng nhập, `setConfig` trong mount.tsx, xử lý lỗi 406/60001, upload/download. | P1 |
| C19-011 | FE Core:U22 | Hồi quy conflict | Với config Doji, kiểm GuideModal: Doji hiện làm "`@pnp/sp` lưu tệp, `LINK_USER_MANUAL` mặc định `/data/UserManual`.", nền làm "Qua `guideManualService`, `TYPE_UPLOAD` theo `folderAppPath` (fallback `BackendSharepointBE`); `LINK_USER_MANUAL` còn…". Kết quả đúng theo SRS sau khi chốt cách xử lý. | P1 |
| C19-012 | FE Core:U22 | Hồi quy chéo | Test lại: Header RFA (nút hướng dẫn), quản lý tài liệu hướng dẫn/video. | P1 |
| C19-013 | FE Core:U30 | Hồi quy | PreparedDataProvider/prepare-* với config Doji: Khởi động app, i18n, SharePoint context (`sp.baseUrl`). | P2 |
| C19-014 | FE Core:U31 | Hồi quy | HeaderProvider với config Doji: `SearchList`, notification-data-context, thanh tìm kiếm header. | P2 |
| C19-015 | FE Core:R06 | Xác nhận phần bị mất | Định dạng số tiền thập phân Doji: Doji không còn phụ thuộc. Mất: Hiển thị thập phân cố định `,` và mặc định 2 số lẻ ở tổng cột; cách nhập số có `,`/`.` hỗn hợp. | P2 |
| C19-016 | FE Core:R15 | Xác nhận phần bị mất | Prop `useBackendService` và nhánh PnP mặc định: Doji không còn phụ thuộc. Mất: Chọn kho bằng prop boolean; mặc định PnP khi không cấu hình. | P2 |
| C19-017 | FE RFA-A:U19 | Hồi quy | Khung modal và thẻ (`RFAFullModal`, `RFACard`, `ContentCard`) với config Doji: Các màn dùng `RFAFullModal`/`RFACard` (chi tiết phiếu, thẻ trong `97.rfa-card-custom`). | P2 |
| C19-018 | FE RFA-A:U26 | Hồi quy conflict | Với config Doji, kiểm ClientLogo: Doji hiện làm "Logo HTML từ `APP_LOGO_RFA`, đã sanitize.", nền làm "Popover quick link chuyển ứng dụng, ẩn link chứa `admin` nếu không có `AccessAdminPage`; prop `settingLogo` vẫn truyền…". Kết quả đúng theo SRS sau khi chốt cách xử lý. | P1 |
| C19-019 | FE RFA-A:U26 | Hồi quy chéo | Test lại: `ClientLogo.tsx`, `Header.tsx`, cấu hình `QUICK_LINK`; logo tùy biến Doji mất (xem R11). | P1 |
| C19-020 | FE RFA-A:R09 | Xác nhận phần bị mất | Hướng dẫn sử dụng qua `GuideModal`: Doji không còn phụ thuộc. Mất: Link `HELP_URL` và tài liệu HDSD ở SharePoint. | P2 |
| C19-021 | FE RFA-A:R11 | Xác nhận phần bị mất | Logo HTML tùy biến ở ClientLogo: Doji không còn phụ thuộc. Mất: Logo tùy biến Doji (nếu đã cấu hình `APP_LOGO_RFA`). | P2 |
| C19-022 | FE RFA-B:N34 | Hồi quy | `MessageLoading`, `RfaInfoModal`, `SelectCard`, `DropdownSelectDateTimeField`,…: Đổi giao diện nhẹ ở các màn dùng chúng. | P1 |
| C19-023 | FE RFA-B:N35 | Hồi quy | `MessageProvider` / `useMessage`: Đổi giao diện thông báo toàn app; mọi màn Doji tự viết dùng `message` antd cũ vẫn chạy nhưng khác kiểu hiển thị (xem U48). | P1 |
| C19-024 | FE RFA-B:N36 | Hồi quy | `ConfirmModal`: Đổi giao diện xác nhận xóa ở màn dùng nó. | P1 |
| C19-025 | FE RFA-B:U37 | Hồi quy | Textarea, RfaCustomModal với config Doji: Mọi nơi dùng `Textarea`. | P2 |

### 3.20. Khác

| Mã ca | Mục | Loại | Ca test | Ưu tiên |
|---|---|---|---|---|
| C20-001 | BE Core:N20 | Hồi quy | Thùng rác dùng chung và đọc tự do: Thêm route mới; mọi người dùng đăng nhập đọc được bản sao user, principal, AppSetting đã xóa (rủi ro bảo mật). Entity `recycle-bin` mới. | P1 |
| C20-002 | BE Core:N27 | Cờ tắt | Hướng dẫn sử dụng `guide-manuals`: tắt (AppSetting `USER_GUIDE_FOLDER_URL`, `USER_GUIDE_ALLOWED_EXTENSIONS` (có trong consts và…). Hành vi giống Doji hiện tại. | P2 |
| C20-003 | BE Core:N27 | Cờ bật | Hướng dẫn sử dụng `guide-manuals`: bật. Tính năng mới chạy đúng, không ảnh hưởng chức năng khác. Thay thế `getDocsManual` và `removeDocsManual` của Doji (xem R4), đổi route/API. Upload và xóa không phân… | P2 |
| C20-004 | BE Core:N29 | Hồi quy | Vô hiệu hóa tài khoản `deactive-account`: Thêm hai route công khai không cần token (rủi ro bảo mật), entity `deactive-account` mới. Có thể bị chặn bằng `PROTECTED_PUBLIC_ENDPOINTS`. | P1 |
| C20-005 | BE Core:N42 | Hồi quy | Chặn toán tử Mongo nguy hiểm: Không tác dụng ở v3.0.1 nên không ảnh hưởng Doji. | P1 |
| C20-006 | BE Core:N49 | Hồi quy | Entity mới ở `backend-core-entity/00.core` (23): Thêm entity (Mongo tự tạo collection và index khi khởi động, không có script migration). Chỉ cần theo dõi index unique `azureObjectId`. | P1 |
| C20-007 | BE Core:U26 | Hồi quy | Bộ đếm số tự tăng với config Doji: Sinh mã số tự tăng ở RFA, DMS, AM (số văn bản, mã phiếu). | P2 |
| C20-008 | BE Core:R3 | Xác nhận phần bị mất | Test timeout và load balancer: Doji không còn phụ thuộc. Mất: Mất route test timeout cho load balancer; chỉ ảnh hưởng nếu có script giám sát gọi nó. | P2 |
| C20-009 | BE RFA:N13 | Hồi quy | API `findAll` không phân trang cho 9 controller: Đổi route/API (thêm 9 route), rủi ro bảo mật: nhiều route không kiểm quyền, nhận query Mongo tự do. | P1 |
| C20-010 | BE RFA:N17 | Hồi quy | Endpoint hạ tầng `misc`: Thêm route công khai (healthcheck). Chưa kiểm `db/backup`, `db/restore`. | P1 |
| C20-011 | BE RFA:N19 | Cờ tắt | Quản lý Ngày phép (`on-leaves`): tắt (Có `@Permissions(ManageOnLeave)` ở controller; quyền `RFAViewListRest(ForDepartment)` thêm mới. Không cấp…). Hành vi giống Doji hiện tại. | P2 |
| C20-012 | BE RFA:N19 | Cờ bật | Quản lý Ngày phép (`on-leaves`): bật. Tính năng mới chạy đúng, không ảnh hưởng chức năng khác. Thêm quyền mới: role Doji phải được cấp `ManageOnLeave`, `RFAViewListRest*` nếu muốn dùng; thêm entity… | P2 |
| C20-013 | FE Core:N11 | Hồi quy | JsonEditCustom: Đổi giao diện màn cấu hình dùng nó. | P1 |
| C20-014 | FE Core:N34 | Cờ tắt | LoadingWithTip + Lottie loading: tắt (AppSetting `USE_ANIMATION_LOADING_APP` (qua `checkAnimationLoadingEnabled`), env…). Hành vi giống Doji hiện tại. | P2 |
| C20-015 | FE Core:N34 | Cờ bật | LoadingWithTip + Lottie loading: bật. Tính năng mới chạy đúng, không ảnh hưởng chức năng khác. Chỉ đổi giao diện loading nếu bật. | P2 |
| C20-016 | FE Core:N37 | Hồi quy | Enum/hằng mới ở core: Thêm key không đổi hành vi cũ; không ảnh hưởng nếu không dùng. | P1 |
| C20-017 | FE Core:U08 | Hồi quy | DateTimeField với config Doji: Form có ngày giờ (đặt xe, phòng họp), lịch làm việc. | P2 |
| C20-018 | FE Core:U09 | Hồi quy | ChoiceField với config Doji: Field Choice dùng cây, lọc phụ thuộc. | P2 |
| C20-019 | FE Core:U36 | Hồi quy | constants (enum) cập nhật với config Doji: Code import enum bị bỏ từ `@ngo/core`. | P2 |
| C20-020 | FE Core:R08 | Xác nhận phần bị mất | PageContainer.toolbarRightShrinkable: Doji không còn phụ thuộc. Mất: Hành vi co giãn toolbar và `shadow-sm`. | P2 |
| C20-021 | FE RFA-A:N29 | Hồi quy | Tự điền chi nhánh: Đổi luồng nhập form khi đổi người trình/phòng ban. | P1 |
| C20-022 | FE RFA-A:N46 | Hồi quy | Loading toàn cục "Hệ thống đang xử lý": Đổi giao diện (thông báo khi xuất/clone/xóa/gửi). | P1 |
| C20-023 | FE RFA-B:N19 | Cờ tắt | Phương thức tính thời gian xử lý, cho đổi hạn khi yêu cầu bổ sung: tắt (Constructor gán mặc định: `updateMode` là STOP_APPROVAL, `supplementaryRequestHandlingMethod` là…). Hành vi giống Doji hiện tại. | P2 |
| C20-024 | FE RFA-B:N19 | Cờ bật | Phương thức tính thời gian xử lý, cho đổi hạn khi yêu cầu bổ sung: bật. Tính năng mới chạy đúng, không ảnh hưởng chức năng khác. Bước Doji cũ không có khóa này sẽ nhận mặc định trên; cần xác nhận phía BE khớp hành vi cũ (suy luận). Bật… | P2 |
| C20-025 | FE RFA-B:N44 | Smoke | Hằng/enum mới: không ảnh hưởng luồng Doji, chỉ cần smoke. | P3 |
| C20-026 | FE RFA-B:U46 | Hồi quy | `RFAStatusRender` với config Doji: Danh sách phiếu, sơ đồ tiến trình, báo cáo trạng thái. | P2 |
| C20-027 | FE RFA-B:U49 | Hồi quy | `common-models` với config Doji: Layout cột 5 ở form. | P2 |
| C20-028 | FE Settings/Admin:N-34 | Cờ tắt | Quản lý nghỉ phép (`22.on-leave`): tắt (Menu `canAccessAnyRFA([ManageOnLeave])`, route `isSystemAdmin hoặc ManageOnLeave`; không có AppSetting. Tắt…). Hành vi giống Doji hiện tại. | P2 |
| C20-029 | FE Settings/Admin:N-34 | Cờ bật | Quản lý nghỉ phép (`22.on-leave`): bật. Tính năng mới chạy đúng, không ảnh hưởng chức năng khác. Thêm quyền mới `ManageOnLeave`, thêm entity/collection `on-leave` và controller (Doji BE không có), thêm… | P2 |

Tổng số ca test nháp: **869**.
