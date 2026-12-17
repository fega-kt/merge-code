# Doji: danh mục AppSetting cần sửa khi chuyển sang non-sharepoint

- Site cũ: `https://1work.sharepoint.com/sites/dojisit/default.aspx`
- Site mới: `https://rfa-platform.sharepoint.net.vn/web/rfa/rfa.aspx`
- **Phạm vi đã chốt:** chỉ FE không deploy lên SharePoint nữa; backend vẫn dùng SharePoint (site `dojisit`) làm kho file, mẫu, avatar.
- Nguồn đối chiếu: DB `rfav2-doji`, collection `app-settings` (đọc ngày 2026-12-17).
- Tình trạng trên DB `rfa-platform` (đọc ngày 2026-12-17): mục đã xong tô xanh ✅; mục còn lại vẫn là giá trị site cũ. Cột "Giá trị hiện tại" là của DB `rfav2-doji`.
- Backend ghép link bằng `${APP_URL}#/rfa/rfa-detail/<id>` nên `APP_URL` là link gốc, **không** kèm `#/rfa/dashboard`.

## 1. Bắt buộc sửa (giá trị mới đã chốt)

| # | Key | Giá trị hiện tại | Giá trị mới |
|---|---|---|---|
| 1 | <span style="color:#16a34a">✅ `APP_URL`</span> | `https://1work.sharepoint.com/sites/dojisit/default.aspx` | <span style="color:#16a34a">`https://rfa-platform.sharepoint.net.vn/web/rfa/rfa.aspx` (đã đúng trên DB rfa-platform)</span> |
| 2 | `APP_URL_CORE` | `https://1work.sharepoint.com/sites/dojisit/default.aspx` | `https://rfa-platform.sharepoint.net.vn/web/rfa/rfa.aspx` |
| 3 | `RFA_LINK_DETAIL_TEMPLATE` | `http://shb.intranet.sharepoint/sites/intranet-office/default.aspx#/rfa/rfa-detail/:id` (rác từ site khác) | `https://rfa-platform.sharepoint.net.vn/web/rfa/rfa.aspx#/rfa/rfa-detail/:id` |
| 4 | `LINK_SITE_CREATE_COPY` | `http://shb.intranet.sharepoint/sites/intranet-office/default.aspx#/rfa` (rác từ site khác) | `https://rfa-platform.sharepoint.net.vn/web/rfa/rfa.aspx#/rfa` |

## 2. Cần sửa nhưng chưa có giá trị mới (cần chốt)

| # | Key | Giá trị hiện tại | Cần chốt |
|---|---|---|---|
| 5 | `SIGN_OUT_URL` | `https://1work.sharepoint.com/sites/dojisit/_layouts/closeConnection.aspx?loginasanotheruser=true` | link đăng xuất của hệ thống mới |
| 6 | `HELP_URL` | `https://1work.sharepoint.com/sites/dojisit/_layouts/15/settings.aspx` | trang trợ giúp mới (hoặc để trống) |

### 2b. GIỮ NGUYÊN vì kho file vẫn là SharePoint (chỉ FE không còn deploy lên SharePoint)

Chốt: backend vẫn lưu file / mẫu / avatar trên SharePoint site `dojisit`, chỉ phần FE chuyển sang `rfa-platform.sharepoint.net.vn`.
Các key trỏ kho file SharePoint vì vậy **không đổi**; chỉ cần SharePoint site đó còn truy cập được từ backend.

| # | Key | Giá trị | Ghi chú |
|---|---|---|---|
| 7 | `ROOT_DOMAIN` | `https://1work.sharepoint.com` | giữ nguyên (ghép với `siteContentUrl` ra link file đính kèm trên SharePoint) |
| 8 | `TEMPLATE_EXPORT_FOLDER_URL` | `/sites/dojisit/ExportTemplate` | giữ nguyên (thư mục mẫu export trên SharePoint) |
| 9 | `SITE_RELATIVE_URL_TEMPLATE_IMPORT_EXCEL` | `/sites/dojisit/ExportTemplate/mẫu import excel.xlsx` | giữ nguyên |
| 10 | `TYPE_UPLOAD` | `{RFA, ADMIN: BackendSharepointBE}` (rfa-platform) | giữ nguyên; trên prod `migrate-doji.js` seed thêm `ECM` |

## 3. Đổi theo domain API khi deploy

| # | Key | Giá trị hiện tại |
|---|---|---|
| 11 | <span style="color:#16a34a">✅ `URL_API_BACKEND_RFA`</span> | `https://dojisit-api.sharepoint.com.vn/api/rfa` → <span style="color:#16a34a">`https://rfa-platform.sharepoint.net.vn/api/rfa` (đã đúng trên DB rfa-platform)</span> |
| 12 | <span style="color:#16a34a">✅ `URL_API_BACKEND_ROOT`</span> | `https://doji.sharepoint.net.vn` → <span style="color:#16a34a">`https://rfa-platform.sharepoint.net.vn` (đã đúng trên DB rfa-platform)</span> |

## 4. Related item (Hồ sơ liên quan) của RFA

Cấu hình nằm ở collection `related-item-settings` (không phải `app-settings`), mỗi `type` một bản ghi.
Backend đọc `urlSiteSearch` + `searchApiUrl` khi tìm cross-site (`related-item.service.ts:192`); FE đọc `detailUrl`, `metaApiUrl`,
`permissionApiUrl`, `createUrl` để mở / tạo / kiểm quyền hồ sơ liên quan.

### 4.1. Bản ghi `type = rfa` (RFA liên kết RFA, 456 liên kết đang có) — cần sửa

| # | Field | Giá trị hiện tại (rfa-platform) | Giá trị mới |
|---|---|---|---|
| 13 | <span style="color:#16a34a">✅ `detailUrl`</span> | `https://1work.sharepoint.com/sites/dojisit/default.aspx#/rfa/search` | <span style="color:#16a34a">`https://rfa-platform.sharepoint.net.vn/web/rfa/rfa.aspx#/rfa/search` (đã đúng trên DB rfa-platform)</span> |
| 14 | <span style="color:#16a34a">✅ `metaApiUrl`</span> | `https://doji.sharepoint.net.vn/api/rfa/related-items/get-meta` | <span style="color:#16a34a">`https://rfa-platform.sharepoint.net.vn/api/rfa/related-items/get-meta` (đã đúng)</span> |
| 15 | <span style="color:#16a34a">✅ `permissionApiUrl`</span> | `https://doji.sharepoint.net.vn/api/rfa/related-items/permission/:id` | <span style="color:#16a34a">`https://rfa-platform.sharepoint.net.vn/api/rfa/related-items/permission/:id` (đã đúng)</span> |
| - | `createUrl` | `#/rfa/rfa-detail` | giữ nguyên (đường dẫn tương đối, không phụ thuộc domain) |

### 4.2. Bản ghi `type = rfa-cross-site` (RFA liên kết RFA site khác) — cần quyết định

Hiện trỏ về site demo của khách khác, không phải Doji: `urlSiteSearch`, `metaApiUrl`, `permissionApiUrl` = `https://eofficev3-demo-api.sharepoint.com.vn/api...`,
`detailUrl` = `https://1work.sharepoint.com/sites/eofficev3-demo/default.aspx#/rfa/search`.
Doji không có site thứ hai nên nên **tắt hoặc xóa** bản ghi này (nếu để, người dùng thấy loại "Hồ sơ trình site khác" nhưng tìm sẽ lỗi).

### 4.3. Bản ghi liên kết sang app khác (ngoài phạm vi core + rfa, nhưng có dữ liệu RFA liên kết)

RFA đang liên kết sang phiếu giao việc (AM): 245 bản ghi `rfa -> tms`, và 267 bản ghi `tms -> rfa`.
Các bản ghi `tms`, `tms-plan`, `tms-plan-task`, `dms` trong `related-item-settings` có `detailUrl` = `1work.sharepoint.com/sites/dojisit/...`
và `metaApiUrl` = `http://localhost:26293/...` (AM) hoặc `eofficev3-api.sharepoint.com.vn` (DMS). Nếu bỏ AM/DMS thì ẩn các loại này ở màn Hồ sơ liên quan.

### 4.4. AppSetting liên quan Related item

| Key | Giá trị hiện tại | Ghi chú |
|---|---|---|
| `USE_RELATED_INTEGRATION` | `true` | bật Related item mới, giữ nguyên |
| `URL_SITE_RELATED` | `[{"server":"https://rfav2-shb-api...","client":"http://shb.intranet.sharepoint/..."}]` | không có code core/rfa nào đọc, là rác từ site khác, có thể xóa |
| `URL_API_BACKEND_DMS` | `https://dojisit-api.sharepoint.com.vn/api/dms` | `request.service.ts:8075` gọi khi chia sẻ hồ sơ liên kết DMS; bỏ DMS thì không cần |
| `URL_API_BACKEND_AM` | không có trong DB | `request.service.ts:8076` đọc, chỉ cần khi dùng AM |
| `RELATED_ITEM_LOCK_AUTO_CREATE_ENABLED`, `RFA_CREATE_FROM_RFA_INHERIT_RELATED_ITEMS_ENABLED` | `true` | chỉ có ở rfa-platform, không phụ thuộc URL |

## 5. Avatar người dùng (màn Admin > Người dùng)

Endpoint `POST /eoffice-upload-avatar` (`user.controller.ts:547`) upload lên **SharePoint** qua PnP (`environment.spUrl` của backend + `siteServerRelativeUrl`).
Đã chốt vẫn dùng SharePoint làm kho file, nên **cấu hình theo SharePoint site `dojisit`** (không cần sửa code, không cần ẩn trường avatar).
Doji cũ (`ngo-frontend`) không dùng các key này, tức Doji chưa từng có upload avatar; đây là tính năng mới của v4.
Khi lưu user có đổi avatar mà thiếu cấu hình: user vẫn được lưu, sau đó báo "Tải lên avatar không thành công".

| # | Key / mục | Hiện tại (rfa-platform, rfav2-doji) | Cần làm |
|---|---|---|---|
| 16 | <span style="color:#16a34a">✅ `SITE_SERVER_RELATIVE_AVATAR_USER`</span> | <span style="color:#16a34a">đã config trên DB rfa-platform</span> | `/sites/dojisit/data/UserAvatars`. Đã xác nhận trên SharePoint: `/sites/dojisit/data` là site con "Data", `UserAvatars` là doc library trong đó (đang có 6 mục) |
| 17 | <span style="color:#16a34a">✅ `DOC_LIB_AVATAR_USER`</span> | <span style="color:#16a34a">đã config trên DB rfa-platform</span> | `UserAvatars` (tên doc library). FE có gửi lên nhưng endpoint backend **không đọc** (body chỉ lấy `siteServerRelativeUrl`, `base64`, `fileName`, `userId`), đặt cho đủ bộ, không ảnh hưởng |
| 18 | <span style="color:#16a34a">✅ `URL_TO_SITE_AVATAR_USER`</span> | <span style="color:#16a34a">đã config trên DB rfa-platform</span> | `/sites/dojisit/data` (site con chứa library avatar; chú thích code: "đường dẫn đến site hoặc subsite chứa doclib avatar user"). Chỉ dùng của app Admin, để **hiển thị** avatar khi mở user (`03.UserDetail.tsx:789`, ưu tiên hơn #16). Không đặt thì FE dùng #16 (đường dẫn đến library), chưa kiểm chứng chạy được nên nên đặt cho chắc |
| 19 | `environment.spUrl` của backend-core (Vault) | chưa kiểm tra | phải trỏ `https://1work.sharepoint.com/sites/dojisit` (backend tự ghép thêm `/data`) và tài khoản backend có quyền ghi vào library `UserAvatars` |

22 user đang có `avatar` cũ trỏ `/sites/amvn-intranet/...` và `1work.sharepoint.com/sites/ngosit/...` (không phải ảnh Doji) cần dọn hoặc để nguyên.

## 6. Không sửa / ngoài phạm vi core + rfa

- `USE_PREVIEW_FILE_SHAREPOINT_ONLINE` = `false`: giữ nguyên.
- `ERROR_ACCESS_DENIED_MORE_INFO`: không có code core/rfa nào đọc key này (chỉ là dữ liệu của app AM), không cần sửa.
- App khác: `QUICK_LINK`, `QUICK_LINK_AM`, `NOTIFICATION_APPS`, `ASSIGNMENT_URL_EXPORT_EXCEL`, `SITE_CONTENT_FULL_TEXT_SEARCH`,
  `TEMPLATE_EXPORT_FOLDER_TMS_URL`, `SITE_RELATIVE_URL_TEMPLATE_IMPORT_EXCEL_ASSIGNMENT`, `URL_API_BACKEND_DMS`, `DMS_*`,
  `TVTL_*`, `CONFIG_SITE_*`, `URL_SYNC_DMS_TO_TVTL`, `URL_SITE_RELATED`, `SP_ROOT_SITE_DATAROOM_URL`, `SIDEBAR_LINK`.
