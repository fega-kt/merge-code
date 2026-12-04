# Lệch logic v35 (deploy/doji) và v4 (v2.0.16)

Phạm vi: `ngo-backend` + `ngo-frontend` (v35) so với 7 repo v4 `backend-rfa`, `backend-core`, `backend-core-entity`, `backend-core-lib`, `frontend-rfa`, `frontend-admin`, `frontend-core`. Không gồm các module chỉ có ở v35 (am, dms, tvtl, tvtl-tt, intranet, `clients/*`...).

## Đọc báo cáo này thế nào

- Mỗi repo do một AI đọc diff và code rồi viết. **Chưa chạy thử và chưa có dev xác nhận**, nên các mục "Rủi ro cao" cần được kiểm tra lại trước khi quyết định.
- Các file lớn (`request.service.ts`, `request.dal.ts`, các service user/department/group...) phần lớn mới được so theo tên hàm, route, cờ cấu hình và token, chưa đọc từng dòng. Mỗi repo ghi rõ chỗ nào "chưa đọc sâu".
- Số liệu lấy từ `files.csv` chỉ để tham khảo. Script ghép file có sai sót: ở `frontend-core` có 28/30 file bị xếp nhầm "chỉ có ở v35", ở `frontend-rfa` 47 file "chỉ có ở v35" thực ra là file đổi tên, và có vài cặp ghép theo tên bị nhầm (ví dụ `misc.controller.ts` của dms ghép với của rfa). Các agent đã tự sửa trong phần phân tích của mình.
- Không tìm thấy chuỗi "doji" trong `libs/rfa` hay `libs/00.core*`. Logic riêng của Doji chỉ thấy rõ ở `frontend-admin` (`04.home`) và dưới dạng cấu hình/setting.

## Kết luận chung

1. **v4 đi trước v35 về tính năng, v4 gần như là tập mở rộng.** Mốc tách là 08/10/2024. Từ đó đến nay phần rfa của Doji (v35, branch `deploy/doji`, commit mới nhất 02-03/12/2026) có 15 commit ở backend và 45 commit ở frontend, trong khi `backend-rfa` v4 (branch `v2.0.16`) có 977 commit. Lưu ý v35 vẫn được phát triển tiếp, không phải bản cũ theo thời gian. Phần lớn dòng lệch là v4 đi trước hoặc refactor, chứ không phải hai hướng làm khác nhau. Lib lõi v4 chứa mọi method của v35, chỉ thiếu `UserService.clearCacheByLoginName` và endpoint `/clear-cache-by-login-name`.
2. **Không thể trộn frontend v35 với backend v4 (hoặc ngược lại).** API đã đổi: `recall-workflow` thành `revoke-workflow`, `groups/getDataGroups` thành `get-data-groups`, `digi-sign/sign` thành `sign/:type`, `attachments/rename` bắt buộc `uuid`, payload của `workflow-actions` bỏ `shareOutside` và `requestTaskAttachments`, một số endpoint bị xoá (`users/getDocsManual`, `log-add-in`).
3. **Dữ liệu MongoDB cần migrate** (ORM là MikroORM trên MongoDB): TVTL đổi thành ECM ở tên collection, field và giá trị action; một số quan hệ đổi kiểu (ManyToOne sang ManyToMany, M:M sang JSON); hand-over và car đổi schema. Không thấy script migrate trong repo.
4. **Phân quyền và menu đổi**: quyền mới (`AccessAdminPage`, `AdminRFA`, `ECM*`...), nhiều `@Permissions` cứng chuyển sang `ListingConfigPermissionService`. Màn Org chart, Groups, Users chuyển từ rfa sang `frontend-admin`, nên role Doji có `ManageUser`, `ManageGroup`, `ManageOrganizationStructure` có thể không còn thấy menu.
5. **Hạ tầng và cấu hình đổi**: một `BACKEND_API` tách thành nhiều `BACKEND_API_<APP>`; lib lõi đóng gói npm `@ngo/backend` và `@ngo/backend-entity`; thêm khoảng 60 biến môi trường mới có default cứng; workshift và job nhắc quá hạn đổi cách tính.
6. **Mất tính năng nếu merge theo v4**: chuỗi phiếu liên kết `idsRelatedItems` của Doji, clone phiếu theo cờ cấu hình, hai bản sửa lỗi thu hồi của Doji (Bug 97311, 96943/97649), in ảnh chữ ký theo tên bước (Ticket 91809), thu hồi trên mobile, logic riêng của Doji ở `04.home` (badge, `dojiTopBarIcon`), `AppOfficeAddin`, các setting như `ACTIVE_CHECKBOX_TODO`, job email CTHS của `tnt-api`, cờ `DATAROOM_APP_ENABLED`. (`RFARecallModal` không mất: v4 có bản thay thế `RFARevokeModal`. Task 118030 không mất hẳn: v4 đã có kiểu tương tự nhưng làm khác.)

## Tóm tắt thay đổi logic theo chức năng

Gom từ phần "Tóm tắt" của 7 repo, các dòng quy trình RFA đã cập nhật theo 8 bản đọc sâu ở phụ lục. Nhãn **[DOJI]** là commit của `deploy/doji`, **[V4]** là v4 làm thêm hoặc viết lại, các dòng không gắn nhãn chưa kiểm commit. Chưa chạy thử.

| Chức năng | v35 (Doji) | v4 | Hệ quả khi merge |
|---|---|---|---|
| Xử lý quy trình sau action (Task 118030) | **[DOJI]** Backend tự làm sau action qua `runAfterWfAction`/`runExtrasAfterWfAction` (chạy nền, có `.catch`), cờ `runPostActions` cho `/start` và `/restart`, đổi checker phân quyền ở backend, lưu `requestTaskAttachments`, `applyChange` nhận `shareOutside`, `updateReferrersAndNotify` | **[V4]** Đã có kiểu "một API, backend tự cắt quyền và gửi mail" nhưng làm khác (comment code ghi "theo v35-1.1.16"). Frontend v4 vẫn gọi cắt quyền/gửi mail riêng cho restart, mobile start, `StampModal`, `changeChecker`. Joi thiếu `shareOutside` ở reject/return/keep-decision/skip/request-to-change | FE v4 với BE Doji: approve/return/request-to-change/request-to-support/submit-support bị 400, trình lại trùng mail. FE Doji với BE v4: 400 khi có mail người ngoài hoặc đính file, trình lại và đổi checker mất mail/cắt quyền |
| Thu hồi (recall / revoke) | Cùng một việc: người đã duyệt tự mở lại task và đóng các task bước sau. v35: nút bật bằng setting `RFA_SHOW_RECALL_BUTTON` (chỉ frontend kiểm); route `recall-workflow`, `RECALL_TASK`, `TASK_RECALL`. **[DOJI]** Bug 97311 (hiện lý do thu hồi trên task đang xử lý), Bug 96943/97649 (chặn thu hồi khi có yêu cầu hỗ trợ hoặc pingpong), thu hồi trên mobile | **[V4]** Nút bật theo `runningRevokeCurrentTaskMode` của từng bước (mặc định không ai); route `revoke-workflow`, `REVOKE_TASK`, `TASK_REVOKE`; có websocket và `updateUserHandle`, không xoá `completedDate`, giữ action cũ. Chỉ chặn khi hỗ trợ chưa xong, không hiển thị lý do, chưa có thu hồi mobile | Gọi `recall-workflow` vào v4 hoặc ngược lại đều 404. Lịch sử và mẫu email dùng mã cũ. Nếu Doji chuyển sang v4, hai lỗi đã sửa có thể quay lại |
| Khởi tạo / trình / trình lại / yêu cầu thay đổi | **[DOJI]** `/start/:id` có Joi, kiểm tra createdBy/requester và ném 403, nhận `rfaRelatedItemsId`. `requestToChange` chỉ có một hành vi: dừng task cùng bước, tạo task `REQUEST_TO_UPDATE`, đặt status `RequestToUpdate` | **[V4]** Lọc bước (`skipWhenDuplicate/NoHandler/DuplicateRequester`), chọn approver theo rule, tự duyệt khi approver là người trình, auto-share, nhảy bước, 3 chế độ xử lý bổ sung, admin thao tác. `/start` không Joi và dùng `return` exception (HTTP 200, nghi bug). Tham số thứ 5 của `startWorkflow` là `user` (v35 là `runPostActions`) | Chữ ký hàm lệch nên không chép đè file; trình lại bị gửi mail hai lần khi ghép BE v35 với FE v4 |
| Phê duyệt | **[DOJI]** Chỉ sửa ở Task 118030 và Bug 96943 (lọc action `APPROVE_TASK` cũ khi duyệt lại sau thu hồi, v4 cũng có đúng dòng này). Khi duyệt bước cuối, v35 xoá `customStatus` (trừ danh mục đặt xe/phòng họp) | **[V4]** `approveWorkflow` dài gấp đôi (787 lên 1461 dòng), toàn tính năng mới: admin duyệt thay, tự duyệt, chọn lại approver, nhảy bước, `END_PROCESS`, approver theo rule, mượn/trả tài liệu, webhook ECM. Luôn lấy `nextData.status`. v4 thêm `copyStep`, thêm bước "above" khi workflow đang chạy | Hành vi bước cuối khác: `customStatus` không còn bị xoá |
| Trả lại / từ chối / huỷ / hỗ trợ | **[DOJI]** Chỉ sửa clone file ở return (Bug 96942), gom mail về một API (118030), `requestTaskAttachments`/`sendMail`. `CONFIG_DELETED_REQUEST` có ở cả hai bên | **[V4]** Viết lại nhiều: `stepReturn`, `stepJumpRules`, `returnToRequester`, admin thao tác thay, auto-share referrers, `isJobAuto`; huỷ có mail điều kiện, `CANCEL_NOTE`, ném lại lỗi | Chữ ký hàm lệch vị trí tham số nên không chép đè file |
| Việc cần xử lý (todo) và quyền xem phiếu | **[DOJI]** Gần như không sửa (1 dòng ở `workflow-task.service.ts`; frontend chỉ thêm populate `item1`). v35 gộp theo phiếu: đếm số phiếu, `uniqBy`, có `hasNext` | **[V4]** Điều kiện nghiệp vụ của các danh sách giống từng dòng; khác ở sort ưu tiên Hoả tốc/Gấp, cột `supportStatus`, đếm số task (không loại trùng), điều kiện quyền `c15` (AdminRFA/groupAdmin), uỷ quyền `getValidSettings` đổi `||` thành `&&` | Số đếm và phân trang khác; người được uỷ quyền có thể thấy khác. Nghi vấn: nhánh "theo dõi phiếu người khác" và phiếu Returned có thể không lọt `$match` đầu (chưa chắc) |
| Danh sách phiếu (`request.dal.ts`) | **[DOJI]** Không có commit nào sau 05/09/2024 | **[V4]** Bỏ `collation: { locale: 'vi' }` ở 3 query (chữ HOA đứng trước chữ thường, chữ có dấu đứng sau "z"); sửa lỗi regex phòng ban con (người có quyền "AndSubDepartments" thấy nhiều phiếu hơn); thêm tab Processed/Processing/Upcoming/AllRequest, đã đọc/chưa đọc, xuất excel bất đồng bộ. Nghi hồi quy: `hasNext` bỏ `lookupFirst`, `AllRequest` dùng trường `viewer` không có thật | Thứ tự sắp xếp tiếng Việt đổi; một số bộ lọc có thể sai (chưa chắc) |
| Chuỗi phiếu liên kết | **[DOJI]** Lưu chuỗi phiếu tổ tiên vào field `idsRelatedItems` và tạo related item cho cả chuỗi (khi `condition.relatedItem`), commit 21/05/2025 | **[V4]** Không có field này, chỉ link 1-1 phiếu mới với phiếu nguồn | Mất chuỗi liên kết nếu merge theo v4 |
| Tính người duyệt (backend) | Backend v35 không tự tính người duyệt theo vai trò: chỉ đọc `step.approver[]` lưu sẵn (frontend điền). Các cờ `directManager`, `headOfDepartment`, `upline`, `requester`, `otherHODs` có trong entity nhưng không có code đọc. Cấu hình bước 55 field. `getValidSettings` của uỷ quyền dùng `\|\|`. **[DOJI]** không sửa logic này từ 08/10/2024 (chỉ mail xoá approver, thu hồi, và Task 118030 tự phân quyền xem sau add/change approver/checker) | **[V4]** Backend tự tính: `workflow-loader.service`, `workflow-rule-approver.service`, `ConvertionData`, endpoint `GET /workflow/load-workflow-task/:id`. Cấu hình bước 92–97 field (`rulesSelectApprover`/`approverType`, `viceHeadOfDepartment`, `hodLevel`, `customField`, `skipWhen*`, `autoApproveWhenApproverIsRequester`, `needRepickApprover`, `copyApproverOfStep`, `stepAddSecretaries`). `getValidSettings` dùng `&&`. Thêm thư ký, `addSteps 'above'`. Hai bản v4 lệch nhau (bản entity thiếu field rule, bản rfa thiếu `hodLevelUserId`) | Bước cấu hình theo vai trò hoặc rule: v35 không tự tính, v4 tính ở backend nên danh sách người duyệt có thể khác; uỷ quyền giới hạn theo workflow hiệu lực khác |
| Chọn người duyệt (frontend) | **[DOJI]** Nút "Chọn nhóm / Chọn người" (`SHOW_BTN_IN_SUGGESTION_GROUP_PEOPLE_PICKER` + `canSelectAllUsersInGroup`, commit `05f0a95967`), nút "Thêm toàn bộ" (`ENABLE_GET_ALL_USER_ORG_CHART_BTN`), prop `showAllOrgchart`; hiển thị mô tả thu hồi | **[V4]** PeoplePicker viết lại, không còn đọc các cờ này. Chọn lại người duyệt khi duyệt (`needRepickApprover`, ô `repickApprover`, `ALLOW_EMPTY_APPROVER_FROM_STEP2`), người duyệt theo quy tắc, "Nhân bản bước"; gửi `approvers` và `stepApproved` lên API approve, backend ném lỗi "Cần chọn lại người approver" nếu thiếu | Mất nút chọn nhóm/thêm toàn bộ; frontend v35 chạy trên backend v4 sẽ lỗi với cấu hình cần chọn lại người duyệt |
| Ký số | v35: chỉ CMC qua RabbitMQ; frontend `DigitalSignModal` bọc `DocumentSign` (785 dòng), kéo chữ ký của chính mình; gọi `digi-sign/sign` rồi `approveWorkflow`. **[DOJI]** chỉ sửa: `removeSignature` bỏ `@Permissions(ManageUser)` (`9b9bd633fc`, 17/03/2025), Ticket 91809 (in ảnh chữ ký theo `stepName` qua `EXPORT_EFORM_MERGE_FIELD_CONFIG`, chỉ xử lý ở frontend), Bug 91358, Task 118030 | **[V4]** 3 loại ký `cmc`/`vnpay`/`internal` (VNPay ký xong backend gọi luôn `approveWorkflow`; Internal dùng chứng thư `.pfx` do job tạo). Frontend `UpdatePositionDigitalSignModal` bọc `UpdatePositionDocumentSign` (1477 dòng), nhiều chữ ký theo bước; gọi `digi-sign/sign/:type`; in chữ ký theo UUID bước (`EXPORT_E_FORM_FOLLOW_UUID`); `DocumentSign` ở core chỉ còn 17 dòng. `updateSignAccount` không `await`, không mã hoá mật khẩu, luôn ném 403 | `DigitalSignModal` v35 không biên dịch được cùng core v4; frontend v35 gọi backend v4 bị 404/400 ở hầu hết endpoint ký. Nên lấy luồng ký của v4 rồi mang phần Doji vào || Mã phiếu (`generateCode`) | `[REGION]` dùng `regionCode` | `[REGION]` dùng `otherCode`; lọc `deleted` nên số của phiếu đã xoá có thể bị cấp lại | Cần xác nhận với Doji (chưa rõ chủ ý) |
| Nhắc quá hạn | Cron cứng Thứ 2–6 (7h, 16h, 15h); setting tính theo ngày (`*_BEFORE_DAYS`) | Chạy mỗi giờ hoặc 7h hằng ngày, chỉ gửi khi hôm nay có `WorkShift`; setting tính theo giờ (`*_BEFORE_HOURS`) | Doji chưa cấu hình lịch làm việc thì không nhận mail hoặc nhận sai giờ |
| Ca làm việc (workshift) | Tính ngày kết thúc/nhắc theo `pnl` | Bỏ `pnl`, lọc theo `department` và `principals`; đổi chữ ký `getEndDate/getRemindDate/getDueDate` | Code v35 ở am, rfa, controller vẫn gọi bản cũ |
| Nhân bản phiếu (`clone-request`) | **[DOJI]** Chỉ nhận `{requestId}`; đọc 3 cờ toàn cục (`ENABLE_ONLY_CLONE_MAINCONTENT_RFA`, `DISABLE_CLONE_WF_RFA`, `ENABLE_CLONE_RFA_WITH_FILE`) và cờ request type `enableCloneOnlyMainContent`/`disableCloneWorkflow`; `copyFileRFA` bị chặn bởi `ENABLE_CLONE_RFA_WITH_FILE` | **[V4]** Nhận `options {newTitle, cloneFiles, cloneWorkflow}` từ frontend (`options` undefined thì lỗi), không còn đọc các cờ, luôn copy file; ngữ nghĩa `enableCloneOnlyMainContent` bị đảo giữa backend v35 và frontend v4 | Hành vi clone của Doji đổi; cần chốt cờ nào giữ |
| Bàn giao (hand-over) và xe (car) | hand-over: `title`, `from`/`to` kiểu Principal. car: `driver` là chuỗi kèm `tel`, `email` | hand-over: `from` kiểu User, `reason` bắt buộc, thêm entity `hand-over-history`. car: `driver` là quan hệ `DriverEntity` | Schema không tương thích dữ liệu cũ |
| Đăng nhập và xác thực | `login` đơn giản; có fallback user guest qua Graph | `login` đổi response (thêm `isTemp`, `matchDevice`, 2FA, kiểm tra thiết bị), trả 404 thay vì 401, refresh token 14 ngày thay vì 7; thêm Keycloak, JWKS, Teams, session đơn, cache user qua Redis; bỏ fallback guest; trùng route `POST auth/login` | Cần test đăng nhập đầy đủ; frontend đọc mã lỗi 401 sẽ sai |
| Phân quyền và menu | `@Permissions` cứng; Org chart/Groups/Users nằm trong rfa | Nhiều endpoint chuyển sang `ListingConfigPermissionService`; thêm quyền `AdminRFA`, `AccessAdminPage`, `CanAccessHandOver`, `ManageOnLeave`, nhóm `ECM*`; Org chart/Groups/Users chuyển sang `frontend-admin`; Header hiện icon Thiết lập theo `Manage*` nhưng `/admin` đòi `AccessAdminPage` | Role Doji có `ManageUser`/`ManageGroup`/`ManageOrganizationStructure` có thể mất menu |
| Dữ liệu và schema (MongoDB) | Collection TVTL (`notifications-tvtl`, `e-forms-tvtl`, `commentsTVTL`...), field `statusSyncTVTL`; có 5 entity TVTL (don-vi, goi-thau, hang-muc, thanh-toan, tag) | Đổi thành ECM (`notifications-ecm`...), `statusSyncECM`; bỏ 5 entity TVTL; đổi quan hệ (ManyToOne sang ManyToMany, M:M sang JSON); thêm khoảng 60 entity mới | Cần script migrate (chưa thấy trong repo); dữ liệu cũ "biến mất" khỏi app nếu không migrate |
| Danh sách người dùng/phòng ban | Gọi trực tiếp | Cache `users/paginate` theo md5 của body; `stripPII` theo người gọi | Người thường có thể nhận dữ liệu của admin khi bật `ENABLE_MASTER_DATA_CACHE` |
| API người dùng, nhóm, đính kèm, ký số | `groups/getDataGroups`, `digi-sign/sign`, `users/getDocsManual`, `log-add-in`; `attachments/rename` không cần `uuid` | `groups/get-data-groups`, `digi-sign/sign/:type`; xoá `getDocsManual` và `log-add-in`; `rename` bắt buộc `uuid`; `getDataUsers` và app-setting đổi schema body | Frontend v35 gọi sai hoặc bị lỗi 400/404 |
| Lưu trữ file | Chủ yếu SharePoint | Thêm Azure Blob/File Storage, MinIO, WOPI/OnlyOffice, upload theo chunk; `convert2pdf` nhận tham số `showWatermark` thay vì đọc setting `PREVIEW_ENABLE_SHOW_WATERMARK` | Phải cấu hình biến môi trường kho lưu trữ; watermark đổi cách bật |
| Hạ tầng backend | `apps/api` là monolith (DMS/AM/TVTL/Intranet/Dataroom theo env); lib lõi nằm trong monorepo | `apps/api` chỉ chạy RFA; lib đóng gói npm `@ngo/backend`, `@ngo/backend-entity`; thêm Redis, Kafka, RabbitMQ, ServiceBus, WebPubSub, Purview, Elastic; thêm khoảng 60 biến môi trường mới | Phải chốt phiên bản package chung; `tsconfig.base.json` v4 có 3 key trùng `@ngo/backend/dist/ts` |
| Cấu hình frontend | Một biến `BACKEND_API` | Tách `BACKEND_API_CORE/RFA/DMS/AM/...`; `ServiceBase` đổi header `fx-request-id`, timeout, session | Thiếu `VITE_BACKEND_API_*` thì toàn bộ service gọi sai địa chỉ |
| Giao diện thiết lập | Trạng thái Draft/Published/Archived | Hoạt động/Dừng hoạt động/Xoá vĩnh viễn (endpoint `active-*`, `deactive-*`, `delete-*`); UI viết lại hoàn toàn | Dữ liệu và luồng thao tác đổi |
| Xuất Excel/báo cáo | Xử lý ở client (SheetJS) | Xử lý ở server (`exportDataService`, `reportService.export*`) | Cần backend v4 |
| Trang chủ (`04.home`) | Logic Doji nằm thẳng trong file dùng chung, không có cờ: `dojiTopBarIcon`, chữ cứng "doji office", đoạn bản quyền, badge đếm số lượng | Bỏ badge đếm; thêm ẩn/hiện thẻ theo `HIDDEN_HOME` và `AccessAdminPage` | Merge theo v4 thì mất phần riêng của Doji |
| Job `tnt-api` | Gửi email thay đổi CTHS lúc 23:00 | Đồng bộ phòng ban/nhóm/người dùng từ iHRP | Mất job email CTHS |

Các điểm khác v35 có mà v4 thiếu và có thể bị mất nếu lấy nguyên v4: `DigitalSignModal`, `AppOfficeAddin` (Outlook add-in), setting `ACTIVE_CHECKBOX_TODO`, `EXTEND_DEADLINE_URGEN`, `TMS_ICON_CLOCK_NOT_LATE`, `showAllOrgchart` ở PeoplePicker, `disableSendEmail`, bảng JSON ảo hoá, cờ `DATAROOM_APP_ENABLED`, `formatDecimalNumber`, `UserService.clearCacheByLoginName`.

## Quy trình RFA: Doji đã làm gì và cần port sang v4

Rút từ 8 bản đọc sâu ở phụ lục cuối file (đọc từng hàm, đối chiếu commit của `deploy/doji` từ 08/10/2024). Nhãn: **[DOJI]** là commit của Doji, **[V4]** là v4 làm thêm. Kết quả vẫn là đọc code, chưa chạy thử.

**Kết luận ngắn:** logic quy trình mà Doji thật sự sửa rất ít. Các file lệch hàng nghìn dòng (`request.dal.ts`, `workflow-task.dal.ts`, `workflow-approve.service.ts`) hầu hết là v4 viết lại hoặc làm thêm. `request.dal.ts` không có commit nào của Doji sau 05/09/2024. `workflow-task.service.ts` chỉ có 1 dòng của Doji. Nhưng có một số thứ Doji có mà v4 không có, bảng dưới là danh sách cần xử lý.

### Thứ Doji có mà v4 không có (cần port hoặc chốt bỏ)

| Mục | Mô tả | Nguồn |
|---|---|---|
| Chuỗi phiếu liên kết `idsRelatedItems` | Lưu chuỗi phiếu tổ tiên vào field `idsRelatedItems` và tạo related item cho cả chuỗi (chỉ khi `condition.relatedItem`). v4 không có field này, chỉ link 1-1 phiếu mới với phiếu nguồn | [DOJI] commit `c99d175a36`, `e47518e60a`, `1256282e05` (21/05/2025) |
| Clone phiếu theo cờ | v35 đọc `ENABLE_ONLY_CLONE_MAINCONTENT_RFA`, `DISABLE_CLONE_WF_RFA`, `ENABLE_CLONE_RFA_WITH_FILE` và cờ request type `enableCloneOnlyMainContent`/`disableCloneWorkflow`. v4 bỏ hết, dùng `options {newTitle, cloneFiles, cloneWorkflow}` từ frontend; `options` undefined thì lỗi; `copyFileRFA` luôn copy file; ngữ nghĩa `enableCloneOnlyMainContent` bị đảo giữa backend v35 và frontend v4 | [DOJI] |
| Chặn thu hồi khi có yêu cầu hỗ trợ hoặc pingpong | Bug 96943/97649. v4 chỉ chặn khi hỗ trợ chưa xong. Frontend v4 cũng chưa chặn thu hồi khi bước sau có task pingpong ("yêu cầu bổ sung") | [DOJI] |
| Hiển thị lý do thu hồi | Bug 97311: mảng action chỉ còn `RECALL_TASK`, và frontend hiện lý do thu hồi trên task `IN_PROGRESS` (tab tổng quan). Frontend v4 chưa xử lý `REVOKE_TASK` ở chỗ này | [DOJI] |
| Thu hồi trên mobile | Có ở v35, v4 chưa có | [DOJI] |
| Nút chọn người duyệt nhanh | Nút "Chọn nhóm / Chọn người", "Thêm toàn bộ", prop `showAllOrgchart` ở PeoplePicker (setting `SHOW_BTN_IN_SUGGESTION_GROUP_PEOPLE_PICKER`, `ENABLE_GET_ALL_USER_ORG_CHART_BTN`). v4 viết lại PeoplePicker và không còn đọc các cờ này | [DOJI] commit `05f0a95967` |
| In ảnh chữ ký theo tên bước | Ticket 91809, `EXPORT_EFORM_MERGE_FIELD_CONFIG` theo `stepName`. v4 chuyển sang theo UUID | [DOJI] |
| Định dạng cột danh sách | Task 113900 (`format` cho cột danh sách) | [DOJI] |
| Thêm nhanh user từ Org chart với user nháp AD | Ticket 92488 | [DOJI] |
| `/start/:id` có Joi và `throw` 403 | v4 không có Joi và dùng `return new C403Exception` (HTTP 200, nghi bug) | [DOJI] |
| `updateReferrersAndNotify` | Gom cập nhật referrers và gửi mail chia sẻ. v4 chỉ gọi `updateReferrers`, không gửi mail `SHARE_REQUEST_WORKFLOW_ACTION` | [DOJI] Task 118030 |
| Task 118030 (gom API xử lý quy trình) | Doji làm lại với `runAfterWfAction`/`runExtrasAfterWfAction` (có `.catch`), cờ `runPostActions` cho `/start` và `/restart`, đổi checker, lưu `requestTaskAttachments` ở backend. v4 đã có kiểu "một API, backend tự cắt quyền và gửi mail" nhưng làm theo cách khác (comment trong code ghi "theo v35-1.1.16"), và frontend v4 vẫn gọi cắt quyền/gửi mail riêng cho restart, mobile start, `StampModal`, `changeChecker` | [DOJI] 18/11/2026 |

### Thứ v4 làm thêm (chỉ để biết, không phải của Doji)

Nhảy bước (`stepJumpRules`), admin thao tác thay (`isAdminRFA`), tự duyệt khi người duyệt là người trình, chọn approver theo rule, chọn lại approver (`needRepickApprover`), `block-cancel-in-step`, hội đồng bỏ phiếu, nút theo bước (`settingButton`), `copyStep`, nhiều tab danh sách mới, xuất excel bất đồng bộ, webhook ECM, Power Automate.

### Rủi ro khi trộn frontend và backend khác thế hệ

| Ghép | Kết quả |
|---|---|
| Frontend v4 với backend Doji | approve, return, request-to-change, request-to-support, submit-support đều 400 (Joi cấm `createDms`, `stepReturn`, `requestToChangeDuedate`, `requestId`); trình lại bị trùng mail |
| Frontend Doji với backend v4 | 400 khi có mail người ngoài hoặc đính file xin ý kiến/điều chỉnh; trình lại và đổi checker mất mail và cắt quyền |
| Thu hồi | Doji gọi `recall-workflow`, v4 là `revoke-workflow`: 404 cả hai chiều |

### Hành vi v4 đã đổi (có thể ảnh hưởng người dùng Doji)

- Duyệt bước cuối: v35 xoá `customStatus` (trừ danh mục đặt xe/phòng họp), v4 luôn lấy `nextData.status`.
- `generateCode`: `[REGION]` v35 dùng `regionCode`, v4 dùng `otherCode`; v4 lọc `deleted` nên số của phiếu đã xoá có thể bị cấp lại.
- Sắp xếp tiếng Việt: v4 bỏ `collation: { locale: 'vi' }` ở 3 query, nên chữ HOA đứng trước chữ thường và chữ có dấu đứng sau "z".
- Quyền phòng ban con: v4 sửa lỗi regex nên người có quyền "AndSubDepartments" thấy nhiều phiếu hơn.
- Uỷ quyền: `getValidSettings` đổi `||` thành `&&`.
- Đếm danh sách việc cần xử lý: v35 đếm số phiếu, v4 đếm số task, không loại trùng.
- Nghi vấn hồi quy ở v4 (chưa chắc): `hasNext` bỏ `lookupFirst` nên sai khi lọc theo `additional.*`; `type=AllRequest` dùng trường không có thật `viewer` và bỏ qua điều kiện quyền; nhánh "Đang theo dõi phiếu người khác" và phiếu Returned có thể không lọt `$match` đầu.

Đính chính: `workflow.service.ts` ở `backend-rfa` v4 dài 1874 dòng. Con số 58 dòng ở phần `backend-core-entity` là bản trong repo đó, logic chính nằm ở `backend-rfa`.
## Rủi ro cao cần xem trước khi merge

| # | Vấn đề | Repo |
|---|---|---|
| 1 | Đổi tên `recall` sang `revoke` (route, enum, mẫu email, thông báo); dữ liệu cũ của Doji dùng mã cũ | backend-rfa, frontend-rfa |
| 2 | Task 118030 của Doji không có trong v4; payload `workflow-actions` đổi, dễ bị 400 hoặc gửi trùng mail/phân quyền | backend-rfa, frontend-rfa |
| 3 | Đổi tên collection/field TVTL thành ECM, v4 bỏ 5 entity TVTL mà v35 vẫn dùng; chưa có script migrate | backend-core-entity |
| 4 | Job nhắc quá hạn đòi `WorkShift` hôm nay và đổi setting từ DAYS sang HOURS; Doji chưa cấu hình lịch làm việc thì không nhận mail | backend-rfa, backend-core-lib |
| 5 | Cache `users/paginate` theo md5 body nhưng `stripPII` theo người gọi, người thường có thể nhận dữ liệu của admin (chỉ khi bật `ENABLE_MASTER_DATA_CACHE`) | backend-core |
| 6 | `auth.guard.ts` đổi lớn (Keycloak, JWKS, Redis cache), bỏ fallback guest user qua Graph; `login` đổi response, trả 404 thay vì 401 | backend-core, backend-core-lib |
| 7 | Phân quyền lệch: Header hiện icon Thiết lập theo `Manage*` nhưng route `/admin` đòi `AccessAdminPage`, người thiếu quyền bị đẩy về `/home` | frontend-admin |
| 8 | Hai nghi vấn bug ở v4: `start/:id` dùng `return` thay vì `throw` 403; `integration.service` luôn tắt kiểm tra TLS cho URL https | backend-rfa |
| 9 | `updateSignAccount` gọi `map` không `await`, không return; controller không còn mã hoá mật khẩu | backend-core |
| 10 | Cây `workflow-permission` bị trùng ở 2 repo v4 (core-entity và backend-rfa) và hai bản đã lệch nhau; cần xoá `36.RunningSubmitOpinionDefaultCondition copy.ts` | backend-core-entity, backend-rfa |
| 11 | Ký số: `encrypt` chỉ là XOR với khoá hard-code ở cả hai bên. v35 ghi log nguyên SOAP (kèm mật khẩu đã giải mã và PDF) và gọi CMC qua http. v4 hard-code khoá và mật khẩu trong `digi-sign.service.ts` (dòng 661-662), đoạn tắt TLS của VNPay không có tác dụng; `updateSignAccount` v4 luôn ném 403, không `await`, không mã hoá mật khẩu | backend-core, backend-core-lib |

Ngoài ra, cả hai bên đều còn secret Azure AD hard-code làm giá trị dự phòng trong `auth.guard`. Báo cáo không ghi lại giá trị, nên cần rà và xoay (rotate) secret.

## Đề xuất hướng làm

- Lấy v4 làm nền, rồi port có chọn lọc phần riêng của Doji từ v35 dưới dạng cờ setting thay vì sửa thẳng vào file dùng chung.
- Lập danh sách cần port: Task 118030, logic Doji ở `04.home`, các setting riêng, cùng các mục "Mất khi merge" ở từng repo.
- Chuẩn bị script migrate MongoDB và kế hoạch đổi tên `recall` sang `revoke` cho dữ liệu cũ trước khi cho Doji chạy bản mới.
- Triển khai backend và frontend cùng thế hệ, kèm bộ biến môi trường mới.

---

# Chi tiết theo repo


## backend-rfa

Quy ước đường dẫn: `libs/rfa/src/...` = lib RFA (v35: `ngo-backend/libs/rfa/src`, v4: `backend-rfa/libs/rfa/src`); `jobs/rfa-jobs/...` = job nền; `apps/api/...` = app API.

Cách đọc kết quả (quan trọng): v35 (`deploy/doji`) là bản **cũ hơn** v4. Qua `git log` của v35: nhánh Doji tách khỏi v35 từ commit `a349e12c55` (08/10/2024), và với riêng `libs/rfa` + `jobs/rfa-jobs` + `apps/api` chỉ có khoảng 19 commit không-merge sau mốc đó (mới nhất là Task 118030 ngày 18/11/2026). Còn v4 (repo `backend-rfa`) có hơn 900 commit từ 06/2025, và đã `Copy code v35 to v4` (27/11/2025). Vì vậy phần lớn dòng lệch (đặc biệt các số "lines_only_v4" rất lớn) là **v4 đi trước / refactor / tối ưu**, không phải logic riêng của khách. Phần thật sự đáng lo là: (1) mấy thay đổi riêng của Doji chưa/không giống trong v4, (2) thay đổi hợp đồng API và schema của v4 so với dữ liệu + frontend đang chạy của Doji.

### Tóm tắt

- v35-Doji **không hard-code tên khách** trong `libs/rfa` (grep "doji" = 0 kết quả). Tuỳ biến Doji nằm ở: (a) cron hard-code Thứ 2–Thứ 6, (b) tính năng recall phê duyệt, (c) gộp API xử lý quy trình (Task 118030), (d) vài tính năng nhỏ đã được port sang v4 từ trước. Hầu hết cờ cấu hình khác là `APPSETTINGS_CODE.*` trong DB (v4 vẫn giữ các key đó).
- **Cao – Task 118030 (Doji gộp "nhiều API nối tiếp" thành 1 API) KHÔNG có trong v4**. v35: `/approve`, `/reject`, `/return`, `/start/:id`... tự gửi mail, tự break permission, tự `shareOutside`, tự lưu `requestTaskAttachments` ở BE (`WorkflowSendEmailService.runAfterWfAction/runExtrasAfterWfAction`, `updateReferrersAndNotify`, cờ `runPostActions`). v4: vẫn kiểu cũ (frontend gọi `break-permissions-*`, `send-email-after-*`...), và còn bỏ `shareOutside`, `requestTaskAttachments` khỏi Joi của `workflow-actions`. Trộn FE/BE khác thế hệ sẽ hoặc **mất mail/phân quyền** hoặc **gửi trùng mail** hoặc **400**.
- **Cao – đổi tên route/enum "recall" (Doji) → "revoke" (v4)**: `POST workflow-actions/recall-workflow` → `revoke-workflow`; `WorkflowActionType.RECALL_TASK 'recall-task'` → `REVOKE_TASK 'revoke-task'`; `EmailTemplate.TASK_RECALL` → `TASK_REVOKE`; `NotifAction.HAS_RECALL_TASK` → `HAS_REVOKE_TASK`; log `RECALL_TASK` → `TASK_REVOKE`. Dữ liệu cũ của Doji (lịch sử action, mẫu email, thông báo) dùng mã cũ.
- **Cao – job nhắc quá hạn**: v35 chạy cron Thứ 2–6 (7h, 16h, 15h). v4 bỏ cron hard-code, chạy mỗi giờ/7h hằng ngày nhưng **chỉ gửi nếu hôm nay có bản ghi `WorkShift`**; đồng thời đổi setting từ `*_BEFORE_DAYS` sang `*_BEFORE_HOURS`. Nếu Doji chưa cấu hình lịch làm việc/giờ thì sẽ **không gửi mail** hoặc gửi sai thời điểm.
- **Cao – schema/entity đổi không tương thích dữ liệu cũ**: `hand-over` (v35: `title`, `from`,`to` kiểu Principal; v4: `from` kiểu User, `reason` bắt buộc, thêm `history` → entity mới `hand-over-history`), `car` (`driver` từ chuỗi + `tel`,`email` → quan hệ `DriverEntity`), `request` (v4 bỏ `idsRelatedItems`, thêm nhiều field/collection).
- **Cao – API `clone-request` đổi hợp đồng**: v35 chỉ nhận `{requestId}` và đọc cờ toàn cục `ENABLE_ONLY_CLONE_MAINCONTENT_RFA`/`DISABLE_CLONE_WF_RFA`/`ENABLE_CLONE_RFA_WITH_FILE`; v4 nhận thêm `options {newTitle, cloneFiles, cloneWorkflow}` và **không còn đọc** 3 cờ đó (chỉ còn khai báo enum).
- **Cao – `apps/api` của v35 là monolith** (bật module DMS/AM/TVTL/Intranet/Dataroom theo env, seed core+dms+am); v4 chỉ chạy RFA, bỏ seed, cổng cố định `28291`, gọi service core qua `BACKEND_API_CORE`. Chức năng `libs/am` (phiếu giao việc/báo cáo hoàn thành của Doji) **nằm ngoài repo này** – cần xác nhận ở repo khác.
- TB – v4 chuyển rất nhiều thứ sang `@ngo/backend` + `@ngo/backend-entity` (import đổi toàn bộ, `ListingConfigEntity` chuyển ra package ngoài). Khi merge phải chốt phiên bản package chung (v4: `@ngo/backend 0.7.73`, `@ngo/backend-entity 0.2.24`).
- v4 có 2 điểm đáng nghi là bug/giảm an toàn: `POST workflow-actions/start/:id` dùng `return new C403Exception` (không `throw`, Doji đã sửa thành `throw`); `integration.service` luôn `rejectUnauthorized:false` cho URL https (v35 chỉ bật khi `ENABLE_HTTPS_AGENT`).

### Rủi ro cao cần xử lý trước

| File | Vấn đề | Đề xuất |
|---|---|---|
| libs/rfa/src/controllers/workflow-actions/workflow-actions.controller.ts, workflow-actions.validation.ts, services/workflow/workflow-sendemail.service.ts, workflow-start/approve/reject/return/skip/keep-decision/request-to-change/request-support.service.ts, controllers/request/request.controller.ts | Task 118030 chỉ có ở v35 (mail/phân quyền/shareOutside/attachments do BE tự chạy; `runPostActions`; `updateReferrersAndNotify`). v4 giữ mô hình FE gọi nối tiếp và bỏ `shareOutside`, `requestTaskAttachments` khỏi Joi. | Chốt MỘT mô hình. Nếu giữ FE Doji (gọi 1 API) thì port 118030 sang v4 (nhớ quyết định cờ `runPostActions`, phiên bản `amv-api` đang gọi `startWorkflow`). Nếu theo v4 thì FE Doji phải revert phần 118030. Deploy BE và FE cùng lúc (theo `.plans/PLAN-118030.md`). Kiểm tra Joi có chặn field lạ hay không (chưa chắc, `JoiValidationPipe` nằm trong package ngoài). |
| libs/rfa/src/services/workflow/workflow-recall.service.ts (chỉ v35) ↔ workflow-revoke.service.ts (chỉ v4); consts/index.ts; entities/workflow-task/workflow-task.entity.ts; entities/notification/notification.entity.ts | Cùng chức năng "thu hồi phê duyệt" nhưng đặt tên/ mã khác (route, enum, mẫu email, notif, activity log). v4 có thêm cập nhật `updateUserHandle`, websocket, giữ lại action cũ khi thu hồi. | Giữ hướng v4 (tên `revoke`, code mới hơn) nhưng cần: map route FE `recall-workflow`→`revoke-workflow`; seed/migrate `EmailTemplate` `TASK_RECALL`→`TASK_REVOKE`, notif `HAS_RECALL_TASK`→`HAS_REVOKE_TASK`; xử lý dữ liệu lịch sử `recall-task`. Lưu ý `PermissionNames.RUNNING_RECALL` vẫn còn ở cả hai, v4 thêm điều kiện `runningRevoke...` song song – cần kiểm tra cấu hình quyền bước. |
| jobs/rfa-jobs/src/app/jobs/overdue-mail.ts, notificationNeedToHandleMail.ts, skip-task-overdue.ts, remind-meeting-schedule.ts | Hành vi job đổi: bỏ cron Thứ 2–6; thêm điều kiện có `WorkShift` hôm nay; setting DAYS→HOURS; skip-task cho phép `hoursSkip = 0` (bỏ qua ngay) và chọn outcome mặc định; nhắc họp từ "mỗi 10 phút trong 30 phút" sang "khoảng 25–30 phút trước". | Giữ hướng v4 nhưng phải chuẩn bị dữ liệu: bản ghi WorkShift, giá trị `UPCOMING_*_BEFORE_HOURS`, biến env cron (`CRON_NOTIFICATION_NEED_TO_HANDLE_MAIL`, `CRON_SEND_MAIL`...). Nếu Doji muốn giữ Thứ 7/CN không gửi mail thì cấu hình WorkShift hoặc đặt env cron `1-5`. |
| libs/rfa/src/entities/hand-over/hand-over.entity.ts, controllers/hand-over/*, services/hand-over/hand-over.service.ts | Mô hình bàn giao thay đổi hoàn toàn (xem chi tiết bên dưới). Collection Mongo `hand-over` cùng tên nhưng khác cấu trúc. | Giữ v4 nhưng viết migration dữ liệu từ `{title,from,to}` sang `{from,reason,history}`; FE màn bàn giao phải theo v4. |
| libs/rfa/src/entities/car/car.entity.ts, controllers/car/car.validation.ts, services/car/car.service.ts | `driver` từ chuỗi (+ `tel`, `email`) sang `ManyToOne DriverEntity` (entity/controller/service mới). | Giữ v4, cần migration tạo Driver từ dữ liệu xe cũ; kiểm tra FE form đặt xe. |
| libs/rfa/src/controllers/request/request.controller.ts + services/request/request.service.ts (`clone`) | `/clone-request` đổi payload và bỏ 3 cờ toàn cục clone. Doji nếu đang bật `ENABLE_ONLY_CLONE_MAINCONTENT_RFA`/`DISABLE_CLONE_WF_RFA`/`ENABLE_CLONE_RFA_WITH_FILE` sẽ mất tác dụng. | Giữ v4; thêm lớp tương thích (nếu không gửi `options` thì suy ra từ cờ cũ) hoặc ghi rõ vào hướng dẫn nâng cấp. |
| apps/api/src/app/app.module.ts, apps/api/src/main.ts, apps/api/webpack.config.js, jobs/rfa-jobs/src/app/app.module.ts | v35 = monolith nhiều module (DMS, AM, TVTL, TVTL-TT, Intranet, Dataroom) + seed core/dms/am; v4 = chỉ RFA, bỏ seed, cổng cố định 28291, `crossServiceProvider` (`BACKEND_API_CORE`, `BACKEND_API_RFA`), Azure managed identity OIDC cho Cosmos Mongo, `ensureIndexes:false` ở API. | Xác định rõ mô hình triển khai Doji sau merge (monolith hay tách). Nếu Doji dùng AM/DMS cùng process thì không thể thay bằng app.module của v4 nguyên trạng. |
| libs/rfa/src/services/integration/integration.service.ts | v4 luôn dùng `https.Agent({rejectUnauthorized:false})` cho URL https, không còn phụ thuộc cờ `ENABLE_HTTPS_AGENT`. | Đưa lại điều kiện theo cờ (hoặc chỉ cho phép khi cờ bật) trước khi lên môi trường khách. |
| libs/rfa/src/controllers/workflow-actions/workflow-actions.controller.ts (`workflowStart`) | v4: `return new C403Exception(...)` (trả về chứ không `throw` → HTTP 200). v35 (118030): `throw`, và cho phép cả người tạo lẫn người trình. | Lấy cách của Doji (`throw`) khi merge. |
| libs/rfa/src/services/workflow-task/workflow-task.dal.ts, request/request.dal.ts | v4 bỏ `collation: { locale: 'vi' }` ở nhiều câu sort/aggregate (commit "xóa sort collation" của v4) → thứ tự sắp xếp tiếng Việt có thể khác. | Chấp nhận (tối ưu hiệu năng) hoặc xác nhận với Doji; chưa chắc ảnh hưởng nghiệp vụ. |

### Chi tiết theo chức năng/thư mục

**1. Quy trình phê duyệt (workflow-actions, workflow/*)**

- `libs/rfa/src/controllers/workflow-actions/workflow-actions.controller.ts` + `.validation.ts` — loại: thêm tính năng + đổi hợp đồng API. v35: Joi có `shareOutside`, `requestTaskAttachments`, schema `workflowStartValidation {rfaRelatedItemsId}`; `/start/:id` nhận `{rfaRelatedItemsId}` và gọi `startWorkflow(..., true)`; có route `recall-workflow`. v4: bỏ `shareOutside`/`requestTaskAttachments`, thêm `requestToChangeDuedate`, `createDms`, `stepApproved`, `approvers`, `dataEformRequest`, `disableSendMail`, `stepReturn`, `listUuidStepJump`, `restartWfReqAutoCancel`, `requestId`; thêm route `approve-automate-auth`, `reject-automate-auth`, `cancel-by-ecm`, `revoke-workflow`. Đề xuất: giữ v4 làm nền, port 118030 (xem Rủi ro cao). Rủi ro: Cao.
- `libs/rfa/src/services/workflow/workflow-sendemail.service.ts` — v35-only: `runAfterWfAction`, `runExtrasAfterWfAction` (gộp mail + break permission + share người ngoài + cập nhật referrers sau action), `RequestService` inject `forwardRef`. v4 giữ `sendMailAfterWfAction`/`sendMailAfterWfAction2` do `workflow.controller` gọi. Phần còn lại là refactor + thêm cờ `DISABLE_SEND_MAIL_BY_LOGIN_NAME` (v4 chặn fallback `workEmail || loginName`; v35 luôn fallback). Rủi ro: Cao.
- `libs/rfa/src/services/workflow/workflow-start.service.ts` — v35-only: tham số `runPostActions`, hàm `runAfterStartWorkflow` (tự break permission + gửi mail sau khi trình/trình lại; gọi `decentralizaViewRelatedItem` với `rfaRelatedItemsId`), `sendEmailAfterStartWorkflow`. v4 thêm `listUuidStepJump`/`stepJumpSettingStartWorkflow`, approver theo rule, sao chép bước... Rủi ro: Cao (cùng nhóm 118030).
- `workflow-approve.service.ts`, `workflow-return.service.ts`, `workflow-reject.service.ts`, `workflow-keep-decision.service.ts`, `workflow-request-to-change.service.ts`, `workflow-request-support.service.ts`, `workflow-skip.service.ts` — v35: nhận thêm tham số cuối `requestId, sendMail, sendMailByTemplate, updateReferrers, shareOutside`, gọi `runAfterWfAction`. v4: xử lý `shareOutside` ngay trong service (`if (shareOutside) this.requestService.shareOutside(...)`) và có thêm các tính năng mới (approver tự chọn, `createDms`, `stepApproved`, `dataEformRequest`, `disableSendMail`, nhắc "người xử lý hiện tại", webhook...). Loại: thêm tính năng + khác kiến trúc. Giữ v4 + port phần 118030. Rủi ro: Cao (approve/return/reject), TB (skip, keep-decision, request-support).
- `workflow-approver-and-step.service.ts` — v35-only: BE tự `breakPermissionAfterAddTask` khi thêm/đổi người duyệt/checker (118030). v4 có thêm logic bước (sao chép bước, rule chọn approver, gửi mail `TASK_REMOVE_APPROVE`...). Gộp với nhóm 118030. Rủi ro: TB.
- `workflow-cancel.service.ts`, `workflow-expanded.service.ts` — chủ yếu refactor/tối ưu (v4 có thêm `cancelWorkflowByEcm`, đọc `CONFIG_DELETED_REQUEST` có `catch` log). Cả hai cùng gửi mail huỷ xe (`ID_CATEGORY_CAR_BOOKING`). Rủi ro: TB. Chưa phân tích sâu từng nhánh.
- `workflow-recall.service.ts` / `workflow-revoke.service.ts` — xem Rủi ro cao (về nội dung gần như trùng, v4 thêm cập nhật người xử lý + websocket). Rủi ro: Cao (do đổi tên).
- `services/workflow/type.ts` — v35 chỉ có type nhỏ (ISendMailByTemplate, IShareOutside, IUpdateReferrers từ 118030); v4 thêm hàm `buildExpressionParser`, `evaluateRule` (rule engine chuyển bước). Rủi ro: Thấp.
- `services/workflow-task/workflow-task.service.ts` & `workflow-task.dal.ts` & `controllers/workflow-task/*` — màn "Việc cần xử lý" (todo): v4 viết lại truy vấn theo `firstLoad`, bỏ collation 'vi', thêm API `get-voting-board-member`, `check-next-step-need-repick-approver`, `findAll`. Cùng đọc các cờ `SHOW_REUQEST_RETURNED_IN_TODO`, `ENABLE_EASY_LOAD_TODO`, `LIST_DISABLE_*_FOR_VIEW_RFA`. Loại: tối ưu + thêm tính năng. Giữ v4. Rủi ro: TB (chưa phân tích sâu logic filter từng loại todo).
- `services/workflow-permission/*` (core config, condition factory...) — v4 mở rộng cấu hình bước (xem mục "Cấu hình bước quy trình" bên dưới) và thêm các điều kiện mới (xem "Chỉ có ở v4"). v35 không có phần nào mà v4 thiếu, ngoại trừ nhóm `runningRecall` (vẫn tồn tại ở cả hai). Rủi ro: TB (thay đổi phân quyền/workflow).
- `services/workflow-setting/workflow-setting.service.ts`, `controllers/workflow-setting/*`, `controllers/workflow/*`, `controllers/workflow-rule/*`, `services/workflow-rule/workflow-rule.service.ts` — v4 thêm API active/deactive/delete/`change-approve-with-dep-infor`, `copy-step`, `load-workflow-task/:id`, filter `FilterWorkflowSetting`; `workflow-rule` có thêm kiểu trả `ApplyRuleV2Result` (v35 có `applyRuleImpl` riêng). Giữ v4. Rủi ro: TB. Chưa phân tích sâu `workflow-rule.service` (hai bên cùng quy mô nhưng khác nhiều dòng).
- `services/workflow-delegation-setting/*`, `controllers/workflow-delegation-setting/*` — khác nhau ~75–80 dòng (refactor + cải tiến), chưa phân tích sâu. Rủi ro: Thấp–TB.

**2. Cấu hình bước quy trình (entity/JSON config)**

- `services/workflow-permission/01.core/02.class-object/02.WorkflowStepConfig.ts`, `01.WorkflowConfig.ts`, `01.json/01.IJsonWorkflowConfig.ts` — thay đổi kiểu: v35 giữ `stepJumpSetting` phẳng (`jumpSetting_*`, `emailSetting_*`, `percentComplete_*`, `status_*`, `inactive_status_*`). v4 tách thành type `StepJumpSetting` và thêm `stepJumpRules` (rule engine), `rulesSelectApprover`, `approverType`, `skipWhenNoHandler`, `skipWhenDuplicate*`, `settingButton`, `settingIntegration`, `settingAllowValidate`, `typeSignDigital`, các cờ mượn/trả tài liệu (`extendBorrowing`, `warehouseExport`...), `supplementaryRequestHandlingMethod`, ... Vẫn đọc được `stepJumpSetting` cũ (v4 còn dùng ở `request-car`, `request-meeting`, `workflow-approver-and-step`). Là tập mở rộng, an toàn với dữ liệu cũ. Rủi ro: TB (do khối lượng cấu hình mới, cần kiểm thử màn thiết lập quy trình).

**3. Phiếu (request) & clone/copy**

- `services/request/request.service.ts` (v35 ≈5.7k dòng / v4 ≈8.1k dòng) — phần v35-only thực sự: `updateReferrersAndNotify` (118030) và logic clone dùng cờ toàn cục + cờ theo loại phiếu (`requestType.enableCloneOnlyMainContent`, `disableCloneWorkflow`). Các hàm còn lại như `checkPermissionViewTask`, `updatePMSWorkflow`, `getAllDelegatedOfRequest`, `copyFileRFA`, `saveAdditionalInfo`, `updateMainDocHistory`, `callWebhooksAfterUpdateReferrers`... **vẫn có trong v4** (khác chữ ký/refactor). Điều kiện `createdNewRequestFromRequest` (Task 92935 Doji) khác: v35 lấy `idsRelatedItems` từ field `RequestEntity.idsRelatedItems`; v4 đã bỏ field này và xử lý liên kết phiếu ở nhánh `condition.relatedItem && !condition.urlCreateAPI` (chưa chắc cách lấy danh sách phiếu liên quan có tương đương hoàn toàn). v4 thêm: PDF export theo `ExportSetting`, sign VNPay, tích hợp tạo phiếu, người đã xem, quyền xem phiếu (nhiều điều kiện hơn: 14 điều kiện c1..c14 ở v35, v4 mở rộng), sinh mã phiếu theo `requestType` prefix có `counterCode`... Rủi ro: Cao (file lõi, bản v4 lớn gấp ~1.5 lần) nhưng nên giữ v4 và port phần 118030.
- `services/request/request.dal.ts`, `request-permission.service.ts`, `controllers/request/request.controller.ts` + `.validation.ts` — v4 thêm rất nhiều route (xem mục "API chỉ có ở v4"), truy vấn "phiếu của tôi" có `usersViewed`, `currentHandler`; v35-only chỉ còn là code cũ (ví dụ `contentSearch`, đếm bằng `wflDelegationService.paginate`). Phân quyền xem phiếu: cờ `CAN_NOT_VIEW_REQUEST_AFTER_DONE_REVIEW_ENABLE`, `LIST_DISABLE_*_FOR_VIEW_RFA` có ở cả hai. Rủi ro: TB–Cao (thay đổi phân quyền xem phiếu, chưa phân tích sâu từng điều kiện `c1..c14`).
- `services/request/request-create-a-copy.service.ts`, `exclusive-request.service.ts`, `request-migrate.service.ts` — không đáng kể (xem cuối).
- `services/request/request-car.service.ts`, `request-meeting.service.ts` — đặt xe/phòng họp: v4 thêm driver, kiểm tra trùng, API `findAll`; v35 có vài `aggregate` ($concat/$set) mà v4 viết lại. Chưa phân tích sâu; rủi ro TB.
- `services/request/export-pdf/amvn/*` — `request-pdf-amvn.service.ts` (v4 thêm ~50 dòng), `request-pdf-amvn-fa.service.ts` (v4 +~30) — logic xuất PDF riêng AMVN, không liên quan Doji; `convertion/*` chỉ khác format. Rủi ro: Thấp.
- `services/related-item/related-item.service.ts` — v35 có commit Doji 92430 thêm `status: req?.status`; v4 đã có `key:'status'`. Không đáng lo.

**4. Bàn giao (hand-over), xe, báo cáo, thông báo, số đếm**

- `entities/hand-over/hand-over.entity.ts`, `controllers/hand-over/hand-over.controller.ts` + `.validation.ts`, `services/hand-over/hand-over.service.ts` (v35 ~250 dòng → v4 ~1500 dòng) — v35: bản ghi `{title, from: Principal, to: Principal, reason?}`, route `POST /hand-overs/change-approver {from,to}`. v4: `{from: User, reason!, history: HandoverHistoryEntity[]}` + route mới `get-list`, `from-users`, `requests`, `workflows`, `preview-change-workflow`, `change-workflow`, `change-requester`, `:id/touch`, `preview-change-approver-requests`, `change-approver-specified-requests`, `share-requests`, và tiện ích `hand-over-workflow.util.ts`. Đây là tính năng mới, thay thế mô hình cũ. Đề xuất: giữ v4 + migration; FE phải đổi. Rủi ro: Cao.
- `entities/car/car.entity.ts`, `controllers/car/car.controller.ts` + `.validation.ts`, `services/car/car.service.ts` — như Rủi ro cao. Thêm `driver/*`. Rủi ro: Cao.
- `controllers/report/report.controller.ts` (v35 ~1.5k tokens-rút → v4 +968 dòng), `services/report/report.service.ts` (v4 +2000 dòng), `report.validation.ts`, `category-report.service.ts`, `fa-control-sheet.service.ts`, `request-status-report.service.ts`, `report/index.ts` — v4 thêm nhiều báo cáo (business-trip, KPI evaluation, work-day approval, IT ticket, SLA, request-arising, export Excel, trạng thái đồng bộ). v35 có thêm hằng quyền `ViewAllCategoryReport/ViewCategoryReport` nhưng **trùng giá trị** với `ViewAllFAReport/ViewFAReport` và v4 vẫn kiểm tra quyền FA cho báo cáo category, nên không mất quyền. Rủi ro: TB. Chưa phân tích sâu từng hàm của `report.service.ts` (rất lớn).
- `services/report/legal-report.service.ts`, `rfa-control-sheet.service.ts`, `rfc-control-sheet.service.ts`, `rfa-time-report.ts`, `report-detail-service.ts` — gần như không đổi (chỉ format) — "không đáng kể".
- `services/count-sidebar/count-sidebar.dal.ts` + `.service.ts` + `controllers/count-sidebar/*` — v4 giới hạn số phép đếm song song, đọc cấu hình từ `ListingConfig.countingKey` tối ưu hơn; cùng dùng `LIST_DISABLE_*_FOR_VIEW_RFA`; thêm route `document-borrow-dashboard`. Giữ v4. Rủi ro: Thấp–TB.
- `services/notification/notification.service.ts`, `controllers/notification/*`, `entities/notification/notification.entity.ts` — v4 đổi cách gửi websocket (chuyển sang `RequestService.sendMessageWebsoket`), thêm `NotifAction` (`REMOVE_SHARE`, `NO_ACTION`, `HAS_REVOKE_TASK`, `EXPORT_DATA_EXCEL_FILE`, `SUBMIT_NEXT_APPROVERS`) và **bỏ** `HAS_RECALL_TASK`. Rủi ro: TB (do thông báo recall cũ).
- `services/email/email.service.ts` — v4 thêm ~600 dòng (cờ `DISABLE_SEND_MAIL_BY_LOGIN_NAME`, link mở form cấu hình được `rfaMailOpenFormUrl` / bỏ dấu `/` thừa — bug 118389, nhiều khoá `EmailParseKeys` mới). Giữ v4. Rủi ro: TB. Chưa kiểm tra từng khoá thay thế mail.
- `services/integration/integration.service.ts` — tạo DMS từ RFA: v4 nhận `user` tham số, thêm xử lý nhiều hơn (`API_CREATE_DMS_FROM_RFA`); v35 luôn lấy `currentUser` từ request. v4 đổi cách tạo https agent (xem Rủi ro cao). Rủi ro: TB.
- `services/request-type/request-type.service.ts`, `controllers/request-type/*`, `services/request-category/*`, `controllers/request-category/*`, `services/form-template/*`, `controllers/form-template/*`, `services/proposal-document-template/*`, `controllers/proposal-document-template/*` — v4 thêm bộ API quản trị dạng chuẩn (`findAll`, `get-data`, `active/deactive/delete`, `check-can-delete-categories`, `check-exist-export-template-name`) kèm filter type; v35 chỉ có CRUD cơ bản. Không thấy phần nào của v35 mà v4 thiếu. Rủi ro: Thấp–TB (chưa phân tích sâu từng service).
- `entities/*` còn lại (comment, document, dataroom, e-form, meeting…): chỉ khác format/import — "không đáng kể". Có thay đổi thực: `eform-setting` (v4 thêm `mappingRules`), `request-category` (thêm `groupAdmin`), `workflow-task` (thêm `jobAction`, `COPY_STEP`, `REVOKE_TASK`, bỏ nhãn `REMOVE_STEP`), `workflow-setting/form-template/proposal-document-template` (thêm interface filter), `request` (v4 thêm `usersViewed`, `processedBy`, `currentHandler`, `usersViewedMap`, `urlDTR`, `documentBorrowStatus`, `paymentStatus`, `autoShareRequestWith`, bỏ `idsRelatedItems`). Các field mới đều tùy chọn, không phá dữ liệu cũ.
- `consts/index.ts` — v4 thêm ~380 dòng khoá `APPSETTINGS_CODE`/`EmailTemplate`/... (mới như `UPCOMING_*_BEFORE_HOURS`, `CHUNK_SIZE_JOB_MAIL_NOTIFICATION_REQUEST_PROCESSED`); v35-only: `TASK_RECALL`, `RECALL_TASK`, `ViewAllCategoryReport`, `ViewCategoryReport`.
- `utils/excel.ts`, `utils/misc.ts`, `utils/parsequery.ts` — tiện ích v4 mở rộng (v4 thêm 50–70 dòng mỗi file). Rủi ro: Thấp.
- `module.ts`, `entities/index.ts`, `services/index.ts`, `controllers/index.ts`, `services/request/index.ts`, `environments/index.ts`, `seeds/index.ts` — khai báo/đăng ký: v4 thêm WebSocketModule (`/api/rfa/websocket`), entity/service/controller mới; `environments` v4 có `isDev`, `spUrl`. Không đáng lo.

**5. Job nền (jobs/rfa-jobs)**

- `jobs/overdue-mail.ts`, `notificationNeedToHandleMail.ts` — xem Rủi ro cao. Thêm: `notificationNeedToHandleMail` v4 gửi theo chunk (`CHUNK_SIZE_JOB_MAIL_NOTIFICATION_REQUEST_PROCESSED`, `DELAY_TIME_...`). v35 là bản Doji (Task 88467, 335b4625f5). Rủi ro: Cao.
- `jobs/skip-task-overdue.ts` — v4: log chi tiết, `hoursSkip === 0` = bỏ qua ngay, truyền `t.dueDate`, ghi chú riêng cho trả về/từ chối (`RETURN_NOTE`, `REJECTED_NOTE`), mặc định outcome APPROVED (chưa chắc cách xử lý mặc định ở v35 khi không đặt `outcomeAfterSkip`). Rủi ro: TB (đổi hành vi bỏ qua bước quá hạn).
- `jobs/auto-cancel-overdue.ts` — v4 thêm `CANCEL_NOTE`, cờ `ENABLE_CANCEL_REQUEST_TASK_DRAF_FOR_REQUEST_TO_UPDATE`, lọc theo `workflowCancelRequest`/mẫu quy trình. Cả hai đều có nhánh `'5'` (Doji d2add91227 đã nằm trong v4). Rủi ro: TB.
- `jobs/remind-meeting-schedule.ts` — xem Rủi ro cao (đổi tần suất/khung nhắc, dùng regex ngày thay vì `$dateFromString`, lấy `FORM_TEMPLATE_MEETING_ID`). Rủi ro: TB.
- `services/overdue-mail/workflow-task/overdue-workflow-task.ts`, `mail/mail.service.ts` — khớp với đổi hours/days ở trên. Rủi ro: TB.
- `services/digi-sign/digi-sign.service.ts` (v35 350 dòng → v4 1116 dòng) — v4 mở rộng lớn: hỗ trợ CMC (SOAP eSign), cấu hình vị trí chữ ký, gửi mail kết quả ký, tạo DMS sau khi ký xong, retry (`MAX_COUNT_RE_SIGN_CKS`) + readme riêng. `main.ts` v4 có chế độ job `IS_DIGISIGN_JOB`. v35 chỉ có chế độ ký INTERNAL (Aspose). Giữ v4. Rủi ro: TB (chưa phân tích sâu từng nhánh).
- `jobs/rfa-jobs/src/app/app.module.ts`, `main.ts`, `environments/index.ts`, `jobs/index.ts`, `services/index.ts` — v4: MikroORM `forRootAsync` + Azure OIDC, RabbitMQ chỉ bật khi có `digiSignExchange`, thêm biến env cron cho từng job, `spUrl`, `isDigiSignJob`. Không đáng lo về logic, nhưng cần bộ env mới.

**6. Hạ tầng / build**

- `apps/api/src/app/app.module.ts`, `main.ts`, `webpack.config.js`, `project.json`, `jobs/rfa-jobs/project.json`, `package.json`, `README.md` — xem Rủi ro cao. `package.json`: tên `ngo-backend` → `ngo-backend-rfa`; xoá hơn 40 script chạy riêng từng khách (dojisit, amvn*, ngosit...), thêm script v4 (`rfav4`, `afotech`, `kdi`, `thadicosit`...); thêm phụ thuộc `@ngo/backend`, `@ngo/backend-entity`, `cross-env`, `dotenv`; nâng `fanxipan-cli` 1.0.10→1.0.26; bỏ `@azure/msal-node`, `express-http-context`. Rủi ro: TB (ảnh hưởng quy trình build/deploy của Doji, script `dojisit` sẽ mất).
- `libs/dms/src/controllers/misc/misc.controller.ts` (hàng `moved-path`) — **ghép nhầm**: v35 là `DMS misc.controller` (hàm `getPnl`), v4 là `libs/rfa/src/controllers/misc/misc.controller.ts` (healthcheck/ip/time/version...). Hai file không cùng chức năng; `getPnl` của DMS không liên quan repo rfa. Không phân tích tiếp.

### Chỉ có ở v35

| File | Là gì | Kết luận |
|---|---|---|
| libs/rfa/src/entities/listing-config/index.ts, listing-config.entity.ts | Entity cấu hình danh sách/đếm sidebar | **Không mất**: v4 đã chuyển `ListingConfigEntity` sang package `@ngo/backend-entity` (service/controller listing-config vẫn còn ở v4). |
| libs/rfa/src/services/workflow/workflow-recall.service.ts | Recall phê duyệt (Doji Ticket 90736, sửa lỗi 96943, 97311) | v4 có `workflow-revoke.service.ts` (copy từ v35 ngày 27/11/2025 rồi đổi tên + bổ sung). Nội dung gần như trùng; cần map tên (xem Rủi ro cao). |
| (không phải file riêng) `updateReferrersAndNotify`, `runAfterWfAction`, `runExtrasAfterWfAction`, `runAfterStartWorkflow`, `runPostActions`, route `recall-workflow` | Task 118030 của Doji | v4 không có. Cần quyết định port hay bỏ. |
| (không phải file riêng) cron `MONDAY_TO_FRIDAY_*` ở job overdue/notify | Task 88467 Doji | v4 thay bằng kiểm tra `WorkShift`. |

### Chỉ có ở v4

Nhóm theo chức năng (đã mở file đại diện: `01.save.policy.ts`, `button.policy.ts`, `digi-sign/readme.md`, `workflow-revoke.service.ts`, `alert-request-advance.ts`...). Toàn bộ là code mới của v4, không thuộc Doji; merge vào nền Doji thì Doji nhận thêm tính năng (cần seed/migrate/FE tương ứng).

- **Quản lý nút theo chính sách (BE quyết định nút hiển thị)** — `services/request/01.button/01.save.policy.ts … 28.edit.policy.ts`, `button.policy.ts`, `services/request/constants/index.ts`; kèm route `GET requests/detail/button/:id`, `detail/workflow/:id`, `detail/workflow-rounds/:id`. FE v4 dựa vào API này; FE Doji hiện tự tính nút.
- **Tài xế (driver)** — `controllers/driver/*`, `entities/driver/*`, `services/driver/*`; liên quan thay đổi `car.entity`.
- **Cài đặt xuất PDF/dữ liệu** — `controllers|entities|services/export-setting/*`, `services/request/export-pdf/export-setting/export-setting-function.ts`, `jobs/export-data/export-data-job.ts`, `services/report/report-export.helper.ts`.
- **Lịch sử bàn giao** — `controllers|entities|services/hand-over-history/*`, `services/hand-over/hand-over-workflow.util.ts`.
- **Tích hợp phiếu / ký VNPay** — `controllers|services/integration-request/*`, `entities/integration-request/*`, `services/request/request-integration.service.ts`, `controllers/request-sign-vnpay/*`, `services/request/request-sign-vnpay.service.ts`; job `save-status-integration.ts`.
- **Nghỉ phép** — `controllers|entities|services/on-leave/*` (import/export Excel, tính số ngày còn lại).
- **Người đã xem phiếu** — `controllers|entities|services/request-users-viewed/*`; job `update-user-handle-request.ts` (cập nhật `currentHandler`/`processedBy`).
- **Báo cáo đồng bộ** — `entities/report-business-trip-data`, `report-kpi-evaluation-data`, `report-work-confirmation-data`, `report-sync-history`; `services/report/business-trip-report.service.ts`, `kpi-evaluation-report.service.ts`, `work-confirmation-report.service.ts`; job `sync-business-trip-report.ts`, `sync-kpi-evaluation-report.ts`, `sync-work-confirmation-report.ts`.
- **Gửi mail quy trình tách controller** — `controllers/workflow-send-email/*` (`send-mail-approver`, `send-mail-for-driver`).
- **Quy trình: bộ tải/rule/hàm** — `services/workflow/workflow-loader.service.ts`, `workflow-rule-approver.service.ts`, `workflow-type-function.ts`, `workflow-revoke.service.ts`.
- **Điều kiện phân quyền bước mới** — `workflow-permission/11.condition/03.class-object/...`: `26.BlockCancelInStepCondition`, `89.RunningCopyStepConditionDefault`, `90.ConfigCopyStepConditionDefault`, `91.RunningRevokeTaskConditionDefault`, `50.RunningRevokeCurrentStepMandatoryCondition`, `89.RunningCopyStepConditionMandatory`.
- **Job** — `jobs/alert-request-advance.ts` (chưa đọc nội dung, chỉ suy từ tên: cảnh báo phiếu "advance"), `create-cert.job.ts`, `monthly-supplies-reminder.ts` (+ `services/monthly-supplies-reminder/helpers.ts`), `consts/index.ts`, `services/digi-sign/readme.md`.
- **Hạ tầng** — `controllers/misc/db.controller.ts` (backup/restore DB), `controllers/misc/validations.ts`, `claude.md`, `ecosystem.job.config.js`.

API chỉ có ở v4 (so sánh route @Get/@Post): toàn bộ danh sách ở các nhóm trên cộng thêm các route mới ở `requests/*` (`booking-car`, `change-payment-status`, `change-requester-handover`, `create-rfa-integration`, `create-rfa-from-rfa-other-site`, `export-rfa-follow-document-template`, `get-list-request-created-done/not-done`, `getById`, `share-to-related-items`, `sync-file-from-request-approved-other-site`, `update-position-sign`...), `workflow-actions/*` (`approve-automate-auth`, `reject-automate-auth`, `cancel-by-ecm`, `revoke-workflow`), `workflows/*` (`copy-step`, `load-workflow-task/:id`), `misc/*`. Route chỉ có ở v35: duy nhất `workflow-actions/recall-workflow`.

### Khác biệt không đáng kể

Chỉ khác import path (`@ngo-backend/core`/`nj-request-scope` → `@ngo/backend`/`@ngo/backend-entity`), format, thứ tự, comment, hoặc `.catch`/log — đã so token-sau-chuẩn-hoá (bỏ import, comment, dấu phẩy, khoảng trắng): chênh lệch ≈ 0.

- Controller: `car-report`, `compilation-todo-view`, `dataroom`, `document-task`, `document`, `eform-comment`, `eform-setting`, `listing-config`, `meeting-request`, `meeting-room`, `office-support`, `related-item`, `workflow-delegation-setting`, `workflow-permission`, `controllers/index.ts` (chỉ thêm export controller mới).
- Entity: `car-report`, `comment`, `compilation-todo-view`, `dataroom`, `document-task`, `document`, `e-form`, `eform-comment`, `meeting-request`, `meeting-room`, `office-support`, `request-old`, `workflow-delegation-setting`, `workflow-permission`, `workflow-rule`, `workflow`.
- Service: `car-report`, `comment`, `compilation-todo-view`, `dataroom`, `document-task`, `document`, `e-form` (dal + service, chênh ~4 token), `eform-comment`, `eform-setting`, `listing-config`, `meeting-request`, `office-support`, `request-migrate`, `request/exclusive-request`, `request/request-create-a-copy`, `request/export-pdf/amvn/convertion/*` (2 file), `request/index.ts`, `report/legal-report`, `report/report-detail-service`, `report/rfa-control-sheet`, `report/rfa-time-report`, `report/rfc-control-sheet`, `report/request-pdf-amvn.service` (chỉ chênh vài dòng thật).
- Jobs: `controller/over-duedate-mail.controller.ts`, `services/overdue-mail/mail-config/mail-config.ts`, `services/index.ts`.
- Khác: `seeds/index.ts`, `apps/api/project.json`, `jobs/rfa-jobs/project.json` (thêm cổng debug), `README.md` (1 dòng).
- Điều kiện/factory `workflow-permission/11.condition/*` (`01.conditionfactory`, `11.ifunctionalfactory`, `12.functionalfactorybase`, `14.defaultconditionfactory`, `15.mandatoryconditionfactory`, `16.cancelmandatorycondition`, `02.conditiontype`), `01.permissionnames`, `02.config/.../04.1.permissionnamemap`, `03.permissions/04.permissiondatamap` — chỉ đăng ký thêm điều kiện mới của v4 (khớp mục "Chỉ có ở v4"); cùng `workflow-permission.service.ts`, `controllers/workflow-permission` — hành vi cũ giữ nguyên.

Ghi chú về phạm vi phân tích: các file lớn (`request.service.ts`, `request.dal.ts`, `workflow-task.dal.ts`, `report.service.ts`, `hand-over.service.ts`, `digi-sign.service.ts`, `request-meeting.service.ts`, `request-car.service.ts`, `request-status-report.service.ts`, `email.service.ts`) đã được phân tích theo tên hàm/route/cờ cấu hình, kết hợp `git log` của v35 để tìm riêng phần Doji, chứ **chưa đọc từng dòng**. Kết luận "v4 đi trước/refactor" ở các file này dựa trên: (1) theo đối chiếu tên hàm/thuộc tính bằng script (heuristic, có thể sót), mọi hàm của v35 đều còn ở v4 trừ `updateReferrersAndNotify`, `runAfterWfAction`, `runExtrasAfterWfAction`, `runAfterStartWorkflow`, `recallWorkflow`; (2) mọi route của v35 đều còn ở v4 trừ `recall-workflow`; (3) mọi key `APPSETTINGS_CODE` v35 đang dùng vẫn được khai báo ở v4 (nhưng 3 cờ clone và `UPCOMING_*_DAYS` không còn được đọc).


---

## backend-core

Phạm vi: 143 file trong CSV (54 file `diff`, 89 file `only-v4`, 0 file `only-v35`).
Ghi chú cấu trúc: v35 là monorepo `ngo-backend` có `libs/00.core` + `00.core-service` + `00.core-shared`. v4 `backend-core/libs/00.core` chỉ còn **controllers + vài service**; service/entity/DTO nằm ở gói ngoài `@ngo/backend` (repo backend-core-lib) và `@ngo/backend-entity` (repo backend-core-entity). Vì vậy mọi file controller đều lệch import `@ngo-backend/core-service|core-shared` -> `@ngo/backend`, `@ngo/backend-entity`. Phần lớn "lệch" là hệ quả của việc tách repo, không phải đổi logic. Logic thật nằm ở service của repo khác (không thuộc phạm vi tôi, chưa đọc).
Không tìm thấy chuỗi "doji" trong các file thuộc phạm vi này ở v35, nên không chỉ ra được logic riêng của Doji bằng tên trong repo này. Các chênh lệch bên dưới chủ yếu là v4 thêm/đổi chức năng chung; phần v35 có mà v4 bỏ được liệt kê ở mục "Rủi ro cao" và "Chỉ có ở v35".

### Tóm tắt

- Toàn bộ controller của `00.core` đã đổi nguồn import sang `@ngo/backend` / `@ngo/backend-entity`. Merge cần có hai gói này (hoặc giữ cả alias cũ) nếu không sẽ vỡ build ngay.
- `tsconfig.base.json` v4 có **ba key trùng tên** `"@ngo/backend/dist/ts"` (trỏ lần lượt 00.core, 00.core-service, 00.core-shared). Trong JSON, key trùng thì key cuối thắng, chỉ còn trỏ `00.core-shared`. Alias `@ngo-backend/dataroom` bị xoá. Cần sửa tay khi hợp nhất.
- Hợp đồng API (route/DTO) thay đổi làm vỡ frontend v35 (đã đối chiếu code FE v35): `attachments/rename` bắt buộc thêm `uuid` (FE v35 không gửi); `groups/getDataGroups` bị đổi tên thành `groups/get-data-groups` (FE v35 còn gọi `/getDataGroups`); `digi-sign/sign` thành `digi-sign/sign/:type`; `users/getDocsManual` và `removeDocsManual` bị xoá (FE v35 `GuideModal.tsx` còn dùng); `activity-logs/log-add-in` (public) bị xoá; `getDataUsers` đổi hẳn schema body; app-setting create/update bắt buộc `dataType`.
- Rò rỉ dữ liệu có thể xảy ra: v4 cache kết quả `users/paginate` và `users/findAll` theo md5 của body (không theo người dùng), nhưng gọt trường nhạy cảm (`stripPII`) theo người đang gọi. Admin gọi trước thì người thường nhận bản đầy đủ từ cache (và ngược lại, bản đã gọt bị trả cho admin). Chỉ xảy ra khi bật app setting `ENABLE_MASTER_DATA_CACHE`.
- Phân quyền bị nới/đổi hướng: nhiều endpoint bỏ `@Permissions(...)` cứng, chuyển sang `ListingConfigPermissionService.assertCanView` (cho phép xem nếu cấu hình `isVisibleToAllUsers`); thêm nhóm quyền `ECM*` (AppSetting, Reference, Role, EmailTemplate, SidebarConfig). `deactive-account` có 2 route `@Public()` (đọc theo userId, tạo mới) không cần đăng nhập.
- Đăng nhập: v4 đổi response `login` (thêm `isTemp`, `matchDevice`, 2FA, kiểm tra thiết bị), trả 404 thay vì 401 khi không thấy user, refresh token 14 ngày thay vì 7 ngày; có thêm `AuthController` cũng khai báo `POST auth/login` (xung đột route với `LoginController`). Hai khối 2FA/kiểm tra thiết bị có cờ env (`isTwoFactorAuthentication`, `deviceVerification`), mặc định theo cấu hình của môi trường.
- Workshift: v35 tính ngày kết thúc/nhắc theo `pnl`; v4 bỏ tham số `pnl`, chuyển sang `department` + `principals`. Nếu Doji đang chạy theo `pnl` thì mất hành vi.
- `tnt-api` đổi hoàn toàn mục đích: v35 là job gửi email thay đổi CTHS (TVTL) lúc 23:00 phụ thuộc `@ngo-backend/tvtl-tt`; v4 là job đồng bộ phòng ban/nhóm/người dùng từ iHRP/ESB. Job gửi email CTHS biến mất khỏi v4.
- Có 89 file chỉ có ở v4 (xem mục riêng): lưu trữ file đa backend (MinIO, Azure Blob/File, WOPI, SharePoint session), 2FA/auth, phiên đăng nhập đơn (single session), cache master-data, listing-config/sidebar/view-config, Elastic Search, realtime socket, presence, recycle-bin, thadico-api (ứng dụng khách mới), tích hợp DMSv35-ECM.

### Rủi ro cao cần xử lý trước

| File | Vấn đề | Đề xuất |
|---|---|---|
| tsconfig.base.json | v4 có 3 key trùng `@ngo/backend/dist/ts`, chỉ key cuối có hiệu lực; xoá alias `@ngo-backend/dataroom`; các alias `@ngo-backend/*` còn lại (am, dms, rfa...) vẫn trỏ `libs/...` nhưng v4 không có các thư mục đó | Quyết định một mô hình duy nhất (gói npm `@ngo/backend` hoặc alias path), sửa JSON cho đúng, không để key trùng |
| libs/00.core/src/controllers/user/user.controller.ts | Cache `users:paginate`/`users:findAll` khoá theo body, nhưng `stripPII` phụ thuộc người gọi: lộ `dob, workPhone, cellPhone, personalEmail, code, groups` cho người thường hoặc ngược lại | Đưa user/quyền vào khoá cache, hoặc chỉ cache bản đã gọt cố định và gọt sau khi lấy cache; kiểm tra mặc định `ENABLE_MASTER_DATA_CACHE` |
| libs/00.core/src/controllers/user/user.controller.ts, user.validation.ts | Bỏ `POST users/getDocsManual`, `removeDocsManual`, `clear-cache-by-login-name`; `getDataUsers` đổi body từ `{pageIndex,pageSize,filterValues,roleType}` sang `{filterValues,options,exportExcel}` và bỏ `@Permissions(ManageUser)` (chuyển sang `assertCanView('/settings/users')`); `updateUserValidation` bỏ `disableSendEmail`, `syncStatus` (v35 vẫn dùng ở user.entity/service, tvtl-tt) | FE v35 gọi các route cũ -> giữ route cũ hoặc đồng bộ FE; xác nhận `disableSendEmail`/`syncStatus` còn dùng ở khách nào trước khi bỏ |
| libs/00.core/src/controllers/attachment/attachment.controller.ts, attachment.validation.ts | `rename` bắt buộc `uuid` (FE v35 `attachment-service.ts` gửi `{siteServerRelativeUrl,fileServerRelativeUrl,newName}` không có uuid -> 400); `remove`, `upload` thêm trường Elastic; `download` đổi từ trả buffer sang stream và đổi header `encodeURIComponent` -> `encodeURI` (tên file tiếng Việt/ký tự đặc biệt có thể lệch); `preview` thêm `showWatermark` | Giữ `uuid` optional khi merge; kiểm thử tải file tên có dấu |
| libs/00.core/src/controllers/group/group.controller.ts | `POST groups/getDataGroups` (FE v35 `group-service.ts` gọi) bị đổi tên `get-data-groups`, đổi body (`page`->`pageIndex`) và bỏ `@Permissions(ManageGroup)` | Giữ alias route cũ hoặc cập nhật FE cùng lúc |
| libs/00.core/src/controllers/digi-sign/digi-sign.controller.ts, digi-sign.validation.ts | `POST digi-sign/sign` -> `digi-sign/sign/:type` (ParseEnumPipe `TypeSign`); toàn bộ logic xếp hàng RabbitMQ và chống ký trùng (`DigiSignQueueExisted`) bị chuyển sang `DigiSignService.create` (ở repo khác, chưa đọc); validation thêm `.min(1)` | Xác nhận `DigiSignService.create` còn giữ kiểm tra trùng hàng đợi; giữ route cũ làm alias |
| libs/00.core/src/controllers/digi-sign-account/digi-sign-account.controller.ts, .validation.ts | `updateSignAccount` đổi body từ object `{accountId,digiSignAccount}` sang mảng; v4 gọi `data.map(updateOne)` không `await`, không `return` (hàm khai báo trả `Promise<DigiSignAccountEntity>` nhưng trả `undefined`, lỗi sẽ bị nuốt); v4 không còn `encrypt(password)` ở đây (v35 mã hoá khi có password) - chưa chắc service có mã hoá hay không; `validSigns` giờ bắt buộc body | Sửa: `await Promise.all`, trả kết quả; xác nhận mật khẩu tài khoản ký vẫn được mã hoá khi lưu |
| libs/00.core/src/controllers/login/login.controller.ts, login.validator.ts | Response `login` đổi shape (thêm `isTemp`, `matchDevice`, `temporaryToken`...), user không tồn tại trả 404 (v35: 401), refresh 14d (v35: 7d), thêm 2FA + kiểm tra thiết bị + email QR; `resetQR` đặt tên app là `GTEL (...)` (tên khách trong file dùng chung), trong khi login dùng `eOffice (...)`; file còn export lại `Permissions` decorator riêng | FE cần xử lý 2FA/404; thay `GTEL` bằng giá trị cấu hình; kiểm tra mặc định env 2FA/device ở Doji |
| libs/00.core/src/module.ts | v4 thêm hàng loạt `APP_GUARD`: `AttachmentPermissionGuard`, `AttachmentPurviewLabelGuard`, (có điều kiện) `SessionGuard`; `JwtModule.register` được đăng ký 2 lần (1 lần cố định với `environment.jwtSecretKey`, 1 lần trong `if`); `LocalStrategy` và `JwtStrategy` được khai báo là `APP_INTERCEPTOR` (bất thường - chưa chắc có chạy đúng); `controllers.push(...)` mutate mảng export dùng chung; `AuthController` (`POST auth/login`) trùng route với `LoginController` | Rà lại thứ tự guard; bỏ khai báo trùng; xác nhận route `auth/login` nào thắng |
| libs/00.core/src/controllers/workshift/workshift.controller.ts, .validation.ts | `get-enddate`, `get-remind-date` bỏ tham số `pnl`; schema thêm `department`, `principals`, `pnl` thành optional; `workshiftExeptions` bỏ `DayType`, `Date` | Xác nhận khách Doji có tính lịch làm việc theo pnl hay không; nếu có, giữ nhánh pnl |
| libs/00.core/src/controllers/app-setting/app-setting.controller.ts, .validation.ts | `GET app-settings/paginate` v35 lọc `deleted != true`, v4 gọi `paginate({}, {})` (trả cả bản ghi đã xoá); `deleteById` đổi từ soft-delete (`updateOne deleted:true`) sang `appSettingService.deleteById` (hành vi chưa đọc); `value` từ `string.min(1)` thành `any`, bắt buộc `dataType` | FE v35 chưa gửi `dataType` -> 400; xác nhận `deleteById` là mềm hay cứng |
| libs/00.core/src/controllers/activity-log/activity-log.controller.ts | Xoá route public `POST activity-logs/log-add-in` (ghi log hệ thống bằng SYSTEM_USER_ID, có thể là Outlook add-in); thêm phân quyền xem log (`ActivityLogPermissionService`), ẩn log lịch sử dự án; `createLog` chặn action "project history" từ client | Hỏi chủ khách xem add-in còn dùng không; kiểm tra người dùng thường có còn xem được log cũ |
| libs/00.core/src/controllers/deactive-account/deactive-account.controller.ts (only-v4) | `GET /:id` và `POST /create` đều `@Public()`: không cần đăng nhập để đọc/tạo yêu cầu vô hiệu hoá tài khoản | Xem lại có cần public; ít nhất cần giới hạn/ratelimit |
| clients/tnt-api/* | Job `SendEmailChangeCTHS` (email thay đổi CTHS lúc 23:00, dùng `tvtl-tt`) bị gỡ, thay bằng job đồng bộ iHRP; entities `tntEntities`, `tntServices` bị bỏ khỏi module; cổng 26288 -> 26289; log name `TnT-API` -> `Tnt-Jobs` | Nếu khách TNT còn cần email CTHS thì phải giữ job cũ (tách app/biến cờ) |
| apps/api/src/app/environments/index.ts | Cờ `dataroomEnabled` (`DATAROOM_APP_ENABLED`) bị xoá, thay bằng `singleSessionEnabled` (`SINGLE_SESSION_ENABLED`) | Xác nhận `libs/dataroom` còn dùng ở khách nào; thêm lại cờ nếu cần |
| jobs/core-jobs/src/app/environments/index.ts | v4 chép nguyên biến môi trường đồng bộ Thadico/ESB vào core-jobs (URL `api.thadico.com`, token mặc định `<đã che>`), nhưng core-jobs không dùng chúng (grep chỉ thấy khai báo) | Xoá khỏi core-jobs; không để token/URL mặc định riêng khách trong thư viện dùng chung |

### Chi tiết theo chức năng/thư mục

**Hạ tầng, build, module (3 + 1 file nhóm lớn)**

- `tsconfig.base.json` (Cao): xem bảng rủi ro. Alias `@ngo-backend/core*` bị thay.
- `libs/00.core/src/module.ts` (Cao): v35 chỉ có AuthGuard, PermissionsGuard, filter, 3 interceptor, `...services`. v4 thêm: JWT/Passport, RabbitMQ khai báo exchange có điều kiện (digiSign, documents, socketIo; v35 luôn khai báo `digiSignExchange`), MinIO, Redis, ServiceBus, Elasticsearch, Azure Blob/File Storage, WebSocket `/api/websocket`, `cacheProviders`, `MasterDataCacheService`, `ListingConfigPermissionService`, `ActivityLogPermissionService`, `DMSv35EcmFileService`. Phần lớn gắn cờ qua `environment.*` (cờ có sẵn), nhưng `WebSocketModule.forRoot` và các guard attachment luôn bật. Rủi ro Cao vì thay đổi toàn bộ chuỗi guard.
- `libs/00.core/src/controllers/index.ts` (TB): danh sách controller từ 23 lên khoảng 45; `AuthController`, `ElasticSearchController` chỉ export và được push có điều kiện trong module.
- `apps/api/src/app/environments/index.ts` (TB): xem bảng rủi ro (dataroom -> singleSession).
- `jobs/core-jobs/project.json` (Thấp): `outputPath` `dist/core-jobs` -> `dist/api`. Sau merge, Dockerfile/script chạy job phải khớp.
- `jobs/core-jobs/src/app/app.module.ts` (TB): MikroORM `forRoot` -> `forRootAsync`, thêm đường kết nối MongoDB bằng Azure Managed Identity/OIDC (CosmosDB) khi `azureAuthenByManagedIdentity && clientUrlOIDC`; loại `ElasticService, AttachmentService, AttachmentMinIOService, AuthService, AttachmentWopiService` khỏi provider của job. Thêm tính năng mới + tối ưu, v35 vẫn chạy được nếu merge lấy v4 (nhánh mặc định giống v35).
- `jobs/core-jobs/src/app/environments/index.ts` (Cao theo hướng "logic riêng khách nằm ở chỗ dùng chung"): xem bảng rủi ro.
- `jobs/core-jobs/src/app/jobs/notification-limits/over-date-notification-limits-job.ts` (Thấp): đổi import, thêm `console.log('log1:' + dayjs())` gỡ lỗi (nên bỏ).
- `jobs/core-jobs/src/main.ts` (Thấp): chỉ đổi import.
- `clients/tnt-api/project.json` (Thấp): `sourceRoot apps/tnt-api` -> `clients/tnt-api` (v35 ghi sai thư mục thực), thêm tag `scope:tnt-api`.
- `clients/tnt-api/src/app/app.module.ts`, `jobs/index.ts`, `services/index.ts`, `environments/index.ts`, `main.ts` (Cao): đổi mục đích như đã nêu. Thêm CORS `exposedHeaders`, cổng 26289.

**Người dùng / nhóm / phòng ban / vai trò (nghiệp vụ lõi)**

- `controllers/user/user.controller.ts` (Cao): ngoài mục rủi ro, v4 thêm: cache `masterDataCacheService` cho `paginate`, `findAll` mới, `find-one`, `count`; `uploadAvatar`, `updatePhoneNumbers`, `eoffice-upload-avatar`, `submit-avatar` (upload avatar qua SharePoint pnp); nhóm thao tác hàng loạt `check-can-deactive/delete-users`, `deactive/active/delete-users` (qua `UserActionService`); `update-digi-sign`, `get-roles-user`, `compare-data-import`, `import-excel`, `add-user`, `update-user`, `change-direct-manager`, `validateImportUserToDepartment`, `add-departmentInfo`. `currentUser` thêm `@SkipSessionCheck()`. Kết quả `paginate` đổi từ `fixEntityResponse` sang `toPlain` (có thể khác shape trường populate, chưa chắc).
- `controllers/user/user.validation.ts` (TB-Cao): nhiều trường thành `.nullable()` (cho phép xoá giá trị), thêm `mainPernr`, `seniorityDate`, `branch`, `departmentInfo.branch`; `order` yêu cầu số nguyên không âm; `updateSignatures` thêm `appName`; xem thêm bảng rủi ro.
- `controllers/department/department.controller.ts` (TB-Cao): cache theo `departments:*`, tìm theo `keyword` (regex đã escape) trong `name`/`otherCode`; `getById` nhận `$populate`/`$fields`; `getAllSubDepartment` bỏ `@Permissions(ManageDepartmentInformation)` chuyển sang `assertCanView('/settings/org-chart')`; thêm hàng loạt chức năng (deactive/active/delete-department, assign-users, transfer-department, add/update-department-detail kèm bắt buộc `otherCode` theo setting `DEPARTMENT_OTHER_CODE_REQUIRED`, org-chart mới, xuất excel, `validateImportDepartment`). `searchDepartmentInChart` thêm `departmentCodesAndPrefix`.
- `controllers/department/department.validation.ts` (TB): thêm `deactive`, `managers`, `documentManagementPrincipal`, các validation cho chức năng mới.
- `controllers/group/group.controller.ts`, `group.validation.ts` (Cao): xem bảng; thêm chức năng deactive/active/delete groups, import excel, `add-or-update-group`, `add-users-to-groups`, `find-all-department-of-group`.
- `controllers/role/role.controller.ts` (TB): quyền `ECMAddManagerRole/ECMEditManagerRole/ECMDeleteManagerRole` song song với `ManageRole`; `paginate` hỗ trợ `keyword`; thêm `get-all-roles`, `new-import-excel`, `remove-roles` (xoá mềm, đặt `rights: []`). Hành vi `remove-roles` xoá hết quyền của role đã xoá.
- `controllers/principal/principal.controller.ts`, `validations.ts` (TB): cache `principals:*`; `delete` đổi thành chỉ system admin được xoá và dùng `softDelete` thay vì `delete`; `search` thêm `departmentCodes`, `limit`, `includes`, `includeDeleted`; thêm `get-users-and-groups-in-dpm`, `get-user-in-group`, `find-principal-by-user`.
- `controllers/user-favourite/user-favourite.controller.ts`, `user-permission/user-permission.controller.ts`, `job-title/job-title.controller.ts`, `related-item/related-item.validation.ts`, `misc/db.controller.ts`: chủ yếu đổi import (xem "không đáng kể").

**Cấu hình / dữ liệu tham chiếu**

- `controllers/app-setting/app-setting.controller.ts`, `.validation.ts` (Cao): xem bảng. Thêm: bỏ `CacheInterceptor` dùng `MasterDataCacheService` với chống "thundering herd" (`getAllInFlight`), `POST get-one` (parse giá trị theo `dataType`), `GET android-version`/`ios-version`/`check-animation-loading-enabled` (public), import excel hai bước (`compare-data-import`, `import-excel`), quyền `ECM*AppSetting`.
- `controllers/reference-data/reference-data.controller.ts`, `.validation.ts` (TB): thêm `MasterDataUsageService.assertCanModify` chặn sửa/xoá bản ghi đang được dùng; tăng version master-data (`MasterDataVersionService.incrementVersion(AppName.ECM,...)`); `GET paginate` chỉ trả `additional,id,isShow,title,type,permission` (v35 trả đủ trường - FE nào dùng trường khác sẽ thiếu); `appType` đổi từ `string` sang enum `ReferenceAppType`; thêm `get-data`, `get-list-data-filter-dms`, `findAll`, `find-one`, `get-data-stationary` (lọc theo `xuatxu, quycach, donvi, dongia` - dạng chức năng văn phòng phẩm, không rõ khách nào). Bỏ `@Permissions(ManageReferenceData)` cứng sang đa quyền cho `create/update`.
- `controllers/i18n/i18n.controller.ts` (Thấp-TB): cache `i18n:*`, chỉ lấy các trường `id,key,en,vi,type`, import excel hai bước. `getByFilterValue` chuyển sang `i18nService.getByFilterValue`.
- `controllers/workflow-email/workflow-email.controller.ts`, `.validation.ts` (TB): thêm quyền `ECM*EmailTemplate`; `check-get-data-by-code` thêm lọc `deleted != true` (sửa lỗi trùng mã với bản đã xoá); thêm `title`, `message`, `notificationType` và route `get-all-email-template`.
- `controllers/notification/notification.controller.ts`, `.validation.ts` (TB): `get-notifies-by-user` thêm `skip/limit` (nếu không truyền vẫn trả mảng như cũ - tương thích ngược), thêm `table-mode`, `sync-to-optimized`, `reset-and-sync` (bảng thông báo "optimized" theo app setting `NOTIFICATION_USE_OPTIMIZED_TABLE`).
- `controllers/related-item/related-item.controller.ts` (TB): cache `related-items:settings`; thêm `check-permission/:id`, `check-permission-download/:id`, `dms/related-items/search`.
- `controllers/audit/audit.controller.ts`, `audit.validation.ts` (Thấp): thêm `searchRoleAudits`, `getPrevRoleAudits` (lịch sử thay đổi vai trò, bảng `roles`).
- `controllers/workshift/*` (Cao): xem bảng.
- `controllers/misc/misc.controller.ts` (Thấp): `healthcheck` cache 5 giây; xoá endpoint thử `postcheck-delay` (public, chờ 30s).
- `controllers/activity-log/activity-log.controller.ts`, `.validation.ts` (Cao): xem bảng; thêm `login-logs`; `log-mobile` thêm `@Public()`.

**Tệp đính kèm / ký số**

- `controllers/attachment/attachment.controller.ts` (Cao): v4 thêm `full-permissions`, `get-tree-dtr`, `upload-to-dtr` (đồng bộ file từ RFA sang DTR/SharePoint bằng pnp, có tạo thư mục), `uploadChunk` + `uploadChunk-base64` (gộp chunk, upload SharePoint lớn theo `MAX_SIZE_UPLOAD_PART_FILE_TO_SHAREPOINT`), `stream-pdf` (có Range, kiểm tra quyền qua webhook theo app setting `URL_CHECK_PERMISSION_ATTACHMENT`). Lưu ý: `download` không kiểm tra quyền (giống v35). `upload-to-dtr` có hàm `smartJoin` tự viết bằng lodash khá khó đọc, nên kiểm thử.
- `controllers/attachment/attachment.validation.ts` (TB): xem bảng; thêm `uploadBase64Validation`, `uploadDTRValidation`, `getTreeDTR`.
- `controllers/digi-sign/*`, `controllers/digi-sign-account/*` (Cao): xem bảng. Thêm `get-positions-login-name`, `changePassSignAccount`, `create-digisign-internal-account`, `check-valid-digital-cert`.

### Chỉ có ở v35

Không có file nào ở dạng `only-v35` trong phạm vi này. Nội dung v35 có mà v4 thiếu (ở mức route/hàm, nằm trong các file `diff`):

- `POST users/getDocsManual`, `POST users/removeDocsManual` (v4 chuyển sang `guide-manuals` controller mới: `GET /`, `DELETE /`, `GET /:id/download`, `POST /upload` - route khác, FE v35 phải đổi).
- `POST users/clear-cache-by-login-name` (xoá cache theo loginName; ai gọi chưa tìm ra ngoài service).
- `POST activity-logs/log-add-in` (public).
- `POST misc/postcheck-delay` (endpoint thử, mất cũng không sao).
- `POST groups/getDataGroups` (đổi tên, xem bảng).
- `POST digi-sign/sign` (đổi thành `/sign/:type`).
- Tham số `pnl` ở workshift `get-enddate`/`get-remind-date`.
- Trường `disableSendEmail`, `syncStatus` ở `updateUserValidation`.
- Job `SendEmailChangeCTHS` (clients/tnt-api) và `tvtl-tt` trong tnt-api.
- Cờ `DATAROOM_APP_ENABLED` / alias `@ngo-backend/dataroom` trong `apps/api` và `tsconfig.base.json`.
- Các thư mục `decorators`, `filters`, `interceptors`, `middlewares`, `passport`, `pipes`, `seeds`, `subscribers` của `libs/00.core` (v35) không có trong v4 `00.core`: chuyển sang `@ngo/backend`. Các file đó thuộc slice khác (chưa nằm trong CSV của tôi, nên tôi không kết luận ở đây).

### Chỉ có ở v4

Nhóm theo chức năng (89 file; tôi đã mở các controller đại diện để xác nhận route, chưa đọc từng thân hàm của các controller lưu trữ file).

- **Lưu trữ tệp đa backend** (controllers/attachment-minio, attachment-azure-blob-storage, attachment-azure-file-storage, attachment-sp-session, attachment-wopi; `common/semaphore.ts`, `temp-file-sweeper.ts`, `upload-part-limits.ts`): mỗi cái là controller `attachments-minio`, `attachments-azure-storage`, `attachments-azure-file-storage`, `attachments-sp-session`, `attachments-wopi` (cấp URL WOPI mở Office online), kèm validation. `common/*` là bộ giới hạn đồng thời (semaphore, mặc định 16 chunk) và dọn file tạm do multer sinh (thư mục `eoffice-upload-part`) cho endpoint `/upload-part`. Mới hoàn toàn, rủi ro khi merge ở chỗ phụ thuộc env (MinIO/Azure/Redis).
- **Xác thực**: `controllers/auth/auth.controller.ts` (login LocalAuthGuard, refresh, enable-2fa, verify-otp, check-user; trùng route `POST auth/login` với `LoginController`), `auth-2fa/auth2fa.controller.ts` (`auth2fa/protected`, `verify-otp`), `user-session/*` (phiên đăng nhập đơn: `is-enabled`, `create`, `validate`, `check`, `logout`, `logout-all`, `current`, `history`; chỉ kích hoạt khi `SINGLE_SESSION_ENABLED`).
- **Tài khoản**: `deactive-account/*` (2 route public, xem rủi ro).
- **Cấu hình giao diện/danh sách**: `listing-config/*` (+ `listing-config-permission.service.ts`, cho phép `isVisibleToAllUsers`), `sidebar-config/*`, `view-configs/*` (quyền `ECM*SidebarConfig`), `recent-search/*`, `export-data/*`, `excel-template/*` (upsert, fields, validate-import, save-import, download).
- **Master data**: `master-data-usage/*` (`can-modify`), `master-data-version/*` (version theo app/bảng để FE làm mới cache), `services/master-data-cache.service.ts` (cache Redis/in-memory, bật bằng app setting `ENABLE_MASTER_DATA_CACHE`, TTL mặc định 1800s, có nhiều `console.log` dạng `[Cache] ...` nên rất ồn log).
- **Tích hợp ngoài**: `dmsv35-ecm-integration/*` (controller + `services/dmsv35-ecm-integration/dmsv35-ecm-file.service.ts`: upload/xoá file giữa DMS v35 và ECM), `elastic-search/*` (`elastic-search/search`...), `sp-image/*` (lấy avatar SharePoint), `file/*` (`getBuffer`, `recycle`, `upload`, `get-list-versions`), `guide-manual/*`.
- **Thời gian thực**: `realtime-socket/*` (`GET realtime-socket/connection`), `presence/*` (`ping`, `online/:appName`, thống kê user online), `recycle-bin/*` (thùng rác, quyền `ManageAppSetting`).
- **Phân quyền log**: `activity-log/activity-log-project-history.ts`, `services/activity-log-permission.service.ts` (giới hạn người xem log và ẩn lịch sử dự án).
- **Ứng dụng/job khách**: `clients/thadico-api/*` (toàn bộ app mới: đồng bộ phòng ban/nhóm/user từ ESB Thadico, có `sync-user.service` qua RabbitMQ); `clients/tnt-api/src/app/{const,jobs/sync,services/sync}/*` (đồng bộ iHRP: phòng ban, nhóm, nhóm theo cấp bậc, user). Đây là code riêng khách nhưng nằm trong thư mục `clients/` nên cô lập tốt, rủi ro thấp cho khách khác. `jobs/core-jobs/src/index.ts` chỉ export services.
- **Tài liệu/cấu hình**: `CLAUDE.md`, `apps/api/README.md`, `jobs/core-jobs/README.md`, `clients/*/README.md`, `.eslintrc.json`/`webpack.config.js`/`tsconfig*.json`/`project.json` của thadico-api. Không ảnh hưởng chạy.

### Khác biệt không đáng kể

Chỉ đổi import (`@ngo-backend/...` -> `@ngo/backend`, bỏ `fixEntityResponse`, thêm `public`/kiểu trả về, thêm JSDoc):
- `libs/00.core/src/controllers/user-favourite/user-favourite.controller.ts`
- `libs/00.core/src/controllers/user-permission/user-permission.controller.ts`
- `libs/00.core/src/controllers/job-title/job-title.controller.ts`
- `libs/00.core/src/controllers/misc/db.controller.ts`
- `libs/00.core/src/controllers/related-item/related-item.validation.ts`
- `jobs/core-jobs/src/main.ts`
- `jobs/core-jobs/src/app/jobs/notification-limits/over-date-notification-limits-job.ts` (chỉ thêm 1 dòng `console.log` gỡ lỗi, nên bỏ)
- `libs/00.core/src/controllers/principal/validations.ts`, `notification/notification.validation.ts`, `activity-log/activity-log.validation.ts`, `app-setting/app-setting.validation.ts`, `reference-data/reference-data.validation.ts`, `workflow-email/workflow-email.validation.ts`, `group/group.validation.ts`, `department/department.validation.ts`, `login/login.validator.ts`, `audit/audit.validation.ts`: chỉ thêm trường tuỳ chọn hoặc validation cho chức năng mới (đã nêu trong chi tiết), không đổi logic có sẵn trừ các điểm đã ghi ở bảng rủi ro.

Chưa phân tích sâu: thân hàm của 5 controller lưu trữ file (minio, azure blob, azure file, sp-session, wopi), `elastic-search.controller.ts`, `dmsv35-ecm-file.service.ts`, và các service ở gói `@ngo/backend` mà controller gọi (`DigiSignService.create`, `UserActionService`, `DepartmentActionService`, `AppSettingService.deleteById`, ...). Lý do: nằm ở repo khác hoặc là chức năng mới nguyên khối, không có bản v35 để so sánh.


---

## backend-core-entity

> Lưu ý nền: ORM của cả hai bên là **MikroORM trên MongoDB** (`@mikro-orm/core`, `@mikro-orm/mongodb`), không phải TypeORM. Vì vậy "schema" = tên collection (`tableName`), tên field, kiểu field, index, ref giữa các collection. Không có file migration SQL; đổi tên field/collection nghĩa là phải có script migrate dữ liệu Mongo (chưa thấy script nào trong repo này).
> Cấu trúc thư mục đổi: v35 `libs/00.core-service` -> v4 `libs/00.core`; v35 `libs/tvtl-tt` -> v4 `libs/01.ecm`; v35 `libs/rfa` -> v4 `libs/02.rfa`; v35 `libs/00.core-shared` -> v4 `libs/99.core-shared`.
> CSV chỉ ghép được 26 file entity tvtl-tt/core-service theo đường dẫn; ~40 file entity ECM bị CSV xếp nhầm vào "only-v4" nhưng thực ra là bản đổi tên của entity tvtl-tt v35. Tôi đã tự ghép lại (mục "Chi tiết") và diff.

### Tóm tắt

- Repo này ở v4 chỉ chứa entity + interface + vài service rỗng/tối giản của RFA (ví dụ `WorkflowService` v4 chỉ 58 dòng, chỉ còn `getUserApprovableIds`; v35 là 953 dòng + 13 service con). Phần 904 dòng "mất" của `workflow.service.ts` KHÔNG phải xoá tính năng: logic được tách sang repo backend-rfa (chưa kiểm tra sâu ở đây, thuộc phần việc của repo khác).
- Entity core (`00.core`) hầu hết là v4 = v35 + thêm field (đều nullable, tương thích ngược), nhưng có 4 field v35 có mà v4 bỏ: `RelatedItem.autoCreate`, `User.disableSendEmail`, `User.syncStatus`, và 2 index `ActivityLog.type/action`.
- Đổi tên collection hàng loạt TVTL -> ECM: `notifications-tvtl`->`notifications-ecm`, `e-forms-tvtl`->`e-forms-ecm`, `commentsTVTL`->`commentsECM`, `tvtl-form-templates`->`ecm-form-templates`, `logs-sync-dms-to-tvtl`->`logs-sync-dms-to-ecm`; field `statusSyncTVTL`->`statusSyncECM`. Dữ liệu cũ của khách đang chạy v35 sẽ "biến mất" khỏi app nếu không migrate.
- Đổi quan hệ kiểu dữ liệu có phá dữ liệu: `HoSoTaiLieu.capHoSo` ManyToOne -> ManyToMany; `TaiLieuChuyenKho.phieuNhapKho` và `TaiLieuChuyenLuuTru.phieuLuuTru` đổi ref từ `PhieuChuyen*TaiLieuTT` sang `RequestEntity`; `PhieuMuonTaiLieu.taiLieuMuon` (M:M) -> `taiLieuMuons` (JSON); `DuAn.congTy` đổi ref từ `ReferenceData` sang `Department`; `MucLuuTru.listLinhVuc` -> `listLoaiHoSo`; `CauTrucHoSo.viewers` đổi nghĩa (field cũ đổi tên `usersRightViewers`, `viewers` mới là collection khác).
- v4 BỎ hẳn 6 entity/collection của TVTL: `don-vi`, `goi-thau`, `hang-muc`, `thanh-toan`, `tag`, `logs-sync-dms-to-tvtl` (không còn class tương ứng ở bất kỳ repo v4 nào; v35 vẫn có controller + service dùng chúng). Cũng bỏ field `HoSoTaiLieu.goiThau`, `HoSoTaiLieu.soTienHopDong`.
- v4 THÊM rất nhiều entity mới (~60): nhóm ECM (permission ACL/ACE, log hành vi, OCR, dự án con, chủ đầu tư...), nhóm core (excel-template, user-session, users-device, recycle-bin, notification-user-state, minio mappings...), nhóm RFA (driver, on-leave, hand-over-history, integration-request).
- Cây `workflow-permission` (252 file only-v4) thực chất là bản chuyển vị trí: v35 để ở `libs/rfa/src/services/workflow-permission` (238 file), v4 đặt cùng cây ở `entities/workflow-permission` (core-entity) VÀ ở `backend-rfa/.../services/workflow-permission` (244 file). Hai bản v4 đã lệch nhau (core-entity thiếu field cấu hình mới so với backend-rfa) -> rủi ro trùng lặp/lệch.
- `core-shared/environments/index.ts`: v4 thêm ~60 biến môi trường mới (Kafka, Keycloak, LDAP, MinIO, Azure, Elastic, 2FA...), nhưng `isEnvTruly` không còn `export`, và `digiSignExchange` mất default `'digisign'`.
- Cảnh báo phạm vi: các thay đổi entity ở đây gần như toàn là "thêm tính năng ECM/v4"; tôi không thể kết luận field nào là logic riêng của Doji vì không có cờ/ghi chú trong code. Chỗ nghi ngờ được ghi rõ bên dưới.

### Rủi ro cao cần xử lý trước

| File | Vấn đề | Đề xuất |
|---|---|---|
| `01.ecm/.../notification`, `eform`, `comment`, `form-templates`, `logs-sync-dms-to-ecm` | Đổi tên collection TVTL->ECM (xem tóm tắt). Dữ liệu đang có ở DB khách v35 nằm ở collection cũ; app v4 đọc collection mới, rỗng. | Chốt hướng v4 (ECM), bắt buộc có script đổi tên collection (`renameCollection`) + đổi tên field `statusSyncTVTL`->`statusSyncECM` trước khi chạy v4 trên DB khách. Nếu khách không dùng TVTL thì ghi rõ để bỏ qua. |
| `01.ecm/.../ho-so-tai-lieu.entity.ts` | `capHoSo` đổi ManyToOne -> ManyToMany (kiểu dữ liệu Mongo từ 1 ObjectId thành mảng); thêm `parent`, `pathIds`, `clonedFrom`, `shortcutFrom`, `quicklinkTo`, `code`, `counterCT`, `hopHoSo`, `listHopHoSo`, `listKhoLuuTru`, ACL root...; bỏ `goiThau`, `soTienHopDong`; thêm 5+ index (kể cả partial index `hoSoTaiLieu_modified_pending_idx`). | Cần migrate `capHoSo` (bọc thành mảng), xoá/giữ cũ `goiThau`/`soTienHopDong` nếu khách còn dùng. Index mới trên collection lớn: tạo trước ở giờ thấp điểm. |
| `01.ecm/.../tai-lieu-chuyen-kho`, `tai-lieu-chuyen-luu-tru` | `phieuNhapKho` (v4 bắt buộc, `!`) / `phieuLuuTru` trỏ sang `RequestEntity` thay vì `PhieuChuyenKhoTaiLieuTT`/`PhieuChuyenLuuTruTaiLieuTT`. ID cũ trỏ vào collection khác -> mất liên kết. Ngoài ra `01.ecm` import ngược `02.rfa` (vòng phụ thuộc lib). | Chốt hướng v4 nhưng cần migrate ref hoặc map phiếu cũ -> request; kiểm tra phụ thuộc vòng core->ecm->rfa. |
| `01.ecm/.../phieu-muon-tai-lieu.entity.ts` | Bỏ `taiLieuMuon` (M:M), `nguoiDongMuon`, `parentId`; thêm `taiLieuMuons` (JSON bắt buộc, không nullable), `code`, `counterCode`, `librarians`, `referrers`, `khoTaiLieu`; `trangThai` kiểu `PHIEUMUON_STATUS` bắt buộc. | Phiếu mượn cũ thiếu `taiLieuMuons` -> lỗi khi đọc/validate. Cần migrate dữ liệu phiếu mượn. |
| `00.core/.../user.entity.ts` | v4 bỏ `disableSendEmail`, `syncStatus` (v35 vẫn đọc/ghi trong `user.service.ts`, `user.validation.ts`). Đổi `dob/joinDate` từ `types.datetime` sang `Date`. Thêm `@Unique` partial trên `azureObjectId`, 2FA (`isTwoFactorEnabled`, `twoFactorSecret`, `qrExpiryDate`). | Nếu khách còn dùng tắt gửi mail / `syncStatus='active'` thì phải giữ lại 2 field. Index unique mới: kiểm tra dữ liệu `azureObjectId` trùng trước khi tạo. Kiểu Date có thể đổi cách lưu trong Mongo (chưa chắc - cả hai đều ra BSON date, nhưng nên test). |
| `00.core/.../related-item.entity.ts` | v4 bỏ `autoCreate`. v35 `related-item.service.ts:177` và `request.service.ts:594` dùng; v4 `backend-rfa/.../request.service.ts:1209` và `request-integration.service.ts:275` vẫn truyền `autoCreate: true`. | Chưa chắc có lỗi compile hay chỉ bị bỏ qua khi lưu; kiểm tra lại. Khuyến nghị thêm lại field (nullable) để tránh mất dữ liệu. |
| `99.core-shared/src/environments/index.ts` | `isEnvTruly` không còn export (v35 export) - hiện không thấy nơi nào khác trong v35/v4 backend import, nên rủi ro thấp; `digiSignExchange` mất fallback `'digisign'` (v35: `(env ?? '') \|\| 'digisign'`, v4: `env ?? ''`) -> nếu khách không set biến môi trường, exchange rỗng; thêm `digiSignQueue='sign'`; nhiều biến mới có default cứng như `minioEnpoint='192.168.1.68'`, `keycloakDomain='https://keycloak.sharepoint.com.vn'`. | Giữ fallback `'digisign'` khi merge; xoá default IP/domain cứng khỏi code chuẩn; rà `.env` Doji. |
| `00.core/.../app-setting.entity.ts` | `value` đổi kiểu `string` -> `any`, thêm `dataType` bắt buộc (`@Property` không nullable) cho setting. Dữ liệu cũ chưa có `dataType`. | Đặt `nullable: true`/default `STRING` hoặc migrate dữ liệu setting cũ. |
| `00.core/.../digi-sign-queue.entity.ts` & `digi-sign-account.entity.ts` | `type` (`@Enum TypeSign`) khai báo bắt buộc, không nullable; thêm `countSign`, `BeforeCreate` đặt `countSign = 0`; account thêm `type/active/cert/department/digitalCertificates/...`. Doc cũ chưa có `type`. Chưa chắc: tùy MikroORM có enforce hay không trên Mongo. | Giữ hướng v4, nhưng đặt default cho `type` hoặc migrate (mặc định ký nội bộ). |
| `02.rfa/.../workflow-permission` (2 bản v4) | Cùng cây file tồn tại ở `backend-core-entity` và `backend-rfa`, hai bản đã khác nhau: bản backend-rfa có thêm `apiIntegration`, `jumpSetting_approved: string[]`, `approved_extra`, `allowUpdateStorageLocation`, các cờ notify khi cancel/reject; bản core-entity thì không. Ngoài ra có file rác `36.RunningSubmitOpinionDefaultCondition copy.ts` (có dấu cách) ở cả 2 bản. | Chốt một nơi duy nhất (khuyến nghị: backend-rfa, vì mới hơn) và import từ đó; xoá bản trùng và file `* copy.ts` (class trùng tên `RunningSubmitOpinionDefaultCondition`). |
| `02.rfa/.../request-type.entity.ts` | v4 thêm 4 collection M:M mới (`disableWithDepartments`, `disableWith`, `userGroupRequester`, `userGroupNeedShareWithRequester`), `groupAdmin` (ManyToOne Group), `folderSyncDTR`, `autoApproveRequestToCancel`. Đều nullable. v4 bỏ import `WorkflowSettingEntity` (không còn dùng). Cấu hình mới này ảnh hưởng quyền thấy/auto-share loại phiếu. | Thêm, không phá dữ liệu; nhưng logic dùng các field này nằm ở service backend-rfa - cần chốt cùng. |
| `shb-api/.../log-jobs.entity.ts` -> `00.core/.../log-job` | `tableName` 'log-shb-job' -> 'log-sync-job' và chuyển entity từ client SHB vào core. Client `shb-api` v35 vẫn import `LogJobEntity` riêng. | Nếu giữ client SHB: migrate collection hoặc cho tableName cấu hình được. Nếu SHB còn ở v35, đây là thay đổi phá dữ liệu log job của SHB. |

### Chi tiết theo entity/thư mục

Quy ước loại thay đổi: NV = logic nghiệp vụ/tính năng mới; SC = sửa schema phá tương thích; RN = rename; FM = format/import.

#### A. Entity core (v35 `00.core-service/src/entities` -> v4 `00.core/src/entities`)

| Entity (file) | Thay đổi v35 -> v4 | Loại | Ảnh hưởng DB | Hướng đề xuất / Rủi ro |
|---|---|---|---|---|
| ActivityLog | `type` thêm giá trị `'ecm'`; bỏ `@Index()` trên `type` và `action`; thêm hằng `ACTION_LOGIN_TVTL='login-tvtl'` | NV + cấu hình index | Mất 2 index -> truy vấn log chậm hơn trên collection lớn | Giữ index của v35 (không có lý do rõ để bỏ). TB |
| AppSetting | `value: string` -> `any`; thêm `dataType`; thêm type/enum import Excel (`DataType`, `AppSettingsImportExcelModel`...) | NV | field mới bắt buộc | Giữ v4 + đặt nullable. TB |
| Department | thêm `viceHeadOfDepartment`, `deactive`, `codeHrm`, `managers` (M:M Principal), `documentManagementPrincipal`, `departmentIdHrm` | NV (tích hợp HRM, quản lý tài liệu) | thêm field nullable | Giữ v4. Thấp |
| DigiSignAccount | thêm `description`, `signatureUrl`, `fullInfoSignatureUrl`, `active`, `fileName`, `signatureSize`, `type` (`TypeSign`), `autoCreated`, `cert` (.pfx), `identification`, `digitalCertificates`, `department` (tài khoản kiêm nhiệm); thêm các interface `SignData`, `DigiSignSettings`... | NV (ký số nhiều nhà cung cấp: nội bộ/vnpay/cmc theo comment) | field mới, `type` bắt buộc | Giữ v4. TB/Cao (xem bảng rủi ro) |
| DigiSignQueue | thêm `countSign`, `type`, `BeforeCreate` reset `countSign`; thêm interface `Sign`, `PositionAtt`; field thêm `public` | NV | như trên | Giữ v4. TB |
| Group | thêm `description`, `app` (mảng), `unsignedName`, `exceptation` (field viết sai chính tả "exception"? chưa chắc ý đồ); còn lại chỉ thêm `public` | NV | thêm nullable | Giữ v4. Thấp |
| I18n | thêm `viMobile`, `enMobile`, `reference`, `composition`, `division`; thêm kiểu `I18nOptions`, `Sort`, kiểu import Excel song ngữ | NV (song ngữ cho mobile, phân loại) | thêm nullable | Giữ v4. Thấp |
| Principal | chỉ thêm interface `FormDataFilterGetUserAndGroupInDpm` | NV (kiểu) | không | Thấp |
| ReferenceData | thêm `permission` (M:M Principal), kiểu import Excel, `FilterReferenceData`, `OptionsReferenceData`, `ReferenceCurrencyUnitAliases` (VND/USD) | NV | thêm collection M:M | Giữ v4. Thấp |
| RelatedItemSetting | thêm enum `ECM`, `ECM_CHILD`, `ECM_TL`, `ECM_BOR`, `PM`, `PM_PLAN`, `PM_PLAN_TASK`; thêm `configColumns`, `permissionDownloadApiUrl` (BẮT BUỘC, không nullable), `keyTranslate` | NV | `permissionDownloadApiUrl` bắt buộc -> dữ liệu cũ thiếu | Giữ v4, đặt nullable. TB |
| RelatedItem | v4 BỎ `autoCreate` | SC (mất field) | field mất | Giữ lại field (v4 code vẫn truyền `autoCreate`). Cao |
| User (user.entity.ts) | + `employeeId`, `branch`, `mainPernr`, `seniorityDate`, `identification`, `tin`, 2FA (3 field), `exceptation`, `positionCode`, `azureObjectId` (unique partial); `DepartmentInfo` thêm `employeeId`,`branch`; `Signature` thêm `type`,`department`; thêm `ImportUserToDepartmentValidateData`, `OrderBy`, `OptionQuery`. BỎ `disableSendEmail`, `syncStatus`; `dob/joinDate` đổi `types.datetime` -> `Date` | NV + SC | index unique mới; 2 field mất | Giữ v4 nhưng khôi phục 2 field bị mất. Cao |
| user.ts (interface) | thêm `isTwoFactorEnabled`, `twoFactorSecret`, `idsCurrentAndParentDepartment` | NV | không | Thấp |
| WorkflowEmail | thêm `title`, `message`, `notificationType` (enum Document/Record/Request/Borrowing) | NV | thêm nullable | Giữ v4. Thấp |
| WorkShift | thêm `department` (ManyToOne), `principals` (M:M); import | NV | thêm field | Giữ v4. Thấp |
| Notification (v35 `notification/` bị liệt kê only-v35) | Thực ra có ở v4 `00.core/.../notification`. v4 thêm `NotifyApp` (PM, INTRANET, CONTRACT, STORE, ECM), `I18N_NS` tương ứng, field Intranet (`idItem`, `IdItemSp`, `notifAction`, `type`, `iconUrl`, `PublishDate`, `ExpiryDate`) và `oneSignalId`; thêm entity mới `NotificationUserStateEntity` (bảng tối ưu song song, bật bằng setting `NOTIFICATION_USE_OPTIMIZED_TABLE`) | NV | thêm collection `notification_user_states` | Giữ v4. Thấp/TB (hai nơi ghi song song - cần chắc consistency, chưa kiểm) |
| LogJob (shb-api -> core) | tableName 'log-shb-job' -> 'log-sync-job', chuyển vào core | RN | đổi collection | Cao (xem trên) |
| ListingConfig (v35 `rfa/entities/listing-config` -> v4 `00.core`) | Chuyển lib; bỏ import service (`MyRequestsType`, `TodoType` giờ định nghĩa trong entity); thêm `selectableKey`, `quickFilterConfigs`, `selectFields`, `populateFields`, `exportExcelType`... | NV + refactor | thêm field | Giữ v4. Thấp |
| index.ts (entities) | v35 export `PrincipalEntityExpand`, `PrincipalType`, `CurrentUser`, `Permission`, `Role`... trực tiếp; v4 viết lại danh sách export (rất nhiều entity mới) | FM/NV | không | Kiểm tra các symbol bị bỏ khỏi `import {...}` ở index có còn được export qua `export *` hay không (chưa chắc). TB |

#### B. Entity ECM (v35 `libs/tvtl-tt/src/entities` -> v4 `libs/01.ecm/src/entities`)

Chung: đổi import `@ngo-backend/core` -> đường dẫn tương đối `../../../../00.core/src`; đổi `TVTL_STATUS` -> `ECM_STATUS`; hầu hết `types.datetime` -> `Date`; `FormTemplateTVTL_TT_Entity` -> `FormTemplateECM_Entity`; nhiều entity thêm `dataEform` (JSON) để lưu eform tuỳ chỉnh; thêm `@Index()` lên `active`.

| Entity | Thay đổi chính | Rủi ro |
|---|---|---|
| HoSoTaiLieu (lệch 201 dòng) | xem bảng rủi ro cao. Thêm OCR (`statusSyncOCR`, `ocrAttemptCount`, `DataSyncOCR`), Elastic (`statusSyncElastic`), ACL, cây thư mục (`parent`, `pathIds`, `parentPath`, `code`), shortcut/quicklink/clone, xoá theo lô (`deletedBatchId`), `deletedAttachmentsDigital`, `previousAttachments`, `companyInvestor`, `effectiveDate`... đổi `statusSyncTVTL`->`statusSyncECM`, `TypeFilterReportDocument`->`...HSTL` | Cao |
| CauTrucHoSo (lệch 123) | `parentId` thành nullable; thêm `idBHS`, `parent` (ManyToOne), `uuid`, `folderServerRelativeUrl`, `permissionACLRoot`, `hasUniquePermission`, `parentPath`; `viewers` đổi thành `usersRightViewers` và `viewers` được khai báo lại là collection khác; thêm interface đồng bộ DR (`CauTrucHoSoDREntity`, `PropertyDR`), kiểu phân quyền (`RightsField`, `TypeDecentralizationData`) | Cao: đổi tên/nghĩa `viewers` -> dữ liệu cũ nằm sai field |
| Attachment (lệch 82) | thêm `FullTextExtractionStatus`, `PurviewLabel`, trạng thái preview, chữ ký số, `hash`, `versionHistories`, `DeletedAttachmentEntity`, `BackendServiceType` (SharePoint/Minio/Azure...) | NV, thấp |
| PhieuMuonTaiLieu (lệch 70) | xem bảng rủi ro cao | Cao |
| DuAn (lệch 52) | thêm `leader`, `director`, `secretary`, `manager`, `projectType`, `investMethod`, `companyInvestor`, `abbreviation`, `dataEform`; `congTy` đổi ref ReferenceData -> Department; nhiều ManyToOne thành nullable | TB (đổi ref `congTy`) |
| MucLuuTru (lệch 47) | `listLinhVuc` (ref `LinhVuc`) -> `listLoaiHoSo` (ref `LoaiHoSo`); thêm `owners`, `dataEform`, `order`; bỏ các interface `CustomColumns`, `CustomFilters`, `SubType` | Cao nhẹ: đổi ref M:M, có thể mất liên kết cũ; `CustomColumns/CustomFilters` bị xoá khỏi file này (kiểm tra nơi dùng) |
| HopHoSo (lệch 35) | thêm `isFullHop`, `listBoHoSo`, `duAn`, `pnl`, `companyInvestor`, `loaiHoSo`, `mucLuuTru`, `dataEform` | Thấp |
| LoaiHoSo (lệch 34) | đổi `FormTemplate`; bỏ `CustomColumns`/`CustomFilters`; thêm `dataEform` | Thấp |
| Notification (ECM) | `notifications-tvtl` -> `notifications-ecm`, class `NotificationTVTLEntity` -> `NotificationECMEntity`; đổi các enum hành động `*_TVTL_TT` -> `*_ECM_TT` (giá trị chuỗi lưu trong DB!); thêm `SENSITIVE_KEYWORD_ALERT`, `DOCUMENT_BEHAVIOR_ALERT` | Cao (chuỗi action lưu trong dữ liệu đổi giá trị) |
| EForm / FormTemplates / Comment | `e-forms-tvtl`->`e-forms-ecm`, `tvtl-form-templates`->`ecm-form-templates`, `commentsTVTL`->`commentsECM`; FormTemplate thêm `type` (bắt buộc); `FieldMeta`, `FormMeta` chuyển sang core-shared | Cao (đổi collection) |
| LoaiTaiLieu | thêm `listLoaiHoSo` (M:M), `dataEform`, index | Thấp |
| TaiLieuMuon | nhiều field bool/ref thành nullable; thêm `tenTaiLieu`, `rfaIntegration`; đổi tên `TypeFilterReportDocument`->`...TLM` | Thấp |
| CapHoSo | `tenCapHoSo` đổi nullable -> bắt buộc; thêm `storage`, `region`, `year` | TB (dữ liệu cũ null tên) |
| Tang | thêm `khoTaiLieu` (ManyToOne, `nullable: false`!), `dataEform`; `gia` nullable | TB/Cao: ref bắt buộc mới, dữ liệu cũ không có `khoTaiLieu` |
| KhoTaiLieu | thêm `isDefault`, `managerThuThu`, `dataEform`, index | Thấp |
| Vung, Tinh, Gia, LoaiBoHoSo | thêm `dataEform`, `isHSDA` (LoaiBoHoSo), index trên `active` | Thấp |
| PhieuChuyenLuuTruTaiLieu | thêm `nguoiQuanLy` (Principal) | Thấp |
| TaiLieuChuyenKho / TaiLieuChuyenLuuTru | xem bảng rủi ro cao; Kho thêm `capHoSoOld` | Cao |
| LinhVuc, PhienBanTaiLieu, PhieuChuyenKhoTaiLieu, ThoiGianMuonTra, Ke, HoSoMuon, GiaHanMuon | chỉ đổi import / tên class FormTemplate | Không đáng kể (nằm ở cuối) |

#### C. RFA entity

- `attachment.entity.ts`: interface `AttachmentEntity` đổi tên `RFAAttachmentEntity` (tránh trùng với ECM `AttachmentEntity`), thêm `pos?: PositionAtt[]` (vị trí ký trên file). Đổi tên export -> mọi nơi import `AttachmentEntity` từ rfa phải sửa. TB.
- `request-type.entity.ts`: xem bảng rủi ro cao. Đổi toàn bộ import sang `RFAAttachmentEntity`. TB.
- `services/workflow/index.ts`: v35 export thêm `./workflow-sendemail.service` và `./type`; v4 chỉ export `./workflow.service`. Nếu repo khác import `WorkflowSendEmailService` từ lib này thì sẽ vỡ (chưa kiểm tra, thuộc backend-rfa). TB.
- `services/workflow/workflow.service.ts` (v35 953 dòng; v4 58 dòng): v4 chỉ giữ `getUserApprovableIds` (lấy principal của user + group + người ủy quyền); các hàm v35 `checkApprover`, `checkAuthor`, `checkPassStepByPercent`, `updateStepJump`, `updateStepJumpStartWorkflow`, `getWorkflowHistoryMarkdown`, `getDuedate`, `breakPermissionAfterActionWorkflow`, `breakShareViewRequest`, `getFieldConfig`, `breakWhenOpenRequest`, `convertPdfBeforeSigning`, `getUpcomingApproverIds`, `cloneFileForNewRound` KHÔNG có trong file v4 này. Chưa chắc chúng còn tồn tại ở `backend-rfa` (v4 `WorkflowService` thật) - phải đối chiếu với báo cáo repo backend-rfa trước khi kết luận "mất tính năng". Rủi ro: cao nếu merge nhầm bản stub này đè lên bản đầy đủ.
- `workflow/11.info/*` (7 file, only-v4): các class `WorkflowInfo`, `WorkflowRoundInfo`, `WorkflowStepInfo`, `WorkflowTaskInfo`, `WorkflowSupportTaskInfo`, `WorkflowPingPongTaskInfo`, `WorkflowSupervisorTaskInfo` đều có tên trong v35 (v35 viết hoa chữ đầu tên file `01.WorkflowInfo.ts`; v4 hạ chữ thường `01.workflowinfo.ts`) -> chỉ đổi tên file. Cảnh báo: git trên Windows (không phân biệt hoa/thường) dễ gây xung đột khi merge. TB.

#### D. Cây `entities/workflow-permission` (252 file only-v4 trong CSV)

Nhóm theo thư mục (đếm file): `11.condition/03.class-object/04.default` 75 + `05.mandatory` 73 (condition mặc định / bắt buộc cho từng hành động: approve, reject, cancel, add step, đổi approver, submit opinion...), `03.basic/*` (status/outcome, approver, step-position, uncategorized) ~34, `04.factory` 6, `02.core` 5, `01.json` 3, `01.core` (PermissionNames, PermissionTarget, scope manager) 6+, `02.config` 14+, `03.permissions` (PermissionBiz, PermissionData, visitors) ~14, `12.patterns` (factory + visitors) ~12, `21.utils`, `asserts`.
Kiểm tra: đây KHÔNG phải tính năng mới của v4. v35 có cây gần như y hệt ở `libs/rfa/src/services/workflow-permission` (238 file). So khớp nội dung (bỏ qua import/format): 236 file chung, chỉ 16 file khác thật sự (liệt kê dưới). Phần lớn chỉ khác đường dẫn import.

Khác biệt thật v35 -> v4 (bản core-entity):
- `01.core/02.class-object/02.WorkflowStepConfig.ts`, `01.json/01.IJsonWorkflowConfig.ts`: thêm cấu hình bước: `MethodIntegration` (service-bus/kafka/rabbitmq), `autoIntegration`, `ExtraItem`, `StepJumpSetting` (thêm `jumpSetting_returned` thành mảng, `request_to_update`, `resume`, `return_extra`), `settingButton` (tắt upload/bật share/bắt buộc ghi chú cho từng nút), nhãn nút tiếng Anh `labelButton_*_en`, `approvalDepartments`, `skipWhenNoHandler/Duplicate/DuplicateRequester`, `stepAddSecretaries`, 2 enum `SupplementaryRequestHandlingMethod`, `ProcessingTimeCalculationMethod`. Loại: tính năng mới. Rủi ro TB (JSON cấu hình lưu trong DB, thêm field tùy chọn nên tương thích ngược; riêng `jumpSetting_returned` đổi `string` -> `string[]` có thể phá cấu hình cũ - chưa chắc cách đọc).
- `01.core/02.class-object/01.WorkflowConfig.ts`: v35 có `allowNotifyPeopleOrGroup`/`withPeopleOrGroup`/`approversOfFollowingSteps`; v4 (core-entity) đổi thành bộ `...Rejected`, `...Return` và thêm cấu hình thông báo ECM (`allowSendApproverFirstStep*`, `notiStepsSendRequesterWhenReject/Approve`), `name`, `nameEN`. Chú ý: bản backend-rfa v4 lại dùng tên khác nữa (`allowNotifyApproverWhenStepRejected`, `stepsSendMailWhenApproved`...). Ba bên ba tên -> lệch cấu hình, Cao nếu khách đã lưu config theo tên v35 (`allowNotifyPeopleOrGroup`): field bị đổi/bỏ -> tính năng "gửi mail cho nhóm/người" của khách có thể ngừng chạy.
- `PermissionNames`, `PermissionNameMap`, `PermissionDataMap`, `IFunctionalFactory`, `FunctionalFactoryBase`, `DefaultConditionFactory`, `MandatoryConditionFactory`, `ConditionFactory`, `ConditionType`: thêm 3 quyền mới `runningCopyStep`, `runningRevokeCurrentTaskMode`, `configCopyStepModeInvoke` + condition `BLOCK_CANCEL_IN_STEP` (chặn huỷ phiếu theo step) + file mới `26.BlockCancelInStepCondition.ts`, `89.RunningCopyStepConditionDefault/Mandatory`, `90.ConfigCopyStepConditionDefault`, `91.RunningRevokeTaskConditionDefault`, `50.RunningRevokeCurrentStepMandatoryCondition`. Loại: tính năng mới (copy step, thu hồi task hiện tại). Giữ v4. Thấp.
- `05.mandatory/16.CancelMandatoryCondition.ts`: v35 chỉ cho huỷ khi workflow `IN_PROGRESS`; v4 cho huỷ cả khi `outcome === RETURNED`. Đây là thay đổi nghiệp vụ (cho huỷ phiếu bị trả lại). Hỏi khách Doji có muốn hành vi này không. TB.
- `03.WorkflowApproverConfig.ts`, `82.RunningEditWfAfterReturnMandatoryCondition.ts`, `index.ts`: format / comment-import. Không đáng kể.
- Hai file chỉ có ở v4 mà v35 không có trong `services/workflow-permission`: `Objects.ts`, `workflow-permission.service.ts` ở v35 (không có ở core-entity; có ở backend-rfa); và `WorkflowPermissions.ts`, `workflow-permission.entity.ts` (v35 để ở `entities/workflow-permission`, v4 cũng ở đó - giống nhau).
- File lạ: `04.default/36.RunningSubmitOpinionDefaultCondition copy.ts` (tên có dấu cách + `copy`) tồn tại trong v4 (cả hai repo), v35 cũng có `36.RunningSubmitOpinionCondition copy`, nên đây là "rác" kế thừa. Nên xoá trước khi merge (rủi ro build trên hệ thống phân biệt dấu cách / trùng class).

#### E. core-shared (v35 `00.core-shared` -> v4 `99.core-shared`)

- `environments/index.ts`: xem bảng. Cộng thêm: thêm `spDomain`, `spUrlDoclib`, `elasticSearch*`, `tikaUrl`, `ocrUrl`, `deviceVerification`, `isTwoFactorAuthentication`, `socketIo*`, `minio*` (+ `MinIOMode`), `onlineTimeout`, `jwtSecretKey`, `ldapConfigServer`, `verifyTokenWithPowerBI`, Keycloak, `internalAPIKeyJob`, Redis port/host, Kafka, RabbitMQ integration, Azure Service Bus, `singleSessionEnabled`, Azure File Storage. Loại: cấu hình tính năng mới. Thấp về mặt logic (tất cả đọc env), nhưng chứa default dev cứng. Giữ v4, sửa default.
- `.eslintrc.json`: v4 sửa `parserOptions.project` thành `libs/00.core-shared/tsconfig...` (đường dẫn). Config, không đáng kể.
- v35 có các thư mục `asserts/`, `exceptions/`, `i18n/`, `utils/` (aggregate, arrays, crypt, error-code, html-normalize, parse, pnp-bootstrap, upload, url-join) trong `00.core-shared/src` mà v4 `99.core-shared` không còn (thay bằng `interfaces/`). Chưa chắc các util này đã chuyển sang repo `backend-core-lib`; cần đối chiếu báo cáo repo đó. Rủi ro TB (nếu mất sẽ vỡ import `@ngo-backend/core-shared`).

### Chỉ có ở v35

| File v35 | Kết luận |
|---|---|
| `00.core-service/src/entities/index.ts` | Không mất: v4 có `00.core/src/entities/index.ts` (viết lại, nhiều export hơn). CSV chỉ không ghép do khác tên thư mục? (chưa rõ vì sao CSV coi là only-v35). |
| `00.core-service/src/entities/notification/index.ts` và `notification.entity.ts` | Không mất: có ở v4 `00.core/src/entities/notification/` (v4 thêm field Intranet, `oneSignalId`, enum PM/INTRANET/CONTRACT/STORE/ECM) + file mới `notification-user-state.entity.ts`. |
| `00.core-service/src/services/websocket/WebSocket.service.ts` | Không mất: chuyển sang repo `backend-core-lib` (`libs/00.core-service/src/services/websocket/web-socket.service.ts` và `libs/03.modules/websocket/web-socket.module.ts`). Đổi tên file `WebSocket.service.ts` -> `web-socket.service.ts` (nguy cơ xung đột hoa/thường trên Windows). Chưa so nội dung. |
| (ngoài CSV, phát hiện khi tự đối chiếu) `tvtl-tt/src/entities/don-vi`, `goi-thau`, `hang-muc`, `thanh-toan`, `tag`, `logs-sync-dms-to-tvtl` | v4 BỎ. v35 còn controller/validation/service cho cả 5 (don-vi, goi-thau, hang-muc, thanh-toan, tag). Đây là các chức năng TVTL cho khách; nếu khách Doji dùng thì sẽ mất khi merge. Chưa chắc khách nào dùng - cần xác nhận với người phụ trách Doji. Cao nếu còn dùng. |
| (ngoài CSV) `rfa/src/entities/listing-config` | Chuyển sang `00.core/.../listing-config` ở v4, không mất. |

### Chỉ có ở v4

Đã kiểm tra bằng cách grep tên class trong toàn bộ `ngo-backend` (v35): các entity dưới đây KHÔNG tồn tại ở v35, là tính năng mới thật của v4.

**Core (`00.core/src/entities`)** - 21 entity mới: `activity-log-queue` (hàng đợi ghi log hoạt động), `applications-integration` (ứng dụng tích hợp ngoài, có clientId + quyền ECM), `deactive-account` (vô hiệu hóa tài khoản), `elastic-search-logs`, `email-notification-log`, `excel-template` (+ kiểu nguồn dữ liệu, field template; 4 file), `export-data`, `file-cache`, `group-job-level`, `log-performent`, `master-data-version`, `minio-server-mappings`, `notification-mobile`, `notification-status`, `notification/notification-user-state` (bảng tối ưu), `recent-search`, `recycle-bin`, `sidebar-configs`, `user-manual-doc`, `user-session` (phiên đăng nhập, dùng cho single-session), `users-device` (thiết bị, xác minh thiết bị), `view-configs`. Cùng `constants/index.ts` (enum `AppType`, `LinkType`, `ATMItem`...; có `AppType` đã tồn tại trong v35 - cần so sánh nếu trùng). Mọi entity đều là collection mới, thêm vào không ảnh hưởng dữ liệu cũ. Một số có thể được các tính năng khác ở repo core/lib dùng - xem báo cáo của các repo đó.

**ECM (`01.ecm/src/entities`)** - 27 entity thực sự mới ở v4: `company-investor` (chủ đầu tư), `du-an-con`, `project-type`, `invest-method`, `destruction-document` (huỷ tài liệu), `document-behavior-log` + `security-alert-log` + `sensitive-keyword-search-log` (giám sát hành vi và từ khoá nhạy cảm), `ecm-upload-file-log`, `integration-access-log`, `folder-path-configs`, `loai-tai-lieu-tracking-settings` (cảnh báo theo ngưỡng thời gian), `logs-sync-dms-to-ecm` (là bản đổi tên của logs-sync-dms-to-tvtl), `ocr-field-mapping`, `report-kho-luu-tru`, `shared-document`, `user-favorite-document`, và hệ phân quyền ACL kiểu SharePoint: `permission-acl`, `permission-ace`, `permission-acl-template`, `permission-ace-template`, `permission-acl-application`, `permission-ace-application`. Còn lại là entity đã có ở v35 dưới tên `tvtl-tt` (xem mục B).
- File cấu hình repo ECM (`.eslintrc.json`, `project.json`, `tsconfig*.json`, `types/custom.d.ts`, `readme.md`) và gốc repo (`build.js` - minify bằng terser, `webpack.config.js`, `tsconfig*.json`, `project.json`, `src/index.ts`): cấu hình build của repo mới tách; không có tương đương ở v35 monorepo. Thấp.

**RFA (`02.rfa/src`)** - 4 entity mới: `driver` (tài xế, dùng cho đặt xe), `hand-over-history` (lịch sử bàn giao + `ListHandoverCategory`), `integration-request` (tích hợp), `on-leave` (nghỉ phép, có kiểu import Excel).
- Service `department`, `principal`, `roles`, `user`, `dal.ts`, `service-base.ts`: class có cùng tên đã tồn tại ở v35 `libs/rfa/src/services/...`; CSV coi là only-v4 vì tên file/đường dẫn khác. Chưa so nội dung từng file (nên diff tay: `service-base.ts`, `principal.service.ts` có thể chứa logic phân quyền). TB.
- `workflow-permission/*` (252 file): xem mục D (không phải mới).
- `core-shared/src/interfaces/index.ts` (`FieldMeta`, `FormMeta`, `TypeMap`): chuyển từ trong entity ECM v35 (eform, notification) sang core-shared.

### Khác biệt không đáng kể

- `core-shared/.eslintrc.json`: đổi `parserOptions.project` theo thư mục mới.
- `core/readme.md`: đổi tiêu đề "rfa" -> "libs-core-service".
- `gia.entity.ts`, `linh-vuc.entity.ts`, `phien-ban-tai-lieu.entity.ts`, `phieu-chuyen-kho-tai-lieu.entity.ts`, `thoi-gian-muon-tra`, `ke`, `ho-so-muon`, `gia-han-muon`: chỉ đổi import `@ngo-backend/core` -> đường dẫn tương đối (và đổi tên class FormTemplate); `gia` thêm `dataEform` nullable.
- `fe/am/src/commons/utils/arrays.ts` ghép với `workflow-permission/asserts/Arrays.ts`: CSV ghép theo tên file (moved-name), thực chất là ghép sai (frontend vs backend); khác chỉ ở format (dấu nháy, xuống dòng); nội dung hàm `sequential/parallel/concatFlatten` như nhau. Không đáng kể.
- 14 file trong cây workflow-permission chỉ khác đường dẫn import (`@ngo-backend/core` -> tương đối): không đáng kể.
- Ba file `index.ts` barrel của cây workflow-permission chỉ khác dòng export/comment: không đáng kể.

Phạm vi chưa phân tích sâu (ghi chú): nội dung từng file `04.default` / `05.mandatory` của workflow-permission (150 file) chỉ được so ở mức khác nhau sau khi bỏ import (236/252 giống hệt); các service `rfa/src/services/{department,principal,roles,user}` v4 chưa diff với v35; các hàm của `workflow.service.ts` v35 chưa tìm vị trí mới trong backend-rfa.


---

## backend-core-lib

Phạm vi: 72 file `diff` + 202 file `only-v4` (không có file `only-v35` trong CSV). Đường dẫn rút gọn: `core` = `libs/00.core/src`, `svc` = `libs/00.core-service/src/services`, `shared` = `libs/00.core-shared/src`, `modules` = `libs/03.modules`.

### Tóm tắt

- v4 là **thư viện đóng gói riêng** (`@ngo/backend`, publish lên npm riêng; xem `CLAUDE.md` của repo), còn v35 là code nằm trong monorepo, import qua alias `@ngo-backend/core*`. Hệ quả: gần như MỌI file lệch đều có đổi import (`@ngo-backend/core-service` -> `@ngo/backend-entity`, `@ngo-backend/core-shared` -> đường dẫn tương đối `../../../00.core-shared/src`). Entity (`libs/00.core-service/src/entities`) và controller của v35 không còn nằm trong repo lib này nữa (sang `backend-core-entity` và `backend-core`), nên `core/src/index.ts` của v4 không còn export controllers.
- v4 là **superset chức năng** của v35 ở lib lõi: đã kiểm tra bằng grep, mọi tên method của 19 service lớn ở v35 đều còn ở v4 (trừ `UserService.clearCacheByLoginName`). Khác biệt nằm ở thân hàm, chữ ký hàm, và rất nhiều tính năng mới.
- Không tìm thấy code riêng của Doji (không có chuỗi `doji`) trong `libs/00.core*` của v35. Chỉ có các hằng/logic TVTL, `fanxipan` dùng chung cho cả hai bên. Vì vậy phần lớn rủi ro merge là "v4 đổi hành vi so với v35 đang chạy ở Doji", không phải "mất logic khách".
- Có **3 thay đổi chữ ký/hợp đồng** dễ làm gãy code gọi từ v35: workshift (`getEndDate`, `getRemindDate`, `getDueDate`, và cách lọc ca theo `pnl` -> `department/principals`), `AuthGuard` (thêm nhiều chế độ xác thực + cache user qua Redis), `AttachmentService.convert2pdf` (watermark lấy từ tham số `showWatermark` thay vì app setting).
- `JoiValidationPipe` v4 **không còn trả chi tiết lỗi validate** (`error.details`) về client, chỉ log; và `ErrorInterceptor` đổi cách dựng message lỗi. Ảnh hưởng mọi API và frontend nào đang đọc chi tiết lỗi.
- v4 thêm rất nhiều hạ tầng mới (Azure Blob/File Storage, MinIO, Redis, Kafka, RabbitMQ, Service Bus, Web PubSub, Purview, Elastic, realtime socket, session đơn, MasterDataCache, ECM upload log, Azure AD sync...). v35 không có thứ nào trong số này (grep rỗng). Khi merge là thêm mới, rủi ro nằm ở DI/module: `CoreModule` nay `@Optional()` nhiều provider và phụ thuộc biến môi trường (`REDIS_URL`, `SINGLE_SESSION_ENABLED`, ...).
- Mất tính năng khi lấy v4 làm gốc: `POST /clear-cache-by-login-name` (controller v35) + `UserService.clearCacheByLoginName` không còn ở v4 (chưa chắc có thay thế; xem Chi tiết). `convertDataUsers` (import Excel user) ở v4 không còn set `syncStatus: 'active'` và `allowManageSignature`.
- Cả hai bên đều còn **fallback secret Azure AD hard-code** trong `auth.guard.ts` (`process.env.CLIENT_SECRET || '<chuỗi cố định>'`) và `crypt.ts` có `DEFAULT_KEY` cố định (v4 chỉ đổi thành `export`). Không phải lệch giữa 2 bên nhưng nên xử lý khi merge (không dán lại giá trị vào báo cáo).

### Rủi ro cao cần xử lý trước

| File | Vấn đề | Đề xuất |
|---|---|---|
| `core/passport/auth.guard.ts` | v4 viết lại cách xác thực: thêm `@Job`, `@AppAuth`, `@PowerAutomateAuth`, header `fx-authorization-type: Teams`, Keycloak, `jwtSecretKey`, xác thực Graph token bằng JWKS (khi có `tenantId`), kiểm tra TTL token theo setting, danh sách "public endpoint bị chặn" lấy từ setting, cache `CurrentUser` trên Redis (có TTL 30 phút) với việc dựng lại `canAccessAny*` mỗi lần đọc. v35 chỉ có Outlook/jwtKey/Graph. Đây là file auth toàn hệ thống, đổi ảnh hưởng mọi khách. Fallback Guest user của v35 (gọi Graph `/users` lọc `userType eq 'Guest'`) không còn; v4 thay bằng quy tắc `userPrincipalName` chứa `#EXT#` thì dùng `mail`. | Lấy v4 làm gốc. Trước khi merge phải test lại đăng nhập Doji theo đúng chế độ họ đang dùng (Graph token / jwtKey) và guest/external user; xác nhận `environment.tenantId`, `REDIS_URL` của Doji để biết nhánh nào chạy. |
| `svc/workshift/workshift.service.ts` (+ `utils.ts`) | Đổi hợp đồng: `getEndDate(pnl, startDate, days)` -> `getEndDate(startDate, days)`, `getRemindDate(pnl, endDate, days)` -> `getRemindDate(endDate, days)` (tự tìm `pnl` có `isPnl=true`), `getDueDate` thêm tham số `customStartTime, user, group, department, listTimeRangeUsed`. Ca làm việc từ lọc theo `pnl` sang lọc theo `principals` (user/nhóm) rồi `department`. `utils.ts` sửa bug `h/m = 0` bị coi là falsy và thêm `department`, `principals` vào bản ghi ca. Code v35 đang gọi bản cũ: `libs/00.core/.../workshift.controller.ts:70,75`, `libs/am/.../assignment.service.ts:2271`, `libs/rfa/.../workflow.service.ts:599`. | Chốt theo v4 nhưng phải sửa/kiểm tra mọi nơi gọi ở app khách. Cần xác nhận dữ liệu ca đã có `department/principals` (migration) nếu không `getDueDate` sẽ trả sai/undefined. |
| `svc/attachment/attachment.service.ts` | `convert2pdf` v35 đọc app setting `PREVIEW_ENABLE_SHOW_WATERMARK` (bật/tắt toàn hệ thống). v4 bỏ setting này ở nhánh SharePoint, thay bằng tham số `showWatermark === 'true'` do caller truyền; nếu controller/frontend không truyền thì **không bao giờ đóng watermark**. (`PREVIEW_ENABLE_SHOW_WATERMARK` vẫn còn trong `attachment-minio.service.ts`, nên MinIO còn dùng setting cũ: hai backend lưu trữ xử lý khác nhau.) | Chốt hướng v4 chỉ khi frontend v4 truyền `showWatermark`; nếu Doji đang dựa vào setting, thêm fallback đọc setting khi tham số vắng mặt. |
| `core/pipes/joi-validation-pipe.ts`, `core/interceptors/error.interceptor.ts` | v4: validate lỗi chỉ `console.log` rồi ném `C400Exception(ValidationError)` không kèm `error.details`; `ErrorInterceptor` đọc `getResponse()` và gộp `data[].message` thành chuỗi. Frontend nào hiển thị chi tiết trường lỗi sẽ mất thông tin; format message lỗi cũng đổi. | Giữ v4 nếu chủ ý (an toàn hơn, tránh lộ schema) nhưng cần test frontend; nếu cần giữ chi tiết, truyền lại `error.details`. |
| `svc/user/user.service.ts` + `core/subscribers/*` | v4 tách `UserService` thành `user-base`, `user-actions`, `user-import-excel`, `user-action-to-group`. Mất `clearCacheByLoginName` (v35 có endpoint `POST /clear-cache-by-login-name` gọi nó). `convertDataUsers` không còn set `syncStatus: 'active'`, `allowManageSignature` khi import Excel. `UserSubscriber`/`GroupSubscriber` mới còn xóa `MasterDataCacheService` sau flush. `DepartmentService` giờ phụ thuộc `DepartmentBaseService` + `forwardRef(DepartmentService)`. | Lấy v4; bổ sung lại `syncStatus`/`allowManageSignature` vào `convertDataUsers` nếu chủ ý vẫn cần; quyết định bỏ hay giữ endpoint xóa cache theo loginName (hiện cache được xóa trong `user-actions.service.ts` khi cập nhật user). |
| `svc/email/email.service.ts` | Constructor v4 bắt buộc `EmailNotificationLogService` (không `@Optional`) và `SendMessageQueue` (`@Optional`); thêm đường gửi qua queue RabbitMQ (`sendEmailViaQueue`) dùng setting `EMAIL_QUEUE_NAME` và biến `rabbitmq_integration_approved_routing_key`, thêm callback `SendMailResponse`. Module nào dựng `EmailService` mà thiếu provider sẽ lỗi DI khi khởi động. | Đảm bảo `CoreModule` của app khách cung cấp đủ provider; kiểm tra Doji có RabbitMQ không (nếu không, nhánh queue phải tắt qua setting). |
| `svc/principal/principal.dal.ts`, `principal.service.ts` | v35 sắp xếp `jobLevel` ở tầng JS (`principal.service`) và có tìm gợi ý theo `departmentCode`. v4 chuyển sort vào aggregate (`jobLevelSort`, `$convert` sang int), hỗ trợ `departmentCodes[]`, thêm lookup `directManager`. Kết quả thứ tự/tìm kiếm người dùng có thể khác. | Lấy v4, test search người/nhóm (đặc biệt người không có `jobLevel`). |
| `svc/service-base.ts`, `v3-service-base.ts` | Thêm `findAll`, `convertSort`, các hàm `*WithTransaction` (service-base) và `findAll`, `convertSort` (v3). `V3ServiceBase.paginate` giờ ép `populate` về mảng rỗng khi không truyền (v35 để mặc định MikroORM). Lõi của mọi service nên sai sót ở đây lan ra toàn bộ; `AppSettingService.getValueByKey` đã chuyển sang `findAll` + `fields:['value']`. | Lấy v4; chạy regression các service có dùng `paginate` mà không truyền `populate` (chưa chắc có chỗ phụ thuộc populate ngầm). |
| `svc/counter/counter.service.ts` | `getNextCount` v35: `nativeUpdate` rồi `find` (hai bước, có race). v4: `findOneAndUpdate` upsert + `returnDocument:'after'` nguyên tử. Có chút lưu ý: `result.value?.seq` phụ thuộc phiên bản driver mongodb (v5/v6 trả về khác nhau), chưa chắc luôn đúng. | Lấy v4 nhưng kiểm tra phiên bản driver; test sinh số liên tục (có thể trùng/khác khởi tạo từ 1). |
| `shared/i18n/index.ts`, `shared/exceptions/*` | Thêm mã `SessionInUse/Invalid/Required` (60000-60002) và `C406Exception`, `C409Exception`. Thuần thêm mới, nhưng frontend khách phải hiểu mã mới (đăng nhập một phiên). | Giữ v4. |
| `svc/index.ts` (+ các `index.ts`) | `services` array của v4 tăng từ ~25 lên ~90 provider; nhiều `forwardRef`. Nếu app khách import `services` nguyên cả mảng thì kéo theo các service cần Redis/Azure/MinIO. | Kiểm tra `core/module.ts` (nằm ngoài danh sách này) để biết provider nào bật có điều kiện. |

### Chi tiết theo chức năng/thư mục

#### Xác thực / phân quyền (`core/passport`, `core/subscribers`, `core/interceptors`, `core/pipes`)

- `core/passport/auth.guard.ts` (v35: 125 dòng riêng, v4: 738 dòng riêng) — Loại: thêm tính năng + sửa bug + refactor. Rủi ro: Cao.
  - v35: `IS_PUBLIC_KEY`, `CURRENT_USER_CACHE_PREFIX`... khai báo trong file; xác thực: Outlook (OBO qua Graph), `jwtKey`, hoặc Graph token (gọi `/me`, rồi fallback guest qua `/users`); cache `CurrentUser` bằng `cacheManager` (in-memory).
  - v4: các hằng chuyển vào `shared/consts`; thêm decorator `@Job()` (so khớp header `x-internal-key` với `internalAPIKeyJob`), `@AppAuth()` (token app, `getApplications`), `@PowerAutomateAuth()`; chế độ Keycloak (gọi userinfo), `jwtSecretKey`, verify token Graph qua JWKS (`crypto.subtle`), kiểm tra token hết hạn theo setting `getCustomTokenTTL` (nếu < 1 giờ), token Power BI; header `Teams` cạnh `Outlook`. Public endpoint có thể bị chặn lại bằng setting (`getProtectedPublicEndpoints`). Cache `CurrentUser` chỉ lưu phần dữ liệu thuần, ưu tiên Redis có TTL, rồi dựng lại hàm `canAccessAny`.
  - Đề xuất: lấy v4, nhưng v4 vẫn còn secret client Azure hard-code làm mặc định; thay bằng biến môi trường bắt buộc khi merge.
- `core/passport/index.ts`, `core/decorators/index.ts`, `core/interceptors/index.ts` — chỉ thêm export cho các guard/decorator/interceptor mới (xem "Chỉ có ở v4"). Thấp.
- `core/passport/permissions-guard.ts` — chỉ đổi import `CurrentUser`. Không đáng kể.
- `core/subscribers/user.subscriber.ts`, `group.subscriber.ts`, `subscribers/index.ts` — Thêm tính năng. Sau mỗi `flush` có thay đổi `UserEntity`/`GroupEntity` thì xóa cache `MasterDataCacheService` (`delByPrefix('users:')`, `resetAll`). `GroupSubscriber` còn bổ sung vào `principal.description` phần local-part của `workEmail` và bản không dấu tiếng Việt (`removeVietnameseTones`) của `displayName`/`name`. `subscribers` array thêm `RoleSubscriber`, `AppSettingSubscriber`. Rủi ro: TB (thay đổi dữ liệu tìm kiếm principal và phụ thuộc singleton `MasterDataCacheService.instance`). Chấp nhận v4.
- `core/interceptors/transform.interceptor.ts` — Thêm tính năng/log. Bỏ qua khi `context.getType()==='rmq'`; thêm log `StartAPI`, log dung lượng response và `heapUsed`. Chú ý `JSON.stringify(data)` mỗi response chỉ để đo kích thước: tốn CPU/bộ nhớ trên response lớn. Rủi ro: TB (hiệu năng). Đề xuất: lấy v4 nhưng cân nhắc tắt đo kích thước ở production.
- `core/interceptors/error.interceptor.ts` — Đổi logic dựng message lỗi (xem bảng rủi ro). TB.
- `core/pipes/joi-validation-pipe.ts` — Không trả `error.details` (xem bảng). TB-Cao với frontend.
- `core/pipes/id-validation-pipe.ts`, `core/filters/exceptions.filter.ts`, `core/middlewares/log.middleware.ts`, `core/seeds/*`, `core/subscribers/entity.subscriber.ts`, `core/index.ts` — chỉ đổi import/export (`core/index.ts` bỏ export controllers và core-service/core-shared; thêm `03.modules/minio`, middlewares, utils). Không đáng kể về logic, nhưng `core/index.ts` đổi bề mặt export: ai `import ... from '@ngo-backend/core'` để lấy controllers/service sẽ hỏng. Thấp-TB.

#### Dịch vụ người dùng / phòng ban / nhóm / vai trò (`svc/user`, `svc/department`, `svc/group`, `svc/principal`, `svc/roles`, `svc/user-favourite`, `svc/user-permission`, `svc/job-title`)

- `svc/user/user.service.ts` (264/1117) — refactor lớn + thêm tính năng. v35 1190 dòng chứa toàn bộ; v4 còn 2105 dòng ở `user.service.ts` và tách ra `user-base`, `user-actions`, `user-import-excel`, `user-action-to-group`. Đã kiểm tra mọi method v35 có mặt ở v4 (`getDataUsers`, `updateSignatures`, `getADInfo`, `importDataUsersStaffDirectory`, ...), trừ `clearCacheByLoginName`. Logic mới: `getUserById`, `updateConcurrent`, `validateImportUserToDepartment`, `addDepartmentInfo`, tạo ảnh chữ ký (`generateSignaturesImage`, `updateDigiSignatures`), `changeRequesterCandidates`, `getRoleListUser`. Chuỗi `'Eoffice All Users'` đổi thành hằng `groupEofficeAllUser`. Mất `syncStatus`/`allowManageSignature` ở `convertDataUsers` (đã kiểm tra grep trong lib: không còn; `backend-core/.../user.validation.ts` và entity v4 vẫn có field này, nên có thể còn được xử lý ở chỗ khác, chưa chắc). Rủi ro: Cao. Đề xuất: lấy v4, vá hai điểm trên.
- `svc/user/user-not-ad.service.ts`, `user.dal.ts`, `user/index.ts`, `user-permission.service.ts`, `job-title.service.ts` — chỉ đổi import (`NJRS_REQUEST` từ `shared`, entity từ `@ngo/backend-entity`). Không đáng kể.
- `svc/department/department.service.ts` (254/1297) — refactor + thêm tính năng. v35 1003 dòng, v4 2109 dòng và tách `department-base`, `department-actions`. Method v35 đều còn ở v4. v4 thêm: `addDepartmentDetail`, `updateDepartmentDetail`, `transferDepartment`, `createDepartmentGroup`, `removeGroupsFromDepartment`, `getAllSubDepartmentAggregate`, `getAllSubDepartmentIdsByIds`, `getAllUserIdInDepartments`, `getDepartmentExportExcel`, `getDepartmentsForExport`, `getDeptSameLvlByDeptNlevel`, `getMaxOderOfChilds`, `getDataDepartmentOrgChartRender`, `searchDepartmentInNewChart`, `validateImportDepartment`, `updateDepartmentRecursion`. Phần lớn dòng "v35 chỉ có" là code bị chuyển sang file khác/viết lại (đổi `_.x` thành import lodash theo tên). Không xác nhận được từng dòng bị chuyển đúng 100%: chưa chắc các nhánh `importDataExcel` (tạo SP group, head of department, `otherGroups`) hành vi y hệt. Rủi ro: Cao (dữ liệu phòng ban/nhóm SharePoint). Đề xuất: lấy v4, test import Excel phòng ban và đồng bộ nhóm SP.
- `svc/group/group.service.ts` (72/627) — thêm tính năng + sửa bug nhỏ. v4 tách `group-base`, `group-actions`, `group-import-excel`; thêm `addGroup`, `addUsersToGroups`, `deleteUsersOutGroups`, `deleteGroupSharepoint`, `removeUsersToSPGroups(+Intranet)`, `findAllDepartmentOfGroup`, `findDepartmentGroupById`, `getDataDetail`. Lệch cấu hình: v35 `group.service.ts:351` có mặc định `spLoginNamePrefix || 'i:0#.w|fanxipan'` (kiểu claims Windows của một khách cụ thể) trong khi mọi nơi khác dùng `'i:0#.f|membership|'`; v4 thống nhất về `'i:0#.f|membership|'`. Nếu khách nào chạy on-prem phụ thuộc giá trị `fanxipan` mà không đặt `spLoginNamePrefix` thì sau merge hành vi đổi. Rủi ro: TB. Đề xuất: lấy v4, đảm bảo khách on-prem có đặt `SP_LOGIN_NAME_PREFIX`.
- `svc/group/group.service.ts`: tham số `isTVTL` trong `importNewData` còn nguyên ở cả hai bên (logic riêng TVTL nằm trong file dùng chung, dùng cờ tham số, không phải cờ cấu hình).
- `svc/principal/principal.service.ts` (28/625), `principal.dal.ts` (86/333) — chuyển sort `jobLevel` vào aggregate, `departmentCodes[]`, lookup `directManager`, thêm `findPrincipalByUser`, `getUserAndGroupInDpm`, `getDepartmentsByPrincipals`, `getPrincipalUserInGroup`; tách `principal-base.service.ts`. Rủi ro: TB.
- `svc/roles/roles.service.ts` — thêm `getAllRoles`, `newImportExcel` (import Excel vai trò). Thấp.
- `svc/user-favourite/user-favourite.service.ts` (33/127) — v35 dựng query bằng helper `_buildQuery`; v4 viết lại (có zod `getDataUserFavouriteValidation`). Chưa đọc từng dòng; nhìn từ diff thấy cùng chức năng (lọc `userId`, populate `favUser`, `favUser.department`). Thấp.
- `svc/activity-log/actitvity-log.service.ts` (18/125) — thêm `loginLogsRetrieve`; bộ lọc (`apps`, `listCreatedBy`, `notIncludesActions`, `created.from/to`...) được dựng lại. Chưa so từng điều kiện lọc; TB.

#### Thông báo, email, cài đặt (`svc/notification`, `svc/email`, `svc/app-setting`, `svc/workflow-email`, `svc/i18n`, `svc/reference-data`)

- `svc/notification/notification.service.ts` (35/567) — thêm tính năng lớn: bản "tối ưu" (`getNotifiesByUserOptimized`, `getNotifiesByUserPaged`, `dualWriteToOptimized`, `syncToOptimized`, `resetAndSync`, `getUseOptimized`, `getNotifiesByUserMobile`, cache `getDaysActive` 5 phút). v35 `getNotifiesByUser` giữ lại ở v4 nhưng viết lại phân trang/đọc `DAYS_ACTIVE_GET_NOTIFICATION`. Đoạn v35 rút gọn `userAction` (chỉ giữ id/loginName/fullName/principal) khi trả về không còn ở dạng cũ (chưa chắc v4 làm ở chỗ khác). Rủi ro: TB (dual write có thể tạo thêm collection, cần đọc `getUseOptimized` để biết có bật mặc định không).
- `svc/email/email.service.ts` — xem bảng rủi ro. Thêm `pushNotification`, `updateMailSentFrom`, log gửi mail. `sendMailByNodeMailer` vẫn còn nhưng giờ trả về kết quả. TB-Cao.
- `svc/app-setting/app-setting.service.ts` (39/307) — `getValueByKey*` dùng `findAll` + `fields` (đỡ nặng); thêm `importExcelDataAppSettings`, `compareDataImport`, `checkAnimationLoadingEnabled`; constructor thêm `RecycleBinService`. Thêm phụ thuộc DI mới nên mọi nơi tự `new`/khai báo provider riêng cho `AppSettingService` phải cập nhật. TB.
- `svc/workflow-email/workflow-email.service.ts` (11/98) — thêm `getAllEmailTemplate`; phần còn lại là chuẩn hóa. Chưa kiểm tra chi tiết đoạn gửi báo lỗi (`MAIL_RECIPIENTS_BUG_REPORT`, subject `EDucoment support ticket`) có thay đổi ý nghĩa không. Thấp-TB.
- `svc/i18n/i18ns.service.ts` (21/232), `svc/reference-data/reference-data.service.ts` (4/217) — thêm import Excel (`importExcelDataI18n`, `importExcelReferenceData`, `compareDataImport`), `parseDeleted`, `getDataStationary`, `getListDataDMS`. Phần i18n `values?.x.trim()` đổi sang dạng an toàn null. Thấp.
- `svc/related-item/related-item.service.ts` (42/85) — thêm `checkPermissionDownload`, `handleGetParams`; đổi cách dựng tham số (`params`) theo `RelatedItemSettingType` (RFA, RFA_CROSS_SITE). Rủi ro: TB (liên quan phân quyền tải file và URL điều hướng).
- `svc/related-item-setting`, `notification-limits`, `digi-sign-queue`, `audit`, `counter`: chỉ đổi import (trừ `counter`, đã nêu ở bảng). 

#### Ký số, tệp đính kèm (`svc/digi-sign-account`, `svc/attachment`, `svc/sp-permission`, `svc/sp-cert`)

- `svc/digi-sign-account/digi-sign-account.service.ts` (21/657) — thêm lớn: tài khoản ký số nội bộ (`createDigisignInternalAccout`), VNPAY, `createCertificate`, `createSignatureImageDefault`, `handleCheckValidDigitalCert`, `handleGetAccessToken`, `getUsersAndAccounts`, `getPositionsLoginName`, `updateSignaturesUserEntity`. Chữ ký `removeSignature(signature, userId)` -> `removeSignature(signature, appName, ...)`, `validSigns` đọc qua `Promise.allSettled`; controller v35 gọi bản cũ. Nhiều setting mới (`ENABLE_INTERNAL_ACCOUNT`, `ENABLE_VNPAY_ACCOUNT`, `SIGN_CMC_CONFIG`, `MAX_COUNT_RE_SIGN_CKS`, ...). Rủi ro: Cao với module ký số của Doji nếu có. Đề xuất: lấy v4; test luồng ký/xoá chữ ký.
- `svc/attachment/attachment.service.ts` (34/1100) — v35 272 dòng, v4 1402 dòng + `attachment-base`, `attachment-wopi`. Giữ SharePoint (`rename`, `upload`, `ensureFolder`, `convert2pdf`) và thêm: upload chunk/base64, PDF cache (`getPdfCacheKey`, `invalidatePdfCache`), stream PDF từ SharePoint/on-prem, `cloneFileCrossSite`, quyền (`getFullPermissions`, `buildFullPermissions`), `getInitTree`. Watermark đổi cách quyết định (xem bảng). Tên tệp upload giờ được `decodeURIComponent` ở mọi nơi (v35 một chỗ không decode: tên có `%` có thể khác). Rủi ro: Cao.
- `svc/sp-permission/sp-permission.service.ts`, `svc/sp-cert/share-point-cert.service.ts` — chỉ thêm kiểu trả về/import, không đổi logic. Không đáng kể.

#### Tiện ích dùng chung (`shared`)

- `shared/consts/index.ts` (302) — chỉ thêm: quyền (`ManageCategory`, `ViewListingConfig`, ...), nhiều `AppSettingKey`, mã mới. `SYSTEM_USER_ID` chuyển sang `@ngo/backend-entity`. Không có hằng nào của v35 bị xoá/đổi giá trị (diff không có dòng "-" ngoài `SYSTEM_USER_ID`). Thấp.
- `shared/utils/aggregate.ts` (21/29) — `normalize` bọc `try/catch` (trả nguyên dữ liệu nếu lỗi, v35 sẽ ném lỗi); thêm tuỳ chọn `project` cho `$lookup`. Thấp.
- `shared/utils/url-join.ts` — thêm `isValidUrl`. `shared/utils/crypt.ts` — `DEFAULT_KEY` thành `export` (lộ khoá mặc định ra ngoài lib). Thấp-TB (bảo mật nhẹ).
- `shared/exceptions/*`, `shared/i18n/index.ts` — thêm exception/mã mới (xem bảng).
- `shared/index.ts`, `shared/utils/index.ts`, `svc/index.ts`, `svc/utils/index.ts`, `svc/index.ts` gốc — thêm export.
- `core-service/README.md` (0/1661) — v4 thêm tài liệu 1661 dòng (v35 gần như rỗng). Không ảnh hưởng chức năng.

### Chỉ có ở v35

Không có file nào ở trạng thái `only-v35` trong CSV. Những thứ "v35 có mà v4 thiếu" tìm được ở mức hàm/dòng:

- `UserService.clearCacheByLoginName` và endpoint `POST /clear-cache-by-login-name` (controller v35, nằm repo khác): v4 không có (grep toàn `v4/` rỗng). Chưa chắc đã có cơ chế thay thế; trong v4 cache `CurrentUser` được xoá trực tiếp ở `user-actions.service.ts` khi cập nhật user (key `CURRENT_USER_CACHE_PREFIX|<loginName>`).
- `convertDataUsers` (import Excel) không còn `syncStatus: 'active'` và `allowManageSignature`.
- Fallback "guest user" qua Graph `/users?filter=userType eq 'Guest'` trong `validateGraphToken` (thay bằng quy tắc `#EXT#`).
- Cờ `PREVIEW_ENABLE_SHOW_WATERMARK` không còn được đọc trong `AttachmentService.convert2pdf` (SharePoint).
- Chi tiết lỗi validate (`error.details`) không còn trả về khách.
- Mặc định `spLoginNamePrefix = 'i:0#.w|fanxipan'` ở một điểm của `group.service` (v4 thống nhất về `i:0#.f|membership|`).
- Các tên method khác của v35 đều có ở v4 (đã kiểm tra tự động). Chữ ký đổi: `workshift.getEndDate/getRemindDate/getDueDate`, `digiSignAccount.removeSignature`.

### Chỉ có ở v4

202 file mới (grep v35: không có ở nơi nào khác, nên là tính năng mới thật, không phải di chuyển).

| Nhóm | Số file xấp xỉ | Chức năng | File đại diện |
|---|---|---|---|
| Lưu trữ tệp: Azure Blob/File Storage, MinIO, file service | ~35 | Backend lưu trữ thay thế SharePoint: factory, service, `Attachment*BaseService`, `IFileStorageService`, versioning | `svc/attachment-minio/attachment-minio.service.ts`, `svc/azure-blob-storage/*`, `svc/azure-file-storage/*`, `svc/file/*`, `svc/minio/*`, `svc/file-storage-versioning/*` |
| Upload SharePoint theo phiên & quyền tệp | 6 | Upload chunk qua session SharePoint, quyền xem/tải tệp, tách `AttachmentBaseService` | `svc/attachment-sp-session/*`, `svc/attachment-permission/*`, `svc/attachment/attachment-base.service.ts`, `attachment-wopi.service.ts`, `spicon.ts`; guard/interceptor/decorator `attachment-permission*`, `attachment-purview-label*` ở `core` |
| ECM upload log | 7 | Ghi log từng file upload, kiểm tra toàn vẹn sau upload, gate bằng setting `ENABLE_ECM_UPLOAD_FILE_LOG` | `svc/ecm-upload-file-log/*` (có `README.md`) |
| Hạ tầng bất đồng bộ / tin nhắn | ~25 | Redis (kèm guard kết nối), Kafka, RabbitMQ, Azure Service Bus, hàng đợi gửi message/email, web socket, realtime socket, Web PubSub, presence | `svc/redis/*`, `svc/rabbitmq/*`, `svc/kafka/*`, `svc/service-bus/*`, `svc/send-message-queue/*`, `svc/email-queue-subscriber/*`, `svc/realtime-socket/*`, `svc/websocket/*`, `svc/azure-web-pubsub/*`, `svc/presence/*`, `svc/message-processing/*` |
| Tài khoản & Azure AD | ~15 | Đồng bộ người dùng từ Azure AD (Graph), cert Graph, giải quyết drive, Purview nhãn dữ liệu, Azure AI Language, đăng nhập local/JWT/session đơn, deactive account | `svc/azure-ad-sync/*`, `svc/graph/*`, `svc/purview/*`, `svc/azure-ai-language/*`, `svc/auth/*`, `svc/deactive-account/*`, `svc/user-session/*`, `core/passport/{jwt-auth,jwt.strategy,local-auth,local.strategy,session,temp-jwt-auth}*` |
| Phiên đơn & thiết bị | 4 | Chỉ cho một phiên đăng nhập (bật bằng `SINGLE_SESSION_ENABLED`), quản lý thiết bị và thông báo mobile | `core/passport/session.guard.ts`, `svc/users-device/*`, `svc/notification-mobile/*` |
| Cache & dữ liệu danh mục | ~22 | Cache master data (đặt lại sau khi sửa user/nhóm), cache provider (Redis/manager), phiên bản master data, đếm sử dụng, listing/view config, sidebar, recent search, recycle bin | `svc/master-data-cache/*`, `svc/master-data-version/*`, `svc/master-data-usage/*`, `svc/listing-config/*`, `svc/view-configs/*`, `svc/sidebar-configs/*`, `svc/recent-search/*`, `svc/recycle-bin/*`, `modules/cache/*` |
| Phòng ban / nhóm / người dùng (phần tách) | 11 | Các service `*-base`, `*-actions`, `*-import-excel`, `user-action-to-group` (đã mô tả ở Chi tiết) | `svc/department/department-actions.service.ts`, `svc/group/group-actions.service.ts`, `svc/user/user-actions.service.ts`, `svc/user/user-import-excel.service.ts`, `svc/principal/principal-base.service.ts`, `svc/app-setting/app-setting-base.service.ts` |
| Ký số, xuất/nhập Excel, tiện ích | ~15 | Ký số, export dữ liệu, Excel template, biểu thức, kiểm tra method, stream buffer, webhook, server mappings, group-job-level, guide-manual, cross-service, crypto, mongo bulk | `svc/digi-sign/*`, `svc/export-data/*`, `svc/excel-template/*`, `utils/{expr-utils,expr-file,excel-template-utils,check-method,stream-to-buffer}.ts`, `svc/webhook/*`, `svc/server-mappings/*`, `svc/group-job-level/*`, `svc/guide-manual/*`, `svc/cross-service.ts`, `svc/crypto/*`, `svc/mongo-bulk-service-base.ts`, `svc/elastic-search*/*`, `svc/email-notification-log/*`, `svc/activity-queue-log/*`, `svc/types/index.ts` |
| Request scope & môi trường chia sẻ | 7 | Thay `nj-request-scope` bằng module riêng; interface chung; cài đặt đã chuẩn bị; patch OIDC Cosmos DB cho Mongo | `shared/request-scope/*`, `shared/interfaces/index.ts`, `shared/prepared-settings/index.ts`, `shared/utils/cosmos-oidc-patch.ts` |
| Bảo mật request | 1 | Middleware chặn toán tử Mongo nguy hiểm (`$where`, `$function`, `$expr`, ...) và khoá `__proto__` theo biến `MONGO_OPERATOR_BLACKLIST` | `core/middlewares/mongo-operator-blacklist.middleware.ts`, `core/middlewares/index.ts` |
| Module Nest dùng chung `03.modules` | 20 | Module đóng gói Redis, Cache, MinIO, Azure Blob, Azure File, Service Bus, WebSocket cho app khách import | `modules/redis/redis.module.ts`, `modules/cache/*`, `modules/minio/*`, `modules/index.ts` |
| Build/cấu hình repo lib | 7 | Đóng gói thư viện: `build.js`, `webpack.config.js`, `project.json`, `tsconfig*.json`, `src/index.ts`, `CLAUDE.md` | `CLAUDE.md` (hướng dẫn kiến trúc lib), `build.js` |
| Tiện ích khác | vài file | `check-method`, `core/utils` (attachment-permission.util), `core/subscribers/{app-setting,role}.subscriber.ts` (xoá cache khi đổi cài đặt/vai trò) | `core/subscribers/role.subscriber.ts` |

Lưu ý quan trọng khi merge nhóm này:
- `03.modules/*` và các service trên phụ thuộc biến môi trường (`REDIS_URL`, Azure, MinIO, Kafka, RabbitMQ). `AuthGuard` đã dùng `@Optional() RedisService` nên chạy được khi thiếu Redis, nhưng các service khác phải được đăng ký có điều kiện ở `CoreModule` (file `core/module.ts` nằm ngoài danh sách này, chưa đọc). Nếu bật mà thiếu biến, app có thể lỗi khi khởi động.
- Backend monorepo v35 và v4 dùng cách import khác nhau (alias vs npm package); cần quyết định mô hình repo trước khi chuyển các file này vào.
- Bảng nhóm trên đếm theo thư mục có sai số nhỏ (số file xấp xỉ); toàn bộ 202 đường dẫn đều nằm trong `slices/backend-core-lib.csv` và đã được phân nhóm theo thư mục.

### Khác biệt không đáng kể

Chỉ khác import/đường dẫn alias/kiểu trả về/format/eslint:
- `.eslintrc.json` (đường dẫn `project` của core-service).
- `core/passport/permissions-guard.ts`, `core/pipes/id-validation-pipe.ts`, `core/filters/exceptions.filter.ts`, `core/middlewares/log.middleware.ts`, `core/seeds/db.seed.ts`, `core/seeds/seed.ts`, `core/seeds/sp.seed.ts`, `core/subscribers/entity.subscriber.ts`.
- `svc/user/user-not-ad.service.ts`, `svc/user/user.dal.ts`, `svc/user-permission/user-permission.service.ts`, `svc/related-item-setting/related-item-setting.service.ts`, `svc/notification-limits/notification-limits.service.ts`, `svc/job-title/job-title.service.ts`, `svc/digi-sign-queue/digi-sign-queue.service.ts`, `svc/audit/audit.service.ts`, `svc/sp-cert/share-point-cert.service.ts`, `svc/sp-permission/sp-permission.service.ts`, `utils/fix-entity-response.ts`.
- Các `index.ts` chỉ thêm/đổi export: `core/passport/index.ts`, `core/decorators/index.ts`, `core/interceptors/index.ts`, `core/subscribers/index.ts` (có thêm 2 subscriber), `core/index.ts`, `shared/index.ts`, `shared/utils/index.ts`, `shared/exceptions/index.ts`, `svc/index.ts` (gốc `src/index.ts`), `svc/utils/index.ts`, `svc/user/index.ts`, `svc/group/index.ts`, `svc/department/index.ts`, `svc/attachment/index.ts`, `svc/principal/index.ts`, `svc/app-setting/index.ts`.
- `core-service/README.md` (chỉ thêm tài liệu), `shared/utils/crypt.ts` (đổi thành `export`, lưu ý bảo mật nhẹ như đã nêu).

Chưa phân tích sâu từng dòng (chỉ so tên hàm + tập dòng bị mất + đọc đại diện): `svc/department/department.service.ts`, `svc/group/group.service.ts`, `svc/user/user.service.ts` (nội dung nhập Excel, sync SharePoint), `svc/activity-log`, `svc/user-favourite`, `svc/workflow-email`, `svc/i18n`, `svc/reference-data`, `svc/roles`. Lý do: diff lớn do tách file nên không có cách đối chiếu 1-1 bằng grep.


---

## frontend-rfa

> Phạm vi: v35 = `ngo-frontend/01.libs/01.rfa` + `02.apps/01.main` (branch deploy/doji); v4 = `v4/frontend-rfa` (branch v2.0.16). CSV có 666 dòng: 273 diff, 53 moved-name, 1 moved-path, 70 only-v35, 269 only-v4.
> Cách làm: diff gốc bị thổi phồng bởi format (v4 dùng prettier: nháy đơn, tự xuống dòng, bỏ ngoặc; v35 nháy đôi, CRLF) nên số "dòng lệch" trong CSV KHÔNG phản ánh thay đổi thật. Tôi so lại ở mức token (bỏ comment, import, nháy, dấu phẩy/chấm phẩy) và trích khác biệt về: service/API gọi, AppSettingCode/PermissionType/RfaStatus, URL, hook, component, chuỗi hiển thị. Đã đọc code thật cho các điểm rủi ro cao; các file còn lại ghi theo kết quả trích tự động (đánh dấu "chưa đọc sâu").
> Không tìm thấy chuỗi "doji" trong toàn bộ frontend rfa của cả hai bên, nên KHÔNG thể chỉ ra khối code "riêng Doji" từ tên. Logic riêng khách ở FE chủ yếu nằm sau AppSettingCode (cấu hình DB) hoặc theo tên bước/loại phiếu, nên cần đối chiếu dữ liệu app-setting của Doji (chưa kiểm tra được trong phạm vi này).

### Tóm tắt
- v4 là bản làm lại lớn: giao diện thiết lập (settings) viết lại hoàn toàn, thêm nhiều tính năng (ký số VNPAY, bút phê, VPP/văn phòng phẩm, nghỉ phép, báo cáo IT ticket/KPI/công tác, listing/todo/search "ForPM", bàn giao nâng cao, SLA rule, step-jump rule, rule-based approver...). v35 là bản UI cũ nên gần như mọi file "diff" là v4 nhiều hơn v35; thứ v35 có mà v4 thiếu rất ít (liệt kê ở mục "Chỉ có ở v35").
- Kiến trúc đổi: v4 `frontend-rfa` chỉ còn module RFA; các màn Org chart / Groups / Users đã chuyển sang repo `frontend-admin` (`RFA.tsx` v4 không còn route cho 3 màn này, chỉ còn Roles). Code cũ của 3 màn vẫn nằm trong `frontend-rfa` nhưng không được route/import tới (chưa chắc là dead code hoàn toàn - chỉ xác nhận bằng grep import). Các lib AM/DMS/home/tvtl và `AppOfficeAddin` (Outlook add-in) của v35 không có trong v4 frontend-rfa.
- Cấu hình/triển khai đổi: v4 gọi API RFA qua `config.BACKEND_API_RFA` (biến `VITE_BACKEND_API_RFA` bắt buộc, kèm `VITE_BACKEND_API_CORE/DMS/AM/...`), v35 chỉ có một `BACKEND_API`. Merge mà không cập nhật env/Caddy sẽ vỡ toàn bộ gọi API RFA.
- Hợp đồng API đổi: endpoint `recall-workflow` đổi thành `revoke-workflow`; payload của `request-to-change`, `apply-change`, `skip`, `approve`, `return`, `restart`, `request-to-support`, `submit-support` thay đổi (thêm/bớt field); ~17 file v4 chuyển từ `paginate` sang `findAll` (endpoint `findAll` có trong core v4, chưa kiểm tra backend v35); ~25 file v35 còn dùng `paginate` cho cùng chỗ đó.
- Xuất Excel/báo cáo chuyển từ client (SheetJS) sang server (`exportDataService.add`, `reportService.export*`) - cần backend v4.
- Vòng đời dữ liệu thiết lập đổi: v35 dùng trạng thái xuất bản (Draft/Published/Archived, `update`), v4 dùng Hoạt động/Dừng hoạt động/Xóa vĩnh viễn (endpoint `active-*`, `deactive-*`, `delete-*`, `get-data`, `check-can-delete-*`) cho request-type, category, workflow-setting, e-form, document-template, group, user, department.
- Phân quyền/workflow đổi: nút Thu hồi (v35, bật bằng app-setting `RFA_SHOW_RECALL_BUTTON`) thành Phê duyệt lại/Revoke (v4, bật theo cấu hình từng bước `runningRevokeCurrentTaskMode` + điều kiện mới); thêm `PermissionType.AdminRFA`, `AccessAdminPage`, `CanAccessHandOver`, `ManageOnLeave`, các quyền xem báo cáo mới; `WorkflowStepConfig` tăng gấp đôi (END_PROCESS, RETURN_REQUESTER, stop/resume approval, SLA pause, webhook/rabbitmq/service-bus, rule-based approver).
- Ghép nhầm tên (moved-name) cần bỏ: `BriefAndTabs` (v35 lấy từ lib `03.am`), `GeneralTab` (v35 lấy từ `03.am` plan-task-template), `workflow/index.ts` (v35 lấy từ backend amv-api). Cặp đúng được nêu ở mục chi tiết. Ngoài ra 47 file "only-v35"/"only-v4" thực ra là cùng một file bị đổi tên/thêm tiền tố số, chưa được CSV ghép.
- Các file "OldVer"/"OldVersion" của v35 (~8.8k dòng) không được import ở đâu trong v35 (đã grep) và v4 đã bỏ: xoá được, không mất tính năng.


### Rủi ro cao cần xử lý trước
| file | vấn đề | đề xuất |
|---|---|---|
| `commons/services/rfa-servicebase.ts`, `02.apps/01.main/src/app/mount.tsx`, `vite.config.ts` (v4) | v4 đặt `baseUrl: config.BACKEND_API_RFA` cho mọi service RFA và `ServiceBase.setConfig(config.BACKEND_API_RFA…)`; v35 chỉ có `config.BACKEND_API`. `VITE_BACKEND_API_RFA` và `VITE_BACKEND_API_CORE` là `required` trong Joi của v4. | Chốt theo v4 nếu backend đã tách RFA/core; phải bổ sung env + proxy/Caddy cho Doji trước khi lên. Nếu Doji vẫn chạy 1 backend gộp thì đặt `VITE_BACKEND_API_RFA` = URL cũ. |
| `commons/services/workflow-actions/workflow-actions-service.ts` | Endpoint `recall-workflow` (v35) -> `revoke-workflow` (v4). Payload: `request-to-change` bỏ `requestTaskAttachments`, thêm `requestToChangeDuedate`; `apply-change` và `skip` bỏ `shareOutside`; `approve` thêm `approvers, createDms, stepApproved`; `return` thêm `stepReturn`; `restart` thêm `listUuidStepJump, restartWfReqAutoCancel`; `request-to-support`/`submit-support` bỏ `requestTaskAttachments`, thêm `requestId`. | Backend phải khớp v4 (backend-rfa). Mất tính năng v35: đính kèm file khi yêu cầu bổ sung/hỗ trợ và chia sẻ ngoài hệ thống trong apply-change/skip - xác nhận Doji có dùng không (chưa chắc, cần hỏi nghiệp vụ). |
| `rfa-action-bar/ActionBar.tsx` (v4 `04.rfa-action-bar/`), `98.other-modals/RFARevokeModal.tsx`, mobile `03.ButtonAction.tsx` | v35: nút Thu hồi hiển thị khi app-setting `RFA_SHOW_RECALL_BUTTON` bật và phiếu không `isMigrated`. v4: bỏ setting này, hiện khi `runningRevokeCurrentTaskMode` của bước + điều kiện "chỉ hiện nếu bước kế chưa có task hoàn thành". Mobile v35 còn dùng `recallWorkflow` + `DigitalSignModal`; v4 mobile không còn chúng (chưa xác minh v4 mobile có nút revoke khác không). | Nếu Doji đang bật `RFA_SHOW_RECALL_BUTTON`: phải bật `runningRevokeCurrentTaskMode` trong cấu hình workflow từng bước, nếu không nút biến mất. Kiểm tra lại mobile. |
| `RFA.tsx`, `pages/00.layouts/Sidebar.tsx`, `commons/misc/const.ts` | Route + quyền: v4 bỏ route Org chart/Groups/Users (chuyển qua frontend-admin, vào bằng `AccessAdminPage`/`isSystemAdmin`); `ManageHandOver` -> `ManageHandOver || CanAccessHandOver`; thêm `ManageOnLeave`, `ManageDataRoom`, quyền xem báo cáo IT/KPI/công tác/xác nhận công, `RFAViewListRest*`, `ViewRFALinked`, `AdminRFA`. v35-only: `TMSAuthorizationAddAssignment` (quyền của AM). | Đồng bộ role của Doji: role đang có `ManageUser/ManageGroup/ManageOrganizationStructure` sẽ không còn thấy menu trong RFA; cần cấp quyền vào trang admin. Cần deploy `frontend-admin` đi kèm. |
| `commons/services/request/request-service.ts` | Xuất e-form theo mẫu: v35 đọc app-setting `EXPORT_EFORM_MERGE_FIELD_CONFIG` (theo `templateId` + `stepName`, lấy step lớn nhất) để merge field; v4 bỏ hẳn, thay bằng `EXPORT_E_FORM_FOLLOW_UUID` + `FILTER_STEP_UUID_EXPORT_EFORM` (khóa `completedBy_step_<uuid>`, `sign_step_<uuid>`). Đây là logic riêng khách dạng cấu hình. | Mẫu Word/PDF của Doji dùng placeholder theo tên bước sẽ không merge được. Cần giữ lại nhánh `EXPORT_EFORM_MERGE_FIELD_CONFIG` trong v4 (đưa vào sau cờ) hoặc chuyển cấu hình sang UUID. |
| ~17 file dùng `findAll` (v4) thay `paginate` (v35), ví dụ `00.RFADetail.tsx`, `WorkflowActionModal.tsx`, `RFAComment.tsx`, `RFANewComment.tsx`, `QuickFilter.tsx`, `01.WorkflowConfig.tsx` | `findAll` là endpoint POST `findAll` trong `crud-servicebase.ts` của frontend-core v4; core v35 không có `findAll` (grep không thấy). Backend v35 chưa kiểm tra. | Chỉ chạy được với backend v4. Merge FE v4 thì backend cũng phải v4. |
| Nhóm Settings (`06.setting/*`: request-type, request-category, workflow, e-form, document-template, business-rules, workshift, app-settings, bilingual, handover, reference-data, roles) | Viết lại toàn bộ: danh sách + chi tiết, vòng đời Hoạt động/Dừng/Xóa vĩnh viễn, `AddDataButton`, `ConfirmModal`, `RFAFullModal`. Endpoint mới: `active-*/deactive-*/delete-*/get-data/check-can-delete-*`. Trạng thái xuất bản (`PublishingStatus.PUBLISHED/ARCHIVED`) của v35 không còn ở danh sách. | Chốt theo v4 (UI + API đồng bộ). Cần migration dữ liệu trạng thái Draft/Published/Archived -> active/inactive phía backend. |
| `commons/services/workflow-permission/**` (WorkflowStepConfig, PermissionNames, PermissionNameMap, ConditionType, ConditionFactory, IJsonWorkflowConfig) và `08.workflow-config/*` | JSON cấu hình workflow thêm field/enum mới: `predefined|rule-based`, `END_PROCESS`, `RETURN_REQUESTER`, `stopApprovalProcess/resumeApprovalProcess`, SLA (`exclusionOfInformationProvisionTime`...), `configStepWhenReSubmit`, `runningCopyStep`, `runningRevokeCurrentTaskMode`, điều kiện `block-cancel-in-step`. | Dữ liệu cũ của Doji nên đọc được (chỉ thêm field) nhưng chưa kiểm tra giá trị mặc định khi thiếu field. Nên test một workflow thật của Doji trên v4. Quyền trong workflow vì thế thay đổi nghiệp vụ: nên review kỹ. |
| `pages/01.rfa/02.rfa-listing/04.ExportExcelButton.tsx`, `02.todo/01.RFATodoList.tsx`, `07.search/01.SearchList.tsx`, `03.report/*` | v35 xuất client bằng SheetJS và `workflowTasksService.exportExcelTodo/ExportExcelTaskActive` (giới hạn `LIMIT_MONTH_EXPORT_TODO`); v4 gọi `exportDataService.add` (job xuất server, giới hạn `LIMIT_COUNT_EXPORT_EXCEL`) và `reportService.export*`. | Chốt theo v4 nhưng cần backend job xuất + hạ tầng file. Setting `ACTIVE_CHECKBOX_TODO` không còn xuất hiện ở bất kỳ đâu trong v4 (đã grep); `LIMIT_MONTH_EXPORT_TODO` vẫn còn ở file khác. |
| `pages/00.layouts/Header.tsx` | v35 có Hướng dẫn sử dụng upload tài liệu/video (`userService.getDocsManual/removeDocsManual`, `GuideModal`, `FilePreview`); v4 thay bằng `DocManual.tsx` (chưa đọc sâu) và thêm Exchange/ExportData. | Xác nhận tài liệu hướng dẫn Doji đã upload có chuyển được sang cơ chế mới không (chưa chắc). |


### Chi tiết theo chức năng/thư mục
Ký hiệu loại: NV = logic nghiệp vụ, TN = tính năng mới ở v4, RF = refactor/đổi tên, BUG = sửa lỗi (chỉ ghi khi thấy rõ), UI = giao diện, CFG = cấu hình. Đề xuất mặc định: giữ v4 (v4 là tập cha của v35) trừ khi ghi khác. "Chưa đọc sâu" = chỉ dựa trên trích khác biệt tự động.

#### 1. Chi tiết phiếu RFA (`01.rfa/01.rfa-detail-new` v35 <-> `01.rfa/01.rfa-detail` v4)
Đổi tên thư mục + thêm tiền tố số: `rfa-detail-parts/X.tsx` -> `03.rfa-detail-parts/NN.X.tsx`, `05.modals/*` -> `98.other-modals/*`, `rfa-action-bar` -> `04.rfa-action-bar`, `rfa-tabs-history` -> `07.rfa-history-tab`, `rfa-icons` -> `99.rfa-icons`, `digital-sign` -> `08.digital-sign`, `rfa-related-items` -> `06.rfa-related-items`, `rfa-card-custom` -> `97.rfa-card-custom`. Các file moved-name trong nhóm này ghép đúng (đã đối chiếu thư mục).
| file | loại | v35 vs v4 | đề xuất | rủi ro |
|---|---|---|---|---|
| `00.RFADetail.tsx` | NV+TN | v4 dài 5614 dòng (v35 3999). v35 tự gọi `workflowService.breakPermissionAfterStartWorkflow/sendEmailAfterStartWorkflow` ngay trong RFADetail; v4 chuyển 2 lời gọi này sang `ActionBar`/mobile. v4 thêm: `resolveApproversOfMatchedRules` (chọn người duyệt theo rule), `updateUsersViewedRequest`, `commentService.getCount`, `driverService.checkExistsDriver` (báo "Lái xe [name] đã trùng lịch"), `VPPOrderCard`, `PreviewExportModal`, setting `ALLOW_EMPTY_APPROVER_FROM_STEP2`, `ARRAY_REQUEST_TYPE_SAVE_WITH_SUBMIT`, `WARN_UNSAVED_WORKFLOW_CHANGES`, `FALL_BACK_CLOSE_DETAIL_URL_MEETING_ROOM`, `PermissionType.AdminRFA`, backend `BackendSharepointBE/FE`. Validate form: v35 có thông báo từng trường ("Trường chủ đề bắt buộc!", "Trường nội dung bắt buộc!", "Vui lòng tải lên tài liệu bút phê!"...) - v4 gom thành "Bắt buộc nhập" + "Danh sách các trường bị lỗi nhập liệu". Nhánh `PublishingStatus.CLOSED` chỉ có ở v35. | Giữ v4; kiểm tra lại thông báo validate Doji có yêu cầu text cũ không | Cao |
| `04.rfa-action-bar/ActionBar.tsx` (v35 3321 dòng, v4 3888; CSV ghi only-v35/only-v4) | NV+TN | Thu hồi -> Revoke (xem bảng rủi ro). v35 dùng `DigitalSignModal`, `RFARecallModal`; v4 dùng `UpdatePositionDigitalSignModal`, `EmbeddedSignBtn`, `CloneModal` (nhân bản sang site khác, "người dùng 2 site liên thông không trùng khớp"), `UploadFileToDataroom` (`CONFIG_UPLOAD_FILE_TO_DTR`), `MessageLoading`, "Sao chép URL", "Copy to RFA/RFC", "Nhận/Trả hồ sơ", `CONFIG_CREATE_ASSIGNMENT_WITH_PERMISSION`, `URL_DETAIL_RFA_OTHER`, `RfaStatus.Rejected`. v35 setting `RFA_SHOW_RECALL_BUTTON` bị bỏ. | Giữ v4; xử lý cấu hình revoke | Cao |
| `RFADetailButtons.tsx` | UI/TN | v4 thêm id test cho từng nút (`btn-approval`, `btn-clone-rfa`...) và `EmbeddedSignBtnProps`; chưa đọc sâu logic hiển thị | giữ v4 | TB |
| `03.rfa-detail-parts/01.BriefAndTabs.tsx` (cặp đúng của v35 `rfa-detail-parts/BriefAndTabs.tsx`; CSV ghép nhầm với `03.am`) | NV+UI | v4 thêm chọn độ ưu tiên (Thường/Cao), tab Trao đổi (Exchange), `departmentService.getById`, `requestCategories`, class `full-width-*`, và các app-setting ẩn tab/hoạt động (`DISABLE_ATTACHMENT_TAB`, `LIST_REQUEST_TYPE_DISABLE_ACTIVITY`, `SHOW_TOTAL_WORKFLOW_ROUND`...) - các setting này thuộc bản 03.am hay rfa chưa rõ vì file CSV ghép nhầm; chưa đọc sâu bản rfa | giữ v4 | TB |
| `02.TitleAndTopbar.tsx`, `03.ModalTitle.tsx` | NV | v4 thêm trạng thái lỗi nhập liệu khoanh đỏ ("Có lỗi tại ... ô nhập liệu"), tooltip, `OBJECT_MESSAGE_WARNINIG_ACCOUNTANT`, `HIDDEN_DETAIL_ERROR_MESSAGE`, nhiều TaskStatus (REQUEST_TO_SUPERVISOR/SUPPORT/UPDATE/CANCEL) | giữ v4 | TB |
| `05.FormGenerators.tsx`, `06.MainDocCard.tsx`, `07.AttachmentCard.tsx`, `08.DigitalSigningCard.tsx` | TN | v4: tính ngày phép còn lại (`onLeaveService.getRemainingDays`, `GET_REMAININGDAYS_USER`), ca làm việc eform (`ENABLE_GET_WORKSHIFT_EFORM`), mẫu tài liệu (`DocumentTemplateModal`, `exportRqFollowDocumentTemplate`, `ENABLE_EXPORT_WITH_FOOTER`, `RFA_ENABLE_PRINT_PDF`), `RFA_DOWN_LOAD_PDF_FILE_STATUS`; thay `PreviewDocument` bằng `fileService.downloadFile` ở card ký số | giữ v4 | TB |
| `98.other-modals/SharedModal.tsx` | NV | v35 sao chép URL dùng `RFA_LINK_DETAIL_TEMPLATE`, `principalService.populateKeys`; v4 chia sẻ tới related items (`requestService.shareToRelatedItems`, endpoint `/share-to-related-items`), thu hồi chia sẻ (`TASK_REMOVE_SHARE`) | giữ v4 | TB |
| `98.other-modals/UploadDataroom.tsx`, `SyncDRModal`, `StampModal`, `ExternalShareModal`, `PreviewExportModal`, `SelectLayoutExportModal` | NV/TN | v4 `PreviewExportModal` 66->167 dòng (phân trang, `workflowTasksService.getById`); `SelectLayoutExportModal` thêm bảng ánh xạ field e-form (`sourceField/targetField`); `StampModal` gọi `breakPermissionAfterActionWorkflow`; `UploadDataroom`, `SyncDR*` chủ yếu format | giữ v4 | TB |
| `00.RFADetailOldVersion.tsx`, `RFARecallModal.tsx`, `DigitalSignModal.tsx`, `Comment.tsx` | - | chỉ có ở v35; xem mục "Chỉ có ở v35" | | |
| `rfa-icons.tsx` (2467 -> ~2400 dòng nhưng 234k -> 456k ký tự), `svg-icons.tsx` (390k -> 696k ký tự) | UI | v4 thêm rất nhiều icon/gradient, chuyển sang SVG nhiều dòng; không đổi logic | giữ v4 | Thấp |

#### 2. Hộp thoại thao tác workflow (`commons/components/WorkflowAction/WorkflowActionModal.tsx`)
v35 127k ký tự vs v4 168k. v4 thêm: chọn lại người duyệt (`handleCheckNextStepNeedRepickApprover`), hội đồng biểu quyết (`getVotingBoardMember`), `breakPermissionAfterAddTask`, bước trả về/kết thúc quy trình (`END_PROCESS`), Cc trong/ngoài hệ thống, chuyển người trình, `requestService.populateGetByIdKeys/fieldsGetByIdKeys`, setting `ALLOW_EMPTY_APPROVER_FROM_STEP2`, `AUTO_APPROVE_WHEN_APPROVER_IS_REQUESTER_DESCRIPTION`, `DISABLE_STEP_CONFIG_RETURN_FOR_ADMIN`, `UUIDS_STEPS`, `HIDE_ATTACHMENT_REQUEST_TYPE_CODES_WHEN_CANCEL`, `PermissionType.AdminRFA`. v35-only: `requestService.shareOutside` (chia sẻ ngoài hệ thống ngay trong modal) và populate path riêng (`referrers`, `viewers`, `stampingBy`...). Loại: NV+TN. Đề xuất giữ v4; **Cao** vì đổi payload (xem bảng rủi ro) và quyền Admin RFA được bypass cấu hình bước.

#### 3. Danh sách / Todo / Tìm kiếm (`02.rfa-listing`, `02.todo`, `07.search`, `quick-filter`)
| file | loại | v35 vs v4 | đề xuất | rủi ro |
|---|---|---|---|---|
| `01.RFAList.tsx` | NV+TN | v4 thêm cột tiến độ trong/quá hạn, tình trạng thanh toán (`requestService.changePaymentStatus`), `ShareLogCell`, `AddDataButton`, các loại phiếu nghỉ/công tác/OT (`ON_LEAVE_REQUEST_TYPE`, `OT_REQUEST_TYPE`, `FINISH_WORK_REQUEST_TYPE`, `GO_ON_BUSINESS_REQUEST_TYPE`, `RECEPTION_REQUEST_TYPE`), tạo đơn đặt hàng (VPP), "Chưa tạo đơn đặt hàng", `quickFilterConfigs` | giữ v4 | TB |
| `01.RFATodoList.tsx` | NV | v35: checkbox bật bằng `ACTIVE_CHECKBOX_TODO`, xuất bằng `exportExcelTodo`/`ExportExcelTaskActive` + `LIMIT_MONTH_EXPORT_TODO`, `DataGrid`; v4: phê duyệt hàng loạt (`ENABLE_TODO_APPROVE_MULTIPLE`, `SHOW_TABLE_CHECKBOX_FOR_PATHS`), `DefTable`, `ExportExcelButton`, sao chép đường dẫn | giữ v4; mất 2 setting cũ | TB |
| `QuickFilter.tsx` (v35 4.9k ký tự -> v4 18.5k) | TN | v4 dùng bộ lọc tuỳ biến (`CustomFilter`, `quickFilterConfigs` từ cấu hình), 5 setting `LIST_PAGE_HIDDEN_*` ẩn từng ô lọc | giữ v4 | TB |
| `04.ExportExcelButton.tsx`, `03.ExportByType.tsx` | NV | xem bảng rủi ro (xuất server); `ExportByType` v4 thêm `SHOW_COLUMN_ON_LEAVE`, `FINISH_WORK_REQUEST_TYPE` | giữ v4 | Cao |
| `01.SearchList.tsx`, `02.SearchListFilterForm.tsx` | NV | v4 thêm xuất Excel server, `QuickFilter`, `LIMIT_COUNT_EXPORT_EXCEL`, "Click để sao chép Số, Ký hiệu"; v4 còn `18.search-for-pm/*` riêng cho PM | giữ v4 | TB |
| `02.RFAListFilterForm.tsx`, `02.RFATodoFilterForm.tsx`, `05.RFATodoActiveList.tsx`, `03.RFATodoApproveModal.tsx` | RF | chủ yếu format; `05.RFATodoActiveList` lệch 554 token (chưa đọc sâu) | giữ v4 | Thấp-TB |
| `02.rfa-listing-for-pm/*`, `02.todoForPm/*` (only-v4) | TN | bộ listing/todo cho PM (~3,000 dòng) | cần chủ động quyết định có đưa vào build Doji không | TB |

#### 4. Báo cáo (`03.report/*`, `ReportWrapper.tsx`)
- `ReportWrapper.tsx` (NV): v4 thêm menu "IT Ticket", "Tổng hợp điều động công tác", "Đánh giá Hoàn thành CV, KPI tháng", "Tình trạng xác nhận công" kèm quyền `ViewAllBusinessTripReport`, `ViewAllKPIEvaluationReport`, `ViewAllWorkConfirmationReport`, `ViewITTicketReport`, `ViewAllITTicketReport`. v35 không có -> Doji chưa có các báo cáo này; thêm quyền mới vào role nếu cần.
- `SLASummaryReport`, `01.SLAViolatedList`, `ArisingTypeReport`, `RFAAraisingReport`, `01.FaControlSheet`: v4 chuyển xuất Excel sang server (`reportService.exportSLASummaryReport/exportSLAViolatedReport/exportRequestTypeReport/exportArisingReport/exportFaControlSheet`), v35 xuất client SheetJS. `report-service.ts` v4: 7.3k -> 19k ký tự, thêm endpoint `*/export`, `*-report/sync`, `sync-status`, `data-*-report`.
- Thư mục đổi tên (moved-name, ghép đúng): `04.request-status-report` -> `04.request-status`, `07.task-status-report` -> `07.task-status`, `08.stamp-report` -> `08.stamp`, `12.category-report` -> `12.category`, `13.fa-control-sheet` -> `13.rfa-control`, `14.rfa-time-report` -> `14.rfa-time`. Nội dung chủ yếu format/i18n (dưới 330 token mỗi file, chưa đọc sâu).
- `00.common/00.Resource.tsx`: chỉ SVG bị format lại (không đáng kể). `00.common/ArisingChart|RequestTypeChart|SummaryChart` đổi thành `01.|02.|03.` (không đổi nội dung, độ dài ký tự bằng nhau).
- only-v4: `08.work-day-approval`, `09.kpi-evaluation`, `10.business-trip`, `15.it-ticket` (báo cáo mới).

#### 5. Thiết lập (`06.setting/*`) - đã viết lại
| thư mục/file | v35 vs v4 | rủi ro |
|---|---|---|
| `01.org-chart/*`, `04.groups/*`, `05.users/*` | v4: trang này đã chuyển sang `frontend-admin` (có bản ở `frontend-admin/01.libs/07.admin/src/pages/public/06.setting/`); bản trong frontend-rfa không còn route. Endpoint v35 `departmentService.softDeleteDepartment/getDataOrgExportExcel/searchDepartmentInChart/getAllHigherCode...` đổi sang `deleteDepartment/deactiveDepartment/checkCanDeleteDepartment/getDepartmentExportExcel/searchDepartmentInNewChart`; v35-only (đã grep, không còn ở đâu trong v4): setting `DISABLE_UPDATE_HOD_ORCHART`, `IS_SHOW_IMPORT_EXCEL`, `userService.batchUpdateOrdering`, `digiSignAccountService.removeSignature` (v4 dùng `updateDigiSignatures`, `digiSignAccountImageService`) | Cao |
| `06.roles/*` | v4 `NewRoleList/NewRoleDetail`, lịch sử phân quyền, danh sách quyền cơ bản, import Excel (`ImportExcelRoleModal`); v4 thêm quyền xem dữ liệu theo đơn vị ("Đơn vị được xem dữ liệu") và 4 quyền báo cáo mới | TB |
| `12.request-type/*` | `01.RequestTypeDetail.tsx` (v35) -> `06.RequestTypeDetail/01.RequestTypeDetail.tsx` (+ tách tab `02.GeneralTab`, `03.FormDocumentTab`, `04.PermissionTab`, `05.WorkflowTab`, `07.IntergarionTab`; CSV ghép `GeneralTab` nhầm với lib AM). v35 có "Giới hạn ký tự tiêu đề", "Cho phép yêu cầu hủy tờ trình?", "Bỏ qua người phê duyệt", "Cài đặt tự động hủy phiếu" ngay trong file; v4 thêm `checkExistExportTemplateName`, ExportDataSettingsModal, SettingDocumentFieldMerge, hướng trang `portrait/landscape`, `disableWith*`, `userGroupNeedShareWithRequester`, `groupAdmin` (đổi cấu trúc dữ liệu request-type) | Cao (đổi schema request-type) |
| `02.workflow/*`, `08.workflow-config/*` | v4 thêm Api tích hợp khi trình/hủy (`apiStarts`, `apiCancels`, `customStatus`), SLA rule, step-jump rule, ECM settings (`ENABLE_ECM_SETTINGS`), ký số nội bộ/VNPAY (`ENABLE_INTERNAL_ACCOUNT`, `ENABLE_VNPAY_ACCOUNT`, `ENABLE_MANAGE_DIGITAL`), rule chọn người duyệt (`ApproverRuleDetail`, `ConditionCard`, `condition-func`), "Copy người duyệt của bước", "Quản lý bút phê". `ConfigEformActionModal` vẫn có ở v4; cờ `ENABLE_CONFIG_EFORM_MODAL_ACTION_RFA` không còn dùng ở file này (vẫn xuất hiện chỗ khác trong v4) | Cao |
| `07.document-template`, `08.business-rules`, `10.workshift`, `11.workflow-email`, `13.request-category`, `14.e-form`, `16.app-settings`, `17.handover`, `18.bilingual`, `20.reference-data` | v4: danh sách dùng `useSidebar/useHeader`, lọc theo từ khóa, vòng đời active/deactive/delete; `AppSettingsDetail` thêm kiểu dữ liệu STRING/NUMBER/BOOLEAN/JSON; `BilingualImportExcelModal` thêm so sánh dữ liệu trước khi import (`compareDataImport`); `HandoverList` thêm tạo/chi tiết bàn giao (6 tab/modals mới); `EformDetail` thêm Preview card/code; `FieldDetail` thêm làm tròn, chặn ngày trước/sau, lọc phòng ban | TB |
| `22.on-leave/*`, `03.Organization/*`, `15.data-rooms/*` | `22.on-leave` chỉ có ở v4 (quản lý nghỉ phép); `03.Organization` và `15.data-rooms` chỉ khác format/nhỏ (dưới 70 token) | Thấp |

#### 6. Workflow stage/config (`09.workflow-stage`, `08.workflow-config`)
`99.WorkflowStage.tsx` (60.9k -> 90.5k ký tự): v4 thêm nhân bản bước (`workflowService.copyStep`, "Thêm bước phía trên/dưới"), ghi log tải tài liệu (`RFAActivityType.DownloadAttachmentWorkflow`), `NUMBER_OF_STEPS_TAKEN`, `UniversalField`, "Chưa có người xử lý". `01.WorkflowStageDetailTask.tsx` thêm trạng thái `RequestToUpdate`, hạn xử lý (giờ). `02.WorkflowDetail.tsx` (moved): v4 thêm "Mở rộng toàn bộ các bước", `PermissionType.AdminRFA`, `rule-based` trong hiển thị người duyệt; bỏ `TreeSelect` thể loại. Giữ v4; rủi ro TB-Cao do đụng workflow hiển thị.

#### 7. Layout, thông báo, ký số, phụ trợ
- `App.tsx` (v4 thêm `IS_BLOCK_MOBILE`), `RFA.tsx` (route xem bảng rủi ro; v4 còn thêm route cho on-leave, IT ticket, ForPM, VPP, data room).
- `00.layouts/Sidebar.tsx`: v4 lấy menu từ DB (`sidebarConfigService.paginate`), thêm `ENABLE_RFA_SEARCH`, `ENABLE_REALTIME_LIST_RELOAD`, `LEFT_NAV_MENU_ITEM_SELECTED_COLOR`, "Thông tin/Thống kê nghỉ phép", "Thống kê tổng quan". `ClientLogo.tsx`: v4 chỉ hiện link admin nếu `isSystemAdmin` hoặc `AccessAdminPage` (đổi quyền hiển thị).
- `05.dashboard/Dashboard.tsx`: v35 `OLD_DASHBOARD_RFA` (1 file 20.9k ký tự, Box) vs v4 `DASHBOARD_RFA_VERSION` + `DashboardContent` + các file con mới, `HIDE_DASHBOARD_UPCOMING_BOX`. Doji đang bật `OLD_DASHBOARD_RFA` sẽ đổi giao diện -> cần đặt `DASHBOARD_RFA_VERSION`.
- `12.signature/*`: v35 `digiSignAccountService.removeSignature` (không còn trong v4), `HISTORY_SIGN_REGISTRATION_FORM` (chỉ tính ở file này); v4 `digiSignAccountImageService.updateSignAccountImage`, `userService.updateDigiSignatures`, upload qua `fileService.upload` thư mục `/data`, `signature-save.ts`. Ký số VNPAY chỉ ở v4 (`request-sign-vnpay-service`, `09.LoadingSignVnpay`, `UpdatePositionDocumentSign` 1477 dòng, `DigiSignVnpayCard`).
- `04.workflow-delegation/*`: v35 tách `WorkflowDelegation(Detail)` không tiền tố; v4 đổi tên `01.|02.|03.`; v4 thêm xuất Excel "xlsx-with-styles" và xử lý "Break permission timeout error"; v35 populate `requestCategoryService/requestTypeService.populateKeys` (v4 dùng `category`). Chưa đọc sâu.
- `commons/components/car-booking/*`, `14.carbooking/*`, `15.meeting-room/*`: v4 đổi ảnh xe từ URL `/data/CarImages` sang `fileService.getBuffer` + `config.SITE_URL`, thêm quản lý tài xế (`driver-list/*`, `driverService`, `ModalChangeDriver`), `DISABLED_ADD_TIME`, `DISABLE_BUTTON_HISTORY_CAR_DETAIL`, `ENABLE_REPORTS_CAR_BOOKING`, `DISABLE_SIDEBAR_MEETINGROOM`; v35 `CarDetail` nhập tay thông tin tài xế (tên/email/SĐT), v4 chọn từ danh mục tài xế (`driverService.paginate`). `meeting-request-service.ts` v4 thêm toàn bộ logic mô tả lặp lịch tiếng Việt (505 -> 7380 ký tự); `MeetingRepeatModal`, `MeetingTimeRange` tương ứng. Nếu Doji dùng booking xe: dữ liệu tài xế cũ (nhập tay) cần migrate.
- `commons/components/comment/*`: v4 đổi `paginate` -> `findAll`, thêm `commentService.getCount`; `RFACommentBox` format.
- `commons/components/file-preview/*`: v4 thêm `USE_CUSTOM_PDF_VIEWER`, `SP_URL`.
- `commons/components/common-actions/*`: v4 thêm `add-data-button`, `custom-button`, `step-action-button`, `restart/stop-working-button`; các nút cũ chỉ lệch format. `delete-link-button12` lệch 185 token (chưa đọc sâu).
- `11.ipad-version/*` (TPBank): 7 file, lệch 1-120 token (format + dòng nhỏ); không thấy thay đổi nghiệp vụ lớn (chưa đọc sâu `RFAListTPBank` 120 token).
- `50.dms/*`: lệch dưới 100 token mỗi file, chủ yếu format.
- `02.apps/01.main`: `ViewDocument.tsx` v35 còn `AppSettingCode.SITE_CONTENT_AM_SETTINGS` (AM) bị bỏ ở v4; `99.demo/*` lệch dưới 20 token; `mount.tsx` mới ở v4 (khởi tạo ServiceBase, license Syncfusion, Keycloak/LDAP), v35 dùng `index.tsx`. Lưu ý v4 có chuỗi license Syncfusion hard-code trong `mount.tsx`.


### Chỉ có ở v35

Tổng 70 file. Chia hai nhóm:

**A. Thực ra chỉ đổi tên/thêm tiền tố ở v4 (47 file) - không mất gì**, bản v4 nằm cùng tên (đã khớp theo tên bỏ tiền tố số). Ví dụ đáng chú ý: `rfa-action-bar/ActionBar.tsx` -> `04.rfa-action-bar/ActionBar.tsx` (lệch logic lớn, đã phân tích ở mục 1), `rfa-icons.tsx`, `RFAFullModal.tsx`, `SupportOfficeList/FilterForm/Detail` -> `17.office-support/01.|02.|03.`, `WorkflowList` -> `00.WorkflowList`, `UserDetail` -> `03.UserDetail`.

| v35 | v4 |
|---|---|
| `pages/01.rfa/01.rfa-detail-new/05.modals/access-modal/access-modal.module.scss` | `01.rfa/01.rfa/src/pages/01.rfa/01.rfa-detail/98.other-modals/access-modal/access-modal.module.scss` |
| `pages/01.rfa/01.rfa-detail-new/05.modals/PreviewExportModal.tsx` | `01.rfa/01.rfa/src/pages/01.rfa/01.rfa-detail/98.other-modals/PreviewExportModal.tsx` |
| `pages/01.rfa/01.rfa-detail-new/05.modals/SelectLayoutExportModal.tsx` | `01.rfa/01.rfa/src/pages/01.rfa/01.rfa-detail/98.other-modals/SelectLayoutExportModal.tsx` |
| `pages/01.rfa/01.rfa-detail-new/05.modals/shared-requests-modal/shared-request-modal.module.scss` | `01.rfa/01.rfa/src/pages/01.rfa/01.rfa-detail/98.other-modals/shared-requests-modal/shared-request-modal.module.scss` |
| `pages/01.rfa/01.rfa-detail-new/digital-sign/icons.tsx` | `01.rfa/01.rfa/src/pages/01.rfa/01.rfa-detail/08.digital-sign/icons.tsx` |
| `pages/01.rfa/01.rfa-detail-new/rfa-action-bar/action-bar.module.scss` | `01.rfa/01.rfa/src/pages/01.rfa/01.rfa-detail/04.rfa-action-bar/action-bar.module.scss` |
| `pages/01.rfa/01.rfa-detail-new/rfa-action-bar/ActionBar.tsx` | `01.rfa/01.rfa/src/pages/01.rfa/01.rfa-detail/04.rfa-action-bar/ActionBar.tsx` |
| `pages/01.rfa/01.rfa-detail-new/rfa-card/rfa-card.module.scss` | `01.rfa/01.rfa/src/pages/01.rfa/01.rfa-detail/02.rfa-card/rfa-card.module.scss` |
| `pages/01.rfa/01.rfa-detail-new/rfa-card/RFACard.tsx` | `01.rfa/01.rfa/src/pages/01.rfa/01.rfa-detail/02.rfa-card/RFACard.tsx` |
| `pages/01.rfa/01.rfa-detail-new/rfa-detail-parts/AttachmentCard.tsx` | `01.rfa/01.rfa/src/pages/01.rfa/01.rfa-detail/03.rfa-detail-parts/07.AttachmentCard.tsx` |
| `pages/01.rfa/01.rfa-detail-new/rfa-detail-parts/BriefAndTabs.tsx` | `01.rfa/01.rfa/src/pages/01.rfa/01.rfa-detail/03.rfa-detail-parts/01.BriefAndTabs.tsx` |
| `pages/01.rfa/01.rfa-detail-new/rfa-detail-parts/ContentCard.tsx` | `01.rfa/01.rfa/src/pages/01.rfa/01.rfa-detail/03.rfa-detail-parts/04.ContentCard.tsx` |
| `pages/01.rfa/01.rfa-detail-new/rfa-detail-parts/DigitalSigningCard.tsx` | `01.rfa/01.rfa/src/pages/01.rfa/01.rfa-detail/03.rfa-detail-parts/08.DigitalSigningCard.tsx` |
| `pages/01.rfa/01.rfa-detail-new/rfa-detail-parts/FormGenerators.tsx` | `01.rfa/01.rfa/src/pages/01.rfa/01.rfa-detail/03.rfa-detail-parts/05.FormGenerators.tsx` |
| `pages/01.rfa/01.rfa-detail-new/rfa-detail-parts/MainDocCard.tsx` | `01.rfa/01.rfa/src/pages/01.rfa/01.rfa-detail/03.rfa-detail-parts/06.MainDocCard.tsx` |
| `pages/01.rfa/01.rfa-detail-new/rfa-detail-parts/ModalTitle.tsx` | `01.rfa/01.rfa/src/pages/01.rfa/01.rfa-detail/03.rfa-detail-parts/03.ModalTitle.tsx` |
| `pages/01.rfa/01.rfa-detail-new/rfa-detail-parts/TitleAndTopbar.tsx` | `01.rfa/01.rfa/src/pages/01.rfa/01.rfa-detail/03.rfa-detail-parts/02.TitleAndTopbar.tsx` |
| `pages/01.rfa/01.rfa-detail-new/rfa-detail-parts/Workflows.tsx` | `01.rfa/01.rfa/src/pages/01.rfa/01.rfa-detail/03.rfa-detail-parts/10.Workflows.tsx` |
| `pages/01.rfa/01.rfa-detail-new/rfa-full-modal/rfa-full-modal.module.scss` | `01.rfa/01.rfa/src/pages/01.rfa/01.rfa-detail/01.rfa-full-modal/rfa-full-modal.module.scss` |
| `pages/01.rfa/01.rfa-detail-new/rfa-full-modal/RFAFullModal.tsx` | `01.rfa/01.rfa/src/pages/01.rfa/01.rfa-detail/01.rfa-full-modal/01.RFAFullModal.tsx` |
| `pages/01.rfa/01.rfa-detail-new/rfa-full-modal/TitleFullModal.tsx` | `01.rfa/01.rfa/src/pages/01.rfa/01.rfa-detail/01.rfa-full-modal/02.TitleFullModal.tsx` |
| `pages/01.rfa/01.rfa-detail-new/rfa-icons/rfa-icons.tsx` | `01.rfa/01.rfa/src/pages/01.rfa/01.rfa-detail/99.rfa-icons/rfa-icons.tsx` |
| `pages/01.rfa/01.rfa-detail-new/rfa-tabs-history/activity-component/activity-log-item-field.module.scss` | `01.rfa/01.rfa/src/pages/01.rfa/01.rfa-detail/07.rfa-history-tab/activity-component/activity-log-item-field.module.scss` |
| `pages/01.rfa/01.rfa-detail-new/rfa-tabs-history/activity-log.module.scss` | `01.rfa/01.rfa/src/pages/01.rfa/01.rfa-detail/07.rfa-history-tab/activity-log.module.scss` |
| `pages/01.rfa/01.rfa-detail-new/rfa-tabs-history/ActivityLogFilter.tsx` | `01.rfa/01.rfa/src/pages/01.rfa/01.rfa-detail/07.rfa-history-tab/ActivityLogFilter.tsx` |
| `pages/03.report/00.common/ArisingChart.tsx` | `01.rfa/01.rfa/src/pages/03.report/00.common/01.ArisingChart.tsx` |
| `pages/03.report/00.common/RequestTypeChart.tsx` | `01.rfa/01.rfa/src/pages/03.report/00.common/02.RequestTypeChart.tsx` |
| `pages/03.report/00.common/SummaryChart.tsx` | `01.rfa/01.rfa/src/pages/03.report/00.common/03.SummaryChart.tsx` |
| `pages/04.workflow-delegation/WorkflowDelegation.tsx` | `01.rfa/01.rfa/src/pages/04.workflow-delegation/01.WorkflowDelegation.tsx` |
| `pages/04.workflow-delegation/WorkflowDelegationDetail.tsx` | `01.rfa/01.rfa/src/pages/04.workflow-delegation/02.WorkflowDelegationDetail.tsx` |
| `pages/06.setting/01.org-chart/03.DepartmentInfoModal.tsx` | `01.rfa/01.rfa/src/pages/06.setting/01.org-chart/02.DepartmentInfoModal.tsx` |
| `pages/06.setting/02.workflow/01.WorkflowList.tsx` | `01.rfa/01.rfa/src/pages/06.setting/02.workflow/00.WorkflowList.tsx` |
| `pages/06.setting/05.users/01.UserListFilterForm.tsx` | `01.rfa/01.rfa/src/pages/06.setting/05.users/02.UserListFilterForm.tsx` |
| `pages/06.setting/05.users/02.UserDetail.tsx` | `01.rfa/01.rfa/src/pages/06.setting/05.users/03.UserDetail.tsx` |
| `pages/06.setting/07.document-template/01.DocumentTemplateList.tsx` | `01.rfa/01.rfa/src/pages/06.setting/07.document-template/00.DocumentTemplateList.tsx` |
| `pages/06.setting/08.business-rules/01.WorkflowRuleList.tsx` | `01.rfa/01.rfa/src/pages/06.setting/08.business-rules/00.WorkflowRuleList.tsx` |
| `pages/06.setting/09.activity-logs/ActivityLogs.tsx` | `01.rfa/01.rfa/src/commons/components/activity-logs/ActivityLogs.tsx` |
| `pages/06.setting/10.workshift/01.WorkShiftList.tsx` | `01.rfa/01.rfa/src/pages/06.setting/10.workshift/00.WorkShiftList.tsx` |
| `pages/06.setting/13.request-category/01.RequestCategoriesList.tsx` | `01.rfa/01.rfa/src/pages/06.setting/13.request-category/00.RequestCategoriesList.tsx` |
| `pages/06.setting/13.request-category/01.RequestCategoriesListFilterForm.tsx` | `01.rfa/01.rfa/src/pages/06.setting/13.request-category/02.RequestCategoriesListFilterForm.tsx` |
| `pages/06.setting/13.request-category/02.RequestCategoryDetail.tsx` | `01.rfa/01.rfa/src/pages/06.setting/13.request-category/03.RequestCategoryDetail.tsx` |
| `pages/06.setting/14.e-form/01.RFAFormTemplateList.tsx` | `01.rfa/01.rfa/src/pages/06.setting/14.e-form/00.RFAFormTemplateList.tsx` |
| `pages/06.setting/16.app-settings/04.AppSettingsImportExcelModal.tsx` | `01.rfa/01.rfa/src/pages/06.setting/16.app-settings/05.AppSettingsImportExcelModal.tsx` |
| `pages/06.setting/20.reference-data/01.ReferenceDataList.tsx` | `01.rfa/01.rfa/src/pages/06.setting/20.reference-data/00.ReferenceDataList.tsx` |
| `pages/17.office-support/SupportOfficeDetail.tsx` | `01.rfa/01.rfa/src/pages/17.office-support/03.SupportOfficeDetail.tsx` |
| `pages/17.office-support/SupportOfficeFilterForm.tsx` | `01.rfa/01.rfa/src/pages/17.office-support/02.SupportOfficeFilterForm.tsx` |
| `pages/17.office-support/SupportOfficeList.tsx` | `01.rfa/01.rfa/src/pages/17.office-support/01.SupportOfficeList.tsx` |

**B. Không thấy bản tương ứng ở v4 (23 file)**

| file v35 | dòng | ghi chú |
|---|---|---|
| `02.apps/01.main/src/app/AppOfficeAddin.tsx` | 34 | Entry Outlook add-in của AM (`@ngo/am`). v4 frontend-rfa không có lib AM; mất nếu Doji dùng add-in Outlook cho giao việc. |
| `pages/01.rfa/01.rfa-detail-new/00.RFADetailOldVersion.tsx` | 3370 | Bản chi tiết cũ 3370 dòng, không được import ở đâu trong v35 (đã grep). Dead code, bỏ được. |
| `pages/01.rfa/01.rfa-detail-new/05.modals/RFARecallModal.tsx` | 298 | Modal Thu hồi (endpoint recall-workflow). v4 thay bằng RFARevokeModal (đã nêu ở rủi ro). Mất khi merge nếu Doji cần hành vi cũ. |
| `pages/01.rfa/01.rfa-detail-new/digital-sign/DigitalSignModal.tsx` | 475 | Modal ký số kiểu cũ dùng bởi ActionBar và mobile ButtonAction. v4 thay bằng UpdatePositionDigitalSignModal/EmbeddedSignBtn. Mobile v4 chưa thấy nút ký tương đương - chưa chắc. |
| `pages/01.rfa/01.rfa-detail-new/rfa-detail-parts/Comment.tsx` | 72 | Có bản `09Comment.tsx` ở v4 (chỉ khác tên, 72 vs 69 dòng). |
| `pages/01.rfa/02.rfa-listing/01.RFAListOldVer.tsx` | 1241 | Phiên bản list/todo cũ, không được import ở v35 -> dead code. |
| `pages/01.rfa/02.rfa-listing/02.RFAListFilterFormOldVer.tsx` | 824 | Phiên bản list/todo cũ, không được import ở v35 -> dead code. |
| `pages/02.todo/01.RFATodoListOldVer.tsx` | 1258 | Phiên bản list/todo cũ, không được import ở v35 -> dead code. |
| `pages/02.todo/02.RFATodoFilterFormOldVer.tsx` | 857 | Phiên bản list/todo cũ, không được import ở v35 -> dead code. |
| `pages/04.workflow-delegation/WorkflowDelegationFilterForm.tsx` | 249 | Có bản `03WorkflowDelegationFilterForm.tsx` ở v4 (đổi tên, 249 -> 222 dòng). |
| `pages/06.setting/01.org-chart/02.OrgChartImportExcel.tsx` | 393 | Thay bằng `03.ImportExcelDepartmentModal.tsx` ở v4 (và sang frontend-admin). |
| `pages/06.setting/01.org-chart/orgchart-view.module.scss` | 80 | Thay bằng `org-chart.module.scss` (532 dòng). |
| `pages/06.setting/04.groups/01.GroupListFilterForm.tsx` | 168 | v4 gộp vào `QuickFilterNewGroup` trong GroupList. |
| `pages/06.setting/04.groups/03.ImportExcelDelUserOfGrModal.tsx` | 396 | Xóa user khỏi nhóm bằng Excel (v35). v4 có `04.ImportExcelGroupModal.tsx` - chưa chắc cùng chức năng xóa. |
| `pages/06.setting/05.users/03.ImportExcelModal.tsx` | 497 | Thay bằng `07.ImportExcelUserModal.tsx`. |
| `pages/06.setting/05.users/04.CreateSignatureAccountModal.tsx` | 263 | Tạo tài khoản ký số (v35); v4 thay bằng DigiSignUserCard/DigiSignInternalCard/DigiSignVnpayCard. |
| `pages/06.setting/05.users/user.module.scss` | 5 | Thay bằng `user-list.module.scss`. |
| `pages/06.setting/06.roles/01.RoleListFilterForm.tsx` | 189 | v4 lọc ngay trong NewRoleList. |
| `pages/06.setting/06.roles/03.ImportExcelRoles.tsx` | 479 | Thay bằng `04.ImportExcelRoleModal.tsx`. |
| `pages/06.setting/06.roles/RoleHistory.tsx` | 197 | Thay bằng `06.RoleHistoryModal.tsx`. |
| `pages/06.setting/06.roles/user-detail.module.scss` | 27 | Thay bằng `roles.module.scss`/`user-list.module.scss` (chưa chắc). |
| `pages/06.setting/09.activity-logs/Filter.tsx` | 94 | Thay bằng `02.ActivityLogsFilter.tsx`. |
| `pages/06.setting/14.e-form/05.PreviewModal.tsx` | 137 | Thay bằng `05.PreviewCard.tsx` + `06.PreviewCodeCard.tsx`. |

### Chỉ có ở v4

Tổng 269 file. "(đổi tên)" = trùng tên (bỏ tiền tố số) với một file v35 đã liệt kê ở mục trên. Nhóm theo chức năng (số file / tổng dòng):

| nhóm | số file | tổng dòng | mô tả |
|---|---|---|---|
| `goc-repo-va-02.apps` | 6 | 798 | `02.apps/01.main/src/app/mount.tsx` (khởi tạo ServiceBase với BACKEND_API_RFA, license Syncfusion hard-code), `CLAUDE.md`, `PLAN-110555.md`, `logout.html`, `scripts/copyCore.js`. |
| `commons/components` | 18 | 1113 | Component dùng chung mới: `common-actions` (add-data, custom, step-action, restart/stop-working), `rfa-info-modal`, `rfa-loading-message`, `select-card`, `ModalChangeDriver`, `ConfirmModal` (v35 chỉ có bản ConfirmModal trong DMS), các `index.ts` barrel. |
| `commons/khac` | 5 | 68 | Context (`message-context`), helper, misc, barrel `index.ts`. |
| `commons/services` | 25 | 1209 | Service mới: tài xế, nghỉ phép (on-leave), export-setting, hand-over-history, request-sign-vnpay, digi-sign-account-image, permission-filtered-reference, `workflow-type-function.ts` (492 dòng), `06.SysAdminPermissionOverride.ts` (cho SysAdmin bypass quyền running) và các condition mới (BlockCancelInStep, RunningCopyStep, RunningRevokeCurrentStep, ConfigCopyStep). |
| `pages/00.layouts` | 2 | 377 | `DocManual.tsx` (hướng dẫn sử dụng, thay cho GuideModal của v35). |
| `pages/01.rfa/01.rfa-detail` | 53 | 16794 | Chi tiết RFA: ký số (UpdatePositionDigitalSignModal 752 dòng, UpdatePositionDocumentSign 1477 dòng, LoadingSignVnpay), `VPPOrderCard` (đơn đặt hàng VPP), `RFARevokeModal`, `CloneModal`, `UploadFileToDTR`, `DocumentTemplateModal`, `field-security.ts` (ẩn/hiện field lịch sử theo quyền), nhiều file đổi tên từ v35. |
| `pages/01.rfa` | 11 | 3351 | Listing/Todo/Search cho PM (`02.rfa-listing-for-pm`, `02.todoForPm`, `18.search-for-pm`), `ShareLogCell`, bộ chọn phòng ban/người cho quick-filter. |
| `pages/02.todo` | 2 | 650 | `06.ExportExcelButton` (đổi từ listing), scss. |
| `pages/02.todoForPm` | 5 | 4306 | Todo cho PM: 5 file (~4,300 dòng). |
| `pages/03.report` | 16 | 4561 | Báo cáo mới: work-day-approval, kpi-evaluation, business-trip, it-ticket (kèm chart/doughnut); `02.todo/06.ExportExcelButton`. |
| `pages/04.workflow-delegation` | 3 | 1608 | Đổi tên `01.|02.|03.` (không mới). |
| `pages/05.dashboard` | 8 | 452 | Dashboard mới tách thành `DashboardContent`, `StatusList`, `RequestCardList`, `DoughnutChartDashboard`, `HelloUser` (+scss). |
| `pages/06.setting/01.org-chart` | 11 | 6005 | Modal tổ chức: AddConcurrentUser (kiêm nhiệm), ImportUsersToDepartment, TransferUser, AddGroupsToDepartment, ChangeDirectManager, AssignUserToNewDepartment, ConfirmImport, OrgChartIcon, scss (trang đã chuyển frontend-admin). |
| `pages/06.setting/02.workflow` | 1 | 657 | đổi tên. |
| `pages/06.setting/04.groups` | 4 | 1552 | UserListCard, ImportExcelGroupModal, scss mới. |
| `pages/06.setting/05.users` | 11 | 6569 | Thẻ ký số (DigiSignUser/VNPAY/Internal/DigiCertSettingForm), phòng ban, UserRoleDetailModal, ImportExcelUserModal. |
| `pages/06.setting/06.roles` | 8 | 2105 | ListPermissionModal, ImportExcelRoleModal, RoleHistoryModal, ListRightModeTag, DisplayChange. |
| `pages/06.setting/07.document-template` | 2 | 799 | scss. |
| `pages/06.setting/08.business-rules` | 1 | 503 | đổi tên. |
| `pages/06.setting/09.activity-logs` | 2 | 310 | Đổi tên. |
| `pages/06.setting/10.workshift` | 2 | 973 | đổi tên + icon. |
| `pages/06.setting/12.request-type` | 10 | 3318 | Tab chi tiết request-type (Form/Permission/Workflow/Integration), SettingDocumentFieldMerge, ExportDataSettingsModal. |
| `pages/06.setting/13.request-category` | 4 | 1668 | đổi tên + scss. |
| `pages/06.setting/14.e-form` | 3 | 930 | PreviewCard, PreviewCodeCard (thay PreviewModal). |
| `pages/06.setting/16.app-settings` | 2 | 713 | đổi tên + scss. |
| `pages/06.setting/17.handover` | 13 | 2825 | Bàn giao nâng cao: tạo, chi tiết, tab thông tin/lịch sử/workflow/nhóm-quyền, xử lý danh sách phiếu. |
| `pages/06.setting/18.bilingual` | 1 | 586 | đổi tên. |
| `pages/06.setting/20.reference-data` | 3 | 1060 | ReferenceImportExcelModal + scss. |
| `pages/06.setting/22.on-leave` | 4 | 1433 | Quản lý nghỉ phép (list, detail, import Excel). |
| `pages/08.workflow-config` | 18 | 5649 | Condition/rule engine (ApproverRuleDetail 707, ConditionCard 910, condition-func 563), StepJumpRule, SlaRule, SettingInterfaceApprovalModal, ECM settings, các modal copy. |
| `pages/09.workflow-stage` | 1 | 1 |  |
| `pages/12.signature` | 1 | 52 | `signature-save.ts`. |
| `pages/14.carbooking` | 4 | 695 | Quản lý tài xế (DriverList/Detail/FilterForm). |
| `pages/17.office-support` | 3 | 690 | đổi tên `01.|02.|03.`. |
| `pages/18.search-for-pm` | 2 | 1396 | Tìm kiếm cho PM. |
| `pages/19.StationaryList` | 3 | 1010 | Danh mục văn phòng phẩm (VPP): Category list/detail/filter. |
| `pages` | 1 | 5 |  |

Danh sách đầy đủ 269 file only-v4 (đường dẫn rút gọn; dấu * = trùng tên với file v35 đã liệt kê, tức là đổi tên):

- `goc-repo-va-02.apps`: `CLAUDE.md`, `logout.html`, `mount.tsx`, `PLAN-110555.md`, `index.ts`, `copyCore.js`
- `commons/components`: `index.ts`, `ModalChangeDriver.tsx`, `index.ts`, `add-data-button.tsx`, `custom-button.tsx`, `restart-working-button.tsx`, `step-action-button.tsx`, `stop-working-button.tsx`, `dropdown-select-date-time.tsx`, `dropdown-select-field.module.scss`, `index.ts`, `ConfirmModal.tsx`, `rfa-info-modal.module.scss`, `RfaInfoModal.tsx`, `icon.tsx`*, `message.module.scss`, `MessageLoading.tsx`, `SelectCard.tsx`
- `commons/khac`: `index.ts`, `message-context.tsx`, `prepare-settings.ts`, `index.ts`, `index.ts`
- `commons/services`: `index.ts`, `digi-sign-account-image-service.ts`, `driver.service.ts`, `driver.ts`, `export-setting-service.ts`, `export-setting.ts`, `hand-over-history-service.ts`, `hand-over-history.ts`, `index.ts`, `on-leave-service.ts`, `on-leave.ts`, `permission-filtered-reference-service.ts`, `index.ts`, `request-sign-vnpay-service.ts`, `06.SysAdminPermissionOverride.ts`, `index.ts`, `26.BlockCancelInStepCondition.ts`, `50.RunningCopyStepDefaultCondition.ts`, `88.ConfigCopyStepConditionDefault.ts`, `89.RunningRevokeTaskConditionDefault.ts`, `50.RunningCopyStepMandatoryCondition.ts`, `51.RunningRevokeCurrentStepMandatoryCondition.ts`, `workflow-type-function.ts`, `index.ts`, `index.ts`
- `pages/00.layouts`: `DocManual.tsx`, `sidebar.module.scss`*
- `pages/01.rfa/01.rfa-detail`: `01.RFAFullModal.tsx`*, `02.TitleFullModal.tsx`*, `index.ts`, `rfa-full-modal.module.scss`*, `index.ts`, `rfa-card.module.scss`*, `RFACard.tsx`*, `02.TitleAndTopbar.tsx`*, `03.ModalTitle.tsx`*, `04.ContentCard.tsx`*, `05.FormGenerators.tsx`*, `06.MainDocCard.tsx`*, `07.AttachmentCard.tsx`*, `08.DigitalSigningCard.tsx`*, `09Comment.tsx`, `10.Workflows.tsx`*, `11.DocumentTemplateModal.tsx`, `index.ts`, `rfa-detail-part.module.scss`, `rfa-detail-part.scss`, `action-bar.module.scss`*, `ActionBar.tsx`*, `index.ts`, `index.ts`, `index.ts`, `activity-log-item-field.module.scss`*, `activity-log.module.scss`*, `ActivityLogFilter.tsx`*, `field-security.ts`, `index.ts`, `09.LoadingSignVnpay.tsx`, `98.document-sign.module.scss`, `icons.tsx`, `index.ts`, `update-position-digital-sign.module.scss`, `UpdatePositionDigitalSignModal.tsx`, `UpdatePositionDocumentSign.tsx`, `index.ts`, `VPPOrderCard.tsx`, `access-modal.module.scss`*, `CloneModal.tsx`, `index.ts`, `PreviewExportModal.tsx`*, `RFARevokeModal.tsx`, `SelectLayoutExportModal.tsx`*, `shared-request-modal.module.scss`*, `UploadFileToDTR.tsx`, `index.ts`, `loadingIcon.json`, `rfa-icons.tsx`*, `99.rfa-title-helpers.ts`, `index.ts`, `rfa-detail.module.scss`
- `pages/01.rfa`: `01.RFAListForPM.tsx`, `02.RFAListFilterFormForPM.tsx`, `03.ExportByTypeForPM.tsx`, `04.ExportExcelButtonForPM.tsx`, `rfa-list-for-pm.module.scss`, `05.ShareLogCell.tsx`, `export-excel-button.module.scss`, `share-log-utils.ts`, `index.ts`, `RFADepartmentPicker.tsx`, `RFAPeoplePicker.tsx`
- `pages/02.todo`: `06.ExportExcelButton.tsx`*, `export-excel-button.module.scss`
- `pages/02.todoForPm`: `01.RFATodoListForPM.tsx`, `02.RFATodoFilterFormForPM.tsx`, `03.RFATodoApproveModalForPM.tsx`, `04.RFATodoAssignModalForPM.tsx`, `05.RFATodoActiveListForPM.tsx`
- `pages/03.report`: `01.ArisingChart.tsx`*, `02.RequestTypeChart.tsx`*, `03.SummaryChart.tsx`*, `01.WorkDayApprovalReport.tsx`, `02.WorkDayApprovalReportFilterForm.tsx`, `01.KPIEvaluationReport.tsx`, `02.KPIEvaluationReportFilterForm.tsx`, `01.BusinessTripReport.tsx`, `02.BusinessTripReportFilterForm.tsx`, `01.ITTicketReport.tsx`, `02.ITTicketReportFilterForm.tsx`, `03.ITTicketStatusChart.tsx`, `04.DoughnutChart.tsx`, `05.ITTicketDetailTable.tsx`, `06.ITTicketStatusList.tsx`, `ITTicketReport.module.scss`
- `pages/04.workflow-delegation`: `01.WorkflowDelegation.tsx`*, `02.WorkflowDelegationDetail.tsx`*, `03WorkflowDelegationFilterForm.tsx`
- `pages/05.dashboard`: `DashboardContent.tsx`, `DoughnutChartDashboard.module.scss`, `DoughnutChartDashboard.tsx`, `HelloUser.tsx`, `RequestCardList.module.scss`, `RequestCardList.tsx`, `StatusList.module.scss`, `StatusList.tsx`
- `pages/06.setting/01.org-chart`: `01.AddConcurrentUserModal.tsx`, `02.ImportUsersToDepartmentModal.tsx`, `03.TransferUserFromOtherDepartmentModal.tsx`, `02.DepartmentInfoModal.tsx`*, `01.AddGroupsToDepartmentModal.tsx`, `03.ImportExcelDepartmentModal.tsx`, `01.AssignUserToNewDepartment.tsx`, `02.ChangeDirectManagerModal.tsx`, `04.ConfirmImportModal.tsx`, `org-chart.module.scss`, `OrgChartIcon.tsx`
- `pages/06.setting/02.workflow`: `00.WorkflowList.tsx`*
- `pages/06.setting/04.groups`: `03.UserListCard.tsx`, `04.ImportExcelGroupModal.tsx`, `group-list.module.scss`, `icon.tsx`*
- `pages/06.setting/05.users`: `02.UserListFilterForm.tsx`*, `03.UserDetail.tsx`*, `04.DepertmentInforCard.tsx`, `05.DigiSignUserCard.tsx`, `06.UserRoleDetailModal.tsx`, `07.ImportExcelUserModal.tsx`, `08.DigiSignVnpayCard.tsx`, `09.DigiSignInternalCard.tsx`, `10.DigiCertSettingForm.tsx`, `icon.tsx`*, `user-list.module.scss`
- `pages/06.setting/06.roles`: `03.ListPermissionModal.tsx`, `04.ImportExcelRoleModal.tsx`, `05.ConfirmImportModal.tsx`, `06.RoleHistoryModal.tsx`, `07.DisplayChange.tsx`, `08.ListRightModeTag.tsx`, `99.RoleListIcon.tsx`, `roles.module.scss`
- `pages/06.setting/07.document-template`: `00.DocumentTemplateList.tsx`*, `DocumentTemplateList.module.scss`
- `pages/06.setting/08.business-rules`: `00.WorkflowRuleList.tsx`*
- `pages/06.setting/09.activity-logs`: `01.ActivityLogs.tsx`*, `02.ActivityLogsFilter.tsx`
- `pages/06.setting/10.workshift`: `00.WorkShiftList.tsx`*, `icon.tsx`*
- `pages/06.setting/12.request-type`: `01.SettingDocumentFieldMerge.tsx`, `doc-template.module.scss`, `01.ExportDataSettingsModal.tsx`, `export-temp-list.module.scss`, `02.GeneralTab.tsx`, `03.FormDocumentTab.tsx`, `04.PermissionTab.tsx`, `05.WorkflowTab.tsx`, `07.IntergarionTab.tsx`, `icon.tsx`*
- `pages/06.setting/13.request-category`: `00.RequestCategoriesList.tsx`*, `02.RequestCategoriesListFilterForm.tsx`*, `03.RequestCategoryDetail.tsx`*, `request-category.module.scss`
- `pages/06.setting/14.e-form`: `00.RFAFormTemplateList.tsx`*, `05.PreviewCard.tsx`, `06.PreviewCodeCard.tsx`
- `pages/06.setting/16.app-settings`: `05.AppSettingsImportExcelModal.tsx`*, `appsetting.module.scss`
- `pages/06.setting/17.handover`: `02.HandoverCreateModal.tsx`, `03.HandoverDetailModal.tsx`, `04.TabHandoverInformation.tsx`, `05.TabHandoverHistory.tsx`, `06.HandleListRequestModal.tsx`, `07.TabHandoverWorkflow.tsx`, `08.TabHandoverGroupRole.tsx`, `09.HandoverWorkflowModal.tsx`, `handle-list-request-modal.module.scss`, `handover-create-modal.module.scss`, `handover-detail-modal.module.scss`, `handover-list.module.scss`, `tab-handover-information.module.scss`
- `pages/06.setting/18.bilingual`: `06.BilingualImportExcelModal.tsx`*
- `pages/06.setting/20.reference-data`: `00.ReferenceDataList.tsx`*, `04.ReferenceImportExcelModal.tsx`, `reference.module.scss`
- `pages/06.setting/22.on-leave`: `00.OnLeaveList.tsx`, `01.OnLeaveDetailModal.tsx`, `02.OnLeaveImportExcelModal.tsx`, `on-leave-import-excel-modal.module.scss`
- `pages/08.workflow-config`: `01.ApproverRuleDetail.tsx`, `condition-func.ts`, `ConditionCard.tsx`, `rule.module.scss`, `03.3.WorkflowConfigStepSettingECM.tsx`, `SettingCreateACopyModal.tsx`*, `SettingHandleResponseCard.tsx`, `SettingParamsSiteCard.tsx`, `SettingTaskCard.tsx`, `12.SettingInterfaceApprovalModal.tsx`, `StepJumpRuleDetail.tsx`, `StepJumpRuleList.tsx`, `SlaRuleDetail.tsx`, `SlaRuleListInline.tsx`, `index.ts`, `setting-add-step.module.scss`, `setting-create-copy.module.scss`, `step-jump-setting.module.scss`
- `pages/09.workflow-stage`: `index.ts`
- `pages/12.signature`: `signature-save.ts`
- `pages/14.carbooking`: `driver-list.module.scss`, `DriverDetail.tsx`, `DriverList.tsx`, `DriverListFilterForm.tsx`
- `pages/17.office-support`: `01.SupportOfficeList.tsx`*, `02.SupportOfficeFilterForm.tsx`*, `03.SupportOfficeDetail.tsx`*
- `pages/18.search-for-pm`: `01.SearchListForPM.tsx`, `02.SearchListFilterForm.tsx`*
- `pages/19.StationaryList`: `VppCategoryDetail.tsx`, `VppCategoryFilterForm.tsx`, `VppCategoryList.tsx`
- `pages`: `index.ts`

Ghi chú: file lẻ ở thư mục gốc repo v4 (`CLAUDE.md`, `PLAN-110555.md`, `logout.html`, `scripts/copyCore.js`) là tài liệu/tiện ích; `copyCore.js` thể hiện core được copy từ repo `frontend-core` khi build. `PLAN-110555.md` chưa mở đọc.

### Khác biệt không đáng kể

File lệch <= 60 token sau khi bỏ import/nháy/dấu câu/comment (thực chất chỉ format/prettier, đổi import, vài chuỗi nhỏ). Số trong ngoặc là số token lệch. Chưa mở từng file; kết luận dựa trên số token nhỏ nên có thể sót một thay đổi nhỏ về logic.

`pages/01.rfa/01.rfa-detail/98.other-modals/SyncDRModal.tsx` (60), `pages/14.carbooking/04.todo/BookingTodo.tsx` (56), `pages/11.ipad-version/IPadTPBank.tsx` (55), `pages/50.dms/04.document-modals/04.DmsAssignTaskModal.tsx` (55), `commons/components/attachment-w-permission/AttachmentWithPermission.tsx` (54), `commons/services/workflow-permission/11.condition/04.factory/15.MandatoryConditionFactory.ts` (54), `pages/14.carbooking/05.reports/report-car/ReportCar.tsx` (54), `pages/06.setting/12.request-type/02.ReorderDetailPart.tsx` (53), `commons/services/workflow-permission/11.condition/04.factory/12.FunctionalFactoryBase.ts` (52), `pages/14.carbooking/05.reports/report-evaluation/ReportEvaluation.tsx` (52), `pages/01.rfa/01.rfa-detail/98.other-modals/SyncDRMultipleModal.tsx` (52), `pages/01.rfa/01.rfa-detail/06.rfa-related-items/RelatedItems.tsx` (52), `pages/50.dms/04.document-modals/01.DmsShareModal.tsx` (51), `pages/11.ipad-version/03.Lists/WorkFlowDelegationTPBank.tsx` (49), `commons/services/workflow-permission/02.config/02.class-object/04.2.PermissionNameMapValue.ts` (48), `commons/components/data-room/ModalDataRoomPicker.tsx` (47), `commons/services/workflow-rule/workflow-rule.ts` (47), `commons/services/proposal-document-template/proposal-document-template.ts` (46), `commons/services/workflow-permission/11.condition/04.factory/01.ConditionFactory.ts` (45), `pages/12.signature/signatures.module.scss` (44), `pages/01.rfa/01.rfa-detail/98.other-modals/SendNotificationModal.tsx` (44), `commons/components/data-room/FilterDataRoom.tsx` (42), `commons/components/meeting-custom/MeetingRepeat.tsx` (42), `commons/services/request/request.ts` (42), `pages/14.carbooking/CarRoutes.tsx` (42), `pages/15.meeting-room/03.request-create/MeetingRequestCreateModal.tsx` (42), `pages/03.report/12.category/CategoryByMonthReport.tsx` (42), `commons/components/Textarea.tsx` (41), `pages/03.report/00.common/report.module.scss` (41), `pages/04.workflow-delegation/delegation-list.module.scss` (41), `pages/06.setting/17.handover/handoversetting.module.scss` (41), `pages/03.report/09.legal/03.LegalTasksCard.tsx` (40), `pages/01.rfa/01.rfa-detail/98.other-modals/TFSTaskModal.tsx` (40), `pages/03.report/12.category/CategoryByYearReport.tsx` (40), `commons/components/common-actions/save-button/save-button.tsx` (39), `pages/03.report/10.rfa-control-sheet/01.RfaControlSheet.tsx` (39), `pages/06.setting/11.workflow-email/workflowemailsetting.module.scss` (39), `pages/01.rfa/01.rfa-detail/98.other-modals/digi-sign-status-modal/DigiSignStatusModal.tsx` (39), `commons/components/car-booking/ModalTimeBooking.tsx` (38), `commons/services/common/common-models.ts` (37), `02.apps/01.main/src/app/pages/10.view-document/ViewDocument.tsx` (36), `commons/services/count-sidebar/count-sidebar-service.ts` (36), `pages/06.setting/14.e-form/03.EformSectionDetail.tsx` (35), `pages/03.report/12.category/CategoryByRecentDateReport.tsx` (35), `commons/services/workflow-permission/03.permissions/04.PermissionDataMap.ts` (34), `pages/11.ipad-version/01.Table/TableRequestApproval.tsx` (34), `pages/01.rfa/01.rfa-detail/98.other-modals/RFACancelModal.tsx` (34), `commons/services/index.ts` (33), `pages/02.todo/03.RFATodoApproveModal.tsx` (33), `pages/01.rfa/01.rfa-detail/97.rfa-card-custom/ListEformsCard.tsx` (33), `commons/services/workflow/workflow.ts` (32), `pages/50.dms/04.document-modals/06.DmsUrlShare.tsx` (32), `pages/01.rfa/01.rfa-detail/05.rfa-attachment-tab/RFAAtmTab.tsx` (32), `pages/03.report/13.rfa-control/02.FaControlSheetFilterForm.tsx` (32), `pages/50.dms/04.document-modals/02.DmsAddShareModal.tsx` (31), `pages/50.dms/04.document-modals/05.DmsTaskStatusModal.tsx` (31), `commons/components/common-actions/cancel-button/cancel-button.tsx` (30), `pages/15.meeting-room/01.list/meeting-room.module.scss` (29), `commons/components/common-actions/clear-filter-icon/clear-filter-icon.tsx` (28), `commons/components/data-room/DataRoomPicker.tsx` (28), `commons/services/workflow-permission/01.core/01.PermissionNames.ts` (28), `pages/14.carbooking/03.all/booking-all.module.scss` (27), `pages/09.workflow-stage/03.WorkflowStageComment.tsx` (26), `commons/components/comment/RFAComment.tsx` (25), `commons/components/common-actions/close-filter-icon/close-filter-icon.tsx` (25), `pages/03.report/11.rfc-control-sheet/01.RfcControlSheet.tsx` (25), `commons/services/workflow-permission/02.config/02.class-object/04.1.PermissionNameMap.ts` (24), `pages/06.setting/03.Organization/01.OrganizationList.tsx` (24), `commons/components/rfa-custom-modal/RfaCustomModal.tsx` (23), `commons/components/common-actions/export-excel-button/export-excel-button.tsx` (22), `pages/01.rfa/02.rfa-listing/rfa-list.module.scss` (22), `pages/06.setting/14.e-form/04a.SectionInfo.tsx` (22), `pages/03.report/14.rfa-time/RFATimeReport.tsx` (22), `02.apps/01.main/src/app/pages/99.demo/FormGeneratorConfigEditor.tsx` (20), `commons/services/hand-over/hand-over.ts` (20), `commons/services/workflow-permission/11.condition/04.factory/11.IFunctionalFactory.ts` (20), `pages/01.rfa/01.rfa-detail/98.other-modals/MainDocHistoryModal.tsx` (20), `pages/06.setting/12.request-type/01.sub-request-types/SubRequestTypeList.tsx` (18), `commons/components/common-actions/delete-link-button/delete-link-button.tsx` (17), `commons/components/index.ts` (17), `pages/09.workflow-stage/04.WorkflowStageDescription.tsx` (17), `pages/14.carbooking/Sidebar.module.scss` (17), `pages/50.dms/02.document-listing/01.DocumentList.tsx` (17), `02.apps/01.main/src/app/pages/99.demo/DemoAttachment.tsx` (16), `commons/misc/config.ts` (16), `pages/03.report/09.legal/01.LegalReport.tsx` (16), `pages/01.rfa/01.rfa-detail/07.rfa-history-tab/activity-component/03.ActivityCalculatorField.tsx` (15), `commons/components/common-actions/change-order-link-button/change-order-link-button.tsx` (14), `pages/03.report/10.rfa-control-sheet/02.RfaControlSheetFilterForm.tsx` (14), `pages/01.rfa/01.rfa-detail/98.other-modals/access-modal/RFAModalAccess.tsx` (14), `01.rfa/package.json` (13), `pages/15.meeting-room/02.settings/01.create/MeetingRoomCreate.tsx` (13), `pages/15.meeting-room/03.request-create/MeetingRequestCreate.tsx` (13), `commons/components/common-actions/full-screen-icon/full-screen-icon.tsx` (12), `commons/services/workflow-permission/11.condition/05.constants/index.ts` (12), `pages/50.dms/00.common/dms-constants.ts` (12), `commons/components/car-booking/car.module.scss` (11), `commons/components/comment/styles.module.scss` (11), `pages/01.rfa/01.rfa-detail/97.rfa-card-custom/StampCard.tsx` (11), `pages/03.report/08.stamp/01.StampReport.tsx` (11), `pages/03.report/11.rfc-control-sheet/02.RfcControlSheetFilterForm.tsx` (10), `02.apps/01.main/src/app/pages/99.demo/DemoFormGenerator.tsx` (9), `02.apps/01.main/src/app/pages/99.demo/DemoRelatedItem.tsx` (9), `commons/func-config/func-config.ts` (9), `commons/services/workflow/index.ts` (9), `commons/services/rfa-servicebase.ts` (8), `pages/00.layouts/HeaderIpad.tsx` (8), `pages/03.report/09.legal/02.CheckerReportCard.tsx` (8), `commons/components/common-actions/add-button/add-button.tsx` (7), `commons/components/common-actions/add-link-button/add-link-button.tsx` (7), `commons/services/request-category/request-category.ts` (6), `pages/06.setting/15.data-rooms/01.DataRoomList.tsx` (6), `commons/components/common-actions/scss/common-button.module.scss` (5), `pages/06.setting/14.e-form/04b.TableDetail.tsx` (5), `01.rfa/index.ts` (4), `commons/services/workflow-permission/02.config/01.json/04.2.IJsonPermissionNameMapValue.ts` (4), `commons/services/workflow-permission/11.condition/01.json/02.ConditionType.ts` (4), `pages/08.workflow-config/06.ButtonWorkflowConfig.tsx` (4), `pages/08.workflow-config/07.UsedByDepartmentAndUserGroup.tsx` (4), `pages/03.report/04.request-status/04.PieChart.tsx` (4), `commons/services/meeting-room/meeting-room.ts` (3), `pages/00.layouts/client-logo/client-logo.module.scss` (3), `commons/components/comment/RFACommentBox.tsx` (2), `commons/components/common-actions/list-filter-icon/list-filter-icon.tsx` (2), `pages/01.rfa/03.rfa-mobile-detail/index.tsx` (2), `pages/03.report/09.legal/04.LegalTasksFilterForm.tsx` (2), `pages/03.report/08.stamp/02.StampReportFilterForm.tsx` (2), `commons/components/activity-logs/ActivityLogs.tsx` (1), `pages/01.rfa/03.rfa-mobile-detail/02.Title.tsx` (1), `pages/11.ipad-version/02.Report/ReportRequestStatus.tsx` (1), `pages/11.ipad-version/02.Report/ReportStamp.tsx` (1), `pages/14.carbooking/03.all/ImportICS.tsx` (1), `pages/15.meeting-room/01.list/ImportICS.tsx` (1), `commons/services/workflow-permission/11.condition/03.class-object/04.default/87.RunningRequestToCancelConditionDefault.ts` (0)


### Phụ lục: các file diff còn lại chưa đọc sâu (>60 token), kèm khác biệt API/quyền tự động

Danh sách theo thứ tự lệch giảm dần; cột "svc/quyền" là dịch chuyển điểm gọi service/AppSettingCode/PermissionType (v35:... = chỉ có ở v35; v4:... = chỉ có ở v4). Rỗng nghĩa là không có khác biệt ở các loại này (khác biệt chủ yếu UI/chuỗi/format). Chưa đọc sâu.

| file (v4) | token lệch | svc/quyền |
|---|---|---|
| `pages/01.rfa/01.rfa-detail/00.RFADetail.tsx` (moved-name) | 13841 | v35:departmentService.paginate, formTemplateService.paginate, requestTypeService.paginate, workflowService.breakPermissionAfterStartWorkflow ; v4:commentService.getCount, departmentService.findAll, driverService.checkExistsDriver, eFormService.findAll ; v35:PublishingStatus.CLOSED ; v4:ASC.ALLOW_EMPTY_APPROVER_FROM_STEP2, ASC.AR |
| `commons/components/WorkflowAction/WorkflowActionModal.tsx` | 13294 | v35:principalService.paginate, requestService.shareOutside, workflowTasksService.paginate ; v4:eFormService.findAll, principalService.findAll, requestService.fieldsGetByIdKeys, requestService.populateGetByIdKeys ; v4:ASC.ALLOW_EMPTY_APPROVER_FROM_STEP2, ASC.AUTO_APPROVE_WHEN_APPROVER_IS_REQUESTER_DESCRIPTION, ASC.DISABLE_STEP_CO |
| `pages/06.setting/12.request-type/06.RequestTypeDetail/01.RequestTypeDetail.tsx` (moved-name) | 11106 | v35:departmentService.paginate, requestCategoryService.paginate ; v4:departmentService.findAll, principalService.findAll, principalService.populateKeys, requestCategoryService.findAll ; v35:PublishingStatus.ARCHIVED, PublishingStatus.PUBLISHED, RfaOtherStep.Started, RfaStatus.RequestToUpdate ; v4:RfaStatus.Rejected |
| `pages/06.setting/01.org-chart/01.OrgChart.tsx` | 10567 | v35:departmentService.checkDepartmentHaveUsers, departmentService.getAllHigherCode, departmentService.getAllUserInDepartmentsRecursion, departmentService.getCurrentDepartmentAndChilds ; v4:departmentService.activeDepartment, departmentService.checkCanDeactiveDepartment, departmentService.checkCanDeleteDepartment, departmentServi |
| `pages/01.rfa/01.rfa-detail/03.rfa-detail-parts/01.BriefAndTabs.tsx` (moved-name) | 8383 | v35:appSettingService.getValueByKey, assignmentService.isAssingedToOfAssignment, delegateService.checkOriginalApprover, principalService.getByIdsUser ; v4:departmentService.getById, requestService.baseToEformConfig ; v35:ASC.ENABLE_EDIT_PERFORMER, ASC.HIDDEN_AUTHORIZE_ASSIGNTO, ASC.SHOW_AUTHORIZE_ASSIGNEDTO, ASC.SHOW_AUTHORIZE_A |
| `pages/02.todo/01.RFATodoList.tsx` | 7831 | v35:requestService.getById, workflowTasksService.exportExcelTaskActive, workflowTasksService.exportExcelTodo ; v4:requestService.changePaymentStatus, requestService.getSelectFieldById ; v35:ASC.ACTIVE_CHECKBOX_TODO, ASC.LIMIT_MONTH_EXPORT_TODO ; v4:ASC.ENABLE_TODO_APPROVE_MULTIPLE, ASC.SHOW_TABLE_CHECKBOX_FOR_PATHS, RfaStatus.Re |
| `pages/06.setting/04.groups/02.GroupDetail.tsx` | 7065 | v35:departmentService.paginate, groupsService.add, groupsService.getById, groupsService.paginate ; v4:groupsService.addOrUpdateGroup, groupsService.addUsersToGroups, groupsService.getCount, referenceDataService.paginate |
| `pages/06.setting/02.workflow/02.WorkflowTemplateDetail.tsx` | 6412 | v35:requestCategoryService.paginate ; v4:requestCategoryService.findAll, requestCategoryService.populateKeys, workflowSettingsService.deletedInTableMongoDB ; v4:RfaStatus.Approved, RfaStatus.Rejected |
| `pages/01.rfa/02.rfa-listing/01.RFAList.tsx` | 6015 | v4:requestService.changePaymentStatus ; v4:ASC.FINISH_WORK_REQUEST_TYPE, ASC.GO_ON_BUSINESS_REQUEST_TYPE, ASC.ON_LEAVE_REQUEST_TYPE, ASC.OT_REQUEST_TYPE |
| `pages/06.setting/05.users/01.UserList.tsx` | 5981 | v35:userService.update ; v4:userService.activeUser, userService.checkCanDeactiveUser, userService.checkCanDeleteUser, userService.convertFilterValue ; v35:ASC.NUMBER_ITEM_PAGE, ASC.SIMPLE_PAGINATION |
| `pages/06.setting/10.workshift/02.WorkShiftDetail.tsx` | 5899 | v35:workshiftService.checkExist |
| `pages/08.workflow-config/02.WorkflowConfigStep.tsx` | 5721 | v4:ASC.ENABLE_INTERNAL_ACCOUNT, ASC.ENABLE_MANAGE_DIGITAL, ASC.ENABLE_VNPAY_ACCOUNT |
| `pages/06.setting/04.groups/01.GroupList.tsx` | 5638 | v35:departmentService.paginate, groupsService.update, userService.paginate ; v4:groupsService.activeGroups, groupsService.checkCanDeactiveGroups, groupsService.checkCanDeleteGroups, groupsService.deactiveGroups ; v35:ASC.NUMBER_ITEM_PAGE, ASC.SIMPLE_PAGINATION |
| `commons/components/svgicons/svg-icons.tsx` | 5445 |  |
| `commons/services/workflow-rule/workflow-rule-service.ts` | 5195 | v4:departmentService.findAll, departmentService.getAllParentCode, departmentService.getById, principalService.findAll |
| `pages/08.workflow-config/03.1.WorkflowConfigStepPO.tsx` | 4978 | v4:principalService.findAll, principalService.paginate ; v4:ASC.ALLOW_EMPTY_APPROVER_FROM_STEP2, ASC.ENABLE_APPROVAL_DEPARTMENTS_IN_WORKFLOW_TAB |
| `pages/09.workflow-stage/99.WorkflowStage.tsx` | 4964 | v4:activityLogService.log, principalService.paginate, workflowService.copyStep ; v4:ASC.NUMBER_OF_STEPS_TAKEN, RFAActivityType.DownloadAttachmentWorkflow |
| `pages/06.setting/12.request-type/00.RequestTypeList.tsx` | 3985 | v35:requestTypeService.paginate, requestTypeService.populateKeys, requestTypeService.update ; v4:requestService.getCount, requestTypeService.activeRequestType, requestTypeService.deactiveRequestType, requestTypeService.deleteRequestType |
| `pages/00.layouts/Sidebar.tsx` | 3878 | v4:sidebarConfigService.paginate ; v35:PT.ManageOrganizationList ; v4:ASC.DISABLE_ACTIVITY_LOG_IN_SIDEBAR_SETTING, ASC.ENABLE_REALTIME_LIST_RELOAD, ASC.ENABLE_RFA_SEARCH, ASC.LEFT_NAV_MENU_ITEM_SELECTED_COLOR |
| `pages/06.setting/06.roles/01.RoleList.tsx` | 3699 | v35:roleService.paginate, roleService.update ; v4:roleService.getAllRoles, roleService.removeRoles ; v4:ASC.NUMBER_ITEM_PAGE |
| `pages/08.workflow-config/03.2.WorkflowConfigStepSetting.tsx` | 2977 | v35:ASC.ENABLE_CONFIG_EFORM_MODAL_ACTION_RFA ; v4:AppSettingCodeRFA.ENABLE_ECM_SETTINGS |
| `pages/06.setting/18.bilingual/03.BilingualImportExcelModal.tsx` | 2837 | v35:i18nService.importExcel ; v4:i18nService.compareDataImport, i18nService.importExcelDataI18n ; v4:ASC.INDEX_ROW_NEED_IMPORT_I18NS |
| `commons/services/request/request-service.ts` | 2607 | v35:appSettingService.getValueByKey ; v4:activityLogService.paginate, eFormService.findAll, fileService.getBuffer ; v4:ASC.ENABLE_EXPORT_RFA_JOB_TITLE, ASC.EXPORT_E_FORM_FOLLOW_UUID, ASC.FILTER_STEP_UUID_EXPORT_EFORM, ASC.PADDING_BOTTOM_IN_EXPORT_HISTORY_APPROVAL_RFA ; v4:/getById, /share-to-related-items, /update-position-sign |
| `pages/06.setting/17.handover/01.HandoverList.tsx` | 2502 | v35:handOverService.paginate, handOverService.update ; v4:handOverService.getFromUsers, handOverService.getList ; v4:PT.ManageHandOver |
| `pages/07.search/01.SearchList.tsx` | 2457 | v4:exportDataService.add ; v4:ASC.LIMIT_COUNT_EXPORT_EXCEL, RfaStatus.RequestToUpdate |
| `pages/00.layouts/Header.tsx` | 2350 | v35:userService.getDocsManual, userService.removeDocsManual ; v4:fileService.upload ; v35:ASC.HIDE_QUICK_SEARCH ; v4:AppSettingCodeRFA.NOTIFY_EXCHANGE_TAB_MENTION_ONLY ; v4:/data |
| `pages/06.setting/14.e-form/02.EformDetail.tsx` | 2300 | v4:formTemplateService.deletedInTableMongoDB, formTemplateService.populateKeys, requestService.getCount ; v4:RfaStatus.Approved, RfaStatus.Rejected |
| `commons/services/report/report-service.ts` | 2158 |  |
| `pages/08.workflow-config/08.SettingAddStep.tsx` | 2089 | v4:ASC.ENABLE_INTERNAL_ACCOUNT, ASC.ENABLE_MANAGE_DIGITAL, ASC.ENABLE_VNPAY_ACCOUNT |
| `pages/08.workflow-config/01.WorkflowConfig.tsx` | 2067 | v35:eFormService.paginate ; v4:departmentService.findAll, eFormService.findAll, principalService.findAll ; v4:ASC.ALLOW_EMPTY_APPROVER_FROM_STEP2 |
| `pages/06.setting/18.bilingual/01.BilingualList.tsx` | 2054 |  |
| `pages/06.setting/16.app-settings/02.AppSettingsDetail.tsx` | 2053 |  |
| `pages/06.setting/06.roles/02.RoleDetail.tsx` | 1955 | v35:roleService.populateKeys ; v4:roleService.paginate ; v4:PT.ViewAllBusinessTripReport, PT.ViewAllKPIEvaluationReport, PT.ViewAllWorkConfirmationReport, PT.ViewITTicketReport |
| `pages/01.rfa/02.rfa-listing/04.ExportExcelButton.tsx` | 1924 | v4:exportDataService.add, principalService.findAll ; v4:ASC.LIMIT_COUNT_EXPORT_EXCEL |
| `pages/08.workflow-config/05.StepJumpSetting.tsx` | 1901 |  |
| `pages/01.rfa/01.rfa-detail/02.WorkflowDetail.tsx` (moved-name) | 1825 | v4:userService.getById, workflowService.loadWorkflowTask ; v4:PT.AdminRFA |
| `pages/06.setting/02.workflow/03.GeneralTab.tsx` (moved-name) | 1824 | v35:userService.paginate |
| `pages/08.workflow-config/11.SettingCreateACopyModal.tsx` | 1771 |  |
| `pages/01.rfa/quick-filter/QuickFilter.tsx` | 1702 | v35:requestTypeService.paginate ; v4:requestCategoryService.findAll, requestTypeService.findAll ; v4:AppSettingCodeRFA.LIST_PAGE_HIDDEN_CATEGORY, AppSettingCodeRFA.LIST_PAGE_HIDDEN_KEY_WORD, AppSettingCodeRFA.LIST_PAGE_HIDDEN_REQUESTED_DEPARTMENT, AppSettingCodeRFA.LIST_PAGE_HIDDEN_REQUESTED_STATUS |
| `pages/01.rfa/01.rfa-detail/98.other-modals/SharedModal.tsx` (moved-name) | 1694 | v35:principalService.populateKeys ; v4:requestService.shareToRelatedItems ; v35:ASC.RFA_LINK_DETAIL_TEMPLATE |
| `commons/services/workflow-permission/01.core/02.class-object/02.WorkflowStepConfig.ts` | 1608 |  |
| `pages/03.report/ReportWrapper.tsx` | 1560 | v4:PT.ViewAllBusinessTripReport, PT.ViewAllITTicketReport, PT.ViewAllKPIEvaluationReport, PT.ViewAllWorkConfirmationReport |
| `pages/05.dashboard/Dashboard.tsx` | 1434 | v35:ASC.OLD_DASHBOARD_RFA, RfaStatus.Cancelled, RfaStatus.Rejected, RfaStatus.Returned ; v4:ASC.DASHBOARD_RFA_VERSION, AppSettingCodeRFA.HIDE_DASHBOARD_UPCOMING_BOX |
| `pages/06.setting/07.document-template/02.DocumentTemplateDetail.tsx` | 1345 | v35:departmentService.paginate |
| `pages/14.carbooking/01.settings/01.list/CarDetail.tsx` | 1338 | v4:driverService.paginate, fileService.getBuffer, referenceDataService.paginate ; v35:/data/CarImages |
| `pages/06.setting/12.request-type/request-type.module.scss` | 1311 |  |
| `pages/06.setting/16.app-settings/01.AppSettingsList.tsx` | 1287 | v35:appSettingService.populateKeys ; v35:ASC.SIMPLE_PAGINATION_IN_REPORT ; v4:ASC.SIMPLE_PAGINATION |
| `pages/01.rfa/03.rfa-mobile-detail/00.RFAMobileDetail.tsx` | 1170 | v4:workflowService.breakPermissionAfterStartWorkflow, workflowService.sendEmailAfterStartWorkflow ; v35:TaskStatus.COMPLETED, TaskStatus.DRAFT ; v4:PT.AdminRFA |
| `pages/01.rfa/quick-filter/quick-filter.module.scss` | 1119 |  |
| `pages/09.workflow-stage/01.WorkflowStageDetailTask.tsx` | 1013 | v4:RfaStatus.RequestToUpdate |
| `pages/01.rfa/01.rfa-detail/04.rfa-action-bar/RFADetailButtons.tsx` (moved-name) | 1012 |  |
| `pages/06.setting/10.workshift/workshift.module.scss` | 971 |  |
| `pages/01.rfa/03.rfa-mobile-detail/03.ButtonAction.tsx` | 952 | v35:workflowActionsService.recallWorkflow ; v4:workflowService.breakPermissionAfterStartWorkflow, workflowService.sendEmailAfterStartWorkflow |
| `commons/constants/index.tsx` | 933 | v4:/rfa/config/onleave, /rfa/my/rest, /rfa/report/report-business-trip, /rfa/report/report-it-ticket |
| `pages/06.setting/20.reference-data/02.ReferenceDataDetail.tsx` | 880 | v35:userService.add, userService.update ; v4:referenceDataService.add, referenceDataService.findOne, referenceDataService.update |
| `pages/03.report/06.rfa-type-and-arising/RFAAraisingReport.tsx` | 849 | v4:reportService.exportArisingReport |
| `pages/06.setting/14.e-form/04.FieldDetail.tsx` | 844 |  |
| `commons/services/meeting-request/meeting-request-service.ts` | 843 |  |
| `pages/06.setting/08.business-rules/02.WorkflowRuleDetail.tsx` | 833 |  |
| `pages/06.setting/11.workflow-email/01.WorkflowEmailList.tsx` | 830 | v4:ASC.NUMBER_ITEM_PAGE |
| `commons/components/meeting-custom/MeetingTimeRange.tsx` | 825 | v4:meetingRequestService.getTextInfoRepeat, meetingRequestService.getWeekOfMonth |
| `commons/services/hand-over/hand-over-service.ts` | 818 |  |
| `pages/12.signature/01.SignatureListModal.tsx` | 808 | v35:digiSignAccountService.removeSignature ; v4:digiSignAccountImageService.updateSignAccountImage, userService.updateDigiSignatures ; v35:ASC.HISTORY_SIGN_REGISTRATION_FORM |
| `pages/03.report/06.rfa-type-and-arising/ArisingTypeReport.tsx` | 778 | v4:reportService.exportRequestTypeReport |
| `pages/08.workflow-config/workflow-config.module.scss` | 774 |  |
| `pages/03.report/02.sla-violated/01.SLAViolatedList.tsx` | 758 | v4:reportService.exportSLAViolatedReport |
| `pages/01.rfa/02.rfa-listing/03.ExportByType.tsx` | 738 | v4:ASC.FINISH_WORK_REQUEST_TYPE, ASC.SHOW_COLUMN_ON_LEAVE |
| `commons/services/activity-log/activity-log.service.ts` | 709 | v4:RFAActivityType.CreateRequest, RFAActivityType.UpdateRequest |
| `commons/components/scss/common-list.module.scss` | 693 |  |
| `pages/06.setting/14.e-form/eform-setting.module.scss` | 682 |  |
| `pages/03.report/02.sla-violated/02.SLAViolatedListFilterForm.tsx` | 655 |  |
| `RFA.tsx` | 653 | v35:PT.ManageGroup, PT.ManageOrganizationStructure, PT.ManageUser ; v4:PT.CanAccessHandOver, PT.ManageDataRoom, PT.ManageOnLeave, PT.ViewAllITTicketReport |
| `pages/06.setting/20.reference-data/RefenrenceExportExcel.tsx` | 634 | v4:userService.removeVietnameseTones |
| `pages/03.report/01.sla-summary/SLASummaryReport.tsx` | 627 | v4:reportService.exportSLASummaryReport |
| `pages/09.workflow-stage/styles.module.scss` | 623 |  |
| `commons/components/car-booking/DescriptionCard.tsx` | 620 | v4:fileService.getBuffer ; v4:ASC.DISABLED_ADD_TIME, ASC.DISABLE_BUTTON_HISTORY_CAR_DETAIL |
| `pages/03.report/13.rfa-control/01.FaControlSheet.tsx` (moved-name) | 601 | v4:reportService.exportFaControlSheet |
| `pages/03.report/00.common/00.Resource.tsx` | 595 |  |
| `pages/06.setting/13.request-category/01.ReoderCategoryListModal.tsx` | 573 |  |
| `pages/12.signature/03.CreateSignatureModal.tsx` | 561 | v4:fileService.upload ; v4:/data |
| `pages/06.setting/18.bilingual/02.BilingualDetail.tsx` | 549 |  |
| `pages/06.setting/12.request-type/03.document-template-list/DocumentTemplateList.tsx` | 541 | v4:proposalDocumentTemplateService.findAll |
| `pages/03.report/04.request-status/02.StatusReportFilterForm.tsx` (moved-name) | 540 |  |
| `pages/06.setting/12.request-type/04.export-template-list/ExportTemplateList.tsx` | 537 |  |
| `pages/06.setting/10.workshift/03.WorkShiftExeptions.tsx` | 536 |  |
| `pages/06.setting/11.workflow-email/02.WorkflowEmailModal.tsx` | 528 |  |
| `pages/14.carbooking/05.reports/report-processing-status/ReportProcessingStatus.tsx` | 528 |  |
| `pages/06.setting/08.business-rules/workflow-rule.module.scss` | 522 |  |
| `pages/14.carbooking/05.reports/BookingReport.tsx` | 487 | v4:ASC.ENABLE_REPORTS_CAR_BOOKING |
| `pages/06.setting/12.request-type/02.e-forms/EFormList.tsx` | 471 | v35:formTemplateService.paginate, requestTypeService.populateKeys, requestTypeService.update ; v4:formTemplateService.findAll |
| `pages/00.layouts/client-logo/ClientLogo.tsx` | 459 | v4:PT.AccessAdminPage |
| `commons/services/workflow-permission/01.core/01.json/01.IJsonWorkflowConfig.ts` | 455 |  |
| `pages/08.workflow-config/04.WorkflowConfigPermission.tsx` | 452 | v4:PermissionNames.CONFIG_STEP_WHEN_RESUBMIT |
| `pages/08.workflow-config/10.ConfigEformActionModal.tsx` | 451 |  |
| `pages/12.signature/02.SignatureMenuItem.tsx` | 450 | v4:fileService.getBuffer |
| `commons/components/meeting-custom/MeetingRepeatModal.tsx` | 447 | v4:meetingRequestService.getTextDayOfWeek, meetingRequestService.getTextWeekOfMonth, meetingRequestService.getWeekOfMonth |
| `pages/01.rfa/01.rfa-detail/07.rfa-history-tab/activity-component/01.ActivityRFADetail.tsx` (moved-name) | 446 |  |
| `pages/14.carbooking/01.settings/01.list/CarList.tsx` | 441 | v4:fileService.getBuffer |
| `pages/06.setting/02.workflow/workflow-template.module.scss` | 414 |  |
| `pages/06.setting/12.request-type/01.ReoderRequestTypeListModal.tsx` | 412 |  |
| `pages/06.setting/12.request-type/00.RequestTypeListFilter.tsx` | 401 |  |
| `pages/15.meeting-room/02.settings/01.create/MeetingRoomCreateModal.tsx` | 399 | v4:fileService.upload ; v4:/data |
| `pages/06.setting/18.bilingual/Bilingual.module.scss` | 380 |  |
| `commons/components/car-booking/CarCard.tsx` | 344 | v4:fileService.getBuffer |
| `commons/components/car-booking/CarPicker.tsx` | 328 |  |
| `pages/03.report/07.task-status/02.TaskStatusReportFilterForm.tsx` (moved-name) | 320 |  |
| `pages/03.report/07.task-status/01.TaskStatusReport.tsx` (moved-name) | 311 |  |
| `commons/func-config/config.ts` | 303 |  |
| `pages/14.carbooking/05.reports/report-processing-status/ReportProcessingStatusFilterForm.tsx` | 297 |  |
| `pages/06.setting/12.request-type/05.auto-cancel-setting/02.AutoCancelDetail.tsx` | 295 |  |
| `pages/06.setting/12.request-type/05.auto-cancel-setting/01.AutoCancelList.tsx` | 280 |  |
| `pages/15.meeting-room/04.reports/report-processing-status/ReportProcessingStatus.tsx` | 280 |  |
| `commons/components/comment/RFANewComment.tsx` | 275 | v35:commentService.paginate, principalService.paginate ; v4:commentService.findAll, commentService.getCount, principalService.findAll |
| `pages/03.report/04.request-status/01.StatusReport.tsx` (moved-name) | 274 |  |
| `pages/14.carbooking/03.all/BookingAll.tsx` | 271 |  |
| `pages/01.rfa/01.rfa-detail/97.rfa-card-custom/ShareCard.tsx` (moved-name) | 266 | v35:principalService.paginate, principalService.populateKeys ; v4:principalService.findAll |
| `pages/01.rfa/01.rfa-detail/07.rfa-history-tab/RFATabHistoryDetail.tsx` (moved-name) | 254 | v4:RFAActivityType.CHANGE_REQUESTER |
| `commons/components/car-booking/ModalCarPicker.tsx` | 245 | v4:RfaStatus.Cancelled |
| `pages/01.rfa/02.rfa-listing/02.RFAListFilterForm.tsx` | 244 |  |
| `commons/misc/const.ts` | 227 | v35:PT.TMSAuthorizationAddAssignment ; v4:PT.AccessAdminPage, PT.AdminRFA, PT.CanAccessHandOver, PT.ManageOnLeave |
| `pages/01.rfa/01.rfa-detail/01.DetailWithoutPermission.tsx` (moved-name) | 220 |  |
| `commons/services/form-template/form-template-service.ts` | 212 |  |
| `pages/02.todo/02.RFATodoFilterForm.tsx` | 209 |  |
| `pages/01.rfa/01.rfa-detail/07.rfa-history-tab/activity-component/02.ActivityLogItemFieldNormal.tsx` (moved-name) | 203 |  |
| `pages/07.search/02.SearchListFilterForm.tsx` | 199 |  |
| `commons/components/car-booking/FilterCar.tsx` | 195 |  |
| `commons/services/workflow-permission/01.core/02.class-object/01.WorkflowConfig.ts` | 193 |  |
| `commons/services/request-type/request-type-service.ts` | 192 |  |
| `pages/01.rfa/01.rfa-detail/06.rfa-related-items/RelatedItemDetail.tsx` (moved-name) | 191 |  |
| `commons/components/custom-choice/ReferenceData.tsx` | 188 |  |
| `commons/components/common-actions/delete-link-button12/delete-link-button12.tsx` | 185 |  |
| `commons/components/rfa-status-render/RFAStatus.Render.tsx` | 182 |  |
| `pages/01.rfa/01.rfa-detail/98.other-modals/ExternalShareModal.tsx` (moved-name) | 181 |  |
| `pages/01.rfa/01.rfa-detail/workflowdetail.module.scss` (moved-name) | 178 |  |
| `commons/components/paragraph-ellipsis/ParagraphEllipsis.tsx` (moved-name) | 173 | v4:ASC.COLOR_AUTO_APPROVE_DUPLICATED_TASK |
| `pages/01.rfa/01.rfa-detail/99.RFAFormWrapper.tsx` (moved-name) | 171 | v4:ASC.POPULATE_FIELD_RFA |
| `commons/services/workflow-setting/workflow-settings-service.ts` | 170 |  |
| `commons/services/request-category/request-category-service.ts` | 166 |  |
| `pages/01.rfa/01.rfa-detail/98.other-modals/ShowURLModal.tsx` (moved-name) | 165 | v4:requestService.getSelectFieldById |
| `pages/15.meeting-room/01.list/MeetingRoomList.tsx` | 162 | v4:eFormService.paginate |
| `commons/services/request-type/request-type.ts` | 160 |  |
| `pages/06.setting/07.document-template/DocIcon.tsx` | 158 |  |
| `pages/14.carbooking/Sidebar.tsx` | 158 | v4:ASC.DISABLE_SIDEBAR_MEETINGROOM |
| `pages/06.setting/10.workshift/01.WorkShiftListFilterForm.tsx` | 156 |  |
| `pages/01.rfa/01.rfa-detail/98.other-modals/shared-requests-modal/ShareRequestsModal.tsx` (moved-name) | 154 |  |
| `App.tsx` | 145 | v4:ASC.IS_BLOCK_MOBILE |
| `commons/services/proposal-document-template/proposal-document-template-service.ts` | 143 |  |
| `commons/components/file-preview/PreviewDocument.tsx` | 142 | v4:ASC.SP_URL |
| `pages/00.layouts/common.module.scss` | 141 |  |
| `pages/06.setting/08.business-rules/03.WorkflowRuleChoiceField.tsx` | 140 |  |
| `pages/06.setting/12.request-type/02.e-forms/eform-list.module.scss` | 139 |  |
| `pages/03.report/04.request-status/03.RequestStatusChart.tsx` (moved-name) | 135 |  |
| `pages/01.rfa/01.rfa-detail/08.digital-sign/QuickSign.tsx` (moved-name) | 128 |  |
| `commons/components/file-preview/FilePreview.tsx` | 123 |  |
| `commons/services/workflow-task/workflow-task-service.ts` | 123 |  |
| `pages/11.ipad-version/03.Lists/RFAListTPBank.tsx` | 120 |  |
| `pages/01.rfa/01.rfa-detail/98.other-modals/UploadDataroom.tsx` (moved-name) | 120 |  |
| `pages/01.rfa/01.rfa-detail/98.other-modals/stamp-modal/StampModal.tsx` (moved-name) | 117 | v4:workflowService.breakPermissionAfterActionWorkflow |
| `pages/06.setting/20.reference-data/03.ReferenceImportExcel.tsx` | 116 |  |
| `commons/services/workflow-actions/workflow-actions-service.ts` | 109 |  |
| `commons/services/workflow/workflow-service.ts` | 103 |  |
| `commons/services/workflow-permission/11.condition/04.factory/14.DefaultConditionFactory.ts` | 102 |  |
| `commons/services/car/car.ts` | 100 |  |
| `pages/11.ipad-version/03.Lists/RFATodoListTPBank.tsx` | 98 |  |
| `pages/09.workflow-stage/02.WorkflowStageConfig.tsx` | 95 |  |
| `pages/15.meeting-room/MeetingRoomRoutes.tsx` | 95 |  |
| `pages/09.workflow-stage/05.WorkflowStageTime.tsx` | 93 |  |
| `pages/15.meeting-room/04.reports/report-evaluation/ReportEvaluation.tsx` | 93 |  |
| `pages/14.carbooking/01.settings/Sidebar.tsx` | 91 |  |
| `pages/50.dms/01.document-detail/01.DocumentDetail.tsx` | 91 |  |
| `pages/01.rfa/01.rfa-detail/06.rfa-related-items/RFARelatedItems.tsx` (moved-name) | 85 |  |
| `pages/02.todo/05.RFATodoActiveList.tsx` | 84 |  |
| `pages/14.carbooking/02.requests/BookingRequest.tsx` | 84 |  |
| `pages/15.meeting-room/04.reports/report-processing-status/ReportProcessingStatusFilterForm.tsx` | 83 |  |
| `pages/01.rfa/01.rfa-detail/98.other-modals/BugReportModal.tsx` (moved-name) | 80 |  |
| `pages/06.setting/17.handover/02.HandoverModal.tsx` | 78 |  |
| `pages/15.meeting-room/04.reports/report-meeting/ReportMeeting.tsx` | 77 |  |
| `commons/components/car-booking/IconCarBooking.tsx` | 75 |  |
| `commons/services/workflow-task/workflow-task.ts` | 75 |  |
| `pages/11.ipad-version/01.Table/TableRequestClose.tsx` | 75 |  |
| `pages/01.rfa/01.rfa-detail/98.other-modals/TransferModal.tsx` (moved-name) | 75 |  |
| `pages/00.layouts/filterForm.module.scss` | 72 |  |
| `pages/14.carbooking/05.reports/report-schedule/ReportSchedule.tsx` | 72 |  |
| `pages/50.dms/01.document-detail/99.DMSFormWrapper.tsx` | 71 |  |
| `pages/14.carbooking/01.settings/01.list/CarListFilterForm.tsx` | 69 |  |
| `pages/11.ipad-version/01.Table/TableRequestActive.tsx` | 67 |  |
| `pages/15.meeting-room/MeetingRoomSidebar.tsx` | 66 |  |
| `pages/01.rfa/01.rfa-detail/98.other-modals/HandoverDocumentModal.tsx` (moved-name) | 66 |  |
| `commons/components/common-actions/import-data-button/import-data-button.tsx` | 65 |  |
| `commons/services/workflow-permission/03.permissions/03.PermissionData.ts` | 65 |  |
| `pages/06.setting/15.data-rooms/02.DataRoomDetail.tsx` | 65 |  |
| `commons/services/listing-config/listing-config.ts` | 63 |  |
| `pages/06.setting/03.Organization/02.OrganizationDetail.tsx` | 63 |  |

---

## frontend-admin

Quy ước đường dẫn: v35 = `ngo-frontend/...` (nhánh deploy/doji); v4 = `frontend-admin/...` (v2.0.16). CSV có 18 file `diff` và 96 file `only-v4` (tổng 114 dòng, đã xử lý đủ).

### Tóm tắt
- **Bản chất lệch**: `frontend-admin` của v4 KHÔNG phải bản nâng cấp của monorepo v35. Nó là app tách riêng "Trung tâm quản trị": workspaces chỉ gồm `01.libs/04.home`, `01.libs/07.admin`, `02.apps/*` (v35 gồm `01.libs/*` = core, rfa, dms, am, home, tvtl, tvtl-tt). `App.tsx` của main v4 chỉ còn route `/home/*` và `/admin/*`; mọi route khác redirect về `/home`.
- **Trang quản trị v35 nằm ở đâu**: v35 không có lib `admin`. Org-chart / groups / users nằm trong `01.libs/01.rfa/src/pages/06.setting/{01.org-chart,04.groups,05.users}` (khoảng 6.000 dòng cho 3 nhóm này). v4 viết lại thành `07.admin` (khoảng 14.800 dòng, đổi tên và tách file). Slice frontend-rfa phải đối chiếu; ở đây chỉ ghi ánh xạ, CHƯA so từng dòng.
- **Home (04.home) đổi hành vi**: v4 bỏ banner nền và danh sách app dạng flex, thay bằng lưới Ant `Row/Col`; thêm ẩn/hiện thẻ theo `HIDDEN_HOME` và theo quyền `AccessAdminPage` (thẻ `KEY === 'ADMIN'`); thêm icon bánh răng Thiết lập ở Header khi có quyền quản trị.
- **Home v4 thêm hằng số/công tắc**: `AppHomeConfig`, `APP_SETTINGS_CODE_HOME`, `PermissionTypeECM`, `HOME_URLS`, `AppSettingCodeAdmin` (USER_HIDDEN_FIELDS, ENABLE_MAIN_PERNR, ENABLE_BRANCH_FIELD, DISABLE_SHAREPOINT, HIDE_GROUP_MANUAL_CREATED...). Phần lớn là công tắc app-setting, là mô hình tốt cho việc gộp khách.
- **Logic Doji nằm trong file dùng chung, không có cờ** ở `04.home` v35: `HeaderOption2.tsx` (icon `dojiTopBarIcon`), `ContentOption2.tsx` (chữ cứng "doji office", đoạn bản quyền cứng, thẻ đếm số lượng gọi API), `Icon.tsx` (`dojiTopBarIcon`). v4 gỡ phần đếm số lượng; merge theo v4 sẽ mất tính năng của Doji.
- **Mất khi merge nếu lấy nguyên v4**: route `/rfa /dms /tasks /tvtl /tt-tvtl /view-document /test /form-generator`, redirect mở văn bản DMS (`DMSConfigLinkUrl`), Outlook Add-in (`AppOfficeAddin`), OnPrem (`GET_TOKEN_URL`), script build/serve của nhiều khách (doji, tnt, vin, shb, thaco, casper, namlong, gtel, tthomes...). Đây là hệ quả của việc tách repo; cần chốt kiến trúc (monorepo hay tách) TRƯỚC khi merge code.
- **Đổi biến môi trường**: `vite.config.ts` v4 đổi `VITE_BACKEND_API` thành `VITE_BACKEND_API_CORE` (bắt buộc), thêm `VITE_BACKEND_API_{AM,DMS,RFA,TVTL,TVTLTT}`, `VITE_SITE_URL`, `VITE_NO_PREPARE_SP`, `VITE_APP_URL`. Các file `env/*` của khách v35 sẽ không qua validate Joi của v4 nếu không đổi tên biến.
- **Core không có trong repo v4**: `scripts/copyCore.js` chép `node_modules/@ngo/core` (devDependency `@ngo/core` 2.2.50) vào `01.libs/01.core` trước build. Core v35 (có thể đã chỉnh theo khách) sẽ bị ghi đè bằng core đóng gói. Thuộc slice frontend-core, ghi chú ở đây để không bỏ sót.

### Rủi ro cao cần xử lý trước

| File | Vấn đề | Đề xuất |
|---|---|---|
| `04.home/.../03.HomeContentOption2/ContentOption2.tsx` | v35 (Doji) gọi `axios.post` tới `CAT[].URL` với header `fx-authorization` để lấy số đếm (`FIELDCOUNT`) và hiện badge đỏ trên thẻ app (tối đa "99+"); click dùng `onClick` của React (comment trong code v35 nói rõ lý do: tránh race condition của `getElementById`). v4 bỏ badge, quay lại gán `.onclick` bằng `getElementById`, đổi layout thành danh sách dọc. Chữ "doji office" và đoạn bản quyền cứng nằm trong file này (v35). | Giữ bản v35 làm gốc; thêm cờ app-setting bật badge; đưa chữ "doji office" và đoạn bản quyền ra setting. Không lấy bản v4. |
| `04.home/.../02.headerOption2/HeaderOption2.tsx`, `commons/components/icons/Icon.tsx` | `dojiTopBarIcon` cứng trong layout/icon dùng chung (cả hai bản). | Chuyển logo sang app-setting (v4 đã có `ECM_SET_LOGO`, `ADMIN_SET_LOGO_SVG`), bỏ icon cứng. |
| `04.home/.../logo/Logo.tsx` | v35 lấy logo từ SharePoint `${sp.webUrl}/Logo/logo.png`, có nút mobile menu, màu từ `HOME.TOP_BAR_COLOR`. v4 bỏ hết, dùng `ECM_SET_LOGO`/SVG mặc định + tiêu đề "Trung tâm quản trị". Khách Doji mất logo SharePoint và menu mobile. | Thêm cờ chọn kiểu logo; giữ cả hai cách. |
| `04.home/.../01.header/Header.tsx` | Phân quyền không khớp: icon Thiết lập hiện khi `isSystemAdmin` hoặc có một trong `ManageOrganizationList/ManageUser/ManageGroup/ManageRole`, nhưng route `/admin/*` ở main chỉ mount khi có `AccessAdminPage` (hoặc SysAdmin) và thẻ ADMIN ở Content cũng yêu cầu `AccessAdminPage`. Người có `ManageUser` mà không có `AccessAdminPage` sẽ thấy icon nhưng bị redirect về `/home`. | Thống nhất một điều kiện quyền cho cả Header, Content và route. |
| `04.home/src/App.tsx` | v4 bắt buộc setting `HOME` parse được JSON, nếu không hiện màn "Lỗi Cấu Hình Hệ Thống"; set `document.title`; luôn `!h-full`. v35 vẫn render dù `HOME` rỗng. | Giữ hướng v4 nhưng kiểm tra mọi khách (kể cả Doji) có `HOME` hợp lệ trước khi bật. |
| `02.apps/01.main/src/app/App.tsx` | v4 mất toàn bộ route nghiệp vụ và logic redirect mặc định (`NAVIGATE_TO_HOME`, `TVTL_TL_MUON_LINK_DETAIL_TEMPLATE`, mặc định `/rfa/dashboard`). | Nếu hợp nhất vào monorepo: thêm route `/admin/*` vào App v35, giữ nguyên redirect cũ. Không thay file v35 bằng v4. |
| `02.apps/01.main/src/index.tsx` | v4 bỏ xử lý link DMS (`DMSConfigLinkUrl.URL`, `URL_REDIRECT`, làm sạch `OR=OWA-NT-Mail`), bỏ Outlook Add-in và comment `OnPrem`; thay bằng xoá param `CT/OR/CID` rồi `replaceState`. | Giữ khối DMS/Add-in của v35, cộng thêm đoạn dọn param của v4. Test lại link mở văn bản từ email. |
| `02.apps/01.main/vite.config.ts` | Đổi env bắt buộc `VITE_BACKEND_API` thành `VITE_BACKEND_API_CORE`; bỏ alias rfa/dms/am/tvtl; sửa bug (v35 gọi `html.replace` nhưng bỏ kết quả nên logo loading không được thay; v4 gán lại `html = ...`); đổi điều kiện nhúng script SharePoint từ `VITE_FX_MOBILE !== 'YES'` sang `VITE_GET_TOKEN_URL`. | Lấy bản sửa `html =` của v4. Điều kiện nhúng SharePoint cần chốt lại: khách chạy SharePoint mà không có `GET_TOKEN_URL` có thể mất script SP. Cần bảng map env cũ sang mới. |
| `02.apps/01.main/package.json`, `package.json` | v4 chỉ còn script cho các môi trường khác (thmqa, ntexp, afotech, kdi, pico, sun...), không có doji/tnt/vin...; mọi build gọi `copyCore.js`; `build` xuất `dist/admin.aspx` (v35 là `default.aspx`) nên URL triển khai khác; `cross-env` hạ ^10 xuống ^7; v4 thêm dependency (redux toolkit, oidc, print-js, lottie, teams-js...), bỏ `react-resizable`. | Không ghi đè. Gộp script theo từng khách; kiểm tra `react-resizable` còn được rfa/dms v35 dùng không trước khi bỏ. |
| `07.admin/**` so với `01.rfa/.../06.setting/{01,04,05}` (v35) | Cùng chức năng org-chart/groups/users nhưng hai code base khác nhau. v4 thêm thẻ chữ ký số VNPay/Internal, vai trò người dùng, đổi quản lý trực tiếp, chuyển phòng ban, nhập Excel mới. Phân quyền v4 dùng `canAccessAny` HOẶC `canAccessAnyRFA`. | Chưa so từng dòng ở slice này; cần so riêng với slice frontend-rfa, chốt một nơi sở hữu màn hình (đề xuất `07.admin`) và gỡ bản trùng. Rà quyền theo từng khách. |

### Chi tiết theo chức năng/thư mục

#### 04.home (trang chủ)
| File (dòng chỉ v35/v4) | Loại | v35 so với v4 | Giữ | Rủi ro |
|---|---|---|---|---|
| `src/App.tsx` (3/51) | Tính năng mới + validate | v4: interface `AppHomeConfig`; parse JSON `HOME` bằng `useMemo`, lỗi thì hiện `Result`; set `document.title` theo `HOME_APP_NAME`; luôn `!h-full`. v35 chỉ lấy `enableHomeCustom`/`optionHome`, `!h-full` có điều kiện. | v4 (sau khi kiểm tra khách) | TB |
| `commons/components/logo/Logo.tsx` (105/44) | Refactor + đổi hành vi | Xem bảng rủi ro cao. v4 xoá `ToggleMenuMobile`, thêm `TitleApp` bấm về `/admin`, màu nền từ `TOPBAR_COLOR`. | Cần cờ | Cao |
| `commons/components/logo/logo.module.scss` (4/4) | UI-style | Rộng 140px thành 280px, cao 50 thành 48, thêm viền dưới, đổi nháy. | v4 nếu dùng Logo v4 | Thấp |
| `commons/components/icons/Icon.tsx` (9/56) | Thêm icon | v4 thêm `iconLogo`, `iconSetting`, `iconHome`, `iconMultipleItem`; xoá `iconChangeAccount` (v35 có, v4 không). | Gộp cả hai tập | TB (kiểm tra nơi còn import `iconChangeAccount`) |
| `commons/constants/index.tsx` (26/120) | Thêm hằng số | v4 thêm `APP_SETTINGS_CODE_HOME`, `PermissionTypeECM`, `HOME_URLS`; còn lại chỉ đổi nháy. Không xoá gì. | v4 | Thấp |
| `commons/misc/const.ts` (89/109) | Thêm enum + format | Chủ yếu đổi nháy; v4 thêm `AppSettingCodeAdmin`. Quyền DMS và `I18N_NS` giữ nguyên. | v4 | Thấp |
| `pages/protected/00.layouts/01.header/Header.tsx` (9/84) | Tính năng mới + phân quyền | Xem bảng rủi ro cao. Thêm màu icon/hover từ `BACKGROUND_COLOR_HEADER_ICON[_HOVER]`, `document.title` theo `DOCUMENT_TITLE_HOMEPAGE`, cao 50 thành 48, nền mặc định trắng. | v4, thống nhất quyền | Cao |
| `pages/protected/00.layouts/02.headerOption2/HeaderOption2.tsx` (1/5) | Refactor typing | Chỉ gõ kiểu `AppHomeConfig`. | v4 | Thấp |
| `pages/protected/01.HomeContent/00.Content.tsx` (11/104) | UI + phân quyền | v4: bỏ banner nền (đổi thẻ `<img>` theo `windowSize`); lưới `Row/Col` (8 cột nếu hơn 2 thẻ); ẩn thẻ theo `HIDDEN_HOME`; thẻ `ADMIN` chỉ hiện với SysAdmin hoặc `AccessAdminPage`; icon thẻ là chuỗi HTML (`CAT[].ICON`) qua `dangerouslySetInnerHTML` + `DOMPurify`; nền trang từ `BACKGROUND_COLOR_HOME_PAGE`. Bản cũ để comment. `04.home` v4 import `@ngo/admin` (home phụ thuộc admin). | v4 (kiểm tra CSS ngoài dùng class `home-banner`/`app-list-wrap` cho khách khác) | TB |
| `pages/protected/01.HomeContent/content.module.scss` (24/16) | UI-style | Thêm `.titleApp`, gom lại font-size. | v4 | Thấp |
| `pages/protected/03.HomeContentOption2/ContentOption2.tsx` (119/63) | Mất tính năng | Xem bảng rủi ro cao. | v35 | Cao |

#### 02.apps/01.main
| File | Loại | v35 so với v4 | Giữ | Rủi ro |
|---|---|---|---|---|
| `src/app/App.tsx` (44/8) | Cấu trúc | v35 còn route `/view-document/:id`, `/test`, `/form-generator`; mất ở v4. v4 chỉ mount `/admin/*` khi có quyền. | v35 + thêm `/admin/*` | Cao |
| `src/index.tsx` (47/11) | Cấu trúc | Xem bảng rủi ro. | Gộp | Cao |
| `vite.config.ts` (13/16) | Config + sửa bug | Xem bảng rủi ro. | Gộp | Cao |
| `package.json` (74/32) | Config | Script build/serve theo khách. | Không ghi đè | Cao |
| `../../package.json` (27/25) | Config | Workspace thu hẹp; dependency thêm/bớt; `fanxipan-cli` 1.0.18 lên 1.0.22; thêm `copy:core`. | Gộp thủ công | TB |
| `tailwind.config.js` (0/3) | UI-style | Thêm `boxShadow.rfaCard1`. | v4 | Thấp |
| `readme.md` (0/2) | Tài liệu | Thêm ghi chú `@ngo/core 2.0.18` nhánh v2.0.0 (lệch với devDependency 2.2.50 trong `package.json`, README chưa cập nhật). | v4 | Thấp |

#### 07.admin (v4 mới)
Chưa đối chiếu từng dòng với `rfa/06.setting` của v35. Những gì đã đọc thấy:
- `Admin.tsx`: Header + Sidebar + `ListingProvider` + `MessageProvider`; 3 route con (org-chart, users, groups), mỗi route có điều kiện quyền riêng (SysAdmin hoặc `canAccessAny`/`canAccessAnyRFA`). Các màn khác của `06.setting` v35 (roles, workflow, e-form, app-settings, reference-data, activity-logs, handover, bilingual, company-stamp... tổng 21 mục) KHÔNG có trong `07.admin`; vẫn thuộc frontend-rfa.
- Công tắc theo khách đã có: `USER_HIDDEN_FIELDS` (hook `useHiddenFields`), `ENABLE_MAIN_PERNR`, `ENABLE_BRANCH_FIELD`, `DISABLE_SHAREPOINT`, `HIDE_GROUP_MANUAL_CREATED`, `DISABLE_DOCUMENT_MANAGEMENT_PRINCIPAL`, `URL_TO_SITE_AVATAR_USER`, các URL template import Excel. Nên áp dụng mô hình này khi đưa logic khách ra khỏi file dùng chung.
- Gọi API qua service của core: `userService`, `groupsService`, `departmentService`, `digiSignAccountService`, `listingConfigService`. Cần xác nhận các service này có cùng chữ ký ở core v35 và core v4 (slice core).
- Sidebar gộp quyền Admin + DMS (`DMSManageSetting`) + TMS (`TMSViewSetting`) để hiện mục menu; cần kiểm tra khi hợp nhất phân quyền menu.

### Chỉ có ở v35
Trong CSV không có dòng `only-v35` hay `moved-*` (chỉ có `diff` và `only-v4`). Từ các file `diff`, đã đọc thấy v35 có mà v4 không có:
- Home: badge đếm số lượng + gọi API trong `ContentOption2.tsx`; `iconChangeAccount`; logo SharePoint và nút mobile menu trong `Logo.tsx`; interface `CatItem`.
- Main: route `/view-document/:id`, `/test` (Demo), `/form-generator`; lazy load `@ngo/rfa|am|dms|tvtl|tt-tvtl`; redirect mặc định theo `NAVIGATE_TO_HOME`/`TVTL...`/`/rfa/dashboard`; `AppOfficeAddin`, `MsalOutlookAddinProvider`, `OfficeAddin`; `OnPrem`; xử lý link DMS; alias `@rfa/@dms/@am/@tvtl/@tt-tvtl`; script mobile/office-addin; script build/serve của các khách 8ngo, amhl, amvn, bsh, casper, demo, demov3, doji, gtel, namlong, phulong, shb, thaco, tnt, tthomes, vh, vin; `imgen`/`postinstall` ở main; dependency `react-resizable`.
- Phần mã v35 còn lại (rfa, dms, am, tvtl, core) thuộc slice khác.

### Chỉ có ở v4
96 file, tất cả dưới `01.libs/07.admin/` trừ khi ghi chú:
- **Khung admin**: `index.ts`, `package.json`, `tsconfig.json`, `README.md`, `src/Admin.tsx`, `admin.module.scss`; layout `pages/public/00.layouts/` (Header, Sidebar, `ChangeColorTheme`, `filterForm.module.scss`, index).
- **Component dùng chung của admin**: `commons/components/` (Icon, Logo, `AdminCustomModal`, `ConfirmModal`, nút Hủy/Xoá lọc/Đóng lọc/Custom, `Textarea`, svg-icons, scss), `commons/common/common-models.ts`, `commons/constants/index.tsx` (628 dòng: URL, quyền ECM/RFA/DMS/TMS, namespace i18n), `commons/contexts/{index,listing-context}`, `commons/misc/{index,fieldVisibility}`.
- **Trang chủ admin**: `pages/public/01.content/` (`00.Content`, `00.ManageSection`, `01.SettingCard`, `02.NavigateItem`, `02.UserManualModal`, `SampleData`, scss, README). Thẻ quản lý dựng từ app-setting `MANAGE_SECTION_LIST`, icon là chuỗi JSX (`react-jsx-parser`).
- **Sơ đồ tổ chức**: `06.setting/01.org-chart/` (OrgChart, DepartmentInfoModal, ImportExcelDepartmentModal, ConfirmImportModal, OrgChartIcon, README, scss; tab người dùng: thêm kiêm nhiệm, nhập user vào phòng ban, chuyển user từ phòng ban khác; tab nhóm: thêm nhóm vào phòng ban; modal gán user sang phòng ban mới, đổi quản lý trực tiếp).
- **Nhóm**: `06.setting/04.groups/` (GroupList, GroupDetail, UserListCard, ImportExcelGroupModal, icon, README, scss).
- **Người dùng**: `06.setting/05.users/` (UserList, UserListFilterForm, UserDetail ~1.800 dòng, DepertmentInforCard, DigiSignUserCard, UserRoleDetailModal, ImportExcelUserModal, DigiSignVnpayCard, DigiSignInternalCard, DigiCertSettingForm, icon, README, scss).
- **Module RFA nhúng trong admin**: `pages/01.rfa/` (rfa-full-modal, rfa-card, rfa-icons, loadingIcon.json, rfa-info-modal, index, README). Chưa rõ vì sao admin cần các modal RFA; nên hỏi nhóm v4.
- **Khác**: `CLAUDE.md` (hướng dẫn tra cứu cho AI), `scripts/copyCore.js` (xem rủi ro), `02.apps/01.main/public/sw-cache.js` (service worker chỉ bỏ cache HTML: request `document`/`text/html` đi `fetch` với `cache: 'no-store'`; grep trong main không thấy nơi đăng ký nên chưa rõ có được dùng không), `01.libs/04.home/README.md`, `01.libs/04.home/src/pages/protected/00.layouts/README.md`.
- Cần xác nhận: các công tắc phụ thuộc SharePoint (`URL_TO_SITE_AVATAR_USER`, `DISABLE_SHAREPOINT`, template import Excel); phần chữ ký số VNPay/Internal có thể là logic riêng của một khách (chưa kiểm tra nguồn gốc).

### Khác biệt không đáng kể
- `04.home/.../logo/logo.module.scss`: đổi nháy kép sang đơn, bỏ comment cũ (phần kích thước đã nêu ở trên).
- `04.home/.../01.HomeContent/content.module.scss`: gom lại `font-size`/`line-height` (phần `.titleApp` đã nêu).
- `04.home/.../misc/const.ts`, `04.home/.../constants/index.tsx`: nháy kép thành nháy đơn, đổi định dạng enum (phần thêm enum đã nêu).
- `04.home/.../02.headerOption2/HeaderOption2.tsx`: chỉ thêm kiểu `AppHomeConfig`.
- `02.apps/01.main/tailwind.config.js`: thêm 1 shadow; `readme.md`: thêm 1 dòng.
- Tên file `only-v4` chỉ khác hoa/thường so với khái niệm ở v35 (ví dụ `Admin.tsx`, `Icon.tsx`): chú ý khi merge trên Windows (không phân biệt hoa thường).


---

## frontend-core

> Phạm vi: v35 `ngo-frontend/01.libs/01.core` (package `@ngo/core` 0.0.1, private trong monorepo) so với v4 `frontend-core` (package `@ngo/core` 2.4.13, publish riêng lên npm.fanxipan.net).
> Phương pháp: so sánh theo token (bỏ qua đổi nháy đơn/kép, dấu chấm phẩy, xuống dòng) để loại nhiễu format; đọc code gốc hai bên ở các file lớn. Đường dẫn bên dưới tính từ `src/` của lib, trừ khi ghi khác.
> Lưu ý ghép file: CSV ghi 30 file "only-v35" nhưng thực ra 28 file trong đó CÓ ở v4 cùng đường dẫn (CSV khóa nhầm, thường do đổi hoa/thường tên thư mục hoặc tên file), nên tôi đã so sánh chúng như file "diff". Chỉ có **2 file thật sự chỉ có ở v35**: `components/related-item/RFAStatusRender.tsx` và `utils/preview-support.ts`. Nhóm only-v4 cũng vì thế còn khoảng 222 file thật (26 file kia là cặp ở trên).

### Tóm tắt

- v4 là bản "tiến hóa" của chính lib này, không phải bản rẽ nhánh khác hẳn: phần lớn chênh lệch là v4 THÊM tính năng/hạ tầng (đa backend, đa kho lưu trữ file, realtime socket, chatbot, bảng ảo hóa, import/export Excel, keycloak, session...). Số dòng "chỉ có ở v4" lớn hơn nhiều so với "chỉ có ở v35" ở hầu hết file.
- Thay đổi nền tảng ảnh hưởng MỌI service: v35 gọi API qua một `config.BACKEND_API` duy nhất; v4 tách `BACKEND_API_CORE / _RFA / _DMS / _AM / _BI / _TVTL / _TVTLTT / _PM / _STORE / _CONTRACT / _ECM` và các service gọi `urlJoin(config.BACKEND_API_CORE, ...)`. Merge sang v4 mà không bổ sung biến `VITE_BACKEND_API_*` (hoặc không có API gateway) thì toàn bộ service lõi (user, department, role, group, workshift, digi-sign-account, app-setting...) sẽ gọi sai địa chỉ.
- `ServiceBase` ở v4 thay đổi lớn: header `fx-request-id` dùng uuid (v35 dùng timestamp), timeout lấy `config.REQUEST_TIMEOUT` (v35 cứng 300000ms), thêm sessionId, tokenType, custom API prefix/paths, handler session-invalid, hỏi reload khi hết phiên. Đây là điểm auth/xác thực, cần test đăng nhập đầy đủ.
- Có breaking change về chữ ký hàm/enum mà code v35 (các lib rfa, am, dms...) đang dùng: `userService.getDataUsers(pageIndex, pageSize, filterValues, roleType)` (v35) đổi thành `getDataUsers(filterValues, options, exportExcel)` (v4); `DocumentSign` component (v35 ~770 dòng) bị rút còn kiểu dữ liệu, logic chuyển sang `UpdatePositionDocumentSign`; `NotifActionRFA.HAS_RECALL_TASK` (v35) đổi thành `HAS_REVOKE_TASK` (v4) và v4 bỏ 3 mã thông báo AM; `formatDecimalNumber` (v35, `utils/format-utils`) biến mất ở v4 (v4 dùng `numeral` + `formatNumberForDisplay`).
- Tính năng v35 có mà v4 THIẾU (có thể mất khi merge): bảng JSON eform ảo hóa bằng react-window (v4 đổi sang phân trang 15 dòng), `showAllOrgchart` + nút "chọn tất cả user trong nhóm" cho PeoplePicker, `disableSendEmail` trong NotificationLimits, `RFAStatusRender` trong core, `isPreviewSupportedExtension`, chuẩn hóa bảng của TinyMCE (width 100%, table-layout fixed), chụp ảnh (camera) ở Tiny header, 3 mã thông báo AM + `HAS_RECALL_TASK`, setting `EXTEND_DEADLINE_URGEN`, `RFA_SHOW_RECALL_BUTTON`, `TMS_ICON_CLOCK_NOT_LATE`, websocket socket.io tự quản trong `header-context`, icon loading thương hiệu ở `DefTable`.
- Tính năng v4 có mà v35 chưa có (được hưởng khi merge nếu chốt v4): đa kho lưu trữ file (MinIO, Azure Blob/File, WOPI/OnlyOffice, SharePoint session/chunk upload + `UploadScheduler`), Preview PDF dạng range-transport + watermark, thông báo phân trang `loadMore` + realtime, chatbot, import Excel template, export data, login keycloak/LDAP/QR-OTP, SessionProvider (đăng nhập một phiên), bảng ảo hóa (`VirtualDefTable`), recent search, master-data/listing/sidebar-config/view-configs service, ECM modal, ~140 `AppSettingCode` mới và ~180 hằng số URL/enum mới.
- Logic riêng khách nằm thẳng trong file dùng chung, không có cờ: các đoạn tên khách TVTL/TTTVL/QLGV (ví dụ `iconSuffixTTTVTL`, `fromTTTVTL`, `cssMaxShowFromTVTL`, `showHiddenUserTypeTextQLGV`) có ở CẢ hai bên (v4 còn nhiều hơn) nên không phải điểm lệch; mặc định email `@fxp.vn` cũng có ở cả hai. Không tìm thấy chuỗi "doji" riêng ngoài icon spinner `doji` (có cả hai bên). Phần "riêng khách" thực sự của v35 chỉ suy ra được từ chênh lệch (xem bảng rủi ro): `disableSendEmail`, `EXTEND_DEADLINE_URGEN`, `TMS_ICON_CLOCK_NOT_LATE`, `HAS_RECALL_TASK`, mã AM, định dạng số `formatDecimalNumber`. Cần hỏi người nắm Doji để xác nhận cái nào là yêu cầu Doji.
- Đề xuất chung: lấy v4 làm nền (vì là bản chuẩn và là superset), sau đó port lại có chọn lọc từ v35 các mục trong "Rủi ro cao" và "Chỉ có ở v35", đưa vào dưới cờ `AppSettingCode`/config thay vì sửa cứng.

### Rủi ro cao cần xử lý trước

| file | vấn đề | đề xuất |
|---|---|---|
| `services/servicebase.ts`, `misc/config.ts`, mọi `services/*/*-service.ts` | v4 route theo `config.BACKEND_API_<APP>` (11 biến), v35 chỉ `BACKEND_API`. Timeout, `fx-request-id` (uuid vs timestamp), token/session/refresh khác. Đụng auth và toàn bộ lời gọi API. | Chốt v4. Khai báo đủ `VITE_BACKEND_API_*` cho Doji (hoặc cùng trỏ một gateway). Test login, refresh token, hết phiên, upload. |
| `services/user/user-service.ts` | Chữ ký `getDataUsers` đổi (v35: `pageIndex,pageSize,filterValues,roleType`; v4: `filterValues,options,exportExcel`). v35 có `checkExist` loginName kèm `id`, `getDocsManual/removeDocsManual` cần xác nhận còn dùng ở v4. | Chốt v4 và sửa nơi gọi ở các lib v35 (admin, users...), hoặc thêm overload tương thích. Chưa kiểm tra hết nơi gọi. |
| `components/document-sign/DocumentSign.tsx` (+ `index.ts`) | v35: component đầy đủ (Konva, pdfjs, vị trí ký, `DocumentSignRef`). v4: file chỉ còn kiểu `PdfDoc`/`SignDataPosition`, logic đã sang `UpdatePositionDocumentSign.tsx`. `01.rfa/.../DigitalSignModal.tsx` của v35 vẫn dùng `<DocumentSign>`/`DocumentSignRef`. | Merge sang v4 là phải đổi `DigitalSignModal` (v4 đã có `UpdatePositionDigitalSignModal`). Không giữ cả hai. |
| `components/notification/entity/notification-rfa.ts`, `notification-am.ts`, `notification-icon.tsx` | v35 có `HAS_RECALL_TASK` ('notification-rfa-recall-request') và `AM_PLAN_CREATED_FROM_ASSIGNMENT`, `AM_RISK_ISSUE_CREATED`, `AM_RISK_ISSUE_UPDATED`; v4 bỏ, thêm `HAS_REVOKE_TASK`, `NO_ACTION`, `REMOVE_SHARE`, `DRIVER_DISPATCH_EVENT_EMAIL`... Backend phát mã nào thì UI phải hiểu mã đó, nếu không thông báo bị bỏ qua (`undefined`). | Hợp nhất enum (giữ cả hai tập mã) và kiểm tra với backend Doji. Ưu tiên v4 + cộng mã còn thiếu. |
| `components/notification/NotificationCard.tsx`, `contexts/notification-data-context.tsx`, `contexts/header-context.tsx` | v35: lấy thông báo theo "factorTakenNotif/maxNotifTaken=25", websocket socket.io tự dựng trong `header-context` theo `ENABLE_WEB_SOCKET`. v4: thông báo phân trang `loadMore/hasMore/unreadCount`, realtime chuyển sang `useRealtimeSocket/realtimeManager` + `config.ENABLE_SOCKET_IO`, `header-context` thêm `filterValues` danh sách yêu cầu. Cấu hình bật websocket khác nhau (setting vs env). | Chốt v4; đảm bảo backend bật socket.io và biến `ENABLE_SOCKET_IO` đúng cho Doji, nếu không mất thông báo realtime. |
| `components/form-generator/fields/Number.tsx`, `json/layouts/Footer.tsx`, `json/native-table/NativeFooter.tsx`, `fields/Calculator.tsx`, `utils/format-utils.ts` | Hai cách định dạng số khác hẳn: v35 `formatDecimalNumber`/`toFixed` (đặt locale 'en', theo `precision`), v4 `numeral` + `numeralFormat`, đổi dấu `.`/`,` theo ngôn ngữ vi, cắt 15 ký tự, `clearWhenFieldsChange`. Kết quả hiển thị tiền/số lượng ở form khác nhau. | Chốt v4 nhưng kiểm tra lại hiển thị số thập phân/phân cách nghìn với dữ liệu thật của Doji; nếu Doji cần quy tắc `precision` của v35 thì gắn cờ. |
| `components/form-generator/fields/json/Json.tsx` | v35: bảng JSON ảo hóa bằng `react-window` + `AutoSizer` (tính `calcScrollHeight`). v4: phân trang 15 dòng, `useSpin`, `getMaxDecimalLength` khi tính tổng. Hành vi cuộn/nhập liệu bảng lớn thay đổi. | Chốt v4, thông báo người dùng sẽ thấy phân trang; kiểm tra bảng eform nhiều dòng. |
| `components/attachment/*` (Attachment, services, manager, Preview, FileRejectionModal, TinyHeader, items) | v4 thêm nhiều backend lưu trữ (MinIO, Azure, WOPI, SharePoint session/chunk), UploadScheduler, watermark, OnlyOffice. v35 có: nút chụp ảnh (`onCapture`/`iconCamera`) ở `TinyHeader`, `isPreviewSupportedExtension`, danh sách ký tự cấm tên file cứng ở `FileRejectionModal` (v4 đọc setting `ECM_INVALID_CHARACTER/ECM_INVALID_NAMES`), `attachment-service` v35 có `earlyThrow`. Đụng tải/lưu file nên rủi ro mất dữ liệu nếu sai cấu hình. | Chốt v4; đặt `TYPE_UPLOAD`, `maxSizeUploadNormal` (30MB), concurrency đúng cho Doji; kiểm tra upload/tải/preview mọi loại file. Port lại nút chụp ảnh và danh sách ký tự cấm nếu Doji cần. |
| `components/people-picker/PeoplePicker.tsx`, `PeoplePickerOrgChartRender.tsx` | v35 có `showAllOrgchart`, `clickedGroupId` (bấm nhóm để chọn hết thành viên), nút "Select department, user" theo setting `ENABLE_GET_ALL_USER_ORG_CHART_BTN`; v4 viết lại (thêm cache recent `ENABLE_PEOPLEPICKER_RECENT_CACHE`, `UserInGroupPicker`). Code ở v4 không còn prop `showAllOrgchart` (đếm = 0 lần xuất hiện). | Port `showAllOrgchart` nếu lib khác của v35 còn truyền prop này; còn lại chốt v4. |
| `contexts/prepare/prepare-settings.ts` | v35 có 3 setting v4 không có: `EXTEND_DEADLINE_URGEN`, `RFA_SHOW_RECALL_BUTTON`, `TMS_ICON_CLOCK_NOT_LATE`. Nếu code RFA/TMS của v35 còn đọc các mã này sẽ lỗi biên dịch/không hoạt động. | Cộng gộp enum (giữ v4 + 3 mã trên). |
| `components/notification-limits/NotificationLimitsModal.tsx`, `services/user/user.ts` | v35: tùy chọn `disableSendEmail` (ép khung giờ cả ngày, thêm trường vào user entity). v4 không có. Liên quan backend (entity user). | Hỏi Doji có dùng không; nếu có, thêm lại cùng với trường backend, ưu tiên dưới cờ. |
| `components/msal/msal.tsx`, `msal-office-addin.tsx`, `contexts/AccessDenied.tsx` | v4 thêm sao lưu/khôi phục khóa MSAL trong localStorage, `ssoSilent` + memory cache (`USE_MSAL_SSOSILENT_AND_MEMORY_CACHE`), `SINGLE_SESSION_ENABLED`, `userSessionService`, `SessionProvider`; v35 gọi `acquireTokenRedirect` khi chưa đăng nhập. Đụng đăng nhập Microsoft/SharePoint. | Chốt v4, test đăng nhập MSAL/SSO (đặc biệt popup và redirect). |

### Chi tiết theo chức năng/thư mục

Ký hiệu: Loại = LN (logic nghiệp vụ) / TN (tính năng mới) / RF (refactor) / FX (sửa bug) / UI (giao diện, style) / CF (cấu hình). Rủi ro: C/TB/T.

**1. Services và nền tảng gọi API**

| file | loại | v35 vs v4 | đề xuất | rủi ro |
|---|---|---|---|---|
| `services/servicebase.ts` | LN/CF | v35: timeout 300000ms, header `fx-request-id` = timestamp (chỉ thêm khi chưa có), `console.log(message)`. v4: uuid, `config.REQUEST_TIMEOUT`, sessionId/tokenType/customApiPrefix/customApiPaths, `baseUrl` theo từng request, xử lý 406 và hết phiên có hỏi reload. | v4 | C |
| `services/crud-servicebase.ts` | RF | v35 dựng chuỗi `?$populate=` thủ công; v4 thêm params/option, populate qua `params`. | v4 | TB |
| `services/user/user-service.ts` | LN | Chữ ký `getDataUsers` khác (xem bảng rủi ro); v4 thêm `getDataUsersCanCreatePGV` và hàm mới; v35 có `getDocsManual/removeDocsManual` (v4 vẫn có, cần xác nhận cùng hành vi). | v4 + sửa nơi gọi | C |
| `services/user/user.ts` | LN | v35 thêm trường `disableSendEmail`; v4 thêm ~100 dòng kiểu/field mới (không đọc hết). | v4 + port trường | TB |
| `services/department/department-service.ts` | LN/CF | v4 thêm `populate`, `getCurrentDpm`, `userIdsTopList`, `notGetFromDpmChild`, `departmentCodesAndPrefix`; đổi sang `BACKEND_API_CORE`. | v4 | TB |
| `services/group/group-service.ts`, `group.ts` | LN | v4 thêm `CheckCanDeactiveGroups/Deleted`, `PaginateResult`; `getDataGroups` có ở cả hai nhưng v35 ký tên `(filterValues,page,pageSize)`, v4 có thêm tham số (chưa so chi tiết). | v4 | TB |
| `services/role/role-service.ts` | LN | v35 có `checkExist`-kiểu loại trừ `id` và populate `usersAndGroups.group.users`; v4 cộng `PaginateResult`, `BACKEND_API_CORE`. Cần xem lại nơi dùng populate. | v4 | TB |
| `services/workshift/workshift-service.ts` | CF | v35 có `checkExist(code,id)`; v4 chuyển `BACKEND_API_CORE` (tên hàm có cùng tồn tại ở v4 theo grep, cần xác nhận chữ ký). | v4 | T |
| `services/digi-sign-account/digi-sign-account-service.ts`, `digi-sign-account.ts` | LN | v4 thêm `TypeSign`, `AccountInvalid`, `validSigns` với `accountId`... | v4 | TB |
| `services/digi-sign/digi-sign-service.ts` | LN | v4 +25 token (đường dẫn/kiểu mới). | v4 | T |
| `services/attachment/attachment-service.ts` | LN | v35 có `earlyThrow`, endpoint `download?siteServerRelativeUrl...` / `preview?...`; v4 thêm kiểu upload session chunk, `UploadSessionStatus`, `DataTGeneralUpdateElastic`, `AppName`. Thay đổi cách tải/preview. | v4 | C |
| `components/attachment/services/attachment-service.ts`, `attachment-sp-service.ts`, `attachment-sp-custom-service.ts`, `attachment-token-service.ts`, `services/index.ts` | LN | v4: `UploadScheduler` (concurrency 4), giới hạn 30MB upload thường, upload tiến độ theo `fileName`; v35 upload tuần tự bằng `reduce` + hàng đợi. Tên file zip dùng `Date.now()` ở cả hai. | v4 | C |
| `services/app-setting/app-setting-service.ts`, `app-setting.ts` | LN | v4 thêm import Excel app-settings (`AppSettingsImportExcelModel`, `ValidationResponseImportAppSettings`) và `TypeSort`. | v4 | T |
| `services/reference-data/reference-data(-service).ts` | RF | v4 thêm ~80 dòng kiểu/hàm mới; v35 import `@ngo/core` (alias nội bộ) thay vì `@core/*`. | v4 | T |
| `services/principal/principal-service.ts`, `related-item/related-item-service.ts`, `workflow-email/*`, `i18n/*`, `permission/permission-service.ts`, `notification/*` | LN/RF | Đa số v4 thêm hàm/endpoint mới và đổi `BACKEND_API_*`. `related-item-service`: v35 có `autoCreate`; v4 có thể bỏ (đếm `autoCreate` v4=1 file, cần xác nhận). | v4 | T |
| `services/audit/*`, `activity-log/*`, `notification/*`, `index.ts`, `reference-data/*`, `user/index.ts`, ... | RF | Cùng đường dẫn hai bên; v4 chỉ thêm export/hàm mới (v35 không có dòng độc quyền đáng kể). | v4 | T |

**2. Cấu hình, hằng số, settings**

| file | loại | nội dung | đề xuất | rủi ro |
|---|---|---|---|---|
| `misc/config.ts` | CF | v4 thêm 11 `BACKEND_API_*`, `IS_LOGIN_POPUP`, `ENABLE_SOCKET_IO`, `GET_TOKEN_URL`, `SP_URL`, `KEYCLOAK_*`, `USE_MSAL_SSOSILENT_AND_MEMORY_CACHE`, `URL_PDF_WORKER_FILE`, `SINGLE_SESSION_ENABLED`, `REQUEST_TIMEOUT`... v35 chỉ `BACKEND_API`. | v4, bổ sung `.env` | C |
| `constants/index.tsx` | CF | Chỉ-v35 = 0; v4 thêm `ADMIN_URLS`, `DMS_URLS`, `RFA_BILINGUAL`, `RFA_SETTING_ACTIVITY_LOGS`, `SESSION`, `CANCELLATION_APPROVED/REJECTED`, `WebsoketTypeAction`... | v4 | T |
| `contexts/prepare/prepare-settings.ts` | CF | v4 thêm ~140 mã setting (ECM, TEMPLATE_IMPORT_EXCEL, SPEED_UPLOAD_CONFIG, SP_URL, URL_DETAIL_RFA_OTHER, EXPORT_E_FORM_*, ENABLE_PEOPLEPICKER_RECENT_CACHE, APP_URL_AM...). v35 độc quyền 3 mã (xem bảng rủi ro). | v4 + 3 mã | TB |
| `contexts/prepare/prepare-sp.ts`, `prepare-i18n.ts`, `prepared-data-context.tsx`, `current-user-context.tsx`, `logger-context.tsx`, `reload-list-context.tsx`, `index.ts` | LN/RF | v4 thêm chuẩn bị dữ liệu/ngôn ngữ, đăng ký service worker khác (`logger-context`: v35 gọi `navigator.serviceWorker.register`, v4 chi tiết hơn); thay đổi nhỏ. | v4 | T |
| `contexts/AccessDenied.tsx` | LN | v35 link đăng nhập tài khoản khác SharePoint cố định `${origin}/_layouts/closeConnection.aspx?...`; v4 ưu tiên `config.UNAUTHORIZED_SUPPORT_LINK`, nhận prop `logOut`. | v4 | T |
| `package.json`, `tsconfig.json`, `index.ts` | CF | v35 `0.0.1` private; v4 `2.4.13`, có script publish npm nội bộ (`npm.fanxipan.net`), `packageManager yarn 1.22.22`. `index.ts` v4 xuất thêm `./src/hooks`, `./src/types`, v35 xuất `hooks/use-disclosure`. | v4 (xem cách monorepo v35 tiêu thụ package) | TB |

**3. Thông báo (notification)**

| file | loại | nội dung | đề xuất | rủi ro |
|---|---|---|---|---|
| `components/notification/NotificationCard.tsx` | RF/TN | v35 if-else theo app (RFA/AM/DMS), giới hạn `maxNotifTaken=25`. v4 cấu hình theo `AppNotifConfig` (thêm ECM, hỗ trợ `NO_ACTION`), `loadMore` chống gọi trùng, `hasMore`, `unreadCount`, trạng thái tải. | v4 | TB |
| `contexts/notification-data-context.tsx` | LN/TN | v35 dùng `useHeader().reloadNoti`, `useTimeCounter`. v4: nhóm theo app, phân trang `loadMore`, `socketIO`, debounce. | v4 | C |
| `contexts/header-context.tsx` | LN | v35 tự mở socket.io khi `ENABLE_WEB_SOCKET` (setting). v4 bỏ khỏi đây, thêm `filterValues/setFilterValues` + `RequestListFilterValues`, `companyInvestor`. | v4 | C |
| `components/notification/entity/notification-rfa.ts` | LN | `HAS_RECALL_TASK` (v35) → `HAS_REVOKE_TASK` (v4); v4 thêm `REMOVE_SHARE`, `NO_ACTION`, `DRIVER_DISPATCH_EVENT_EMAIL`. | gộp | C |
| `.../notification-am.ts`, `notification-icon.tsx` | LN | v35 có thêm 3 mã AM; v4 không. | gộp | TB |
| `.../notification-dms.ts` | TN | v4 thêm ~9 dòng. | v4 | T |
| `components/notification-limits/NotificationLimitsModal.tsx` | LN | `disableSendEmail` (xem bảng); v4 thêm chuỗi i18n mặc định. | hỏi Doji | TB |

**4. Form generator và eform**

| file | loại | nội dung | đề xuất | rủi ro |
|---|---|---|---|---|
| `form-generator/fields/Number.tsx` | LN | Xem bảng rủi ro (định dạng số). v4 thêm `clearWhenFieldsChange` (xóa giá trị khi field khác đổi), prop `disabled`. | v4 | C |
| `fields/json/Json.tsx` | LN/RF | Bảng ảo hóa vs phân trang (xem bảng rủi ro). v4 thêm `EformFunctionService`, `eformId/eformTemplateId`, tổng làm tròn theo số thập phân tối đa. | v4 | C |
| `fields/json/layouts/Footer.tsx`, `Header.tsx`, `Cell.tsx`, `SelectColumn.tsx`, `native-table/NativeFooter.tsx`, `NativeCell.tsx`, `import-export.ts`, `resize-context.tsx` | LN/RF | Footer/NativeFooter đổi sang `numeral`; NativeCell v35 có `cachedValue` + debounce `triggerOnChange`, v4 viết lại (+~100 token); `import-export.ts`: v4 thêm ~200 dòng (xuất/nhập Excel, tra department theo code); v35 có `.replaceAll('\n','')`. | v4 | TB |
| `fields/choice/Choice.tsx` | LN/TN | v35 cây (treeConfig.parentIdField) và key dạng chuỗi; v4 thêm tạo mới lựa chọn (`PlusOutlined`), `onChangeFunctions`, tìm không dấu (`removeVietnameseTones`, `toVietnameseRegex`), `EformFunctionService`. Phần v35 `parentIdField` cần xác nhận v4 còn hỗ trợ. | v4 | TB |
| `fields/DateTime.tsx`, `Department.tsx`, `People.tsx`, `Boolean.tsx`, `Calculator.tsx`, `Tag.tsx`, `Rate.tsx`, `Attachment.tsx`, `Hyperlink.tsx`, `Text.tsx`, `Custom.tsx` | LN/RF | v4 viết thêm nhiều (DateTime +~380 dòng...), v35 gần như không có logic độc quyền (Calculator v35 dùng `formatDecimalNumber`). | v4 | TB (DateTime), T (còn lại) |
| `FormGenerator.tsx`, `FormField.tsx`, `FormGroup.tsx`, `UniversalField.tsx`, `form-config.ts`, `contexts/*`, `validate.ts`, `field-config/*` | LN/RF | v35 FormField có khối riêng khách (`fromTTTVTL`, `iconRequired`, `iconColonFront`) — v4 giữ `iconColonFront` trong field-base nhưng không còn nhánh `fromTTTVTL` trong FormField (kiểm tra lại giao diện form TVTL). v4 thêm `SpinProvider`, custom-functions, `validate` mở rộng (+50 dòng), `form-context`/`event-context`. | v4, port lại `fromTTTVTL` nếu form khách còn cần | TB |
| `form-generator/styles.module.scss` | UI | thay đổi style nhỏ (chiều cao input-number 26px v35). | v4 | T |

**5. Chọn người, phòng ban, bộ lọc**

| file | loại | nội dung | đề xuất | rủi ro |
|---|---|---|---|---|
| `people-picker/PeoplePicker.tsx` | LN/TN | v35: `showAllOrgchart`, `clickedGroupId`, `SHOW_BTN_IN_SUGGESTION_GROUP_PEOPLE_PICKER`, `DEFAULT_ACTION_TRIGGER_POPOVER_PEOPLE_PICKER`, mailHosting `@fxp.vn`. v4: viết lại (+~1000 dòng): cache gần đây, chọn tất cả user trong nhóm, tooltip. Các setting trên vẫn có ở `AppSettingCode` v4. | v4 | TB |
| `people-picker/PeoplePickerOrgChartRender.tsx` | LN | v35 cây org-chart tải lười, tìm theo phòng ban, `showAllOrgchart`. v4 viết lại (+~930 token chênh), nhiều thay đổi UI. Cần so lại hành vi tìm kiếm. | v4 | TB |
| `people-picker/PickJobTitle.tsx`, `icons.tsx`, `peoplepicker.module.scss` | UI | style/icon. | v4 | T |
| `Avatar.tsx`, `avatar.module.scss` | TN/UI | v4 thêm hover card liên hệ (email/điện thoại/Teams), danh sách user trong nhóm, `useSpImageUrl` (tải ảnh SharePoint có xác thực), nhiều prop mới. | v4 | TB |
| `department-picker/01.DepartmentPicker.tsx`, `04.DepartmentTagRender.tsx`, `99.icons.tsx`, `99.department-picker.module.scss` | LN/UI | v35 `alwaysExpandRoot`, nhánh tải `unLoadedKeys`, `iconSuffixTTTVTL`. v4 viết lại (+~680 dòng), thêm tệp `02.NameAvatar`, `99.icons`. | v4 | TB |
| `customize-filter/*` (CustomizeFilter, FormItemContainer, Select, SelectTree, RangeDatePicker, types, data-entry/*) | LN/TN | v35 FormItemContainer có nhánh `datepicker`/`rangepicker` và `RangeInputNumber`; v4 thêm `DEDateTime`, `DEDropdownSelect`, `DEQuickSelect`, `QuickFilterItem`, `SelectDate`. Cần xác nhận v4 còn hỗ trợ cấu hình `datepicker/rangepicker` mà màn hình khách đang dùng. | v4, test các bộ lọc | TB |
| `dropdown-select-field/*` | TN | thành phần có ở cả hai; v4 viết lại (+~265 dòng JSX, style). | v4 | T |

**6. Bảng, layout, giao diện chung**

| file | loại | nội dung | đề xuất | rủi ro |
|---|---|---|---|---|
| `table/DefTable.tsx` | LN/UI | v35 tự chọn icon loading/empty theo ngôn ngữ (logo loading thương hiệu `logoIconLoading`); v4 bỏ khỏi DefTable (chỉ còn icon empty), thêm xử lý cột, phân trang, `VirtualDefTable`. `DataGrid.tsx` v4 vẫn dùng `logoIconLoading`. | v4 | T |
| `table/DefPagination.tsx`, `def-table.module.scss`, `table/icons.tsx` | UI | style/icon, `defaultPaginationMode`. | v4 | T |
| `PageContainer.tsx` | LN/UI | v35 `toolbarRightShrinkable`; v4 `toolbarBottomLeft`, `renderQuickFilter`, `filterForm`, `noneBorderHeader`, `loading`, dùng `useSidebar`. Prop `toolbarRightShrinkable` biến mất ở v4. | v4, kiểm tra nơi truyền prop | TB |
| `sidebar/Sidebar.tsx`, `styles.module.scss`, `icons.tsx` | UI/TN | v4 thêm `customContent`, `menuClassName`, `checkECMApp`, `checkAdminPage`, icon `iconPlus`; v4 đảo icon menu up/down; style v35 màu `#035be0` bị bỏ. | v4 | T |
| `TinyMCE.tsx`, `tinymce.module.scss` | LN/UI | v35 chuẩn hóa mọi bảng khi dán/thiết lập HTML (bỏ `width`, `width:100%`, `table-layout:fixed`), style `mce-content-body` margin; v4 thêm upload ảnh base64 xử lý lỗi và thanh công cụ khác. | port đoạn chuẩn hóa bảng nếu cần | TB |
| `PdfViewer.tsx` | UI | v35 layout toolbar riêng; v4 viết lại (+~380 token), dùng `URL_PDF_WORKER_FILE`. | v4 | T |
| `DatePicker.tsx`, `list-btns/*`, `focusable-link/*`, `spinner/Spinner.tsx`, `language/Language.tsx`, `AlertProcessing.tsx`, `modal/FullModal.tsx`, `data-grid/*`, `tree-grid/*` | UI | style/props nhỏ. | v4 | T |
| `comment/Comment.tsx`, `Input.tsx`, `Item.tsx`, `Thread.tsx`, `context.tsx`, `icons.tsx` | LN | v35 có `requiredContent` (báo lỗi "Bạn cần nhập nội dung trao đổi!"), `setLoading` truyền xuống, nhãn "Trả lời"; v4 thêm `useBackendService`/`AppName`, `comment.module.scss`. Kiểm tra `requiredContent` còn (v4 vẫn có theo grep). | v4 | TB |
| `related-item/Item.tsx`, `RelatedItem.tsx`, `Search.tsx`, `Group.tsx`, `icons.tsx` | LN/RF | v35 render trạng thái RFA bằng `RFAStatusRender` có sẵn trong core (kèm 85 dòng icon); v4 nhận hàm `renderStatusRFA` từ ngoài (tách lib), bỏ `RFAStatusRender` và icon. `RelatedItem` v35: `itemSyncRelatedItem`, nối `&`/`?` theo `SourceType.TMS`. | v4 + nơi cung cấp `renderStatusRFA` | TB |
| `guide-modal/GuideModal.tsx` | LN/TN | v35 đọc tài liệu hướng dẫn từ link cấu hình (`LINK_USER_MANUAL`, mặc định `/data/UserManual`) hoặc SharePoint (`@pnp/sp`) và xem bằng `FilePreview`. v4 dùng `guideManualService` (backend), `ATMItem` + `TYPE_UPLOAD`, chia 'VideoGuide'/'Documents'. | v4; đảm bảo dữ liệu hướng dẫn đã chuyển | TB |

**7. Đính kèm (attachment)**

| file | loại | nội dung | đề xuất | rủi ro |
|---|---|---|---|---|
| `attachment/Attachment.tsx`, `manager/*`, `contexts/*`, `items/*`, `header/*` | TN/RF | v4 thêm xóa/khôi phục (`DeletedATMItem`), danh sách phiên bản (`getListVerions`), watermark, QR, export Excel mẫu, `UploadLogContext`; v35 hầu như không có logic độc quyền (nhưng có nút chụp ảnh ở TinyHeader, hiển thị `numeral(item.size)` "bytes" ở NormalUi, `item.name` ở CompacUi). `FileMenu`: v35 mở `#/view-document/<b64>` theo `urlJoin(origin+pathname)`, v4 dùng `linkDefaultUrl` + trang `ViewDocument`. | v4 | TB |
| `attachment/modals/preview/Preview.tsx`, `PreviewToolbar.tsx`, `ExcelPreview.tsx`, `styles.module.scss` | LN/TN | v35 dùng `isPreviewSupportedExtension` + `hasError`; v4 dùng `PdfRangeTransport` (tải theo đoạn), OnlyOffice/WOPI, video blob, `PreviewUnavailable`, watermark. | v4 | TB |
| `attachment/modals/FileRejectionModal.tsx` | LN | v35 hằng chuỗi ký tự/tên cấm; v4 cấu hình qua setting ECM. | v4 | T |
| `attachment/icons.tsx` | UI | v4 thêm icon in (`iconPrint`), bỏ vài icon cũ (266 dòng chênh). | v4 | T |

**8. Đăng nhập, phiên, tích hợp**

| file | loại | nội dung | đề xuất | rủi ro |
|---|---|---|---|---|
| `msal/msal.tsx`, `msal-office-addin.tsx` | LN | Xem bảng rủi ro. `msal-office-addin` v35 dùng `BACKEND_API` thẳng; v4 dùng biến theo app. | v4 | C |
| `document-sign/PositionEditor.tsx`, `PageNav.tsx`, `SignPicker.tsx`, `index.ts` | LN | v35 `SignPicker` lấy `sp` từ `usePreparedData`; v4 thêm modal chọn chữ ký (`PickSignatureModal`), `UpdatePositionDocumentSign`. | v4 | TB |

### Chỉ có ở v35

Hai file thật sự chỉ có ở v35 (28 file còn lại của nhóm này có ở v4 cùng đường dẫn và đã được so sánh ở trên):

| file | nội dung | ai dùng | đề xuất |
|---|---|---|---|
| `components/related-item/RFAStatusRender.tsx` | Component hiển thị trạng thái yêu cầu RFA/Task/đặt xe/họp: enum `RfaStatus`, `TaskStatus`, `BookingCarStatus` (chuỗi tiếng Việt 'Chờ phê duyệt điều xe'...), `MeetingRequestStatus`, `RFAStatusColor`; icon từ `related-item/icons`. Chứa chuỗi nghiệp vụ riêng khách (đặt xe, họp, Chop, hủy yêu cầu) nằm trong core không có cờ. | `related-item/Item.tsx` (v35), nhiều trang trong `01.rfa` v35. v4 đã có bản riêng trong `frontend-rfa/.../rfa-status-render/RFAStatus.Render.tsx` và truyền vào core qua `renderStatusRFA`. | Bỏ khỏi core (đã có ở v4 rfa). Kiểm tra enum `RfaCustomStatus`, `BookingCarStatus`, `MeetingRequestStatus` đã có ở bản rfa của v4 chưa (chưa so). |
| `utils/preview-support.ts` | `isPreviewSupportedExtension(ext)` — kiểm tra đuôi file có thể xem trước (photo, vector, pdf, docx, dotx, txt, pptx, xlsx, xltx, csv) dựa trên `fileTypeIconMap`. Chỉ `Preview.tsx` (v35) dùng. | v4 thay bằng OnlyOffice/WOPI và `PreviewUnavailable`; `SUPPORTED_ONLYOFFICE_EXTENSIONS` trong setting. | Bỏ khỏi core nếu chọn v4; nếu Doji cần giới hạn danh sách xem trước thì chuyển thành setting. |

28 file CSV đánh dấu only-v35 nhưng thực chất có ở v4 (đã xử lý ở các mục trên): `index.ts`, `package.json`, `tsconfig.json`, `components/comment/index.ts`, `components/department-picker/{04.DepartmentTagRender.tsx,99.department-picker.module.scss,99.icons.tsx}`, `components/dropdown-select-field/{dropdown-select-field.tsx,dropdown-select-field.module.scss}`, `services/activity-log/{activity-log.service.ts,index.ts}`, `services/attachment/index.ts`, `services/audit/{audit-service.ts,audit.ts}`, `services/department/index.ts`, `services/digi-sign/index.ts`, `services/index.ts`, `services/notification/{index.ts,notification-service.ts,notification.ts}`, `services/principal/index.ts`, `services/reference-data/{reference-data-service.ts,reference-data.ts}`, `services/user/index.ts`, `services/workshift/{workshift-service.ts,workshift.ts}`, `utils/{expr-utils.ts,index.ts}`. Trong đó chỉ có chênh lệch đáng nói ở: `expr-utils.ts` (v4 thêm ~160 dòng, v35 chỉ 2), `notification-service.ts` (v4 +52/v35 -13), `reference-data*` (v4 thêm ~80 dòng), `dropdown-select-field.tsx`/`DepartmentTagRender`/`99.icons` (UI).

### Chỉ có ở v4

Khoảng 222 file thật (không tính các cặp đã so ở trên), nhóm theo chức năng. Tôi mở đọc đại diện ở các nhóm chính (attachment services, notification, document-sign, services mới); phần README/`.md` chỉ là tài liệu.

| nhóm | file đại diện | chức năng | ghi chú khi merge |
|---|---|---|---|
| Tài liệu | `CLAUDE.md`, `DOCUMENTATION_CHUNK5_SUMMARY.md`, `components/**/README.md`, `components/*.README.md`, `*.tsx.md` (BetterTabBar, Group, PageContainer, Stack, Gantt) | Tài liệu mô tả component | Không ảnh hưởng chạy; có thể bỏ khi merge vào monorepo. |
| Lưu trữ file đa backend | `components/attachment/services/attachment-{minio,minio-be,azure-blob-storage,azure-blob-storage-be,azure-blob-storage-sas-url,azure-file-storage,azure-file-storage-sas-url,sp-session}-service.ts`, `upload-chunk-files-service.ts`, `upload-session-files-service.ts`; `services/attachment-{minio,azure-blob-storage,azure-file-storage,wopi}/*`; `utils/upload-scheduler.ts` | Cho phép chọn kho lưu trữ (MinIO/Azure/SharePoint), upload theo phiên/chunk, hàng đợi upload song song | Phải cấu hình `TYPE_UPLOAD`/biến môi trường; không có ở v35 nên khách v35 giữ mặc định SharePoint. Rủi ro TB. |
| Xem/sửa tài liệu | `components/attachment/ViewDocument.tsx`, `modals/preview/{OnlyOfficePreview,PreviewUnavailable}.tsx`, `modals/modal-upload-with-attribute/*`, `items/04.ExportSettingModal.tsx`, `utils/preview-support`-thay thế (`utils/token-resolver.ts`, `safe-decode-uri.ts`, `convert-list-screen-name.ts`) | Xem OnlyOffice/WOPI, upload kèm thuộc tính, xuất cài đặt | Cần dịch vụ OnlyOffice/WOPI phía backend. |
| Thông báo mới | `components/notification/entity/{notification-ecm,notification-pm,notification-store}.ts`, `services/notification/*` | Thông báo cho ECM, PM, kho thông báo | Đi cùng enum mới. |
| Realtime/Phiên | `contexts/{realtimeManager,useRealtimeMessage,useRealtimeSocket,message-context,listing-context,login-ldap}.ts(x)`, `components/session/*`, `hooks/use-presence.ts`, `services/{presence,realtime-socket,user-session,auth}/*` | Socket.io realtime, hiện diện (presence), phiên đăng nhập một thiết bị, đăng nhập LDAP | Cần backend gateway/socket. Có thể thay đổi hành vi đăng nhập (SINGLE_SESSION_ENABLED). Rủi ro C nếu bật. |
| Đăng nhập | `components/form-login/*` (login-form, qrcode-otp-login), `components/login-keycloak/*`, `components/msal/msalTeams.tsx`, `services/auth/*` | Đăng nhập form/QR-OTP, Keycloak, MSAL Teams | Mới, không xung đột v35, nhưng đi cùng `config.KEYCLOAK_*`. |
| Chatbot | `components/chatbot/*` (ChatBotPage, ChatWindow, InputBox, Message, Sidebar, ChatContext) | Giao diện chatbot | Tính năng mới, độc lập. |
| Import/Export | `components/import-excel-template/*`, `components/export-data/*`, `services/{excel-template,export-data,eform-function}/*`, `components/DownloadTemplate.tsx`, `components/form-generator/custom-functions/*`, `components/form-generator/fields/CalculatorDefault.tsx` | Nhập/xuất Excel, hàm eform tùy chỉnh | Mới; `eform-function` được `Json.tsx`/`Choice.tsx` v4 dùng. |
| Bảng ảo hóa | `components/table/{VirtualDefTable,VirtualizedDefTable,VirtualizedDefTableImpl,CustomResizableHeaderCell}.tsx`, `virtual-table-utils.ts`, `virtual-def-table.module.scss`, `hooks/use-number-formatted-columns.ts` | Bảng lớn ảo hóa | Mới. |
| Giao diện khác | `components/{message,loading,notice,iframe,images,json-edit-react,modal,search-dropdown,tooltip,button,spinner,department-picker,document-sign,people-picker,sidebar}/...` (ví dụ `message/Message.tsx`, `modal/ConfirmModal.tsx`, `modal/access-request-modal`, `people-picker/{UserInGroupPicker,useRecentPeoplePicker}`, `search-dropdown/RecentSearch.tsx`, `sidebar/SidebarDMS.tsx`, `document-sign/pick-signature-modal/*`, `images/image-crop.tsx`, `LoadingWithTip.tsx`, `hooks/use-sp-image-url.ts`) | Thành phần UI mới/viết lại | Một số thay thế component cũ của v35 (ví dụ `message` toàn cục). Cần kiểm tra mọi nơi dùng `message` antd cũ. |
| Service mới | `services/{listing-config,sidebar-config,master-data-versions,view-configs,recent-search,guide-manual,file,sp-image,activity-log,audit,workshift,reference-data,user-session}/*`, `contexts/master-data/*`, `types/index.ts`, `hooks/index.ts`, `utils/expr-utils.ts` | Cấu hình danh sách/sidebar, phiên bản master-data, tìm kiếm gần đây, hướng dẫn... | Cần endpoint backend tương ứng (`frontend-core` v4 đi với backend v4). |
| Khác | `contexts/AccessDeniedSimple.tsx`, `components/iframe/*`, `components/tooltip/TextWithConditionalTooltip.tsx`, `components/button/add-button/add-button.tsx`, `components/spinner/loadingIcon.json` | Màn hình truy cập bị từ chối giản lược, iframe card/modal, tooltip... | Mới. |

### Khác biệt không đáng kể

Chỉ khác nháy/dấu chấm phẩy/thứ tự import/style nhỏ hoặc ít hơn 5 token logic, gộp chung:
`index.ts` (xuất thêm hooks/types), `components/comment/index.ts`, `components/comment/Comment.tsx`, `components/language/Language.tsx` (chỉ nhãn), `components/AlertProcessing.tsx`, `components/modal/FullModal.tsx`, `components/data-grid/{DataGrid.tsx,data-grip.module.scss}`, `components/tree-grid/tree-grid.module.scss`, `components/focusable-link/{FocusableLink.tsx,focusable-link.module.scss}`, `components/list-btns/{ListButtons.tsx,list-btns.module.scss}`, `components/customize-filter/{index.ts,customize-filter.module.scss,data-entry/de-select.module.scss,data-entry/99.icons.tsx}`, `components/form-generator/field-config/{boolean-field,tag-field,rate-field,number-field,text-field,hyperlink-field,calculator-field,attachment-field,datetime-field,department-field,people-field,01.field-base,choice-field}.ts` (v4 thêm thuộc tính cấu hình, không có logic), `components/form-generator/fields/Base.tsx`, `fields/Custom.tsx`, `fields/json/native-table/NativeSelectColumn.tsx`, `fields/json/layouts/SelectColumn.tsx`, `fields/json/data-context.tsx`, `components/notification/index.ts`, `components/attachment/index.ts`, `components/attachment/items/items.module.scss`, `components/attachment/items/00.Items.tsx`, `components/attachment/services/index.ts`, `components/index.ts`, `components/related-item/related-item.module.scss`, `components/sidebar/icons.tsx`, `components/spinner/Spinner.tsx`, `services/{i18n,workflow-email,notification,reference-data,department,audit,digi-sign-account,group,workshift}/*.ts|index.ts` (các file `.ts` kiểu/dữ liệu và `index.ts` chỉ thêm export), `services/{user,principal,attachment,notification,department,digi-sign,activity-log}/index.ts` (diff = 0), `utils/{arrays.ts,file-utils.ts,index.ts}`, `tsconfig.json`, `contexts/{index.ts,reload-list-context.tsx}`, `components/avatar.module.scss`, `components/customize-filter/types/index.ts`.

Giới hạn của phân tích: không đọc hết toàn bộ phần logic v4 thêm vào ở các file lớn (Avatar, PeoplePicker, DepartmentPicker, DefTable, DateTime, Attachment, Preview, msal); kết luận cho các file đó dựa trên so sánh token và đọc các đoạn chênh lệch chính. Các khẳng định "v4 không còn X" dựa trên `grep` trong `frontend-core/src`; vẫn nên kiểm tra các lib khác của v4 (rfa, dms, am...) vì có thể X đã chuyển sang đó.


---

# Phụ lục: Quy trình RFA đọc sâu (8 nhóm)

Mỗi nhóm do một agent đọc từng hàm và đối chiếu commit của Doji. Phần mở đầu của mỗi nhóm có tóm tắt và bảng so sánh.

## Khởi tạo / Trình / Yêu cầu thay đổi

Phạm vi đã đọc:
- BE: `libs/rfa/src/services/workflow/workflow-start.service.ts` (startWorkflow, restartWorkflow, breakPermissionAfterStartWorkflow, sendEmailAfterStartWorkflow), `workflow-request-to-change.service.ts` (requestToChange, applyChange, 2 hàm breakPermission), `controllers/workflow-actions/workflow-actions.controller.ts` + `.validation.ts`.
- FE: `commons/services/workflow-actions/workflow-actions-service.ts`, `WorkflowActionModal.tsx` (nhánh requestToChange / resume), `RFADetail.tsx` (submitWorkflow), `ActionBar.tsx` (restartWorkflow), mobile `ButtonAction.tsx`.
- Doji: BE chỉ có 1 commit chạm start / request-to-change là `098050283b` (2026-11-18, Task 118030 "Đưa các api xử lý quy trình RFA về 1 API") và 1 commit nhỏ `c4ed6fc208` (2026-11-18, "update", thêm `forwardRef`). FE tương ứng là `92173887cd` (cùng task 118030). Các commit Doji khác trong thư mục workflow (recall `8d38c20284`, `f9a3b9a2a3`, `43c781b0f0`, `3b6facc8f3`, `3562825944`, cancel `647bf1c696`) KHÔNG chạm start / restart / request-to-change.
- Hệ quả: gần như mọi khác biệt logic của nhóm này (rule bỏ bước, rule chọn người duyệt, tự phê duyệt, nhảy bước khi yêu cầu thay đổi, chế độ xử lý yêu cầu bổ sung, tính lại hạn xử lý...) là [V4] tiến hoá thêm. Doji chỉ chuyển "việc FE từng gọi riêng sau action" về BE.
- Lưu ý chung cho đọc báo cáo: lệnh `git diff -w --ignore-cr-at-eol` đã dùng để lọc nhiễu. Cả hai bản đều bọc toàn bộ `startWorkflow` và `requestToChange` / `applyChange` trong `try { ... } catch (error) { logger.error(...) }` KHÔNG ném lại, nên mọi `throw` bên trong (không có quyền, phòng họp đã dùng, hóa đơn đang dùng, Workflow has no step, ...) chỉ được log, HTTP vẫn trả 200 (xem mục "Chưa chắc"). Điều này giống nhau ở v35 và v4 nên không phải khác biệt.

### Tóm tắt

1. [V4] `startWorkflow` bổ sung bộ lọc bước trước khi tạo task đầu tiên: `removeDuplicateSteps` (bước có `skipWhenDuplicate` bị bỏ/ rút gọn nếu approver trùng bước sau), `skipWhenNoHandler` (bước không có người xử lý thì bỏ), `skipWhenDuplicateRequester` (bước có người trình trong danh sách approver thì bỏ cả bước), rồi đánh số lại `stepWorkflow`. Danh sách bước đã lọc được GHI ĐÈ lại vào `request.workflow.config` (round cuối). v35 không có field nào trong số này (grep 0 kết quả) nên luôn tạo task cho `listStep[0]` nguyên bản.
2. [V4] Bước đầu có thể chọn người duyệt theo rule (`approverType==='rule'` + `rulesSelectApprover` -> `wfApproveService.resolveRuleApprovers`), và có thể TỰ PHÊ DUYỆT ngay task đầu nếu `autoApproveWhenApproverIsRequester` và người duyệt chính là người trình (chỉ khi bước có đúng 1 approver). v35 không có cả hai.
3. [DOJI] Task 118030: controller `POST /workflow-actions/start/:id` nhận `rfaRelatedItemsId`, kiểm tra người gọi phải là `createdBy` hoặc `requester` (throw `C403Exception`), truyền `runPostActions=true` để BE tự làm "phân quyền phiếu liên quan + breakPermission + gửi mail" nền. [V4] đạt cùng kết quả bằng cách luôn gọi `breakPermissionAfterStartWorkflow` + `sendEmailAfterStartWorkflow` ngay trong `startWorkflow` (không cần cờ), nhưng với `restartWorkflow` v4 KHÔNG làm trong BE: FE v4 vẫn tự gọi 2 endpoint phân quyền/gửi mail sau khi trình lại; còn v35 (Doji) đã bỏ lời gọi FE và BE tự chạy (`runPostActions`).
4. [V4] `breakPermissionAfterStartWorkflow` thêm bước GỠ quyền Edit của chính người trình trên thư mục main và attach; `sendEmailAfterStartWorkflow` thêm: tham số `disableSendMail`, bỏ qua task đã gửi qua Power Automate, cờ `DISABLE_SEND_MAIL_BY_LOGIN_NAME`, thông báo cho approver các bước sau (`allowNotifyNextApproversOnSubmit`, template `TASK_SUBMIT_NEXT_APPROVERS`), mail chia sẻ chỉ gửi khi appsetting `RFA_CAN_SEND_SHARE_MAIL` bật. v35 luôn gửi mail chia sẻ.
5. [V4] Auto-share lúc trình khác hẳn: v4 snapshot `autoShareRequestWith` vào `typeSetting`, chỉ auto-share nếu bước hiện tại nằm trong `typeSetting.approversStepCanShare` (hoặc chưa cấu hình bước nào), cộng thêm cặp nhóm `userGroupRequester` -> `userGroupNeedShareWithRequester`. v35 luôn share toàn bộ `autoShareRequestWith`.
6. [V4] `requestToChange` thêm: admin (AdminRFA / groupAdmin của requestType, category) được thao tác thay approver; nhảy bước khi yêu cầu thay đổi (`stepJumpSetting.jumpSetting_request_to_update` hoặc `stepJumpRules`), 3 chế độ "xử lý yêu cầu bổ sung" (`supplementaryRequestHandlingMethod`), hạn xử lý cho người được yêu cầu (`requestToChangeDuedate`), `customStatus` theo `status_request_to_update`, cập nhật `upcomingApprovers`/người đang xử lý/websocket, gọi `handleAutoIntegration('apiIntegrations_requestToChange')`. v35 chỉ có đúng một hành vi: dừng toàn bộ approver cùng bước, tạo 1 task `REQUEST_TO_UPDATE` cho người trình, set status `RequestToUpdate`.
7. [DOJI] Task 118030 làm `requestToChange` nhận `requestTaskAttachments` (BE lưu file đính kèm vào `requestTaskAttachments` của task người yêu cầu TRƯỚC khi gửi mail để mail có file) và `applyChange` nhận `shareOutside` (gửi mail người ngoài). v4 không có 2 tham số này; v4 FE tự cập nhật file đính kèm SAU khi action chạy xong (vì vậy mail BE gửi lúc đó có thể chưa có file; chưa chắc về hiệu ứng thực tế).
8. [V4] Cảnh báo hồi quy tiềm ẩn trong v4 khi merge: `updateReferrers` trong luồng requestToChange gọi hàm thô `requestService.updateReferrers(...)` (không gửi mail thông báo chia sẻ), trong khi v35 gọi `updateReferrersAndNotify` (có gửi mail theo `isSendEmailNotification`, `customEmailCode`, kèm file). Ngoài ra v4 controller trả `return new C403Exception(...)` thay vì `throw` ở `/start/:id`.

### So sánh từng luồng

#### Luồng 1: Trình phê duyệt `POST /workflow-actions/start/:id` (controller)

| Bước logic | v35 | v4 | Nhãn | Hệ quả khi merge |
|---|---|---|---|---|
| Validate body | `@Body(new JoiValidationPipe(workflowStartValidation))`, schema `rfaRelatedItemsId: array<string> null OK` | `@Body()` thô, không Joi, không đọc `data?.` an toàn (`data.rfaRelatedItemsId`, nếu body rỗng có thể lỗi) | [DOJI] thêm validation (118030) | Nếu lấy v4 thì mất validation; nếu lấy v35 phải giữ `workflowStartValidation` |
| Lấy user | `@CurrUser() curUser` -> `curUser.dbUser.id` | `(this.request?.user as CurrentUser).dbUser` (inject `NJRS_REQUEST`) | [?] khác cách inject, không đổi nghiệp vụ | Theo hạ tầng từng repo (`@ngo-backend/core` vs `@ngo/backend`) |
| Ai được trình | Chỉ `createdBy` hoặc `requester` của phiếu, ngược lại `throw new C403Exception(ResponseCode.PermissionDenied)` | Cùng điều kiện, nhưng `return new C403Exception(...)` (không throw) | [DOJI] (v35); v4 có kiểm tra tương đương nhưng sai kiểu | v4: client nhận HTTP 200 với body là object lỗi, không phải 403. Khi merge nên dùng `throw` |
| Gọi service | `startWorkflow(id, undefined, undefined, data?.rfaRelatedItemsId, true)` (tham số 5 = `runPostActions`) | `startWorkflow(id, undefined, undefined, data.rfaRelatedItemsId)` (tham số 5 = `user`, 6 = `disableSendMail`) | [DOJI]/[V4] | CHỮ KÝ HÀM KHÁC: vị trí tham số thứ 5 mang nghĩa khác nhau. Merge phải thống nhất; người gọi cũ (amv-api của v35 gọi `startWorkflow(id, listUuidStepJump, textAutoRunJob)`) không bị ảnh hưởng, nhưng v4 `request-integration.service.ts:307` gọi `startWorkflow(id, undefined, undefined, undefined, currentUser, true)` sẽ gãy nếu lấy chữ ký v35 |

Trích (v35 controller):
```ts
if (userId !== (request.createdBy?.id || request.createdBy) &&
    userId !== (request.requester?.id || request.requester)) {
  throw new C403Exception(ResponseCode.PermissionDenied);
}
return await this.workflowStartService.startWorkflow(id, undefined, undefined, data?.rfaRelatedItemsId, true);
```
v4:
```ts
  return new C403Exception(ResponseCode.PermissionDenied);   // return, không throw
...
return await this.workflowStartService.startWorkflow(id, undefined, undefined, data.rfaRelatedItemsId);
```

#### Luồng 2: `startWorkflow` (service) - kiểm tra, dựng bước, tạo task

| Bước logic | v35 | v4 | Nhãn | Hệ quả khi merge |
|---|---|---|---|---|
| Lấy user thực hiện | `this.request?.user` hoặc system user | `user` (tham số) -> `this.request?.user` -> system user | [V4] | v4 cho phép job/integration truyền user |
| Nạp phiếu | `findById` populate đầy đủ (requestType, category, requester.principal, requestedDepartment, createdBy, pnl) | Cùng populate nhưng giới hạn `fields` (id, code, typeSetting, viewers, requestType.genCodeAtSteps, autoCancelRequestSettings...) | [V4] (tối ưu) | Nếu code sau dùng field không nằm trong `fields` thì undefined. Rủi ro khi thêm logic Doji vào bản v4 |
| Phòng họp | Nếu `category.id` = `ID_CATEGORY_MEETING_BOOKING`: `validateRoomPicker(eform)`, lỗi -> `throw "Phòng X đã được sử dụng."` | Y hệt, chỉ đổi `paginate` -> `findAll` | giống nhau | Không khác |
| Hóa đơn (AMV) | Gọi `API_DATA_INVOICE_USAGE_CHECK` cho FA1/FA6/FA7, đang dùng -> `C500Exception(DataInUse)` | Không đổi | giống nhau | Không khác |
| Approver bổ sung | `LIST_ADDITIONAL_APPROVER`: đọc field eform, tìm principal (populate user/group/group.users) rồi ghi đè approver vào steps config | Giống nhưng `principalService.findAll(... {fields:['id']})` (không populate) | [V4] tối ưu | Hành vi dữ liệu như nhau |
| Quyền trình | `wfService.checkAuthor(request, currentUser)`, sai -> `C403` (nhưng bị catch nuốt) | Không đổi | giống nhau | Controller (Doji/v4) mới là chặn thật |
| Lọc bước | KHÔNG có. `listStep = last(config).steps` | `removeDuplicateSteps(listStep)` rồi duyệt từng bước: `skipWhenNoHandler && isEmpty(approver)` -> `removeStep`; `skipWhenDuplicateRequester && approver.includes(requester.principal.id)` -> `removeStep`. `removeStep` xóa bước và giảm `stepWorkflow` của các bước sau 1 | [V4] | Phiếu có thể bắt đầu từ bước 2, 3... (đã đánh số lại thành 1). Nếu lọc hết bước -> `Workflow has no step` (bị nuốt) |
| Tạo workflow | `wfService.addOne({status: IN_PROGRESS, request})` | Không đổi | giống nhau | |
| Nhảy bước khi trình | Nếu `stepJumpSettingStartWorkflow.jumpSetting_approved` / `status_approved` / `listUuidStepJump` -> `updateStepJumpStartWorkflow`, `listStep=[nextStep]`, `nextRfaStatus=status` | Không đổi | giống nhau | |
| Chọn approver bước đầu | `listStep[0].approver` | Nếu `step.rulesSelectApprover && approverType==='rule'`: nạp eform, `buildExpressionParser`, `evaluateRule` từng rule, rule khớp -> `resolveRuleApprovers(matchedRules, request, dataEform)` thay `approver`. Không khớp rule nào thì dùng `step.approver` | [V4] | Task đầu có thể có người duyệt khác với cấu hình tĩnh |
| Số bước của task | `step: listUuidStepJump?.length \|\| stepJumpSettingStartWorkflow ? listStep[0].stepWorkflow : 1` | `step: listStep[0].stepWorkflow \|\| 1` | [V4] | Với v4 sau khi đánh số lại, bước đầu luôn là 1 nên tương đương trong trường hợp thường |
| Sinh PDF trước ký | `convertPdfBeforeSigning(request, user, step, 1)` chạy TRƯỚC `addAll(tasks)` | Chạy SAU `addAll`, thêm tham số `newTasks[0].id` | [V4] | v4 gắn file PDF với task đầu; v35 chưa có task id khi sinh PDF |
| Cập nhật phiếu | status `WaitingForApproval`, `viewers` (approver + viewers cũ), `workflowHistory` (START_WORKFLOW), `upcomingApprovers`, `submissionForApprovalDate`, `customStatus = nextRfaStatus \|\| ''` | Thêm `workflow: {...config: newConfigs}` (ghi lại steps đã lọc), `customStatus = last(newConfigs).customStatus \|\| nextRfaStatus \|\| ''` | [V4] | v4: trạng thái hiển thị riêng có thể lấy từ cấu hình round cuối, v35 chỉ lấy từ nhảy bước |
| Mã phiếu | `genCodeAtSteps` chứa `RfaOtherStep.Started` -> `generateCode` | Không đổi | giống nhau | |
| Auto-add checker | Chỉ khi có `nextRfaStatus` hoặc `listUuidStepJump`: `handleAutoAddChecker` | Không đổi (khối này không có trong diff) | giống nhau | |
| Activity log START_WORKFLOW | Có `relatedItems` (title các phiếu liên quan), `mainForm` gồm mọi field eform (kể cả rỗng, kể cả hidden) | Bỏ `relatedItems`; `mainForm` bỏ field `hidden` và field rỗng (`isEmpty(val)`); không `await` ghi log | [V4] | Nhật ký ở v4 gọn hơn: không còn dòng phiếu liên quan, không có field trống/ẩn |
| Auto-share (người nhận) | `autoShareRequestWith` của requestType -> `newReferers` (luôn) + `referrers` cũ. Ghi `referrers` | (a) `userGroupNeedShareWithRequester` nếu người trình thuộc `userGroupRequester` thì thêm nhóm đó vào referrers; (b) snapshot `autoShareRequestWithIds`, chỉ thêm vào referrers nếu `typeSetting.approversStepCanShare` trống hoặc chứa uuid bước đầu; (c) luôn ghi `typeSetting.autoShareRequestWith = snapshot` để `workflow-approve` dùng lại | [V4] | Hành vi share khác: v4 có thể chưa share ở bước đầu và share ở bước được cấu hình |
| Hạn tự hủy | `typeSetting.dateAutoCancel` nếu `autoCancelRequestSettings` có `autoCancelRequestAfter==='1'` | Không đổi | giống nhau | |
| Phòng họp: đánh dấu lịch | Ghi `historyUsingRoom` vào eform | Chỉ đổi `paginate` -> `findAll` | giống nhau | |
| Đơn hàng văn phòng phẩm | Không có | Nếu `requestType.id === ID_REQUEST_TYPE_STATIONERY_ORDER`: `updateHasOrderStationery(request.id, userId)` | [V4] | Chỉ v4 |
| Quyền xem phiếu liên quan | Chỉ khi `runPostActions && rfaRelatedItemsId?.length`: `decentralizaViewRelatedItem(...)`, có `.catch` log lỗi | Khi `rfaRelatedItemsId?.length`: gọi KHÔNG `.catch` (fire-and-forget) | [DOJI] (v35) | v4 nếu reject thì thành unhandled rejection |
| Phân quyền + mail sau trình | `runPostActions` true: `runAfterStartWorkflow(id, false)` = chạy nền `breakPermissionAfterStartWorkflow` + `sendEmailAfterStartWorkflow(id, false)` (đều có `.catch` log). Không truyền cờ thì KHÔNG làm gì (FE cũ tự gọi 2 API) | LUÔN chạy: `updateUserHandle`, `sendMessageWebsoket`, `breakPermissionAfterStartWorkflow(itemId)`, `sendEmailAfterStartWorkflow(itemId, undefined, disableSendMail)` (không await, không `.catch`) | [DOJI] vs [V4] | Người gọi nội bộ (job, tích hợp) ở v35 không tự sinh quyền/mail, ở v4 có (trừ khi `disableSendMail`) |
| Tự phê duyệt | Không có | Nếu `firstStep.autoApproveWhenApproverIsRequester`: so sánh người duyệt task đầu với người trình (theo `user` hoặc `principal`), chỉ khi `allApproverInCurrStep.length===1`; mô tả = appsetting `AUTO_APPROVE_WHEN_APPROVER_IS_REQUESTER_DESCRIPTION` hoặc `'Tự động phê duyệt'`; gọi `wfApproveService.approveWorkflow(...)` | [V4] | Phiếu có thể đi qua bước 1 ngay khi trình |
| Tích hợp ngoài | Không | `wfService.handleAutoIntegration('apiIntegrations_start', request, user, undefined, disableSendMail)` | [V4] | Chỉ v4 |
| Lỗi | `logger.error`, nuốt | `console.error`, nuốt | [?] | Không đổi nghiệp vụ |

#### Luồng 3: Gửi mail + phân quyền sau khi trình (`sendEmailAfterStartWorkflow`, `breakPermissionAfterStartWorkflow`)

| Bước logic | v35 | v4 | Nhãn | Hệ quả khi merge |
|---|---|---|---|---|
| Phân quyền thư mục RFA (`breakPermissionAfterStartWorkflow`) | Cấp quyền cho approver, referrers, groups auto-share trên thư mục chính/đính kèm/`_WorkflowTask` | Y hệt, và THÊM trước đó: `performPermissionToRFAFolder(... roleDefs:[Edit], removeOrAssign:'remove')` cho principal người đang thao tác + `groupIds`, trên cả `action:'main'` và `'attach'` | [V4] | v4: người trình mất quyền sửa file ngay khi trình. v35 giữ nguyên quyền |
| Mail phê duyệt cho approver | `sendMailToApproves(newTasks, request)` | Thêm `undefined, disableSendMail`; hàm trả về danh sách `uuid` task đã gửi qua Power Automate, các task đó bị loại khỏi nhánh mail TASK_SUBMIT chung | [V4] | Tránh gửi trùng; cần merge cả `workflow-sendemail.service` |
| Điều kiện mail TASK_SUBMIT | `ENABLE_EMAIL_APPROVE` bật và `!disabledSendMailApprove` | Thêm `&& !disableSendMail`; dùng `DISABLE_SEND_MAIL_BY_LOGIN_NAME` để không dùng `loginName` làm email dự phòng cho user trong nhóm | [V4] | Cấu hình mới |
| Thông báo cho quản lý trực tiếp của approver | Lấy `approver.user.directManager.principal` từ `newTasks` | `workflowSendEmailService.getDirectManagerIdsOfApproversTurn(request, newTasks, currentUser)` | [V4] | v4 có logic tính quản lý riêng (xem ở nhóm sendemail) |
| Thông báo approver các bước sau | Không có | Nếu `notification.allowNotifyNextApproversOnSubmit`: gom approver các bước >1, bỏ người đã ở bước 1, gửi template `TASK_SUBMIT_NEXT_APPROVERS` (action `NotifAction.SUBMIT_NEXT_APPROVERS`), tạo thông báo ECM `createNotifEcmFromRfa` | [V4] | Chỉ v4 |
| Mail chia sẻ auto-share / referrers | Luôn gửi (`allowNotifyAutoShareStartWF` cho autoShares; referrers khác autoShares luôn gửi) | Chỉ gửi nếu appsetting `RFA_CAN_SEND_SHARE_MAIL` bật; gọi `sendMailUpdateReferrers({request, action:'add', sendTo, shareContent})` (chữ ký object) | [V4] | Mặc định (nếu appsetting chưa bật) v4 không gửi mail chia sẻ lúc trình |

#### Luồng 4: Trình lại `POST /workflow-actions/restart` -> `restartWorkflow`

| Bước logic | v35 | v4 | Nhãn | Hệ quả khi merge |
|---|---|---|---|---|
| Controller / payload | Body `{request, comment}`; gọi `restartWorkflow(request, comment, undefined, undefined, undefined, undefined, true)` (tham số 7 `runPostActions`). Vẫn gọi webhook `WEB_HOOKS_AFTER_RESUBMIT_WORKFLOW` trong try rỗng | Body `{request, comment, listUuidStepJump, restartWfReqAutoCancel}` (Joi cho phép); gọi `restartWorkflow(request, comment, listUuidStepJump, undefined, undefined, restartWfReqAutoCancel)` | [DOJI] (cờ) / [V4] (listUuidStepJump, restartWfReqAutoCancel) | v4 FE (`restartWorkflowCar`) truyền `listUuidStepJump=[jumpStepUuid]` và `restartWfReqAutoCancel=true` để trình lại phiếu xe nhảy bước. v35 FE chưa có |
| Quyền | `checkAuthor`; sai thì `return new C403Exception(...)` (cả hai bản đều `return`, không throw) | Không đổi | giống nhau | Cả hai trả object lỗi chứ không ném |
| Trạng thái cho phép | Phải `Returned` (hoặc `Cancelled` nếu `CAN_RESUBMIT_CANCELLED_REQUEST` có giá trị) trừ khi `restartWfReqAutoCancel`; sai -> `throw 'The status of request has been changed!'` | Không đổi | giống nhau | |
| Ràng buộc trình lại sau hủy | `RESUBMIT_AFTER_CANCELLATION_CONFIG`: `isRequesterCancel` thì chỉ người hủy được trình lại; `withinDays` quá hạn -> `Submission deadline has passed!` | Không đổi | giống nhau | |
| Round mới | round lớn nhất của task + 1 | Không đổi | giống nhau | |
| Lọc bước | Không | Khi KHÔNG có `listUuidStepJump`: `removeDuplicateSteps` + `skipWhenNoHandler` + `skipWhenDuplicateRequester` (giống khi trình lần đầu) | [V4] | Trình lại có thể bỏ bước. Nếu có nhảy bước thì không lọc |
| Task mới / workflow | Tạo task bước đầu round mới, workflow `IN_PROGRESS`, `convertPdfBeforeSigning` | Không đổi | giống nhau | |
| Cập nhật phiếu | `status WaitingForApproval`, `viewers`, `workflowHistory` (RESUBMIT_WORKFLOW, mô tả = comment hoặc `lastConfig.comment` hoặc 'Restart-Workflow'), `upcomingApprovers`, `reSubmissionForApprovalDate`, `customStatus ''`, `supportersReviewed` bỏ người đã là approver | Thêm `workflow: {...config: newConfigs}` ghi đè steps đã lọc | [V4] | |
| Tạo lại checker/supervisor | `ENABLE_REASSIGN_CHECKER_SUPERVISOR_TASK` -> `addCheckerSupervisor` | Không đổi | giống nhau | |
| Hậu xử lý | `runPostActions` -> `runAfterStartWorkflow(requestId, true)`: breakPermission + gửi mail loại RE_SUBMIT. FE v35 đã BỎ 2 lời gọi API riêng (`ActionBar.tsx`, mobile `ButtonAction.tsx`) | BE KHÔNG tự làm. Thêm `handleSendMailShare(...)`, `updateUserHandle`, websocket, `handleAutoIntegration('apiIntegrations_reStart')`. FE v4 `ActionBar.tsx` vẫn gọi `workflowService.breakPermissionAfterStartWorkflow` + `sendEmailAfterStartWorkflow(id, true)` sau `restartWorkflow` | [DOJI] vs [V4] | Quan sát người dùng như nhau (mail + quyền vẫn có) nhưng nơi thực hiện khác nhau. Nếu merge BE v35 + FE v4 sẽ GỬI MAIL HAI LẦN; nếu BE v4 + FE v35 sẽ KHÔNG gửi |
| Giá trị trả về | `resultReq` (phiếu) | Không đổi | giống nhau | |

#### Luồng 5: Yêu cầu thay đổi `POST /workflow-actions/request-to-change` -> `requestToChange`

| Bước logic | v35 | v4 | Nhãn | Hệ quả khi merge |
|---|---|---|---|---|
| Payload từ FE | `{requestId, taskId, approverNote, sendMailByTemplate, updateReferrers, shareOutside, requestTaskAttachments}` | `{..., requestToChangeDuedate}`, KHÔNG có `requestTaskAttachments`. FE v4 gửi `form.getFieldValue('duedate') \|\| 0` | [DOJI] (`requestTaskAttachments`) / [V4] (`requestToChangeDuedate`) | Joi `workflowRequestToChangeValidation` của mỗi bản chỉ cho phép field của bản đó; merge phải gộp cả hai nếu muốn giữ cả hai tính năng |
| Ai được làm | `checkApprover(task.approver.id, user, task.checker?.id)` hoặc ủy quyền (`checkIsDelegated`); sai -> `return 'The current user has no permissions!'` | Thêm `isAdmin`: `canAccessAny([AdminRFA])` hoặc user nằm trong `requestType.groupAdmin.users` hoặc `category.groupAdmin.users`; cho phép nếu approver \|\| ủy quyền \|\| admin | [V4] | Admin thao tác thay approver; `originApprover` của task người trình = principal admin |
| Trạng thái task | `COMPLETED` hoặc `PENDING` -> `throw 'The status of task has been changed!'` | Không đổi | giống nhau | |
| Nhãn nút | `buttonLabelSetting.labelButton_requestToChange` lưu vào action | Không đổi | giống nhau | |
| Hạn xử lý người được yêu cầu | Không | Nếu `requestToChangeDuedate` (kể cả 0) và có `currentStep`: ghi vào `currentStep.requestToChangeDuedate` rồi `updateOne(workflow)` (đổi cấu hình bước trên phiếu). Khi tạo task người trình: nếu `currentStep.requestToChangeDuedate` truthy thì `getDuedate([requester.principal.id], giá trị)` -> `dueDate` task | [V4] | Task `REQUEST_TO_UPDATE` có hạn |
| Nhảy bước thay vì chờ | Không có | Tìm đích: `stepJumpSetting.jumpSetting_request_to_update`; nếu `stepJumpRules` khớp rule `action==='request_to_update'` (đánh giá `evaluateStepJumpRules` trên eform + request) thì đích = `targetStepUuid` của rule đầu tiên. Đích khác bước hiện tại -> `jumpStepOnRequestToChange` (xem dưới). Đích trùng bước hiện tại -> dùng như `stepJum` để chọn người nhận task | [V4] | Lỗi nhảy bước bị ném ra client (`RequestToChangeJumpError`), khác với thân hàm còn lại (nuốt lỗi) |
| Task cùng bước bị dừng | Mọi task `DRAFT/IN_PROGRESS` cùng `uuid` + `round` -> `PENDING` (kèm action). Nếu `enableRequestForSupplement` chỉ task của chính người yêu cầu | Lọc thêm theo `supplementaryRequestHandlingMethod` (mặc định `STOP_APPROVAL_PROCESS` = như v35): `RESUME_APPROVAL_PROCESS` -> không dừng task nào; `STOP_APPROVAL_PROCESS_FOR_SUPPLEMENT_REQUESTER` -> chỉ dừng task mà approver là chính người yêu cầu hoặc nhóm của họ; (vẫn áp `enableRequestForSupplement`) | [V4] | Cho phép phê duyệt song song trong lúc chờ bổ sung |
| Task cho người trình | Approver = `requester.principal.id` hoặc `createdBy.principal._id`, status `REQUEST_TO_UPDATE`, `parentId = taskId` | `approver = stepJum?.approver?.id \|\| requester.principal.id \|\| createdBy...`, thêm `dueDate`; `originApprover` = admin nếu `isAdmin`; không giữ lại biến `pingTask` | [V4] | |
| Trạng thái phiếu | `status = RequestToUpdate` luôn | Chỉ set `status = RequestToUpdate` + `customStatus = stepJumpSetting.status_request_to_update` khi chế độ `STOP_APPROVAL_PROCESS`, hoặc chế độ chỉ dừng-người-yêu-cầu và không còn task `IN_PROGRESS/DRAFT` nào khác (`isAllPending`); các chế độ khác giữ nguyên status | [V4] | Phiếu có thể vẫn "đang chờ duyệt" khi đang xin bổ sung |
| Ghi dữ liệu thêm | `workflowHistory.push(currentTask.id)`, activity `CREATE_PING_PONG_TASK` | + `updateUserHandle` (người đang xử lý), `sendMessageWebsoket`; activity không `await` | [V4] | |
| File đính kèm của yêu cầu | Nếu `requestTaskAttachments?.length`: `updateOne(taskId, {requestTaskAttachments: uniqBy([...cũ, {taskId: pingTask.id, attachments}], taskId)})` TRƯỚC khi gửi mail | Không có trong BE; FE v4 sau khi gọi API xong mới `workflowTasksService.update({id: currentActiveTask.id, requestTaskAttachments})` | [DOJI] | Doji: mail có file đính kèm. v4: mail có thể gửi trước khi có file (chưa chắc, phụ thuộc `sendMailAfterWfAction2` đọc ở đâu) |
| Phân quyền | Chỉ khi `sendMail`: `breakPermissionAfterRequestToChange` (cấp `RoleDef.Edit` cho requester), chạy nền có `.catch` | Luôn gọi `breakPermissionAfterRequestToChange(requestId)` (không `.catch`), cùng nội dung hàm | [DOJI] (cờ/ nền) | Nội dung hàm giống nhau |
| Mail xác nhận | Chỉ khi `sendMail`: `sendMailAfterWfAction2('requestToChange', taskId, approverNote)` có `.catch` log | `notifyAfterRequestToChange`: `sendMailAfterWfAction2(...)` (không `.catch`) | [DOJI] vs [V4] | |
| Mail theo template | `runExtrasAfterWfAction` -> `requestService.sendMailByTemplate(templateCode, to, loginNames, cc, note, attachments, taskId)` | Giống nhưng thay `templateCode` bằng code của email cấu hình ở bước `stepJumpSetting.emailSetting_request_to_update` (tra `workflowEmailService.paginate({id})`) nếu có | [V4] | Template theo bước |
| Cập nhật referrers | `updateReferrersAndNotify` (cập nhật + gửi mail theo `isSendEmailNotification`, `customEmailCode`, file của task cha nếu PENDING) | `requestService.updateReferrers(requestId, newReferrers, action, sendTo, note, sendCc)` chỉ cập nhật, KHÔNG gửi mail, bỏ `customEmailCode`, `isSendEmailNotification`, `taskId` | [DOJI] vs [V4] | v4 có vẻ mất mail chia sẻ khi bấm yêu cầu thay đổi kèm chia sẻ (cùng kiểu với approve/keep-decision ở v4). Cần xác nhận với nghiệp vụ |
| Gửi người ngoài | `shareOutside` -> `requestService.shareOutside(requestId, mails, [], note, attachments, taskId, cc)` | Giống | giống nhau | |
| Tích hợp | Không | `handleAutoIntegration('apiIntegrations_requestToChange', request, user, {id: taskId, uuid})` | [V4] | |

Chi tiết `jumpStepOnRequestToChange` (chỉ v4) [V4]:
- Gọi `wfService.updateStepJump('request_to_update', currentTask, listStep, actionCurTask, ..., targetStepUuid)` lấy `nextStep`, `nextRound`, `status`. Không có bước tiếp -> `Error('Not found next step!')`; bước không có approver -> `Error('Step ... has no approver to create next task')`.
- Tạo task bước đích (status `IN_PROGRESS`, outcome `DRAFT`, round `nextRound`, hạn xử lý theo `nextStep.dueDate`), sinh PDF trước ký, rồi MỚI đóng task hiện tại và mọi task đang mở cùng bước/round: status `COMPLETED`, outcome `AUTO_APPROVED`; hủy task con `REQUEST_TO_SUPPORT/REQUEST_TO_UPDATE` (outcome `AUTO_CANCELED`).
- Ghi `workflowHistory`, `customStatus = nextData.status`, `upcomingApprovers`; xóa file tự sinh (`handleRemoveAutoCreatedFiles`); nếu bật `ENABLE_SAVE_MAIN_DOCS_BY_ROUND` và sang round mới thì `cloneFileForNewRound`; `updateUserHandle`, websocket, activity `CREATE_PING_PONG_TASK` kèm `jumpToStep`, `breakPermissionAfterActionWorkflow`.
- Không tạo task `REQUEST_TO_UPDATE` cho người trình; sau đó vẫn gọi `notifyAfterRequestToChange` (mail, template, referrers, shareOutside, tích hợp). Phiếu không ở trạng thái `RequestToUpdate`.

#### Luồng 6: Trả lời yêu cầu thay đổi `POST /workflow-actions/apply-change` -> `applyChange`

| Bước logic | v35 | v4 | Nhãn | Hệ quả khi merge |
|---|---|---|---|---|
| Payload | `{requestId, taskId, approverNote, shareOutside}`, gọi `applyChange(requestId, taskId, note, true, shareOutside)` | `{requestId, taskId, approverNote}`, gọi `applyChange(requestId, taskId, note, true)` | [DOJI] (`shareOutside`) | v4 FE không truyền `shareOutside` cho resume (và FE v4 không tự gửi nữa) nên mail người ngoài khi "trả lời yêu cầu" có vẻ không được gửi ở v4 (chưa chắc form có hiển thị ô email ngoài khi resume) |
| Chặn khi chờ hủy | `request.customStatus === WaitingForCancellation` -> `return 'Changes cannot be applied while ...'` | Không đổi | giống nhau | |
| Ai được làm | approver của task hoặc `requester.id` hoặc `createdBy.id` (người tạo trình hộ) hoặc ủy quyền | Thêm `isAdmin` (AdminRFA / groupAdmin requestType / category) | [V4] | Admin trả lời thay |
| Hoàn tất task yêu cầu | Task con: `outcome APPROVED`, `completedDate`, `completedBy`, `approver = user hiện tại`, action `APPLY_CHANGE` | Không đổi | giống nhau | |
| Chọn task PENDING để mở lại | Nếu `enableRequestForSupplement` ở bước cha và còn >1 task `REQUEST_TO_UPDATE` đang `DRAFT` thì chỉ mở task con của đúng cha (`queryId.id=parentId`); ngược lại mở mọi task `PENDING` của phiếu | Thêm: nếu chế độ `supplementaryRequestHandlingMethod != STOP_APPROVAL_PROCESS` và có `parentId` thì luôn chỉ mở task của cha | [V4] | Hỗ trợ chế độ song song |
| Trạng thái phiếu | `WaitingForApproval`; nếu còn task `REQUEST_TO_UPDATE` `DRAFT` (có `enableRequestForSupplement`) thì giữ `request.status \|\| RequestToUpdate` | Giống, thêm: chế độ `STOP_APPROVAL_PROCESS_FOR_SUPPLEMENT_REQUESTER` -> `WaitingForApproval` nếu còn task `IN_PROGRESS` ngược lại `RequestToUpdate`; ghi `customStatus = stepJumpSetting.status_resume` nếu có | [V4] | |
| Tính lại hạn xử lý | Không | Với `processingTimeCalculationMethod` = `ExclusionOfInformationProvisionTime` hoặc `CalculateAgainFromTheBeginningWhenReceivingResults`: tính lại `dueDate` task `PENDING` của bước (giữ nguyên nếu thời điểm bắt đầu pending đã quá hạn; cách 1 trừ các khoảng thời gian đã dùng, cách 2 tính lại từ lúc nhận kết quả) | [V4] | Thay đổi hạn xử lý sau khi bổ sung. Chỉ v4 |
| Phân quyền + mail | Chỉ khi `sendMail`: `breakPermissionAfterApplyChange` (gỡ `Edit` của requester nếu `requesterCanEditFile` tắt; truyền `userIds:[requester]`), `sendMailAfterWfAction2('applyChange', taskId, note)`, `runExtrasAfterWfAction(..., shareOutside)` (đều nền, có `.catch`) | `breakPermissionAfterApplyChange(requestId)` luôn gọi; hàm đổi: gỡ `Edit` của CHÍNH NGƯỜI ĐANG THAO TÁC (`currentUser.dbUser.principal.id`) trên cả `main` và `attach` (không phải của requester); `sendMailAfterWfAction2('applyChange', taskId, note, undefined, stepConfig)` | [V4] (logic gỡ quyền) / [DOJI] (nền, shareOutside) | Hành vi quyền khác: v35 gỡ quyền Edit của requester khi chưa cho requester sửa file; v4 gỡ quyền của người đang bấm |
| Tích hợp / người đang xử lý | Không | `updateUserHandle`, websocket (không gọi `handleAutoIntegration` cho applyChange) | [V4] | |
| Kiểu trả về | `Promise<void>` hoặc string lỗi | `Promise<string \| undefined>` | [?] | |

#### Luồng 7: Phía FE (payload + luồng gọi)

| Điểm | v35 (Doji) | v4 | Nhãn | Hệ quả khi merge |
|---|---|---|---|---|
| `startWorkflow(requestId, rfaRelatedItemsId?)` | Giống chữ ký ở hai bản. v35 `RFADetail.tsx submitWorkflow`: tự tính `rfaRelatedItemsId = enableViewRelatedItemRFA ? ids : undefined` rồi gọi 1 API; ĐÃ BỎ `requestService.decentralizaViewRelatedItem`, `workflowService.breakPermissionAfterStartWorkflow`, `sendEmailAfterStartWorkflow` | v4 `RFADetail.tsx` (`01.rfa-detail/`) truyền `rfaRelatedItemsIid` (mảng, rỗng nếu tắt). KHÔNG còn gọi break/send (BE tự làm), nhưng nhánh `cancelByJob` của v4 cũng không gọi break/send | [DOJI] (gom API) | Với v4 BE đã tự làm sẵn. Lưu ý v35 giữ lời gọi break/send ở nhánh `cancelByJob`; v4 bỏ (chưa chắc backend AMV của v4 có tự làm vì `clients/amv-api` không có trong v4) |
| Lưu trước khi trình | `save(true, false, undefined, true)` | `save(true, false, undefined, true, true)` và kiểm tra `reqResult.isError` rồi dừng | [V4] | |
| `restartWorkflow` | `(requestId, comment)`; sau khi gọi KHÔNG gọi break/send (BE làm) | `(requestId, comment, listUuidStepJump?, restartWfReqAutoCancel?)`; vẫn gọi `breakPermissionAfterStartWorkflow` + `sendEmailAfterStartWorkflow(id, true)` sau đó | [DOJI] vs [V4] | Xem luồng 4 (nguy cơ gửi mail 2 lần/không gửi nếu trộn FE-BE khác bản) |
| `requestToChange` | thêm tham số cuối `requestTaskAttachments` (`newChildTaskAttachments` = file chỉ khi chưa có task con) | thêm tham số cuối `requestToChangeDuedate` | [DOJI] vs [V4] | Cần gộp cả hai nếu giữ cả hai tính năng |
| `applyChange` | `(requestId, taskId, note, shareOutside?)`; nhánh nhiều task chỉ gửi người ngoài 1 lần (`index === 0`) | `(requestId, taskId, note)`; tích lũy `taskIdSendMailArr` (biến chưa dùng trong luồng gọi) | [DOJI] vs [V4] | |
| Mail người ngoài | `shareOutsideByBE`: các action approve/reject/return/skip/decision/requestToChange/resume do BE gửi, FE chỉ gửi cho action còn lại | Payload `shareOutside` vẫn dựng và truyền cho approve/reject/return/decision/requestToChange (xem `WorkflowActionModal.tsx` dòng ~1357-1471); với resume (applyChange) FE v4 không truyền | [DOJI] | |
| Thư mục FE | `01.rfa-detail-new/` | `01.rfa-detail/` (đổi tên) | [V4] | Đường dẫn file khi merge khác nhau |

### Doji đã sửa gì ở nhóm này

Backend (`D:\temp7\ngo-backend`, nhánh deploy/doji):
- `098050283b` 2026-11-18, longh, Task 118030 "Đưa các api xử lý quy trình RFA về 1 API":
  - `workflow-actions.controller.ts`: `/start/:id` nhận body `rfaRelatedItemsId`, kiểm tra `createdBy`/`requester` mới được trình (403), truyền `runPostActions=true`; `/request-to-change` nhận và truyền thêm `sendMailByTemplate`, `updateReferrers`, `shareOutside`, `requestTaskAttachments`, `sendMail=true`; `/apply-change` nhận `shareOutside`, `sendMail=true`; `/restart` truyền `runPostActions=true`.
  - `workflow-start.service.ts`: thêm tham số `rfaRelatedItemsId`, `runPostActions` cho `startWorkflow`, `runPostActions` cho `restartWorkflow`; thêm `runAfterStartWorkflow(requestId, isResubmit)` chạy nền break-permission + sendEmail; gọi `decentralizaViewRelatedItem` trong BE.
  - `workflow-request-to-change.service.ts`: thêm `sendMail`, `sendMailByTemplate`, `updateReferrers`, `shareOutside`, `requestTaskAttachments` (lưu vào `requestTaskAttachments` task cha trước khi gửi mail); `applyChange` thêm `sendMail`, `shareOutside`; gọi `breakPermissionAfterRequestToChange/ApplyChange`, `sendMailAfterWfAction2(...)`, `runExtrasAfterWfAction(...)` nền, mọi lỗi chỉ log.
  - `workflow-sendemail.service.ts`: thêm `runAfterWfAction` và `runExtrasAfterWfAction` (gửi mail theo template, `updateReferrersAndNotify`, `shareOutside`); `type.ts` mới: `ISendMailByTemplate`, `IUpdateReferrers`, `IShareOutside`.
  - `request.service.ts`: thêm `updateReferrersAndNotify` (gọi `updateReferrers` rồi gửi mail chia sẻ nếu `isSendEmailNotification`, đính kèm file của task); phần thay đổi khác trong file này (sendMailByTemplate/shareOutside) chưa đọc kỹ.
  - Tác dụng: FE chỉ cần gọi 1 API cho mỗi hành động, BE tự phân quyền + gửi mail (comment trong code ghi "theo v35-1.1.16").
- `c4ed6fc208` 2026-11-18, longh "update": thêm `@Inject(forwardRef(() => WorkflowSendEmailService))` ở `workflow-request-to-change.service.ts` (sửa phụ thuộc vòng khi inject).

Frontend (`D:\temp7\ngo-frontend`):
- `92173887cd` 2026-11-18, Task 118030: `workflow-actions-service.ts` (thêm tham số `sendMailByTemplate`, `updateReferrers`, `shareOutside`, `requestTaskAttachments` cho các action; `applyChange` thêm `shareOutside`), `WorkflowActionModal.tsx` (dựng payload 1 API: `buildShareOutside`, `buildUpdateReferrers`, `buildSendMailByTemplate`; cờ `shareOutsideByBE`), `00.RFADetail.tsx` (bỏ gọi riêng `decentralizaViewRelatedItem`, `breakPermissionAfterStartWorkflow`, `sendEmailAfterStartWorkflow` ở nhánh trình thường), `ActionBar.tsx` và mobile `ButtonAction.tsx`/`00.RFAMobileDetail.tsx` (bỏ 2 lời gọi sau trình lại/trình), thêm `.plans/PLAN-118030.md`.
- Các commit FE Doji khác chạm cùng file (`5cb6bdc999`, `cca9742e52`, `1513dd1254`, `7a594df87c`, `d9af59f99c`, `1da2aea581`...) thuộc tính năng recall, không phải start / restart / request-to-change.

### Chưa chắc / chưa đọc

- Nuốt lỗi: cả hai bản bọc `startWorkflow`/`requestToChange`/`applyChange` trong `try/catch` chỉ log; `throw` bên trong (403, phòng họp, hóa đơn, `Workflow has no step`) không tới client nếu không có xử lý khác. Tôi chưa chạy thử để xác nhận phản hồi HTTP thật; chỉ dựa trên đọc code. Riêng v4 có ngoại lệ có chủ đích: lỗi nhảy bước trong `requestToChange` được ném lại (`RequestToChangeJumpError`).
- "v35-1.1.16" trong comment commit 118030 là gì (có thể là nhánh/bản phát hành khác), tôi không xác định được; do đó không chắc phần nào của 118030 được Doji sao chép từ nguồn nào. Các khác biệt đều đã gắn nhãn theo việc có/không có trong commit Doji.
- Việc v4 mất mail chia sẻ khi `updateReferrers` trong requestToChange/approve/keep-decision là suy luận từ code (gọi `updateReferrers` thô, không gọi `sendMailUpdateReferrers`); chưa xác nhận v4 có chỗ khác gửi mail.
- v4 FE không truyền `shareOutside` cho resume: chưa kiểm tra form có hiển thị ô email người ngoài khi resume hay không.
- Thứ tự file/mail trong `requestToChange` của v4: chưa đọc `sendMailAfterWfAction2` (nhóm sendemail) để biết mail có lấy file đính kèm hay không, nên không kết luận được v4 mail thiếu file.
- Chưa đọc sâu: `wfService.updateStepJump` (v4 mở rộng tham số `targetStepUuid`), `resolveRuleApprover`/`evaluateRule` (`workflow-rule-approver.service.ts`), `getDuedate` nhánh tính thời gian đã dùng, `handleAutoIntegration`, `sendMailToApproves` (valid cho nhóm khác), `updateStepJumpStartWorkflow`.
- `approversStepCanShare` có tồn tại ở v35 (4 file) nhưng không dùng trong start v35; chưa kiểm tra v35 dùng ở đâu.
- `clients/amv-api` (chỉ có trong v35) gọi `startWorkflow`/`restartWorkflow` với chữ ký cũ (không truyền `runPostActions`), nên các job AMV ở v35 không tự phân quyền/gửi mail ở BE; không có tương ứng trong v4 để đối chiếu.
- Nhánh `cancelByJob` ở FE v4 không gọi break/send; chưa kiểm tra backend AMV có tự làm hay không.


---

## Phê duyệt

Phạm vi đọc: backend `libs/rfa/src/services/workflow/{workflow-approve,workflow-keep-decision,workflow-approver-and-step}.service.ts`, `controllers/workflow-actions/*`, `controllers/workflow/*`; frontend `WorkflowActionModal.tsx`, `workflow-actions-service.ts`, `workflow-service.ts`, các nơi gọi approve ở trang todo/stamp/digital-sign. So bằng `git diff --no-index -w --ignore-cr-at-eol --ignore-blank-lines` (v35 = `D:\temp7\ngo-backend`, v4 = `D:\temp7\v4\backend-rfa`).

Quy ước nhãn: **[DOJI]** = nằm trong commit của deploy/doji từ 2024-10-08; **[V4]** = v4 tiến hoá thêm, v35 không có; **[?]** = không xác định được.

### Tóm tắt

- **[DOJI] Chỉ có 2 thay đổi Doji thật sự chạm vào 3 file service này.** (1) `43c781b0f0` (2025-08-07, Bug 96943 "Lỗi chức năng recall"): trong `approveWorkflow`, khi tạo action phê duyệt thì lọc bỏ action `APPROVE_TASK` cũ của task (`...(task.action||[]).filter(a => a.actionType !== APPROVE_TASK)`), để phê duyệt lại sau recall không bị nhân đôi dòng "Phê duyệt" trong lịch sử. (2) `098050283b` + FE `92173887cd` (2026-11-18, Task 118030 "Đưa các api xử lý quy trình RFA về 1 API"): BE tự làm việc sau action (phân quyền xem, gửi mail, cập nhật người nhận thông tin, gửi mail ngoài) thay vì FE gọi nhiều API. Các thay đổi còn lại trong 3 file là format prettier.
- **[V4] Task 118030 của Doji là bản "port" của một tính năng v4 đã có.** Chính comment trong code Doji ghi "theo v35-1.1.16". v4 đã có cùng các tham số (`requestId, sendMail, sendMailByTemplate, updateReferrers, shareOutside`) nhưng làm khác: v4 gọi trực tiếp trong từng service (`breakPermissionAfterActionWorkflow`, `sendMailAfterWfAction`, `requestService.updateReferrers`, `requestService.shareOutside`), còn Doji gom vào hàm mới `WorkflowSendEmailService.runAfterWfAction` / `runExtrasAfterWfAction` (chạy nền có `.catch` log). Hành vi người dùng gần như trùng; khác ở chỗ bắt lỗi nền và phạm vi (xem luồng keep-decision).
- **[V4] `approveWorkflow` ở v4 lớn gấp ~2 lần (787 → 1461 dòng), toàn bộ phần thêm là tính năng v4 mới**: admin của loại tờ trình/danh mục được duyệt thay; tự duyệt khi người duyệt = người trình; chọn lại người duyệt bước kế (`needRepickApprover`, tham số `approvers`); chọn bước nhảy tới (`stepApproved`, kể cả `END_PROCESS`); chọn approver bước kế theo trường tuỳ biến hoặc theo rule (`rulesSelectApprover`); trả phiếu về người trình theo rule nhảy bước (`returnToRequester`); đóng cả task con `REQUEST_TO_UPDATE`; kiểm soát mượn/trả tài liệu, xuất kho; cập nhật eForm sau duyệt; `CONFIG_APPROVED_REQUEST`; auto-share theo bước; webhook ECM; mail thông báo "tiến trình bước N"; tạo DMS có điều kiện ký số nhúng.
- **[V4] Sai khác hành vi quan trọng nếu merge nhầm theo hướng Doji**: v35 khi duyệt bước cuối chỉ giữ `customStatus` cho danh mục đặt xe/phòng họp, còn lại xoá về rỗng; v4 luôn lấy `nextData.status` từ rule/step-jump (có thể ra trạng thái tuỳ biến cho mọi danh mục).
- **[V4] `workflow-approver-and-step.service.ts`**: v4 thêm tự động thêm thư ký của lãnh đạo khi thêm approver (`stepAddSecretaries`), `needRepickApprover`, `copyApproverOfStep` (bước copy người duyệt từ bước gốc), `copyStep` (hàm mới + route `/workflow/copy-step`), thêm bước "above" khi workflow đang chạy thì xoá task bước hiện tại và tạo task cho bước mới, `isStepActive` tính lại, `skipSendMail`. v35 chỉ khác bản gốc đúng 4 dòng phân quyền của task 118030 (`breakPermissionAfterAddTask`).
- **[?] Hai chỗ lệch giữa FE và BE cần lưu ý khi ghép**: (a) v4 BE `workflowKeepDecisionValidation` đã bỏ `shareOutside` nhưng v4 FE vẫn gửi `shareOutside` trong `keepDecisionWorkflow` → Joi mặc định không cho key lạ, nếu `shareOutside` khác null thì sẽ bị 400. (b) `changeChecker`: Doji BE tự phân quyền cho checker mới; v4 BE không, thay vào đó v4 FE gọi `breakPermissionAfterAddTask` riêng. Ghép FE Doji lên BE v4 (hoặc ngược lại) sẽ mất bước phân quyền này.
- **Route đổi tên (ngoài 3 file nhưng cùng controller)**: v35 `/workflow-actions/recall-workflow` ↔ v4 `/workflow-actions/revoke-workflow` (service `WorkflowRecallService` ↔ `WorkflowRevokeService`); v4 có thêm `/approve-automate-auth`, `/reject-automate-auth`, `/cancel-by-ecm`, `/workflow/copy-step`, `/workflow/load-workflow-task/:id`.

### So sánh từng luồng

#### 1. `approveWorkflow` (POST `/workflow-actions/approve`)

**1a. Chữ ký và payload**

| Bước logic | v35 | v4 | Nhãn | Hệ quả khi merge |
|---|---|---|---|---|
| Tham số service | `(taskId, approverNote, approverEmail, autoApprove, recursive, selectedDepartment, isJobAutoApprove, dataEform, requestId, sendMail, sendMailByTemplate, updateReferrers, shareOutside)` | thêm 5 tham số cuối: `approvers`, `createDms`, `stepApproved`, `dataEformRequest`, `disableSendMail`; trả về `Promise<RequestEntity>` | [DOJI] 5 tham số `requestId..shareOutside` (task 118030); 5 tham số cuối [V4] | Controller + Joi validation phải đi cùng service. Joi v35 `workflowApproveValidation` không có `approvers/createDms/stepApproved/dataEformRequest/disableSendMail` nên FE v4 gọi vào BE v35 sẽ bị 400 |
| Controller | `@Post('/approve')`, luôn truyền `sendMail=true` | thêm `@SkipSessionCheck()`, truyền thêm 5 field mới | [V4] | `SkipSessionCheck` cho phép gọi không cần kiểm tra session (v4 hạ tầng); không có ở v35 |
| FE gọi | `approveWorkflow(taskId, comment, autoApprove, selectedDepartment, dataEform, requestId, sendMailByTemplate, updateReferrers, shareOutside)` | thêm `approvers` (người chọn lại), `createDms = !checkRequireAtt`, `stepApproved` (uuid bước nhảy hoặc `'END_PROCESS'`) | [V4] | FE v4 có UI chọn lại người duyệt và chọn bước nhảy; FE Doji không có |
| Duyệt hàng loạt từ trang todo | `approveWorkflow(e, comment)` | giống | cả hai | Không truyền `requestId` nên không phân quyền lại sau duyệt, nhưng controller luôn `sendMail=true` nên mail vẫn gửi |

**1b. Kiểm tra quyền và chặn đầu vào**

| Bước logic | v35 | v4 | Nhãn | Hệ quả khi merge |
|---|---|---|---|---|
| Ai được duyệt | `isApprover = wfService.checkApprover(task.approver.id, currentUser, task.checker?.id)`; hoặc `isDelegeted = delegationService.checkIsDelegated(taskId, task.approver.id, currentUser)`; ném `'The current user has no permissions!'` nếu không phải approver/ủy quyền, không `recursive`, không `isJobAutoApprove` | cộng thêm `isAdmin` = user thuộc `request.requestType.groupAdmin.users` hoặc `request.category.groupAdmin.users`: `isApprover = checkApprover(...) \|\| isAdmin` | [V4] | v4 cho admin loại phiếu/danh mục duyệt thay; v35 không. Người dùng Doji là admin nhóm sẽ KHÔNG duyệt thay được ở v35 |
| Cần chọn lại approver bước kế | không có | Trước khi load task: `wflTaskService.handleCheckNextStepNeedRepickapprover(requestId, taskId, stepApproved)`; nếu bước kế `needRepickApprover` mà `approvers` rỗng: `throw new Error('Cần chọn lại người approver')`; nếu có thì `handleChaneApprover(...)` ghi lại `step.approver/approverWithDepInfos`, đặt `needRepickApprover=false`, copy sang các bước có `copyApproverOfStep`, và thêm vào `request.viewers` | [V4] | Hàm kiểm tra chỉ hoạt động khi app setting `ALLOW_EMPTY_APPROVER_FROM_STEP2` bật, task đang `IN_PROGRESS`+`DRAFT`, phiếu `WaitingForApproval` (đã đọc `workflow-task.service.ts:1596`) |
| Kiểm tra xe/phòng họp (customStatus) | khi `request.customStatus` thuộc danh sách chờ chọn xe: `validateCarPicker(eform.dataEform)` ném `Xe ... đã được sử dụng.`; phòng họp thì cập nhật `meetingRoomPicker` vào eForm | giống, chỉ đổi `paginate` → `findAll` và `eformService.updateOne(..., {user: currentUser.dbUser})` (ghi kèm người sửa) | [V4] chỉ khác về audit | Cùng hành vi nghiệp vụ |
| Tự duyệt khi người duyệt là người trình | không có | nếu `currentStep.autoApproveWhenApproverIsRequester` và approver chính là requester và bước chỉ có 1 người: ghi `description` bằng setting `AUTO_APPROVE_WHEN_APPROVER_IS_REQUESTER_DESCRIPTION` (mặc định `'Tự động phê duyệt'`), `outcome = TaskOutcome.AUTO_APPROVED` thay `APPROVED` | [V4] | Doji không có; v4 `workflow-start.service` cũng gọi `approveWorkflow` cho trường hợp này |
| Action phê duyệt ghi vào task | `[...task.action.filter(a => a.actionType !== APPROVE_TASK), {actionType: APPROVE_TASK, label_button_action, description: approverNote, completedDate, completedById, selectedDepartment}]` | giống, `description` đổi thành text tự duyệt khi auto | **[DOJI]** phần `.filter(...)` (43c781b0f0, Bug 96943). v4 CŨNG có đúng dòng filter này (không có trong diff) | v4 đã có sẵn, nên khi merge phần này không xung đột. [?] không rõ v4 tự có từ trước hay đã port từ Doji |

Trích đoạn Doji (v35, cũng có ở v4):
```ts
...(task.action || []).filter((action) => action.actionType !== WorkflowActionType.APPROVE_TASK),
{ actionType: WorkflowActionType.APPROVE_TASK, label_button_action, description: approverNote, ... }
```
Ý nghĩa: sau recall, task quay lại `IN_PROGRESS` vẫn giữ `action[]` cũ. Không lọc thì lần duyệt lại sẽ có 2 phần tử `APPROVE_TASK`.

**1c. Đóng task con và hoàn thành task hiện tại**

| Bước logic | v35 | v4 | Nhãn | Hệ quả khi merge |
|---|---|---|---|---|
| Task con cần đóng (khi không `recursive`) | `paginate({parentId: taskId, status: REQUEST_TO_SUPPORT, outcome: DRAFT})` | `findAll({parentId, status: {$in:[REQUEST_TO_SUPPORT, REQUEST_TO_UPDATE]}, outcome: DRAFT})` | [V4] | v4 đóng cả yêu cầu điều chỉnh (REQUEST_TO_UPDATE) còn treo khi người duyệt bấm duyệt; v35 để nguyên task REQUEST_TO_UPDATE |
| Ghi task con | `outcome=AUTO_CANCELED`, `completedDate`, `completedBy`, action `AUTO_CANCEL_TASK`, `description:'Auto-Cancel'` | `description` lấy từ app setting `CANCEL_NOTE` (mặc định `'Auto-Cancel'`), ghi `jobAction=AUTO_APPROVED` nếu job, ghi kèm `{user}` | [V4] | Khác text lịch sử |
| Cập nhật phiếu sau khi đóng task con | `requestService.updateOne(id, {supportersReviewed})` (chỉ task REQUEST_TO_SUPPORT được cộng vào `supportersReviewed` ở v4; v35 cộng tất cả) | thêm `status: RfaStatus.WaitingForApproval` nếu có task REQUEST_TO_UPDATE bị đóng | [V4] | Phiếu đang "Yêu cầu bổ sung" sẽ trở về "Chờ phê duyệt" ở v4 |
| Hoàn thành task | `status=COMPLETED, outcome=APPROVED, completedDate, completedBy, action, dataEform (merge)` | thêm `jobAction` (khi do job tự bỏ qua quá hạn) | [V4] | Field `jobAction` là field mới ở task v4 |
| Đếm task còn mở trong bước | `paginate(...).count === 0` | `count(...) === 0` | [V4] chỉ tối ưu | Cùng điều kiện: không còn DRAFT/IN_PROGRESS/PENDING cùng `uuid`+`round` |

**1d. Chuyển bước (khi `isStepCompleted` hoặc đạt % pass step)**

| Bước logic | v35 | v4 | Nhãn | Hệ quả khi merge |
|---|---|---|---|---|
| Xác định bước cuối | `isLastStep = task.step === lastStepNo` | `isLastStep = task.step === lastStepNo \|\| stepApproved === 'END_PROCESS'` | [V4] | v4 cho phép kết thúc quy trình sớm theo lựa chọn bước nhảy |
| Gọi step-jump | `wfService.updateStepJump('approve', task, listStep, action, approverEmail, passByPercent, dataEform)` | thêm tham số cuối `stepApproved` | [V4] | `workflow.service.updateStepJump` (ngoài phạm vi của tôi) cũng phải tương thích chữ ký |
| Trả về người trình | không có | nếu `nextData.returnToRequester`: `wfService.returnRequestToRequester(task, currentUser)` và `statusRequest = nextData.status \|\| ''`; không tạo task bước kế | [V4] | Rule nhảy bước kiểu "trả về người tạo" |
| Tạo mã phiếu theo bước | `requestType.genCodeAtSteps` chứa `task.uuid` và `code` là `'-'` hoặc `'N/A'` → `requestService.generateCode` | giống | cả hai | Không đổi |
| Chọn approver bước kế | luôn `nextStep.approver` | 3 nguồn, tính trước khi tạo task: (i) `selfByCustomField` + `fieldNameCustom` → `workflowLoaderService.loadWorkflowTask(...)` lấy `DefaultSetting.config.steps[uuid].approver`; (ii) `approverType==='rule'` → `evaluateRule` trên `rulesSelectApprover`, rule khớp thì `workflowLoaderService.resolveRuleApprovers(...)`; (iii) nếu có đổi thì `handleChaneApprover` ghi lại vào `workflow.config`. `allApproverInCurrStep` = danh sách mới | [V4] | Cần `WorkflowLoaderService`, `buildExpressionParser/evaluateRule` (file `./type`) và `workflow-loader.service` — v35 không có |
| Tạo task bước kế | `approver: nextStep.approver`, `startDate`, `dueDate: listDuedate[i]`, `taskType`, `canEditEform/File`, `allApproverInCurrStep`, `originApprover` | giống nhưng dựa trên `approver` đã tính | [V4] | Cùng cấu trúc task |
| Tự duyệt task trùng | `autoApprove` hoặc setting `AUTO_APPROVE_DUPLICATED_TASK='true'` → nếu người này đã duyệt ở bước trước trong round và không có yêu cầu bổ sung chen giữa thì task mới `COMPLETED/AUTO_APPROVED` + action "Tự động phê duyệt - đã được phê duyệt tại bước X bởi Y" | giống; thêm `jobAction=AUTO_APPROVE_DUPLICATED_TASK`; tên người fallback `approver.group.name` nếu là group | [V4] | v35 hiển thị `undefined` nếu approver là group |
| Thứ tự `convertPdfBeforeSigning` | gọi trước `addAll(newStepTaskResult)` | gọi sau `addAll`, truyền thêm `newTasks[0].id` | [V4] | Chuyển PDF phụ thuộc id task mới |
| Sau khi tạo task | auto-cancel (`typeSetting.dateAutoCancel`), nếu mọi task mới đều AUTO_APPROVED thì đệ quy `approveWorkflow(newTasks[0].id, ..., recursive=true)` | thêm: `autoAddFileExportEformWhenApproval` → `wfService.handleAutoAddFile(request)`; auto-share theo bước (`typeSetting.approversStepCanShare` chứa uuid bước kế → thêm `autoShareRequestWith` vào `referrers`) | [V4] | v4 mở quyền xem cho nhóm chia sẻ tự động theo bước |

**1e. Phê duyệt bước cuối (hoàn tất phiếu)**

| Bước logic | v35 | v4 | Nhãn | Hệ quả khi merge |
|---|---|---|---|---|
| Hoàn tất workflow | `wfService.updateOne(workflow.id, {status: COMPLETED, outcome: APPROVED})` | giống, trước đó nếu `autoAddFileExportEformWhenApproval` thì `handleAutoAddFile` | [V4] | |
| Cập nhật phiếu | `{status: Approved, approvalDate: new Date(), ...codeInfo}` | thêm `referrers` = referrers cũ + `workflow.config.notification.withPeopleOrGroupApproved` | [V4] | v4 tự chia sẻ phiếu đã duyệt cho người/nhóm cấu hình |
| `customStatus` cuối | chỉ khi `category._id` = `ID_CATEGORY_CAR_BOOKING` hoặc `ID_CATEGORY_MEETING_BOOKING` thì `statusRequest = nextData.status \|\| ''`, ngược lại `''` | luôn `statusRequest = nextData.status \|\| ''` | [V4] | Doji: các danh mục khác luôn bị xoá trạng thái tuỳ biến khi duyệt xong. v4: có thể giữ trạng thái "đổi tên" theo rule |
| Tạo DMS | `if (requestType.creatDms)`: `createDMSFromRFA(task.request)` | `if (requestType.creatDms \|\| createDms)`: load lại request mới nhất rồi chỉ tạo DMS nếu KHÔNG có bước ký số nhúng (`embeddedDigitalSignature`) | [V4] | FE v4 gửi `createDms = !checkRequireAtt` |
| Đồng bộ file sang site khác | không có | nếu `request.clonedByReqId && item1 && drUrl`: `POST {drUrl}/rfa/requests/sync-file-from-request-approved-other-site` | [V4] | |
| Webhook sau hoàn tất | 1 danh sách (`WEB_HOOKS_AFTER_REQUEST_COMPLETED`), body `{taskId}` | 2 danh sách (thêm `..._INTEGATION_ECM_COMPLETE`), body `{taskId, id, userId}`; lỗi parse JSON log riêng; `callWebhooksAfterCompletedApprove(..., internal)` thêm header `x-internal-key` | [V4] | |

**1f. Ghi phiếu, log và tác vụ sau cùng**

| Bước logic | v35 | v4 | Nhãn | Hệ quả khi merge |
|---|---|---|---|---|
| Ghi `request` | `{workflowHistory, customStatus, ...codeInfo, upcomingApprovers}` | thêm `...status` (`RfaStatus.RequestToUpdate` nếu cấu hình `STOP_APPROVAL_PROCESS_FOR_SUPPLEMENT_REQUESTER` và tất cả task bước này đã xong mà còn task REQUEST_TO_UPDATE), `...dataStatusDocuments` (`documentBorrowStatus`: CONFIRMED/BORROWED/RETURNED theo `verifyBorrowTime/borrowedDocuments/returnedDocuments`) | [V4] | Mượn/trả tài liệu là tính năng v4 |
| Xuất kho | không có | `warehouseExport`: nếu `eform.dataEform.fromDate` đã quá hạn thì ghi `fromDate = now` vào eForm và log `oldData/newData` | [V4] | |
| Sau ghi phiếu | chỉ log hoạt động | `updateUserHandle`, `handleUpdateDataEform(dataEformRequest)` (merge vào eForm + `saveAdditionalInfo`), `CONFIG_APPROVED_REQUEST` (`handleLogicFollowConfig` cập nhật tờ trình gốc), `sendMessageWebsoket`, log không `await` | [V4] | |

**1g. Mail, phân quyền, tích hợp**

| Bước logic | v35 | v4 | Nhãn | Hệ quả khi merge |
|---|---|---|---|---|
| Duyệt qua mail (có `approverEmail`) | `await sendMailAfterWfAction('approve', taskId, currentUser)`; `await breakPermissionAfterActionWorkflow(requestResult)` | tương tự nhưng không `await`, và bỏ qua nếu `disableSendMail` | [V4] | |
| Duyệt từ UI (`!approverEmail && !recursive`) | `workflowSendEmailService.runAfterWfAction('approve', taskId, requestId, sendMail, sendMailByTemplate, updateReferrers, shareOutside)` (nền): `breakPermission` nếu có `requestId`; `sendMailAfterWfAction` nếu `sendMail`; `sendMailByTemplate`; `updateReferrersAndNotify`; `shareOutside`, từng việc có `.catch` log | gọi trực tiếp từng việc: `breakPermissionAfterActionWorkflow(requestId)`, `sendMailAfterWfAction` (nếu `sendMail && !disableSendMail`), `requestService.sendMailByTemplate`, `requestService.updateReferrers`, `requestService.shareOutside`; không `await`, không `.catch` | **[DOJI]** (118030, gom vào `runAfterWfAction`). v4 làm trực tiếp và đã có sẵn | Hành vi giống, v35 an toàn hơn khi lỗi (promise có catch). Lưu ý v4 dùng `requestService.updateReferrers` (không có bước "notify" riêng), Doji dùng `updateReferrersAndNotify` [?] chưa so thân hàm hai bên |
| Mail theo cấu hình thông báo flow | không có | `workflow.config.notification`: nếu bật `allowNotifyPeopleOrGroupApprovedStepN` và bước nằm trong `stepsSendMailWhenApproved` → gửi mẫu `TASK_PROGRESS_STEP_N` cho người/nhóm cấu hình (+ người tạo nếu `sendEmailToCreatedBy`) | [V4] | Doji không có mail "tiến độ bước N" |
| Tích hợp API tự động | không có | `wfService.handleAutoIntegration('apiIntegrations_approve', request, currentUser, {id, uuid}, disableSendMail)` | [V4] | |
| Lỗi khi duyệt | log lỗi rồi `throw error` | giống | cả hai | FE hiển thị `error.stack \|\| error.message` (Doji), `error.message \|\| error.stack` (v4) |

#### 2. `keepDecisionWorkflow` (POST `/workflow-actions/keep-decision`, "bảo lưu ý kiến")

| Bước logic | v35 | v4 | Nhãn | Hệ quả khi merge |
|---|---|---|---|---|
| Chữ ký | `(taskId, approverNote, selectedDepartment?, requestId?, sendMail?, updateReferrers?, shareOutside?)` | giống chữ ký | **[DOJI]** (118030) / v4 đã có sẵn | |
| Quyền | `checkApprover(task.approver.id, currentUser, task.checker?.id)` hoặc `checkIsDelegated(taskId, task.approver.id)`; không đủ quyền thì **return** chuỗi `'The current user has no permissions!'` (không ném) | giống | cả hai | Lưu ý: không có `isAdmin` ở keep-decision v4 (khác approve) |
| Chặn | task `COMPLETED` hoặc `PENDING` → `throw 'The status of task has been changed!'`; bước cuối → `throw 'Unable to take action on final approval step!'`; không có `stepNo` → `throw 'Not found StepNo!'` | giống | cả hai | Nhưng lỗi bị `catch` nuốt: cả hai chỉ `logger.error`, không ném lên controller, nên FE nhận 200 với `undefined` |
| Ghi task | `status=COMPLETED, outcome=DECISION_KEPT, completedDate, completedBy, action[+KEEP_DECISION]` | giống | cả hai | |
| Task con | chỉ huỷ `REQUEST_TO_SUPPORT` (DRAFT) → `outcome=CANCELED` | huỷ cả `REQUEST_TO_SUPPORT` và `REQUEST_TO_UPDATE` | [V4] | |
| Chuyển bước | `updateStepJump('keep-decision', ...)`; `if (!nextStep) return 'Not found next step!'`; tạo task bước kế | thêm `nextData.returnToRequester` → `returnRequestToRequester`; lấy `nextData.status` làm `customStatus` mới (chỉ ghi khi có, để không xoá trạng thái cũ) | [V4] | |
| Ghi phiếu | `{workflowHistory, ...codeInfo, upcomingApprovers}` | thêm `customStatus` (nếu có), `updateUserHandle`, `sendMessageWebsoket` | [V4] | |
| Việc sau action | `runAfterWfAction('keep-decision', taskId, requestId, sendMail, undefined, updateReferrers, shareOutside)` (nền, có catch). Không truyền `sendMailByTemplate` | trực tiếp: `breakPermissionAfterActionWorkflow(requestId)` nếu có; `sendMailAfterWfAction('keep-decision', taskId)` nếu `sendMail`; `updateReferrers`; `shareOutside`; `handleAutoIntegration('apiIntegrations_keepDecision', ...)` | **[DOJI]** (118030) vs [V4] (`handleAutoIntegration`) | |
| Validation Joi của route | có `shareOutside` | **không còn** `shareOutside` (nhưng service và FE vẫn có) | [V4] | **Rủi ro v4**: FE v4 `keepDecisionWorkflow(..., shareOutside)` gửi object → Joi trả 400 (đã xác nhận pipe `joi-validation-pipe.ts` dùng `validate` mặc định, không `allowUnknown`). [?] chưa kiểm tra FE v4 có thực sự đặt `shareOutside` khác null ở màn bảo lưu ý kiến hay không |

#### 3. `addApprovers` (POST `/workflow/add-approvers`)

| Bước logic | v35 | v4 | Nhãn | Hệ quả khi merge |
|---|---|---|---|---|
| Quyền | controller chỉ kiểm tra schema (`checkAddApprovers`), service không kiểm tra quyền | giống | cả hai | |
| Bước "đang chạy" (`isStepActive`) | có task nào của workflow với `step===stepIndex` (mọi trạng thái, mọi round) `count > 0` | lấy 1 task `status:'in-progress'` của workflow (`limit:1`), đúng khi `docs[0].step === stepIndex` | [V4] | v35 coi bước đã hoàn tất ở round cũ cũng là "đang chạy" và vẫn tạo task `IN_PROGRESS` mới; v4 chỉ tạo khi bước thực sự đang chạy. Lưu ý v4 `limit:1` không sort, đúng nếu mỗi workflow chỉ 1 bước chạy một lúc [?] |
| Tạo task cho người mới | khi active: `addAll(tasks)` với `status=IN_PROGRESS, outcome=DRAFT`, `dueDate` theo `getDuedate`, `round=curRoundIdx` | giống | cả hai | |
| Thư ký của lãnh đạo | không có | nếu bước hiện tại có `stepAddSecretaries`: lấy `user.secretaries` của người được thêm, thêm vào `approver/approverWithDepInfos` của các bước liệt kê (từ bước hiện tại trở đi), và nếu bước đó đang active thì tạo luôn task; ghi history `ADD_APPROVER` cho từng thư ký×bước; log hoạt động riêng; thêm vào `viewers` | [V4] | Tính năng thuần v4 |
| Gửi mail cho người mới | `sendMailToApproves([taskResult], request)` + `emailService.sendEmailWorkflow(emailCode \|\| TASK_SUBMIT, ...)` với mẫu theo `stepJumpSetting.emailSetting_approved` | giống | cả hai | |
| Ghi `step.approver` | `curStepConfig.approver = [...cũ, ...mới]` | nếu `needRepickApprover` thì thay hẳn bằng danh sách mới; đặt `needRepickApprover=false`; các bước có `copyApproverOfStep === uuid` và ở sau sẽ được copy lại `approver/approvers/approverWithDepInfos` | [V4] | |
| History / viewers | push `ADD_APPROVER` cho từng người (`taskDraftId = id_step_round`), `viewers += newApprovers`, `upcomingApprovers` | + thư ký | [V4] | |
| Phân quyền xem người mới | `breakPermissionAfterAddTask(request.id, ids).catch(log)` (nền) | `updateUserHandle` + `sendMessageWebsoket` + `breakPermissionAfterAddTask(request.id, ids+thư ký)` (không catch) | **[DOJI]** (118030: "thay API FE gọi riêng") — v4 đã có | |

#### 4. `changeApprover` (POST `/workflow/change-approver`)

| Bước logic | v35 | v4 | Nhãn | Hệ quả khi merge |
|---|---|---|---|---|
| Chữ ký | `(workflowId, oldTaskId, newApprover, stepIndex, comment?, selectedDepartment?, newApproversId?)` | thêm `skipSendMail?` | `newApproversId`: **[DOJI]** (118030). `skipSendMail`: [V4] | `skipSendMail` hiện không có nơi gọi nào truyền trong repo v4 (đã grep) [?] |
| Bước đang chạy | `count` task (step, round hiện tại) > 0 | `wfTaskService.count` cùng điều kiện | [V4] chỉ đổi API | |
| Cấu hình bước | thay `approver` trong `step.approver` | + `needRepickApprover=false`, copy theo `copyApproverOfStep` | [V4] | |
| Mail khi đổi | nếu task cũ `IN_PROGRESS`: gửi `sendMailToApproves([taskChange])` + `sendEmailWorkflow(...)` | chỉ khi `!skipSendMail`; trước khi gửi, v4 load lại task bằng `wfTaskService.findById(oldTaskId, populate approver)` vì `taskChange` lấy từ `getByIdExpanded` bị DTO map `.uuid` thành task id (comment trong code), nếu không thấy task thì log lỗi và `return` | [V4] | Doji ép kiểu `taskChange as WorkflowTaskEntity`, có nguy cơ sai `uuid` của bước khi khớp cấu hình `notiStepsPowerAutomate` (suy luận từ comment v4) |
| Phân quyền người mới | `if (newApproversId) breakPermissionAfterAddTask(request.id, [newApproversId]).catch(log)` | `breakPermissionAfterAddTask` không catch + `updateUserHandle` + `sendMessageWebsoket` | **[DOJI]** (118030) vs [V4] | |

#### 5. `removeApprover`, `addSteps`, `removeSteps`, `copyStep`

| Bước logic | v35 | v4 | Nhãn | Hệ quả khi merge |
|---|---|---|---|---|
| `removeApprover`: viewers sau xoá | `viewers = uniq(approver của tất cả step)` | `viewers = approver của các step + approver của mọi task của phiếu` | [V4] | v4 giữ quyền xem cho người đã từng xử lý; v35 mất quyền xem của người vừa bị xoá và cả người đã duyệt xong mà không còn nằm trong `step.approver` |
| `removeApprover`: copy bước | không | copy lại cho bước có `copyApproverOfStep`; `updateUserHandle`; `sendMessageWebsoket` | [V4] | |
| `addSteps` (thêm bước) | cập nhật `stepWorkflow`, sắp xếp lại `curRound.steps` | thêm: nếu `action==='above'` và workflow `IN_PROGRESS`: tìm task (IN_PROGRESS/DRAFT/PENDING) của bước hiện tại → `softDelete`; rồi nếu bước mới có `approver` thì tạo task `IN_PROGRESS` cho bước mới (round hiện tại, `dueDate` theo `getDuedate(approver, dueDate \|\| 1)`) | [V4] | v4: thêm bước phía trên bước đang xử lý sẽ đẩy người đang xử lý xuống; v35 chỉ sửa cấu hình, người đang xử lý vẫn giữ task ở số bước cũ → dễ lệch bước [?] suy luận từ code |
| `removeSteps` | `viewers = approver của các step còn lại` | thêm approver của mọi task | [V4] | tương tự `removeApprover` |
| `copyStep` (hàm mới) | không có | `copyStep(workflowId, step, stepIdx)`: chỉ chạy khi workflow `DRAFT` hoặc `IN_PROGRESS`; tạo bản copy với `uuid` mới (`uuid.v4()`), `stepWorkflow = stepIdx+1`, dịch các bước sau lên 1; ghi history `COPY_STEP`; `viewers += step.approver`; log `ADD_STEP` với `action:'copy-step'`. Route `/workflow/copy-step` kiểm tra `permission.getPermissionMapForUid(step.uuid).runningCopyStep === HAS_PERMISSION` nếu không `C403` | [V4] | Cần thêm `runningCopyStep` vào hệ permission, `checkCopyStep` validation, FE `workflowService.copyStep` |

#### 6. `addCheckerSupervisor` / `changeChecker`

| Bước logic | v35 | v4 | Nhãn | Hệ quả khi merge |
|---|---|---|---|---|
| `addCheckerSupervisor` chữ ký | thêm tham số cuối `userCanSee?: string[]` | cùng chữ ký | **[DOJI]** (118030; controller + Joi `userCanSee: array.items(string)`) — v4 cũng có | v4 Joi `userCanSee: Joi.array()` (nới lỏng, không ép string) |
| Phân quyền người mới | `if (userCanSee?.length) breakPermissionAfterAddTask(requestId, userCanSee).catch(log)` | `if (userCanSee) breakPermissionAfterAddTask(requestId, userCanSee)` | **[DOJI]** vs [V4] | v4 gọi cả khi mảng rỗng |
| Mail giám sát / checker | `await sendMailToApproves`, `await sendEmailWorkflow`, `await activityLog` | bỏ `await` (chạy nền) | [V4] | Doji chờ mail xong mới trả; v4 trả ngay |
| `changeChecker`: phân quyền checker mới | cuối hàm `breakPermissionAfterAddTask(requestId, [newCheckerId]).catch(log)` | **không có** trong BE; FE v4 gọi `workflowService.breakPermissionAfterAddTask(requestId, [newChecker.id])` sau `changeChecker` | **[DOJI]** (118030 chuyển vào BE) vs [V4] (FE tự gọi) | **Điểm cần xử lý khi ghép**: BE v4 + FE Doji → checker mới KHÔNG được cấp quyền xem. BE Doji + FE v4 → gọi 2 lần (vô hại, [?] chưa kiểm tra idempotent) |

### Doji đã sửa gì ở nhóm này

| Mã / hash | Ngày | Ai | File thuộc phạm vi | Nội dung |
|---|---|---|---|---|
| `43c781b0f0` — Bug 96943 "DOji: Lỗi chức năng recall" | 2025-08-07 | Kim Thái | `workflow-approve.service.ts` | Lọc `APPROVE_TASK` cũ khỏi `task.action` trước khi thêm action duyệt mới. Phần còn lại là format. v4 cũng có đúng dòng này |
| `098050283b` — Task 118030 "Đưa các api xử lý quy trình RFA về 1 API" | 2026-11-18 | longh | `workflow-approve.service.ts`, `workflow-keep-decision.service.ts`, `workflow-approver-and-step.service.ts`, `workflow.controller.ts/.validation.ts`, `workflow-actions.controller.ts/.validation.ts`, `workflow-sendemail.service.ts` (hàm `runAfterWfAction`, `runExtrasAfterWfAction`), `type.ts` (kiểu `ISendMailByTemplate/IUpdateReferrers/IShareOutside`) | Approve/keep-decision nhận thêm `requestId, sendMail, sendMailByTemplate, updateReferrers, shareOutside`, tự gọi `runAfterWfAction`; `addApprovers/changeApprover/addCheckerSupervisor/changeChecker` tự `breakPermissionAfterAddTask`; thêm `newApproversId`, `userCanSee` |
| `c4ed6fc208` "update" | 2026-11-18 | longh | không chạm 3 file này (chạm request-support, request-to-change, return, sendemail) | nằm ngoài phạm vi |
| FE `92173887cd` — Task 118030 | 2026-11-18 | longh | `WorkflowActionModal.tsx`, `workflow-actions-service.ts`, `workflow-service.ts`, `StampModal.tsx`, `DigitalSignModal.tsx`, ... | FE bỏ các lời gọi riêng (gửi mail, cập nhật người nhận, `shareOutside`, `breakPermission`) và đưa thành payload của `/approve`, `/keep-decision`... Thêm kiểu `ISendMailByTemplate/IUpdateReferrers/IShareOutside`, thêm `userCanSee`, `newApproversId` vào `addCheckerSupervisor`, `changeApprover` |
| FE `5cb6bdc999` (Ticket 90736 recall), `cca9742e52` (modal xác nhận phê duyệt lại) | 2025-03-15, 2025-03-21 | hoangnt | `WorkflowActionModal.tsx`... | Thuộc nhóm recall (phiên bản v4 gọi `revoke-workflow`); không đọc sâu vì ngoài phạm vi phê duyệt |
| BE các commit còn lại (Ticket 90736, 92281, 92430, 92935, 96942, 96943, 97311, 88467...) | 2025 | nhiều | không chạm 3 file service này (đã `git log` từng file) | Tập trung ở recall, related-item, return, job nhắc việc |

**Kết luận về Doji**: nếu giữ nguyên v4 làm nền, phần nghiệp vụ phê duyệt của Doji gần như đã nằm sẵn trong v4 (filter `APPROVE_TASK`, tham số hậu-action). Việc cần mang sang / kiểm tra chỉ là: (1) cơ chế `runAfterWfAction` (nền, có catch) nếu muốn giữ độ bền lỗi; (2) `changeChecker` phải có phân quyền checker mới (ở BE hoặc FE, một trong hai); (3) validation `keep-decision` thiếu `shareOutside`; (4) ngày sau khi recall: đảm bảo luồng `revoke-workflow` của v4 vẫn dẫn tới `approveWorkflow` cho phép duyệt lại mà không nhân đôi action (đã đúng nhờ filter).

### Chưa chắc / chưa đọc

- Chưa đọc thân `WorkflowService.updateStepJump`, `returnRequestToRequester`, `checkPassStepByPercent`, `breakPermissionAfterActionWorkflow`, `handleAutoIntegration` (file `workflow.service.ts`, ngoài phạm vi); chỉ dựa vào chữ ký gọi. Do đó phần "step-jump" ở trên chỉ mô tả lệnh gọi, không mô tả rule bên trong.
- Chưa đọc thân `WorkflowLoaderService.resolveRuleApprovers/loadWorkflowTask`, `evaluateRule/buildExpressionParser` (v4), nên chỉ mô tả đầu vào/đầu ra suy ra từ chỗ gọi.
- Chưa so thân `requestService.updateReferrers` (v4) với `updateReferrersAndNotify` (Doji) nên không khẳng định hai bên cùng gửi mail báo người nhận thông tin.
- Chưa kiểm tra FE v4 có thật sự đặt `shareOutside` khác null khi bấm "bảo lưu ý kiến" (nếu không thì không dính lỗi 400).
- `isStepActive` v4 dùng `limit:1` không sort; mình suy ra đúng khi mỗi workflow chỉ có một bước `in-progress` tại một thời điểm, chưa xác minh với bước song song/giám sát.
- Không rõ v4 có dòng filter `APPROVE_TASK` từ trước hay port từ Doji (không có lịch sử git chung).
- `skipSendMail` ở v4 `changeApprover` không thấy nơi gọi trong repo; có thể được `hand-over` hoặc code khác dùng, chưa kiểm tra ngoài phạm vi.
- Chưa đọc `workflow-recall.service` / `workflow-revoke.service`, `workflow-reject/return/skip/start/request-support/request-to-change` (thuộc nhóm khác).
- Chưa đọc FE `ActionBar.tsx`, `RFADetailButtons.tsx` (điều kiện hiển thị nút), `WorkflowConfigStep.tsx`, `StepJumpRuleDetail.tsx` (cấu hình rule nhảy bước).
- Ghi chú file lỗi encoding: một số comment tiếng Việt trong v35 `workflow-approver-and-step.service.ts` hiển thị `?` (file lưu codepage cũ), không ảnh hưởng logic.


---

## Trả lại / Từ chối / Huỷ / Thu hồi

Phạm vi: backend `libs/rfa/src/services/workflow/workflow-{return,reject,cancel,request-support}.service.ts`, `workflow-recall.service.ts` (v35) so với `workflow-revoke.service.ts` (v4), controller `workflow-actions`, permission `runningRecall` / `runningRevokeCurrentTaskMode`; frontend `RFARecallModal` (v35) so với `RFARevokeModal` (v4), `ActionBar`, `WorkflowActionModal`, `workflow-actions-service`.

Quy ước: v35 = `D:\temp7\ngo-backend`, `D:\temp7\ngo-frontend` (deploy/doji). v4 = `D:\temp7\v4\backend-rfa`, `D:\temp7\v4\frontend-rfa`. Nhãn: **[DOJI]** là có trong commit deploy/doji từ 2024-10-08; **[V4]** là v4 tiến hoá thêm; **[?]** là không xác định được.

### Tóm tắt

- **[DOJI] Recall là tính năng Doji tự làm, v4 có bản "revoke" cùng ý tưởng.** Recall xuất hiện ở Doji từ commit `8d38c20284` (BE) và `5cb6bdc999` (FE), Ticket 90736, 2025-03-15. Cơ chế giống nhau: người đã phê duyệt tự mở lại task của chính mình khi bước sau chưa ai xử lý xong. Khác biệt lớn nhất là cách bật nút. Doji bật bằng app setting `RFA_SHOW_RECALL_BUTTON` (toàn hệ thống, chỉ kiểm ở FE). v4 bật bằng permission theo từng bước `runningRevokeCurrentTaskMode` (mặc định không ai được).
- **[V4] Backend revoke gần như bản sao recall nhưng đã tách khỏi bản Doji sau các bug fix.** v4 thêm `updateUserHandle` và websocket, đổi action `RECALL_TASK` thành `REVOKE_TASK`, đổi activity log `RECALL_TASK` thành `TASK_REVOKE`, đổi email `TASK_RECALL` thành `TASK_REVOKE`, đổi route `/recall-workflow` thành `/revoke-workflow`. Phía FE, v4 bỏ gating bằng app setting và kiểm tra pingpong, chỉ kiểm tra support chưa xong.
- **[DOJI] Hai fix hành vi của Doji không có trong v4.** (1) Bug 97311: sau recall, mảng `action` của task chỉ còn đúng 1 phần tử `RECALL_TASK`, và FE `WorkflowStage` hiển thị comment recall trên task IN_PROGRESS. (2) Bug 96943/97649: nút recall bị chặn khi tồn tại task support hoặc pingpong (kể cả đã hoàn thành, trừ khi bị `deleted`). v4 giữ lại các action cũ và không có đoạn hiển thị này.
- **[V4] Trả lại (return) và từ chối (reject) bị v4 viết lại nhiều.** Gồm: thêm tham số `stepReturn` (chọn bước trả về, `END_PROCESS`, `return_requester_returned`), `stepJumpRules`, `returnToRequester`, cho admin (groupAdmin / AdminRFA) thao tác thay, auto-share referrers theo `withPeopleOrGroupReturn/Rejected`, cờ `isJobAuto`/`jobAction`, `updateUserHandle` + websocket, `handleAutoIntegration`. Doji chỉ chạm return 2 lần về nghiệp vụ (clone file khi return-no-stop, gom mail về một API) và reject 1 lần (gom mail).
- **[DOJI] Task 118030 (2026-11-18, longh) gom hậu xử lý (mail, referrers, share ngoài, break permission) về trong service backend** qua `WorkflowSendEmailService.runAfterWfAction`/`runExtrasAfterWfAction`. v4 làm cùng việc đó bằng cách viết trực tiếp các lệnh `if (sendMail)`, `if (sendMailByTemplate)`, `if (updateReferrers)`, `if (shareOutside)` ngay trong service. Chữ ký hàm thì khác nhau (tham số `isJobAuto` ở v4 chèn giữa danh sách), nên không merge được bằng cách chép file.
- **[V4] Huỷ (cancel):** v4 thêm quyền huỷ cho tác giả/admin, kiểm tra ca làm việc (`WorkShiftService`, `hasWorkshift`) trước khi gửi mail khi chạy job, cờ `DISABLE_SEND_MAIL_BY_LOGIN_NAME`, `OFF_MAIL_REQUEST_CANCELED`, `allowNotifyAllUsersInFlowWhenCancel`, `autoApproveRequestToCancel`, route `cancel-by-ecm`, và ném lại lỗi (`throw error`) thay vì nuốt lỗi như v35. Phần duy nhất Doji sửa là `CONFIG_DELETED_REQUEST` (`647bf1c696`), và v4 cũng có đoạn này.
- **[V4] Yêu cầu hỗ trợ (request-support):** v4 thêm `isAdmin`, `updateUserHandle`, websocket, `handleAutoIntegration`. **[DOJI]** thêm `requestTaskAttachments` + `sendMail` (118030). Hai bên dùng tham số vị trí cuối khác nhau (`requestTaskAttachments` so với `requestId`), merge phải chọn.

### So sánh từng luồng

#### 1. Recall (v35) so với Revoke (v4)

File: `workflow-recall.service.ts` (161 dòng) và `workflow-revoke.service.ts` (166 dòng). Hai file gần giống nhau từng dòng, chỉ khác các điểm bảng dưới.

| Bước logic | v35 (recall) | v4 (revoke) | Nhãn | Hệ quả khi merge |
|---|---|---|---|---|
| Route và payload | `POST /workflow-actions/recall-workflow`, body `{workflowTaskIdOfUser, stepDeactive?, comment?}` (Joi `recallWorkflowValidation`). Có `comment` từ `f9a3b9a2a3` (2025-03-21). | `POST /workflow-actions/revoke-workflow`, cùng body, cùng Joi `recallWorkflowValidation` (tên validation vẫn là recall). | [V4] đổi tên route | FE v35 gọi `recall-workflow`, FE v4 gọi `revoke-workflow` (`workflow-actions-service.ts`). Merge phải thống nhất một route, hoặc giữ cả hai. |
| Ai được thực hiện (quyền BE) | `this.wfService.checkApprover(task.approver.id, currentUser, task.checker?.id)`, nếu không thì `throw new C403Exception(PermissionDenied)`. | Giống hệt. | giống | Không khác. Lưu ý cả hai bên **không kiểm tra BE** rằng task đang COMPLETED/APPROVED hay bước sau chưa xử lý. Kiểm tra đó chỉ nằm ở FE. Chỉ kiểm tra `stepDeactive` ở BE. |
| Nhận diện task cần mở lại | `findById(workflowTaskIdOfUser)` populate approver, request, workflow, `request.workflowHistory`... | Giống, thêm `'request.id'`. | [V4] nhỏ | Không đáng kể. |
| Đóng các task bước sau (`stepDeactive`) | Nếu có `stepDeactive`: kiểm tra đủ số task (`Not found step to deactive!`); nếu có task không ở DRAFT/IN_PROGRESS và outcome khác DRAFT thì `throw 'The status of task has been changed!'`. Sau đó `updateOne(task.id,{status: DELETED, outcome: REMOVED, deleted: true})` (không `await` trong `map`). | Giống hệt (cả lỗi, cả việc không await). `TaskStatus.DELETED` đã có ở v4. | giống ([DOJI] gốc, `8d38c20284` thêm `TaskStatus.DELETED`) | Hai bên đều "fire and forget" update xoá task bước sau, có rủi ro race. Không khác biệt nhưng cần biết. |
| Ghi `action` của task được mở lại | v35 hiện tại: mảng chỉ có 1 phần tử `RECALL_TASK` (comment, completedDate, completedById, selectedDepartment). Không giữ các action cũ (kể cả APPROVE_TASK trước đó). | `[ REVOKE_TASK mới, ...action cũ trừ REVOKE_TASK ]`, rồi `uniqBy(actionType)`. Giữ các action cũ (kể cả APPROVE_TASK cũ). | [DOJI] `43c781b0f0` (2025-08-07) thêm gộp `[RECALL mới, ...cũ không phải RECALL]`; sau đó `3562825944` Bug 97311 (2025-08-14) **bỏ phần `...cũ`**. v4 đứng ở dạng bản `43c781b0f0` (trước 97311) cộng thêm đổi tên. | **Rủi ro mất fix 97311**: nếu lấy v4 làm nền, tab Tổng quan sẽ lại hiển thị lỗi như bug 97311 (task cũ còn action APPROVE nên trông như đã duyệt). Cần quyết định có áp lại việc bỏ `...cũ` vào revoke hay không. |
| Trạng thái task sau thu hồi | `updateOne(task, {status: IN_PROGRESS, outcome: DRAFT, action, completedBy: null, completedDate: null})` | `{status: IN_PROGRESS, outcome: DRAFT, completedBy: null, action}`. **Không** xoá `completedDate`. | [DOJI] `43c781b0f0` thêm `completedBy:null, completedDate:null`. v4 chỉ có `completedBy:null`. | v4 để lại `completedDate` cũ trên task đã mở lại, có thể làm sai hạn xử lý/lịch sử. Nên ghi nhận khi merge. Mức ảnh hưởng thực tế chưa chắc, cần kiểm tra UI. |
| Trạng thái phiếu (request) sau thu hồi | `requestService.updateOne(request, {workflowHistory: [...,task.id], status: WaitingForApproval, customStatus, upcomingApprovers})`. `upcomingApprovers` = approver của các task bị deactive. `customStatus` = `stepJumpSetting.status_approved` của bước ngay trước (tìm `step - 1`, theo `uuid` trong `last(config).steps`). | Giống hệt. | [DOJI] `43c781b0f0` thêm `customStatus` theo `status_approved`; v4 cũng có đoạn y chang. | Hai bên khớp. Đoạn `customStatus` trông như được v4 lấy chung gốc hoặc chép từ Doji ([?], không xác định chiều chép). |
| Cập nhật người đang xử lý và đẩy realtime | Không có. | `await requestService.updateUserHandle(request.id, currentUser.dbUser)` rồi `requestService.sendMessageWebsoket(request.id)`. | [V4] (hai hàm này chỉ có ở v4, `grep` v35 không thấy) | **Gap quan trọng**: nếu đưa recall của Doji vào nền v4 thì có `updateUserHandle` (danh sách "processedBy / currentHandler" đúng sau thu hồi). Ngược lại giữ nguyên bản Doji thì danh sách người xử lý hiện tại sẽ sai sau recall. |
| Activity log | `RFAActivityLogType.RECALL_TASK`, `newData: {taskId, revokeNote: comment||'', atRound, atStep}`. Trường `revokeNote` do 97311 đổi từ `approverNote:''`. | `RFAActivityLogType.TASK_REVOKE`, cùng `newData` (`revokeNote`). | [DOJI] `3562825944` đổi `approverNote`→`revokeNote`. v4 dùng tên `revokeNote` luôn → có dấu hiệu v4 sinh sau 97311 hoặc tự đặt, [?]. Enum và tên đã đổi. | Dữ liệu log cũ (`RECALL_TASK`) và mới (`TASK_REVOKE`) khác loại → báo cáo/lịch sử phải đọc cả hai nếu chạy lẫn bản. |
| Email | `workflowSendEmailService.sendMailRecallTask(task, [approver id của các task bị deactive], currentUser)` dùng template `EmailTemplate.TASK_RECALL`. Gửi cho người xử lý các task bị đóng. Ném `C403` nếu người gọi không phải approver/ủy quyền. | Cùng hàm và logic, template `EmailTemplate.TASK_REVOKE`. | [DOJI] `8d38c20284` tạo hàm; [V4] đổi tên template | Cần seed/migration mẫu mail `TASK_REVOKE` (hoặc map lại). Chưa kiểm tra nội dung mẫu mail trong DB (chưa chắc). |
| Bắt lỗi | `try { ... } catch (error) { logger.error }` — **nuốt lỗi**, trả `void`. Mọi `throw` (kể cả 403) chỉ ghi log, API vẫn trả 200. | Giống hệt. | giống | FE sẽ không biết lỗi BE; FE chỉ kiểm tra trước (re-check trên bản workflow mới nhất). |
| Notification entity | `NotifAction.HAS_RECALL_TASK` ('notification-rfa-recall-request'). | `HAS_REVOKE_TASK` ('notification-rfa-revoke-request'). | [V4] đổi tên | Chưa thấy nơi nào bắn notification này ở cả hai bên trong `libs/rfa` ngoài khai báo (chưa chắc có dùng ở nơi khác). |
| Permission engine | `runningRecall`: default = "Không ai được thực hiện" (trả `false`), mandatory = workflow COMPLETED và outcome APPROVED. | `runningRecall` giữ nguyên **y hệt**; thêm `runningRevokeCurrentTaskMode`: default `false` ("Không ai được thực hiện"), mandatory luôn `true` (chỉ để hiện help text, FE hiện i18n `only-show-revoke-if-next-step-has-no-completed-task`). Factory base trả `createDefaultCondition()`. | [V4] `runningRevokeCurrentTaskMode` là mới. `runningRecall` là phần chung từ trước (hai bên giống nhau). | `runningRecall` không được dùng cho nút recall của Doji (nút Doji không đọc permission nào). Chỉ v4 dùng `runningRevokeCurrentTaskMode` để bật nút. |

##### FE: điều kiện hiện nút và payload

| Bước | v35 (`ActionBar.tsx`, `RFARecallModal.tsx`) | v4 (`ActionBar.tsx`, `RFARevokeModal.tsx`) | Nhãn | Hệ quả khi merge |
|---|---|---|---|---|
| Cờ bật tính năng | `settings.getSettingAsBoolean(AppSettingCode.RFA_SHOW_RECALL_BUTTON)`; nếu false thì `showRecallButton` trả `undefined` (nút không hiện). Setting khai báo trong `01.core/.../prepare-settings.ts`. Không có kiểm tra tương ứng ở BE. | Không dùng app setting này (`grep` v4 không có). Thay bằng `settingShowRevokeButton(previousStepTasks)`: `tasks.some(task => wfRights.getPermissionMapForUid(task.uuid).runningRevokeCurrentTaskMode === PermissionKind.HAS_PERMISSION)`. Mặc định không ai có, phải cấu hình quyền theo từng bước. | [DOJI] setting (`cca9742e52`, 2025-03-21). [V4] permission theo bước. | **Đổi mô hình bật nút.** Doji đang chạy bằng setting; sau khi chuyển sang v4 phải cấu hình `runningRevokeCurrentTaskMode` cho từng bước của từng quy trình, nếu không nút biến mất (do default là "không ai"). Cần kế hoạch migrate cấu hình. |
| Ai thấy nút | Người dùng là approver (hoặc thuộc group approver) của task COMPLETED + APPROVED, cùng round hiện tại, thuộc bước trước bước đang chạy (hoặc bước hiện tại nếu đã có người duyệt). Logic `findUserApprovedTaskId`/`.find(...)` giống v4. | Cùng định nghĩa (`isUserApprover`, `findUserApprovedTaskId`), viết gọn lại. | [V4] refactor, hành vi tương đương | Khớp. |
| Chặn khi có task phụ | Hiện tại (ActionBar): chặn nếu có **support task** hoặc **pingpong task** có `parentId` thuộc các task từ bước đang chạy trở đi (cùng round), **bỏ qua task `deleted`**. Gồm cả task đã hoàn thành. Đây là kết quả các commit `575aaf3254` → `7a594df87c` → `1da2aea581` (Bug 96943 và 97649). | `spTasksNotComplete`: có bất kỳ support task nào `REQUEST_TO_SUPPORT` + DRAFT trong toàn workflow → chặn. `checkSupportTaskInCurrentStep`: support task con (outcome DRAFT) của task bước hiện tại → chặn. **Không kiểm tra pingpong** (không thấy gọi `getPingPongTaskInfos`). | [DOJI] chặn rộng hơn; [V4] chỉ chặn support chưa xong | Hành vi khác: ở Doji vẫn chặn khi support/pingpong đã xong; v4 cho phép. Pingpong ("yêu cầu bổ sung") ở v4 không chặn → có thể revoke khi đang có request-to-update (Doji coi là lỗi 97649). Nên đưa lại kiểm tra pingpong vào v4 nếu muốn giữ hành vi Doji. |
| Chặn phiếu migrate | `props.curRFA?.isMigrated` → ẩn. | Giống. | giống | Không khác. |
| Re-check trước khi gọi API | Trong modal: `workflowService.getByIdExpanded()` rồi `checkShowRevokeButton(newestWf)`; nếu không còn `workflowTaskIdOfUser` thì `message.error('Tờ trình đã được người khác xử lý, vui lòng tải lại trang!')`. Bản re-check **trong modal** không có kiểm tra pingpong và không lọc `deleted` (ActionBar mới có); và không có `curRFA` truyền vào. Thêm bởi `d9af59f99c` (Bug 97275, 2025-08-12). | Giống ý, dùng `messageCtx.message({status: ERROR...})`. Re-check chỉ có kiểm tra support. | [DOJI] `d9af59f99c`; [V4] giữ ý | Khoảng trống Doji: re-check của modal yếu hơn ActionBar. |
| Payload gọi API | `workflowActionsService.recallWorkflow(workflowTaskIdOfUser, stepDeactive: string[], comment)` → `POST recall-workflow`. | `recallWorkflow(workflowTaskIdOfUser, stepDeactive.map(e=>e.id), comment)` → `POST revoke-workflow`. `stepDeactive` ở v4 tính từ `maxStepTasks` (đối tượng) rồi map `.id`. | [V4] route | Cùng shape body. Chỉ khác route. |
| Reload sau thu hồi | `setReloadList(TODO)`, `setReloadList(MY_REQUEST)`, đóng modal. | Thêm `ReloadList.TODO_REQUEST`. | [V4] | Nhỏ. |
| Hiển thị comment recall ở tab Tổng quan | `WorkflowStage.tsx` (Bug 97311, `892a446c50`): nếu task `IN_PROGRESS` và action cuối là `RECALL_TASK` thì `actDescription = lastAction.description`. | **Không có** (`grep` v4 không thấy `REVOKE_TASK` hay `revoke-task` trong FE; enum FE v4 chỉ có `RECALL_TASK`). | [DOJI] fix 97311 không có ở v4 | **Mất fix khi merge**: v4 sẽ không hiển thị lý do thu hồi, và FE v4 không biết loại action `revoke-task`. |
| Mobile | `03.ButtonAction.tsx` có nút recall (không comment, **không** kiểm tra setting `RFA_SHOW_RECALL_BUTTON`, không kiểm tra support/pingpong; thêm bởi `1513dd1254`). | `03.rfa-mobile-detail` của v4 không có revoke/recall. | [DOJI] riêng | Doji đang có nút mobile mà v4 chưa có; cần giữ hoặc bỏ có chủ ý. Phần không kiểm tra setting trên mobile là điểm bất nhất nội bộ của Doji. |

**Kết luận về "recall = revoke?"**: cùng một việc (người đã duyệt tự mở lại task, đóng các task bước sau). Khác ở: cách bật (setting so với permission theo bước), chi tiết dữ liệu ghi (action, completedDate), việc cập nhật người xử lý hiện tại, rule chặn FE, tên enum/route/template. Trong cả hai bản, BE `revoke/recall` **không** kiểm tra trạng thái task, chỉ kiểm tra approver. Khái niệm `runningRevokeCurrentTaskMode` trong v4 chỉ ảnh hưởng hiển thị nút (FE), không có kiểm tra BE.

#### 2. Trả lại (return)

File `workflow-return.service.ts` (v35 509 dòng / v4 696 dòng). Controller: `POST /workflow-actions/return`.

| Bước logic | v35 | v4 | Nhãn | Hệ quả khi merge |
|---|---|---|---|---|
| Chữ ký hàm | `returnWorkflow(taskId, approverNote, selectedDepartment?, approverEmail?, dataEform?, requestId?, sendMail?, sendMailByTemplate?, updateReferrers?, shareOutside?)` | `returnWorkflow(taskId, approverNote, selectedDepartment?, approverEmail?, dataEform?, isJobAuto?, requestId?, sendMail?, sendMailByTemplate?, updateReferrers?, shareOutside?, stepReturn?)` | [V4] thêm `isJobAuto` (chèn giữa) và `stepReturn` (cuối) | **Tham số vị trí lệch**: mọi nơi gọi `returnWorkflow` với `requestId`... của v35 sẽ bị lệch nếu dùng service v4. Job `skip-task-overdue.ts` v35 gọi 4 tham số; v4 gọi thêm `undefined, true` (isJobAuto). |
| Ai được trả lại | `isApprover = checkApprover(task.approver.id, currentUser, task.checker?.id)`; `isDelegeted = checkIsDelegated(taskId, approverId)`; nếu không phải cả hai thì `return 'The current user has no permissions!'` (trả chuỗi, không ném). | `isAdmin = requestType.groupAdmin.users` chứa user, hoặc `category.groupAdmin.users` chứa user, hoặc `currentUser.canAccessAny([PermissionType.AdminRFA])`. `isApprover = checkApprover(...) || isAdmin`. Admin chỉ được tính khi FE gửi `requestId` (BE chỉ nạp `request` khi có `requestId`). | [V4] | Admin RFA hoặc admin nhóm được trả lại thay approver ở v4; v35 không có. Muốn giữ hành vi Doji thì cần xác nhận Doji không dùng tính năng admin này (chưa có dữ liệu). |
| Trạng thái task được phép | `task.status` COMPLETED hoặc PENDING → `throw 'The status of task has been changed!'`. | Giống. | giống | Không khác. |
| Đóng support task con của task | Với task con `REQUEST_TO_SUPPORT` + DRAFT của task đang trả lại: `outcome = AUTO_CANCELED`, ghi `completedDate`, `completedBy`, action; cập nhật `supportersReviewed` của request. | Giống, thêm `jobAction` (nếu `isJobAuto`) và truyền `{user: currentUser.dbUser}` cho `updateOne`. | [V4] | Nhỏ; `jobAction` là field mới ở v4 (`FIELD_JOB_ACTION`). |
| Chọn nhánh "dừng hết" | `if (currentStep.returnMode === 'return-then-stop' \|\| (approvalMode === 'reject-then-stop' && !returnMode) \|\| (!approvalMode && !returnMode))` | `if ((!stepReturn && (returnMode === RETURN_THEN_STOP \|\| (approvalMode===REJECT_THEN_STOP && !returnMode) \|\| (!approvalMode && !returnMode))) \|\| (stepReturn==='return_requester_returned' && !hasMatchingJumpRules) \|\| stepReturn === STEP_JUMP_RETURN_REQUESTER)` ; `hasMatchingJumpRules = currentStep.stepJumpRules?.some(r => r.action==='returned')`. | [V4] `stepReturn` + `stepJumpRules` | Khác về nghiệp vụ: v4 cho **người trả lại chọn bước trả về** (FE gửi `uuidStepReturn`, xem dưới). v35 chỉ dựa vào cấu hình bước (`returnMode`, `stepJumpSetting.jumpSetting_returned`). Hai mô hình cấu hình trả lại khác nhau. |
| Nhánh "dừng hết" (return-then-stop) | Clone file `cloneFileForNewRound(requestId)` (nếu `enableMainDocByRound`); mọi task DRAFT/IN_PROGRESS/PENDING → `status COMPLETED`/`outcome RETURNED`, support/pingpong/cancel-pending → `outcome RETURNED`; workflow → COMPLETED/RETURNED; request → `Returned`; gọi `updateStepJump('return', ...)`. | Thêm: `handleRemoveAutoCreatedFiles(requestId)` (xoá file auto export eform khi return); clone file bọc `try/catch` bỏ qua lỗi; với task `REQUEST_TO_UPDATE` không thêm action `AUTO_RETURN_TASK`; request `referrers` được cộng thêm `last(config).notification.withPeopleOrGroupReturn` (auto-share cho người nhận khi trả lại); truyền thêm `stepReturn` vào `updateStepJump`. | [V4] | Hành vi ghi dữ liệu v4 phong phú hơn. Nếu Doji có quy trình dùng `notification.withPeopleOrGroupReturn` thì chỉ chạy được ở v4. Chưa chắc Doji có dùng cấu hình này. |
| Nhánh "return-no-stop" (trả về bước trước, không dừng) | Cập nhật task của người dùng + task con (COMPLETED/RETURNED); đếm task còn lại cùng `uuid`+round; nếu bước xong (hoặc đạt `% duyệt`) thì `updateStepJump('return', ...)` rồi tạo task bước kế. Doji thêm đầu nhánh: `if (enableMainDocByRound) await wfService.cloneFileForNewRound(task.request.id)` (không điều kiện round). | Clone file chỉ khi `isReturnStepBeforeCurrent && enableMainDocByRound && nextData.nextRound !== task.round`, gọi `cloneFileForNewRound(requestId, nextData.nextRound)` (bọc try/catch). `isReturnStepBeforeCurrent = (returnMode===RETURN_NO_STOP && (jumpSetting_returned \|\| hasMatchingJumpRules)) \|\| stepReturn`. Có nhánh `nextData.returnToRequester` → `wfService.returnRequestToRequester(task, currentUser)`. Nạp lại `newestRq` trước khi cập nhật `workflow.config` cho `approverNextStep`. | [DOJI] `3b6facc8f3` (Bug 96942 "thiết lập chuyển bước", 2025-08-07): thêm clone file ở nhánh này. [V4] logic điều kiện hoá + returnToRequester | **Fix Doji bị v4 thay thế bằng logic khác**: Doji clone file mỗi lần return-no-stop; v4 chỉ clone khi round thay đổi. Hai bên có thể khác nhau ở trường hợp return trong cùng round (Doji clone, v4 không). Cần kiểm thử Bug 96942. |
| Lưu lịch sử request | `updateOne(request, {workflowHistory, returnedDate, customStatus: statusRequest, upcomingApprovers})`. | Giống, thêm `{user: currentUser.dbUser}`. | giống | Không khác nghiệp vụ. |
| Hậu xử lý (mail, referrers, share) | 118030: `workflowSendEmailService.runAfterWfAction('return', taskId, requestId, sendMail, sendMailByTemplate, updateReferrers, shareOutside)` chạy nền, gồm `breakPermissionAfterActionWorkflow(requestId)`, `sendMailAfterWfAction`, mail theo mẫu, `updateReferrersAndNotify`, `shareOutside`. | Viết thẳng trong service: `breakPermissionAfterActionWorkflow(requestId)`, `sendMailAfterWfAction('return', taskId, undefined, stepReturn)`, `sendMailByTemplate`, `updateReferrers`, `shareOutside`, `handleAutoIntegration('apiIntegrations_return', ...)`, rồi `await updateUserHandle(...)` và websocket. | [DOJI] 118030 (2026-11-18) so với [V4] inline | Cùng mục tiêu, khác cấu trúc code. Cần quyết định giữ `runAfterWfAction` (có `updateReferrersAndNotify`) hay inline (có `handleAutoIntegration`, `updateUserHandle`, `stepReturn` vào mail). Doji không có `handleAutoIntegration`/`updateUserHandle` ở return. |
| FE: payload | `returnWorkflow(taskId, comment, selectedDepartment, dataEform, requestId, sendMailByTemplate, updateReferrers, shareOutside)`. | Thêm `stepReturn`. `WorkflowActionModal`: `uuidStepReturn = formValues.stepReturn \|\| (stepsConfigReturn?.length>0 ? stepsConfigReturn[0].uuid : (stepsFromJumpRules.hasEndProcess && 'END_PROCESS') \|\| 'return_requester_returned')`. FE v4 có ô chọn "Bước trả về" (`Select` name `stepReturn`) khi có nhiều bước hoặc có `END_PROCESS`. | [V4] | Merge FE phải kèm BE `stepReturn`; không thể chỉ lấy FE v4 hay BE v4 riêng lẻ. |

#### 3. Từ chối (reject)

File `workflow-reject.service.ts` (v35 439 / v4 531 dòng). Controller: `POST /workflow-actions/reject`; ngoài ra còn `reject-automate` (v35 và v4 đều gọi `rejectWorkflow(taskId, note, approverEmail)`) và v4 thêm `reject-automate-auth`.

| Bước logic | v35 | v4 | Nhãn | Hệ quả khi merge |
|---|---|---|---|---|
| Chữ ký | `(taskId, approverNote, approverEmail?, selectedDepartment?, dataEform?, requestId?, sendMail?, sendMailByTemplate?, updateReferrers?, shareOutside?)` | `(… dataEform?, isJobAuto?, requestId?, sendMail?, sendMailByTemplate?, updateReferrers?, shareOutside?, disableSendMail?)` | [V4] thêm `isJobAuto` giữa, `disableSendMail` cuối | Lệch vị trí như return. Job `skip-task-overdue` v4 gọi `rejectWorkflow(id, note, loginName, undefined, undefined, true)`. |
| Ai được từ chối | `checkApprover(...)`; không phải approver/uỷ quyền thì `throw new C403Exception(PermissionDenied)`. (Khác return: reject **ném** lỗi.) | `isApprover = checkApprover(...) \|\| isAdmin`, với `isAdmin` = admin nhóm của `requestType` hoặc `category` (cần `requestId`). **Không** có `AdminRFA` permission ở reject (return có). | [V4] | Hai hàm trong v4 không đối xứng về admin (return có `AdminRFA`, reject không). Có thể là sót, [?]. |
| Nhánh dừng | `if (currentStep.approvalMode === 'reject-then-stop')`. Task còn lại: `if (t.id !== taskId) description = 'Auto-Reject' else description = approverNote`. | `if (approvalMode === 'reject-then-stop' && !hasMatchingJumpRules)` (`hasMatchingJumpRules`: `stepJumpRules.some(r => r.action==='rejected')`). `description = approverNote` cho mọi task (bỏ `'Auto-Reject'`). | [V4] (chuỗi `'Auto-Reject'` có từ 2022 `2699d40ec9`, thuộc nền chung; v4 bỏ) | Doji hiển thị "Auto-Reject" cho task của người khác; v4 hiển thị cùng ghi chú của người từ chối. Khác hiển thị lịch sử. |
| Task support/pingpong/cancel-pending | `action: [...(t.action||[]), actionResult]` | `action: t.status !== REQUEST_TO_UPDATE ? [..., actionResult] : t.action` | [V4] | v4 không ghi action reject lên task pingpong (`REQUEST_TO_UPDATE`). Giống return. |
| Request sau reject | `{status: Rejected, approvalDate: new Date()}` | Thêm `referrers: uniq(old + notification.withPeopleOrGroupRejected)` | [V4] | Như return. |
| Nhánh không dừng | Tạo task bước kế. | Thêm `nextData.returnToRequester` → `returnRequestToRequester`. | [V4] | Như return. |
| Cập nhật người xử lý | Không có. | `setTimeout(() => updateUserHandle(...), 0)` (đặt trước khi lưu history; **không** await) | [V4] | Thứ tự khác return (return `await` ở cuối). |
| Hậu xử lý | Doji 118030: nếu `approverEmail` (duyệt qua mail): `await sendMailAfterWfAction('reject', taskId, currentUser)` + `await breakPermissionAfterActionWorkflow(requestResult)`; ngược lại `runAfterWfAction('reject', taskId, requestId, sendMail, ...)`. | `breakPermissionAfterActionWorkflow(requestId)` nếu có `requestId`; nếu `approverEmail` thì gửi mail + break (không await); `sendMail`, `sendMailByTemplate`, `updateReferrers`, `shareOutside` lần lượt; `handleAutoIntegration('apiIntegrations_reject', ..., disableSendMail)`. | [DOJI] 118030 so với [V4] | Doji dùng `if/else` (chỉ chạy `runAfterWfAction` khi KHÔNG qua mail); v4 chạy cả hai độc lập. Khác nhẹ ở trường hợp `approverEmail` + `sendMail`. |
| Doji đã sửa gì | Chỉ có 118030 (gom mail). Không có sửa nghiệp vụ reject nào khác từ 2024-10-08. | — | — | Phần khác biệt còn lại của reject đều là [V4]. |

#### 4. Huỷ (cancel / request-to-cancel / reject-cancellation)

File `workflow-cancel.service.ts` (v35 1084 / v4 1305 dòng). Route: `/request-to-cancel`, `/cancel`, `/reject-cancellation` (hai bên giống nhau); v4 thêm `/cancel-by-ecm` (`@Job()`), `/cancel` có `@SkipSessionCheck()`.

| Bước logic | v35 | v4 | Nhãn | Hệ quả khi merge |
|---|---|---|---|---|
| Ai được huỷ (`cancelWorkflow`) | `hasPermCancel = checkCancelWorkflow(request, workflow, wfRights)` (permission `runningCancel` = HAS_PERMISSION, không phải phiếu migrate, `customStatus` khác `WaitingForCancellation`) nếu không `isRunJob`. | `hasPermCancel = isAuthor \|\| checkCancelWorkflow(...) \|\| AdminRFA \|\| groupAdmin của requestType \|\| groupAdmin của category`. `isAuthor = wfService.checkAuthor(request, currentUser)` (tính sớm hơn). | [V4] | Tác giả/ admin có quyền huỷ ở v4, v35 chỉ theo permission. |
| Cấu hình xoá phiếu | `CONFIG_DELETED_REQUEST` → `requestService.handleLogicFollowConfig(configDeleteRequest, request)` trước khi kiểm tra quyền. | Giống, thêm `.catch` (lỗi parse log rồi `undefined`). | [DOJI] `647bf1c696` (hadh, 2025-05-19 "update lỗi khi hủy phiếu"). v4 cũng có `handleLogicFollowConfig` và `CONFIG_DELETED_REQUEST` (cả ở `request.service`) → [?] có thể v4 chép từ Doji hoặc tự làm. | Khớp, không xung đột; v4 mạnh hơn ở xử lý lỗi. |
| Ghi chú task bị huỷ | `description: approverNote \|\| 'Auto-Cancelled'` | `description: cancelNote` với `cancelNote = getValueByKey('CANCEL_NOTE') \|\| 'Auto-Cancelled'`. Tức v4 **không dùng `approverNote`** của người huỷ cho các task bị đóng; dùng setting `CANCEL_NOTE`. Task bị đóng có `jobAction = AUTO_CANCEL_TASK`. | [V4] | Khác biểu hiện: ghi chú người dùng nhập ở Doji hiện trên lịch sử task; v4 hiện ghi chú cấu hình. `approverNote` vẫn được dùng cho email (`sendEmailWorkflow(... approverNote)`). Nên xác nhận đây là chủ ý của v4. |
| Mail khi huỷ | Gửi `TASK_TERMINATE_APPROVE`, `CANCEL_REQUEST_APPROVED`, `TASK_TERMINATE_REQUEST`, `TEMPLATE_REQUEST_APPROVED_CANCEL_REQUEST`... ngay (`await`), cả người xử lý trong luồng nếu `listTaskInRequest.count>0`. Dùng `workEmail \|\| loginName` làm địa chỉ dự phòng. | Chỉ gửi mail cho mọi người trong luồng khi `notification.allowNotifyAllUsersInFlowWhenCancel`; gom thêm người ở các bước chưa sinh task; dừng nếu `OFF_MAIL_REQUEST_CANCELED`; khi `isRunJob` chỉ gửi nếu `hasWorkshift` (đếm `WorkShiftService` trong ngày); `DISABLE_SEND_MAIL_BY_LOGIN_NAME` chặn dùng `loginName` làm email; mail gửi không `await`. | [V4] | Hành vi mail khác lớn: Doji mặc định gửi cho tất cả người xử lý; v4 mặc định chỉ gửi người yêu cầu + referrers (+ toàn luồng nếu bật cờ). Cần cấu hình cờ để giữ hành vi Doji. |
| `request-to-cancel` | Tạo task xin huỷ cho approvers. | Thêm `request.requestType.autoApproveRequestToCancel`: tự thêm người yêu cầu vào danh sách duyệt và bỏ email người duyệt đầu; gọi `updateUserHandle` + websocket. | [V4] | Tính năng mới của v4. |
| `reject-cancellation` | Từ chối yêu cầu huỷ, các task huỷ khác `AUTO_CANCELED`, trả task pending về IN_PROGRESS. | Cùng logic; thêm `updateUserHandle` + websocket; mail `TASK_TERMINATE_REJECT` không await; mặc định không `loginName` fallback nếu cờ. | [V4] | Không khác nghiệp vụ lõi. |
| Cập nhật người xử lý | Không có. | `await updateUserHandle(request.id, ...)` (bọc try/catch) + `sendMessageWebsoket` | [V4] | Như recall. |
| Xử lý lỗi | `catch (error) { logger.error }` rồi hàm trả `undefined` — **nuốt lỗi**. | Thêm `throw error` trong `catch`. | [V4] | Caller (job `auto-cancel-overdue`, controller) sẽ nhận lỗi ở v4; chạy nền sẽ cần xử lý. |
| `cancelByTurn` | `paginate(... ).docs.length` | `count(...)` | [V4] hiệu năng | Tương đương hành vi. |
| Doji đã sửa gì | Chỉ `647bf1c696` (CONFIG_DELETED_REQUEST). | — | — | Các khác biệt còn lại là [V4]. |

#### 5. Yêu cầu hỗ trợ / yêu cầu bổ sung (request-support, submit-support)

File `workflow-request-support.service.ts` (v35 323 / v4 409 dòng). Route `/request-to-support`, `/submit-support` (có thêm `/request-to-change` ở file khác, ngoài phạm vi chi tiết).

| Bước logic | v35 | v4 | Nhãn | Hệ quả khi merge |
|---|---|---|---|---|
| Chữ ký `requestSupportTask` | `(taskId, requesterNote, supporters, selectedDepartment?, isSupervisor?, notCreateActivity?, sendMail?, requestTaskAttachments?)` | `(… notCreateActivity?, sendMail?, requestId?)` | [DOJI] `requestTaskAttachments` (118030) so với [V4] `requestId` | Tham số cuối khác nghĩa. Caller trong controller và `workflow-approver-and-step.service.ts` (gọi 6 tham số, không dùng 2 cái cuối) vẫn ổn. Controller và FE khác. |
| Ai được tạo | `isApprover \|\| isDelegeted \|\| isSupervisor`; không thì trả chuỗi `'The current user has no permissions!'`. | Thêm `isAdmin` (`AdminRFA` hoặc groupAdmin của requestType/category, cần `requestId`). Khi admin thao tác, `originApprover` của task mới = principal của admin. | [V4] | Như return. |
| Task mới | Tạo task `REQUEST_TO_SUPPORT`/`REQUEST_TO_SUPERVISOR` với `parentId = taskId`, `requesterNote`. | Giống. | giống | Không khác. |
| Cập nhật request | `workflowHistory`, `supportersReviewed`. | Giống + `updateUserHandle` + websocket. | [V4] | Như recall. |
| File đính kèm yêu cầu | Doji 118030: nếu `requestTaskAttachments?.length` thì `wflTaskService.updateOne(taskId, {requestTaskAttachments: uniqBy([...cũ, ...newTasks.map(t=>({taskId:t.id, attachments}))], 'taskId')})` **trước khi gửi mail** để mail có file. | Không có đoạn này trong service; v4 xử lý file ở nơi khác (`request.controller`, `request.service`, `workflow-sendemail` đọc `requestTaskAttachments`). | [DOJI] 118030 | Hai cơ chế đưa file khác nhau. Chưa đọc kỹ cơ chế v4 (chưa chắc). |
| Phân quyền + mail | Doji 118030: nếu `sendMail`: `breakPermissionAfterRequestSupportTask(...)` và `sendMailAfterWfAction2('requestToSupport'/'requestToSupervisor', taskId, note, supporterIds)` chạy nền, bắt lỗi từng việc. Comment trong code: "thay các API FE gọi riêng, theo v35-1.1.16". | `breakPermissionAfterRequestSupportTask` **luôn chạy** (không phụ thuộc `sendMail`, không bắt lỗi); `sendMail` thì `sendMailAfterWfAction2(...)`; thêm `handleAutoIntegration('apiIntegrations_requestSupportTask', ...)`. | [DOJI] so với [V4] | Doji chỉ break permission khi `sendMail=true`; v4 luôn. |
| `submitSupportTask` | Giống ở trên; `sendMail` → `breakPermissionAfterSubmitSupport` + `sendMailAfterWfAction2('submitSupport', ...)`. | `isAdmin` được phép; `breakPermissionAfterSubmitSupport` luôn chạy; `updateUserHandle` + websocket (`await`). Tham số cuối `requestId`. | [DOJI] 118030 so với [V4] | Như trên. |
| FE payload | `requestToSupport(taskId, comment, supporters, selectedDepartment, isSupervisor, requestTaskAttachments)`; `submitSupport(taskId, comment, selectedDepartment)`. | `requestToSupport(..., requestId)`; `submitSupport(..., requestId)`. | [DOJI] so với [V4] | Merge FE/BE đồng bộ cùng lúc. |

### Doji đã sửa gì ở nhóm này

Danh sách commit `deploy/doji` từ 2024-10-08 chạm các file thuộc nhóm. Đã đọc diff từng commit trừ ghi chú.

| Commit | Ngày | Tác giả | Nội dung | Trạng thái ở v4 |
|---|---|---|---|---|
| `8d38c20284` Ticket 90736 | 2025-03-15 | hoangnt | Tạo `WorkflowRecallService`, route `/recall-workflow`, `TaskStatus.DELETED`, `EmailTemplate.TASK_RECALL`, `RFAActivityLogType.RECALL_TASK`, `sendMailRecallTask`, lọc `deleted` ở `getByIdReqExpanded`. | Có bản tương đương dạng revoke (đổi tên). |
| `f9a3b9a2a3` (modal xác nhận phê duyệt lại) | 2025-03-21 | hoangnt | Thêm `comment`, ghi `RECALL_TASK` vào `action`. | Có (`REVOKE_TASK`). |
| `43c781b0f0` Bug 96943 | 2025-08-07 | Kim Thái | Gộp action (loại action recall cũ), `completedBy:null, completedDate:null`, `customStatus` từ `status_approved`; sửa approve: lọc action `APPROVE_TASK` cũ trước khi thêm mới. | Một phần: v4 revoke có `customStatus` và gộp action nhưng **không** xoá `completedDate`; v4 approve có lọc `APPROVE_TASK` cũ (dòng 373). |
| `3b6facc8f3` Bug 96942 | 2025-08-07 | Kim Thái | Return: clone file khi return-no-stop. FE: `WorkflowStage` đổi `getTasksInStep`/`firstTask`. | v4 có logic clone khác (có điều kiện round). FE chưa đối chiếu cụ thể. |
| `3562825944` Bug 97311 | 2025-08-14 | hoangnt | Recall: bỏ giữ action cũ, đổi `approverNote`→`revokeNote`. FE `892a446c50` hiển thị comment recall trên task IN_PROGRESS. | **Không có ở v4** (action vẫn giữ cũ; FE không hiển thị revoke). |
| FE `575aaf3254`, `7a594df87c`, `1da2aea581` (Bug 96943, 97649) | 2025-08-07 đến 2025-08-16 | Kim Thái | Chặn nút recall khi có support/pingpong (không `deleted`). | **Không có ở v4** (chỉ chặn support chưa hoàn thành, không pingpong). |
| FE `d9af59f99c` Bug 97275 | 2025-08-12 | hoangnt | Chuyển logic gọi recall vào modal và re-check workflow mới nhất trước khi gọi. | Có ý tương đương trong `RFARevokeModal`. |
| FE `cca9742e52`, `5cb6bdc999`, `a5e675606a`, `cb12e4ea55`, `1513dd1254` | 2025-03-15 đến 2025-03-25 | hoangnt | Nút recall, setting `RFA_SHOW_RECALL_BUTTON`, mobile. | v4 dùng permission thay setting; mobile không có. |
| `647bf1c696` | 2025-05-19 | hadh | Cancel: `CONFIG_DELETED_REQUEST` + `handleLogicFollowConfig`. | Có. |
| `098050283b` Task 118030 | 2026-11-18 | longh | Return/reject/support/... gom mail, referrers, share ngoài, break permission về một API backend; thêm `ISendMailByTemplate`/`IUpdateReferrers`/`IShareOutside`, `runAfterWfAction`, `requestTaskAttachments`. FE `92173887cd` cùng task. | v4 làm theo cách inline, chữ ký khác. |
| `c4ed6fc208` | 2026-11-18 | longh | Thêm `forwardRef` cho `WorkflowSendEmailService` ở return/support (tránh vòng phụ thuộc). | v4 không dùng `forwardRef`. |

Không có commit Doji nào sửa `workflow-reject.service.ts` về nghiệp vụ ngoài 118030, và `workflow-cancel.service.ts` ngoài `647bf1c696`.

### Chưa chắc / chưa đọc

- **Hướng chép giữa hai bản**: v35 `completedBy/completedDate:null`, `customStatus` v.v. trùng v4 ở nhiều đoạn, nhưng hai repo không chung lịch sử git nên không xác định được bản nào chép bản nào ([?]). Các nhãn "[V4]" ở nhóm return/reject/cancel là suy ra từ việc v35 không có và v4 có, không phải từ lịch sử của v4.
- **Nội dung mẫu email** `TASK_RECALL` so với `TASK_REVOKE` nằm trong dữ liệu seed/DB, chưa đối chiếu.
- **Cấu hình `runningRevokeCurrentTaskMode` được thiết lập ở đâu** (giao diện cấu hình quyền theo bước hay trong dữ liệu quy trình): chỉ thấy khai báo trong factory và nơi đọc ở `ActionBar`. Chưa xác minh luồng cấu hình thực tế.
- **`completedDate` không được xoá ở revoke v4**: đã đọc code, nhưng ảnh hưởng thực tế lên hạn xử lý/lịch sử chưa kiểm chứng bằng chạy thử.
- **Thông báo `HAS_RECALL_TASK`/`HAS_REVOKE_TASK`** có dùng ở đâu ngoài enum: chưa tìm thấy nơi dùng trong `libs/rfa` (có thể dùng ở app khác, chưa quét hết repo).
- **Luồng huỷ ở FE**: chưa đọc nơi gọi `cancelWorkflow`/`requestToCancel` ở FE (không đi qua `workflowActionsService` theo `grep`), nên chưa so payload huỷ FE giữa hai bản.
- **`requestTaskAttachments` ở v4**: chưa đọc kỹ cách v4 gắn file vào task support (request.controller/request.service), nên chưa đối chiếu đủ với 118030.
- **Job `skip-task-overdue.ts` v35**: các `if (RETURNED)`, `if (REJECTED)` rồi `approveWorkflow` không có `else`, trong khi v4 đã dùng `else if`. Chưa xác định v35 có chạy sai thật không (ngoài phạm vi, chỉ ghi nhận).
- **Return/reject/cancel trong `workflow.service.ts`** (`updateStepJump`, `returnRequestToRequester`, `cloneFileForNewRound`...) và `workflow-sendemail.service.ts` chỉ được tham chiếu qua lời gọi, chưa đọc từng dòng (ngoài phạm vi file được giao).


---

## Gộp API quy trình (Task 118030), mail, cắt quyền

Phạm vi đọc: backend `libs/rfa/src/{controllers/workflow-actions, controllers/workflow, services/workflow, services/request}` và frontend `01.libs/01.rfa/src` (`workflow-actions-service.ts`, `workflow-service.ts`, `WorkflowActionModal.tsx`, các màn trình / trình lại / đóng dấu / ký số / mobile / todo).
Nhãn: **[DOJI]** = commit `deploy/doji` từ 2024-10-08, **[V4]** = có ở v4 (v2.0.16), **[?]** = chưa chắc.
Hai commit chính của Doji (đọc bằng `git show`):
- BE `098050283b` (2026-11-18, longh) và `c4ed6fc208` (cùng ngày, "update", chỉ thêm `forwardRef`).
- FE `92173887cd` (2026-11-18, longh).
- Cả hai kèm file `.plans/PLAN-118030.md`. File này nói thẳng: Doji lấy ý tưởng từ SHS `v35-1.1.16`, và `deploy/doji` tách khỏi V35 trước đợt tối ưu 11/2024.

### Tóm tắt

- **Đã có sẵn trong v4, Doji bổ sung sau.** Cùng một ý tưởng "FE gửi 1 request action kèm `requestId / sendMailByTemplate / updateReferrers / shareOutside`, BE tự phân quyền và gửi mail" đã có trong v4 từ lâu. Doji thiếu cái này tới 18/11/2026. **[DOJI]** Task 118030 làm lại theo cùng ý tưởng nhưng cài khác v4 ở nhiều chỗ nhỏ. Nó cũng đẩy thêm các việc mà v4 vẫn để FE gọi: trình, trình lại, đổi checker, ghi file đính kèm xin ý kiến / yêu cầu điều chỉnh.
- **Cách cài đặt khác nhau.**
  - **[DOJI]** Gom vào 2 hàm trong `WorkflowSendEmailService`: `runAfterWfAction` và `runExtrasAfterWfAction`. Mọi lời gọi chạy nền có `.catch` ghi log. Mail chia sẻ người nhận thông tin gọi `requestService.updateReferrersAndNotify`.
  - **[V4]** Viết rải rác từng service (`if (requestId) break…; if (sendMail) sendMailAfterWfAction…; if (updateReferrers) requestService.updateReferrers…`). Không `.catch`. Mail chia sẻ người nhận thông tin bị mất (xem mục mail).
- **Trình / trình lại.**
  - **[DOJI]** Cờ `runPostActions` (tham số cuối của `startWorkflow` / `restartWorkflow`). Chỉ controller `/start/:id` và `/restart` bật cờ. Các caller nội bộ (amv-api, job) không gửi mail.
  - **[V4]** `startWorkflow` luôn tự break + gửi mail, không có cờ bật tắt (có `disableSendMail` cho tích hợp ECM). `restartWorkflow` thì không làm gì, FE v4 vẫn gọi `break-permissions-after-start-workflow` + `send-email-after-start-workflow`.
- **Joi `/start/:id`.**
  - **[DOJI]** Có `workflowStartValidation`, check quyền người tạo hoặc người trình và `throw` 403.
  - **[V4]** Không có Joi cho body. Check quyền giống nhau nhưng `return new C403Exception` (không `throw`, HTTP vẫn 200).
- **Hai bản không thể ghép FE/BE chéo thế hệ.**
  - FE v4 → BE Doji: `/approve`, `/return`, `/request-to-change`, `/request-to-support`, `/submit-support` trả 400 (Joi cấm field lạ `createDms`, `stepReturn`, `requestToChangeDuedate`, `requestId`).
  - FE Doji → BE v4: lỗi 400 khi người dùng nhập mail người ngoài ở reject / return / keep-decision / skip / apply-change / request-to-change, hoặc đính file khi xin ý kiến / yêu cầu điều chỉnh.
  - Trình lại: FE Doji + BE v4 thì mất mail và mất cắt quyền. FE v4 + BE Doji thì trùng mail.
  - Recall: Doji gọi `recall-workflow`, v4 đổi thành `revoke-workflow`, nên hỏng cả hai chiều.
- **Mail.**
  - Mẫu `send-email-after-*` và logic người nhận gần như giống nhau (cùng `sendMailAfterWfAction` / `sendMailAfterWfAction2`).
  - **[V4]** Thêm: Power Automate theo từng bước, thông báo QLTT, thông báo approver khi reject, `return_extra`, link kiểu `?url=/rfa/rfa-detail/`, `disableSendMail`, và app setting `DISABLE_SEND_MAIL_BY_LOGIN_NAME` (Task 111840, 2026-06-24). Doji chưa có app setting này, nên Doji vẫn fallback `workEmail || loginName` ở mọi chỗ.
- **Cắt quyền.** Nội dung các hàm `breakPermissionAfter*` gần như giống nhau. Khác duy nhất đáng kể: `breakPermissionAfterApplyChange`. Doji (bản gốc) bỏ quyền Edit của requester trên cả thư mục. v4 bỏ quyền Edit của người đang thao tác, tách riêng thư mục `main` và `attach`. Khác biệt chính là việc ai gọi cắt quyền (FE hay BE) và có chạy hay không.
- **Không có transaction.** Cả hai bản: action chính xong mới chạy nền các việc phụ, lỗi phụ chỉ ghi log, FE không biết.

### Trước và sau Task 118030 (v35 / Doji)

#### Trước 118030 (FE Doji gọi nối tiếp, BE action không gửi mail, không cắt quyền)

Suy ra từ phần bị xoá trong diff FE `92173887cd` và bảng "Trước" của PLAN:

1. Trước action FE tự `save()`, check `getByIdExpanded` / `getById`, upload SharePoint, `workflowTasksService.update(attachments)`. **Các bước này vẫn giữ nguyên ở FE sau 118030.**
2. Gọi API action: `/approve`, `/reject`, `/return`, `/skip`… Trước đó controller Doji chỉ nhận `workflowTaskID, approverNote, selectedDepartment, dataEform`, không gửi mail, không phân quyền.
3. FE gọi tiếp (không `await`, bắn rồi quên) theo thứ tự trong `onOk` của `WorkflowActionModal.tsx`:
   - `workflowService.breakPermissionAfterActionWorkflow(requestId)` (hoặc `…AfterRequestToChange`, `…AfterApplyChange`, `…AfterRequestToSupport`, `…AfterSubmitSupport`, `…AfterAddTask`, `…AfterChangeRequester`).
   - Ghi `requestTaskAttachments` (cho xin ý kiến / yêu cầu điều chỉnh / sửa giám sát) sau khi task con tồn tại.
   - `requestService.shareOutside(...)` đi tới `POST /requests/external-share` (mail người ngoài).
   - `workflowService.sendMailAfterAction(action, taskId, …)` đi tới `send-email-after-reject|return|approve|keepDecision|requestToChange|applyChange|requestToSupport|submitSupport`. **Skip dùng chung `sendMailAfterApprove`.**
   - Reload `updateWf`.
   - `requestService.updateReferrers(...)` (`/requests/update-referrers`) cho người nhận thông tin, kèm mail chia sẻ `SHARE_REQUEST_WORKFLOW_ACTION`.
   - `requestService.sendMailByTemplate(...)` (`/requests/send-mail-by-template`) khi chọn "gộp mail theo mẫu".
4. Trình: `startWorkflow` → `decentralizaViewRelatedItem` → `breakPermissionAfterStartWorkflow` → `sendEmailAfterStartWorkflow`.
5. Trình lại: `restartWorkflow` → break → send mail (`isResubmit = true`).
6. Đóng dấu / ký số: `approveWorkflow` → `sendMailAfterApprove` → `breakPermissionAfterActionWorkflow`.

Hai lỗi âm thầm đã tồn tại trước 118030 trên Doji (PLAN tự nêu, tôi đối chiếu code thấy đúng):

- `POST /requests/external-share` dùng `shareOutsideValidation` có `loginNames: Joi.array()….min(1).required()`. FE `requestService.shareOutside` không gửi `loginNames`, nên luôn 400 và mail người ngoài **chưa từng đi được** trên Doji. v4 đã sửa thành `loginNames` không bắt buộc.
- `send-email-after-submitSupport` đảo điều kiện:
  - Code: `data.isCancelTask ? 'submitSupport' : 'submitSupportCancelTask'`.
  - Hậu quả: bình thường gửi mẫu `TEMPLATE_RESPONSE_SUPPORT_TASK_CANCEL_TASK` thay vì `TASK_SUPPORT_FEEDBACK`.
  - **[?]** Lỗi này vẫn còn nguyên trong v4 (`workflow.controller.ts` v4 dòng ~185). Việc v4 có còn gọi endpoint này hay không thì chưa xác nhận hết, nhưng FE v4 hiện không gọi (xem mục sau).

#### Sau 118030 (một API, BE tự làm)

**[DOJI] Controller** (`workflow-actions.controller.ts`). Mọi route action giờ truyền cứng `sendMail = true` xuống service và nhận thêm payload:

```ts
// approve
return await this.workflowApproveService.approveWorkflow(
  data.workflowTaskID, data.approverNote, data.approverEmail, ..., data.dataEform,
  data.requestId, true /*sendMail*/, data.sendMailByTemplate, data.updateReferrers, data.shareOutside);
```

**[DOJI] Hàm trung tâm** (`workflow-sendemail.service.ts`, thêm cuối file):

```ts
runAfterWfAction(action: 'approve'|'reject'|'return'|'keep-decision', taskId, requestId?, sendMail?,
                 sendMailByTemplate?, updateReferrers?, shareOutside?): void {
  if (requestId)  this.workflowService.breakPermissionAfterActionWorkflow(requestId).catch(logError('breakPermission'));
  if (sendMail)   this.sendMailAfterWfAction(action, taskId).catch(logError('sendMail'));
  this.runExtrasAfterWfAction(action, sendMailByTemplate, updateReferrers, shareOutside);
}
runExtrasAfterWfAction(...) {
  if (sendMailByTemplate) this.requestService.sendMailByTemplate(...).catch(...)
  if (updateReferrers)   this.requestService.updateReferrersAndNotify(updateReferrers).catch(...)
  if (shareOutside)      this.requestService.shareOutside(shareOutside.requestId, shareOutside.mails, [], note, attachments, taskId, cc).catch(...)
}
```

Thứ tự thực thi (tất cả không `await`, trả về `void`): cắt quyền → mail sau action → mail mẫu → người nhận thông tin (+ mail chia sẻ) → mail người ngoài. Phản hồi HTTP trả ngay khi action xong. Các việc phụ chạy sau.

Cách từng service gọi (đọc từ diff `098050283b`):

| Action | Service gọi | Ghi chú |
|---|---|---|
| approve | `else if (!recursive) runAfterWfAction('approve', …)` ở cuối `approveWorkflow`, sau nhánh `if (approverEmail)` | Nhánh duyệt qua mail (`approverEmail`) giữ nguyên: `await sendMailAfterWfAction` rồi `await breakPermission…`. Đệ quy auto-approve không chạy post-action. |
| reject | `else { runAfterWfAction('reject', …) }` | Cùng cấu trúc với approve (nhánh `approverEmail` đứng trước). Reject không có cờ `recursive`. |
| return | `runAfterWfAction('return', …)` gọi vô điều kiện trước `return requestResult` | Job `skip-task-overdue` gọi `returnWorkflow` không truyền options nên không làm gì. |
| skip | `runAfterWfAction('approve', taskId, requestId, sendMail, undefined, undefined, shareOutside)` | BE truyền action là `'approve'` (comment trong code: "FE cũ gửi mail 'approve' cho skip"), nên nhánh `action === 'skip'` (mẫu `TEMPLATE_REQUEST_SKIPED`) không chạy qua đường này; mail đi theo mẫu approve (`TASK_APPROVE`). Giữ đúng hành vi cũ. |
| keep-decision | `runAfterWfAction('keep-decision', …)` | Không có `sendMailByTemplate` (Joi cũng không có). |
| requestToChange | `if (sendMail) { breakPermissionAfterRequestToChange; sendMailAfterWfAction2('requestToChange'); runExtrasAfterWfAction(...) }` | Lưu `requestTaskAttachments` **trước** khi gửi mail (xem dưới). |
| applyChange | `if (sendMail) { breakPermissionAfterApplyChange; sendMailAfterWfAction2('applyChange'); runExtras(shareOutside) }` | |
| requestSupportTask | `if (sendMail) { breakPermissionAfterRequestSupportTask(supporters); sendMailAfterWfAction2('requestToSupport' hoặc 'requestToSupervisor', …) }` | `addCheckerSupervisor` gọi nội bộ không có `sendMail` nên không cắt quyền / mail thêm. |
| submitSupportTask | `if (sendMail) { breakPermissionAfterSubmitSupport; sendMailAfterWfAction2('submitSupport') }` | Sửa luôn lỗi đảo điều kiện: gửi mẫu `TASK_SUPPORT_FEEDBACK`. |
| addApprovers / changeApprover / addCheckerSupervisor / changeChecker | `breakPermissionAfterAddTask(...).catch(log)` ngay trong service | `changeApprover` cần `newApproversId`, `addCheckerSupervisor` cần `userCanSee`, `addApprovers` và `changeChecker` luôn cắt quyền. |
| changeRequester | `request.controller.ts`: sau `changeRequester` nếu có `data.requestId` thì `breakPermissionAfterChangeRequester(...).catch(log)` | |

**[DOJI] Cờ `runPostActions`** (`workflow-start.service.ts`):

```ts
async startWorkflow(itemId, listUuidStepJump?, textAutoRunJob?, rfaRelatedItemsId?: string[], runPostActions?: boolean) {
  ...
  if (runPostActions) {
    if (rfaRelatedItemsId?.length) this.requestService.decentralizaViewRelatedItem({ relatedItems: rfaRelatedItemsId, reqId: itemId }).catch(log);
    this.runAfterStartWorkflow(itemId, false);   // breakPermissionAfterStartWorkflow + sendEmailAfterStartWorkflow, .catch(log)
  }
} catch (error) { this.logger.error('... startWorkflow issue:', error); }
async restartWorkflow(requestId, comment?, listUuidStepJump?, textAutoRunJob?, curUser?, restartWfReqAutoCancel?, runPostActions?) {
  ... if (runPostActions) this.runAfterStartWorkflow(requestId, true); return resultReq;
```

- Controller `/start/:id` truyền `true`, `/restart` cũng `true`. `amv-api` và job không truyền nên không gửi mail, không cắt quyền.
- Hậu quả cần biết: `startWorkflow` bọc toàn bộ trong `try … catch(log)`. Lỗi bên trong được log. Việc này không đổi so với trước 118030.

**[DOJI] Controller `/start/:id`** đã sửa:

```ts
@Body(new JoiValidationPipe(workflowStartValidation)) data: { rfaRelatedItemsId?: string[] },
@CurrUser() curUser: CurrentUser
...
if (userId !== (request.createdBy?.id || request.createdBy) && userId !== (request.requester?.id || request.requester))
  throw new C403Exception(ResponseCode.PermissionDenied);
return await this.workflowStartService.startWorkflow(id, undefined, undefined, data?.rfaRelatedItemsId, true);
```

**[DOJI] Lưu file đính kèm** của yêu cầu xin ý kiến / yêu cầu điều chỉnh: BE tự `updateOne(taskId, { requestTaskAttachments: uniqBy([...cũ, {taskId: <task con mới>, attachments}]) })` trước khi gửi mail, nên mail có file. Chỉ áp dụng khi **chưa có task con**; FE tính `newChildTaskAttachments` cho đúng trường hợp đó. Nếu đã có task con thì FE vẫn lưu trước action như cũ.

**[DOJI] Mail chia sẻ người nhận thông tin**: `RequestService.updateReferrersAndNotify(data)`. Tách đoạn `updateReferrers` + tính `attachments` + `emailService.sendMailUpdateReferrers(...)` khỏi `request.controller.ts /update-referrers`. Controller và action dùng chung.

**[DOJI] Joi** (`workflow-actions.validation.ts`) thêm field:
- `requestId, sendMailByTemplate, updateReferrers, shareOutside` cho approve, reject, return.
- `requestId, shareOutside` cho skip.
- `requestId, updateReferrers, shareOutside` cho keep-decision.
- `sendMailByTemplate, updateReferrers, shareOutside, requestTaskAttachments` cho request-to-change.
- `requestTaskAttachments` cho request-to-support.
- `workflowStartValidation` (mới).
- `valiChangeRequester.requestId`, `checkAddCheckerSupervisor.userCanSee`, `checkChangeApprover.newApproversId`.

Lưu ý: `apply-change` dùng chung `workflowRequestToChangeValidation` nên cũng nhận `shareOutside`. Không có `requestId` trong Joi của request-to-support / submit-support. Doji không cần vì BE tự lấy `task.request.id`.

**[DOJI] FE sau 118030** (`WorkflowActionModal.tsx`): dựng sẵn 3 payload bằng `buildSendMailByTemplate / buildUpdateReferrers / buildShareOutside`, truyền vào API action, xoá toàn bộ lời gọi break / send / updateReferrers / sendMailByTemplate. Biến `shareOutsideByBE` giữ lại lời gọi `requestService.shareOutside` ở cuối `onOk` **chỉ cho action BE chưa xử lý** (ví dụ yêu cầu huỷ). Nhưng do `/external-share` vẫn đòi `loginNames`, nhánh này vẫn 400 trên Doji.
Chi tiết khác:
- Resume nhiều task: chỉ task đầu (`index === 0`) mang `shareOutside` để tránh gửi trùng.
- Trình: `startWorkflow(id, rfaRelatedItemsId)`. Nhánh `cancelByJob` **giữ** FE gọi break + send (đi qua amv).
- Trình lại (desktop `ActionBar.tsx` và mobile `03.ButtonAction.tsx`): bỏ break + send.
- Đóng dấu / ký số: `approveWorkflow(..., requestId)`, bỏ `sendMailAfterApprove` + `breakPermissionAfterActionWorkflow`.
- Todo duyệt / từ chối hàng loạt (`02.todo/03.RFATodoApproveModal.tsx`, không sửa file): gọi `approveWorkflow(id, comment)` / `rejectWorkflow(id, comment)` không `requestId`. BE sẽ **gửi mail** (vì `sendMail = true`) nhưng **không cắt quyền** (thiếu `requestId`). Trước 118030 màn này không có mail.

**Xử lý lỗi nửa chừng / transaction (Doji).** Không có transaction MikroORM bao quanh. Chuỗi thực tế: action chính ghi DB và (với approve) `await` xong thì mới tới `runAfterWfAction`. Hành vi:
- Lỗi trong action chính (trước dòng gọi post-action): post-action không chạy. Approve và return rethrow (`throw error` / `C500Exception`), nên FE nhận lỗi. Reject, skip, keep-decision, request-to-change, apply-change, request-support, submit-support, start **chỉ log**, rồi trả 200 + body rỗng.
- Lỗi trong post-action (cắt quyền, gửi mail, shareOutside): chỉ vào log BE (`runAfterWfAction ... error`), FE không biết. Dữ liệu action vẫn được lưu, không rollback.
- Rủi ro đã nêu trong PLAN: người nhận thông tin cập nhật nền nên reload ngay có thể chưa thấy.
- Chạy nền dùng `this.request.user` (nj-request-scope). **[?]** Chưa chạy thực tế, chưa kiểm tra việc request-scope còn sống sau khi response đã trả.

### v4 làm thế nào

**[V4] Chuỗi API FE v4 gọi** (`frontend-rfa/01.libs/01.rfa/src`; thư mục desktop tên `01.rfa-detail`, bản Doji tên `01.rfa-detail-new`):

| Hành động | FE v4 gọi |
|---|---|
| Trình (desktop, `00.RFADetail.tsx:4178`) | 1 API: `startWorkflow(id, rfaRelatedItemsId)`. Không break / mail ở FE. |
| Trình (mobile, `00.RFAMobileDetail.tsx:2291`) | `startWorkflow(id)` rồi **vẫn** gọi `breakPermissionAfterStartWorkflow` + `sendEmailAfterStartWorkflow(id)`. Đồng thời BE v4 `startWorkflow` đã tự làm hai việc này, nên mail trùng. **[?]** chưa chạy thật. |
| Trình lại (`ActionBar.tsx:2076-2084`, `03.ButtonAction.tsx:505-512`) | `restartWorkflow(...)` rồi `breakPermissionAfterStartWorkflow` + `sendEmailAfterStartWorkflow(id, true)`. BE v4 restart không làm gì thêm. |
| Duyệt / từ chối / trả về | 1 API; body gồm `requestId, sendMailByTemplate, updateReferrers, shareOutside` (+ `approvers, createDms, stepApproved` cho approve; `stepReturn` cho return). |
| Skip | `skipWorkflow(..., requestId)` — không `shareOutside`. |
| Giữ quyết định | 1 API (`requestId, updateReferrers, shareOutside`). |
| Yêu cầu điều chỉnh | 1 API (`sendMailByTemplate, updateReferrers, shareOutside, requestToChangeDuedate`). File đính kèm vẫn ghi **sau** action bằng `workflowTasksService.update` (`WorkflowActionModal.tsx` ~1195-1230, ~1860-1895). |
| Xin ý kiến | `requestToSupport(..., requestId)`; file đính kèm ghi sau action. |
| Trả lời ý kiến | `submitSupport(id, comment, dept, requestId)`. |
| Áp dụng điều chỉnh | `applyChange(requestId, taskId, comment)` (không `shareOutside`); BE tự break + mail. Nhiều task: `Promise.all` không `await`. |
| Thêm / đổi người duyệt, thêm checker, sửa giám sát | 1 API, BE tự break (`newApproversId`, `userCanSee`). |
| Đổi checker | `changeChecker` rồi FE gọi `workflowService.breakPermissionAfterAddTask(requestId, userCanSee)` (`WorkflowActionModal.tsx:1841`). |
| Đổi người trình | `changeRequester(..., requestId)`. |
| Đóng dấu | `StampModal.tsx:277` gọi `approveWorkflow(id, comment)` **không `requestId`**, rồi FE gọi `breakPermissionAfterActionWorkflow(rfa.id)`. Mail do BE (`sendMail = true`). |
| Ký số (UpdatePositionDigitalSignModal) | `approveWorkflow(...)` rồi `breakPermissionAfterActionWorkflow(rfa.id)`. |
| Todo duyệt hàng loạt | `approveWorkflow(e, comment)` không `requestId` → có mail, không cắt quyền. |
| Recall | `recallWorkflow(...)` đổi endpoint thành `revoke-workflow`. |

**[V4] Backend** (controller + service). Đọc từng service:

```ts
// workflow-approve.service.ts (v4 ~1072-1125): tuần tự, không .catch
if (approverEmail && !disableSendMail) { sendMailAfterWfAction('approve', taskId, currentUser); breakPermissionAfterActionWorkflow(requestResult); }
if (requestId) breakPermissionAfterActionWorkflow(requestId);
...(mail thông báo bước N)...
if (sendMail && !disableSendMail) sendMailAfterWfAction('approve', taskId);
if (sendMailByTemplate) requestService.sendMailByTemplate(...);
if (updateReferrers)   requestService.updateReferrers(...);   // KHÔNG gửi mail chia sẻ
if (shareOutside)      requestService.shareOutside(..., [], ...);
```

- Reject, return: cùng khuôn, `break` đứng trước `sendMail`. Return truyền thêm `stepReturn` cho `sendMailAfterWfAction('return', taskId, undefined, stepReturn)`.
- Keep-decision: `if (requestId) break; if (sendMail) mail; if (updateReferrers) …`.
- Skip: service chỉ `if (requestId) break…`. Mail gửi **ở controller** sau khi service xong: `this.workflowSendEmailService.sendMailAfterWfAction('approve', data.workflowTaskID);`, và controller không `return` kết quả. Không có `shareOutside`.
- RequestToChange: `breakPermissionAfterRequestToChange(requestId)` luôn chạy (không phụ thuộc `sendMail`), rồi `notifyAfterRequestToChange` làm mail + `sendMailByTemplate` + `updateReferrers` + `shareOutside`. **[V4]** Mẫu mail theo mẫu: nếu bước có `stepJumpSetting.emailSetting_request_to_update` thì dùng mẫu đó thay cho `templateCode` FE gửi.
- RequestSupport / SubmitSupport / ApplyChange: break luôn chạy (không phụ thuộc cờ), mail chỉ `if (sendMail)`. `requestId` của FE chỉ dùng để tìm request nhanh.
- `startWorkflow`: luôn gọi `decentralizaViewRelatedItem` (nếu có ids), `breakPermissionAfterStartWorkflow(itemId)`, `sendEmailAfterStartWorkflow(itemId, undefined, disableSendMail)`, không đợi, không `.catch`. `restartWorkflow`: không break, không mail.
- Không có cờ `runPostActions`, không có `runAfterWfAction` / `runExtrasAfterWfAction` (xoá hết khi so với Doji). Không có `updateReferrersAndNotify`.
- Joi v4 (`workflow-actions.validation.ts`): reject, return, keep-decision, skip **không có `shareOutside`**; request-to-change cũng không có `shareOutside` / `requestTaskAttachments`, nhưng có `requestToChangeDuedate`. Approve có `shareOutside`. Có `/approve-automate-auth`, `/reject-automate-auth`, `/cancel-by-ecm`, `@SkipSessionCheck`.
- Hệ quả (**[V4]** lỗi): nếu người dùng nhập mail người ngoài khi reject / return / keep-decision / request-to-change thì FE v4 gửi `shareOutside` và BE v4 trả **400** vì Joi mặc định cấm field lạ (`JoiValidationPipe` không bật `allowUnknown`, `abortEarly: false`). PLAN-118030 của Doji ghi chính xác lỗi này của V35-1.1.16 và vì thế thêm `shareOutside` vào Joi của Doji.
- Mail chia sẻ người nhận thông tin khi duyệt / từ chối / trả về: v4 chỉ gọi `requestService.updateReferrers`, hàm này không gửi mail (mail nằm ở controller `/update-referrers`). Nên trên v4, chọn người nhận thông tin khi duyệt thì chỉ cập nhật `referrers`, **không có mail `SHARE_REQUEST_WORKFLOW_ACTION`**, trừ khi chọn "gộp mail theo mẫu" (`sendMailByTemplate`).
- Không gửi mail người ngoài cho skip / apply-change trên v4.
- Hai thiếu sót khác của v4: `changeChecker` không tự cắt quyền (FE phải gọi), file đính kèm yêu cầu xin ý kiến / điều chỉnh vẫn do FE lưu sau action (mail có thể thiếu file).
- `workflow.service.ts` **[V4]**: file ở `backend-rfa` dài 1874 dòng (v35 953 dòng). Không phải ~58 dòng như đề bài (đó là file bên `backend-core-entity`, khác file). Hàm `breakPermissionAfterActionWorkflow` giống nhau từng dòng giữa hai bản; phần dài hơn của v4 là các tính năng khác (chưa đọc hết).
- `workflow-expanded.service.ts` **[V4]**: tối ưu hiệu năng (`Promise.all`, `findAll` thay `paginate`), thêm `WorkflowRuleApproverService`, `EFormService`, `buildExpressionParser` / `evaluateRule` (chọn người duyệt theo rule). Không liên quan gộp API / mail.
- `type.ts` **[V4]**: ngoài ba interface `ISendMailByTemplate / IUpdateReferrers / IShareOutside` (giống hệt Doji) còn thêm hàm `buildExpressionParser`, `evaluateRule`, `evaluateStepJumpRules`. Doji `type.ts` chỉ có 3 interface (file mới trong 118030).

### Ma trận trộn FE/BE khác thế hệ

Ký hiệu: FE-Doji = FE `deploy/doji` sau 118030, FE-Doji-cũ = trước 118030, FE-v4 = frontend v2.0.16; BE-Doji / BE-v4 tương ứng. Kết quả suy luận từ Joi + code, **chưa chạy thật**.

| Action | FE-Doji → BE-v4 | FE-v4 → BE-Doji | FE-Doji-cũ → BE-Doji (mới) / BE-v4 |
|---|---|---|---|
| Trình (desktop) | Chạy được. FE gửi `{rfaRelatedItemsId}`, BE v4 tự làm related + break + mail (BE v4 không có Joi). Không check quyền 403 (trả exception với HTTP 200). | Chạy được, BE-Doji check 403 đúng. | FE-Doji-cũ gọi thêm break + mail nữa nên BE-Doji (cờ `runPostActions`) thành **mail trùng**. BE-v4 cũng trùng (tự gửi). |
| Trình lại | **Mất mail và mất cắt quyền** (FE Doji bỏ gọi, BE v4 restart không làm). | **Trùng mail** (FE v4 gọi `send-email-after-start-workflow` + BE Doji cờ `true` cũng gửi). Cắt quyền gọi 2 lần, vô hại. Car (`listUuidStepJump`, `restartWfReqAutoCancel`) còn bị Joi Doji cấm: **400**. | |
| Phê duyệt | Chạy được (v4 Joi nhận hết). Thiếu mail chia sẻ người nhận thông tin. | **400 luôn**: FE v4 luôn gửi `createDms` (boolean), `approvers` (mảng), nên Joi Doji (không có các field này) từ chối. | FE-Doji-cũ + BE-Doji: **mail trùng** (BE tự gửi + FE gọi `send-email-after-approve`). |
| Từ chối | Chạy; **400 nếu có mail người ngoài** (Joi v4 không có `shareOutside` ở reject). | Chạy được. | Trùng mail. |
| Trả về | Như từ chối (400 nếu có mail người ngoài). | **400 luôn** (FE v4 luôn gửi `stepReturn`). | Trùng mail. |
| Bỏ qua (skip) | Chạy; 400 nếu có mail người ngoài (Joi v4 không có `shareOutside` ở skip). Mail do controller v4 gửi. | Chạy được. | Trùng mail. |
| Giữ quyết định | 400 nếu có mail người ngoài. | Chạy được. | Trùng mail. |
| Yêu cầu điều chỉnh | 400 nếu có `shareOutside` hoặc `requestTaskAttachments` (FE Doji gửi khi chưa có task con mà có file). Không có trường hợp đó: chạy, nhưng FE Doji **không còn ghi** `requestTaskAttachments` sau action (chỉ còn `editSupervisor`) và BE v4 không lưu thay, nên file đính kèm yêu cầu có thể **không được lưu** khi đã có task con và không có `newChildTaskAttachments`. **[?]** (chưa chạy thật). | **400 luôn** (`requestToChangeDuedate` luôn là số, `0` nếu không chọn). | Trùng mail. |
| Áp dụng điều chỉnh | Chạy; 400 nếu có mail người ngoài (`workflowRequestToChangeValidation` v4 không có `shareOutside`). | Chạy được. | Trùng mail. |
| Xin ý kiến | 400 nếu FE Doji gửi `requestTaskAttachments`; không có file thì chạy, BE v4 tự break + mail. | **400 luôn** (FE v4 gửi `requestId`, Joi Doji không có). | Trùng mail. |
| Trả lời ý kiến | Chạy; break + mail do BE v4. | **400 luôn** (FE v4 gửi `requestId`). | Trùng mail, mẫu mail đổi. |
| Thêm / đổi người duyệt, thêm checker, sửa giám sát | Chạy (BE v4 có `newApproversId`, `userCanSee`). | Chạy. | FE-Doji-cũ + BE: cắt quyền 2 lần, vô hại. |
| Đổi checker | **Mất cắt quyền** (FE Doji bỏ gọi, BE v4 `changeChecker` không tự cắt). | Chạy (cắt quyền 2 lần, vô hại). | |
| Đổi người trình | Chạy (BE v4 nhận `requestId`). | Chạy. | |
| Đóng dấu / ký số | FE Doji gửi `requestId` → BE v4 break + mail. Chạy. | FE v4 không `requestId`, BE-Doji gửi mail nhưng không cắt quyền, FE v4 tự cắt sau đó. Chạy. | |
| Todo hàng loạt | Có mail, không cắt quyền. Giống nhau. | Giống nhau. | |
| Recall / Revoke | **404**: FE Doji gọi `recall-workflow`, v4 đã đổi thành `revoke-workflow`. | **404** (ngược lại). Mẫu mail cũng đổi `TASK_RECALL` → `TASK_REVOKE`, service đổi `WorkflowRecallService` → `WorkflowRevokeService`. | |

Ghi chú: các "cũ" ở cột 4 dùng các API `send-email-after-*` và `break-permissions-after-*` vẫn tồn tại ở cả hai BE, nên FE cũ chạy được nhưng gửi trùng. PLAN-118030 cũng cảnh báo điều này và yêu cầu deploy FE + BE cùng lúc, bust cache.

### Mail và cắt quyền: khác biệt chi tiết

#### Mail sau action

**Điểm chung (giống ở cả hai bản).** `WorkflowSendEmailService.sendMailAfterWfAction(action, taskId, userViaMail?)` kiểm tra người thao tác là approver hoặc được uỷ quyền (`checkApprover` / `checkIsDelegated`), nếu không thì ném 403 (log lại). Rồi:

- Chọn mẫu:

| action | mẫu mặc định | mẫu ghi đè theo bước |
|---|---|---|
| approve | `TASK_APPROVE` (hoặc `TEMPLATE_WHEN_APPROVE_TASK` nếu `allowNotifyApproversWhenStepDone` và bước nằm trong `stepsNotifyApproverWhenDone`) | `stepJumpSetting.emailSetting_approved` |
| reject | `TASK_REJECT` | `emailSetting_rejected` |
| return | `TASK_RETURN` | `emailSetting_returned` |
| skip | `TEMPLATE_REQUEST_SKIPED` (chỉ khi gọi với action `'skip'`; đường `/skip` hiện tại gọi với `'approve'`) | (xem lưu ý skip phía trên) |
| keep-decision | không có mẫu mặc định | không có |

- Nếu trạng thái phiếu bằng trạng thái "hoàn thành" của action (Approved / Rejected / Returned): gửi thông báo kết quả qua `sendEmailWorkflowWithNotificationSetting` cho: người tạo và / hoặc requester (app setting `SEND_MAIL_RTC_RT_TO_CREATED_BY_REQUESTER`: `requester` / `both` / mặc định người tạo), người được chia sẻ (`allowNotifyReferers`), mọi approver (`allowNotifyApprovers` kèm các loại trừ), người / nhóm tùy chọn, và chính người vừa duyệt nếu app setting `SEND_MAIL_SELF` bật.
- Nếu phiếu còn chạy tiếp: tìm các task `IN_PROGRESS` mới, gửi Power Automate (`sendMailToApproves`) rồi nếu app setting `ENABLE_EMAIL_APPROVE` bật và flow không bật `disabledSendMailApprove` thì gửi mẫu `TASK_SUBMIT` (hoặc mẫu ghi đè) cho approver bước kế tiếp (User thì lấy `getUserApprovableEmails`, gồm cả người được ủy quyền; Group thì từng thành viên). Thêm các nhánh phiếu xe, phòng họp, `TASK_PROGRESS` cho requester, `SEND_MAIL_SELF_AND_APPROVER`.
- Mail xin ý kiến / điều chỉnh (`sendMailAfterWfAction2`): `requestToChange` → `TASK_MODIFY_REQUEST` gửi người tạo / requester; `applyChange` → `TASK_MODIFY_FEEDBACK` gửi approver task cha (và tất cả task cha trước nếu `SEND_MAIL_ALL_PARENT_TASK`); `requestToSupport` → `TASK_SUPPORT_REQUEST`; `requestToSupervisor` → `TEMPLATE_RECEIVE_SUPERVISOR_TASK`; `submitSupport` → `TASK_SUPPORT_FEEDBACK` gửi approver + checker của task cha. Tệp đính kèm lấy từ `requestTaskAttachments` / `submitTaskAttachments` của task.
- Mail theo mẫu (`sendMailByTemplate`): FE tính `to` = mail công việc của người nhận thông tin (user hoặc từng thành viên group) + mail người ngoài; `cc` = người nhận thông tin Cc + mail người ngoài Cc + requester + chính người thao tác. Mẫu = `mergeMailToTemplate` (app setting `MERGE_MAIL_TO_TEMPLATE`). Khi `mergeMailToTemplate` có giá trị, FE đặt `isSendEmailNotification: !mergeMailToTemplate = false` cho `updateReferrers` (tránh gửi trùng, chỉ cập nhật `referrers`) và bỏ qua `shareOutside` (mail người ngoài đã nằm trong `to` của mẫu).
- Người nhận thông tin (`updateReferrers`): FE tính `newReferrers` = referrers cũ + To + Cc, `customEmailCode = 'SHARE_REQUEST_WORKFLOW_ACTION'`.
  - **[DOJI]** `updateReferrersAndNotify` gửi mail `SHARE_REQUEST_WORKFLOW_ACTION` đến To (kèm Cc) nếu `sendTo` có và `isSendEmailNotification` và phiếu không phải Draft. Tệp đính kèm lấy theo task (và task con xin ý kiến gần nhất nếu task đang PENDING).
  - **[V4]** Không gửi mail (xem trên).
- Mail người ngoài (`shareOutside`): `requestService.shareOutside` ghi activity log, rồi dùng mẫu `TEMPLATE_EMAILS_OUTSITE`, hoặc `TEMPLATE_EMAILS_OUTSITE_ACTION` nếu có `taskId`. FE chỉ tạo payload khi app setting `enableSendMailToUsersOutsite` bật, có mail người ngoài, có `taskId`, và không dùng "gộp mail theo mẫu". Trên Doji BE gọi hàm này với `loginNames = []`, nên không dính Joi `/external-share` (Joi chỉ áp ở controller).

**[V4] khác biệt trong `sendMailAfterWfAction`** (diff `workflow-sendemail.service.ts` 734 dòng thêm / 328 xoá):
- App setting `DISABLE_SEND_MAIL_BY_LOGIN_NAME` (Task 111840, merge 2026-06-24, Doji **không có**): khi bật, mọi chỗ trước kia dùng `workEmail || loginName` sẽ dùng `workEmail || ''`. Tức không còn coi `loginName` như địa chỉ mail dự phòng. `usersLoginName` vẫn được truyền riêng cho kênh thông báo / Power Automate (`email.service.ts: loginNames: body.usersLoginName || emails`). Phạm vi bao gồm approver bước kế, người tạo, requester, `sendMailAfterWfAction2` (mọi case), `sendEmailWorkflowWithNotificationSetting`, `sendEmailAfterStartWorkflow`, huỷ, uỷ quyền. **[?]** Chưa kiểm tra mọi nơi dùng; nhánh `sendEmail` gửi SMTP chưa đọc hết.
- `disableSendMail` (tham số mới ở approve, reject, `handleAutoIntegration`, `sendMailToApproves`, `startWorkflow`): dùng cho tích hợp ECM (phiếu mượn). Caller đã tự gửi nên bỏ qua mail chung để tránh trùng.
- `sendMailToApproves` trả về danh sách task đã gửi qua Power Automate để mail SMTP không gửi lại (tránh trùng), thêm `emailBody` theo từng bước (`notiStepsPowerAutomate`), webhook ECM tạo thông báo trong app (`URL_CREATE_NOTIF_ECM_FROM_RFA`).
- Link trong mail Power Automate: Doji `${appUrl}#/rfa-detail/${id}`, v4 `${appUrl}?url=/rfa/rfa-detail/${id}`.
- `getDirectManagerIdsOfApproversTurn` (v4): lọc QLTT theo `withoutSteps`, `withoutCustomStep`, `withoutFollowingApprovers`, `withoutLastActiveStep`, `withoutUsersInPendingStep`.
- `allowNotifyApproverWhenStepRejected` (v4): reject thì gửi thêm cho approver của các bước cấu hình.
- Return: `return_extra[uuid].emailTemplate` để chọn mẫu theo bước trả về (`uuid` truyền vào từ `stepReturn`).
- Mail recall đổi mẫu `TASK_RECALL` → `TASK_REVOKE`.
- Thêm `sendMailApprover`, `sendMailForDriver` (`DRIVER_DISPATCH_EVENT_EMAIL`) cho phiếu mượn / xe.
- Doji có sẵn mà v4 không còn: `runAfterWfAction`, `runExtrasAfterWfAction`.

#### Cắt quyền (break permission)

Áp lên đối tượng nào, khi nào (nội dung hàm đọc từ cả hai bản):

| Hàm | Khi nào | Áp lên | Doji vs v4 |
|---|---|---|---|
| `breakPermissionAfterActionWorkflow(requestId \| request)` | Sau approve / reject / return / skip / keep-decision | `requestService.updatePMSWorkflow(request)` cập nhật quyền cho các approver. Nếu phiếu `Rejected` thì **gỡ** `FullControl` + `Edit` của requester trên thư mục RFA. | Giống từng dòng. Khác: Doji gọi bằng `requestId` do FE gửi (BE chạy nền, có `.catch`), v4 cũng thế nhưng không `.catch`. Nếu không có `requestId` (Todo hàng loạt) thì cả hai đều không cắt quyền. |
| `breakPermissionAfterStartWorkflow` | Sau trình / trình lại | Kiểm tra `checkAuthor` (403 nếu không phải tác giả), rồi `setAttachmentsPermissionWhenSubmitWorkflow(listStep, request)` + `updatePMSWorkflow`. | Hàm cùng khung. Doji: do cờ `runPostActions` (hoặc FE gọi với nhánh `cancelByJob`). v4: `startWorkflow` luôn gọi, restart do FE gọi. |
| `breakPermissionAfterRequestToChange` | Sau yêu cầu điều chỉnh | **Gán** `Edit` cho requester (`userIds: [requester]`). | Giống. Doji chỉ chạy khi `sendMail` (controller luôn bật). v4 luôn chạy. |
| `breakPermissionAfterApplyChange` | Sau áp dụng điều chỉnh | Nếu flow `requesterCanEditFile` không bật thì **gỡ** `Edit`. | **Khác**: Doji gỡ `Edit` của **requester** trên cả thư mục (`userIds: [requester.id]`); v4 gỡ `Edit` của **người đang thao tác** (`currentUser.dbUser.principal.id`) và tách riêng `action: 'main'` + `'attach'`. **[?]** Doji chưa tách main / attach. Chưa đối chiếu tác động nghiệp vụ. |
| `breakPermissionAfterRequestSupportTask(requestId, supporters)` | Sau xin ý kiến | **Gán** `Read + NEXTG_ADD_ONLY` cho từng supporter trên phiếu và thư mục `_WorkflowTask`. | Giống. |
| `breakPermissionAfterSubmitSupport` | Sau trả lời ý kiến | **Gỡ** `Edit` của người trả lời (`currentUser.dbUser.id`). | Giống. |
| `breakPermissionAfterAddTask(requestId, ids)` | Sau thêm / đổi người duyệt, thêm checker, sửa giám sát, đổi checker | **Gán** `Edit` + `withWFTask: true` cho ids mới. | Giống. Doji: BE tự gọi cả 4 (nhưng changeChecker có điều kiện: đã có checker). v4: BE tự gọi cho addApprovers / changeApprover / addCheckerSupervisor, **changeChecker thì FE v4 gọi**. |
| `breakPermissionAfterChangeRequester(requestId, newRequesterId)` | Sau đổi người trình | **Gán** `Read` cho requester mới trên phiếu, `main`, `attach`. | Giống. Doji: gọi trong controller `/change-requester`, có `.catch`. v4: gọi trong controller, không `.catch`. |
| `breakShareViewRequest(requestId, principalIds)` | Khi chọn người xem trong modal | **Gán** `Read` trên phiếu / main / attach. | Cả hai bản **giữ ở FE** (modal gọi trước action). v4 chỉ lấy `fields` tối thiểu. |

Hai bản đều giữ ở FE: `breakShareViewRequest`, upload SharePoint, `workflowTasksService.update(attachments)`.
Đáng chú ý: ở Doji, thêm / đổi checker và `breakPermissionAfterRequestToSupport` giờ chạy theo `sendMail` / `userCanSee` do FE truyền. Nếu FE cũ không truyền `userCanSee` thì BE Doji không cắt quyền cho checker mới, và FE cũ vẫn gọi riêng `break-permissions-after-add-task` nên bù được. Với client mới (FE Doji), BE phụ thuộc hoàn toàn vào các field này.

#### Khác biệt nhỏ cần biết khi merge

- **Joi `skip / keep-decision / reject / return / request-to-change`** — Doji có `shareOutside`, v4 không. Merge nên giữ phiên bản Doji (mở rộng) để không 400.
- **Joi `request-to-support`, `submit-support`** — v4 thêm `requestId` (cần giữ nếu giữ FE v4). Doji thêm `requestTaskAttachments` cho request-to-support. Hợp nhất phải có cả hai.
- **Joi `approve`** — v4 thêm `createDms, stepApproved, approvers, dataEformRequest, disableSendMail`. `reject` thêm `disableSendMail`; `return` thêm `stepReturn`; `request-to-change` thêm `requestToChangeDuedate`; `restart` thêm `listUuidStepJump, restartWfReqAutoCancel`.
- **Thứ tự tham số các hàm service** khác nhau (ví dụ `rejectWorkflow`: v4 có thêm tham số `undefined` ở vị trí 6 trong controller; `returnWorkflow` v4 chèn thêm tham số; `startWorkflow` v4: `(…, rfaRelatedItemsId, user?, disableSendMail?)`, Doji `(…, rfaRelatedItemsId, runPostActions?)`; `restartWorkflow` v4: `(requestId, comment, listUuidStepJump, textAutoRunJob, curUser, restartWfReqAutoCancel)`, Doji: `(requestId, comment, listUuidStepJump?, textAutoRunJob?, curUser?, restartWfReqAutoCancel?, runPostActions?)`). Gộp tham số theo vị trí rất dễ sai, nên gộp theo tên.
- **Chữ ký `requestSupportTask` / `submitSupportTask`**: Doji `(…, notCreateActivity, sendMail, requestTaskAttachments)` / `(…, sendMail)`; v4 `(…, notCreateActivity, sendMail, requestId)` / `(…, sendMail, requestId)`.
- **Mail chia sẻ người nhận thông tin**: Doji mới có. Nếu merge theo v4 thì mất mail `SHARE_REQUEST_WORKFLOW_ACTION`.
- **Trình mobile v4** vẫn gọi break + mail sau `startWorkflow` trong khi BE v4 `startWorkflow` đã tự làm: mail trùng (chưa kiểm chứng).
- **Cấu trúc thư mục FE**: v4 `01.rfa-detail`, Doji `01.rfa-detail-new`. StampModal ở `98.other-modals/stamp-modal/` (v4) so với `05.modals/stamp-modal/` (Doji); digital sign: v4 `08.digital-sign/UpdatePositionDigitalSignModal.tsx`, Doji `digital-sign/DigitalSignModal.tsx`. Không thể áp patch diff theo đường dẫn.

### Chưa chắc / chưa đọc

- **Chạy thật**: toàn bộ ma trận, đặc biệt "400 luôn" và "trùng mail", suy luận từ Joi, tham số FE gửi và code BE. Chưa dựng môi trường chạy. Cần test: duyệt / trả về / yêu cầu điều chỉnh / xin ý kiến với FE khác thế hệ.
- **Request-scope sau response**: chưa kiểm chứng `this.request.user` (nj-request-scope) còn hợp lệ trong tác vụ nền Doji sau khi response đã trả. PLAN nói "giống 1.1.16 đang chạy".
- **Skip và mẫu mail**: Doji `skipWorkflow` gọi `runAfterWfAction('approve', ...)`, nên `sendMailAfterWfAction` thấy `action === 'approve'` (mẫu `TASK_APPROVE`) chứ không phải `'skip'` (mẫu `TEMPLATE_REQUEST_SKIPED`). Cũ: FE gọi `sendMailAfterApprove` cho skip, nên cùng hành vi cũ. v4 controller cũng gọi `sendMailAfterWfAction('approve', ...)`. Tức cả hai chỉ dùng `TASK_APPROVE`. Chưa kiểm tra thực tế nhánh `action === 'skip'` có caller nào khác không.
- **Nhánh `restartWorkflow` Doji**: `runAfterStartWorkflow(requestId, true)` chỉ đặt ở một nhánh thành công (trước `return resultReq`). Chưa đọc hết các nhánh khác của `restartWorkflow` (ví dụ nhánh huỷ rồi trình lại) xem có nhánh nào không gọi post-action. Chưa đọc kỹ `catch` cuối `startWorkflow` có `throw` lại không.
- **`DISABLE_SEND_MAIL_BY_LOGIN_NAME`**: chưa đọc hết `email.service.ts` (nhánh SMTP, `sendEmailWorkflow`) để xác nhận tác động khi `workEmail` trống. Giá trị mặc định của app setting cũng chưa kiểm tra (theo commit 77378f7 thì tắt tính năng khi bật).
- **`workflow-expanded.service.ts`, các nhánh còn lại của `workflow.service.ts` v4 (1874 dòng)**: chỉ đọc phần cắt quyền / mail liên quan. Phần Power Automate theo bước, ECM, rule approver chỉ nêu tóm tắt, chưa phân tích sâu.
- **Các commit Doji khác** (recall `8d38c20284`/`43c781b0f0`/`3562825944`, "thiết lập chuyển bước" `3b6facc8f3`, tạo phiếu liên kết `1256282e05`, huỷ phiếu `647bf1c696`...): chỉ nhìn tên file khi cần cho ma trận recall. Chưa đọc logic.
- **FE**: chưa đọc hết `RFATodoApproveModal` / `...ForPM` của hai bản (chỉ xác nhận không truyền `requestId`); chưa xác nhận `00.RFADetailOldVersion.tsx` còn được dùng hay không.
- **Cột "FE-Doji-cũ" ở ma trận**: dựa vào diff FE. Chưa tải bản FE Doji trước 118030 để chạy.


---

## Việc cần xử lý và phân quyền phiếu

Phạm vi đã đọc: backend `libs/rfa/src/services/workflow-task/{workflow-task.service.ts, workflow-task.dal.ts}`, `controllers/workflow-task/*`, `services/request/request-permission.service.ts`, `request.service.ts` (hàm `checkPermissionView`, `getAllDelegatedOfRequest`), `workflow-delegation-setting`, `workflow-rule`; frontend `pages/02.todo/*` và `commons/services/workflow-task`.

Quy ước nhãn: **[DOJI]** = commit trên deploy/doji từ 2024-10-08; **[V4]** = chỉ có ở v4 (v2.0.16); **[?]** = chưa rõ nguồn hoặc chưa chắc.

Kết luận quan trọng trước khi đọc chi tiết: ở nhóm này Doji gần như KHÔNG sửa logic danh sách. Toàn bộ khác biệt lớn là do v4 phát triển thêm.

### Tóm tắt

- **[DOJI]** Trong phạm vi nhóm này Doji chỉ chạm đúng 1 dòng: commit `8d38c20284` (Ticket 90736, recall phê duyệt, 2025-03-15) sửa kiểu của `WorkflowTaskService.updateOne` thành `EntityData<... & { deleted?: boolean }>`. Mục đích: khi recall, task của các bước sau bị đánh dấu `status=DELETED, outcome=REMOVED, deleted=true` để các danh sách tự loại ra (mọi query danh sách đều có `deleted: {$ne:true}`). `workflow-task.dal.ts`, `request-permission.service.ts`, `workflow-delegation-setting`, `workflow-rule`, controller workflow-task: Doji không sửa gì. Frontend `pages/02.todo`: chỉ thêm `'item1'` vào populate (commit `6636d87809`).
- **[V4]** Cách chạy danh sách "Cần xử lý" đã viết lại: `$match` đầu tiên (buildQueryMatchFirst) được thu hẹp thêm `outcome: DRAFT` và `status` theo hằng `TODO_APPROVER_STATUSES` / `TODO_CHECKER_STATUSES` để dùng index. Điều kiện nghiệp vụ của nhánh Todo không đổi.
- **[V4]** Danh sách "Cần xử lý" tự sắp xếp phiếu Hỏa tốc (`URGENCY.EXPRESS`) lên đầu, rồi Gấp, rồi còn lại (`prioritySort`), sau đó mới tới sort người dùng chọn. v35 chỉ sort theo `request.submissionForApprovalDate` giảm dần hoặc sort người dùng.
- **[V4]** "Sắp đến lượt" (Upcoming) chuyển sang truy vấn trực tiếp trên collection `requests` (hàm mới `getUpComingTodo`, `buildQueryUpComingRequest`), trả về 1 dòng mỗi phiếu. v35 vẫn truy vấn trên `workflow-tasks`. Có nghi vấn nhánh uỷ quyền của Upcoming ở v4 không còn khớp (xem mục Upcoming).
- **[V4]** Hành vi phân trang/đếm đổi: v35 gộp theo phiếu (đếm số phiếu khác nhau, loại trùng phiếu bằng `uniqBy`); v4 ở "Cần xử lý" và "Đã xử lý" đếm số TASK và không loại trùng. Phiếu có nhiều task cùng khớp có thể hiện nhiều dòng và badge đếm lớn hơn.
- **[V4]** Quyền xem phiếu (`checkPermissionView`) thêm điều kiện c15: admin RFA (`PermissionType.AdminRFA`), hoặc thuộc `groupAdmin` của loại phiếu hoặc nhóm phiếu. v35 không có. Quyền SharePoint cho thư mục `comments` (chỉ thêm, không sửa) cũng chỉ có ở v4.
- **[V4]** Cờ cấu hình mới: `RFA_SEARCH_NAME_FILE_MAIN_ATT` (tìm theo tên file chính), `ALLOW_EMPTY_APPROVER_FROM_STEP2` và `UUIDS_STEPS` (hội đồng biểu quyết, chọn lại người duyệt). Các cờ cũ `SHOW_REUQEST_RETURNED_IN_TODO`, `ENABLE_EASY_LOAD_TODO`, `ENABLE_CURRENT_STEP_IN_LISTING`, `LIST_DISABLE_REQUEST_TYPE_FOR_VIEW_RFA`, `LIST_DISABLE_CATEGORY_FOR_VIEW_RFA`, `CAN_NOT_VIEW_REQUEST_AFTER_DONE_REVIEW_ENABLE` hoạt động giống nhau ở hai bản.
- **[V4]** Endpoint recall đổi tên: Doji `POST /recall-workflow` (`WorkflowRecallService`), v4 `POST /revoke-workflow` (`WorkflowRevokeService`). Logic soft-delete task các bước sau giống nhau (`status DELETED / outcome REMOVED / deleted true`). Merge một bên mà không đổi bên kia sẽ gãy nút recall.

### So sánh từng danh sách/luồng

#### 1. Điều kiện chung cho mọi danh sách (buildQuery)

Mọi danh sách dựng `query = { $and: [ {deleted:{$ne:true}, $or: queryByPermissions}, nin(listDisableRequestType), nin(listDisableCategory), ...filter ] }`.

| Điều kiện / bước | v35 | v4 | Nhãn | Hệ quả khi merge |
|---|---|---|---|---|
| Loại phiếu / nhóm phiếu bị ẩn (`LIST_DISABLE_*_FOR_VIEW_RFA`) | Thêm `'request.requestType': {$nin: ...}` và `'request.category': {$nin: ...}`. Nếu người dùng lọc đúng nhóm đó thì bỏ nhóm đó khỏi danh sách ẩn; nếu lọc nhóm Đặt xe (`ID_CATEGORY_CAR_BOOKING`) thì bỏ các loại phiếu trong `LIST_ID_REQUEST_TYPE_CAR_BOOKING` khỏi danh sách ẩn | Y hệt | giống nhau | Không ảnh hưởng |
| Đọc app setting | Đọc tuần tự từng cờ (await liên tiếp) | Đọc song song bằng `Promise.all` | [V4] | Chỉ tối ưu tốc độ |
| Lọc từ khoá | `$regex: keyword.trim()` không escape; số thuần thì thêm `request.counter == số`; tìm trên `request.code`, `request.title` (Todo) hoặc thêm `contentSearch` (service easy-load) | Escape ký tự regex (`escapedKeyword`); nếu bật `RFA_SEARCH_NAME_FILE_MAIN_ATT` thì thêm `request.additional.dataEform.mainDocuments.name` và nạp thêm lookup `e-forms` | [V4] | v35 gõ `(` hay `[` vào ô tìm có thể lỗi regex; v4 an toàn. Cần thêm cờ nếu muốn tìm theo tên file |
| Lọc mới | không có | `paymentStatus` (true thì `request.paymentStatus=true`, false thì `$ne true`), `nor`, `destination`, `departureLocation`, `numberPeopleFrom`... ; địa điểm đổi trường từ `additional.dataEform.meetingRoomPicker.location.name` sang `additional.dataEform.location.name` | [V4] | Phải đồng bộ schema e-form nếu Doji có dữ liệu cũ dùng `meetingRoomPicker.location` |
| Lọc hạn xử lý (`RFA_TODO_DUEDATE_TYPE`) | Quá hạn / Trong hạn: với Todo chỉ xét task chưa hoàn thành (`completedDate` không tồn tại); với danh sách khác xét thêm `dueDate < completedDate` | Y hệt | giống nhau | Không ảnh hưởng |
| Giới hạn số dòng mỗi trang | Validation `limit: z.number().min(0).max(100)` | `limit: z.number().min(0)` (không trần), thêm `path` (đường dẫn trang để lấy cấu hình cột), `generateFileExcel`, `pathName` | [V4] | Doji vẫn chặn 100 dòng; v4 cho phép tải lớn (cần cho export) |
| Lấy dữ liệu theo cấu hình cột (`listing-config`) | Luôn lookup đầy đủ, `$project` cố định | Lấy `ListingConfigEntity` theo `payload.options.path`; nếu có `selectFields` thì chỉ giữ các lookup nằm trong `populateFields` (+ `requester`, `referrers`) và `$project` đúng các trường cấu hình | [V4] | API trả ít trường hơn; frontend v35 không gửi `path` nên khi chạy trên backend v4 vẫn nhận dữ liệu đầy đủ (không có config thì không lọc) |

#### 2. "Cần xử lý" (TodoType.Todo)

`buildTodoQuery` giống nhau về logic ở cả hai bản, v4 chỉ thay danh sách status bằng hằng số. Ai thấy việc gì:

| Nhánh | v35 | v4 | Nhãn | Hệ quả khi merge |
|---|---|---|---|---|
| Nhánh 1: người được uỷ quyền | Có uỷ quyền còn hiệu lực (`fromDate<=now`, `toDate` null hoặc >= now) mà `delegatedApprovers` chứa mình: task có `approver = principal của người uỷ quyền`, `status=IN_PROGRESS`, `outcome=DRAFT`, phiếu `WaitingForApproval` hoặc `RequestToUpdate`. Nếu uỷ quyền chọn loại phiếu thì thêm `request.requestType in ...`; nếu chọn quy trình thì `request.workflow.config.idTemplate in ...` | Y hệt | giống nhau | Không ảnh hưởng |
| Nhánh 2: là người duyệt (cá nhân hoặc nhóm của mình) | `approver in samePerms`, `status in [IN_PROGRESS, REQUEST_TO_UPDATE, REQUEST_TO_SUPPORT, REQUEST_TO_SUPERVISOR, REQUEST_TO_CANCEL]`, `outcome=DRAFT`, không có `checker`, và (phiếu `WaitingForApproval`/`RequestToUpdate` hoặc `customStatus=WaitingForCancellation`) | Y hệt, nhưng status lấy từ `TODO_APPROVER_STATUSES` | [V4] chỉ refactor | Nếu Doji thêm status mới phải thêm vào hằng số, vì `$match` đầu tiên của v4 dùng chung hằng số này |
| Nhánh 3: là người kiểm tra (checker) | `checker in samePerms`, `status=IN_PROGRESS`, `outcome=DRAFT` | Y hệt (`TODO_CHECKER_STATUSES = [IN_PROGRESS]`) | giống nhau | Không ảnh hưởng |
| Nhánh 4: phiếu của mình bị trả lại | Chỉ khi `SHOW_REUQEST_RETURNED_IN_TODO = 'true'`: `request.requester = mình`, `request.status = Returned`, không có `customStatus` | Y hệt | giống nhau | Không ảnh hưởng ở tầng query |
| `$match` đầu tiên (buildQueryMatchFirst) | `$or [ {approver in samePerms}, {checker in samePerms}, {request in <danh sách phiếu liên quan>} ]` | Với Todo (không có handover, không có `onlyFromPrincipalApprover`) thu hẹp thành 2 nhánh: `{approver in samePerms, outcome:DRAFT, status in TODO_APPROVER_STATUSES}` và `{checker in samePerms, outcome:DRAFT, status in TODO_CHECKER_STATUSES}`; thêm `{request in ...}` nếu có | [V4] | Chỉ lọc sớm, kết quả cuối giống nếu query đúng. Rủi ro đã được tác giả ghi chú: hai nơi phải luôn đồng bộ |
| Danh sách phiếu liên quan đưa vào `$match` đầu | `requester in samePerms` (so SAI loại id: `requester` là User, `samePerms` là principal), thêm `requestType in requestTypeIdDelegation` (mảng luôn rỗng vì `concat` không gán lại), thêm `upcomingApprovers` nếu Upcoming/All; không lọc status; dùng `paginate` | `requester = currentUser.dbUser._id` VÀ `status = Returned`; `upcomingApprovers` nếu Upcoming/All; chỉ lấy `fields:['id']` | [V4] | Ở v35 phiếu bị trả lại của mình khả năng không lọt qua `$match` đầu dù nhánh 4 ở trên đúng (chưa chắc, cần test; hai điều kiện lệch loại id). v4 sửa bằng comment "request.requester lưu user id, không phải principal id" |
| Uỷ quyền khi nạp `$match` đầu | Không có `onlyFromPrincipalApprover`/`handover` | `handoverFromUserId`: xem danh sách NHƯ người khác (thay `currentUser` bằng user đó, bỏ danh sách phiếu liên quan); `onlyFromPrincipalApprover`: chỉ lấy task có `approver = principal đó` hoặc `checker in samePerms` | [V4] | Tính năng bàn giao (hand-over) không có ở v35 |
| Sắp xếp | `{ 'request.submissionForApprovalDate': -1 }` hoặc sort người dùng | `prioritySort` (Hỏa tốc=1, Gấp=2, khác=3) tăng dần TRƯỚC, rồi sort người dùng/mặc định `request.submissionForApprovalDate: -1` | [V4] | Người dùng Doji sẽ thấy thứ tự khác: phiếu Hỏa tốc/Gấp nổi lên đầu |
| Phân trang, đếm | Đếm `$group` theo `request._id` (số phiếu). Lấy trang bằng `$skip/$limit` trên TASK, sau đó `_.uniqBy(request._id)` bằng JS (có thể ra ít hơn `limit` dòng) | Đếm bằng `$facet {$count}` trên TASK (không gộp theo phiếu cho loại ≠ Upcoming); lấy trang `getPipeline(...).concat([$skip,$limit])`, KHÔNG `uniqBy` | [V4] | Nếu một phiếu có 2 task cùng khớp (vừa duyệt vừa là người uỷ quyền, hoặc nhiều task song song) v4 hiện 2 dòng và đếm 2. Chưa tìm thấy chỗ khử trùng ở nơi khác |
| `totalWft` / `changedNo` | `totalWft` = số task `REQUEST_TO_UPDATE` chưa APPROVED của phiếu trong trang; `changedNo` = đếm task `REQUEST_TO_UPDATE`+`APPROVED` | Y hệt; thêm bước merge `usersViewed` vào `request` (tự theo dõi đã xem) | [V4] | Cần `RequestUsersViewedService` nếu merge |
| "Chờ soát xét / Đã soát xét" (`supportStatus`) | không có | `getSupporrtTaskQuery`: lookup task `REQUEST_TO_SUPPORT` của phiếu; nếu có task `outcome=DRAFT` và `originApprover` là mình (hoặc nhóm của mình) thì `'Chờ soát xét'`; nếu có task `REQUEST_TO_SUPPORT` đã `APPROVED` thì `'Đã soát xét'`; không thì null | [V4] | Frontend v4 có cột `supportStatus`; v35 không có cột này |
| Bước hiện tại (`ENABLE_CURRENT_STEP_IN_LISTING`) | `fillCurrentStep`: chỉ nạp task `IN_PROGRESS`, `currentStep = {stepName, startDate, approvers}`; phiếu `Returned` hiển thị bước "Trình lại" và approvers = người tạo | Nạp thêm task `REQUEST_TO_SUPPORT` và bỏ task `deleted`; thêm `typeApproveReview` (NoSend / AwaitApproval nếu còn task soát xét `DRAFT` / Approved) và `config` của bước | [V4] | v35 chỉ có `typeApproveReview` ở nhánh `ENABLE_EASY_LOAD_TODO=false` trong service; v4 chuyển vào DAL |
| Chế độ `ENABLE_EASY_LOAD_TODO` | Nhánh "easy" ở service tự query request + task | Nhánh easy giữ nguyên nhưng KHÔNG còn nạp `currentStep` ở cuối (bản v35 có đoạn `if (enableCurrentStep ...)` ở cuối getTodo/getAllTaskActive, v4 bỏ khỏi getTodo easy) | [V4] | Nếu Doji bật `ENABLE_EASY_LOAD_TODO` + `ENABLE_CURRENT_STEP_IN_LISTING` sẽ mất cột Bước hiện tại sau khi merge (cần xác nhận cấu hình Doji) |

#### 3. "Đã uỷ quyền" (TodoType.Delegation)

`buildDelegationQuery` giống từng dòng ở cả hai bản. Logic: lấy uỷ quyền còn hiệu lực mà MÌNH là `originalApprover`; thấy task của chính mình đang chờ (`IN_PROGRESS` + `DRAFT`) hoặc đã xử lý xong (`COMPLETED`, outcome APPROVED / DECISION_KEPT / REJECTED / RETURNED, phiếu không còn `WaitingForApproval`/`RequestToUpdate`) có `approver` là mình (kèm giới hạn loại phiếu/quy trình của uỷ quyền), cộng thêm nhánh: task `COMPLETED` có `approver in samePerms` mà `completedBy` KHÔNG thuộc samePerms (tức người được uỷ quyền đã duyệt thay). Nhãn: giống nhau. Hệ quả: không ảnh hưởng.

Phần kiểm tra "mình có được uỷ quyền để xử lý task này không" (`checkIsDelegated`): giống nhau về logic, v4 đổi `paginate` thành `count`, thu hẹp trường nạp. `getValidSettings` (lọc setting uỷ quyền hợp lệ theo loại phiếu và quy trình): v35 `return checkForType || checkForSetting;`, v4 `return checkForType && checkForSetting;` **[V4]**. Nghĩa là v35 chỉ cần khớp MỘT trong loại phiếu hoặc quy trình là coi uỷ quyền hợp lệ; v4 đòi khớp CẢ HAI (nếu setting có khai báo cả hai). Đây là thay đổi hành vi thật, ảnh hưởng `getDelegatorsOf` / `getDelegatedOf`. Doji không sửa. `addAndUpdateDelegation` v4 gửi mail không chờ (`await` bị bỏ) và break quyền SharePoint theo site (gom batch) thay vì từng phiếu; v35 xử lý lần lượt từng phiếu. [V4]

#### 4. "Đang theo dõi" (TodoType.Following)

`buildFollowingQuery` giống nhau từng dòng.

| Nhánh | v35 và v4 (giống nhau) | Nhãn | Hệ quả khi merge |
|---|---|---|---|
| Phiếu người khác đang xử lý, mình là người xem | Task `IN_PROGRESS` của phiếu `WaitingForApproval`, `approver NOT in samePerms`, `request.viewers` chứa mình (cá nhân hoặc nhóm), và `allApproverInCurrStep` KHÔNG chứa mình (nếu mình cùng là người duyệt ở bước hiện tại thì không hiện ở "Đang theo dõi") | giống nhau | Không ảnh hưởng ở tầng query |
| Việc mình đã duyệt nhưng phiếu vẫn chờ | Task `COMPLETED`, phiếu `WaitingForApproval`, `approver in samePerms`, `request.viewers` chứa mình | giống nhau | Không ảnh hưởng |
| Phiếu yêu cầu bổ sung | Phiếu `RequestToUpdate` mà `approver in samePerms` | giống nhau | Không ảnh hưởng |

Lưu ý [?]: vì `$match` đầu tiên (mục 2) chỉ cho qua task có `approver`/`checker` thuộc samePerms hoặc phiếu thuộc danh sách liên quan, nhánh đầu ("phiếu người khác đang xử lý") theo đọc code không lọt qua khi không bật `ENABLE_EASY_LOAD_TODO`. Hai bản như nhau, chưa chạy thật nên chưa chắc.

#### 5. "Sắp đến lượt" (TodoType.Upcoming)

| Điều kiện | v35 | v4 | Nhãn | Hệ quả khi merge |
|---|---|---|---|---|
| Nguồn dữ liệu | Truy vấn `workflow-tasks`, điều kiện trên `request.status` và `request.upcomingApprovers` | Truy vấn trực tiếp `requests` (`getUpComingTodo`, `buildQueryUpComingRequest`); trường không còn tiền tố `request.` (`status`, `upcomingApprovers`, `requestType`) | [V4] | Hai tầng này không dùng chung được; API trả hình dạng khác (v4 trả request phẳng, có nhánh `homeOnly` vẫn đọc từ collection task) |
| Điều kiện quyền | Phiếu `WaitingForApproval`/`RequestToUpdate` và `upcomingApprovers` chứa mình (cá nhân hoặc nhóm); với uỷ quyền thì thêm các điều kiện `approver = originalApprover` (+ loại phiếu, quy trình) | Cùng điều kiện nhưng áp trên request; nhánh uỷ quyền vẫn tạo `{approver: originalApprover}` | [V4] | [?] Collection `requests` không có trường `approver`, nên nhánh uỷ quyền của Upcoming ở v4 có vẻ không khớp phiếu nào. Chưa chắc; cần test với người được uỷ quyền |
| Trùng phiếu | Không gộp (v35 chỉ `uniqBy` bằng JS) | Mỗi request đúng một dòng (do truy vấn gốc là request) | [V4] | Số đếm v4 là số phiếu |
| Danh sách phiếu đưa vào `$match` đầu | gồm `upcomingApprovers` | gồm `upcomingApprovers` (khi Upcoming hoặc All) | giống nhau | Không ảnh hưởng |

#### 6. "Đã giao" (TodoType.Assigned) và "Tất cả" (TodoType.All)

`buildQueryAssigned` và `buildQueryAll` giống nhau từng dòng.

- Đã giao: task có `approver in samePerms` và có `checker` (mình giao cho người kiểm tra), hoặc `checker in samePerms`, `IN_PROGRESS`, `DRAFT`, trong cả hai trường hợp phiếu phải `WaitingForApproval`/`RequestToUpdate`.
- Tất cả: mọi task mà mình là `approver` (kể cả uỷ quyền, theo loại phiếu/quy trình), nhánh "Đang theo dõi" (viewers, loại trừ `allApproverInCurrStep`), phiếu `RequestToUpdate` của mình, và task mình là `checker`.
- Nhãn: giống nhau. Hệ quả: không ảnh hưởng.

#### 7. "Đã xử lý" (getAllTaskActive, màn Ipad/RFA_FOR_APPROVAL_ACTIVE)

| Điều kiện | v35 | v4 | Nhãn | Hệ quả khi merge |
|---|---|---|---|---|
| Ai thấy gì | `deleted != true` và `outcome in [APPROVED, REJECTED, RETURNED, DECISION_KEPT]` với `approver in (principal của mình + nhóm)`; hoặc (khi không có `queryByPermissions`) tương tự cho `checker`; hoặc task `REQUEST_TO_UPDATE` + `outcome DRAFT` do CHÍNH MÌNH tạo (`createdBy = mình`) | Y hệt về điều kiện | giống nhau | Không ảnh hưởng |
| Vị trí điều kiện | Toàn bộ nằm trong `$match` SAU `$lookup` request | Tách `queryFirst` (điều kiện quyền) đặt TRƯỚC `$lookup`, và `query` còn `{'request._id': {$exists:true}}` | [V4] | Tối ưu hiệu năng, kết quả không đổi |
| `CAN_NOT_VIEW_REQUEST_AFTER_DONE_REVIEW_ENABLE` | Nếu bật: loại task có `request.supportersReviewed` chứa mình | Y hệt | giống nhau | Không ảnh hưởng |
| Đếm/phân trang | Đếm số phiếu khác nhau (`$group request._id`), có `hasNext` (lấy thêm 1 dòng ở `skip+limit`), `uniqBy` request trong kết quả | Đếm số task (`$facet`/`$count`), không `hasNext`, không `uniqBy` | [V4] | Người từng duyệt nhiều lần (nhiều vòng) cùng một phiếu có thể xuất hiện nhiều dòng ở v4. Frontend v35 không dùng `hasNext` ngoài phân trang cũ: [?] chưa rà các màn Ipad |
| Từ khoá | `request.code`, `request.title`, `request.contentSearch` (không escape) | Như trên nhưng escape regex, thêm tìm theo tên file chính khi bật `RFA_SEARCH_NAME_FILE_MAIN_ATT` | [V4] | Như mục 1 |
| Bước hiện tại (service) | Nạp task theo `request` và `uuid` của task | Nạp theo `request` (bỏ điều kiện `uuid`), thêm `buttonLabelSetting` của bước (nhãn nút tuỳ biến: "Đã phê duyệt", "Đã trả lại" theo cấu hình) | [V4] | Frontend v4 hiển thị nhãn theo `currentStep.buttonLabelSetting` (đã thấy trong `01.RFATodoList.tsx`) |
| Xuất Excel | Export trong process, từng lô 100 | Có thêm đường `generateFileExcel` gọi dịch vụ ngoài (`EXPORT_PDF_URL_NODE`, đổi `createPDF` thành `exportExcel`) và `exportDataId` (ghi `query` vào bảng export-data, trả về rỗng) | [V4] | Cần dịch vụ export node và entity `ExportData` |

#### 8. Quyền xem / sửa / bình luận phiếu (request.service `checkPermissionView` và request-permission.service)

Lưu ý: `request-permission.service.ts` KHÔNG quyết định "ai được xem phiếu" trong ứng dụng; nó đồng bộ quyền thư mục SharePoint (`mainDocuments`, `attachments`, eform, `_WorkflowTask`, và `comments` ở v4). Quyền xem phiếu trong app nằm ở `RequestService.checkPermissionView`.

| Điều kiện | v35 | v4 | Nhãn | Hệ quả khi merge |
|---|---|---|---|---|
| Xem phiếu (c1..c14) | c1 người tạo/người yêu cầu; c2 mình nằm trong `viewers`/`referrers`/`transferees` (referrers và transferees bị bỏ qua nếu phiếu `Draft`); c3 nhóm của mình nằm trong các danh sách đó; c4 được uỷ quyền (`getAllDelegatedOfRequest`); c5 quản trị hệ thống; c6 quản trị PnL; c7 cùng PnL và có `RFAViewAllItemInMyPNL`; c8..c11 xem theo phòng ban (`ViewAllItemsInMyDepartment`, `...AndSubDepartments`, `ViewAllItemInDepartment`, `...AndSubDepartments`); c12 `ViewAllRequest`; c13 `CanViewCarBookingReport` với nhóm Đặt xe; c14 `CanViewMeetingReport` với nhóm Phòng họp | Y hệt c1..c14, thêm **c15**: `PermissionType.AdminRFA`, hoặc là thành viên `groupAdmin` của loại phiếu, hoặc của nhóm phiếu | [V4] | Nếu merge, quản trị viên loại/nhóm phiếu ở v4 xem được mọi phiếu thuộc loại/nhóm đó; Doji hiện không có quyền này |
| Chế độ `CAN_NOT_VIEW_REQUEST_AFTER_DONE_REVIEW_ENABLE` | Nếu mình nằm trong `supportersReviewed` thì CHỈ còn được xem khi thuộc `referrers`/`transferees` (c2a, c3b) hoặc c1, c4, c5, c6; các quyền vai trò (c7..c15) không áp dụng | Y hệt (v4 thêm `c2 || c3` vào điều kiện trả về sớm: `return c2 || c3 || c1 || c2a || c3b || c4 || c5 || c6`) | [V4] | Ở v4 người soát xét vẫn xem được nếu mình thuộc `viewers` (c2/c3); ở v35 thì không. Thay đổi nhỏ nhưng khác thật |
| Không có quyền | Gửi mail `sendMailWhenNotHaveRightViewRequest()` rồi trả `false` | Y hệt | giống nhau | Không ảnh hưởng |
| Nạp dữ liệu | `findById` với populate đầy đủ | Chỉ lấy các `fields` cần thiết, populate `groupAdmin.users` | [V4] | Chỉ tối ưu |
| Controller chặn xem | `GET /workflow-task/:id` kiểm `checkPermissionViewTask`, lỗi bất kỳ thì trả `ItemNotFound` | Y hệt, thêm `$populate` và `$fields` qua query string; thêm `POST /workflow-task/findAll` kiểm quyền xem từng phiếu và nếu một phiếu bị từ chối thì trả `PermissionDenied` toàn bộ | [V4] | Endpoint mới, cần FE mới mới dùng |
| Quyền thư mục SharePoint khi phiếu "break" | Editor: Edit+Read trên `mainDocuments`, `attachments`, `_WorkflowTask`; reader: Read | Thêm thư mục `comments`: editor và reader chỉ có quyền `NEXTG_ADD_ONLY` (chỉ thêm, không sửa/xoá); admin gồm `groupAdmin` của loại phiếu, của nhóm phiếu và nhóm `sysadmins` luôn được Edit+Read; `getUserSPIds` lấy ít trường hơn | [V4] | Phải tạo `PermissionLevelConstants.NEXTG_ADD_ONLY` trên SharePoint nếu merge; thư mục `comments` đã được v35 tạo sẵn (`ensureRFAFolder`) nhưng v35 không gán quyền riêng |
| Thư mục chữ ký (`pdfFiles`) | không có | Action `'sign'` gán quyền vào `pdfFiles`; `removeFolder` giờ xoá theo `resultFolderPathAction` (v35 xoá theo `resultFolderPath` gốc) | [V4] | v4 sửa lỗi phạm vi xoá quyền ở nhánh remove |
| Sửa file khi đang chạy (`breakAttachmentEformFolder`) | Chỉ người duyệt task `IN_PROGRESS` (hoặc được uỷ quyền `checkIsDelegated`) thấy form có `canEditAt` trùng `uuid` bước hoặc `RfaOtherStep.OtherSteps` mới được sửa file đính kèm; sau khi huỷ thì `RfaOtherStep.InCancelled` | Y hệt, dùng `findAll` thay `paginate` | giống nhau | Không ảnh hưởng |
| Quyền "break permission" từ giao diện | không có hàm | `handleCheckCanBreakPermission(id)`: cho phép nếu mình là `viewer` của phiếu (principal cá nhân/nhóm) hoặc là người được uỷ quyền (uỷ quyền hợp lệ theo ngày, loại phiếu, quy trình cuối) của một viewer | [V4] | Chức năng mới |

Về "bình luận": phiếu ở v35 chưa có quyền SharePoint riêng cho `comments`; ở v4 người sửa/đọc chỉ được thêm file bình luận (ADD_ONLY). Quyền bình luận trong app (không phải file) nằm ở service `comment` và workflow-permission, ngoài phạm vi file này (chưa đọc).

#### 9. Luồng quy tắc và uỷ quyền khác (`workflow-rule`, `workflow-delegation-setting`)

| Hàm | v35 | v4 | Nhãn | Hệ quả khi merge |
|---|---|---|---|---|
| `WorkflowRuleService.applyRule` | Trả `ApplyRuleV2Result`; `getMatchedRules(payload, isCheckPnl)`; khi `isCheckPnl` và user có PnL thì lấy các `requestType` của PnL rồi rule theo các loại đó | Thêm tham số `idWfSetting` (lọc `rule.defaultSettings.id === idWfSetting`); khi `isCheckPnl` chỉ lấy rule của `payload.request.requestType` (nếu không có requestType thì danh sách rule rỗng) | [V4] | Kết quả chọn quy trình có thể khác khi có nhiều loại phiếu trong cùng PnL |
| Đánh giá điều kiện rule | `expr-eval Parser` + lodash; lỗi biểu thức thì ném lỗi | `buildExpressionParser()`; lỗi biểu thức bất kỳ (kể cả khi đọc thuộc tính của `undefined`) thì coi như KHÔNG thoả (`result=false`) | [V4] | v35 có thể lỗi 500 khi điều kiện hỏng, v4 bỏ qua rule đó |
| Danh sách cấu hình rule (`getData`) | Lọc `requestTypes` và `organizagion`, sort theo `name` với collation vi | Lọc `requestType`, bỏ lọc `organizagion`, từ khoá không dấu (`buildAccentInsensitiveRegex`), sort qua `convertSort`, lookup `modifiedBy` | [V4] | Tên tham số lọc đổi, frontend phải khớp |

### Doji đã sửa gì ở nhóm này

Backend (từ 2024-10-08, các commit chạm vào phạm vi):

- `8d38c20284` (2025-03-15, Ticket 90736, DOJI Office thêm tính năng recall phê duyệt): thêm `WorkflowRecallService`, endpoint `POST /recall-workflow`; sửa 1 dòng ở `workflow-task.service.ts` mở rộng kiểu của `updateOne` để nhận `deleted?: boolean`. Cách hoạt động liên quan đến danh sách: người vừa duyệt rút lại thì task của họ về `IN_PROGRESS`/`DRAFT` (lại hiện ở "Cần xử lý"), task các bước sau (`stepDeactive`) bị `DELETED`/`REMOVED`/`deleted=true` nên biến mất khỏi mọi danh sách; phiếu quay về `WaitingForApproval`, `customStatus` lấy từ `stepJumpSetting.status_approved` của bước trước; `upcomingApprovers` gán lại theo các bước bị huỷ. Chỉ người là approver (hoặc checker, hoặc nhóm) của task mới được recall (`wfService.checkApprover`).
- `43c781b0f0` và `3b6facc8f3` (Bug 96943 và 96942, 2025-08-07): sửa recall và "thiết lập chuyển bước" (file `workflow-recall.service.ts`, `workflow-approve.service.ts`, `workflow-return.service.ts`, không thuộc phạm vi danh sách).
- `3562825944` (Bug 97311, 2025-08-14): recall ghi `revokeNote: comment` thay cho xoá `approverNote`; ảnh hưởng tab tổng quan, không ảnh hưởng truy vấn danh sách.
- `e737236c43`, `1256282e05`, `c99d175a36`, `e47518e60a`, `569fc834cb`, `647bf1c696`, `2190d858b2` (tạo phiếu từ phiếu đã duyệt, liên kết phiếu, job nhắc việc không gửi mail thứ 7/CN): nằm ở `request.service.ts`, `related-item`, job; KHÔNG chạm `checkPermissionView`, không chạm DAL danh sách. [?] chưa đọc từng dòng các commit này ngoài danh sách file.
- `098050283b` và `c4ed6fc208` (2026-11-18, Task 118030, gom các API xử lý quy trình về 1 API): chạm `libs/rfa/src/services/request` và workflow-actions; không chạm `workflow-task.*` (đã kiểm tra bằng `git log -- libs/rfa/src/services/workflow-task`).

Frontend (từ 2024-10-08):

- Không có commit nào của Doji sửa logic `pages/02.todo`, `workflow-task-service.ts`, `compilation-todo-view`, màn đặt xe `BookingTodo`. Chỉ có `6636d87809` (2025-05-19) thêm `'item1'` vào populate khi mở phiếu từ danh sách.
- Các commit `5cb6bdc999`, `cca9742e52`, `1da2aea581`, `7a594df87c`, `d9af59f99c`, `892a446c50` (recall, 2025): chỉ ở trang chi tiết (`RFARecallModal`, `ActionBar`) gọi `recall-workflow`, không đụng danh sách.
- Hai file `01.RFATodoListOldVer.tsx` và `02.RFATodoFilterFormOldVer.tsx` còn ở v35 nhưng bị xoá ở v4 (route chính `RFA.tsx` import `01.RFATodoList`, chưa thấy nơi import bản OldVer). [?] chưa kiểm tra có nơi nào còn dùng.

Khác biệt frontend (toàn bộ [V4], Doji không có tương ứng):

- Cách gọi API: v4 truyền thêm tham số `path` (= `location.pathname`) cho `getAllTaskTodo`, `getAllTaskActive` (và các hàm cùng loại) để backend lấy cấu hình cột (`listing-config`) và chỉ trả trường cần. v35 không gửi `path`.
- v4 thêm `exportExcelTodo(..., generateFileExcel, pathName)` và nút `06.ExportExcelButton.tsx` (xuất Excel phía dịch vụ ngoài); thêm `handleCheckNextStepNeedRepickApprover`, `getVotingBoardMember` (hội đồng biểu quyết), `getSignerCurrentActiveTask` dùng `findAll` thay `paginate`.
- v4 map lọc `requestedDepartment` thành `code` trước khi gửi (`filterValue.requestedDepartment?.map(e => e.code)`); v35 gửi nguyên.
- Hiển thị: v4 thêm in đậm dòng chưa xem (`showViewed` + `request.usersViewed`), biểu tượng Hỏa tốc/Gấp cạnh số thứ tự (`URGENCY.EXPRESS`/`URGENT`), cột `supportStatus` ("Chờ soát xét"/"Đã soát xét"), cột `requestStatus`, nhãn nút tuỳ biến theo `currentStep.buttonLabelSetting` ở cột "Lựa chọn của bạn", đặt `currentPage` sau khi tải, tải lại im lặng (`silentReload`), tiêu đề tab theo `config.listName`; mở phiếu bằng `getSelectFieldById` với ít trường thay vì populate đầy đủ.
- Phần còn lại của `03.RFATodoApproveModal.tsx` và `05.RFATodoActiveList.tsx` khác chủ yếu do định dạng (dấu nháy kép/đơn) và đổi đường dẫn import `01.rfa-detail-new` sang `01.rfa-detail`; chưa phát hiện đổi logic nghiệp vụ ngoài `getAllTaskActive(filterValue, pageSize, offset)` vẫn không gửi `path` ở màn `05.RFATodoActiveList`.

### Chưa chắc / chưa đọc

- Chưa chạy thực tế: nhận định "nhánh Đang theo dõi phiếu người khác đang xử lý có thể không lọt qua `$match` đầu" (cả hai bản) và "phiếu Returned không lọt `$match` đầu ở v35 vì so sai loại id principal/user" chỉ dựa trên đọc code; cần test trên dữ liệu thật.
- Nhánh uỷ quyền của "Sắp đến lượt" ở v4 (`{approver: originalApprover}` áp trên collection `requests`) có vẻ không khớp vì request không có trường `approver`; cần test.
- Chưa tìm thấy chỗ khử trùng phiếu ở v4 cho "Cần xử lý"/"Đã xử lý" sau khi bỏ `uniqBy`/`$group`. Có thể đã chấp nhận hoặc phụ thuộc dữ liệu không bao giờ có 2 task cùng khớp; cần xác nhận với dữ liệu Doji.
- Chưa đọc: quyền bình luận trong app (service `comment`, `eform-comment`), `workflow-permission` (cấu hình nút theo bước), `compilation-todo-view`, `count-sidebar` (badge menu), các màn Ipad `TableRequest*`, `RFATodoListTPBank`, `BookingTodo`, `RFACompilationTodo`.
- Chưa rà từng dòng các commit Doji về tạo phiếu từ phiếu đã duyệt và liên kết phiếu (`request.service.ts`) xem có thêm điều kiện hiển thị nút/quyền; chỉ xác nhận chúng không đổi `checkPermissionView` và DAL danh sách.
- Chưa so sánh controller `getTodo`, `countTodo` ở mức nội dung (diff controller chỉ cho thấy: `findAll`, `getById` có `$populate`/`$fields`, `export-excel-todo` có `generateFileExcel`, hai endpoint repick/voting mới, validation `limit` không trần).
- Chưa kiểm `ServiceBase.paginate` mặc định giới hạn bao nhiêu dòng: nếu có giới hạn, danh sách phiếu liên quan của v35 trong `getParamMatchFirst` có thể bị cắt; v4 giảm rủi ro bằng cách lọc `Returned` và chỉ lấy `id`.


---

## request.service.ts

Phạm vi: `libs/rfa/src/services/request/request.service.ts` (v35 = 5440 dòng, 65 method; v4 = 8776 dòng, 114 method) và các service con cùng thư mục (trừ request.dal.ts, request-permission, request-meeting, request-car).

Phương pháp: tách từng method của hai file ra rồi diff từng cặp (`git diff --no-index -w --ignore-blank-lines`). Cách này chính xác hơn diff cả file. Diff cả file báo ~4364 dòng "chỉ ở v35", nhưng phần lớn là nhiễu do v4 chèn xen kẽ nhiều method làm lệch hunk, và do đổi import (`@ngo-backend/core` thành `@ngo/backend` + `@ngo/backend-entity`). Sau khi diff theo method, lượng logic thật sự chỉ có ở v35 rất nhỏ (liệt kê bên dưới). Nhãn: **[DOJI]** = có ở v35 và v4 không có hoặc khác, **[V4]** = v4 có thêm, **[?]** = chưa chắc.

### Tóm tắt

- **[V4]** v4 thêm 50 method mới (v35 chỉ có đúng 1 method mà v4 không có tên: `updateReferrersAndNotify`). Nhóm lớn nhất: tạo phiếu liên thông site khác (`createRFAFromRFAOtherSite`, `syncFileFromOtherSite`), nút chức năng theo policy phía server (`getButtonDetail`), chi tiết workflow cho web/mobile (`getWorkflowDetail`, `getWorkflowDetailAllRounds`), bàn giao (`changeRequesterHandover`, `addHandoverActivityLog`), chia sẻ lan sang phiếu liên quan (`shareToRelatedItems`, `addReferrers`), vị trí ký PDF (`updatePositionSign`), xuất đơn đặt VPP/bàn giao, đồng bộ websocket, đếm phiếu mượn tài liệu cho dashboard.
- **[DOJI]** Chuỗi liên kết phiếu `idsRelatedItems`. Khi tạo phiếu từ phiếu đã duyệt, Doji lưu danh sách toàn bộ phiếu tổ tiên vào field `idsRelatedItems` của phiếu mới (entity `RequestEntity`) và tạo `RelatedItem` cho cả chuỗi. v4 không có field này và chỉ link 1-1 với phiếu nguồn. Đây là thứ dễ mất nhất khi merge (commit c99d175a36, e47518e60a, 1256282e05).
- **[DOJI]** `updateReferrersAndNotify` (Task 118030, 2026-11-18) gom "cập nhật người nhận thông tin + gửi mail" vào service. v4 không có hàm này. Đường workflow-action của v4 chỉ gọi `updateReferrers` mà không gửi mail share.
- **[DOJI]** `clone` đọc 3 cờ app setting (`ENABLE_ONLY_CLONE_MAINCONTENT_RFA`, `DISABLE_CLONE_WF_RFA`, `ENABLE_CLONE_RFA_WITH_FILE`) và 2 cờ trên request type (`enableCloneOnlyMainContent`, `disableCloneWorkflow`). v4 bỏ hết, thay bằng `options {newTitle, cloneFiles, cloneWorkflow}` do FE gửi. Hai bên khác hẳn nhau về hành vi mặc định.
- **[DOJI]** Mã phiếu (`generateCode`): `[REGION]` lấy `regionCode` (v4 đổi sang `otherCode`), và truy vấn số thứ tự lớn nhất không lọc `deleted` (v4 lọc bỏ phiếu đã xoá, nên số của phiếu xoá có thể bị cấp lại).
- **[DOJI]** `copyFileRFA` bị chặn bởi `ENABLE_CLONE_RFA_WITH_FILE` (tắt thì return luôn). v4 bỏ chặn này, luôn copy file. Hệ quả: luồng "tạo phiếu từ phiếu" của Doji với `condition.attachment` sẽ đổi hành vi nếu cờ đang tắt.
- **[V4]** Hiệu năng/an toàn: `checkPermissionView` thêm nhánh admin theo nhóm quản trị request type/category (c15), nhiều chỗ đổi `paginate` thành `findAll` và dùng `fields` thay `populate`, thêm log thời gian trong `createRFA`, `deletedRequest` nuốt lỗi, thêm cờ `DISABLE_SEND_MAIL_BY_LOGIN_NAME`, `DISABLE_REMOVE_SHARE_LOG_WHEN_REMOVE_SHARE_TO_USER`.
- **[V4]** Các service con: `exclusive-request`, `request-create-a-copy`, `request-get-set-value-property` giống nhau về logic (chỉ khác import). v4 thêm `request-integration.service.ts`, `request-sign-vnpay.service.ts`, thư mục `01.button` (28 policy nút), `constants`, `export-pdf/export-setting`.

### Logic chỉ có ở v35 (có thể mất khi merge)

Mỗi cụm dưới đây là chỗ v35 có mà v4 không có hoặc đã đổi. Không tính các dòng chỉ khác kiểu trả về (`: Promise<void>`) hay import, vì đó là refactor kiểu, không đổi logic.

**1. `updateReferrersAndNotify` [DOJI] (v35 dòng 2015, commit 098050283b, 2026-11-18)**

Hàm này không có tên trong v4. Hành vi:

```ts
const newRfa = await this.updateReferrers(data.requestId, data.newReferrers, data.action, data.sendTo, data.note, data.sendCc);
const task = data.taskId ? await this.taskService.findById(data.taskId) : undefined;
let attachments = task?.attachments;
if (task?.status === TaskStatus.PENDING) { ...lấy file của task con mới nhất (requestTaskAttachments)... }
if (data.sendTo && data.isSendEmailNotification && newRfa.status !== RfaStatus.Draft) {
  await this.emailService.sendMailUpdateReferrers(newRfa, data.action, sendToUsers, data.note, undefined, data.customEmailCode, sendToCc, attachments);
}
```

- Điều kiện gửi mail: có `sendTo`, cờ `isSendEmailNotification` bật, và phiếu không ở trạng thái Draft.
- File đính kèm mail: nếu task đang PENDING, lấy file của nhóm task con có `startDate` mới nhất, nếu không thì dùng `task.attachments`.
- Doji kéo logic này từ controller `/requests/update-referrers` vào service để workflow-actions (approve, reject, return, keep-decision, request-to-change...) dùng chung. File PLAN-118030 ghi rõ lý do: bản v35-1.1.16 gọi thẳng `updateReferrers` nên mất mail `SHARE_REQUEST_WORKFLOW_ACTION`.
- v4: controller `/update-referrers` vẫn tự gửi mail (với chữ ký object `sendMailUpdateReferrers({request, action, sendTo, ...})`). `workflow-approve.service.ts` (v4 dòng ~1144) chỉ gọi `this.requestService.updateReferrers(...)` mà không gửi mail share. Đây là lỗi mà Doji đã vá. **[?]** chưa kiểm tra hết các service workflow khác của v4 (reject, return, keep-decision) xem có chỗ nào gửi mail share riêng không.
- Lưu ý khi merge: chữ ký `emailService.sendMailUpdateReferrers` khác nhau (v35 tham số vị trí, v4 một object). Hàm này không thể copy nguyên sang v4.

**2. Chuỗi liên kết phiếu `idsRelatedItems` trong `createdNewRequestFromRequest` [DOJI] (c99d175a36, e47518e60a, 1256282e05, ngày 2025-05-21)**

v35:

```ts
let idsRelatedItems: string[] = [];
if (condition?.relatedItem) {
  idsRelatedItems = compact((itemCurrentRFA.idsRelatedItems || [])?.concat([itemCurrentRFA?.id]));
}
const newRequest = { ..., idsRelatedItems, ... }   // lưu vào phiếu mới
...
if (condition?.relatedItem) {
  const relatedIts = idsRelatedItems.map((e) => ({ sourceId: rsRequest.id, itemId: e,
      itemType: RelatedItemSettingType.RFA, sourceType: RelatedItemSettingType.RFA, autoCreate: true }));
  const res = chain(relatedIts).filter(i => i.itemId !== i.sourceId).uniqBy(i => `${i.itemId}-${i.sourceId}`).value();
  await Promise.all(res.map((e) => this.relatedItemService.addOne(e)));
}
```

- Giải thích: phiếu A tạo phiếu B, B tạo phiếu C. Khi tạo C, `idsRelatedItems` của C = `[A, B]` (lấy `idsRelatedItems` của B cộng id của B). Rồi tạo `RelatedItem` cho C với từng phiếu trong chuỗi. Kết quả C liên kết với cả A và B.
- Lịch sử trong 3 commit: c99d175a36 thêm field entity `idsRelatedItems` và logic chuỗi (lúc đầu cộng thêm link tới `rfa.id`). e47518e60a bỏ link thừa `newItem`. 1256282e05 sửa để chỉ gom chuỗi khi `condition.relatedItem` bật (trước đó luôn gom, kể cả cấu hình không cần liên kết).
- v4 không có field `idsRelatedItems` ở bất cứ đâu trong `libs` (đã grep). v4 làm khác:

```ts
if (condition?.relatedItem && !condition?.urlCreateAPI) {
  const newItem = { sourceId: rsRequest.id, itemId: rfa.id, itemType: RFA, sourceType: RFA, autoCreate: true };
  const relatedIts: RelatedItemEntity[] = [newItem as unknown as RelatedItemEntity];
  ...
}
```

  Chỉ tạo một liên kết 1-1 từ phiếu mới về phiếu nguồn. Đây chính là phiên bản Doji đã thay trong c99d175a36 (dòng `const relatedIts: RelatedItemEntity[] = [newItem ...]` bị xoá).
- Hệ quả: nếu lấy v4 làm gốc mà không port lại, Doji mất liên kết bắc cầu (C không còn thấy A) và field `idsRelatedItems` trên entity thành thừa. Dữ liệu cũ của Doji có field này trong Mongo vẫn còn nhưng không còn code đọc.
- Cũng liên quan entity `request.entity.ts` (`@Property({ type: types.array, nullable: true }) idsRelatedItems`), nằm ngoài phạm vi file này nhưng cần mang theo.

**3. Cờ clone trong `clone` [DOJI]**

v35 đọc:

```ts
const [defaultCode, enableOnlyCloneMainContent, disableCloneWorkflow, enableCloneFile] = await Promise.all([
  getValueByKey(DEFAULT_CODE),
  getValueByKeyAsBoolean(ENABLE_ONLY_CLONE_MAINCONTENT_RFA),
  getValueByKeyAsBoolean(DISABLE_CLONE_WF_RFA),
  getValueByKeyAsBoolean(ENABLE_CLONE_RFA_WITH_FILE),
]);
```

Quy tắc áp dụng (v35), ưu tiên cấu hình trên request type hơn app setting:

- `requestType.enableCloneOnlyMainContent !== undefined`: nếu true thì xoá `attachmentsWithPermissions`, `mainDocumentHistory`, `attachments`, `mainDocuments` khỏi `dataEform` của mọi eform (nghĩa là bản sao không mang file nào). Nếu false thì giữ nguyên.
- Nếu request type không đặt (undefined) thì dùng app setting `ENABLE_ONLY_CLONE_MAINCONTENT_RFA`: nếu true thì chỉ xoá `attachmentsWithPermissions`. Sau đó nếu `ENABLE_CLONE_RFA_WITH_FILE` tắt thì xoá tiếp `mainDocumentHistory`, `attachments`, `mainDocuments`.
- `requestType.disableCloneWorkflow !== undefined`: nếu true thì `temp.workflow = null`. Nếu không đặt thì dùng `DISABLE_CLONE_WF_RFA`.
- Cuối hàm `copyFileRFA(rfa, newRFA, eformsResult)` luôn được gọi, nhưng bên trong `copyFileRFA` v35 có chặn `if (!enableCloneFile) return true` (xem cụm 4). Vậy với v35, file chỉ thực sự được copy khi `ENABLE_CLONE_RFA_WITH_FILE` bật.
- Tiêu đề bản sao cố định `Copy of ${rfa.title}`. Controller v35 `/clone-request` chỉ nhận `{requestId}`, gọi `clone(data.requestId)`.
- Quyền clone: chỉ `checkPermissionClone(rfa, currentUser)` (v4 thêm quyền admin, xem bảng).

v4 thay hoàn toàn bằng options từ FE (`CloneModal.tsx`): `clone(itemId, { newTitle, cloneFiles, cloneWorkflow })`, và không còn đọc 3 cờ app setting hay 2 cờ request type trong BE (đã grep toàn `libs`, `apps` của backend-rfa v4: 3 hằng `APPSETTINGS_CODE` chỉ còn khai báo trong `consts/index.ts`, request type chỉ còn trong entity/validation). Phía FE v4 dùng cờ request type để đặt giá trị mặc định cho checkbox:

```ts
checkedCloneFiles: !!requestType.enableCloneOnlyMainContent,
checkedCloneWorkflow: !requestType.disableCloneWorkflow,
```

- **[?]** Ý nghĩa `enableCloneOnlyMainContent` bị đảo giữa hai bản: v35 true = KHÔNG mang file, v4 FE true = tick "clone file". Chưa chắc có phải chủ ý hay lỗi của v4. Cần xác nhận với người làm v4 trước khi gộp, vì Doji đang dùng cấu hình theo nghĩa v35.
- Hệ quả khi merge: nếu Doji nhận `clone` của v4 mà FE Doji vẫn gọi `clone-request` chỉ với `requestId`, thì `options` là undefined và `options.newTitle` ném TypeError (lỗi bị bọc thành C500). Cần sửa đồng bộ FE, hoặc giữ chữ ký tương thích (options tuỳ chọn, mặc định đọc các cờ cũ).

**4. `copyFileRFA` gắn với `ENABLE_CLONE_RFA_WITH_FILE` [DOJI]**

```ts
const [eforms, currentUser, newEforms, enableCloneFile, enableMainDocByRound] = await Promise.all([...]);
if (!enableCloneFile) { return true; }
```

- v35: bất kỳ chỗ nào gọi `copyFileRFA` (clone, và `createdNewRequestFromRequest` khi `condition.attachment`) đều bị vô hiệu nếu cờ tắt.
- v4: bỏ cờ, luôn copy. Thêm tham số `eformsOrigin, documentType, mergeData, fromUrlSetting`, lọc bỏ file `autoCreated` (`.filter((f) => !f.autoCreated)`), gắn `documentType` vào file, hỗ trợ ghép (`mergeData`) thay vì ghi đè.
- Hệ quả cho Doji: sau merge, nút tạo phiếu từ phiếu đã duyệt (Ticket 92281) sẽ copy file đính kèm kể cả khi trước đây cờ tắt thì không copy. **[?]** chưa biết cấu hình thực tế trên môi trường Doji (cờ bật hay tắt).

**5. `evaluateCondition`: bỏ unwrap Collection [DOJI]**

v35 sau khi tính `value1`, `value2`:

```ts
value1 = value1 instanceof Collection ? value1.getItems() : value1;
value2 = value2 instanceof Collection ? value2.getItems() : value2;
```

v4 xoá hai dòng này, bù lại ở `resolveValue` khi `isArray` bật (tự tìm `getItems`/`toArray`) và thêm toán tử `'some'` (giao hai mảng khác rỗng). Hệ quả: cấu hình điều kiện của Doji (`CONFIG_CREATE_RFA_FROM_RFA`, `CONFIG_DELETED_REQUEST`) trỏ tới field là Collection MikroORM (ví dụ `referrers`, `viewers`) mà không đặt `isArray` thì ở v4 `includes` sẽ so với đối tượng Collection chứ không phải mảng, kết quả có thể sai. **[?]** chưa kiểm chứng với dữ liệu config thực của Doji.

**6. `generateCode` (đánh số/mã phiếu) [DOJI]**

- `[REGION]`: v35 `const region = rfa.requestedDepartment?.regionCode || ''`; v4 đổi thành `rfa.requestedDepartment?.otherCode || ''`. Mã sinh ra với template có `[REGION]` sẽ khác (v4 ra mã phòng ban thay vì mã vùng). Rủi ro cao nếu Doji dùng key này trong template mã.
- Truy vấn tìm số lớn nhất: v35 không lọc `deleted`. Phiếu đã xoá mềm vẫn được tính, nên số không bị cấp lại. v4 thêm `deleted: { $ne: true }` ở mọi nhánh, nghĩa là xoá phiếu có số lớn nhất rồi tạo phiếu mới sẽ cấp lại đúng số đó. **[?]** Chưa rõ v4 có chủ ý cho phép tái sử dụng số hay không. Nếu Doji yêu cầu mã không trùng với phiếu đã xoá thì đây là regression.
- Sắp xếp: v35 một nhánh sắp theo `counter`; v4 sắp theo `counterCode` ở nhánh template config. Đây là hai field khác nhau (`counter` là số tự tăng toàn hệ thống, `counterCode` là số theo quy tắc mã).

**7. `checkPermissionView` [DOJI/V4]**

v35-only: logic `return false || c1 || c2a || c3b || c4 || c5 || c6` khi bật `CAN_NOT_VIEW_REQUEST_AFTER_DONE_REVIEW_ENABLE` (người hỗ trợ đã review): kết quả chỉ là người trình/tạo, người được chia sẻ, nhóm, uỷ quyền, admin, admin PnL. v4 đổi thành `return c2 || c3 || c1 || c2a || c3b || c4 || c5 || c6`, tức thêm `c2` và `c3` (viewer trực tiếp và viewer qua nhóm). Với người hỗ trợ đã review mà cũng nằm trong `viewers`, v4 cho xem còn v35 thì chặn. Đây là khác biệt ngữ nghĩa quyền, cần xác nhận (cờ này mục đích là chặn người đã review xem lại sau khi xong).

**8. Các chi tiết nhỏ chỉ có ở v35**

- `deletedRequest`: v35 để lỗi của `handleLogicFollowConfig` lan ra caller (controller bắt thành C500). v4 bọc `try { ... } catch (e) {}` nuốt lỗi, phiếu vẫn bị xoá mà không báo lỗi cấu hình.
- `createRFA`: v35 `_.omit(rfa, ['dataGencode'])` (giữ `additional` khi thêm mới); v4 `_.omit(rfa, ['additional'])` và truyền `dataGencode` thẳng vào `addOne`. **[?]** Phía v4, các caller cần `additional` gọi với `cloneRFA = true` (có chú thích "giữ additional để sinh mã theo [additional:xxx]"). Chưa kiểm hết mọi caller của v4.
- `getWorkflowHistoryTemplate`: v35 in tiêu đề lịch sử trong thẻ `<b>`; v4 bỏ `<b>` (không còn in đậm).
- `getAllApproverOfRequest`: v35 populate requester, department, headOfDepartment, directManager; v4 chỉ lấy `fields: ['workflow']`. Hàm không dùng các field này (chỉ đọc `request.workflow`), nên không đổi kết quả.
- `createFilePDF` (xuất PDF): v35 không có các tuỳ chọn mới của v4 (`CONFIG_EXPORT_DISABLE_WATERMARK_QRCODE_BY_REQUESTTYPE`, ký số vào PDF, xử lý template `.xlsx` ẩn cột, `disableApprovedStatusTextForUnapprovedRFA`). Điểm khác hành vi cần lưu ý: v35 luôn gửi `status = 'Đã phê duyệt'` (trừ khi `disableStatus`) và `enableApprovedText` chỉ phụ thuộc cờ; v4 chỉ gửi chữ "Đã phê duyệt" khi `disableApprovedStatusTextForUnapprovedRFA && rfa.status === Approved`. **[?]** Biểu thức này có vẻ ngược tên (cờ "disable" mà lại là điều kiện để HIỆN chữ). Chưa chắc là chủ ý.
- `parseFooterTemplate`: v35 `[jobTitle_last_approver]` lấy `last(approvers)?.jobTitle` (với nhóm có thể lấy nhầm thành viên cuối); v4 lấy từ `wfFinal?.completedBy?.user?.jobTitle` (người thực sự duyệt).
- `parseDataEform`: v35 không có đoạn thu về text thuần khi HTML đơn giản, không có fallback chuyển object lạ thành chuỗi (`name/title/label/...`), và nhận diện "department" chỉ bằng `code`+`name` (v4 thêm `!has(item,'createdBy')` để không nhầm entity khác).
- `updateTransferees` / `updateReferrers`: xem bảng (v35 luôn ghi log `ShareRequestInternal`, luôn xoá shareLog khi gỡ chia sẻ).

### So sánh theo nhóm hàm

| Hàm / nhóm | v35 | v4 | Nhãn | Hệ quả |
|---|---|---|---|---|
| `createRFA` (tạo phiếu) | Thêm bản ghi (`omit dataGencode`), populate lại, tạo folder SharePoint (`ensureRFAFolder`), sinh mã nếu loại phiếu không đặt `genCodeAtSteps` hoặc `autoGenCode` | Thêm: ghi activity log người trình (`createActivitylogRequester`), log thời gian từng bước kèm `fx-request-id`, `omit additional` (trừ clone) | [V4] | Thêm `console.log` hiệu năng. Khác `omit` nên cần xem lại caller |
| `updateRFA` (sửa phiếu) | `findById` populate requestType + requestedDepartment, đổi loại phiếu thì sinh lại mã | Dùng `fields` thay populate, thêm option `fields`, nếu đổi `requester` thì ghi activity log | [V4] | Nhẹ hơn; thêm log đổi người trình |
| `saveAdditionalInfo` | Gộp field theo `additionalConfig` của eform vào `additional`, lưu | Gộp theo dạng lồng (`set(nestedObject,key,value)`), đọc `TEMPLATE_CODE_BY_TYPE_CONFIG`, nếu field dùng trong mã (`[additional:xxx]`) thay đổi thì sinh lại mã, trừ khi Draft và loại phiếu chỉ cho sinh mã sau khi trình | [V4] | Mã phiếu tự đổi theo dữ liệu form. **[?]** `additionalOld` được tính nhưng `hasChanges` so với `primitiveDataEform[0]`, có thể là lỗi của v4 |
| `generateCode` (mã/đánh số) | Xem cụm 6 | Lọc `deleted`, `[REGION]` = `otherCode`, dùng `findAll` + `fields` | [DOJI] vs [V4] | Mã khác nhau giữa hai bản |
| `getAllRelatedRequest`, `getMyRequests`, `getcloneEform`, `copyNewRelatedItems`, `checkPermissionClone`, `getAllUserOfRequest`, `checkUserInRequest`, `addOne` | Giống nhau | Giống nhau (v4 thêm `countDocumentBorrowDashboard`, `buildListRequestExportConditions`) | Trùng | Không rủi ro. Cả hai có cùng điểm lạ: `getAllUserOfRequest` tính `referrerIds` từ `viewers` chứ không từ `referrers` |
| `deletedRequest` + `handleLogicFollowConfig` (xoá theo config `CONFIG_DELETED_REQUEST`) | Xoá mềm phiếu rồi cập nhật phiếu liên kết theo config. Chỉ hỗ trợ `tableName === 'request'` | Thêm lọc `triggerAtStepUuids` (chạy tại bước chỉ định), hỗ trợ bảng `eform`, `workflow`, `workflow-task`, log chi tiết, nuốt lỗi trong `deletedRequest` | [V4] | v4 là tập cha về tính năng. Mất khả năng báo lỗi cấu hình ra ngoài |
| `evaluateCondition/Config/Group` | So sánh `includes/notIncludes/ne/eq/gt/lt/exist`, unwrap Collection | Thêm toán tử `some`, tìm mảng lồng sâu (`getItems/toArray`), `evaluateConfig` nhận thêm `currentStep`, `task` | [V4] / [DOJI] (unwrap) | Xem cụm 5 |
| Tạo phiếu từ phiếu (`createdNewRequestFromRequest`) | Config `CONFIG_CREATE_RFA_FROM_RFA`: chọn `condition` theo `evaluateConfig` + trùng `title`; map `fieldClone`, `fieldCloneRequest`, `fieldValue`; tạo phiếu bằng `createRFA`; cập nhật phiếu cũ theo `fieldUpdate`, `fieldUpdateFollowNewRequest`, `fieldUpdateTypeMergeFollowNewRequest` (lưu danh sách user đã tạo); liên kết `idsRelatedItems`; clone một phần eform (`fieldCloneEform`, `func1`); clone file nếu `attachment` | Thêm: `createDMS` (tạo DMS qua `intergationService.createDMSFromRFA`), lấy loại phiếu từ API ngoài (`urlGetRequestType`), tạo phiếu qua API ngoài (`urlCreateAPI`, gửi `file`), sao chép người duyệt theo `uuid` mapping từ workflow cũ sang workflow mới (`condition.workflow`), `pickAdditionalForGenCode`, thêm 4 field typeSetting (`approversStepCanShare`, `requesterCanShare`, `referrersCanShare`, `removeAutoShareDisabled`), điều kiện nhận `currentStep`, `task` | [V4] có thêm, [DOJI] có `idsRelatedItems` | v4 là tập cha, trừ chuỗi liên kết (cụm 2). Cả hai phiên bản chưa thấy cơ chế chống tạo trùng ngoài `fieldUpdateTypeMergeFollowNewRequest` |
| Tạo phiếu liên thông site khác | Không có | `createRFAFromRFAOtherSite`: gọi API site gốc (`apiSyncFile`) lấy phiếu và eform, tạo phiếu mới với `clonedByReqId`, `siteUrl`, `drUrl`, clone file kèm `documentType 'proposedLinked'`; `syncFileFromOtherSite`: đồng bộ file ngược về site gốc; `uploadFileRFAFromBuffer` | [V4] | Tính năng mới hoàn toàn, Doji không có |
| `clone` (sao chép phiếu) | Xem cụm 3. Quyền = `checkPermissionClone` | `options {newTitle, cloneFiles, cloneWorkflow}`; quyền clone thêm admin (`AdminRFA` hoặc admin nhóm request type/category); `CLONE_REMOVE_FIELDS` (xoá field khỏi `additional` và `dataEform`); xoá `approver` ở bước `needRepickApprover`; giữ file main không `autoCreated` và reset `pos`; log clone không `await` | [DOJI] cờ / [V4] options | Xung đột chữ ký FE và BE, xem cụm 3 |
| `copyFileRFA`, `cloneFilesInEform`, `ensureRFAFolder*` | Copy main và attachments giữa hai phiếu qua SharePoint (PnP), gate bởi `ENABLE_CLONE_RFA_WITH_FILE` | Bỏ gate, thêm `mergeData`, `documentType`, `fromUrlSetting`, lọc `autoCreated`; thêm `ensureRFAFolderPdfFiles`; `deletedRequest` | [V4] / [DOJI] gate | Xem cụm 4 |
| Xoá / khôi phục phiếu | `deletedRequest` (xoá mềm + config). Không thấy hàm khôi phục trong file | Giống, thêm nuốt lỗi | Trùng | **[?]** logic xoá/khôi phục nằm ở DAL/controller (ngoài phạm vi) |
| Liên kết phiếu (related items) | `copyNewRelatedItems` (trùng), chuỗi `idsRelatedItems` | `copyNewRelatedItems` (trùng), 1 link 1-1; thêm `shareToRelatedItems`/`addReferrers` (chia sẻ người nhận thông tin sang phiếu RFA, DMS, TMS liên quan) và `decentralizaViewRelatedItem` (trùng) | [DOJI] chuỗi, [V4] chia sẻ lan | Doji mất chia sẻ lan, v4 mất chuỗi nếu không port |
| Chia sẻ (`updateReferrers`, `updateTransferees`, `shareOutside`) | `updateReferrers`: ghi log `ShareRequestInternal` mọi lần (kể cả remove); `referrers = newReferrers` không `uniq`; remove luôn xoá `shareLog`. Mail gửi ở controller hoặc `updateReferrersAndNotify` | Log tách `Share/UnshareRequestInternal`, chỉ ghi khi danh sách thật sự đổi, `uniq`, cờ `DISABLE_REMOVE_SHARE_LOG_WHEN_REMOVE_SHARE_TO_USER` giữ shareLog khi gỡ; `sendMailUpdateReferrers` nhận object | [V4] | Log chia sẻ của Doji không phân biệt gỡ/thêm; merge cần giữ chữ ký email service tương thích |
| `updateReferrersAndNotify` | Có (Task 118030) | Không có | [DOJI] | Xem cụm 1 |
| Đổi người trình (`changeRequester`, `checkePermChangeRequester`) | Cập nhật `requester`, ghi lịch sử, gửi mail cho người cũ/mới (`workEmail || loginName`), đổi approver của task ping-pong (`REQUEST_TO_UPDATE` + `DRAFT`) | Thêm cờ `DISABLE_SEND_MAIL_BY_LOGIN_NAME` (không dùng `loginName` thay email), `findOne`/`findAll` thay `paginate`; thêm `changeRequesterHandover` (đổi hàng loạt theo chunk 20, `allSettled`), `addHandoverActivityLog` | [V4] | v4 chặn gửi mail theo loginName khi cờ bật. Doji có Task 118030 đổi controller `change-requester` tự `breakPermissionAfterChangeRequester` (nằm ở controller, ngoài file này) |
| Quyền xem (`checkPermissionView`, `checkPermissionViewTask`) | 14 điều kiện c1 đến c14 | Thêm c15 (admin RFA hoặc admin nhóm request type/category), truy vấn bằng `fields` | [V4] / [DOJI] (khác ở nhánh người hỗ trợ đã review, cụm 7) | Quyền xem rộng hơn ở v4 |
| Đính kèm / file | `copyFileRFA`, `cloneFilesInEform`, `uploadFileToDR` (trùng) | Thêm `uploadFileRFAFromBuffer`, `attachChildTaskAttachments`, `mapChildTasksWithAttachments` (file của task con), `updatePositionSign`, `handleMergePosition` (vị trí ký trên PDF) | [V4] | |
| Xuất PDF / Word (`createFilePDF`, `exportEForm`, `parseDataEform`, `parseFooterTemplate`) | Xuất qua API node/.NET, watermark, footer, QR | Thêm docx, template `.xlsx` (ẩn cột), cấu hình tắt QR/watermark theo loại phiếu, ẩn field theo `visibleByExpression`, `EXPORT_EFORM_BY_FIELD`, ký số vào PDF, nhiều bảng HTML (VPP, bàn giao) | [V4] | Tập tính năng v4 rộng hơn |
| Báo cáo xuất AMVN (`exportAMVN`, `exportRfaAMVN`, `exportRfcAMVN`) | Giống | Giống (có thêm `exportRFAFromTempplateDoc` + hỗ trợ template DOCX/XLSX trong `export-pdf`) | Trùng, [V4] thêm | |
| Tích hợp ECM/DMS/hệ thống ngoài | Không thấy ECM trong file này. Doji gọi DMS/TMS qua `axios` ở chỗ khác | `request-integration.service.ts`: `createRfaIntegration` (tạo phiếu từ hệ thống ngoài, có callback webhook, `ENABLE_HTTPS_AGENT`), `callWebhooks`; `intergationService.createDMSFromRFA`; `shareToRelatedItems` gọi DMS/TMS (`URL_API_BACKEND_DMS`, `URL_API_BACKEND_AM`) | [V4] | **[?]** chưa đọc sâu từng hàm của file integration |
| Tìm kiếm / danh sách / dashboard | `getMyRequests` (chuyển cho DAL) | Thêm `buildListRequestExportConditions` (cho worker .NET export async), `countDocumentBorrowDashboard`, `getListRequestCreatedDone/NotDone`, `saveUsersViewedRequest`, ghi người đã xem (`RequestUsersViewedService`) | [V4] | |
| Nút chức năng / chi tiết workflow | Không có (FE tự tính) | `getButtonDetail` (28 policy trong `01.button`), `getWorkflowDetail`, `getWorkflowDetailAllRounds`, `enrichApproverForTasks` | [V4] | Doji cần FE tương ứng nếu muốn dùng |
| Ký số VNPAY | Không có | `request-sign-vnpay.service.ts` (lấy access token, danh sách chứng thư số, ký, ký mobile, challenge, Redis) | [V4] | **[?]** chưa đọc chi tiết |
| Khác: websocket, kho VPP, người xử lý | Không có | `sendMessageWebsoket` (RabbitMQ `RELOAD_LIST`), `updateHasOrderStationery`, `updateUserHandle` (cập nhật `currentHandler`, `processedBy` theo task) | [V4] | |
| Service con `exclusive-request`, `request-create-a-copy`, `request-get-set-value-property`, `export-pdf/amvn/*` | Giống | Giống về logic (chỉ import); `request-pdf-amvn(-fa).service` v4 thêm `exportRFAFollowDocumentTemplate` và `sendExportFollowType` | Trùng / [V4] | Không rủi ro. `index.ts` v4 thêm `export * from './constants'` |

### Doji đã sửa gì

Từ 2024-10-08 trên `deploy/doji`, thư mục `libs/rfa/src/services/request` có 5 commit:

| Commit | Ngày | Tác giả | Nội dung |
|---|---|---|---|
| e737236c43 | 2025-04-25 | hadh | Ticket 92281: nút "tạo phiếu từ phiếu đã phê duyệt". Thêm vào `request.service.ts` (+455 dòng) cả cụm config-driven: `evaluateCondition`, `evaluateConfig`, `evaluateGroup`, `getValueByPath`, `mergeCommonKeys`, `convertToNestedObject`, `mapFieldsFromSourceToDestination`, `deletedRequest`, `handleLogicFollowConfig`, `createdNewRequestFromRequest`. Thêm endpoint `POST /requests/create-request-from-request` và `POST /requests/deleted-request-follow-config`, validation `createBterFromBtaValidation`, và vài hằng app setting (`POPULATE_FIELD_RFA`, `LIST_EMAIL_ADMIN_SENDMAIL_SIGN`...). v4 hiện có cùng cụm hàm (bản mở rộng) |
| c99d175a36 | 2025-05-21 | hadh | "update tạo related Items": thêm field `idsRelatedItems` vào entity, lưu chuỗi phiếu liên quan vào phiếu mới, tạo `RelatedItem` cho cả chuỗi |
| e47518e60a | 2025-05-21 | hadh | "update": bỏ link `newItem` dư tới `rfa.id` (chuỗi đã đủ) |
| 1256282e05 | 2025-05-21 | hadh | Ticket 92935 "Doji Bổ sung thêm liên kết phiếu": chỉ gom `idsRelatedItems` khi `condition.relatedItem` bật |
| 098050283b | 2026-11-18 | longh | Task 118030 "Đưa các API xử lý quy trình RFA về 1 API": thêm `updateReferrersAndNotify`, import `IUpdateReferrers`, controller `/update-referrers` gọi vào service. Cùng commit sửa nhiều workflow service và controller (ngoài phạm vi file này). Plan ghi rõ Doji đang đưa các tối ưu của v35-1.1.16 (từ 11/2024, sau khi Doji tách) về Doji |

Các commit rfa khác của Doji trong cùng giai đoạn (recall phê duyệt 90736, 96943, 97311, thiết lập chuyển bước 96942, 92430, hủy phiếu 647bf1c696, job nhắc việc 88467) không sửa các file trong phạm vi này, nên không phân tích ở đây.

Nhận xét: 4 trong 5 commit Doji sửa trong phạm vi file này xoay quanh một tính năng duy nhất (tạo phiếu từ phiếu + liên kết). v4 đã có phiên bản phát triển hơn của tính năng này nhưng thiếu chuỗi liên kết `idsRelatedItems`.

### Chưa chắc / chưa đọc

- **[?]** Chưa đọc từng dòng các hàm xuất báo cáo lớn (`exportRfaAMVN` 736 dòng, `exportRfcAMVN` 497 dòng, `getExportDigitalSignedPage`, `getWorkflowHistoryTemplate`): diff theo method cho thấy hai bản giống nhau (không dòng khác biệt thực, riêng `getWorkflowHistoryTemplate` chỉ khác thẻ `<b>`).
- **[?]** Chưa đọc chi tiết `request-integration.service.ts`, `request-sign-vnpay.service.ts`, các policy trong `01.button`, `export-setting-function.ts`, và các hàm v4 như `generateBlockManagerAndUnit`, `generateVppOrderTableHtml`, `generateVppHandoverTableHtml`, `getHiddenInternalNames`. Đã đọc đủ để mô tả mục đích, chưa đọc từng nhánh.
- **[?]** Ý nghĩa đảo của `enableCloneOnlyMainContent` giữa BE v35 và FE v4 (cụm 3).
- **[?]** Cấu hình thực của Doji cho `ENABLE_CLONE_RFA_WITH_FILE`, `CONFIG_CREATE_RFA_FROM_RFA`, template mã có `[REGION]`: chỉ đọc code, không đọc dữ liệu cấu hình.
- **[?]** Không kiểm tra caller của `createRFA` ở v4 về việc `omit additional`, và `hasChanges` trong `saveAdditionalInfo` v4 (nghi lỗi so sánh sai nguồn).
- **[?]** Không kiểm chứng việc v4 đã có đường gửi mail share riêng cho các action workflow khác ngoài approve (reject, return, keep-decision).
- Ghi chú về số liệu: "385 dòng chỉ ở v35" trong đề bài không khớp với diff thô (~4364 dòng `-`). Kết quả theo method của tôi cho thấy logic thật sự chỉ ở v35 là các cụm 1 đến 8 ở trên (khoảng vài trăm dòng nếu tính cả `updateReferrersAndNotify` 50 dòng, nhánh clone ~45 dòng, `createdNewRequestFromRequest` ~15 dòng, và các dòng nhỏ khác).


---

## request.dal.ts

File so sánh: v35 `D:\temp7\ngo-backend\libs\rfa\src\services\request\request.dal.ts` (1569 dòng) và v4 `D:\temp7\v4\backend-rfa\libs\rfa\src\services\request\request.dal.ts` (2755 dòng). Diff sạch nhiễu khoảng trắng đã sinh ra ở `...\scratchpad\dal.diff` (2150 dòng). Đã đọc toàn bộ v35 và toàn bộ diff.

Quy ước nhãn: **[DOJI]** là thay đổi do Doji viết sau mốc tách 2024-10-08. **[V4]** là thứ chỉ có ở v4. **[?]** là chưa chắc.

### Tóm tắt

- **[DOJI] Doji không sửa file này sau mốc tách.** Trên `deploy/doji`, commit cuối chạm `request.dal.ts` là `f8916bfa1c` ngày 2024-09-05 (trước mốc 2024-10-08). `git log --since=2024-10-08` cho file này trả về rỗng. Vì vậy mọi khác biệt trong file này là v4 phát triển thêm, hoặc v4 sửa lỗi v35 còn giữ. Không có logic nào "Doji tự thêm" nằm trong file này. Bốn commit cuối của v35 (cột "Yêu cầu soát xét" `typeApproveReview`, fix tìm task `REQUEST_TO_SUPPORT`, fix màn cần xử lý) đều đã có sẵn ở v4.
- **[V4] v4 là gần như tập cha của v35 về nghiệp vụ lọc/quyền.** Chỉ có một số cụm "chỉ ở v35" và đều là hành vi cũ, lỗi hoặc tối ưu kém mà v4 cố ý bỏ (xem mục tiếp theo). Rủi ro merge chính không nằm ở "mất tính năng Doji" mà ở việc kéo v35 lên v4 làm đổi hành vi so với những gì Doji đang chạy.
- **[V4] Sắp xếp: v4 bỏ `collation: { locale: 'vi' }` ở cả 3 chỗ** (query xuất excel, query dữ liệu trang, query `hasNext`). Hệ quả cụ thể ở bảng bên dưới. Chỉ ảnh hưởng khi sắp xếp theo cột chuỗi (tiêu đề, mã...). Sắp xếp mặc định `created: -1` là kiểu ngày nên không đổi.
- **[V4] v4 sửa lỗi quyền "xem phiếu của phòng ban con".** v35 dựng regex sai `new RegExp(`/^${x}/`)` (có dấu `/` nằm trong chuỗi) nên không bao giờ khớp mã phòng ban. Hậu quả ở v35: quyền `ViewAllItemsInMyDepartmentAndSubDepartments` và `ViewAllItemInDepartmentAndSubDepartments` thực tế không cho thấy phiếu phòng con. v4 dùng `^code` và escape dấu chấm nên phiếu phòng con hiện ra. Người dùng Doji có các quyền này sẽ thấy nhiều phiếu hơn sau khi lên v4.
- **[V4] v4 đẩy bộ lọc xe/phòng họp lên trước phân trang.** v35 chạy `queryCarFilter` và `queryMeetingRoomFilter` sau `$skip/$limit`, nên trang bị lọc sau khi cắt (trang ít hơn `limit`, có thể rỗng trong khi `count` vẫn đúng). v4 chạy trước `$skip/$limit` nên đúng.
- **[V4] v4 thêm cả một lớp mới: whitelist cột theo `listing-config`, tab mới, "đã đọc/chưa đọc", bộ lọc người duyệt hiện tại, tài liệu mượn, xuất excel bất đồng bộ.** v35 không có. Nếu `listing-config` thiếu bản ghi cho một path thì v4 chỉ trả vài trường (xem mục Chưa chắc).
- **[?] Hai điểm có thể là hồi quy của v4:** `hasNext` bỏ `lookupFirst` (sai khi có lọc theo `additional.*`), và `type=AllRequest` dùng trường không tồn tại `viewer` nên không lọc theo người xem. Chi tiết ở mục sau.

### Truy vấn chỉ có ở v35 (có thể mất khi merge)

Mỗi cụm dưới đây có ở v35 nhưng v4 đã bỏ. Nếu merge theo hướng "lấy v4" thì chúng biến mất. Mình lý giải và đánh giá có nên giữ không.

1. **`collation: { locale: 'vi' }` ở 3 query (v35 dòng 1154, 1215, 1233).** Đây là truy vấn xuất excel, truy vấn dữ liệu trang và truy vấn `hasNext`. Comment trong v4 xác nhận bỏ cố ý: commit `c829412` ngày 2026-06-29 "xóa sort collation" gỡ ở nhiều chỗ, và chỗ `hasNext` bị sót nên v4 gỡ nốt.
   - Nên giữ không: chỉ nên giữ nếu Doji cần thứ tự A-Z chuẩn tiếng Việt khi sắp xếp theo cột chuỗi. Xem hệ quả chi tiết ở bảng.
2. **Điều kiện lọc theo mã phòng ban con viết sai (dòng 412):** `code: { $in: departmentsCode.map((x) => new RegExp(`/^${x}/`)) }`. v4 thay bằng `compact(departmentsCode).map((x) => new RegExp(`^${x.replace(/\./g, '\\.')}`))`. Đây là lỗi nên không nên giữ.
3. **`hasNext` chạy kèm `lookupFirst` (dòng 1223):** v35 nối `...lookupFirst` (join `e-forms` thành `additional`) trước `$match` của truy vấn `hasNext`, v4 bỏ dòng này. Khi bộ lọc có điều kiện trên `additional.*` (lọc xe, phòng họp, tên file đính kèm chính, v.v.), v35 đúng vì có join, v4 có thể sai. **[?]** Đây là điểm v35 đúng hơn v4, nên cân nhắc vá v4 chứ không lấy theo v4.
4. **Lọc theo `status` của task khi tính bước hiện tại (dòng 1240-1243):** v35 chỉ lấy task có `status` thuộc `DRAFT, IN_PROGRESS, COMPLETED, REQUEST_TO_SUPPORT`. v4 bỏ điều kiện này (lấy mọi trạng thái, có `deleted`, sắp theo `created` tăng dần) vì cần `REQUEST_TO_UPDATE` và task đã xoá để tính `lastTask`. Với `stepName`, `approvers`, `startDate` thì kết quả không đổi vì vòng sau vẫn lọc `IN_PROGRESS/COMPLETED`. Không cần giữ.
5. **`$facet` + `$unwind` để đếm:** `{ $facet: { paginate: [{ $count: 'count' }] } }` rồi `$unwind`. v4 thay bằng `$count` thuần. Cùng kết quả, v4 nhanh hơn. Không cần giữ.
6. **Log lỗi cũ:** v35 chỉ log pipeline khi lỗi. v4 log stage, ngữ cảnh, stack. Không cần giữ.
7. **Trả về nguyên document (không `$project` whitelist).** v35 chỉ loại `contentSearch` và `createdBy.pushSubscriptions`, còn lại trả hết (kể cả `workflow.config` đầy đủ). v4 chỉ trả các trường khai báo trong `listing-config.selectFields`. Với client cũ phụ thuộc trường nào đó không có trong `selectFields` thì v4 thiếu dữ liệu. Xem mục Chưa chắc.
8. **Không có nhánh nào của v35 liên quan nghiệp vụ Doji riêng.** Mình đã duyệt từng khối `-` trong diff, không thấy khối nào là logic đặc thù Doji.

### So sánh theo nhóm hàm/truy vấn

Toàn bộ logic tab/danh sách nằm trong `getMyRequests` (v4 tách phần dựng điều kiện ra `buildGetMyRequestsQuery`, v35 để chung một hàm).

| Hàm | v35 | v4 | Nhãn | Hệ quả người dùng thấy |
|---|---|---|---|---|
| Tab theo trạng thái (`queryByView`): Draft / WaitingForApproval / Approved | `status = Draft/WaitingForApproval/Approved` | Giống hệt | (không đổi) | Không đổi |
| Tab Shared | `referrers $in [principal user + principal các nhóm]`, `status != Draft` (cả quyền và view) | Giống. Khi chỉ đếm (`countOnly`) thêm `usersViewed $nin [user]` | **[V4]** | Số đếm tab "được chia sẻ" chỉ tính phiếu chưa xem ở v4. Danh sách vẫn đủ |
| Tab Transferred | `transferees $in [principal + nhóm]` | Giống | (không đổi) | Không đổi |
| Tab RequestApprovalAll | Dựng từ `buildQueryRequestApprovalAll` (ủy quyền + viewers/upcomingApprovers/checkers...) | Giống. Chỉ đổi `paginate` thành `findAll` | (không đổi) | Không đổi. `paginate` của v35 không có limit mặc định, nên `findAll` cùng kết quả |
| Tab Search: quyền | Admin hệ thống hoặc quyền `ViewAllRequest` thấy hết. Người khác thấy phiếu có người ủy quyền, `viewers`, `referrers`, `transferees`, `requester`, `createdBy` | Giống. Thêm bỏ qua kiểm tra quyền nếu `path==='/rfa/my/rest'` và có quyền `RFAViewListRestForDepartment` hoặc `RFAViewListRest` | **[V4]** | v4 có thêm màn "phần còn lại" (`/rfa/my/rest`). Có `RFAViewListRest` thì thấy toàn bộ phiếu chưa xoá. Có `RFAViewListRestForDepartment` thì chỉ thấy phiếu của phòng mình và phòng con (thêm `requestedDepartment $in` phòng + con) |
| Tab Search: ẩn phiếu đã xong | Nếu app setting `CAN_NOT_VIEW_REQUEST_AFTER_DONE_REVIEW_ENABLE` bật thì `supportersReviewed $ne principal` | Giống | (không đổi) | Không đổi |
| Quyền mặc định các tab còn lại (Draft, WaitingForApproval, Approved, All) | Có `pnl` thì `pnl = pnl của user` và (`createdBy` hoặc `requester` là user). Không có `pnl` thì chỉ (`createdBy` hoặc `requester`) | Giống | (không đổi) | Không đổi |
| Quyền xem theo phòng ban | Có 1 trong 4 quyền `ViewAllItem(s)In(My)Department(AndSubDepartments)`: gom id phòng (khớp chính xác) và mã phòng (khớp tiền tố) rồi `requestedDepartment $in` | Giống nhưng sửa regex mã phòng và escape dấu chấm | **[V4]** | **v35: phiếu phòng ban con không hiện** do regex `/^code/` không bao giờ khớp. **v4: hiện đủ**. Người dùng có quyền "AndSubDepartments" sẽ thấy nhiều phiếu hơn |
| Tab `WaitingForReimbursement` (chờ hoàn ứng) | Không có | Quyền: `createdBy` là user hoặc `viewers`/`referrers` chứa user/nhóm. View: `status=Approved`, `item1` chưa tồn tại, `requestType = ID_REQUEST_TYPE_ADVANCE` (app setting) | **[V4]** | Tab mới. Phiếu tạm ứng đã duyệt mà chưa có phiếu hoàn ứng liên kết (`item1`) |
| Tab `Processed` (đã xử lý) | Không có | `processedBy $in [principal + nhóm]`. Không áp quyền tạo/xem | **[V4]** | Tab mới. Phụ thuộc trường `processedBy` trên request (v35 entity không có trường này) **[?]** |
| Tab `Processing` (đang xử lý) | Không có | `currentHandler $in [principal + principal người ủy quyền gốc + nhóm]`. Ủy quyền lấy từ `wflDelegationService.findAll` (hiệu lực hôm nay) | **[V4]** | Tab mới. Phụ thuộc trường `currentHandler` (v35 entity không có) **[?]** |
| Tab `Upcoming` (sắp tới) | Không có (v35 chỉ có `upcomingApprovers` ở chỗ khác) | `upcomingApprovers $in [principal + nhóm]` | **[V4]** | Tab mới |
| Tab `AllRequest` | Không có | `viewer $ne principal` (xem mục Chưa chắc: `viewer` không phải trường có thật, entity có `viewers`) | **[V4]** **[?]** | Nếu không có guard ở nơi khác thì trả mọi phiếu chưa xoá, không kiểm tra quyền xem |
| Đã đọc / chưa đọc | Không có | App setting `SCREENS_ALLOW_UNREAD_ONLY` liệt kê tab. Tab nằm trong danh sách và `countOnly` thì thêm `usersViewed $nin [user]`. Đếm thêm `$lookup request_users_viewed` loại phiếu user đã xem. Sau khi lấy trang, `mergeUsersViewedToRequests` gắn `usersViewed` cho từng phiếu | **[V4]** | Badge đếm chỉ tính phiếu chưa đọc, dòng phiếu có cờ đã/chưa đọc |
| Ẩn loại phiếu/nhóm | App setting `LIST_DISABLE_REQUEST_TYPE_FOR_VIEW_RFA`, `LIST_DISABLE_CATEGORY_FOR_VIEW_RFA` thành `requestType $nin`, `category $nin`. Khi lọc đúng nhóm xe thì gỡ khỏi danh sách ẩn | Giống. v4 đọc app setting song song bằng `Promise.all` | (không đổi về kết quả) | Không đổi |
| Tìm kiếm từ khoá `keyword` | `regex` không escape trên `code`, `title`. Nếu toàn chữ số thì thêm `counter = số`. Không phải số thì thêm `meetingRoomPicker.name/location` | Escape ký tự đặc biệt. Thêm `additional.transfer_content`. Nếu app setting `RFA_SEARCH_NAME_FILE_MAIN_ATT` bật thì thêm `additional.dataEform.mainDocuments.name` và join `e-forms` | **[V4]** | v35: gõ `(` hoặc `[` làm Mongo báo lỗi regex không hợp lệ và danh sách lỗi. v4: tìm được như ký tự thường. v4 tìm được theo nội dung chuyển khoản và tên file đính kèm chính |
| Bộ lọc người duyệt hiện tại `approvers` | Không có | `getCurrentTaskQuery`: bỏ phiếu `Returned`, lấy task `IN_PROGRESS/COMPLETED` chưa xoá, giữ vòng (`round`) lớn nhất rồi bước (`step`) lớn nhất, gom `approver` thành `approverIds`, `$match approverIds $all approvers` | **[V4]** | Lọc phiếu theo người đang phải duyệt (Task 104799). Chú ý `$all`: chọn nhiều người thì phiếu phải có đủ tất cả mọi người trong bước hiện tại |
| Bộ lọc `customStatus` | Có trường trên entity nhưng DAL không lọc | `customStatus $in [...]` (chỉ khi mọi phần tử là chuỗi không rỗng) | **[V4]** | Lọc theo trạng thái tuỳ biến |
| Bộ lọc tài liệu mượn | Không có | `keywordBorrowDocuments` (regex `additional.codeDocuments` hoặc `title`), `typeDocuments` (`additional.banCung/banMem = true`), `borrowDocumentStatus` (`documentBorrowStatus = BORROWED` kèm `endDate` so với hôm nay và `BORROW_DOCUMENT_NEAR_DUE_DAYS`, mặc định 7 ngày). Không phải admin: thêm điều kiện thủ thư (`kho-tai-lieu.groupThuThu`, lấy `maTaiLieu` từ `ho-so-tai-lieu-tt`) | **[V4]** | Màn Tài liệu mượn. Đáng chú ý: `typeDocuments` có cả `HARD` và `SOFT` hoặc `ALL` thì thành AND (phải có cả bản cứng và bản mềm), không phải OR |
| Bộ lọc khác chỉ v4 | Không có | `keywordSharedDocument`, `permissionShared`, `statusShared` (Chưa/Đang/Hết hiệu lực theo `fromDate`, `endDate`), `paymentStatus`, `hasOrderStationery`, `additionalReturnTimeFrom/To`, `fromDateFrom/To`, `endDateFrom/To`, 6 cặp `datetime_from*/datetime_to*`, `mobileRoomMeetingNameArray` | **[V4]** | Phía v35 các khoá này bị bỏ qua, nên bộ lọc FE tương ứng không có tác dụng |
| Lọc ngày trong `additional.*` (hậu tố `.from`, `.to`) | `$gte: value`, `$lte: value` so chuỗi thô | Quy về đầu ngày UTC và cuối ngày UTC rồi so chuỗi ISO | **[V4]** | v35: `to = 2024-05-10` loại phiếu ngày `2024-05-10T08:00` (chuỗi dài hơn lớn hơn). v4 gồm cả ngày cuối |
| Lọc xe / phòng họp ngày giờ | `queryCarFilter`/`queryMeetingRoomFilter` nằm sau `$skip/$limit` ở truy vấn dữ liệu | Nằm trước `$skip/$limit` (trong `filterStages`) | **[V4]** | v35: trang có lọc theo giờ đi/giờ về/ngày lặp phòng họp có thể ngắn hơn `limit` hoặc rỗng dù còn dữ liệu. v4: phân trang đúng |
| Đếm tổng (`count`) | `$facet`/`$unwind`, có `$sort` | `$count`, không `$sort`, thêm cả `postFilterStages` | **[V4]** | Cùng số. v4 nhanh hơn và dùng được index lọc thay vì index trường sort |
| Đếm nhanh (`countOnly`) | Join `lookupFirst` + `$match` + `$facet` | Thêm lọc chưa đọc, có thể giới hạn `maxCount`, dùng `$count` | **[V4]** | Badge sidebar nhanh hơn. Chú ý `countOnly` không áp bộ lọc `approvers` (nằm ở `postFilterStages`) **[?]** |
| Dữ liệu trang (join/projection) | `lookupFirst` + `$match` + `$sort` + `$skip` + `$limit` rồi mọi `$lookup` (requestType, requester, department, category, relatedItems, viewers, referrers, createdBy, pnl, requestedDepartment, checkers) | Giống thứ tự `skip/limit` trước `$lookup`. Thêm `$project` whitelist theo `listing-config`, lọc bớt `$lookup` không cần, `$lookup related-items` cho `matchedAssignments` | **[V4]** | v4 nhẹ và nhanh hơn, nhưng thiếu trường nếu `selectFields` không khai báo |
| Bước hiện tại (`currentStep`) | Chỉ khi app setting `ENABLE_CURRENT_STEP_IN_LISTING` bật. Trả `stepName`, `approvers`, `startDate`, `typeApproveReview` | Chạy khi setting bật hoặc `selectFields` có `currentStep*`. `approvers` bỏ task đã xoá và `compact`. Thêm `lastTask` (`outcome`, `status`, `dueDate`, `completedDate`, `buttonLabelSetting`) nếu có `currentStep.outcome` | **[V4]** | Với màn khai báo `currentStep`, v4 hiển thị bước hiện tại dù setting tắt. `approvers` không còn hiện người của task đã xoá |
| `hasNext` | `lookupFirst` + `$match` + `$sort` + `$skip skip+limit` + `$limit 1`, có collation | Bỏ `lookupFirst`, thêm `$project _id`, bỏ collation | **[V4]** **[?]** | v4 có thể trả `hasNext=false` sai khi lọc theo `additional.*` (không có join thì `$match` không khớp). Cả hai bản đều bỏ qua `queryCarFilter`/`queryMeetingRoomFilter` khi kiểm `hasNext` |
| Xuất excel | `exportExcel` lặp từng 100 phiếu, collation vi | Vẫn lặp 100 phiếu, dùng `filterStages` và `populateStages`. Nếu có `exportDataId` thì ghi pipeline vào bản ghi `exportData` (`ExportDataService`). `request.service.ts` có `buildListRequestExportConditions` gọi `buildGetMyRequestsQuery` để xuất bất đồng bộ | **[V4]** | Bản xuất không còn sắp theo collation. Có thêm luồng xuất bất đồng bộ (v35 không có) |
| Thống kê tài liệu mượn dashboard `countDocumentBorrowDashboard` | Không có | Một aggregate `$facet` 3 đếm: `borrowing` (`fromDate<=now<=endDate`), `nearDue` (`endDate` trong N ngày), `overdue` (`endDate<now` kèm lọc phụ `status`, `category`, `requestType`, `customStatus`). Phạm vi: phiếu `BORROWED` mà `requester` là user, kèm quyền phòng ban/thủ thư | **[V4]** | Số liệu 3 thẻ dashboard Tài liệu mượn |
| `getallMyRequestDelegation` | `wflDelegationService.paginate` rồi dùng `docs`/`count` | `findAll`, dùng `length` | (không đổi về kết quả) | Không đổi. Không có limit mặc định ở `paginate` v35 nên cùng tập dữ liệu |
| Sắp xếp | `sortOptions[sortBy]=type` từ payload, mặc định `created: -1`, mọi query kèm `collation vi` | Cùng cách dựng `sortOptions`, mặc định `created: -1`, không collation | **[V4]** | Xem hàng dưới |
| **Bỏ `collation: { locale: 'vi' }`** | `aggregate(..., { collation: { locale: 'vi' } })` ở 3 chỗ | Không collation | **[V4]** | **Thứ tự**: với cột chuỗi, v35 sắp theo quy tắc ICU tiếng Việt (a < ă < â < b ... d < đ < e, không phân biệt dấu lúc so sánh chính, hoa thường chỉ phân thứ cấp), v4 sắp theo mã byte UTF-8: chữ HOA đứng trước chữ thường, chữ có dấu và `Đ`, `đ` bị đẩy ra sau `z`. Ví dụ tiêu đề "Đơn" nằm sau "Zebra" và "an" nằm sau "Zoo" ở v4. **Index**: collation khác collection (mặc định `simple`) thì Mongo không dùng được index (đã tạo không collation) để sắp xếp chuỗi, phải sort trong bộ nhớ (giới hạn 100MB, dễ lỗi trên tập lớn). Bỏ collation cho phép sort dựa index và nhanh hơn. Sắp xếp theo `created` (ngày) hoặc ObjectId thì không thay đổi. Các so sánh bằng chuỗi (`status`...) không còn theo collation. Chưa đo thực tế **[?]** |
| Cấu hình app setting ảnh hưởng | `CAN_NOT_VIEW_REQUEST_AFTER_DONE_REVIEW_ENABLE`, `LIST_DISABLE_REQUEST_TYPE_FOR_VIEW_RFA`, `LIST_DISABLE_CATEGORY_FOR_VIEW_RFA`, `LIST_ID_REQUEST_TYPE_CAR_BOOKING`, `ID_CATEGORY_CAR_BOOKING`, `ENABLE_CURRENT_STEP_IN_LISTING` | Thêm `ID_REQUEST_TYPE_ADVANCE`, `RFA_SEARCH_NAME_FILE_MAIN_ATT`, `SCREENS_ALLOW_UNREAD_ONLY`, `BORROW_DOCUMENT_NEAR_DUE_DAYS` | **[V4]** | 4 setting mới không có hằng số trong `consts` của v35 (v35 chỉ có `ENABLE_CURRENT_STEP_IN_LISTING` trong nhóm này). Nếu lên v4 mà DB Doji không có giá trị thì mặc định: không bật tìm file chính, không có tab chưa đọc, hạn 7 ngày |

Ghi chú về `ensureHstlIndexes` **[V4]**: v4 lần đầu gọi `getMyRequests` sẽ tự tạo 2 index trên collection `ho-so-tai-lieu-tt` (`maTaiLieu`, `khoLuuTru+deleted`, nền) bằng `createIndex`. Hành vi này chạm DB ngoài phạm vi RFA, cần lưu ý khi cấp quyền DB cho user chạy ứng dụng.

### Doji đã sửa gì

- **[DOJI] Không có commit nào chạm `request.dal.ts` trên `deploy/doji` kể từ 2024-10-08.** Lệnh `git -C D:\temp7\ngo-backend log --since=2024-10-08 -- libs/rfa/src/services/request/request.dal.ts` cho kết quả rỗng. Kiểm lại bằng `git log deploy/doji -3 -- <file>` ra 3 commit mới nhất: `f8916bfa1c` (2024-09-05, Kim Thái, "fix: hiển thị dữ liệu màn cần xử lý"), `eb982985a8` (2024-08-22, "Lỗi hiển thị dữ liệu cột tình trạng soát xét khi bước có nhiều người duyệt"), `c0cba88e34` (2024-08-20, "find task REQUEST_TO_SUPPORT"). Cả ba nằm trước mốc tách, nghĩa là thuộc phần chung (chứng thực: v4 đã có `typeApproveReview`, `RequestToSupportType`, cùng cách tìm `taskRequestToSupport`).
- Commit `122224fe70` ngày 2024-10-09 "Merge remote-tracking branch 'origin/v3/main' into deploy/doji" là lần Doji kéo nhánh v3 chính về, không đổi file này.
- Các commit Doji sau đó (Recall phê duyệt, liên kết phiếu, job nhắc việc...) sửa file khác trong `libs/rfa`, không động tới `request.dal.ts`. Mình chỉ đối chiếu theo lịch sử file này, chưa mở các commit đó.
- Lưu ý: `git log --all` thấy `request.dal.ts` bị sửa nhiều lần trong 2026 ở các nhánh khác của clone này (ví dụ `6805496b2d` "Tối ưu thời gian truy cập/ tìm kiếm tại các màn danh sách", `9d6debd70d` Acknowledge, `99b89638ec`). Các commit đó không thuộc `deploy/doji`. Mình chưa đọc nội dung chúng.

### Chưa chắc / chưa đọc

- **`hasNext` ở v4 không có `lookupFirst` [?].** Khi có bộ lọc dựa trên `additional.*` (join `e-forms`), `$match` ở truy vấn `hasNext` tham chiếu trường chưa được join nên không khớp phiếu nào, `hasNext` thành `false` dù còn trang sau. Chưa kiểm tra FE có dùng `hasNext` để cuộn vô hạn hay dùng `count`. Đây có thể là hồi quy khi gộp.
- **`type=AllRequest` dùng trường `viewer` (số ít) [?].** Entity `RequestEntity` chỉ có `viewers` (mảng). `viewer $ne X` khớp mọi phiếu. Kết hợp việc v4 bỏ qua toàn bộ điều kiện quyền cho nhóm tab `Processed/Processing/Upcoming/AllRequest`, `AllRequest` có thể trả mọi phiếu chưa xoá. Validation chỉ kiểm giá trị thuộc `MyRequestsType`, không có guard quyền ở DAL. Chưa kiểm tra controller hoặc `listing-config.canAccessAny` có chặn không.
- **Thiếu `listing-config` thì v4 chỉ trả vài trường [?].** Khi `config` không tìm thấy theo `pathName` hoặc không có `selectFields`, `project` giữ giá trị mặc định (chỉ `id, _id, workflow.config.steps, status, additional.dataEform, usersViewed, requester.*...`) nên mất `title`, `code`, `created`... Nghĩa là DB Doji cần có bản ghi `listing-config` với `pathName`, `selectFields`, `populateFields` cho từng màn trước khi dùng v4. Entity `ListingConfig` ở v35 không có `selectFields/populateFields` nên cần migrate.
- **Dữ liệu cho tab mới [?].** `processedBy`, `currentHandler`, `usersViewed`, `paymentStatus`, `documentBorrowStatus` có trong entity v4, không có trong entity v35. Chưa kiểm tra nơi nào ghi các trường này (service, job) và có cần backfill cho phiếu cũ không. Nếu không backfill thì các tab `Processed/Processing` rỗng với phiếu cũ.
- **`countOnly` bỏ qua bộ lọc `approvers` [?].** `countOnly` ở v4 không nối `postFilterStages`, nên badge đếm có thể lệch so với danh sách khi dùng bộ lọc này (v35 cũng bỏ `queryCarFilter` ở nhánh này, nên đây là hành vi kế thừa).
- **Hiệu năng index với collation** chưa đo. Mô tả ở trên là theo quy tắc MongoDB, chưa kiểm tra index thật trên DB Doji.
- **Tác động `Task` xoá mềm ở v35 [?].** Chưa kiểm tra `taskService.paginate` của v35 có tự loại task `deleted` không. Ở v4 `approvers` chủ động lọc `!task.deleted`.
- **Chưa đọc:** `request.service.ts` (nơi gọi DAL, đặt `type`, kiểm quyền theo tab), `count-sidebar.dal.ts`, controller, FE. Báo cáo này chỉ về `request.dal.ts`.


---

## Frontend quy trình RFA và các thay đổi của Doji

Phạm vi đọc: v35 = `D:\temp7\ngo-frontend` (nhánh `deploy/doji`, lib `01.libs/01.rfa/src`), v4 = `D:\temp7\v4\frontend-rfa` (nhánh `v2.0.16`). Nhãn: **[DOJI]** = commit trên deploy/doji (kèm task/hash), **[V4]** = chỉ v4 có/làm khác, **[?]** = chưa chắc. Chỉ đọc, không sửa clone nào.

### Tóm tắt

- Doji chỉ có 45 commit đụng `01.libs/01.rfa` kể từ 2024-10-08, nhưng thật sự có logic nghiệp vụ quy trình chỉ ở 3 cụm: (1) **recall / "Phê duyệt lại"** (Ticket 90736 và 6 bug sau đó: 96943, 96942, 97275, 97649, 97311), (2) **Task 118030** gom các API xử lý quy trình về 1 API (11/2026), (3) **in chữ ký ảnh theo tên bước** (Ticket 91809, setting `EXPORT_EFORM_MERGE_FIELD_CONFIG`). Phần còn lại là org chart, import/export user, định dạng cột danh sách, UI nhỏ.
- **Recall của Doji đã có tương đương trong v4 nhưng tên là "revoke"** (`RFARevokeModal`, endpoint `revoke-workflow`, backend v4 có `workflow-revoke.service.ts`). Code v4 chính là hậu duệ của `RFARecallModal` của Doji (cùng thuật toán chọn `workflowTaskIdOfUser`/`stepDeactive`). Khác ở **cách bật nút**: Doji bật bằng setting toàn cục `RFA_SHOW_RECALL_BUTTON`, v4 bật bằng quyền theo bước `runningRevokeCurrentTaskMode` (cấu hình trong workflow template). v4 không đọc `RFA_SHOW_RECALL_BUTTON`.
- **Task 118030 của Doji là port ngược từ cách làm đã có sẵn ở v4/SHS v35-1.1.16**: payload `sendMailByTemplate / updateReferrers / shareOutside` gửi kèm trong `approve/reject/return/...`, BE tự phân quyền và gửi mail. v4 đã có và còn nhiều tham số hơn (`approvers`, `createDms`, `stepApproved`, `requestToChangeDuedate`). Nhưng v4 **chưa gom hết**: `restartWorkflow`, `startWorkflow` mobile, `StampModal`, `UpdatePositionDigitalSignModal`, `changeChecker` vẫn gọi `breakPermissionAfter*` / `sendEmailAfterStartWorkflow` phía FE.
- **v4 đi trước v35 rất xa ở logic quy trình** (không phải do Doji): nhảy bước theo luật (`stepJumpRules`, `stepApproved`, `stepReturn`), ngoại lệ quản trị `isAdminRFA` ở nhiều nút, block hủy theo bước (`block-cancel-in-step`), tự duyệt khi người duyệt là người trình, hội đồng biểu quyết (`votingBoardMember`), nút/popup cấu hình theo bước (`settingButton`, `hiddenPopupApproved`), ký số nhúng + thiết lập vị trí ký, nhãn nút song ngữ. Port ngược từ v35 sang v4 về quy trình gần như không cần, trừ vài mục ở "Cần port".
- **Mục CHƯA có trong v4 (nên cân nhắc port)**: recall trên mobile; in chữ ký theo tên bước + template eform (`EXPORT_EFORM_MERGE_FIELD_CONFIG`; v4 dùng cách khác theo UUID bước); chặn nút recall khi bước sau có yêu cầu bổ sung (pingpong) và hiển thị ghi chú recall ở tab tổng quan; thêm nhanh user từ cơ cấu tổ chức (kèm chọn user draft tạo từ AD); format ngày cột danh sách (Task 113900); loading khi đăng trao đổi; `EXTEND_DEADLINE_URGEN` (thuộc lib AM, ngoài RFA).
- 5 setting FE bạn hỏi: `RFA_SHOW_RECALL_BUTTON` (bật nút Phê duyệt lại, chỉ Doji), `OLD_DASHBOARD_RFA` (Doji) và `DASHBOARD_RFA_VERSION='v1'` (v4) cùng điều khiển layout dashboard cũ nhưng **khác tên, khác kiểu**, `EXPORT_EFORM_MERGE_FIELD_CONFIG` (chỉ Doji), `ACTIVE_CHECKBOX_TODO` (Doji bật cột checkbox ở Todo; v4 thay bằng `SHOW_TABLE_CHECKBOX_FOR_PATHS`), `EXTEND_DEADLINE_URGEN` (Doji, màn giao việc AM). Chi tiết ở bảng cuối mục "So sánh".

### Doji đã sửa gì ở frontend (45 commit)

Danh sách đủ 45 hash, gom theo task. "v4 đã có chưa" kết luận sau khi grep/đọc code v4.

| hash | ngày | task | tác dụng nghiệp vụ (đọc từ diff) | v4 đã có chưa |
|---|---|---|---|---|
| 5cb6bdc999, 91f4b01c4e (merge) | 2025-03-15 | Ticket 90736 DOJI Office - tính năng recall phê duyệt | Thêm nút "Phê duyệt lại" ở `ActionBar`: người đã duyệt bước trước (mà bước hiện tại chưa ai xử lý) hoặc người duyệt bước cuối của phiếu đã duyệt xong có thể rút lại phê duyệt của mình. Hàm `showRecallButton` tính `workflowTaskIdOfUser` (task của user vừa duyệt) và `stepDeactive` (các task bước hiện tại bị xoá). Gọi `workflowActionsService.recallWorkflow` -> `POST recall-workflow`. Thêm `recallBtn` vào `RFADetailButtons.tsx`, `jobLevel` ở `UserDetail`. | **Khác tên/cách**: v4 là `RFARevokeModal` + `revokeBtn`, endpoint `revoke-workflow`. Thuật toán chọn task giống hệt. Bật nút theo quyền `runningRevokeCurrentTaskMode`. |
| cca9742e52 | 2025-03-21 | (không mã, "thêm modal xác nhận phê duyệt lại") | Thêm `RFARecallModal.tsx` (ô nhập ghi chú, nút "Phê duyệt lại"); `recallWorkflow(taskId, stepDeactive, comment)` gửi thêm `comment`. Thêm gate `settingShowRecallButton = RFA_SHOW_RECALL_BUTTON` trong `showRecallButton` và khi render nút. | **Đã có (khác cách)**: `RFARevokeModal` y hệt, comment gửi lên. Không có setting `RFA_SHOW_RECALL_BUTTON`. |
| cb12e4ea55, a5e675606a, 1513dd1254 | 2025-03-21 đến 03-25 | "update", "lỗi recall" | Sửa lỗi recall: khi phiếu đang ở bước nào đó mà bước đó chưa ai xử lý (`DRAFT/IN_PROGRESS` + `outcome=DRAFT`) thì lấy task bước trước và xoá toàn bộ task bước hiện tại; nếu đã có người xử lý bước hiện tại thì chỉ recall task của chính user ở bước hiện tại, không xoá gì. Đổi vị trí nút trong thanh nút. Mobile `00.RFAMobileDetail` sửa tương tự. | **Đã có** logic này trong `checkShowRevokeButton` của v4 (cùng nhánh `allDraftTasks`). Phần mobile: **chưa có** (xem dòng 8d5eb21901). |
| 8d5eb21901 | 2025-03-21 | "update mobile doji" (haihm) | Mobile: tính `showRecallButton` trong `RFAMobileDetail`, truyền xuống `03.ButtonAction`; hiện nút "Phê duyệt lại" bấm là gọi thẳng `recallWorkflow` (không qua modal, không có setting `RFA_SHOW_RECALL_BUTTON`, không kiểm tra support/pingpong). | **CHƯA có**: v4 `03.rfa-mobile-detail` không có chữ revoke/recall nào (đã grep). |
| 575aaf3254 | 2025-08-07 | Bug 96943 recall lỗi | Chặn recall nếu có **pingpong task** (yêu cầu bổ sung) có `parentId` nằm trong các bước từ bước hiện tại trở đi. | v4 **khác**: không có kiểm tra pingpong, chỉ chặn support (xem dòng 7a594df87c). [?] |
| 7a594df87c | 2025-08-11 | Bug 96943 chặn nút recall khi đã có task support | Đổi sang chặn theo **support task** (xin ý kiến) có `parentId` trong bước hiện tại trở đi. | **Đã có (khác cách)**: v4 chặn khi có support task `REQUEST_TO_SUPPORT + outcome DRAFT` ở toàn workflow (`spTasksNotComplete`) hoặc support task của bước hiện tại chưa xong (`checkSupportTaskInCurrentStep`). |
| d9af59f99c | 2025-08-12 | Bug 97275 2 user xử lý đồng thời recall/phê duyệt không block màn hình | Chuyển logic recall vào `RFARecallModal`: trước khi gọi API tải lại workflow mới nhất (`workflowService.getByIdExpanded`), tính lại `checkShowRevokeButton`, nếu không còn quyền thì báo "Tờ trình đã được người khác xử lý, vui lòng tải lại trang!" và dừng. | **Đã có** y hệt trong `RFARevokeModal.recallWorkflow` (dùng `messageCtx.message` thay `message.error`). |
| 1da2aea581 | 2025-08-16 | Bug 97649 hiện nút recall khi bước sau đã gửi yêu cầu bổ sung | Lọc thêm pingpong task, bỏ task `deleted`: nếu bước sau đã gửi "yêu cầu bổ sung" hoặc đã xin ý kiến (còn hiệu lực) thì ẩn nút recall. | **CHƯA có phần pingpong**: v4 không kiểm tra `getPingPongTaskInfos`. Có thể BE v4 chặn, nhưng `revokeWorkflow` ở backend v4 không có check pingpong [?]. |
| 892a446c50, 392be29cbf (merge PR 21660) | 2025-08-16 | Bug 97311 lỗi hiển thị tab tổng quan khi trả lại / yêu cầu bổ sung / từ chối sau recall | `99.WorkflowStage.tsx`: nếu task `IN_PROGRESS` mà action cuối là `RECALL_TASK` thì hiển thị `description` (ghi chú recall) của action đó ở tab tổng quan. | **CHƯA có**: v4 `99.WorkflowStage.tsx` không xử lý action recall/revoke; backend v4 ghi action `REVOKE_TASK` (`workflow-revoke.service.ts:91`) nhưng enum FE v4 `workflow-task.ts` không có `REVOKE_TASK`. Tác dụng phụ trên v4: ghi chú "phê duyệt lại" có thể không hiện ở tab tổng quan [?]. |
| 7b4e2bed95, 907fe17e19 (merge PR 21369) | 2025-08-07 | Bug 96942 lỗi chức năng thiết lập chuyển bước | `getTasksInStep` không còn nới điều kiện `round` theo `modeBrief` (trước đó lấy cả task `RETURNED` của round khác), và `firstTask` của task `RETURNED` dùng chính id task đó. | **Đã có**: `getTasksInStep` của v4 chỉ lọc `step + round` (giống bản sau sửa của Doji). |
| 775f9d690d | 2026-11-09 | Bug 117452 Doji - tắt hiển thị hạn xử lý nhưng vẫn bắt nhập khi thêm mới | `WorkflowStageConfig.onSave`: chỉ bắt nhập `dueDate` các bước khi có quyền hiển thị SLA (`configStepDuedateModeDisplay == HAS_PERMISSION`); `WorkflowStage` truyền `wfRights` xuống. | **Đã có** y hệt (`02.WorkflowStageConfig.tsx:69-81` của v4). |
| 92173887cd | 2026-11-18 | Task 118030 đưa các API xử lý quy trình RFA về 1 API (longh, kèm `.plans/PLAN-118030.md`) | Chuyển việc gửi mail, phân quyền, cập nhật người nhận thông tin, chia sẻ ngoài từ FE sang BE: `approve/reject/return/skip/keep-decision/request-to-change/apply-change/request-to-support/start` nhận thêm `requestId, sendMailByTemplate, updateReferrers, shareOutside, requestTaskAttachments`; `addChecker/changeApprover/changeRequester` nhận `userCanSee/newApproversId/requestId`. Bỏ `breakPermissionAfter*`, `sendMailAfterAction`, `sendEmailAfterStartWorkflow` ở FE (giữ nhánh `cancelByJob`). Đụng `WorkflowActionModal` (390 dòng), `00.RFADetail`, `ActionBar`, `StampModal`, `DigitalSignModal`, mobile. Plan nói thẳng tham khảo SHS `v35-1.1.16` (code HaiHM 11/2024). | **Đã có (v4 làm rồi và rộng hơn)**: service v4 có đủ `ISendMailByTemplate/IUpdateReferrers/IShareOutside`, `approveWorkflow(..., approvers, createDms, stepApproved)`, `requestToChange(..., requestToChangeDuedate)`. **Chưa gom hết ở v4**: `restartWorkflow` (ActionBar:2083, 2132, mobile ButtonAction:511) và `startWorkflow` mobile (`00.RFAMobileDetail:2298`), `StampModal:279`, `UpdatePositionDigitalSignModal:513`, `changeChecker` (`WorkflowActionModal:1841`) vẫn gọi break/send phía FE. |
| 8996e03b5c | 2026-08-20 | Task 113900 Doji - RFA - UI trường Thời gian ở màn Mua sắm + filter | `RFAList.tsx` và `SearchList.tsx`: cột cấu hình có `format` (chuỗi dayjs) thì render `dayjs(value).format(format)`. Cho phép cấu hình định dạng ngày theo cột. | **CHƯA có**: v4 `RFAList` chỉ đọc `formatNumber`, không đọc `colConfig.format`; `SearchList` cũng không. |
| 883b0c46ac, d56dba8f43 | 2025-04-25, 05-07 | Ticket 92281 nút tạo phiếu từ phiếu đã phê duyệt | Thêm `commons/func-config/{config,func-config}.ts` (bộ đánh giá điều kiện `includes/eq/ne/gt/lt/exist/notIncludes` theo cấu trúc AND/OR lồng nhau), setting JSON `CONFIG_CREATE_RFA_FROM_RFA`, nút `creatBTER` ở ActionBar, `requestService.createBTERFromBTA` (`POST create-request-from-request`), `deleteItemsFollowConfig` (`POST deleted-request-follow-config`), field `item1..item10` ở `RequestEntity`. `BriefAndTabs`: nếu phiếu đã có `item1..10` thì khoá đổi nhóm/loại yêu cầu (`disableSelectRequestType`). | **Đã có**: v4 có `func-config`, `CONFIG_CREATE_RFA_FROM_RFA`, `createBTERFromBTA`, `disableSelectRequestType` và còn mở rộng (`urlCreateAPI` liên thông, `createDMS`, `currentStep/task`). |
| 6636d87809 | 2025-05-19 | "update khi xóa phiếu" | Xoá phiếu ở `RFAList` đi qua `requestService.deleteItemsFollowConfig` thay vì `update({deleted:true})` (xoá có xử lý phiếu liên kết theo cấu hình). Thêm `'item1'` vào fields tải. | **Đã có** (`RFAList.tsx:684` của v4). `'item1'` không có nhưng không dùng đến. |
| d39aee77ce, 44c91080f9, 5111da8ec5 | 2025-04-18 đến 05-27 | Ticket 91809 in chữ ký ảnh theo tên các bước đã thiết lập | `request-service.getInfoStepWithSign`: đọc setting JSON `EXPORT_EFORM_MERGE_FIELD_CONFIG` (`[{templateId, listStepConfig:[{stepName, listMergeField[]}]}]`), theo `rfa.eformSettings[0].id` chọn bước theo **tên bước** (bước có `stepWorkflow` lớn nhất), điền `completedDate_step_*`, `completedBy_step_*`, `sign_step_*` đúng tên merge field cấu hình. Không có cấu hình thì dùng mặc định theo thứ tự `step_<stepOrigin>`. `d39aee77ce` dùng `stepWorkflowOrigin` để khớp task. | **Khác cách / chưa tương đương**: v4 dùng setting `EXPORT_E_FORM_FOLLOW_UUID` + `FILTER_STEP_UUID_EXPORT_EFORM` và key theo **UUID bước** (`completedDate_step_<uuid>`, nhóm nhiều người duyệt cùng bước, thêm `jobTitle_completedBy`). v4 không đọc `EXPORT_EFORM_MERGE_FIELD_CONFIG`, không có cấu hình theo `templateId` + tên bước. Template Word của Doji vẫn cần field `sign_step_N` kiểu cũ hoặc phải chuyển sang UUID. |
| a6aa15016a | 2025-04-18 | Ticket 91985 loading khi đăng trao đổi | `RFANewComment` truyền `setLoading` cho component đính kèm để hiện loading khi upload file trong trao đổi. | **CHƯA có** ở `01.rfa` v4 (`RFANewComment` không truyền `setLoading`). Prop nằm ở lib core, chưa kiểm core v4 [?]. |
| a374eabd0c, 8b0267e827, eb04091ca0 (merge PR 15760), d71f3b6e85 | 2024-10-14 đến 2025-05-20 | Ticket 91366 Doji import/export excel user | Export user thêm cột Job Title, Code, Direct Manager, Job level, Allow Manage Signature; Import đọc `allowManageSignature` (`true/false/rỗng`) và bỏ `deleted/manualCreated` khỏi cột có thể sửa; sửa template excel và comment tiêu đề. `d71f3b6e85` chủ yếu prettier. | **Đã có (khác cách)**: v4 `UserList` xuất excel theo `columns[].dataIndexExcel`, `07.ImportExcelUserModal` có `jobLevel`. `allowManageSignature` trong import/export excel: **không có** (chỉ ở UserDetail/DigiSignUserCard) [?]. |
| bfb9dccc23, 8d913746c7, c1e8368e43, 670a2fddc4 | 2025-05-22 đến 05-24 | Ticket 92488 thêm nhanh người dùng tại màn Cơ cấu tổ chức | `OrgChart`: nút "Thêm người dùng" (quyền `ManageUser`) mở `UserDetail`, tự điền phòng ban đang chọn; `UserDetail` có ô chọn "Tài khoản tạo trên AD" lấy user `syncStatus='draft'`, chọn xong nạp dữ liệu và khi lưu chuyển `syncStatus:'active', manualCreated:true`. | **CHƯA có**: v4 không có `syncStatus`/`isUpdateDraftUser`/`add-user-btn` (đã grep); org chart v4 viết lại (tab user có AddConcurrentUser, TransferUser, ImportUsers...). |
| 9d79c5aa9b, f74e8c2710, d7123ad5a4, 7ef75c32f1, 5990a43d79, bfa23567fb, 92cc88dd60 (merge) | 2024-10-22 đến 10-30 | (không mã; "update phần cập nhật phòng ban", "fix lỗi load cây phòng ban"...) | Màn sửa thông tin phòng ban (`03.DepartmentInfoModal`, quyền mới `ManageDepartmentInformation`): đổi tên, đổi **phòng ban cha** (không cho chọn con của chính nó), nhập "mã mới" = `<mãCha>.<hậu tố>` (chặn ký tự đặc biệt, check trùng), gọi `departmentService.updateKeyFieldsOfDepartment` (`update-key-fields-of-department/:id`); sửa tải cây theo mã cha (`getAllHigherCode`), lấy user đệ quy (`getAllUserInDepartmentsRecursion`). | **Đã có (khác cách)**: v4 `02.DepartmentInfoModal` đổi phòng ban cha và **tự sinh mã** `<mãCha>.ORG<level*10000+counter>` rồi `updateDepartmentDetail`, không cho nhập tay hậu tố mã. Quyền `ManageDepartmentInformation` có trong `const.ts` v4. `getAllUserInDepartmentsRecursion/getAllHigherCode`: không dùng ở v4 vì viết lại. |
| 15f6c58d0e | 2025-02-18 | Ticket 85864 lỗi import excel phòng ban sơ đồ tổ chức | Bỏ cột `isPnl` khỏi export, import `isPnl` nhận `1/yes/true`; format lại code. | **Đã có** logic `isPnl` ở `03.ImportExcelDepartmentModal` v4 (viết lại), chưa soi từng dòng [?]. |
| 05f0a95967 | 2024-10-18 | (không mã, "chọn toàn bộ user trong group thay vì chọn group phê duyệt") | `WorkflowConfigStepPO`: bật `canSelectAllUsersInGroup` ở bộ chọn người duyệt (chọn cả group thành từng user). | **Đã có** (`03.1.WorkflowConfigStepPO.tsx:340` v4). |
| c9cc956903 | 2025-04-12 | Bug 91358 lỗi hiển thị mục quản lý chữ ký/chứ ký số ở màn hình bé | `CreateSignatureModal`: thêm `bodyStyle {overflowY:auto, maxHeight:calc(100vh-160px)}`, xoá đoạn `return` thừa. | **CHƯA có** `bodyStyle`/maxHeight ở `12.signature/03.CreateSignatureModal.tsx` v4 (UI nhỏ). |
| 97b7fcb391 | 2025-10-17 | Bug 101552 lỗi màn quản lý danh sách tham chiếu dữ liệu | Màn tham chiếu: page size theo setting `NUMBER_ITEM_PAGE`; xuất excel theo loại truy vấn từ server (không chỉ dữ liệu trang hiện tại) + áp bộ lọc keyword. Phần lớn diff là prettier. | **Đã có (khác cách)**: v4 `00.ReferenceDataList` dùng `NUMBER_ITEM_PAGE`; `RefenrenceExportExcel` truy vấn theo `type` từ server (không lọc theo keyword) [?]. |
| 0e1e46b149 | 2024-10-09 | Merge `v3/main` -> `deploy/doji` | Merge mốc tách, không phải thay đổi riêng của Doji. | n/a |

Đã đối chiếu đủ 45 hash (đếm: 4+2+1+1+2+2+3+4+4+1+2+1+1+7+1+1+7+1 = 45, trong đó có 6 merge commit). Ngoài 45 commit này còn nhiều commit Doji ở `01.libs/01.core`, `03.am` (số tiền, TMS, rủi ro...) nhưng ngoài phạm vi RFA, chỉ đọc riêng `EXTEND_DEADLINE_URGEN` (xem dưới).

### So sánh màn/nút quy trình

Đã dùng `git diff --no-index -w --ignore-cr-at-eol --ignore-blank-lines` cho `ActionBar.tsx` (135 hunk) và `WorkflowActionModal.tsx` (v35 3233 dòng, v4 4247 dòng); `00.RFADetail.tsx` chỉ so tên hàm + vùng submit, không đọc hết 4000/5600 dòng.

| Thành phần | v35 (Doji) | v4 | Nhãn | Hệ quả |
|---|---|---|---|---|
| Nút "Phê duyệt lại" (recall/revoke) - điều kiện hiện | `settingShowRecallButton && showRecallButton.workflowTaskIdOfUser`; `settingShowRecallButton = settings.getSettingAsBoolean(RFA_SHOW_RECALL_BUTTON)`; ẩn khi `isMigrated`, khi có support task hoặc pingpong chưa xoá ở bước hiện tại trở đi | `showRevokeButton()?.workflowTaskIdOfUser && settingShowRevokeButton(previousStepTasks)` với `runningRevokeCurrentTaskMode === HAS_PERMISSION` của task bước trước; ẩn khi có support task chưa xong | **[DOJI]** 90736/cca9742e52/96943/97649; **[V4]** permission theo bước | Bật nút ở Doji là bật 1 setting; ở v4 phải cấu hình quyền Revoke trong template từng bước. Doji chặn thêm pingpong, v4 thì chưa. |
| Recall - luồng gọi API | `RFARecallModal`: lấy `getByIdExpanded` mới nhất -> tính lại -> nếu mất quyền báo "đã được người khác xử lý" -> `POST recall-workflow {workflowTaskIdOfUser, stepDeactive: string[], comment}` -> reload `TODO`, `MY_REQUEST` | `RFARevokeModal` giống, `POST revoke-workflow`, `stepDeactive` là task object rồi `.map(e=>e.id)`, reload thêm `TODO_REQUEST` | **[DOJI]** 97275/d9af59f99c; **[V4]** | Endpoint khác tên: FE Doji gọi BE v4 sẽ 404. Backend v4 ghi action `REVOKE_TASK`; tên action phía backend Doji chưa đọc (FE Doji dùng `RECALL_TASK`). |
| Recall - mobile | Có (`showRecallButton` + nút trong `03.ButtonAction`, gọi thẳng API, không modal, không kiểm tra setting `RFA_SHOW_RECALL_BUTTON`, không kiểm tra support/pingpong) | Không có | **[DOJI]** 8d5eb21901/1513dd1254 | Người dùng mobile v4 không recall được. Bản Doji mobile lỏng hơn desktop (không gate theo setting). |
| Tab tổng quan sau recall | Task `IN_PROGRESS` có action cuối `RECALL_TASK` -> hiển thị ghi chú recall | Không xử lý | **[DOJI]** 97311 | Có thể mất ghi chú recall ở tab tổng quan trên v4 [?]. |
| Hiển thị nút Hủy (`canShowMenuIconCancelWorkflow`) | Ẩn nếu category nằm trong `LIST_DISABLE_CATEGORY_FOR_VIEW_RFA`; còn lại theo quyền `runningCancel` workflow + task | Bỏ `LIST_DISABLE_CATEGORY_FOR_VIEW_RFA`; ẩn khi status Cancelled/Rejected/Approved (không cấu hình); nếu workflow có cấu hình `runningCancel` thì chỉ **người trình** thấy, ẩn ở các bước có `block-cancel-in-step`; thêm quyền theo bước (`getPermissionMapForUid(stepUuid).runningCancel`) và `isAdminRFA` | **[V4]** | Hành vi hủy khác hẳn: v4 theo cấu hình bước, v35 theo danh sách category. Chuyển cấu hình giữa hai bản cần map lại. |
| Ngoại lệ quản trị `isAdminRFA` | Không có | `isAdminRFA` = quyền `AdminRFA` hoặc là admin group của `requestType`/`category` -> thêm quyền ở: thêm/đổi checker, áp dụng điều chỉnh (`resume`), gửi thông tin soát xét (submit support), nhân bản, nút Sửa/Lưu; `isSysAdminRFA` -> `applySysAdminRunningOverrides` | **[V4]** | Quản trị viên v4 xử lý thay người; Doji thì không. |
| Yêu cầu bổ sung (`requestToChange`) - điều kiện hiện nút | Quyền `runningRequestToChange` **và** `!showEmbeddedSignButton` **và** bước hiện tại nhỏ hơn bước ký số nhúng đầu tiên | Chỉ quyền `runningRequestToChange` + `!isMigrated` | **[V4]** (v35 mang logic SHS cũ, không phải Doji) | v4 cho yêu cầu bổ sung cả khi đang ở/đã qua bước ký số nhúng. Doji chặn. |
| Phê duyệt (`approve`) - payload | Sau 118030: `approveWorkflow(taskId, note, autoApprove, selectedDepartment, dataEform, requestId, sendMailByTemplate, updateReferrers, shareOutside)` | Thêm `approvers` (chọn lại người duyệt `repickApprover`), `createDms: !checkRequireAtt`, `stepApproved` (uuid bước nhảy hoặc `'END_PROCESS'`) | **[DOJI]** 118030 (đồng bộ lại), **[V4]** phần thêm | v4 hỗ trợ nhảy bước và tạo DMS khi duyệt; v35 không. |
| Trả lại (`return`) | Payload: giống approve, không có bước đích | Có `stepReturn` (uuid bước đích, `'return_requester_returned'` hoặc `'END_PROCESS'`), danh sách bước đích tính theo `stepJumpSetting`/`stepJumpRules`; admin có quyền chọn mọi bước nếu `!disableStepConfigReturnForAdmin` | **[V4]** | Doji chỉ trả về người trình / bước mặc định, v4 trả về bước tuỳ chọn. |
| Từ chối (`reject`), giữ quyết định (`decision`), áp dụng điều chỉnh (`resume`) | Payload sau 118030 giống v4 (`requestId`, `sendMailByTemplate`, `updateReferrers`, `shareOutside`); `resume` nhiều task: chỉ task đầu gửi `shareOutside` | Giống, nhưng `resume` nhiều task vẫn đẩy `taskIdSendMailArr` cũ | **[DOJI]** 118030 | Khác biệt nhỏ, cùng contract. |
| Yêu cầu bổ sung - payload | Có `requestTaskAttachments` (file đính kèm yêu cầu) trong payload | Có `requestToChangeDuedate` (`duedate` hạn bổ sung), không gửi `requestTaskAttachments` | **[DOJI]** 118030 vs **[V4]** | Contract BE khác nhau ở 2 field này. |
| Xin ý kiến (`requestSupportTask`) | Payload thêm `requestTaskAttachments` | Không gửi `requestTaskAttachments` | **[DOJI]** 118030 | Như trên. |
| Chặn thao tác đồng thời | Trước approve/reject/decision/skip/return/changeApprover: `getByIdExpanded`, nếu task đã `COMPLETED/PENDING` hoặc `isTasksEqual` sai -> "đã được người khác xử lý" | Có đủ (`task-changed`, `task-changed-equal`) | cả hai | Giống. |
| Cấu hình comment/chia sẻ theo từng loại hành động | `selectedType.disableCommentWFActions` / `disableShareWFActions` (danh sách action tắt, đặt ở Loại yêu cầu) | Đọc từ **bước**: `settingButton.enableShare_<action>`, `enableRequiredBoxNote_<action>`, `disableBoxNote_<action>`. Màn Loại yêu cầu v4 vẫn lưu 2 trường cũ nhưng `WorkflowActionModal` **không còn đọc** | **[V4]** (v35 là logic SHS cũ) | Cấu hình cũ ở Loại yêu cầu mất tác dụng trên v4 nếu import dữ liệu. |
| Trình / trình lại | `00.RFADetail.submitWorkflow`: `startWorkflow(id, rfaRelatedItemsId)` (BE tự phân quyền + mail); `cancelByJob` giữ break/send. `restartWorkflow` (ActionBar): chỉ `restartWorkflow(id, comment)`, không break/send | Desktop `startWorkflow` giống. `restartWorkflow` vẫn `breakPermissionAfterStartWorkflow` + `sendEmailAfterStartWorkflow(id,true)` phía FE; thêm `restartWorkflowCar` (nút "Điều chỉnh" cho admin phiếu xe) | **[DOJI]** 118030 vs **[V4]** | Ghép FE Doji với BE v4 (hoặc ngược lại) có nguy cơ mất phân quyền/mail hoặc gửi mail 2 lần (plan 118030 mục 3 cũng cảnh báo). |
| Ký số / đóng dấu | `StampModal`, `DigitalSignModal` gọi `approveWorkflow(..., requestId)`, BE gửi mail + phân quyền | `StampModal` `approveWorkflow(task, comment)` rồi FE `breakPermissionAfterActionWorkflow`; ký số nhúng dùng `UpdatePositionDigitalSignModal` (thiết lập vị trí ký, `allowRepositionSignature`) | **[DOJI]** 118030; **[V4]** | Khác công nghệ ký nhúng. Không port trực tiếp. |
| Nút Phê duyệt có popup | Luôn mở `WorkflowActionModal.show(approve)` | `getCurrentStep.hiddenPopupApproved` -> gọi thẳng `onOk(approve)` không popup | **[V4]** | Phê duyệt 1 chạm theo cấu hình bước. |
| Nhãn nút theo ngôn ngữ | Một bộ nhãn (`labelButton_approve`...) | Theo `i18n.language === 'en'` dùng `labelButton_*_en` | **[V4]** | |
| Tự duyệt khi người duyệt là người trình | Không có | `autoApproveWhenApproverIsRequester` + mô tả trong modal | **[V4]** | |
| Hội đồng biểu quyết | Không có | `votingBoardMember`, `getVotingBoardMember` | **[V4]** | |
| Nhập tay checker/giám sát `changeChecker` | `workflowService.changeChecker(taskId, newCheckerId, comment)`; sau 118030 BE phân quyền | v4 vẫn `breakPermissionAfterAddTask(requestId, userCanSee)` ở nhánh này | **[DOJI]** 118030 vs **[V4]** | |
| Tạo phiếu từ phiếu đã duyệt (`CONFIG_CREATE_RFA_FROM_RFA`) | `funcConfig.evaluateConfig(e, {...curRFA, eForm})` | Thêm `currentStep`, `task` vào ngữ cảnh điều kiện; có `urlCreateAPI` (phiếu liên thông, export lịch sử đính kèm), `createDMS` | **[DOJI]** 92281, **[V4]** mở rộng | v4 là superset. |
| Setting `RFA_SHOW_RECALL_BUTTON` | `true` thì cho hiện nút "Phê duyệt lại" (desktop); mobile không đọc | Không dùng (không có trong `frontend-core/prepare-settings.ts` v4) | **[DOJI]** cca9742e52 | Khi chạy FE v4 phải cấu hình quyền Revoke thay vì setting. |
| Setting `OLD_DASHBOARD_RFA` / `DASHBOARD_RFA_VERSION` | `OLD_DASHBOARD_RFA` (boolean): `isOldDashboard` bật layout dashboard cũ (nút phải `ListButtons`...) | `DASHBOARD_RFA_VERSION === 'v1'` (chuỗi) bật layout cũ ở `renderContent`. Enum `OLD_DASHBOARD_RFA` vẫn tồn tại trong core v4 nhưng `Dashboard.tsx` không dùng | **[V4]** | Muốn giữ dashboard cũ trên v4 phải đặt `DASHBOARD_RFA_VERSION='v1'`, đặt `OLD_DASHBOARD_RFA=true` không có tác dụng. |
| Setting `EXPORT_EFORM_MERGE_FIELD_CONFIG` | Setting JSON (`getSettingAsObject` -> `appSettingService.getValueByKey`) điều khiển field merge chữ ký/ngày/người duyệt theo tên bước theo template | Không dùng; dùng `EXPORT_E_FORM_FOLLOW_UUID`, `FILTER_STEP_UUID_EXPORT_EFORM` | **[DOJI]** 91809 | Template in Doji cần giữ ở bản Doji hoặc map sang UUID. |
| Setting `ACTIVE_CHECKBOX_TODO` | Todo list: nếu bật và màn hình > mobile thì thêm cột checkbox (`type:'checkbox'`) | Dùng `SHOW_TABLE_CHECKBOX_FOR_PATHS` (danh sách đường dẫn có checkbox) trong `DefTable.rowSelection`; `ACTIVE_CHECKBOX_TODO` có trong enum core nhưng không dùng | **[V4]** | Bật checkbox ở v4 phải cấu hình danh sách path. |
| Setting `EXTEND_DEADLINE_URGEN` | Lib `03.am` (giao việc), `GeneralTabDetail`: chọn độ ưu tiên `urgent` thì `deadline = now + EXTEND_DEADLINE_URGEN giờ` (mặc định 24h nếu 0/thiếu). Thêm ở Ticket 90731 (dedc45757c, 2025-03-18, hadh) | v4 chỉ có lib 01.rfa, không có AM | **[DOJI]** (ngoài RFA) | Không liên quan quy trình RFA. |
| Cột `format` ở danh sách | `RFAList`, `SearchList`: cấu hình cột có `format` thì format ngày | Không có | **[DOJI]** 113900 | Cần port nếu v4 dùng cấu hình cột Doji. |

### Cần port từ v35 sang v4

Giả định hướng port là Doji -> v4 (đưa tính năng Doji còn thiếu vào v4). Thứ tự ưu tiên theo mức nghiệp vụ.

1. **Recall trên mobile** (8d5eb21901, 1513dd1254): v4 mobile không có revoke. Cần thêm `showRevokeButton` + nút trong `03.rfa-mobile-detail/03.ButtonAction.tsx`; nên gọi `RFARevokeModal` hoặc kiểm tra quyền `runningRevokeCurrentTaskMode` thay vì bản Doji (bản Doji mobile không có setting gate, không chặn support/pingpong).
2. **Chặn revoke khi bước sau đã có pingpong ("yêu cầu bổ sung") và support chưa xoá** (97649, 96943): thêm `wfInfo.getPingPongTaskInfos()` + lọc `!deleted` vào `checkShowRevokeButton` của `RFARevokeModal.tsx`. Cần xác nhận backend `workflow-revoke.service.ts` v4 không tự chặn.
3. **Hiển thị ghi chú revoke ở tab tổng quan** (97311): `99.WorkflowStage.tsx` thêm nhánh `task.status === IN_PROGRESS && last(task.action).actionType === REVOKE_TASK` -> `description`; thêm `REVOKE_TASK = 'revoke-task'` vào enum FE `workflow-task.ts` (backend v4 đã có).
4. **In chữ ký theo tên bước + template eform** (91809, `EXPORT_EFORM_MERGE_FIELD_CONFIG`): chỉ cần nếu template Word Doji dùng field theo tên; port `getInfoStepWithSign` đoạn đọc setting. Nếu chọn chuyển sang cơ chế UUID của v4 thì cần chuyển cấu hình/template.
5. **`format` cho cột danh sách** (113900): thêm `format` vào `ColumnValue` + render `dayjs().format()` trong `01.RFAList.tsx` và `07.search/01.SearchList.tsx`.
6. **Thêm nhanh người dùng từ cơ cấu tổ chức + chọn user draft tạo từ AD** (92488): port nút "Thêm người dùng" và logic `syncStatus='draft' -> 'active', manualCreated:true` vào `01.OrgChart.tsx` / `05.users/03.UserDetail.tsx` v4. Phụ thuộc backend v4 có `syncStatus='draft'`.
7. **Phụ (UI)**: loading khi đăng trao đổi (91985), `bodyStyle` scroll cho `CreateSignatureModal` (91358), cột `allowManageSignature` trong import/export user (91366).
8. **Tuỳ chọn, ngược hướng**: nếu muốn đưa Doji lên tương đương v4 thì phần quyền Revoke theo bước, `isAdminRFA`, nhảy bước, `settingButton`... đều có sẵn ở v4, không phải port.
9. **Không port**: Task 118030 (v4 đã có, và còn rộng hơn), 92281 (đã có), 96942/117452/05f0a95967/6636d87809 (đã có). Chỉ cần lưu ý nhất quán: v4 còn vài chỗ gọi break/send phía FE (xem hàng 118030).

### Chưa chắc / chưa đọc

- Backend không nằm trong phạm vi: không xác nhận được BE v4 có chặn revoke khi có pingpong, có xử lý `requestId` trong `approve` để tự phân quyền/mail (có field trong controller nhưng không đọc logic), và có tự gửi mail ở `restart`/`start` hay không. Vì vậy các kết luận "FE v4 còn gọi break/send" chưa biết có gây gửi mail 2 lần.
- Tác dụng của `REVOKE_TASK` ở tab tổng quan v4: chỉ suy ra từ việc FE v4 không có nhánh xử lý; chưa chạy thật.
- `RFANewComment` `setLoading`: prop nằm ở component đính kèm của `@ngo/core`; không đọc core v4 để biết có hỗ trợ không.
- `allowManageSignature` trong import/export excel user v4, `isPnl` import department v4, filter keyword khi xuất excel tham chiếu: chỉ grep, chưa đọc toàn bộ.
- `00.RFADetail.tsx` (v35 3999 dòng, v4 5614 dòng) chỉ so tên hàm và đoạn submit/startWorkflow, chưa đọc từng điều kiện hiển thị tab/trạng thái. v4 có nhiều hàm không có ở v35 (`canEditStage`, `enableWarnWfChanges`, `shouldShowWfWarning`, `handleSetCurrentTab`, `resolveRuleApprovers`, `pickRuleApprover`...) nhưng chưa đọc để mô tả nghiệp vụ.
- `WorkflowActionModal.tsx`: diff 3489 dòng, chỉ đọc nhánh approve/return/reject/decision/requestToChange, kiểm tra đồng thời, cấu hình comment/chia sẻ, stepJump; chưa đọc nhánh hủy (`requestToCancel`, `cancelRequest`), ký số nhúng, `addApprover/changeApprover`, `submitOpinion/skipApprover/removeApprover` kỹ.
- Các commit Doji ngoài `01.libs/01.rfa` (core, 03.am, 02.dms...) không thuộc 45 commit này, không đọc ngoài `EXTEND_DEADLINE_URGEN` và ghi chú `RFA_SHOW_RECALL_BUTTON`.
- Mobile `ButtonAction` v4/v35 chưa so toàn bộ điều kiện nút (chỉ phần recall/restart).


---


# Phụ lục 2: Người duyệt và ký số đọc sâu (4 nhóm)

Mỗi nhóm do một agent đọc từng hàm và đối chiếu commit của Doji.

## Tính người duyệt (backend)

Quy ước đường dẫn: v35 = `D:\temp7\ngo-backend\libs\rfa\src\services\...`; v4rfa = `D:\temp7\v4\backend-rfa\libs\rfa\src\services\...`; v4ent = `D:\temp7\v4\backend-core-entity\libs\02.rfa\src\entities\...`.
Nhãn: **[DOJI]** = commit trên deploy/doji từ 2024-10-08; **[V4]** = chỉ v4 có/đổi (v35 giữ bản gốc, Doji không đụng); **[?]** = chưa chắc.

### Tóm tắt

- **[V4] Khác biệt lớn nhất: backend v35 KHÔNG tự tính người duyệt theo vai trò.** Step config ở v35 chỉ lưu sẵn mảng `approver: string[]` (principal id) do FE chọn/tính; `startWorkflow` và `approveWorkflow` chỉ đọc `listStep[0].approver` / `nextStep.approver` rồi tạo task. Các cờ `directManager`, `headOfDepartment`, `upline`, `requester`, `otherHODs` có trong entity v35 nhưng không có dòng code backend nào đọc chúng để ra người duyệt (grep `libs/rfa` v35 chỉ thấy khai báo, validation, populate báo cáo).
- **[V4] v4 thêm hẳn tầng tính người duyệt ở backend:** `workflow-loader.service.ts` (`loadWorkflowTask`, endpoint mới `GET /workflow/load-workflow-task/:id`), `workflow-rule-approver.service.ts` (`resolveRuleApprovers`), `workflow-type-function.ts` (class `ConvertionData`). v35 không có 3 file này.
- **[V4] Cấu hình bước phong phú hơn nhiều:** `rulesSelectApprover` + `approverType`, `viceHeadOfDepartment`, `hodLevel`/`hodLevelUserId`, `customField`+`fieldNameCustom` (lấy người từ trường eForm), `*ByCustomField`, `skipWhenNoHandler`, `skipWhenDuplicate`, `skipWhenDuplicateRequester`, `autoApproveWhenApproverIsRequester`, `needRepickApprover`, `copyApproverOfStep`, `stepAddSecretaries`, `limitApproverByRole`, `dontUsedByUserOrGroup`. Step config v35 có 55 field, v4rfa 97, v4ent 92; không có field nào chỉ-v35.
- **[V4] Uỷ quyền:** `getValidSettings` v35 dùng `checkForType || checkForSetting`, v4 sửa thành `&&`. Ở v35, uỷ quyền giới hạn theo quy trình mà không giới hạn loại phiếu sẽ áp dụng cho mọi quy trình; v4 chặt hơn.
- **[V4] Đổi người duyệt khi phiếu chạy:** v4 thêm `needRepickApprover`, đồng bộ `copyApproverOfStep`, tự thêm thư ký (`stepAddSecretaries`), xử lý task khi `addSteps 'above'`, giữ quyền xem cho người từng có task khi xoá người/xoá bước.
- **[DOJI]** Doji gần như không đổi logic tính người duyệt. Từ 2024-10-08 chỉ có: mail khi xoá người duyệt (`cfd16f15f3`), recall phê duyệt (`8d38c20284`, v4 thay bằng `workflow-revoke.service.ts` khác), và `098050283b` (2026-11-18) cho backend tự phân quyền xem sau add/change approver, change checker, add checker/supervisor (thay các API FE gọi riêng).
- Hệ quả: cùng step có `directManager=true` và `approver=[]`, v35 ra danh sách rỗng (không tạo task), v4 ra quản lý trực tiếp của người trình. Muốn v35 giống v4 thì FE phải điền `approver`; FE v35 làm đến đâu chưa kiểm **[?]**.

### Các loại cấu hình người duyệt: v35 vs v4

Nguồn: `workflow-permission/01.core/02.class-object/02.WorkflowStepConfig.ts` (3 bản). Danh sách field trích từ `class WorkflowStepConfig` rồi so bằng `comm`.

| Cơ chế / field | v35 | v4rfa | v4ent | Nhãn | Ghi chú |
|---|---|---|---|---|---|
| User/group cố định: `approver: string[]`, `approverWithDepInfos[{id, selectedDepartment}]` (kiêm nhiệm) | có | có | có | chung | v35 chỉ dùng cặp này |
| `approvers: WorkflowApproverConfig[]` (`value`, `dueDateInWorkingHours`) | có | có | có | chung | `03.WorkflowApproverConfig.ts` hai bên giống nhau |
| Quản lý trực tiếp `directManager` | cờ có, backend không dùng | cờ + tính ở loader | như rfa | [V4] | `getDepartmentInfo(requester, requestedDepartment.code).directManager` |
| Trưởng đơn vị `headOfDepartment` | cờ có, không dùng | có, tính ở loader | như rfa | [V4] | |
| Phó đơn vị `viceHeadOfDepartment` | không | có | có | [V4] | `Department` v35 không có field này (grep rỗng) |
| Trưởng đơn vị khác `otherHODs[{id,name,code}]` | cờ có, không dùng | có | có | [V4] | |
| Cấp trên bước trước `upline` | cờ có, không dùng | có | có | [V4] | xem code bên dưới |
| Người trình `requester` | cờ có, không dùng | có | có | [V4] | |
| Trưởng đơn vị theo cấp `hodLevel`, `hodLevelUserId` | không | `hodLevel` | `hodLevel`, `hodLevelUserId` | [V4] | dùng `departmentService.getDeptSameLvlByDeptNlevel` (v35 không có hàm này) |
| Lấy người từ trường eForm: `customField`, `fieldNameCustom` | không | có | có | [V4] | `fieldNameCustom` hỗ trợ nhiều path ngăn bởi `;` |
| `departmentManagerByCustomField`, `headOfDepartmentByCustomField`, `selfByCustomField` | không | `selfByCustomField` trên step; hai cờ kia chỉ nằm trong `RuleSelectApprover` | cả ba trên step | [V4] | hai bản v4 lệch nhau |
| Rule chọn người theo điều kiện `rulesSelectApprover`, `approverType: 'rule'\|'fixed'` | không | có | KHÔNG có | [V4] | v4ent chưa có |
| `stepJumpRules` (rule chuyển bước) | không | có | không | [V4] | không phải người duyệt nhưng cùng cơ chế rule |
| Theo phòng ban `approvalDepartments: string[]` | không | có (khai báo) | có | [V4] / [?] | grep ngoài entity không thấy chỗ dùng |
| `limitApproverByRole: string[]` | không | có | không | [V4] | chỉ thấy khai báo, không thấy logic backend **[?]** |
| `isLimitApproverNo`, `minNumberPeople`, `maxNumberPeople` | có | có | có | chung | chỉ khai báo, backend không kiểm tra |
| `enableSearchUserInDepartment` | có | có | có | chung | cấu hình FE |
| Thư ký `stepAddSecretaries: string[]` (uuid các bước cần thêm thư ký) | không | có | có | [V4] | dùng `user.secretaries` (field này có cả ở core v35) |
| Hiệu lực theo người/nhóm: `usedByDepartmentUserGroup`, `dontUsedByUserOrGroup` | chỉ `usedBy…` | cả hai | cả hai | [V4] (phần `dont…`) | lọc BƯỚC theo người trình, không lọc người duyệt |
| Bỏ bước: `skipWhenNoHandler`, `skipWhenDuplicate`, `skipWhenDuplicateRequester` | không | có | có | [V4] | |
| `autoApproveWhenApproverIsRequester` (Task 93612) | không | có | có | [V4] | |
| `needRepickApprover`, `copyApproverOfStep` | không | có | có | [V4] | |
| `autoAddChecker` | có | có | có | chung | |
| "Một trong nhiều / tất cả" | không có cờ riêng | không có cờ riêng | không có cờ riêng | chung | nhiều người = nhiều task cùng `uuid` bước; hoàn tất bước theo `approvalMode`/percent (`checkPassStepByPercent`), chưa đọc **[?]** |

Chênh lệch giữa hai bản v4 (liên quan người duyệt):
- v4rfa có, v4ent không: `rulesSelectApprover`, `approverType`, `stepJumpRules`, `limitApproverByRole`, `settingIntegration`, `settingAllowValidate`, `allowUpdateStorageLocation`, `allowImportRecordStorageLocations`.
- v4ent có, v4rfa không (trên step): `departmentManagerByCustomField`, `headOfDepartmentByCustomField`, `hodLevelUserId`. Loader v4rfa import `WorkflowStepConfig` từ `@ngo/backend-entity` (v4ent), còn rule engine dùng kiểu `RuleSelectApprover` của rfa. Hai nơi dùng hai bộ kiểu khác nhau nên dễ lỗi khi build/merge.

### Cách tính danh sách người duyệt từng bước

Có 3 chỗ xác định "ai là người duyệt": (a) lúc trình (`startWorkflow`/`restartWorkflow`), (b) lúc duyệt xong chuyển bước (`approveWorkflow`), (c) lúc FE gọi `load-workflow-task` để điền sẵn người duyệt (chỉ v4). v35 chỉ có (a), (b) ở dạng "đọc `approver`".

| Bước logic | v35 | v4 | Nhãn | Hệ quả |
|---|---|---|---|---|
| Nguồn danh sách | `last(request.workflow.config).steps`, người duyệt = `step.approver` lưu sẵn | cùng nguồn, có thể bị ghi đè bởi loader/rule | [V4] | v35 phụ thuộc dữ liệu FE gửi |
| Thêm người từ eForm theo app setting `LIST_ADDITIONAL_APPROVER` | có (`workflow-start.service.ts` ~155-230): đọc field eForm, quy ra principal id, nối vào `step.approver` của step có uuid trong `listUuidStep`, `uniq` | có, giống hệt | chung | cơ chế tuỳ biến duy nhất ở v35 để lấy người từ phiếu |
| Quản lý trực tiếp | không tính | `workflow-loader.service.ts` ~227-269: `idDM = getDepartmentInfo(requester, requestedDepartment.code).directManager`; bỏ DM cũ rồi add lại (xử lý kiêm nhiệm) | [V4] | v35 rỗng nếu FE không điền |
| Trưởng đơn vị | không tính | loader ~270-305: `departmentId` của người trình khớp `requestedDepartment.code`, lấy `headOfDepartment` | [V4] | |
| Phó đơn vị, otherHODs, hodLevel, requester | không tính | loader ~306-419 | [V4] | |
| Theo trường eForm (`customField`) | không tính | `ConvertionData` + `handleGetPrincipalsEform`: lấy user/phòng ban trong `eformData[fieldNameCustom]` rồi quy ra manager/HOD/bản thân | [V4] | |
| Cấp trên (`upline`) | không tính | loader ~420-486: lấy approver bước TRƯỚC; mỗi người tìm `departmentInfo` khớp đơn vị đã chọn hoặc `requestedDepartment.id`, lấy `directManager`; fallback `user.directManager.principal` | [V4] | cấp trên của người duyệt bước trước, không phải của người trình |
| Rule theo điều kiện | không có | `startWorkflow` ~409-424 và `approveWorkflow` ~527-545: nếu `approverType==='rule'` thì lọc `rulesSelectApprover` bằng `evaluateRule`, rồi `resolveRuleApprovers` | [V4] | xem mục điều kiện |
| Loại trùng | v35: chỉ `uniq` khi nối additional approver | loader: `uniq(approver)`, `uniqBy(approverWithDepInfos,'id')`; rule service: `dedupeUserOverlappingWithGroup` (bỏ user lẻ nếu user đó là thành viên group cũng có mặt); `removeDuplicateSteps` | [V4] | |
| Loại người nghỉ / không active | không thấy | không thấy (chỉ lọc `deleted: {$ne:true}` khi load principal) | chung / [?] | grep `isActive\|inactive\|isLocked` trong các file trên rỗng. `on-leave.service.ts` (chỉ v4) chỉ quản lý số ngày phép (import Excel), không thấy nó dùng để thay người duyệt **[?]** |
| Rỗng người duyệt | `tasks = approver?.map(...)`, rỗng thì không tạo task; bước "treo" | `skipWhenNoHandler && isEmpty(item.approver)` → `removeStep` (đánh lại `stepWorkflow`); app setting `ALLOW_EMPTY_APPROVER_FROM_STEP2` + `needRepickApprover` → người duyệt bước trước phải chọn lại, thiếu thì `throw new Error('Cần chọn lại người approver')` | [V4] | v35 có thể kẹt phiếu |
| Trùng người trình | không có | `skipWhenDuplicateRequester` + `approver.includes(requester.principal.id)` → bỏ cả bước; `autoApproveWhenApproverIsRequester` → sau khi tạo task đầu, nếu người duyệt = người trình và `allApproverInCurrStep.length===1` thì tự `approveWorkflow` (outcome `AUTO_APPROVED`) | [V4] | |
| Trùng người giữa các bước | chỉ có app setting `AUTO_APPROVE_DUPLICATED_TASK` (task bước sau tạo ra nhưng COMPLETED/AUTO_APPROVED nếu người đó đã duyệt cùng round); có ở cả hai bên | thêm `removeDuplicateSteps` (`skipWhenDuplicate`): duyệt từ bước CUỐI về đầu, người nào đã xuất hiện ở bước sau (cũng bật skip) bị bỏ khỏi bước trước; bước hết người bị xoá | [V4] | v4 giữ lượt duyệt ở bước cuối |
| Thứ tự | `approver` theo thứ tự mảng | loader đặt người theo vai trò lên đầu `approverWithDepInfos` (`concat([{...}], cũ)`), `approver` nối cuối | [V4] | thứ tự hiển thị có thể khác |
| Due date mỗi người | `getDuedate(approver, step.dueDate)` | giống, thêm tham số `customStartTime`, `listTimeRangeUsed` | [V4] | |
| Check quyền thực hiện task | `checkApprover`: principal của user, group chứa user, hoặc checker | thêm `c4`: `canAccessAny([AdminRFA])`; `checkAuthor` thêm `isSystemAdmin` | [V4] | admin v4 thao tác thay được |
| Lọc BƯỚC theo người trình/đơn vị | không có ở backend | `getWFRuleSettingByReq` c1..c5: `usedByDepartments` khớp `requestedDepartment.code`, `usedByUserOrGroup` khớp user/group, `dontUsedByUserOrGroup` loại trừ; rồi đánh lại `stepWorkflow` | [V4] | |

Code v35 (tạo task chỉ từ `approver` lưu sẵn), `workflow-start.service.ts`:
```ts
const tasks = listStep[0].approver?.map((principal: string, index: number) => ({
  uuid: listStep[0].uuid, approver: principal,
  selectedDepartment: listStep[0].approverWithDepInfos?.find((a) => a.id === principal)?.selectedDepartment,
  allApproverInCurrStep: listStep[0].approver, originApprover: principal, ... }));
```
Code v4, cùng chỗ, thêm nhánh rule:
```ts
let approver = step.approver;
if (step?.rulesSelectApprover && step?.approverType === 'rule') {
  const matchedRules = step.rulesSelectApprover.filter((rule) => evaluateRule(rule, request, listEform, parser));
  if (matchedRules && matchedRules.length > 0) {
    approver = await this.wfApproveService.resolveRuleApprovers(matchedRules, request as RequestEntity, listEform?.[0]?.dataEform);
  }
}
const tasks = approver?.map(...)
```
Không rule nào khớp thì `approver` giữ nguyên `step.approver`. Riêng `approveWorkflow`, biến `needUpdate = true` nằm ngoài `if (matchedRules.length)`, nên vẫn gọi `handleChaneApprover` nếu `approver?.length`.

Code v4 bỏ bước (`workflow-start.service.ts` ~315-327):
```ts
listStep = this.removeDuplicateSteps(listStep);
map(listStep, (item) => {
  if (item.skipWhenNoHandler && isEmpty(item.approver)) listStep = compact(this.removeStep(item.uuid, listStep));
  if (item.skipWhenDuplicateRequester && item.approver?.includes(request?.requester?.principal?.id ...))
    listStep = compact(this.removeStep(item.uuid, listStep));
});
```
`skipWhenDuplicateRequester` bỏ nguyên bước nếu người trình nằm trong `approver`, kể cả khi bước còn người khác. `autoApproveWhenApproverIsRequester` chỉ tự duyệt khi bước có đúng một người.

Code v4 `upline` trong loader:
```ts
if (sConfig.upline && stepConfigResult[sIdx - 1]) {
  const approversPrevStep = uniqBy([...principalsResult, ...principalsEform].filter(p => stepConfigResult[sIdx-1].approver?.includes(p.id)), 'id');
  // department = a.user?.departmentInfo?.find(d => d.departmentId === selectedDepartment?.departmentId || d.departmentId === request.requestedDepartment?.id)
  // principalService.findOne({ user: { $in: compact([department.directManager]) } }) ; nếu không có: a.user?.directManager?.principal
```
Rule engine (`workflow-rule-approver.service.ts`) hiểu `upline` khác: `getParentDepartmentManager` cắt `requestedDepartment.code` bỏ đoạn cuối (`split('.').slice(0,-1)`) rồi lấy `headOfDepartment` của phòng ban cha. Tức "Cấp trên" trong rule = người đứng đầu phòng ban cha của đơn vị yêu cầu; trong loader = quản lý trực tiếp của người duyệt bước trước.

### Uỷ quyền và người thay thế

Cả hai bên cùng cách: `workflow.service.ts#getUserApprovableIds(userId, requestTypeId?, settingId?)` trả `[principalId, ...principal của các group chứa user, ...delegatorIds]`, với `delegatorIds = delegationService.getDelegatorsOf(principalId, requestTypeId, settingId)`. Logic giống nhau (v4 đổi `paginate` thành `findAll`).

- Uỷ quyền không sinh task mới và không đổi `approver` của task. Task vẫn gán cho người gốc; người được uỷ quyền thấy và thao tác nhờ `getDelegatorsOf` (danh sách principal gốc họ được thay) và `checkDelegation` (`delegatedApprovers: currentUser.dbUser.id`, `originalApprover ∈ approvalUserIds`, `fromDate <= now`, `toDate >= now` hoặc không có `toDate`).
- Chuỗi uỷ quyền: không đệ quy (`getDelegatorsOf` chỉ đi 1 bước). A uỷ quyền B, B uỷ quyền C thì C không thay được A. Hai bên như nhau.
- Hiệu lực thời gian (`getValidSettings`): bỏ setting `deleted`, `fromDate` còn ở tương lai, `toDate` đã qua. Hai bên như nhau.
- **[V4]** Khác biệt `||` / `&&`:
```ts
// v35
return checkForType || checkForSetting;
// v4
return checkForType && checkForSetting;
```
`checkForType=false` nếu setting giới hạn `requestTypes` mà `forRequestType` không nằm trong đó; `checkForSetting=false` nếu setting giới hạn `workflows` mà `forWorkflowSetting` không nằm trong đó. Ví dụ 1: uỷ quyền chỉ giới hạn `workflows=[W1]` (`requestTypes` rỗng), xét phiếu thuộc W2: `checkForSetting=false`, `checkForType=true`, v35 ra `true` (uỷ quyền vẫn hiệu lực cho W2), v4 ra `false`. Ví dụ 2: giới hạn `requestTypes=[T1]` và `workflows=[W1]`, phiếu T2/W1: v35 `false||true = true`, v4 `false`.
- Điểm chung (cả hai bên đều chưa đúng hoàn toàn): `getSettingsOfOriginal` gọi `getValidSettings(settings, forRequestType)` không truyền workflow nên `getDelegatedOf` chỉ lọc theo loại phiếu.
- **[V4]** v4 viết lại phần break quyền SharePoint khi tạo uỷ quyền (nhóm theo `siteContentUrl`, batch, cache `SPRest`), `sendEmailDelegation` không còn `await`. Không ảnh hưởng ai là người được uỷ quyền.
- "Người thay thế khi nghỉ phép": không có cơ chế tự thay ở cả hai bên theo code đã đọc. `on-leave` (chỉ v4) lưu số ngày phép còn lại theo tháng và import Excel; chưa thấy được gọi trong luồng tính người duyệt **[?]**.

### Đổi người duyệt khi phiếu đang chạy

Các hàm cùng tên ở hai bên (`workflow-approver-and-step.service.ts`): `addApprovers`, `changeApprover`, `removeApprover`, `addCheckerSupervisor`, `changeChecker`, `addSteps`, `removeSteps`; v4 thêm `copyStep`.

| Thao tác | v35 | v4 | Nhãn | Hệ quả |
|---|---|---|---|---|
| `addApprovers`: xác định bước "đang chạy" | `isStepActive = count(task của step, chưa xoá) > 0` (kể cả bước đã xong), tạo task IN_PROGRESS | `isStepActive` = task `in-progress` đầu tiên của workflow có `step === stepIndex` | [V4] | v35 thêm người vào bước đã hoàn tất vẫn sinh task mới |
| `addApprovers`: ghi vào config | luôn nối `approver = [...old, ...new]` | nếu `needRepickApprover` thì thay hẳn bằng danh sách mới rồi `needRepickApprover=false`; đồng bộ sang các bước có `copyApproverOfStep === uuid` và `stepWorkflow` lớn hơn | [V4] | |
| Thư ký | không | `stepAddSecretaries`: lấy `user.secretaries` của người mới, nối vào các bước `uuid ∈ stepAddSecretaries` và `stepWorkflow >= bước hiện tại`; bước đang chạy thì tạo luôn task cho thư ký (`dueDate: step.dueDate`) | [V4] | |
| `changeApprover` | thay `approver`/`approverWithDepInfos` trong config; bước đã có task thì `updateOne(oldTaskId, {approver, selectedDepartment, originApprover})` (đổi người trên task cũ, không tạo task mới) | giống v35, thêm `needRepickApprover=false`, đồng bộ `copyApproverOfStep`, tham số `skipSendMail` | [V4] | |
| `removeApprover` | loại khỏi config, `softDelete` task; `viewers = uniq(approver của mọi step trong config hiện tại)` | `viewers` = approver config hiện tại + mọi approver từng có task trong phiếu | [V4] | v35: người bị xoá mất quyền xem; v4 giữ |
| `removeSteps` | viewers chỉ từ config | gộp thêm approver của các task đã có | [V4] | |
| `addSteps 'above'` | chỉ chèn step vào config và đẩy `stepWorkflow`; không đụng task đang chạy | nếu workflow `IN_PROGRESS` và bước hiện tại có task (`IN_PROGRESS/DRAFT/PENDING`): `softDelete` task bước bị đẩy xuống, tạo task cho bước mới chèn (`newStepConfig.approver`) | [V4] | v35: bước chèn mới chờ đến khi bước hiện tại duyệt xong; v4 chuyển ngay |
| `copyApproverOfStep` | không có | khi người duyệt bước A đổi (add/change/remove/`handleChaneApprover`), các bước sau có `copyApproverOfStep===A.uuid` bị gán lại `approver`, `approvers`, `approverWithDepInfos`, `needRepickApprover` | [V4] | |
| `changeChecker` | đổi `task.checker`, `request.checkers`, `extraConfig.checkers`, gửi mail; từ 2026-11-18 gọi `breakPermissionAfterAddTask([newCheckerId])` | giống, nhưng không gọi `breakPermissionAfterAddTask` | [DOJI] (`098050283b`) | v4 để FE gọi `POST /workflow/break-permissions-after-add-task` riêng |
| Phân quyền xem sau add/change approver, add checker | v35 sau 2026-11-18 tự gọi `breakPermissionAfterAddTask` trong `addApprovers`, `changeApprover(newApproversId)`, `addCheckerSupervisor(userCanSee)`, `changeChecker` | v4 đã gọi ở `addApprovers` (dòng ~420), `changeApprover` nếu có `newApproversId` (~629), `addCheckerSupervisor` với `userCanSee` (~1052); `changeChecker` không gọi | [DOJI] / [V4] | chênh lệch chỉ ở `changeChecker`; chưa rõ ai làm trước **[?]** |
| `viewers` khi thêm | `[...request.viewers, ...id mới]` | giống | chung | người mới được xem; quyền SharePoint do `break...` xử lý |
| `upcomingApprovers` | `addApprovers` v35 gọi `getUpcomingApproverIds` | chưa thấy trong `addApprovers` v4 | [?] | |
| Mail khi xoá approver | **[DOJI]** `cfd16f15f3` (2024-10-08) thêm mail `TASK_REMOVE_APPROVE` cho người bị xoá nếu task đang IN_PROGRESS | v4rfa cũng có tương đương | [DOJI] | |

### Trường hợp cùng cấu hình nhưng kết quả khác nhau

| # | Cấu hình bước | v35 ra | v4 ra | Nhãn |
|---|---|---|---|---|
| 1 | `directManager=true`, `approver=[]` | không tạo task | task cho quản lý trực tiếp của người trình theo `requestedDepartment` (qua `load-workflow-task`/loader; chưa chắc `startWorkflow` tự gọi loader, xem phần chưa chắc) | [V4] |
| 2 | `headOfDepartment=true` | rỗng | trưởng đơn vị của phòng người trình khớp `requestedDepartment` | [V4] |
| 3 | `approverType='rule'` + `rulesSelectApprover` | bỏ qua (dùng `approver`) | tính theo rule khớp | [V4] |
| 4 | `skipWhenNoHandler=true`, `approver=[]` | bước treo | bước bị xoá khỏi `listStep` | [V4] |
| 5 | `skipWhenDuplicateRequester=true`, người trình có trong `approver` | tạo task cho người trình | bỏ cả bước | [V4] |
| 6 | `autoApproveWhenApproverIsRequester=true`, bước 1 chỉ có người trình | người trình tự bấm duyệt | tự duyệt, outcome `AUTO_APPROVED` | [V4] |
| 7 | Cùng người ở bước 2 và 4 | tạo task cả hai; nếu app setting `AUTO_APPROVE_DUPLICATED_TASK=true` thì task bước 4 tự `AUTO_APPROVED` | nếu `skipWhenDuplicate` bật ở cả hai bước thì người đó bị bỏ khỏi bước 2 (hoặc bước 2 bị xoá nếu hết người); vẫn có auto-approve như v35 | [V4] |
| 8 | Uỷ quyền giới hạn `workflows=[W1]`, phiếu thuộc W2 | có hiệu lực (do `||`) | không (`&&`) | [V4] |
| 9 | `addApprovers` vào bước đã hoàn tất | sinh task IN_PROGRESS mới | không | [V4] |
| 10 | `addSteps 'above'` khi đang ở bước k | task bước k giữ nguyên, bước mới chờ | task bước k bị xoá, bước mới có task ngay | [V4] |
| 11 | `upline` trong step vs trong rule | (không có) | step: QL trực tiếp của người duyệt bước trước. rule: người đứng đầu phòng ban cha của `requestedDepartment` | [V4] (một cờ, hai nghĩa) |
| 12 | `hodLevel=n` | không hỗ trợ | HOD phòng cùng cấp theo `getDeptSameLvlByDeptNlevel(requestedDepartment, n)` | [V4] |
| 13 | Điều kiện rule | v35 chỉ có rule chọn QUY TRÌNH | xem mục dưới | [V4] |

Điều kiện / rule:
- v35 (`workflow-rule.service.ts#getMatchedRules`): rule chọn QUY TRÌNH. `conditionDefault` đánh giá bằng `expr-eval` với `payload`; mỗi `conditionEforms` AND vào kết quả (`result = result && ...`), eForm không có dữ liệu thì bỏ qua điều kiện đó; lỗi evaluate văng exception.
- v4 `getMatchedRules`: giữ cấu trúc, thêm `try/catch` (lỗi coi là không khớp), lọc theo `idWfSetting`; ở nhánh `isCheckPnl` chỉ lấy rule của `payload.request.requestType` (v35 lấy rule của mọi loại phiếu thuộc `pnl` hiện tại).
- v4 `evaluateRule` (cho `rulesSelectApprover`, `workflow/type.ts`): chỉ xét `condition.conditionEforms` (không xét `conditionDefault`); `data = {...dataEform, request}` nên rule đọc được `data.request.*`; với mỗi `conditionEforms[i]` duyệt các eForm của phiếu, dừng khi đúng; nhưng `result` bị GÁN lại ở mỗi điều kiện nên kết quả cuối thực chất là điều kiện CUỐI CÙNG (không phải AND/OR như v35). `conditionEforms` rỗng thì trả `false`. Đây là hành vi quan sát từ code, chưa xác nhận có chủ ý **[?]**. Parser thêm `extractIds`, `isSame`, `isBefore`, `isAfter`, `dayjs`.

Lệch nội bộ giữa hai đường code v4 (cùng cấu hình, đường khác nhau cho kết quả khác):
- `headOfDepartment` trong `loader.loadPrincipalsForRule` nạp HOD của mọi phòng ban của người trình (`requesterDeps.map(rd => rd.headOfDepartment?.id)`), còn `workflow-rule-approver.service.ts#loadPrincipalsForRule` chỉ lấy HOD phòng khớp `requestedDepartment` (comment "giống FE"). Người kiêm nhiệm nhiều phòng nhận số HOD khác nhau tuỳ đường. Bước chọn cuối trong loader lại lọc theo đúng phòng, nên kết quả cuối thường giống, nhưng chưa kiểm hết **[?]**.
- Bộ lọc `principals`: loader dùng `principals.some((p) => p.id !== ap)`, rule service dùng `principals.every(...)`. Hai nơi gọi hiện truyền `[]`/undefined nên chưa thấy ảnh hưởng thực tế **[?]**.
- Với field phòng ban: rule service ghi "Quản lý phòng ban = `headOfDepartment`, Trưởng phòng ban = `viceHeadOfDepartment`"; `ConvertionData` cũng map như vậy (`departmentManagerByCustomField` → `headOfDepartment`, `headOfDepartmentByCustomField` → `viceHeadOfDepartment`), trong khi `loader.handleGetPrincipalsEform` đẩy cả vice lẫn head vào danh sách tìm cho cả hai cờ. Tên cờ "headOfDepartmentByCustomField" ra phó đơn vị, dễ gây hiểu nhầm; cần nghiệp vụ xác nhận.

### Doji đã sửa gì

Lọc `git log --since=2024-10-08` trên deploy/doji, các đường `workflow/`, `workflow-rule/`, `workflow-setting/`, `workflow-delegation-setting/`, `workflow-permission/01.core`:
- `cfd16f15f3` 2024-10-08: mail khi xoá người phê duyệt, sửa `workflow-approver-and-step.service.ts`. **[DOJI]**
- `8d38c20284` 2025-03-15 (Ticket 90736), `f9a3b9a2a3` 2025-03-21, `43c781b0f0` và `3b6facc8f3` 2025-08-07 (96943 recall, 96942 thiết lập chuyển bước), `3562825944` 2025-08-14 (97311): recall phê duyệt và lỗi chuyển bước, không đổi cách tính người duyệt. v35 có `workflow-recall.service.ts`, v4 có `workflow-revoke.service.ts` (khác nhau). **[DOJI]**
- `647bf1c696` 2025-05-19: lỗi khi huỷ phiếu. **[DOJI]**
- `098050283b` và `c4ed6fc208` 2026-11-18 (Task 118030 "Đưa các api xử lý quy trình RFA về 1 API"): thêm `runPostActions`, `rfaRelatedItemsId` cho `startWorkflow`/`restartWorkflow`; thêm `userCanSee`/`newApproversId` cho add/change approver/checker để backend tự `breakPermissionAfterAddTask` và gửi mail; thêm `workflow/type.ts` 33 dòng ở v35. Không đổi cách xác định người duyệt. **[DOJI]**
- Không có commit Doji nào chạm `workflow-permission/01.core` (entity cấu hình bước), `workflow-delegation-setting`, `workflow-rule`, `workflow-setting` kể từ 2024-10-08. Mọi khác biệt về người duyệt (loader, rule, cờ bước, `||`→`&&`) là **[V4]**, không phải Doji sửa.
- `LIST_ADDITIONAL_APPROVER` có ở cả hai; chưa kiểm lịch sử trước 2024-10-08 **[?]**.

### Chưa chắc / chưa đọc

- Không đọc code FE. FE v35 tính `approver[]` ra sao (từ `directManager`, ...) chưa kiểm chứng; kết luận "v35 backend không tính" chỉ dựa trên backend.
- Chưa xác nhận trong v4 `startWorkflow` có tự gọi `loadWorkflowTask`/loader hay chỉ FE gọi endpoint `load-workflow-task` rồi lưu `approver`. Đã thấy `approveWorkflow` v4 gọi `loadWorkflowTask` cho `selfByCustomField`, và `request-integration.service.ts` gọi nó; `startWorkflow` thì chỉ thấy nhánh rule.
- Chưa đọc hết `ConvertionData` và `handleGetPrincipalsEform` cho `departmentManagerByCustomField`, `headOfDepartmentByCustomField`, `selfByCustomField` đến từng nhánh (đã đọc `directManager`, `headOfDepartment`, `viceHeadOfDepartment`, `requester`, `hodLevelUserId`).
- Chưa đọc `workflow-skip/return/reject` (chọn lại người khi trả lại/trình lại). `restartWorkflow` v4 (~dòng 906-912) chỉ thấy gọi `removeDuplicateSteps` + `skipWhen*` giống `startWorkflow`; `restartWorkflow` v35 chưa đọc kỹ.
- Chưa kiểm `apps/*` ngoài `libs/rfa`; chưa kiểm `limitApproverByRole`, `approvalDepartments` có dùng ở FE không.
- `isLimitApproverNo/min/maxNumberPeople`: chỉ thấy khai báo, chưa thấy backend kiểm tra số lượng.
- Chưa kiểm tầng `principalService.findAll` có tự lọc người không active hay không.
- "Một trong nhiều / tất cả" duyệt (`checkPassStepByPercent`, `approvalMode`) chưa đọc.


---

## Chọn / hiển thị người duyệt (frontend)

Quy ước đường dẫn: `V35` = `D:\temp7\ngo-frontend\01.libs\01.rfa\src` (core: `...\01.libs\01.core\src`); `V4` = `D:\temp7\v4\frontend-rfa\01.libs\01.rfa\src` (core: `D:\temp7\v4\frontend-core\src`). `rfa-detail-new` (v35) = `rfa-detail` (v4).
Nhãn: **[DOJI]** = commit deploy/doji từ 2024-10-08; **[V4]** = chỉ có ở v4; **[?]** = chưa chắc.

### Tóm tắt

- **[V4]** Chỉ v4 có cơ chế "chọn lại người duyệt khi phê duyệt": `needRepickApprover`, ô `repickApprover` trong popup Phê duyệt, setting `ALLOW_EMPTY_APPROVER_FROM_STEP2`, cờ bước `needToReselectApprover`, `PRINCIPAL_ID_N/A`. v35 không có chữ nào trong số này (grep = 0 file). v4 gửi `approvers[]` và `stepApproved` lên API `approve`; BE v4 ném lỗi `'Cần chọn lại người approver'` nếu bước kế bật `needRepickApprover` mà không có `approvers`. FE v35 không gửi các field này.
- **[V4]** v4 có cấu hình người duyệt theo quy tắc (`approverType: 'fixed'|'rule'`, `rulesSelectApprover`, `copyApproverOfStep`, `approvalDepartments` "Trưởng đơn vị của", `stepJumpRules`). v35 không có (grep = 0).
- **[DOJI]** Chỉ v35: nút "Chọn nhóm / Chọn người" trong gợi ý PeoplePicker (commit `05f0a95967`, 18/10/2024), bật bằng setting `SHOW_BTN_IN_SUGGESTION_GROUP_PEOPLE_PICKER` + prop `canSelectAllUsersInGroup`; nút "Thêm toàn bộ" trong cây tổ chức bật bằng `ENABLE_GET_ALL_USER_ORG_CHART_BTN`; prop `showAllOrgchart`. v4 viết lại PeoplePicker (2122 dòng so với 989), không còn đọc 3 cờ/prop trên; thay bằng `UserInGroupPicker`, `canSelectUsersInGroupSetting`, `ENABLE_CHECKBOX_PEOPLE_PICKER`, `COUNT_WARNING_SELECT_ALL_USER_IN_GROUP`, `departmentCodes`, `blackListUsers`.
- **[DOJI] vs [V4]** Thu hồi ("Phê duyệt lại"): v35 dùng `RFARecallModal`, bật bằng setting toàn cục `RFA_SHOW_RECALL_BUTTON`, gọi `POST recall-workflow`; v4 dùng `RFARevokeModal`, bật theo quyền từng bước `runningRevokeCurrentTaskMode`, gọi `POST revoke-workflow`. BE v4 chỉ có `/revoke-workflow`, BE v35 chỉ có `/recall-workflow` (đã grep controller hai bên). Ghép chéo FE-BE là 404.
- **[V4]** Khi phiếu đang chạy: cả hai có thêm bước trên/dưới và xoá bước; chỉ v4 có "Nhân bản bước" (`runningCopyStep`, `workflowService.copyStep` -> `POST copy-step`).
- **[DOJI]** Ai cắt quyền (break permission): sau Task 118030 (18/11/2026, commit `92173887cd`) FE v35 bỏ các `breakPermissionAfter*` trong `WorkflowActionModal` (approve/reject/return/skip/decision/requestToChange/resume/support/addApprover/changeApprover/addChecker/changeChecker/changeRequester) và trong luồng trình; BE tự làm. FE v4 vẫn gọi: `breakPermissionAfterAddTask` khi changeChecker, `breakPermissionAfterStartWorkflow` khi trình/trình lại, `breakPermissionAfterActionWorkflow` ở ký số/đóng dấu. [?] chưa đọc BE v4 để chắc add/change approver có tự cắt quyền (FE v4 không gọi).
- Hiển thị "Duyệt thay" (uỷ quyền) giống nhau ở hai bên (cùng setting `SHOW_ORIGIN_APPROVER_WORKFLOW_STAGE`); v4 thêm nhánh task tự huỷ do uỷ quyền, ẩn người giữ chỗ `principalIdNa`; v35 (Doji) thêm hiển thị mô tả recall.

### Chọn người duyệt khi trình

Người trình chọn người duyệt trong modal cấu hình quy trình của phiếu: `V35/pages/08.workflow-config/02.WorkflowConfigStep.tsx` gọi `03.1.WorkflowConfigStepPO.tsx` (một `PeoplePicker` cho mỗi bước, field `approver-<uuid>`). Bấm "Trình" chạy `submitWorkflow` trong `00.RFADetail.tsx`, qua `validatorStepConfig`, rồi `workflowActionsService.startWorkflow(requestId, rfaRelatedItemsId)`.

| Thành phần / bước | v35 | v4 | Nhãn | Hệ quả |
|---|---|---|---|---|
| PeoplePicker của bước (`03.1...StepPO`) | `multiple`; `type=User` nếu `disabledUserPickGroup`; `departmentCode` = lv1 nếu loại phiếu thuộc `CODE_RQ_TYPE_ONLY_SELECT_IN_LV1`; `dataSource=usersOrGroupsChosenSubmitWF`; `canSelectAllUsersInGroup` (V35 `03.1...:114`) | Như v35, thêm `canSelectUsersInGroupSetting`, chọn `approverType` fixed/rule, "Trưởng đơn vị của" (`ENABLE_APPROVAL_DEPARTMENTS_IN_WORKFLOW_TAB`), `needToReselectApprover`, min/max người | [V4] | v4 cho người duyệt động theo biểu mẫu/quy tắc; v35 chỉ cố định hoặc tự chọn |
| Giới hạn số người | `minNumberPeople`/`maxNumberPeople` kiểm tra trong `validatorStepConfig` (V35 `00.RFADetail.tsx:1965-1990`) | Giống, thêm tham số `disableMessage` | cả hai | Cùng quy tắc; v4 gọi validate im lặng để dò bước cần chọn lại |
| Bắt buộc có người | Bước rỗng (không `hiddenStepWhenCreateRequest`, không được "additional approver" từ eform) thì báo `submit_error_empty_approver` và chặn gửi | Giống. Nếu `ALLOW_EMPTY_APPROVER_FROM_STEP2` bật: bước >1 có `needToReselectApprover` mà rỗng được điền `PRINCIPAL_ID_N/A` (hoặc chính người trình) và gắn `needRepickApprover=true` (V4 `00.RFADetail.tsx:2482-2500`) | [V4] | v4 cho trình khi bước sau chưa có người; v35 chặn |
| Loại trừ / user không hợp lệ | Chỉ lọc principal đã xoá (`deleted`) trước khi đếm. Không loại người trình | Giống | cả hai | UI không chặn "người trình tự duyệt"; xử lý trùng nằm ở BE (`AUTO_APPROVE_DUPLICATED_TASK`) [?] |
| Payload trình | `startWorkflow(requestId, rfaRelatedItemsId)`; người duyệt lưu trong `workflow.config[].steps[].approver` (+ `approverWithDepInfos` cho kiêm nhiệm) qua `saveWorkflow` | Giống, thêm trong cấu hình bước: `needRepickApprover`, `approvers`, `copyApproverOfStep`, `approverType`, `rulesSelectApprover` | [V4] | BE v4 đọc thêm các field này; BE v35 không biết chúng |
| Popup Phê duyệt (bước sau cần chọn lại) | Không có | `Form.Item name="repickApprover"` + `PeoplePicker multiple pickJobTile hideSelectDpm dataSource=step.usersOrGroupsChosenSubmitWF`, bắt buộc, chỉ hiện khi bước kế (hoặc bước đích theo jump) có `needRepickApprover` (V4 `WorkflowActionModal.tsx:3431-3495`) | [V4] | FE v35 trên BE v4 gặp lỗi "Cần chọn lại người approver" nếu bước kế bật cờ |
| Payload `approve` | `approveWorkflow(taskId, comment, autoApprove, selectedDepartment, dataEform, requestId, sendMailByTemplate, updateReferrers, shareOutside)` | Thêm 3 tham số cuối: `approvers: {id, selectedDepartment}[]`, `createDms`, `stepApproved` (V4 `workflow-actions-service.ts:104-135`) | [V4] | BE v4 nhận `approvers`, `createDms`, `stepApproved`; v35 không gửi nên mất khả năng chọn lại/chọn bước nhảy |
| Payload `return`/`restart`/`skip`/`requestToChange` | v35 có `requestTaskAttachments` (requestToChange), `shareOutside` (skip) | v4 có `stepReturn`, `listUuidStepJump`, `restartWfReqAutoCancel`, `requestToChangeDuedate` | [V4]/[DOJI] | Hợp đồng API khác nhau |
| Gợi ý "chọn nhóm / chọn người" | Có (cần setting + prop) | Không đọc setting; `UserInGroupPicker` trong `Avatar` | [DOJI] | Xem mục Cờ cấu hình |

### Hiển thị người duyệt

Nguồn dữ liệu: `workflow.tasks` (kèm `approver`, `completedBy`, `originApprover`, `checker`, `selectedDepartment`, `action[]`) và `workflow.config[].steps`. Hiển thị ở `V35/pages/09.workflow-stage/99.WorkflowStage.tsx` và `01.WorkflowStageDetailTask.tsx` (tab Tổng quan/timeline); danh sách `RFAList.tsx` hiện `record.currentStep?.approvers`.

- Người thực hiện (`actCompletedBy`): giống hai bên: `status==COMPLETED && checker ? approver||completedBy : completedBy||approver`, kèm `selectedDepartment` (phòng ban kiêm nhiệm). v35 `99.WorkflowStage.tsx:982`, v4 `:1624`.
- Uỷ quyền: cả hai hiển thị "(Duyệt thay <người gốc>)" khi task `COMPLETED`, `originApprover.id` khác người thực hiện, và setting `SHOW_ORIGIN_APPROVER_WORKFLOW_STAGE` bật.
- **[V4]** Task tự huỷ do uỷ quyền (`outcome == AUTO_CANCELED`, `originApprover` khác người thực hiện): v4 hiển thị người gốc (`isCancelledAndAuthority`, V4 `99.WorkflowStage.tsx:1641-1710`). v35 không có nhánh này.
- **[V4]** Người giữ chỗ `PRINCIPAL_ID_N/A` (`principalIdNa`) bị ẩn; bước nháp có `needRepickApprover` không hiện dòng "Assigned to" (`01.WorkflowStageDetailTask.tsx:313`, `99.WorkflowStage.tsx:1704`). v35 không có khái niệm này.
- **[DOJI]** Task `IN_PROGRESS` mà hành động cuối là `RECALL_TASK`: v35 hiện mô tả của lần recall (commit `892a446c50`, 16/08/2025, `99.WorkflowStage.tsx:~996`). v4 không có (grep `RECALL_TASK` = 0 trong `99.WorkflowStage.tsx` v4).
- **[DOJI]** `c03fe380ec` (08/10/2024) và `7b4e2bed95` (07/08/2025) sửa `getTasksInStep` (lọc theo `modeBrief`, task `RETURNED` ở vòng khác) và `firstTask` cho task trả lại. Chưa so từng dòng với v4 [?].
- Trạng thái từng người (đã duyệt/đang chờ/nháp/huỷ/yêu cầu bổ sung): bảng màu và nhãn theo `TaskStatus`/`TaskOutcome` giống hệt (DRAFT `#8C8C8C`, PENDING `#FA8C16`...). Không thấy khác biệt.
- Thư ký/người thay thế: [?] không thấy khái niệm "thư ký" riêng trong các file stage; uỷ quyền thể hiện qua `originApprover`. Quản lý uỷ quyền nằm ở `pages/04.workflow-delegation` (chưa đọc sâu).
- Cột người duyệt hiện tại ở danh sách: v35 `RFAList.tsx:911` (`PeoplePicker ... readonly modeTags`); v4 thêm `02.rfa-listing-for-pm`. [?] chưa so từng dòng.

### Thêm/đổi người duyệt khi đang chạy

Nút addApprover và thêm/xoá/copy bước nằm ở tiêu đề bước (`99.WorkflowStage.tsx`); nút đổi người duyệt (`taskChangeApprover`) ở từng task (`01.WorkflowStageDetailTask.tsx`); addChecker/changeChecker ở `ActionBar.tsx`. Hiển thị theo quyền `wfRights.getPermissionMapForUid(uuid)`: `runningAddApprover`, `runningChangeApprover`, `runningAddChecker`, `runningChangeChecker`, `runningAddStepAbove/Bellow`, `runningRemoveStep`. Các lớp điều kiện `17.AddApprover*`, `19.ChangeApprover*`, `29.RunningChangeChecker*`, `76.*ConfigChangeApprover*` giống hệt hai bên (diff rỗng). Danh sách tên quyền hai bên chỉ khác 4 tên v4-only: `configCopyStepModeInvoke`, `configStepWhenReSubmit`, `runningCopyStep`, `runningRevokeCurrentTaskMode`.

| Hành động | v35 | v4 | Nhãn |
|---|---|---|---|
| Thêm người duyệt (`addApprover`) | `PeoplePicker multiple`, `exclude` = người đã có trong bước/vòng hiện tại, bắt buộc; `workflowService.addApprovers(wfId, [{id,selectedDepartment}], stepIndex, comment, selectedDepartment)` -> `POST add-approvers`; chỉ hiện khi `isLastRound` | Giống, thêm kiểm tra song song: lấy lại `request.workflow`, nếu số approver của bước khác bản đang xem thì báo "Tờ trình đã được người khác xử lý, vui lòng tải lại trang" (V4 `WorkflowActionModal.tsx:1611-1640`) | [V4] |
| Đổi người duyệt (`changeApprover`) | Chọn 1 người (`multiple=false`), `exclude=excludeUsersSameStep`; chặn trùng người cùng bước (`change-approver-duplicated`); `changeApprovers(..., newApproversId?)`, `newApproversId` chỉ gửi khi có `requestId` (thêm ở Task 118030) | Giống, luôn gửi `newApproversId` | [DOJI] |
| Đổi / thêm checker | `changeChecker(taskId, newCheckerId, description)` -> `POST change-checker`; `addCheckerSupervisor(..., userCanSee?)` (thêm `userCanSee` ở Task 118030). Chặn checker trùng người duyệt/supervisor | Giống; sau `changeChecker` FE tự gọi `breakPermissionAfterAddTask(requestId,[newChecker.id])` (V4 `WorkflowActionModal.tsx:1841`) | [DOJI]/[V4] khác ai cắt quyền |
| Thêm bước trên/dưới, xoá bước | Có (`workflowService.addSteps/removeSteps`) | Có | cả hai |
| Nhân bản bước | Không có | Quyền `runningCopyStep`, chỉ khi workflow `DRAFT/IN_PROGRESS`; `copyStep(workflowId, step, stepIdx)` -> `POST copy-step` | [V4] |
| Thu hồi | Nút hiện khi setting `RFA_SHOW_RECALL_BUTTON`, user đã duyệt bước trước, bước hiện tại chưa ai xử lý, không có task support/ping-pong (V35 `ActionBar.tsx:1196-1260`); `recall-workflow` | Hiện khi `runningRevokeCurrentTaskMode` + `RFARevokeModal.checkShowRevokeButton`; `revoke-workflow` | [DOJI] vs [V4] |
| Ai cắt quyền sau hành động | BE (từ 18/11/2026; FE vẫn gọi `breakPermissionAfterStartWorkflow` cho nhánh `cancelByJob`) | FE vẫn gọi: changeChecker, trình/trình lại, ký số, đóng dấu | [DOJI] |

Plan Doji ghi rủi ro triển khai: FE cũ + BE mới gửi mail 2 lần; FE mới + BE cũ không mail và không phân quyền (`.plans/PLAN-118030.md` trong commit `92173887cd`).

### Cờ cấu hình

| Cờ / prop | v35 | v4 | Tác dụng |
|---|---|---|---|
| `SHOW_BTN_IN_SUGGESTION_GROUP_PEOPLE_PICKER` | **[DOJI]** Đọc ở `PeoplePicker.tsx:207`; điều kiện `setting && canSelectAllUsersInGroup && multiple && !type` | Chỉ khai báo enum (`prepare-settings.ts:235`), PeoplePicker không đọc | v35: bấm nhóm trong gợi ý hiện 2 nút "Chọn nhóm" / "Chọn người" (thêm từng user của nhóm). v4: điều kiện chỉ `canSelectAllUsersInGroup && multiple && !type`, không phụ thuộc setting |
| `ENABLE_GET_ALL_USER_ORG_CHART_BTN` | Đọc ở `PeoplePickerOrgChartRender.tsx:93`, nút "Thêm toàn bộ" ở dòng 739 (`multiple && type==User`) | Chỉ khai báo, không đọc | Chọn tất cả user của phòng ban đang chọn |
| `showAllOrgchart` (prop) | Có: `false` thì cây chỉ hiện đơn vị của người dùng (hoặc gốc nếu system admin); `true` hiện từ gốc. RFA không truyền; chỉ module AM truyền `false` | Không còn | v4 thay bằng `departmentCodes`, `principalIds`, `currentUserDpmId` |
| `departmentCode` / `departmentCodes` | Chỉ `departmentCode` | **[V4]** thêm `departmentCodes` (nhiều đơn vị); WorkflowActionModal truyền `props.departmentCodes`; khi xin ý kiến dùng phòng ban kiêm nhiệm đã chọn của bước (`approverWithDepInfos`) | Lọc phạm vi chọn người |
| `canSelectUsersInGroupSetting`, `ENABLE_CHECKBOX_PEOPLE_PICKER`, `COUNT_WARNING_SELECT_ALL_USER_IN_GROUP` (mặc định 5), `NOT_SEARCH_GROUP_SYSTEM_CREATED`, `PEOPLE_PICKER_EXPAND_DEP_BY_PARENT_HIERARCHY`, `ENABLE_PEOPLEPICKER_RECENT_CACHE`, `blackListUsers`, `includeDeleted`, `maxCount` | Không có | **[V4]** | Chọn user trong nhóm qua modal checkbox + cảnh báo khi nhóm lớn, ẩn nhóm hệ thống tạo, gợi ý gần đây, danh sách đen |
| `DEFAULT_ACTION_TRIGGER_POPOVER_PEOPLE_PICKER` (click/hover), `MAIL_DOMAIN_HOSTING`, `TIME_OPEN_POPOVER_DEPARTMENT_PICKER` | Có (click/hover thêm ở `19134fa843`, 18/10/2024) | Có | Hành vi popover |
| `ALLOW_EMPTY_APPROVER_FROM_STEP2`, `PRINCIPAL_ID_N/A`, `UUIDS_STEPS` | Không | **[V4]** | Cho trình khi bước sau trống, người giữ chỗ, thành viên hội đồng bỏ phiếu (`getVotingBoardMember`) |
| `ENABLE_APPROVAL_DEPARTMENTS_IN_WORKFLOW_TAB` | Không | **[V4]** | Ô "Trưởng đơn vị của" trong cấu hình bước |
| `RFA_SHOW_RECALL_BUTTON` | **[DOJI]** Có | Không | Bật nút recall của v35 |
| `SHOW_ORIGIN_APPROVER_WORKFLOW_STAGE` | Có | Có | Hiện "Duyệt thay" |
| `RTC_AUTO_FILL_LAST_STEP_APPROVERS_AND_DISABLE_DISPLAY`, `ENABLE_REQUEST_TO_CANCEL_AUTO_FILL_SUPPORTER`, `requestType.cancelCanPickMutipleApprover` | Có | Có | Yêu cầu huỷ: tự điền người duyệt hay cho chọn nhiều |
| `disableSendEmail` | Chỉ là field của user (`core/services/user/user.ts:120`) và modal giới hạn thông báo; không ảnh hưởng chọn người duyệt | Không thấy dùng liên quan [?] | Chưa thấy liên quan |

### Trường hợp cho kết quả khác nhau

1. **Phiếu có bước sau cấu hình "chọn lại người duyệt"** (`needToReselectApprover` + `ALLOW_EMPTY_APPROVER_FROM_STEP2`). v4: trình được dù bước 2+ rỗng; popup Phê duyệt bước trước có ô "Chọn lại người phê duyệt" bắt buộc. v35: không có tính năng; bước trống bị chặn khi trình ("vui lòng điền đủ người duyệt vào các bước duyệt"). FE v35 + BE v4 với cấu hình đó: BE ném `Cần chọn lại người approver` vì FE không gửi `approvers` (`backend-rfa/.../workflow-approve.service.ts:185`).
2. **Phê duyệt có nhiều đường nhảy bước**: v4 gửi `stepApproved` (uuid bước hoặc `END_PROCESS`), popup có ô chọn bước; v35 không gửi nên BE dùng bước mặc định. Tương tự `stepReturn` khi trả lại.
3. **Nút "Phê duyệt lại"**: v35 hiện khi `RFA_SHOW_RECALL_BUTTON` bật; v4 chỉ hiện khi bước có quyền `runningRevokeCurrentTaskMode`. Cùng cấu hình hệ thống nhưng hiển thị khác; ghép chéo FE/BE gọi sai API.
4. **Chọn nhóm trong ô duyệt**: v35 mặc định chỉ thêm group; chỉ khi bật `SHOW_BTN_IN_SUGGESTION_GROUP_PEOPLE_PICKER` mới có "Chọn người". v4 không cần cờ; có modal checkbox chọn user trong nhóm và cảnh báo khi nhóm lớn hơn `COUNT_WARNING_SELECT_ALL_USER_IN_GROUP`.
5. **Thêm người duyệt khi hai người cùng thao tác**: v4 phát hiện số approver của bước đã đổi và yêu cầu tải lại; v35 cho gửi (BE xử lý, kết quả [?]).
6. **Task tự huỷ do uỷ quyền**: v4 hiện người gốc; v35 hiện theo `completedBy||approver`.
7. **Task nháp có người giữ chỗ**: v4 ẩn dòng "Assigned to"; v35 không có người giữ chỗ.
8. **Nhân bản bước**: chỉ v4.
9. **Đổi người duyệt / thêm checker và quyền xem phiếu**: v35 dựa BE cắt quyền (payload `newApproversId`, `userCanSee`); v4 FE tự gọi `break-permissions-after-add-task` cho changeChecker. Nếu BE v4 không cắt quyền cho add/change approver thì người mới có thể chưa mở được phiếu ngay [?].

### Doji đã sửa gì

45 commit đụng `01.libs/01.rfa` từ 2024-10-08. Liên quan người duyệt:

- `05f0a95967` (18/10/2024): thêm `canSelectAllUsersInGroup`, setting `SHOW_BTN_IN_SUGGESTION_GROUP_PEOPLE_PICKER`, nút "Chọn nhóm / Chọn người"; bật trong `03.1.WorkflowConfigStepPO.tsx`.
- `19134fa843` (18/10/2024): setting chọn click/hover cho popover PeoplePicker. `d0fffbf1fe`, `f74e8c2710`, `bfa23567fb`, `5990a43d79`: sửa avatar, cập nhật phòng ban cha, sai user trong cây tổ chức.
- `c03fe380ec` (08/10/2024), `7b4e2bed95` (07/08/2025): sửa hiển thị bước lặp "VP CEO" và bước chuyển bước trong `99.WorkflowStage.tsx`.
- `5cb6bdc999` (15/03/2025) cùng loạt `cca9742e52`, `a5e675606a`, `1513dd1254`, `575aaf3254`, `7a594df87c`, `d9af59f99c`, `1da2aea581`, `892a446c50`: tính năng recall phê duyệt (modal xác nhận, chặn khi đã có task support, chặn đồng thời, ẩn nút khi bước sau đã yêu cầu bổ sung, hiện mô tả recall ở tab Tổng quan). Đây là phiên bản tương đương "revoke" của v4 nhưng khác endpoint và khác điều kiện hiển thị.
- `92173887cd` (18/11/2026, Task 118030): gom API xử lý quy trình về 1 API; chuyển trách nhiệm cắt quyền và gửi mail sang BE; thêm `requestId`, `sendMailByTemplate`, `updateReferrers`, `shareOutside`, `newApproversId`, `userCanSee`. Plan tham chiếu "v35-1.1.16".
- `775f9d690d` (09/11/2026): tắt hiển thị hạn xử lý nhưng vẫn bắt nhập khi thêm mới (modal action, không đụng chọn người).
- Không commit Doji nào trong khoảng này thêm `needRepickApprover`, `approverType` hay `copyStep`: các tính năng đó chỉ có ở v4.

### Chưa chắc / chưa đọc

- [?] BE v4 có tự cắt quyền sau add/change approver hay không (chỉ đọc FE; FE v4 không gọi `breakPermissionAfterAddTask` cho hai action này).
- [?] Chưa so từng dòng `RFAMobileDetail` / `03.ButtonAction.tsx` (mobile).
- [?] Chưa đọc `04.workflow-delegation` và `06.setting/17.handover` (chỉ xác nhận `HandoverModal` dùng `handOverService.changeApprovers` ở cả hai; v4 có thêm `HandleListRequestModal`).
- [?] Chưa đọc chi tiết `UserInGroupPicker.tsx` và `useRecentPeoplePicker.ts` của v4; chỉ liệt kê prop/setting.
- [?] Không thấy khái niệm "thư ký" riêng ở FE.
- [?] Chưa chạy ứng dụng; kết luận dựa trên đọc code và diff.


---

## Ký số (backend)

Phạm vi đọc: v35 = `D:\temp7\ngo-backend` (libs/00.core, 00.core-service, 00.core-shared, rfa, jobs/rfa-jobs); v4 = `D:\temp7\v4\backend-core`, `backend-core-lib`, `backend-core-entity`, `backend-rfa`. Không đưa giá trị secret vào báo cáo, chỉ nêu file:dòng.

### Tóm tắt

- **[V4]** Ký số ở v4 là hệ thống nhiều nhà cung cấp (enum `TypeSign = cmc | vnpay | internal`, `backend-core-entity/libs/99.core-shared/src/consts/index.ts:151`). v35 chỉ có đúng 1 luồng: CMC (SOAP `esign.cmcts.net`) qua hàng đợi RabbitMQ, không có trường `type`.
- **[V4]** Hai luồng mới hoàn toàn: VNPay (đồng bộ, route `request-sign-vnpay/*`, `libs/rfa/.../request-sign-vnpay.service.ts`, ký xong gọi luôn `approveWorkflow`) và Internal (cert .pfx tự sinh bằng job `create-cert.job.ts` + service netcore ngoài). v35 không có cả hai.
- **[V4]** Tài khoản ký số mở rộng: `digi-sign-account` có `type`, `cert`, `digitalCertificates`, `department` (kiêm nhiệm), `active`, ảnh chữ ký trên chính account; thêm route `changePassSignAccount`, `create-digisign-internal-account`, `check-valid-digital-cert`, `get-positions-login-name`. Service từ 67 dòng (v35) lên 768 dòng (v4).
- **[V4] Lỗi nghiêm trọng**: `POST digi-sign-accounts/updateSignAccount` ở v4 không `await` `data.map(...)`, không `return`, rồi luôn `throw PermissionDenied` (kể cả admin) nên endpoint luôn trả 403 dù các `updateOne` có thể đã chạy ngầm; mật khẩu không được `encrypt`. v35 đúng (encrypt + return).
- **[V4]** Hợp đồng API vỡ: `digi-sign/sign` thành `digi-sign/sign/:type` (type bắt buộc); `updateSignAccount` đổi từ object sang mảng; `removeSignature`, `validSigns` có body mới (`appName`, `type`, `userIds`). FE v35 gọi BE v4 sẽ 404/400/403 ở hầu hết endpoint ký.
- **[DOJI]** Từ 2024-10-08 Doji chỉ có 1 commit liên quan ký số: `9b9bd633fc` (2025-03-17) bỏ `@Permissions(ManageUser)` khỏi `removeSignature`. Consumer ký số của v35 không đổi từ mốc tách.
- **[V4]** Export e-form: v4 tự sinh biến ảnh chữ ký `<stepUuid>_sign` + `requester_sign` (`request.service.ts:4306 generateImageSign`); v35 không có hàm này. `EXPORT_EFORM_MERGE_FIELD_CONFIG` (Ticket 91809) **không có trong code BE của cả hai bản** (xem phần "Chưa chắc").
- **[V4/bảo mật]** Cả hai: `encrypt/decrypt` chỉ là XOR với khóa hard-code (`00.core-shared/src/utils/crypt.ts:1`), không phải mã hóa thực. v4 thêm khóa hard-code tại `digi-sign-account.service.ts:350` và mật khẩu/serialNumber hard-code tại `jobs/rfa-jobs/.../digi-sign.service.ts:661-662`. v35 log nguyên SOAP template (kèm mật khẩu đã giải mã + PDF base64) ở `jobs/rfa-jobs/.../digi-sign.service.ts:220-221`; v4 đã bỏ log này.

### Các loại ký số: v35 vs v4

| Loại | v35 | v4 | Ghi chú |
|---|---|---|---|
| Chữ ký ảnh / chữ ký tay (user upload ảnh, lưu `user.signatures[]`, ghép ảnh thông tin `SIGNATURE_INFO_IMG` thành `fullInfoSignature`) | Có: `UserService.updateSignatures` (`user.service.ts:763`), `digi-sign-accounts/removeSignature`, `validSigns`; ảnh lưu SharePoint `UserSignatures` | Có, mở rộng: `updateSignatures` (`user.service.ts:1031`) ghi qua `fileService` theo `appName` (đa kho lưu trữ), thêm `type` vào chữ ký | Chỉ là ảnh; việc "ký" lên PDF đi qua một trong các loại dưới |
| CMC (esign.cmcts.net, SOAP `API_ESIGN_SERVER`, user/pass/đơn vị/vai trò) | Có, **URL hard-code http** tại `jobs/rfa-jobs/.../digi-sign.service.ts:219`; route `POST /digi-sign/sign` thành RabbitMQ | Có, `TypeSign.CMC`; URL lấy từ app setting `API_ESIGN_SERVER_CMC`, kiểm `isValidUrl` (`digi-sign.service.ts:203-213`); route `POST /digi-sign/sign/cmc`; thêm chế độ ký theo `loginName` (gọi `getPositions` của service netcore, `:317-351`, `signLoginNameCmc :1006`) | CMC là luồng duy nhất của v35 |
| VNPay (CSC v2: credentials/list, getChallenge, packages/signing, ký mobile) | Không | Có: `controllers/request-sign-vnpay` (`/list-credentials`, `/sign`, `/signing-user-info/:id`, `/signing`, `/challenge`, `/sign-mobile`) + `RequestSignVnPayService` (962 dòng) | Chỉ v4; đồng bộ, không qua RabbitMQ |
| Internal (cert .pfx nội bộ, service netcore qua `ENCRYPT_URL_DIGI_SIGN_PDF`) | Không | Có: job `CreateCert` (cron, cờ `ENABLE_INTERNAL_ACCOUNT`), `createDigisignInternalAccout`, nhánh `TypeSign.INTERNAL` trong consumer (`:576-712`) | Chỉ v4 |
| USB token / HSM / remote signing trực tiếp | Không thấy | Không thấy (VNPay là remote signing qua API CSC nhưng do dịch vụ ngoài thực hiện) | **[?]** không đọc được mã dịch vụ netcore |
| Viettel / FPT / VNPT khác | Không thấy | Không thấy | grep không có |
| Ký nhúng (embedded) / ký tài liệu / đóng dấu theo bước workflow | Có cờ `embeddedDigitalSignature`, `digSignature`, `mark` trong `WorkflowStepConfig` và `getTaskType` | Như v35, thêm policy nút phía BE `request/01.button/04,05,06` | Xem phần phê duyệt |

### Luồng ký từng bước

**A. CMC qua hàng đợi (có ở cả hai)**

| Bước | v35 | v4 | Nhãn | Hệ quả |
|---|---|---|---|---|
| 1. Request FE | `POST /digi-sign/sign`, body mảng `{reference{requestId,workflowTaskId}, siteServerRelativeUrl, sourceFileServerRelativeUrl, sign, position{page,x,y,width,height}}` (zod, `digi-sign.validation.ts`) | `POST /digi-sign/sign/:type`, cùng body nhưng `.min(1)`; `type` qua `ParseEnumPipe(TypeSign)` | [V4] | FE v35 gọi `/sign` vào v4 sẽ 404 |
| 2. Kiểm tra | Chỉ kiểm tra trùng hàng đợi của chính user + file (`status != FAILED`) thì báo `DigiSignQueueExisted` | Như v35 trong `DigiSignService.create` (tách vào lib core), thêm lỗi nếu thiếu `DIGI_SIGN_EXCHANGE` hoặc mảng rỗng | [V4] | **Không kiểm tra quyền "ai được ký / task đang ở trạng thái nào"** ở cả hai (chỉ cần đăng nhập). Kiểm trạng thái task chỉ có ở VNPay |
| 3. Ghi hàng đợi + publish | `digiSignQueueService.addOne({... status: InQueue})`, routing key = sha1(đường dẫn file), publish vào exchange. Nếu `digiSignExchange` rỗng thì **âm thầm bỏ qua** | Như v35 nhưng lưu thêm `type`, `countSign`; exchange rỗng thì `throw Error` | [V4] | v35 default exchange là `'digisign'` (`00.core-shared/src/environments/index.ts:39`); v4 default `''`, thiếu env thì ký lỗi chứ không chạy |
| 4. Consumer | `@RabbitSubscribe(routingKey '22', queue 'sign')` | queue lấy từ `DIGI_SIGN_QUEUE` (default `sign`) | [V4] | Cùng binding '22' (**[?]** có thể là consistent-hash exchange, chưa xác minh) |
| 5. Lấy tài khoản | `digi-sign-accounts` theo `createdBy`, tìm `signatures[].name == queue.sign`, rồi account theo `username` | Thêm khớp `a.type === sign.type`; đọc giới hạn `MAX_COUNT_RE_SIGN_CKS` (mặc định 3) và `countSign` | [V4] | v4 có giới hạn thử lại; v35 `Nack(true)` thử lại vô hạn khi lỗi tạm |
| 6. Chọn file nguồn | Luôn file gốc `sourceFileServerRelativeUrl` | Nếu request đã có queue Success thì lấy `.../signed/<file>` (ký chồng nhiều chữ ký) | [V4] | v35 ký lần 2 đọc lại từ file gốc, có thể mất chữ ký lần 1 (**[?]** chưa kiểm chứng runtime) |
| 7. Vị trí | `page === 0`: tự xếp lưới (3 ảnh/hàng, cao 3cm) theo số queue Success trước đó; `page > 0`: dùng nguyên | Cùng thuật toán, thêm `POSITION_Y_SIGN`, `SIGN_CMC_CONFIG` (hệ số), quy đổi y theo kích thước trang qua `getSizePage` của netcore | [V4] | Vị trí ký khác nhau giữa hai bản với cùng input |
| 8. Gọi nhà cung cấp | SOAP 1.2 `API_ESIGN_SERVER` (userName, passWord giải mã, đơn vị, vai trò, PDF base64, ảnh base64, x/y/w/h/page) POST `http://esign.cmcts.net/...` | Cùng SOAP, URL từ setting; thêm `b_SigTextSize`, `b_bold` | [V4] | v35 gửi mật khẩu qua http thường (không TLS) và log cả body; v4 URL do cấu hình |
| 9. Ghi kết quả | Thư mục `<folder>/signed/<fileName>` (`folders.add('signed')` + `files.add`, không Overwrite); sửa `request.pdfFiles` và `workflowTask.attachments` trỏ sang file mới (uuid mới) | Như v35 cho `pdfFiles` (thêm `listItemId`); **không còn `workflowTaskService.updateOne(attachments)`** (grep chỉ có `findOne`/`count` ở `:224,:915`) nhưng log vẫn in "Cập nhật attachments" | [V4] | v4: `attachments` của task không được lưu; **[?]** cần xem FE có đọc `task.attachments` để hiển thị file đã ký không |
| 10. Trạng thái sau ký | Queue = `SUCCESSED`; **không tự duyệt bước** | Queue = `SUCCESSED`; nếu hết queue chờ của task thì tạo DMS (`handeCreateDmsAfterRequestCompletedAndSigned :914`, chỉ khi bước cuối + `creatDms`); **không tự duyệt** | [V4] | Việc duyệt vẫn do FE gọi approve riêng sau khi ký xong (polling `can-sign-document`) |
| 11. Lỗi / rollback | Thiếu dữ liệu thì `FAILED` + `Nack(false)`; lỗi khác thì về `IN_QUEUE` + `Nack(true)` (lặp mãi) | `jobFail`: `FAILED`, ghi `activityLog` (`SIGN_REQUEST`), gửi mail template `DIGITAL_SIGNATURE_RABBIT` cho admin (`LIST_EMAIL_ADMIN_SENDMAIL_SIGN`) và người ký; chạm trần lần thử thì fail | [V4] | v35 không có mail/thông báo lỗi ký |

Trích v4 (đường vào, `digi-sign.controller.ts:44-49`): `@Post('/sign/:type') ... @Param('type', new ParseEnumPipe(TypeSign)) type: TypeSign` rồi `digiSignService.create(signInfos as SignData[], type)`.

**B. VNPay (chỉ v4, đồng bộ)**

| Bước | v4 | Nhãn | Hệ quả |
|---|---|---|---|
| 1 | `POST request-sign-vnpay/list-credentials {userId}`: lấy token OAuth từ setting (`URL_VNPAY_FOR_DIGITAL_SIGNATURE_AUTH_LOGIN` + body mã hoá `BODY_ENCRYPTED_...`), gọi `csc/v2/credentials/list`; lọc theo `digitalCertificates` đã đăng ký, hoặc hiện toàn bộ nếu bật `HIDDEN_VNPAY_DIGITAL_CREDENTIALS_SETTING` | [V4] | Cần FE v4 |
| 2 | `POST /sign {credentialID, signInfos[], comment}` (zod): bắt buộc đúng 1 `requestId` và 1 `workflowTaskId`; task phải `IN_PROGRESS` + `outcome DRAFT`; phiếu phải `WaitingForApproval` | [V4] | Chỗ duy nhất có kiểm tra trạng thái task/phiếu |
| 3 | Khóa Redis theo requestId (TTL 600s, `PrefixKeyRedis.SIGN_VNPAY`) chặn 2 người ký cùng lúc; `GET signing-user-info/:id` cho FE xem ai đang ký | [V4] | Phụ thuộc Redis (`@Optional redisService`; thiếu Redis thì lỗi khi gọi) |
| 4 | Với mỗi file: tìm chữ ký của user theo `sign`, account VNPay `active`, tính vị trí (`handleCalculatorPosition`, quy đổi cm/pts, xếp lưới từ góc phải dưới) | [V4] | |
| 5 | Ghi queue `PROCESSING` (type vnpay), POST multipart sang dịch vụ netcore `URL_NGO_SIGN_CORE/sign/pdf` (`:505-531`), nhận `{uniqueId, listItemId, fileName, filePath}` | [V4] | **[?]** logic ký/ghi file thực tế nằm ở dịch vụ ngoài |
| 6 | Cập nhật `pdfFiles` trỏ sang `<filePath>/signed`, queue = `SUCCESSED`, rồi **gọi luôn `workflowApproveService.approveWorkflow(taskId, comment, ..., sendMail=true)`** (`:550-569`) | [V4] | Ký VNPay = ký + duyệt trong một request (khác CMC của v35) |
| 7 | Lỗi: queue `FAILED`, ném lỗi chung "Error when signing with VNPAY"; `finally` xoá khóa Redis | [V4] | Không rollback file đã ký nếu bước duyệt lỗi sau khi netcore đã ghi (**[?]**) |
| 8 | Ký mobile: `/signing` (packages), `/challenge` (getChallenge), `/sign-mobile`: dựng `signInfos` từ `pdfFiles[].pos` (vị trí FE đã đặt, theo `stepUuid` và principal của user) rồi dùng lại `handleSign` | [V4] | |

**C. Internal (chỉ v4)**: job cron `CreateCert` (batch 40 user) gọi netcore `certificate/create` lấy .pfx, đẩy lên SharePoint `data/userCertificates/<userId>/certificate.pfx` (Overwrite), tạo ảnh chữ ký mặc định, tạo account `type=internal, autoCreated`. Khi ký: đọc .pfx từ SharePoint, POST multipart sang netcore (`digi-sign.service.ts:660-691`, gồm cert base64 và PDF). Thiếu `cert` thì `jobFail`.

### Tài khoản ký số và bảo mật

| Hạng mục | v35 | v4 | Nhãn |
|---|---|---|---|
| Entity `digi-sign-accounts` | `user, username, password, unitSign, role` | thêm `description, signatureUrl, fullInfoSignatureUrl, signatureSize, fullInfoSignatureSize, active, fileName, type, autoCreated, cert, identification, digitalCertificates[], department` | [V4] |
| Lưu mật khẩu | Cột `password` = `encrypt()` (XOR hex, khóa hard-code, đảo ngược được). Ghi qua `addDigiSignAccounts` (encrypt) và `updateSignAccount` (encrypt), nhưng `POST /` (`create`) **lưu thẳng không encrypt** | `addDigiSignAccounts` encrypt; `changePassSignAccount` encrypt; **`updateSignAccount` không encrypt** (và lỗi, xem dưới); `POST /` vẫn không encrypt; job Internal đặt mật khẩu mặc định theo mẫu, không encrypt | [V4] |
| Bug `updateSignAccount` | Đúng: `if admin { encrypt; return updateOne }` (`digi-sign-account.controller.ts:32-50`) | `data.map((e)=>updateOne(e.id,e))` không await, không return; chạy xuống `throw PermissionDenied` luôn (`:149-160`). Admin cũng nhận 403; các `updateOne` chạy ngầm với `e` gồm `password` thô, lỗi (nếu có) thành unhandled rejection | [V4] |
| Quyền | `updateSignAccount/deleteSignAccount/create/addDigiSignAccounts`: ManageUser + chỉ SystemAdmin. `getSignAccount`: admin / admin PnL / chính chủ. `removeSignature`: **không còn `@Permissions`** sau commit Doji | `removeSignature` có `@Permissions(ManageUser)`; `getSignAccount` đổi query (`type`, `userId` tuỳ chọn); `changePassSignAccount`, `create-digisign-internal-account` yêu cầu SystemAdmin | [DOJI] cho phần v35 |
| `getSignAccount` trả mật khẩu | Trả `docs` nguyên bản, kể cả cột `password` đã XOR | Như vậy, thêm `cert`, `digitalCertificates` | [?] chưa thấy lớp lọc trường nhạy cảm |
| `removeSignature` | Recycle 2 file ảnh trên SharePoint + `updateSignatures REMOVE` | Như vậy, thêm `appName`; vẫn recycle bằng SharePoint cứng (không theo kho lưu trữ khác) | [?] |
| `updateSignatures ADD` | `concat` vào danh sách cũ | **Thay thế** bằng `validSignatures`, không giữ chữ ký cũ (`user.service.ts:1129`) | [V4] |
| Secret hard-code | `DEFAULT_KEY` trong `crypt.ts:1` (cùng giá trị ở v4); URL CMC `http://` hard-code trong job | Khóa XOR lặp lại tại `digi-sign-account.service.ts:350`; mật khẩu + serialNumber cert gửi netcore hard-code tại `digi-sign.service.ts:661-662`; `localhost:5000` khi `isDev` (`request-sign-vnpay.service.ts:505`) | [V4] |
| Log nhạy cảm | `logger.log(template)` in toàn bộ SOAP gồm mật khẩu giải mã và PDF base64 (`:220-221`) | Không log template; vẫn log dữ liệu khóa Redis, vị trí ký | [V4] |
| TLS | CMC bằng `http://` thường | CMC theo URL setting (có thể https); VNPay: có tạo `https.Agent({rejectUnauthorized:false})` khi `ENABLE_HTTPS_AGENT` nhưng biến `config` **không được truyền vào `axios.post`** (`:415-431`, `:527`) nên đoạn này vô tác dụng | [V4] |
| PIN token | Không có khái niệm PIN; chỉ user/password CMC | VNPay dùng `credentialID` + challenge; không thấy lưu PIN trong code | [?] |

### Ký và phê duyệt, chữ ký ảnh trong export e-form

- **Cấu hình bước**: cả hai có cờ trong `WorkflowStepConfig`: `digSignature` (ký tài liệu), `mark` (đóng dấu), `embeddedDigitalSignature` (ký nhúng), `isDisplaySignature`, `disabledExportDigitalSignedPage`; `getTaskType()` đặt `taskType` của task theo thứ tự digSignature > mark > embedded (`workflow-task.entity.ts:149-154`). **BE không chặn duyệt khi chưa ký** ở cả hai bản (không thấy kiểm tra queue Success trong `approveWorkflow`); việc bắt buộc ký là do FE hiển thị nút.
- **Nút theo trạng thái**: v4 có policy phía BE (`request/01.button/04.document-digital-signature.policy.ts`, `05.stamp.policy.ts`, `06.digital-signature.policy.ts`): nút "Ký số"/"Đóng dấu" hiện khi có task `IN_PROGRESS` đúng `taskType`, phiếu không ở `RequestToUpdate` và không `isMigrated`. v35 không có thư mục `01.button` (grep không có `TypeButton`), nên logic nút nằm ở FE hoặc nơi khác **[?]**.
- **Ký trước hay sau chuyển bước**: CMC/Internal: ký (hàng đợi) xong, FE mới gọi approve rồi chuyển bước. VNPay v4: ký xong gọi approve ngay trong cùng request. Trước bước ký nhúng đầu tiên cả hai đều `convertPdfBeforeSigning` (chuyển docx/xlsx/pdf sang PDF lưu SharePoint) từ start/approve/skip/return/reject/keep-decision; v4 thêm đổi tên tránh trùng (`addFileWithAutoRename`) và truyền `taskId`.
- **createDms**: v35 `workflow-approve.service.ts:517` tạo DMS ngay khi phiếu duyệt xong nếu `requestType.creatDms`. v4 (`workflow-approve.service.ts:864-868`) chỉ tạo ngay khi workflow **không** có bước ký nhúng; nếu có thì DMS được tạo sau khi ký xong trong job (`handeCreateDmsAfterRequestCompletedAndSigned`). Hệ quả: với v35 DMS có thể lấy file chưa ký.
- **StampModal / đóng dấu**: phía BE chỉ có cờ `mark`, `genStampCode` (v35 `workflow-approve.service.ts:505`) và `sync-stamped-document`. Không thấy xử lý ghi dấu lên PDF trong BE hai bản **[?]** (FE/StampModal ngoài phạm vi đọc).
- **Vị trí chữ ký đặt sẵn (v4)**: `PositionAtt` trong `attachment.pos[]` (`stepUuid`, `sign{idPrincipal,...}`, x/y/docWidth/docHeight/page) và route `POST /request/update-position-sign` (`request.controller.ts:1388`, Joi: `id, pdfFiles, eFormId, isPositionChangeInRuntime`). Chỉ người tạo phiếu được sửa, trừ khi `isPositionChangeInRuntime`. **v35 không có route này** (grep không thấy), nên ký mobile/ký nhúng theo vị trí đặt sẵn chỉ chạy ở v4.
- **Chữ ký ảnh trong export e-form**:
  - Cả hai: FE có thể gửi `stepWithSign` (chuỗi JSON, Joi `request.validation.ts:215` v35, `:230` v4) và BE trộn thẳng vào dữ liệu merge: `...JSON.parse(stepWithSign || '{}')` (v35 `request.service.ts:2454`, v4 `:3669`). Đây là kênh để FE truyền ảnh chữ ký theo cấu hình.
  - **[V4]** thêm cơ chế tự động: `generateImageSign` (`request.service.ts:4306`) lấy mọi task đã duyệt ở vòng cuối, đọc ảnh `signatures[0].signatureUrl` của người hoàn thành, trả biến `"<stepUuid>_sign"` = HTML `<img width=...>` (độ rộng từ setting `CONFIG_WIDTH_IMAGE_SIGN_IN_EXPORT_RFA`, mặc định 200) và `requester_sign` cho người lập. `convertDataWithStepAndLoginName` (`:4209`) sinh `completedBy_step_<stepName>`, `completedDate_step_<stepName>`, `note_step_<stepName>` theo **stepName** (lấy step có `stepWorkflow` lớn nhất khi trùng tên).
  - **Khác biệt "UUID vs stepName"**: ảnh chữ ký ở v4 khóa theo UUID bước (`${uuid}_sign`), còn biến chữ/ngày theo tên bước. Phiếu có hai bước trùng tên sẽ có ảnh riêng từng bước nhưng chữ/ngày chỉ lấy bước cuối. v35 không có hàm tương ứng nên **mọi biến ảnh chữ ký theo bước phải do FE đóng trong `stepWithSign`** (khớp mô tả "theo stepName" của Ticket 91809 ở phía v35, **[?]** chưa thấy code cấu hình).
  - **[v35]** chữ ký ảnh còn xuất ở "trang ký số" `getExportDigitalSignedPage` (`request.service.ts:4921`, `getBase64Signature :4895`): chọn chữ ký theo `departmentInfo.departmentId` khớp `selectedDepartment` của task hoặc phòng của user (chữ ký theo phòng ban kiêm nhiệm), đọc từ SharePoint; v4 có hàm cùng tên (`:7214`) **[?]** chưa diff chi tiết.
  - **Khác biệt kết quả file xuất**: cùng template, v4 có thể tự điền ảnh chữ ký người duyệt đúng bước (nếu template dùng key `<uuid>_sign`); v35 chỉ điền khi FE gửi `stepWithSign`. Template dùng key UUID sẽ trống ở v35; template dùng key `stepName` sẽ trống ở v4 nếu FE không gửi theo cách đó. v4 luôn lấy `signatures[0]` (chữ ký đầu), không chọn theo phòng ban như `getBase64Signature` của v35.

### Hợp đồng API và ghép FE/BE chéo

| Endpoint | v35 | v4 | FE v35 gọi BE v4 | FE v4 gọi BE v35 |
|---|---|---|---|---|
| `POST /digi-sign/sign` | có | **không còn** (thành `/sign/:type`) | 404 | 404 |
| `POST /digi-sign/sign/:type` | không | có | n/a | 404 |
| `POST /digi-sign/can-sign-document`, `/enqueue/:id`, `/paginate` | có | có (đồng dạng) | chạy | chạy |
| `POST /digi-sign/get-positions-login-name` | không | có | n/a | 404 |
| `POST /digi-sign-accounts/updateSignAccount` | body `{accountId, digiSignAccount{username,password,unitSign?,role?}}` | body là mảng `[{id,user,username,password,...}]` | 400 (zod) | 400 |
| `.../validSigns` | không body | body `{type?, userIds?}`, trả thêm `username, idPrincipal, loginName, signatures` | **[?]** chạy được nếu gửi `{}`; không gửi body thì zod có thể báo lỗi | thừa trường, chạy nhưng không lọc theo `type` |
| `.../removeSignature` | `{signature, userId?}` | thêm `appName` **bắt buộc** | 400 | thừa trường, chạy |
| `.../getSignAccount` | `{userId}` | thêm `type?` | chạy | chạy |
| `.../changePassSignAccount`, `create-digisign-internal-account`, `check-valid-digital-cert` | không | có | n/a | 404 |
| `request-sign-vnpay/*` (6 route) | không | có | n/a | 404 |
| `POST /request/update-position-sign` | không | có | n/a | 404 |
| `digi-sign-accounts/addDigiSignAccounts`, `deleteSignAccount`, `/` | có | có (đồng dạng) | chạy | chạy |

Ghi chú: dữ liệu Mongo dùng chung sẽ có `type` rỗng nếu tạo từ v35. Consumer v4 lọc `a.type === sign.type`; nếu cả hai cùng `undefined` thì vẫn khớp, chỉ lệch khi một bên có `type` **[?]**.

### Doji đã sửa gì

- **[DOJI]** `9b9bd633fc` (2025-03-17, "lỗi xoá chữ ký số"): xoá một dòng `@Permissions(PermissionType.ManageUser)` trước `removeSignature` trong `libs/00.core/src/controllers/digi-sign-account/digi-sign-account.controller.ts` để user thường tự xoá được chữ ký của mình. Hệ quả bảo mật: route nhận `userId` tuỳ ý và không có kiểm tra thêm, nên user thường có thể xoá chữ ký người khác **[?]** chưa chạy thử.
- **[DOJI]** `2190d858b2` (2025-02-10) chạm `jobs/rfa-jobs` nhưng thuộc ticket nhắc việc, không đổi ký số. Không có commit Doji nào khác sửa `digi-sign*`, `UserService.updateSignatures`, consumer ký, hay `getExportDigitalSignedPage` (kiểm bằng `git log --since=2024-10-08` trên các đường dẫn đó).
- Mọi khác biệt còn lại trong các bảng trên là **[V4]** (v4 tiến hoá sau mốc chung), không phải Doji xoá.

### Chưa chắc / chưa đọc

- Mã dịch vụ ngoài (netcore `ngo-sign-core`: `sign/pdf`, `certificate/create`, `getPositions`, `getSizePage`, `digitalSign`) và SDK CMC/VNPay không có trong phạm vi đọc, nên logic ký thực sự, chứng thư, PIN/HSM không xác minh được.
- `EXPORT_EFORM_MERGE_FIELD_CONFIG` / Ticket 91809: grep không thấy trong cả hai backend; có thể nằm ở app setting trong DB hoặc ở FE. Cơ chế "stepName (v35) vs UUID (v4)" ở trên được suy ra từ `stepWithSign`, `generateImageSign`, `convertDataWithStepAndLoginName`, chưa đối chiếu với cấu hình thật.
- Routing key `'22'` (consumer) so với routing key sha1 khi publish: chưa kiểm tra loại exchange RabbitMQ.
- Việc v4 bỏ cập nhật `workflowTask.attachments` sau ký có ảnh hưởng hiển thị hay không: cần xem FE.
- Hành vi runtime VNPay: `FormData` trong `request-sign-vnpay.service.ts` không được import (dùng global) và header là `application/json`; chưa chạy để biết netcore nhận đúng không.
- Điều kiện nút ở v35 (không có policy BE) và việc FE ép "ký trước khi duyệt": thuộc FE.
- `getExportDigitalSignedPage` v4 chưa diff chi tiết với v35; quyền thực tế của `removeSignature` sau commit Doji chưa chạy thử.


---

## Ký số (frontend)

Nhãn: **[DOJI]** = commit trên deploy/doji từ 2024-10-08; **[V4]** = có ở v4 (v2.0.16); **[?]** = chưa chắc. Đường dẫn rút gọn: `V35-RFA` = `D:\temp7\ngo-frontend\01.libs\01.rfa\src`, `V35-CORE` = `...\01.libs\01.core\src`, `V4-RFA` = `D:\temp7\v4\frontend-rfa\01.libs\01.rfa\src`, `V4-CORE` = `D:\temp7\v4\frontend-core\src`.

### Tóm tắt

- **[V4]** Luồng ký "ký số tích hợp" (embedded) đã viết lại hoàn toàn. v35 dùng `DigitalSignModal` (475 dòng) bọc `DocumentSign` của core (785 dòng). v4 dùng `UpdatePositionDigitalSignModal` (752 dòng) bọc `UpdatePositionDocumentSign` (1477 dòng, copy nằm cả ở RFA lẫn core). `DocumentSign` ở core v4 chỉ còn 17 dòng, chỉ chứa 2 interface `PdfDoc` và `SignDataPosition`.
- **[V4]** v4 thêm 3 loại ký (`TypeSign`: `cmc`, `vnpay`, `internal`), chọn theo cấu hình từng bước workflow (`typeSignDigital`). v35 chỉ có một loại ký ảnh/CMC, không có enum này.
- **[V4]** Hợp đồng API khác nhau. v35 gọi `POST digi-sign/sign` rồi gọi riêng `approveWorkflow`. v4 gọi `POST digi-sign/sign/:type` rồi `approveWorkflow`. Riêng VNPay thì gọi `POST request-sign-vnpay/sign` và FE không gọi approve (BE tự duyệt sau khi người dùng xác thực trên app). Riêng điểm này là **[?]**: FE không có đoạn nào chờ kết quả, tôi suy ra BE xử lý.
- **[V4]** v4 cho cấu hình vị trí ký trước khi trình hoặc giữa luồng (nút "Thiết lập vị trí kí", `allowRepositionSignature`, `ENABLE`/`HIDDEN_CONFIG_POSITION_REQUESTER`...). v35 chỉ có ký tại thời điểm duyệt (kéo thả chữ ký vào từng file, hoặc ký nhanh ở cuối trang).
- **[DOJI]** Doji gần như không sửa riêng các component ký trong giai đoạn này. Chỉ có Ticket 91809 (in chữ ký ảnh theo `stepName`, 04-05/2025), Bug 91358 (UI quản lý chữ ký, 04/2025) và Task 118030 (18/11/2026, gom API: `approveWorkflow` nhận thêm `requestId`, FE bỏ gọi `sendMailAfterApprove` và `breakPermissionAfterActionWorkflow`). v4 không có Task 118030.
- **Rủi ro merge:** `DigitalSignModal` của v35 import `DocumentSign`, `DocumentSignRef`, `Sign`, `SignPicker` từ `@ngo/core`. Core v4 không còn `DocumentSign` component/`DocumentSignRef`, và `SignPicker`/`validSigns`/`sign` đổi chữ ký hàm. Nếu lấy core v4 mà giữ RFA v35 thì build vỡ. Nếu lấy RFA v4 thì mất ý nghĩa Task 118030 của Doji ở phần ký.
- **[?]** Cờ `PREVIEW_ENABLE_SHOW_WATERMARK` không có ở FE (cả hai bản). Chỉ BE v4 đọc. FE v4 có tham số `showWatermark` ở core nhưng tôi không thấy RFA nào truyền.
- **[V4]** Ticket 91809: v35 dùng `EXPORT_EFORM_MERGE_FIELD_CONFIG` (JSON theo `templateId` và `stepName`). v4 dùng `EXPORT_E_FORM_FOLLOW_UUID` + `FILTER_STEP_UUID_EXPORT_EFORM` (theo UUID bước). Hai cơ chế khác nhau và không cái nào có cái còn lại.

### Luồng ký trên UI: v35 vs v4

| Bước | v35 | v4 | Nhãn | Hệ quả |
|---|---|---|---|---|
| Nút hiện | `showEmbeddedSignButton`: có task `IN_PROGRESS` loại `embeddedDigitalSignature`, status khác `RequestToUpdate`, không `isMigrated` | Giống hệt điều kiện, nhưng gọi modal mới. Thêm nút "Thiết lập vị trí kí" (`showSignPositionSettingBtn`) | [V4] | Điều kiện hiện nút ký không đổi, chỉ đổi modal đích |
| Mở modal | `digitalSignModalRef.current.show(rfa, task)` | `updatePositionDigitalSignModalRef.current.show(task, undefined, undefined, currentStepEmbedded, true)`. Tham số cuối `isSign=true` | [V4] | Cùng một modal v4 dùng cho 2 chế độ: ký (`isSign=true`) và thiết lập vị trí (`isSign=false`) |
| Kiểm tra chặn | `digiSignService.canSign(r.id)` (`POST digi-sign/can-sign-document`); false thì hiện alert "Tạm trì hoãn" | Giữ `canSign`. Thêm cho VNPay: `requestSignVnpayService.getSigningUserInfo(rfa.id)` (`GET request-sign-vnpay/signing-user-info/:id`), có người khác đang ký thì báo "đang được __user__ ký số" | [V4] | v4 chặn ký song song theo từng tờ trình khi dùng VNPay |
| Chọn file | Lấy `pdfFiles` của request mới nhất (`requestService.getById`). Tải file bằng pnp/SharePoint, hoặc `attachmentService.download` nếu mobile (`useBackendService`) | Nguồn file tuỳ trạng thái: `WaitingForApproval` thì ưu tiên `rfa.pdfFiles`, ngược lại ưu tiên `eform.dataEform.mainDocuments`. Tải bằng `attachmentService.preview` (đã ký) hoặc `fileService.getBuffer` (thiết lập vị trí, `appName: RFA`) | [V4] | v4 bỏ hẳn tải file qua pnp/SharePoint |
| Chọn loại ký | Không có. Chữ ký lấy từ `SignPicker` (`digiSignAccountService.validSigns()` không tham số) | Theo `currentStep.typeSignDigital`. `validSigns(type[], userIds)` | [V4] | Với VNPay: mở `PickSignatureModal` chọn tài khoản VNPay và chứng thư số (`requestSignVnpayService.getListCredentials`). Tự động chọn nếu chỉ có 1 tài khoản + 1 chứng thư |
| Chọn trang, vị trí | `DocumentSign`: kéo chữ ký từ `SignPicker` thả vào canvas Konva (`onDrop`), hoặc bấm vào chữ ký khi không kéo được. `maxPositionsPerDoc={1}`: mỗi file một chữ ký. Resize bằng Transformer, xoá bằng Delete/Backspace, có `PageNav` | `UpdatePositionDocumentSign`: không kéo từ picker. Bấm tên người ký trong cây (Người trình, Bước N: tên bước) thì chèn khung chữ ký mặc định vào góc phải dưới trang đang xem, rồi kéo/resize. Nhiều chữ ký cho nhiều người ký trên cùng file. Giới hạn kích thước `CONFIG_LIMIT_SIZE_SIGN` | [V4] | Mô hình khác hẳn: v35 một chữ ký của chính người dùng, v4 nhiều người ký, mỗi người một khung theo bước |
| Ký nhanh (không đặt vị trí) | Chỉ mobile (`isMobile && !isTablet`): bước `quick` dùng `QuickSign`. Đặt `page:0,x:0,y:0` | Không còn nhánh mobile riêng. Nếu file không có `pos` và bước không `disableQuickSignDigital` thì ký nhanh: `page:0,x:0,y:0` bằng chữ ký đầu tiên cùng loại. `QuickSign.tsx` vẫn tồn tại trong v4 nhưng không được import ở đâu | [V4] | v4 có cờ cấu hình tắt ký nhanh theo bước (`disableQuickSignDigital`). v35 desktop cũng có nhánh quick nếu còn file chưa đặt vị trí (`getNotSignedPdfs`) |
| Nhập PIN/OTP/mật khẩu | Không có ở FE. Tài khoản ký server-side (username/password lưu BE) | Không có PIN/OTP ở FE. VNPay thì xác thực trên app VNPAY CA, FE hiện `LoadingSignVnpay` đếm ngược `VNPAY_SIGN_COUNTDOWN` (mặc định 180 giây), hết giờ thì báo "Hết thời gian xác thực ký số" | [V4] | FE không xử lý PIN ở cả hai bản |
| Payload ký | `SignData[]`: `{reference:{requestId,workflowTaskId}, siteServerRelativeUrl, sourceFileServerRelativeUrl, sign:sign.name, position:{x,y,width,height,page}}`. Toạ độ cm: `x*21/doc.width`, `y` lật trục `*29.7` | Cùng `SignData` (thêm `countSign?`). `sign` lấy theo tài khoản/loại; `position.page = Number(i.page.hash)`; vị trí đổi sang cm có phát hiện landscape (29.7 x 21) và `docWidth/docHeight` theo từng vị trí | [V4] | `width` v4 tính từ `signatureSize` (có thể ra 0 nếu thiếu `signatureSize.height`). Công thức toạ độ v4 khác v35 nên không thể trộn |
| Gọi API | Thứ tự: `canSign` -> `digi-sign/sign` -> `workflowActionsService.approveWorkflow(task.id, comment, undefined, selectedDepartment, undefined, rfa.id)` | Thứ tự: `canSign` -> (với `INTERNAL`/`CMC`) `digi-sign/sign/:type` -> `approveWorkflow(task.id, comment, undefined)` -> `workflowService.breakPermissionAfterActionWorkflow(rfa.id)`. Với VNPay: `request-sign-vnpay/sign` `{signInfos, credentialID, comment}` và không approve ở FE | [V4] / [DOJI] | Khác nhau về việc ai gửi mail và phân quyền sau duyệt (xem phần Doji) |
| Kết quả, lỗi | `message.success('Tài liệu đã đưa vào hàng đợi ký số, vui lòng kiểm tra sau')`, đóng modal, `onDone` (đóng chi tiết). Không có try/catch quanh `sign` (lỗi nổi lên) | Có try/catch: ký lỗi thì hiện "Ký số điện tử thất bại!" và đóng modal; lỗi khác thì "Có lỗi khi ký số, vui lòng tải lại trang!". Kiểm tra lại task đã bị xử lý (`COMPLETED` khác `RETURNED`, hoặc `PENDING`) trước khi ký. Thành công thì "Tài liệu đã được kí số thành công" | [V4] | v4 an toàn hơn khi lỗi. v35 hiển thị "đưa vào hàng đợi" (ký bất đồng bộ) còn v4 báo thành công ngay |
| Tải lại file | v35 không tải lại, chỉ `onDone`, chi tiết tờ trình tải lại | Chế độ ký: `onDone`. Chế độ thiết lập vị trí: `requestService.updatePositionSign(rfa.id, fileWithPos, eform?.id, isPositionChangeInRuntime)` rồi `updateCurRFA`, `loadEformData`, `eFormService.paginate`, `handleChangeEform` | [V4] | Endpoint `updatePositionSign` chỉ có ở v4 |
| Chữ ký ảnh | `SignPicker` lấy `validSigns()` hiển thị carousel, chọn 1 chữ ký (`currentUser.dbUser.signatures`, khớp `s.name === p.signId`) | `validSigns(type, userIds)` trả chữ ký của nhiều người cùng loại. Chữ ký nhóm (`SIGNATURE_INFO_IMG_GROUP`) cho principal loại Group. Khi chưa ký (thiết lập vị trí) khung hiển thị là ô giả "Vị trí ký / Ký bởi: tên" do `createSignImage` vẽ canvas, không dùng ảnh thật | [V4] | Hiển thị khung giả chỉ có ở v4 |
| Đóng dấu | `StampModal` (527 dòng) | `StampModal` (559 dòng), cùng logic | [V4] | Xem mục dưới |

Code ngắn minh hoạ hai lần gọi ký:

```ts
// v35 DigitalSignModal.tsx
await digiSignService.sign(signInfos as SignData[]);                 // POST digi-sign/sign
await workflowActionsService.approveWorkflow(task.id, comment, undefined, selectedDepartment, undefined, rfa.id);
```

```ts
// v4 UpdatePositionDigitalSignModal.tsx
if (currentStep?.typeSignDigital === TypeSign.VNPAY) {
  await requestSignVnpayService.sign(signInfos, pickSignatureVnPay?.certificate?.digitalCert, hasComment ? commentValue : '');
} else {
  await digiSignService.sign(compact(signInfos), currentStep?.typeSignDigital || TypeSign.INTERNAL); // POST digi-sign/sign/:type
  await workflowActionsService.approveWorkflow(task?.id, hasComment ? commentValue : '', undefined);
}
workflowService.breakPermissionAfterActionWorkflow(rfa.id);
```

```ts
// core v4 digi-sign-service.ts
sign(data: SignData[], type: TypeSign) { return this.post(data, { endpoint: `sign${type ? `/${type}` : ""}` }); }
// core v35: sign(data) -> endpoint "sign"
```

**StampModal (đóng dấu và "Ký số tài liệu" thủ công), cả hai bản:** nút "Ký số tài liệu" (`TaskType.digSignature`) và "Đã đóng dấu" (`TaskType.mark`) đều mở `StampModal`. Luồng: đặt `stampingBy` lên request để khoá người khác (`onHold` nếu người khác đang đóng dấu), người dùng tải file PDF về, đóng dấu/ký bên ngoài (ví dụ USB token), rồi tải file đã xử lý lên qua ATM (`ATMSPService` ở v35, mỗi file gắn `originalFileId`). Bấm hoàn thành: `saveRfa(true)`, `saveDraft` (cập nhật `attachments` của task), ghi đè `pdfFiles` của request bằng file đã ký, gỡ `stampingBy`, rồi `approveWorkflow`. Khác biệt v4 so với v35:

- v4 thêm `appName={AppName.RFA}` cho `Preview`/`ATM`.
- v4 bỏ prop `requestDigitalSignEnabled` (nút yêu cầu ký số trong `FileMenu` trong cả hai bản đều đã comment).
- v4 dùng `messageCtx.message` thay `message.error`.
- v4 gọi `approveWorkflow(curTask.id, comment)` rồi `workflowService.breakPermissionAfterActionWorkflow`; v35 gọi `approveWorkflow(..., requestId)` và để BE tự gửi mail, phân quyền **[DOJI]**.

### Ký và phê duyệt

- Ký trước hay sau Duyệt: cả hai bản đều **ký trước, duyệt sau** và là cùng một thao tác. Không có "bấm Duyệt rồi mới ký". Ở bước `embeddedDigitalSignature`, nút "Yêu cầu thay đổi" bị ẩn (điều kiện `!showEmbeddedSignButton` trong ActionBar); việc nút "Duyệt" có bị ẩn hay không là **[?]**, tôi chưa đọc `showApprovalButton`. Nút "Ký số & Hoàn thành" thực hiện `sign` rồi `approveWorkflow` trong cùng hàm (`signPdfs`).
- `WorkflowActionModal`: v35 không nhắc ký số. v4 chỉ có một chỗ liên quan: khi trình lại (`resubmitRequest`) mà quy trình có bước `digSignature`/`mark`/`embeddedDigitalSignature` và file chưa có `pos`, hiện hộp thoại "Tài liệu ký số chưa được thiết lập vị trí ký..., nếu không thiết lập, chữ ký sẽ hiển thị dưới chân trang". **Không có ký nhúng trong `WorkflowActionModal`** ở cả hai bản; ký nhúng là modal riêng.
- `createDms`: chỉ có ở v4, nằm ở `approveWorkflow(..., createDms, stepApproved)` do `WorkflowActionModal` gửi (`!checkRequireAtt`). Nó liên quan đính kèm/DMS, **không liên quan ký số**. `UpdatePositionDigitalSignModal` và `StampModal` không truyền `createDms`.
- Chữ ký tham số `approveWorkflow`: 9 tham số đầu giống nhau giữa v35 và v4 (`workflowTaskID, approverNote, autoApprove, selectedDepartment, dataEform, requestId, sendMailByTemplate, updateReferrers, shareOutside`), v4 thêm `approvers, createDms, stepApproved`. Gọi từ code v35 vẫn đúng kiểu với v4.
- Chọn chức vụ kiêm nhiệm (`selectedDepartment`): chỉ v35 `DigitalSignModal` có Radio chọn chức vụ ngay trong modal ký (`currentUser.dbUser.departmentInfo`, gọi `userService.getFullDepNameAndJob`). v4 modal ký **không có** (không truyền `selectedDepartment` vào `approveWorkflow`) **[?]**: có thể v4 xử lý ở BE/`task.selectedDepartment` hoặc là regress, chưa xác minh.
- Ô ý kiến: v4 chỉ hiện nếu `!settingButton.disableBoxNote_approve`, bắt buộc nếu `enableRequiredBoxNote_approve`. v35 luôn hiện ô "Ghi chú" không bắt buộc.
- Cấu hình bước bắt buộc ký: v35 chỉ có checkbox `embeddedDigitalSignature` ở bước (`03.2.WorkflowConfigStepSetting.tsx`, `02.WorkflowConfigStep.tsx`). v4 thêm `typeSignDigital-<uuid>` (chọn loại ký), `disableQuickSignDigital-<uuid>`, `allowRepositionSignature`, và trong `08.SettingAddStep.tsx` có `typeSignDigital_above`/`_below` cho bước thêm động. `embeddedDigitalSignature` tự đặt `= !!typeSignDigital`.
- Nút "Thiết lập vị trí kí" (chỉ v4): hiện khi tờ trình `Draft`/`Cancelled`/`Returned` và có bước ký, hoặc khi `WaitingForApproval` mà người dùng thuộc approver của bước hiện tại và bước có `allowRepositionSignature`.

### Tài khoản và chữ ký của người dùng

- Điểm vào: cả hai bản có menu "Quản lý chữ ký số" ở `Header.tsx` hiện khi `currentUser.dbUser.allowManageSignature`. v35 mở `SignatureListModal`. v4 cũng có `12.signature/` (thêm `signature-save.ts`).
- `allowManageSignature` là cờ trên user (`user.ts`, cả hai bản). Màn người dùng: v35 `02.UserDetail.tsx` (class component) có Checkbox "Cho phép quản lý chữ ký". Khi bật có nút "Tải lên chữ kí" (`createSignatureModalRef`) và "Thêm tài khoản ký số" (`createSignatureAccountModalRef`, ẩn nếu `historySignRegistrationForm`), danh sách chữ ký hiển thị bằng `SignatureMenuItem` (xoá bằng `digiSignAccountService.removeSignature`).
- v4 `03.UserDetail.tsx` (function component) thay bằng các card: `DigiSignUserCard` (CMC: bảng tài khoản username/password/unitSign/role/description/active, upload ảnh chữ ký, đổi mật khẩu `changePassSignAccount`), `DigiSignVnpayCard` (hiện khi `ENABLE_VNPAY_ACCOUNT`; CCCD `identification` và danh sách chứng thư `digitalCertificates`, kiểm tra bằng `handleCheckValidDigitalCert`), `DigiSignInternalCard` (hiện khi `ENABLE_INTERNAL_ACCOUNT`; tạo tài khoản nội bộ bằng `createDigisignInternalAccout`), `DigiCertSettingForm`. `MANAGE_SIGNATURE` quyết định có quản lý theo bảng tài khoản (`enableDigiSign`) hay chỉ upload ảnh. `digiSignAccountImageService.updateSignAccountImage(accountId, base64)` (chỉ v4) lưu ảnh chữ ký.
- Model `DigiSignAccountEntity` v4 thêm: `description, signatureUrl, fullInfoSignatureUrl, active, fileName, type (TypeSign), autoCreated, cert (.pfx), identification, digitalCertificates`. `Signature` ở `user.ts` v4 thêm `type: TypeSign` (bắt buộc), `DepartmentInfo` thêm `jobTitle, directManager, branch`.
- Dịch vụ `digiSignAccountService`: v4 đổi `updateSignAccount(accountId, entity)` thành `updateSignAccount(entity[])`, `getSignAccount(userId, type?)`, `validSigns(type|type[], userIds?)` thay cho `validSigns()`. Các lib khác của v35 (`03.am`, `06.tvtl-tt`, và `04.CreateSignatureAccountModal` của rfa) vẫn gọi chữ ký cũ nên vỡ/đổi hành vi nếu dùng core v4 **[?]** (tôi chỉ đọc nơi gọi, chưa biên dịch).
- Doji Bug 91358 (12/04/2025) sửa `12.signature/03.CreateSignatureModal.tsx` (hiển thị màn nhỏ), v4 cũng có file này nhưng nội dung khác (379 dòng so với 386).
- Cờ `historySignRegistrationForm` ở v35 (ẩn nút "Thêm tài khoản ký số"): tôi không đối chiếu được nguồn của cờ này **[?]**.

### Component v35 dùng mà v4 đã bỏ (rủi ro vỡ)

| Thành phần | v35 | v4 | Hệ quả khi merge |
|---|---|---|---|
| `DocumentSign` (component), `DocumentSignRef` | `V35-CORE/components/document-sign/DocumentSign.tsx` 785 dòng, export từ `index.ts` | File còn 17 dòng, chỉ `PdfDoc` và `SignDataPosition` (có thêm `pos?` ở `PdfDoc`). `index.ts` export thêm `UpdatePositionDocumentSign`, `PickSignatureModal` | `DigitalSignModal` import `DocumentSign, DocumentSignRef` sẽ không resolve. Lỗi build |
| `DigitalSignModal` | `01.rfa-detail-new/digital-sign/DigitalSignModal.tsx`, `ActionBar` v35 nhúng | Không tồn tại. `ActionBar` v4 nhúng `UpdatePositionDigitalSignModal` | Nếu giữ ActionBar v35, nút "Ký số" gọi modal không còn trong v4 |
| `SignPicker` | props: `value,onChange,draggable,defaultFirst,onClick`; `validSigns()` | thêm `typeSignDigital` (bắt buộc) và `pickSignatureVnPay`; `Sign` có thêm `signatures, idPrincipal, loginName, users, type` | `DocumentSign` v35 và `QuickSign` v35 gọi thiếu prop bắt buộc. Lỗi kiểu TS |
| `digiSignService.sign(data)` | endpoint `sign` | `sign(data, type)` endpoint `sign/:type`; `type` rỗng thì `sign` | Runtime: nếu BE v4 vẫn giữ route `sign` thì chạy được. Chưa kiểm BE **[?]**. Kiểu TS bắt buộc truyền `type` |
| `digiSignAccountService.validSigns()` không tham số | có | `validSigns(type, userIds?)` | Gọi cũ bị lỗi kiểu/BE thiếu `type` |
| `digiSignAccountService.updateSignAccount(accountId, entity)` | có | `updateSignAccount(entity[])` | `04.CreateSignatureAccountModal` v35, 03.am, 06.tvtl-tt đổi hợp đồng |
| `PositionEditor`/`PageNav` | `PositionEditor.tsx` 153 dòng | 141 dòng, `Position` thêm các trường `docWidth, docHeight, stepUuid, sign.*` | `UpdatePositionDocumentSign` và `DocumentSign` dùng hai biến thể khác nhau |
| `ActionBar` v35 bỏ `showSignPositionSettingBtn`, `isPositionChangeInRuntime` | không có | có | Mất tính năng thiết lập vị trí khi giữ ActionBar v35 |
| Thư mục `01.rfa-detail-new` | thư mục v35 | v4 đổi tên `01.rfa-detail` (thư mục con `04.rfa-action-bar`, `08.digital-sign`, `98.other-modals/stamp-modal`) | Đường dẫn import khác; cần đối chiếu cả cây |
| `DigiSignStatusModal`, `StampCard`, `DigitalSigningCard` | đều có | đều có (đổi thư mục) | Cùng khái niệm, khác đường dẫn |
| Enum/hàm khác | `formatDecimalNumber`: tôi không thấy liên quan tới ký số ở các file đã đọc | | Không kết luận được cho phạm vi ký số. Không dùng trong các file ký tôi đọc **[?]** |
| `TypeSign` | không có | `core/services/digi-sign-account/digi-sign-account.ts` | v35 `Signature` không có `type`; v4 `Signature.type` bắt buộc. Dữ liệu cũ thiếu `type` (v4 coi `!type` như CMC ở `DigiSignUserCard`) |

Gốc rễ: v35 `DigitalSignModal` không thể biên dịch cùng core v4. Hướng hợp lý là lấy luồng ký của v4 (modal mới + core) rồi mang vào đó phần Doji cần (xem dưới), chứ không giữ `DigitalSignModal`.

### Cờ cấu hình và in chữ ký ảnh

- Cờ FE điều khiển ký số, đọc bằng `settings.getSetting...`:
  - Core (`prepare-settings.ts` v4): `MANAGE_SIGNATURE` (quản lý tài khoản ký), `ENABLE_VNPAY_ACCOUNT`, `ENABLE_INTERNAL_ACCOUNT`, `HEIGHT_IMAGE_SIGN_TYPE_INTERNAL` (chiều cao ảnh, đơn vị inch, mặc định 2), `SIGNATURE_INFO_IMG_GROUP` (ảnh chữ ký nhóm), `APPROVER_CAN_CHANGE_POSITION_SIGNS`, `CONFIG_LIMIT_SIZE_SIGN` (`{minWidth,maxWidth}`), `HISTORY_SIGN_REGISTRATTION_ARRANGE`, `SIGN_STEP_WORKFLOW_CONFIG_ENABLED`, `ENABLE_EMBEDDED_DIGITAL_SIGNTURE`.
  - RFA (`constants/index.tsx` v4): `VNPAY_SIGN_COUNTDOWN`, `HIDDEN_CONFIG_POSITION_REQUESTER`.
  - Phần lớn chỉ có ở v4. Ở v35, `prepare-settings.ts` chỉ thấy `HISTORY_SIGN_REGISTRATTION_ARRANGE` trong nhóm này; các cờ còn lại tôi không thấy (đã grep) nên v35 không dùng chúng.
- **Preview PDF và watermark:**
  - `PREVIEW_ENABLE_SHOW_WATERMARK` **không có trong FE** ở cả v35 lẫn v4. Chỉ BE v4 đọc: `attachment-minio.service.ts` `getFileAndConvert2pdfIfNeed` kết hợp `PREVIEW_ENABLE_SHOW_WATERMARK` và `FILE_TYPE_CAN_PREVIEW_WITH_WATERMARK` để quyết định tạo PDF kèm watermark.
  - v4 core có tham số `showWatermark` chạy từ `Attachment` -> `Preview` -> manager -> `attachmentService.preview(...)`, URL thêm `&showWatermark=true` và `&appName=`. v35 core `preview()` chỉ có 2 tham số, không có `showWatermark`; v35 có cơ chế khác là `downloadPdfWithWatermarkEnabled` (nút "tải PDF kèm watermark lịch sử phê duyệt" ở `FileMenu`).
  - `UpdatePositionDigitalSignModal` v4 gọi `attachmentService.preview({fileServerRelativeUrl, siteServerRelativeUrl})` không truyền `showWatermark` và không truyền `appName`, nên URL ra `appName=undefined` **[?]** (tôi chưa kiểm BE xử lý thế nào). Tôi cũng không tìm thấy nơi RFA v4 truyền `showWatermark=true`.
- **Ticket 91809, in chữ ký ảnh theo bước ([DOJI] tại `getInfoStepWithSign` của `request-service.ts`):**
  - v35: `getSettingAsObject('EXPORT_EFORM_MERGE_FIELD_CONFIG')` trả mảng `ExportEformMergeFieldConfig[]`, lấy phần tử có `templateId === rfa.eformSettings[0].id`, rồi `listStepConfig`. Mỗi phần tử `{stepName, listMergeField[]}`. Với mỗi cấu hình: tìm các step của vòng cuối có `stepName` trùng, lấy cái có `stepWorkflow` lớn nhất; `stepWorkflowMerge = stepOrigin||stepWorkflow`; tìm task `taskLasts` có `stepOrigin === stepWorkflowMerge`; nếu task `APPROVED` thì điền các merge field theo tên: chứa `completedDate_step` thì ngày `DD/MM/YYYY`, chứa `completedBy_step` thì họ tên, chứa `sign_step` thì thẻ `<img src=base64 width=...>`. Không có config thì quay về quy tắc cũ `sign_step_<stepOrigin>`.
  - v4: không có `EXPORT_EFORM_MERGE_FIELD_CONFIG`. Thay bằng `EXPORT_E_FORM_FOLLOW_UUID` (bật): key theo UUID bước (`completedDate_step_<uuid>`, `completedBy_step_<uuid>`, `jobTitle_completedBy_step_<uuid>`, `sign_step_<uuid>`), có nhiều người duyệt thì gom thành mảng `doc_step_<uuid>`; `FILTER_STEP_UUID_EXPORT_EFORM` là danh sách cặp `[step1, step2]` để loại key của step2 nếu cả hai cùng có. `uuidStep` lấy qua `mergeUUIDStepAndTasks`. Tắt cờ thì quay về `..._step_<stepOrigin||step>` (v4 thêm `jobTitle_completedBy_step_`).
  - Khác biệt khi merge: Doji dùng tên bước (`stepName`) làm khoá nhận diện, v4 dùng UUID (vững hơn khi đổi tên bước nhưng cần cấu hình lại template). Hai cơ chế khác tập setting nên template eform Doji hiện hành (`sign_step_<n>` tuỳ `listMergeField`) sẽ không khớp với key UUID của v4. Phải giữ nhánh `EXPORT_EFORM_MERGE_FIELD_CONFIG` nếu Doji còn dùng.
  - `getBase64Signature`: v35 lấy ảnh bằng pnp (`pnp.web.getFileByServerRelativePath(...).getBlob()`), v4 lấy bằng `fileService.getBuffer({appName: RFA})` ra base64 (không qua SharePoint). Cùng cách chọn chữ ký (theo `departmentInfo` rồi mặc định chữ ký đầu).

### Doji đã sửa gì

Thống kê từ `git log --since=2024-10-08` trên các thư mục ký số và RFA. Đa số commit chạm file liên quan là về recall/người dùng, không về ký số.

| Commit | Ngày | Nội dung | Liên quan ký số |
|---|---|---|---|
| `44c91080f9`, `5111da8ec5`, `d39aee77ce` (Ticket 91809) | 04-05/2025 | Thêm nhánh `EXPORT_EFORM_MERGE_FIELD_CONFIG` trong `request-service.ts` (`getInfoStepWithSign`), in chữ ký ảnh theo `stepName` | Trực tiếp (in chữ ký) |
| `c9cc956903` (Bug 91358) | 12/04/2025 | Lỗi hiển thị "quản lý chữ ký / chữ ký số" ở màn nhỏ, sửa `03.CreateSignatureModal.tsx` | Trực tiếp (UI chữ ký) |
| `92173887cd` (Task 118030) | 18/11/2026 | Gom API: `approveWorkflow` thêm `requestId, sendMailByTemplate, updateReferrers, shareOutside`; `DigitalSignModal` và `StampModal` bỏ `sendMailAfterApprove` và `breakPermissionAfterActionWorkflow`, chuyển `requestId` vào `approveWorkflow`; `startWorkflow(requestId, rfaRelatedItemsId?)`, `requestToChange`, `applyChange` nhận thêm tham số | Trực tiếp (sau ký) |
| `5cb6bdc999`, `a5e675606a`, `575aaf3254`, `7a594df87c`, `d9af59f99c`, `1da2aea581` | 03-08/2025 | Recall phê duyệt (nút recall, chặn khi có task support, khoá đồng thời) trong `ActionBar` | Gián tiếp (cùng file ActionBar) |
| `8b0267e827`, `a374eabd0c`, `d71f3b6e85`, `eb04091ca0` | 2024-10 đến 05/2025 | Import/export excel user (có cột `allowManageSignature` ở `03.ImportExcelModal.tsx`, `01.UserList.tsx`) | Gián tiếp (cờ quản lý chữ ký) |
| `670a2fddc4` và ba commit Ticket 92488 | 05/2025 | Thêm nhanh người dùng ở cơ cấu tổ chức (đụng `05.users`) | Gián tiếp |

Cụ thể Task 118030 khác v4 ở chỗ nào:
- v4 vẫn gọi `workflowService.breakPermissionAfterActionWorkflow(rfa.id)` sau ký và sau đóng dấu (có ở `workflow-service.ts` v4). Nếu BE Doji đã gom về một API (BE tự gửi mail và phân quyền), mà FE v4 gọi thêm thì có thể gửi trùng/phân quyền hai lần **[?]** (chỉ suy luận từ comment `// BE tự gửi mail + phân quyền sau khi phê duyệt`; chưa đọc BE).
- Ngược lại nếu dùng BE v4 với FE Doji (không gọi `breakPermission`) thì có thể thiếu bước phân quyền **[?]**.
- Signature `approveWorkflow` v4 đã chứa cùng 4 tham số mà Doji thêm (`requestId, sendMailByTemplate, updateReferrers, shareOutside`), nên phần này khả năng cao hai bên đã có chung hợp đồng cho `approve`; nhưng v4 chưa dùng `requestId` trong modal ký.

### Chưa chắc / chưa đọc

- BE: không đọc code BE. Chưa xác nhận BE v4 có còn route `POST digi-sign/sign` (không `:type`) hay `/can-sign-document`, và `request-sign-vnpay/sign` xử lý duyệt task thế nào sau khi xác thực VNPAY.
- `endpoint` của `DigiSignService`: v4 dùng `urlJoin(config.BACKEND_API_CORE, "digi-sign")`, v35 dùng `"digi-sign"` tương đối. Chưa kiểm `CrudServiceBase` v35 xử lý base URL ra sao.
- Chưa đọc hết `UpdatePositionDocumentSign` phần diff giữa bản core và bản RFA (hai copy có khác biệt khoảng 330 dòng thêm/230 xoá). Bản RFA là bản được modal import. Bản core xuất ra từ `index.ts` có thể dùng cho lib khác, chưa xác minh ai dùng.
- Chưa đọc `StampCard`, `DigitalSigningCard`, `DigiSignStatusModal`, `03.ImportExcelModal`, `RelatedItemDetail`, `RFAMobileDetail`/`ButtonAction` (chỉ xác nhận có điều kiện `showEmbeddedSignButton` tương tự). Không đối chiếu v35 mobile có ký nhanh riêng đến mức nào ngoài `DigitalSignModal`.
- `selectedDepartment` trong ký (v35 có Radio chọn chức vụ ở modal ký, v4 không thấy): chưa xác minh v4 xử lý ở đâu.
- Chưa chạy biên dịch hay test, mọi nhận định về "vỡ build" dựa vào đọc import/kiểu.
- Chưa so sánh chi tiết `PositionEditor`, `PageNav`, `99.icons`, `PickSignatureModal` nội bộ ngoài những gì đã đọc; chưa so sánh file diff thô trong `d:\project_ai\merge-code\report\v35-vs-v4\diffs`.


---

