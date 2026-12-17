# Danh sách cần test sau khi Doji merge xong (code v3.0.2 = v3.0.1 + Doji)

- Phạm vi: core + rfa + admin. Không gồm xe, phòng họp, AM, DMS, TVTL.
- Danh sách này **chọn lọc theo rủi ro thực tế** (những chỗ đã phát hiện lệch khi chạy trên SIT, các cờ mới, các thay đổi dữ liệu). Danh sách đầy đủ 870 ca nháp nằm ở `ca-test-doji.csv` và `BAO-CAO-CUM-VA-TEST-DOJI.md`.
- Môi trường test: DB `rfa-platform` (SIT). `rfav2-doji` là nguồn của prod, **chưa chạy** các script migrate.
- Ưu tiên: **P1** = chặn dùng hệ thống, phải pass trước khi lên prod; **P2** = quan trọng; **P3** = nên kiểm.
- Cách đánh dấu: mục đã test pass thì tô xanh `<span style="color:#16a34a">✅ ...</span>`, chưa test để `- [ ]`.

## 0. Điều kiện trước khi test

- [ ] Đã chạy migrate trên DB cần test (xem `CHECKLIST-CONFIG-DOJI-V3.0.1.md` mục 3): `workshift`, `groups` (description, unsignedName, `app`), `requests` (currentHandler, processedBy), `listing-configs` (2 script), email `TASK_REVOKE`.
- [ ] Đã seed AppSetting (checklist mục 2) và đổi các key site cũ (`doji/migrate/DANH-MUC-CAN-SUA-SITE-URL.md`).
- [ ] Đã build và chạy được `backend-core`, `backend-rfa`, `frontend-rfa`, `frontend-admin`. Tài khoản test: người trình, người duyệt, quản trị hệ thống, quản trị RFA.

## 1. Danh sách tờ trình (P1): dễ lệch nhất sau merge

Cột lấy theo cấu hình `listing-configs`. Sai tên cột hoặc thiếu `selectFields` thì ô trống dù dữ liệu có.

| # | Màn | Kiểm tra | Mong đợi | Ưu tiên |
|---|---|---|---|---|
| 1.1 | `/rfa/rfas/todo` (Cần xử lý) | Các cột ID, Số/Ký hiệu, Tiêu đề, Loại yêu cầu, Đơn vị trình, Người trình, Trạng thái, Thời hạn | Đủ dữ liệu, không ô trống | P1 |
| 1.2 | `/rfa/rfas/todo` | Cột Thời hạn khi trễ / sắp đến hạn | Chữ **đỏ / cam** đúng quy tắc (cột phải `focusable`) | P2 |
| 1.3 | `/rfa/rfas/upcoming` (Sắp xử lý) | Cột Loại yêu cầu, Đơn vị trình, Bước phê duyệt, Người phê duyệt | Có dữ liệu | P1 |
| 1.4 | `/rfa/rfas/active` (Đã xử lý) | Cột "Lựa chọn của bạn" | Icon và chữ **cùng một hàng** | P2 |
| 1.5 | `/rfa/rfas/active` | Phiếu có nhiều task xử lý (ví dụ phiếu 3460: yêu cầu bổ sung rồi phê duyệt) | **Mỗi task một dòng** (hành vi v3.0.2, đã chốt giữ). Doji cũ gộp một dòng theo phiếu: báo cho người dùng biết | P2 |
| 1.6 | `/rfa/rfas/all` (Toàn bộ) | Ngày phê duyệt, Tổng tiền, Số tiền đã tạm ứng / thanh toán / phải hoàn trả | Có dữ liệu với phiếu tạm ứng - thanh toán | P1 |
| 1.7 | `/rfa/rfas/kt` (Tạm ứng - thanh toán) | Cột ID, Số/Ký hiệu, Tiêu đề | Có ID. Cột "Tình trạng thanh toán" (checkbox) là tính năng mới của v4, Doji cũ không có: cấu hình sau | P1 |
| 1.8 | `/rfa/rfas/muasam` (Mua sắm) | ID, Ngày cần hàng, Tổng giá trị, Định mức, Hạn mức còn lại, Danh mục hàng hoá | Có dữ liệu | P2 |
| 1.9 | `/rfa/my/draft`, `approving`, `approved`, `all`, `shared-with` | Cột ID, Trạng thái, Loại yêu cầu, Đơn vị trình | Có dữ liệu | P1 |
| 1.10 | `/rfa/search` (Tra cứu) | Tìm theo mã, từ khóa; các cột | Kết quả đúng, cột đủ | P1 |
| 1.11 | Tất cả màn trên | Phân trang, sắp xếp theo cột, bộ lọc (Nhóm tờ trình, Loại tờ trình, Đơn vị) | Số lượng và thứ tự đúng | P2 |
| 1.12 | Số đếm ở sidebar (Cần xử lý, Sắp xử lý...) | So với số phiếu thực ở danh sách | Khớp | P2 |

## 2. Luồng phê duyệt tờ trình (P1)

| # | Kiểm tra | Mong đợi | Ưu tiên |
|---|---|---|---|
| 2.1 | Tạo phiếu mới, trình duyệt qua nhiều bước | Phiếu chuyển bước, người duyệt thấy ở "Cần xử lý" | P1 |
| 2.2 | Phê duyệt, từ chối, trả lại, yêu cầu bổ sung, hủy | Trạng thái và lịch sử đúng | P1 |
| 2.3 | **Thu hồi** phiếu đang chờ duyệt | Thu hồi được; email thu hồi dùng mẫu `TASK_REVOKE` (đã đổi mã từ `TASK_RECALL`) | P1 |
| 2.4 | Phiếu có nhiều vòng (trình lại) | Hiển thị số vòng nếu `SHOW_TOTAL_WORKFLOW_ROUND = true` | P2 |
| 2.5 | Người xử lý hiện tại (`currentHandler`) và người đã xử lý (`processedBy`) của phiếu cũ | Phiếu cũ vẫn xuất hiện đúng ở Cần xử lý / Đã xử lý của đúng người (đã migrate trên SIT: 1063→1110 và 1470→1474) | P1 |
| 2.6 | Tạo phiếu từ phiếu đã duyệt | Kế thừa chuỗi phiếu liên quan nếu `RFA_CREATE_FROM_RFA_INHERIT_RELATED_ITEMS_ENABLED = true` | P2 |
| 2.7 | Giao diện chi tiết phiếu | Tab "Trao đổi (n)" là **tab riêng** (v4), Doji cũ để thành thẻ trong tab Thông tin. Đây là khác biệt giao diện, thông báo cho người dùng | P3 |
| 2.8 | Cấu hình quy trình (Workflow setting) lọc theo category | Quy trình cũ chưa có category vẫn dùng được; QA xác nhận category cho từng loại trên prod | P2 |

## 3. Email, thông báo, nhắc hạn (P1)

| # | Kiểm tra | Mong đợi | Ưu tiên |
|---|---|---|---|
| 3.1 | Email gửi khi trình, duyệt, trả lại | Gửi được; **link trong email** mở đúng `https://rfa-platform.sharepoint.net.vn/web/rfa/rfa.aspx#/rfa/rfa-detail/<id>` (key `APP_URL`) | P1 |
| 3.2 | Email thu hồi | Nội dung theo mẫu `TASK_REVOKE` | P1 |
| 3.3 | Job nhắc hạn (mail trước hạn) | Gửi mail trước hạn theo `UPCOMING_DUE_JOB_SEND_MAIL_BEFORE_HOURS = 24` (đổi từ ngày sang **giờ**) | P2 |
| 3.4 | Job tính hạn xử lý | Có **ca làm việc năm 2027** cho `DOJI GROUP`; thiếu ca thì job mail im lặng và `getEndDate` báo lỗi. Test trước và sau khi tạo ca 2027 | P1 |
| 3.5 | Thông báo trong app (chuông) | Nhận thông báo, bấm vào mở đúng phiếu | P2 |
| 3.6 | PDF xuất từ phiếu | Link trong PDF dùng `APP_URL` mới | P3 |

## 4. Admin: người dùng, nhóm, đơn vị, quyền (P1)

| # | Kiểm tra | Mong đợi | Ưu tiên |
|---|---|---|---|
| 4.1 | Vào trang Admin | Tài khoản quản trị có quyền `AccessAdminPage` thì vào được (**QA gán quyền này cho nhóm quản trị trên prod**) | P1 |
| 4.2 | Mở và **lưu** một người dùng cũ | Lưu được. **Đã biết:** ô "Loại" (`type`) bắt buộc nhưng 1599 user đang trống `type` nên báo đỏ: chưa có script migrate, cần xử lý | P1 |
| 4.3 | Người dùng có tài khoản ký số | Với `MANAGE_SIGNATURE = true`: bảng ký số hiện, lưu không báo lỗi tên đăng nhập / mật khẩu ký số | P1 |
| 4.4 | Upload avatar người dùng | Lưu được, ảnh hiện lại khi mở user. Cần `SITE_SERVER_RELATIVE_AVATAR_USER`, `URL_TO_SITE_AVATAR_USER` và tài khoản backend có quyền ghi vào library `UserAvatars` | P2 |
| 4.5 | Mở và lưu một nhóm | Ô "Phân hệ sử dụng" đã có `Toàn bộ` (đã migrate `app`), lưu được | P1 |
| 4.6 | Tìm nhóm theo tên có dấu và không dấu | Tìm được (đã dựng `unsignedName`); mô tả nhóm hiển thị đúng (đã copy `displayName`) | P2 |
| 4.7 | Quyền `ManageOnLeave` (quản lý ngày phép nhân viên) | Chỉ vai trò được gán mới thấy. Không bắt buộc | P3 |
| 4.8 | Chọn người (people picker) | Sắp theo cấp bậc (`PEOPLEPICKER_SORT_JOB_LEVEL_ENABLED`), giới hạn theo đơn vị (`PEOPLEPICKER_LIMIT_BY_PNL_ENABLED`) | P2 |
| 4.9 | Import Excel đơn vị, người dùng, vai trò | Tải đúng file mẫu, import được (3 khóa `DEPARTMENT_TEMPLATE_IMPORT_EXCEL_INFO`...) | P2 |
| 4.10 | Home admin Option2 | Lưới 2 cột và badge số lượng (`HOME_OPTION2_GRID_ENABLED = true`) | P3 |
| 4.11 | Cột export danh sách người dùng | Có `jobTitle`, `code`, `directManager.fullName` | P3 |

## 5. Đính kèm, file, hồ sơ liên quan (P2)

| # | Kiểm tra | Mong đợi | Ưu tiên |
|---|---|---|---|
| 5.1 | Upload và tải đính kèm ở phiếu | Lên và xuống được; `TYPE_UPLOAD` có đủ khóa `RFA`, `ADMIN`, `ECM` | P1 |
| 5.2 | Xem trước file (preview) | Hiển thị đúng; file không hỗ trợ thì có cảnh báo, **video không bị chặn nhầm** (`PREVIEW_UNSUPPORTED_WARNING_ENABLED`) | P2 |
| 5.3 | Link file đính kèm | Mở đúng (phụ thuộc `ROOT_DOMAIN`, giữ SharePoint site `dojisit`) | P2 |
| 5.4 | Hồ sơ liên quan loại RFA | Tìm, thêm, mở phiếu liên quan; `detailUrl`, `metaApiUrl`, `permissionApiUrl` trỏ `rfa-platform.sharepoint.net.vn` | P1 |
| 5.5 | Khóa xóa liên quan tự tạo | Liên quan tạo tự động không xóa được (`RELATED_ITEM_LOCK_AUTO_CREATE_ENABLED`) | P2 |
| 5.6 | Loại "Hồ sơ trình site khác" (`rfa-cross-site`) | Đang trỏ site demo của khách khác: quyết định tắt hoặc xóa, rồi kiểm lại không còn lỗi | P2 |
| 5.7 | Xuất mẫu / import Excel theo mẫu | Mẫu lấy đúng từ `/sites/dojisit/ExportTemplate` | P2 |

## 6. Cấu hình, giao diện chung (P3)

| # | Kiểm tra | Mong đợi |
|---|---|---|
| 6.1 | Logo HTML tuỳ biến | Hiện logo Doji (`LOGO_APP_CUSTOM_HTML_ENABLED`) |
| 6.2 | Dashboard RFA | Hiển thị theo cấu hình Doji |
| 6.3 | Đa ngôn ngữ (vi / en) | Không lộ khóa dịch trống |
| 6.4 | Đăng xuất, trợ giúp | Link đúng (`SIGN_OUT_URL`, `HELP_URL`: **chưa chốt giá trị mới** trong `DANH-MUC-CAN-SUA-SITE-URL.md`) |
| 6.5 | Mở app từ địa chỉ mới `rfa-platform.sharepoint.net.vn` | Tải được, không lỗi CORS / chuyển hướng về site cũ |

## 7. Tính năng v4 mới, Doji cũ không có (chỉ cần biết, không coi là lỗi)

- Tab "Trao đổi" riêng (mục 2.7).
- "Đã xử lý": mỗi task một dòng (mục 1.5).
- Cột "Tình trạng thanh toán" ở màn Tạm ứng - thanh toán (mục 1.7).
- Trường "Phân hệ sử dụng" của nhóm, "Loại" của người dùng, upload avatar, quyền `AccessAdminPage`, `ManageOnLeave`.

## 8. Việc còn mở có thể làm test fail

- User trống `type` (mục 4.2): chưa có script.
- `SIGN_OUT_URL`, `HELP_URL`: chưa chốt giá trị.
- Ca làm việc 2027 cho `DOJI GROUP`: chưa tạo.
- Script `migrate-group-app.mongosh.js` và các script listing-configs trên **prod** (`rfav2-doji`): chưa chạy.
- Báo cáo đã ghi chưa build/type-check đủ 7 repo: nên chạy build trước khi test.

---

# Phần bổ sung: các mục cần test kỹ hơn

Nguồn: `BAO-CAO-MERGE-DOJI-V3.0.1.md` (mục 1, 4, 7, 8), `ca-test-doji.csv` (các ca P1 loại "Hồi quy conflict/chéo": 47 + 47 ca) và `CHECKLIST-CONFIG-DOJI-V3.0.1.md`. Mỗi mục có **cách test** và **bẫy hay gặp**. Cột "Cờ" cho biết phải bật AppSetting thì mới thấy tính năng; test **cả hai trạng thái bật và tắt** (tắt phải giống v3.0.1).

## 9. Code Doji đã port: test từng cờ (bật và tắt)

| # | Tính năng | Cờ | Cách test | Bẫy cần soi | Ưu tiên |
|---|---|---|---|---|---|
| 9.1 | Sắp người theo cấp bậc `jobLevel` | `PEOPLEPICKER_SORT_JOB_LEVEL_ENABLED` | Mở chọn người, tìm theo tên | Bật: cấp cao lên trước. Người **không có** `jobLevel` không bị mất khỏi danh sách; phân trang không lặp / sót người | P2 |
| 9.2 | Giới hạn org chart theo đơn vị | `PEOPLEPICKER_LIMIT_BY_PNL_ENABLED` | User thuộc đơn vị A mở chọn người | Chỉ thấy cây đơn vị A khi bật; user kiêm nhiệm nhiều đơn vị thấy đủ các đơn vị của mình | P2 |
| 9.3 | Khóa xóa phiếu liên quan tự tạo (cột `autoCreate`) | `RELATED_ITEM_LOCK_AUTO_CREATE_ENABLED` | Tạo phiếu từ phiếu, rồi thử xóa liên quan tự sinh và liên quan thêm tay | Tự sinh: không xóa được; thêm tay: xóa bình thường. Bản ghi cũ chưa có `autoCreate` coi như thêm tay | P1 |
| 9.4 | Kế thừa chuỗi phiếu liên quan (`idsRelatedItems`) | `RFA_CREATE_FROM_RFA_INHERIT_RELATED_ITEMS_ENABLED` | A → tạo B từ A → tạo C từ B | C thấy cả A và B; không nhân đôi; phiếu cũ chưa có `idsRelatedItems` vẫn mở được; có index và dữ liệu cũ (rủi ro đã ghi ở báo cáo mục 6) | P1 |
| 9.5 | Logo HTML tuỳ biến | `LOGO_APP_CUSTOM_HTML_ENABLED` | Đặt HTML logo, tải lại | Hiện đúng; tắt thì về logo mặc định; HTML có script không bị chạy | P3 |
| 9.6 | Cảnh báo preview file không hỗ trợ | `PREVIEW_UNSUPPORTED_WARNING_ENABLED` | Preview pdf, docx, xlsx, ảnh, **video**, file lạ (.zip, .dwg) | File lạ: có cảnh báo. **Video/file hỗ trợ không bị chặn nhầm** (lỗi cũ Bug 117564/118214). Có try/catch: preview lỗi không làm trắng trang | P2 |
| 9.7 | Home admin Option2 lưới 2 cột + badge | `HOME_OPTION2_GRID_ENABLED` | Mở Home admin | Bật: lưới 2 cột, badge đúng số; tắt: giao diện cũ; bấm thẻ chuyển đúng trang (đã đổi `getElementById` thành `onClick` ở bản Legacy) | P3 |
| 9.8 | Cột tuỳ biến ở trang tìm kiếm (`formatDate ?? format`) | không | `/rfa/search`, cột kiểu ngày | Ngày đúng định dạng, cột không khai `formatDate` vẫn hiện như cũ | P2 |
| 9.9 | Prop `setLoading` ở comment, `toolbarRightShrinkable` ở PageContainer | không | Gửi comment ở chi tiết phiếu; thu nhỏ cửa sổ ở trang có toolbar phải | Spinner bật rồi tắt đúng, không treo; toolbar không vỡ | P3 |
| 9.10 | TinyMCE toolbar trên mobile | không | Mở soạn thảo ở điện thoại / giả lập | Toolbar không tràn, đủ nút; desktop không đổi | P3 |

## 10. Code port thêm ở lượt 2 (đụng luồng phê duyệt, kỹ nhất)

| # | Thay đổi | Cách test | Mong đợi | Ưu tiên |
|---|---|---|---|---|
| 10.1 | `completedDate: null` khi mở lại task thu hồi | Gửi phiếu → thu hồi → người duyệt cũ mở lại task | Task mở lại không còn ngày hoàn thành; không xuất hiện ở "Đã xử lý" của người đó khi chưa xử lý lại | P1 |
| 10.2 | `updateReferrersAndNotify` (gọi từ approve, reject, return, keep-decision, request-to-change; `/update-referrers` gọi lại) | Thêm người nhận tham khảo (referrers) rồi lần lượt thực hiện 5 hành động trên | Người nhận tham khảo thấy phiếu và được báo; **không gửi trùng** thông báo; thêm referrer ở `/update-referrers` cũng báo | P1 |
| 10.3 | Joi và truyền `shareOutside` cho apply-change, skip, reject, return, keep-decision | Làm 5 hành động có / không bật chia sẻ ra ngoài | Request không bị Joi từ chối (HTTP 400); giá trị `shareOutside` lưu đúng | P1 |
| 10.4 | Bug 97311: **cố ý không làm** (không xóa action cũ khi thu hồi) | Thu hồi rồi xem lịch sử | Lịch sử giữ action cũ (hành vi v3.0.1). Nếu QA coi là lỗi: quyết cùng STT 76 | P2 |
| 10.5 | Nút thu hồi trên mobile RFA | Mở phiếu ở mobile | v3.0.1 **không có** nút, Doji có. Chờ PM (STT 57): ghi nhận, chưa coi là lỗi | P3 |

## 11. Hành vi nền v3.0.1 khác Doji cũ (người dùng Doji sẽ thấy khác)

Đây là chỗ "v3.0.1 thắng". Test xem có đúng thiết kế và có phá thao tác quen của người dùng Doji không.

| # | Thay đổi | Cách test | Bẫy | Ưu tiên |
|---|---|---|---|---|
| 11.1 | Che dữ liệu cá nhân khi tra cứu user (`stripPII`) | Tìm người ở chọn người, danh bạ | Màn Doji dựa vào số điện thoại / mã nhân viên: kiểm các màn đó còn hiện đủ không | P1 |
| 11.2 | Xóa principal (user, nhóm) là **xóa mềm** (Doji xóa cứng) | Xóa 1 user, 1 nhóm rồi tìm lại | Không còn trong chọn người; truy vấn không lọc `deleted` có lòi dữ liệu đã xóa không; tạo lại user cùng tên đăng nhập có bị trùng không | P1 |
| 11.3 | Subscriber ghi user / group / role / app-setting có xóa cache | Sửa quyền một người rồi người đó tải lại; sửa AppSetting rồi đọc lại | Thay đổi có hiệu lực ngay; nếu Redis dùng chung với dịch vụ khác, `resetAll()` xóa toàn bộ khóa (rủi ro STT 19): **không chạy chung Redis khi chưa chốt** | P1 |
| 11.4 | Endpoint `/getDataGroups` bị đổi tên (R5) | Mở danh sách nhóm ở RFA và admin | Không gọi API cũ (404); xuất Excel danh sách nhóm | P1 |
| 11.5 | Endpoint truy vấn user tự do không `@Permissions` (N44) | Gọi API bằng tài khoản thường | Ghi nhận rủi ro bảo mật của v3.0.1, không phải lỗi merge | P2 |
| 11.6 | Quản trị RFA (`groupAdmin`, `AdminRFA`) xử lý hộ; `SysAdminPermissionOverride` | Đăng nhập admin RFA, mở phiếu của người khác | Admin được thêm / xóa bước, đổi người duyệt; người thường **không** thấy nút. Nút duyệt / từ chối / trả lại theo policy mới | P1 |
| 11.7 | Tiêu đề phiếu tự viết hoa, tiêu đề mặc định ghép theo đơn vị | Tạo phiếu, để trống tiêu đề | Tiêu đề đúng quy tắc mới; người Doji quen nhập tay có bị ghi đè không | P2 |
| 11.8 | Hướng dẫn sử dụng ở header dùng `DocManual` (Doji: `GuideModal('UserManual')` + `HELP_URL`) | Bấm Trợ giúp | Dữ liệu HDSD cũ ở SharePoint (`/data/UserManual`) **không tự chuyển**; chốt `HELP_URL` hoặc nhập lại vào `DocManual` | P2 |
| 11.9 | Org: thêm đơn vị cùng cấp / cấp dưới trên UI, dừng hoạt động, xóa vĩnh viễn, kiêm nhiệm, điều chuyển, thêm / gỡ nhóm | Làm từng thao tác trên 1 đơn vị thử | Doji cũ chỉ import Excel; kiểm dữ liệu sau thao tác (người ở đơn vị bị dừng chuyển đi đâu), không làm hỏng cây | P1 |
| 11.10 | Master data: kích hoạt / ngừng / xóa vĩnh viễn + thùng rác | Xóa 1 master data đang được phiếu dùng | Xóa mềm cũ giờ chuyển sang thùng rác / xóa vĩnh viễn: phiếu cũ vẫn hiển thị đúng tên | P1 |
| 11.11 | App-setting: `value` bắt buộc là chuỗi, cần quyền `ManageAppSetting`; import Excel | Thêm / sửa / import | Giá trị boolean, JSON lưu thành chuỗi; AppSetting **thiếu `dataType`** bị từ chối | P1 |
| 11.12 | Reference-data có `appType`, `permission[]`, cache | Sửa danh mục đang dùng, import Excel danh mục | Phiếu cũ không mất giá trị; xóa danh mục đang dùng có cảnh báo | P1 |
| 11.13 | Healthcheck cache 5 giây | Gọi healthcheck liên tục | Chỉ trễ phản ánh tối đa 5 giây, không lỗi | P3 |

## 12. Ca làm việc và tính hạn xử lý (SLA)

| # | Kiểm tra | Cách test | Mong đợi | Ưu tiên |
|---|---|---|---|---|
| 12.1 | `getDueDate(pnl, hours)`, `getRemindDate` | Tạo phiếu có hạn xử lý theo giờ vào thứ 6 chiều, trước kỳ nghỉ | Hạn nhảy qua ngày nghỉ, đúng ca; so với Doji cũ cho cùng đầu vào | P1 |
| 12.2 | Ca theo đơn vị (`pnl`) | Đơn vị có ca riêng, đơn vị dùng ca chung `DOJI GROUP` | Mỗi đơn vị tính theo đúng ca | P1 |
| 12.3 | Năm 2027 | Tính hạn cho ngày 2027 | Cần có ca 2027; không có thì lỗi / job im lặng (đã ghi mục 3.4) | P1 |
| 12.4 | Màn ca làm việc admin | Thêm / sửa ca, thêm ca trùng | Kiểm trùng đúng (`checkExist`); sửa ca không làm lệch hạn của phiếu đang chạy | P2 |
| 12.5 | Nghỉ phép | Người duyệt nghỉ phép | Hạn và nhắc việc tính đúng, người được ủy quyền nhận việc | P2 |

## 13. Cron và job nền (`rfa-jobs`)

| # | Kiểm tra | Mong đợi | Ưu tiên |
|---|---|---|---|
| 13.1 | `CRON_SEND_MAIL`, `CRON_SEND_MAIL_SECOND`, `CRON_NOTIFICATION_NEED_TO_HANDLE_MAIL` chỉ chạy T2–T6 | Chạy vào ngày thường, **không** chạy T7 / CN; ngày không có ca làm việc job tự bỏ qua | P1 |
| 13.2 | Mail nhắc hạn trước 24 giờ | Phiếu còn dưới 24 giờ là có mail, không gửi lặp mỗi lần chạy | P1 |
| 13.3 | Mail "việc cần xử lý" tổng hợp | Người có phiếu tồn nhận 1 mail tổng hợp, số lượng khớp danh sách Cần xử lý | P2 |
| 13.4 | `NON_AWAIT_BREAK_PMS_REQUEST = true` | Duyệt phiếu có nhiều bước tuần tự | Không treo / không lỗi khi break quyền; quyền vẫn cập nhật đúng sau vài giây | P2 |
| 13.5 | `DEFAULT_ACTION_TRIGGER_POPOVER_PEOPLE_PICKER` | Mở popover chọn người ở hành động | Hành động mặc định đúng giá trị Doji | P3 |

## 14. Đa môi trường, build, hạ tầng

| # | Kiểm tra | Mong đợi | Ưu tiên |
|---|---|---|---|
| 14.1 | FE: biến bắt buộc `VITE_BACKEND_API_RFA` và `VITE_BACKEND_API_CORE` (Joi) | Env chỉ có `VITE_BACKEND_API` (kiểu cũ) báo lỗi lúc khởi động: kiểm env của rfa-platform đã có đủ | P1 |
| 14.2 | Bootstrap `mount.tsx`, reload khi `ChunkLoadError` | Deploy bản mới khi người dùng đang mở bản cũ: tải lại sạch, không vòng lặp reload | P2 |
| 14.3 | Hai backend tách (core, rfa), gateway chia route | Mọi API RFA qua gateway đúng; `TYPE_UPLOAD` đủ khóa | P1 |
| 14.4 | Build 7 repo (core-entity, core-lib, backend-core, backend-rfa, frontend-core, frontend-rfa, frontend-admin) | Build và type-check sạch; **báo cáo merge ghi chưa build** nên đây là cổng đầu tiên | P1 |
| 14.5 | Index và dữ liệu cũ sau khi thêm field (`idsRelatedItems`, `autoCreate`, `category`) | Khởi động không lỗi index; truy vấn phiếu cũ nhanh như trước | P2 |

## 15. Hồi quy chéo: nhóm hay vỡ khi nhiều bên cùng đổi

Chạy kịch bản **đầu cuối**, không test từng màn rời:

1. **Vòng đời một tờ trình tạm ứng - thanh toán:** tạo → trình 3 bước → bước 2 yêu cầu bổ sung → trình lại → duyệt cuối → xuất hiện ở `all` (đủ tiền) và `kt`. Kiểm: số tiền, ngày phê duyệt, trạng thái, email mỗi bước, link email, PDF.
2. **Thu hồi và làm lại:** trình → thu hồi → sửa → trình lại. Kiểm: `currentHandler`, `completedDate`, "Đã xử lý", email `TASK_REVOKE`, lịch sử.
3. **Người mới vào, người nghỉ:** tạo user ở admin (có `type`, ký số, avatar, nhóm "Toàn bộ") → gán vai trò → đăng nhập → tạo phiếu. Rồi xóa mềm user và kiểm các phiếu đang chờ người đó.
4. **Thay đổi cấu hình rồi kiểm tác động:** sửa AppSetting, role, nhóm → kiểm có hiệu lực ngay (cache), không phải khởi động lại.
5. **Nâng cấp dữ liệu cũ:** mở 10 phiếu **cũ nhất** (trước 2024) và 10 phiếu nhiều vòng: mở chi tiết, in PDF, xem file, xem liên quan, xem lịch sử.

## 16. Quy tắc chốt đạt / không đạt

- **Chặn lên prod (No-Go):** mục P1 ở phần 1, 2, 3, 4, 9.3, 9.4, 10, 11, 12, 13, 14.1, 14.3, 14.4 chưa pass; hoặc script migrate chưa chạy trên prod.
- **Cho lên, ghi nhận:** mục P2 / P3 lỗi nhỏ về giao diện; khác biệt đã liệt kê ở phần 7 và 10.4, 10.5.
- Mỗi lỗi ghi: mã mục (ví dụ `11.2`), môi trường (SIT / prod), tài khoản, bước làm lại, ảnh chụp.
