# Phân tích V4.PL.0 (origin/V4.PL.0) so với origin/v3.0.2 - nhóm CORE (5 repo)

Phạm vi: D:/temp7/v4/{backend-core-entity, backend-core-lib, backend-core, frontend-core, frontend-admin}. Chỉ đọc.
Cách làm: (A) `git log --no-merges origin/v3.0.2..origin/V4.PL.0` + đọc diff từng commit và `.plans/PLAN-*.md`; (B) so code từng file V4.PL.0 đổi (`git diff origin/v3.0.2...origin/V4.PL.0`), với file conflict thì so thêm `git diff <merge-base> origin/v3.0.2 -- <file>`.
Để biết "V4.PL.0 thực sự thêm gì lên trên v3.0.2" tôi chạy `git merge-tree --write-tree origin/v3.0.2 origin/V4.PL.0` với `GIT_OBJECT_DIRECTORY` trỏ vào thư mục tạm trong scratchpad (không ghi gì vào .git của repo, không đụng working tree/ref). Từ đó có "net effect" (diff giữa v3.0.2 và kết quả merge) và danh sách conflict thật. Số liệu net effect dưới đây là kết quả đó.

## 0. Tổng quan và phát hiện chính

| Repo | merge-base | tip v3.0.2 | tip V4.PL.0 | Commit V4.PL.0 (no-merge) | Conflict thật | Net effect V4.PL.0 lên v3.0.2 |
|---|---|---|---|---|---|---|
| backend-core-entity | 800be08 (2026-05-07) | 208dbd3 (12-09) | 800be08 (= merge-base) | 0 | không | 0 file (V4.PL.0 là tổ tiên của v3.0.2) |
| backend-core-lib | b57c0cf (05-19) | 9f7d3db (12-10) | c92d42d (10-26) | 8 (trong đó 3 là docs-sync bot) | 3 file | 7 file (+286/-148) |
| backend-core | 049fd2b (05-19) | ef803d5 (12-10) | fd68a19 (11-07) | 7 | 3 file | 5 file (+40/-3) |
| frontend-core | ec6b1cf (06-18) | 8b3b260 (12-10) | 32bffa9 (12-14) | 28 | 6 file (CLAUDE.md, package.json, Json.tsx, NativeCell.tsx, PeoplePicker.tsx, prepare-settings.ts) | 21 file (+1447/-13) |
| frontend-admin | b264d57 (04-29) | e0836f7 (12-10) | 95364a3 (07-22) | 2 | 0 | 6 file (+49/-16) |

Ghi chú số commit: cột "Commit V4.PL.0 (no-merge)" đếm không tính merge. Số bạn đo (12/14/4/41) gồm cả PR-merge commit; chênh đúng bằng số merge (core-lib 4, backend-core 7, frontend-admin 2, frontend-core 13), nên không có mâu thuẫn.

Phát hiện quan trọng (chi tiết ở từng mục):
1. V4.PL.0 là nhánh cũ: merge-base cách v3.0.2 từ 68 đến 400 commit. V4.PL.0 không xóa file nào so với merge-base (đã kiểm `git diff --name-status -M <mb> origin/V4.PL.0 | grep ^D` = rỗng cả 5 repo). Mọi file "D" khi so trực tiếp V4.PL.0 với v3.0.2 là do V4.PL.0 chưa có, không phải xóa cố ý.
2. Rất nhiều commit V4.PL.0 đã có tương đương trong v3.0.2 (cherry-pick hoặc làm lại giống hệt): 112754 BE (user.service), "PL_Merge Bug" principal (directManager), 111837 paste ngày, 118749 logout, 119058 useFsAccessApi, phần ATTACHMENT của 112608 (NativeCell), phần recent của PeoplePicker. Net effect = 0 ở các phần này.
3. Việc V4.PL.0 thật sự còn cần mang sang: 112014 + 116794 (digi-sign validSigns), `.length` đổi điều kiện (nghi lỗi), build.js/webpack, user.controller update-digi-sign (ảnh chữ ký), compose/Dockerfile ipv4first, 115118 (form-generator defaultValueInstep), 112608 (race syncAttachments), 112807 (dấu * bảng), 112788 (minWidth), validate.ts `value`, 119011 MobileAppPromotion, FE admin (excel + env/pipeline V4.PL.0).
4. Có 4 điểm VÊNH ngầm hoặc rủi ro logic mà git không báo conflict (xem mục 6): (a) digi-sign `missingDepartments.length` bị đảo điều kiện; (b) `active:true` làm mất chữ ký INTERNAL cũ; (c) Json.tsx `fieldRules` hoist mất tính "fresh" của rule; (d) version @ngo/* không khớp giữa các repo.
5. An ninh: file `.azure-pipelines/azure-pipelines.claude.yml` chứa ANTHROPIC_API_KEY viết cứng (chuỗi bắt đầu `sk-ant-api03-`) ở cả v3.0.2 lẫn V4.PL.0 trong backend-core-lib, backend-core, frontend-core (và v3.0.2 ở entity, frontend-admin; ở entity thư mục tên sai chính tả `.azure-pipilines`). Tôi không chép khóa ra đây. Đề nghị thu hồi/xoay khóa (xem quyết định 12).

---

## 1. backend-core-entity

### A) Theo commit
`git log --no-merges origin/v3.0.2..origin/V4.PL.0` = rỗng. `git merge-base --is-ancestor origin/V4.PL.0 origin/v3.0.2` = đúng. Tip V4.PL.0 800be08 "thêm trường" (2026-05-07) đã nằm trong lịch sử v3.0.2. Xác nhận: V4.PL.0 không có commit riêng.

### B) Theo code
Không có gì để so từng hàm. Chỉ cần ghi chú cho các repo phụ thuộc:

| Hạng mục | V4.PL.0 | v3.0.2 | Ghi chú |
|---|---|---|---|
| version `@ngo/backend-entity` (package.json:3) | 0.1.68 | 0.2.28 | v3.0.2 hơn 83 commit |
| `UserEntity.allowManageSignature` (user.entity.ts:145 V4.PL.0, :146 v3.0.2) | có (default false) | có | V4.PL.0 controller dùng field này, không cần entity mới |
| `IDocumentBorrowStatus.CONFIRMED` (request.entity.ts) | không | có | RFA, ngoài phạm vi V4.PL.0 |
| entity mới trong v3.0.2 (applications-integration, email-notification-log, file-cache, notification-user-state, user-manual-doc; cột user.mainPernr/branch/exceptation/positionCode/azureObjectId, group.exceptation, related-item.autoCreate, ...) | không | có | V4.PL.0 chạy trên v3.0.2 sẽ sinh thêm collection/field mới; chỉ ảnh hưởng V4.PL.0 khi deploy bản v3.0.2 |

Phân loại:
1) V4.PL.0 thêm sạch: không có.
2) VÊNH: không có.
3) V4.PL.0 bớt/lệch: 65 file khác biệt (14 thư mục entity, plans, pipeline) đều do nhánh cũ, không có xóa cố ý.
4) Setting/config: không có thay đổi từ PL. Việc cần làm: backend-core-lib/backend-core của V4.PL.0 phải pin entity 0.2.28 (xem mục 2).
Index/unique mới của v3.0.2 (ví dụ `@Unique` partial index trên `user.azureObjectId`, index trên file-cache, email-notification-log) sẽ được tạo khi bản v3.0.2 chạy lần đầu trên DB Phú Long. Chưa xác minh MikroORM Mongo của dự án có tự tạo index khi khởi động hay cần chạy ensureIndexes thủ công.

---

## 2. backend-core-lib (`@ngo/backend`)

### A) Theo commit (nhóm theo chức năng)

| Nhóm | Hash | Nội dung | Ở trong v3.0.2? |
|---|---|---|---|
| Bug 112014 "Không thiết lập được chữ ký nội bộ" | 6967757 (thaihk, 07-01), docs 178a336 | Viết lại `DigiSignAccountService.validSigns` chạy song song (Promise.all), đổi `find` sang `active: true`, `createDigisignInternalAccout` đổi `missingDepartments.length === 0` thành `.length`, `getUsersAndAccounts` đổi `$lookup` localField/foreignField sang let+pipeline, `active: true` khi tạo account; build.js (terser song song), webpack TerserPlugin parallel, script `build` | Không. Phần này PL-only |
| Bug 116794 "Không hiển thị chữ ký trong popup ký số" | cf466ee (sonni, 10-26), docs c92d42d, plan `.plans/PLAN-116794.md` | `validSigns` đọc lại user hiện tại từ DB (`userService.findById`) thay vì `getCurrentUser()` đã cache (Redis/in-memory 30 phút) | Không. PL-only |
| Bug 112754 "Xuất excel user" (BE) | 0b76cb7 (sonni, 07-22), plan `.plans/PLAN-112754.md` | `UserService.getDataUsers`: `$lookup` groups/directManager dùng localField/foreignField, sort+limit trước lookup (`canSortBeforeLookup`), bỏ count riêng khi exportExcel, `allowDiskUse`, bỏ collation vi | Có, giống hệt (v3.0.2 `4904a21 Tối ưu aggreate user`, `canSortBeforeLookup` xuất hiện 4 lần trong user.service.ts). Net = 0 |
| "PL_Merge Bug" | e9e8fc8 (thetvfxp, 07-29), docs a84ecf8 | `PrincipalService.getDirectManagerLookupStages` + project directManager/gender/dob/joinDate trong `getUserAndGroupInDpm` | Có, giống hệt (v3.0.2 `eb89c63`). Net = 0 |
| Pipeline review | 249f6d1 (TanDN, 07-09) | thêm `.azure-pipelines/azure-pipelines.claude.yml` | Có file giống hệt. Net = 0 |

### B) Theo code (từng hàm)

File: `libs/00.core-service/src/services/digi-sign-account/digi-sign-account.service.ts` (CONFLICT)

| Hàm / vùng | V4.PL.0 làm gì | v3.0.2 làm gì kể từ merge-base | Loại trừ? | Đề xuất |
|---|---|---|---|---|
| import dòng 20-35 (conflict git) | V4.PL.0 dòng 22 `import { compact } from 'lodash'` và vẫn giữ dòng 24 `import { NJRS_REQUEST } from 'nj-request-scope'` | v3.0.2 bỏ `nj-request-scope`, import `NJRS_REQUEST` từ `../../../../00.core-shared/src` (dòng 31) vì commit ad07040 "migrate các import NJRS_REQUEST"; giữ `compact, concat, flatten` | Không loại trừ, chỉ cần chọn đúng | GỘP: lấy import của v3.0.2 (NJRS_REQUEST từ core-shared), nhưng dùng `import { compact } from 'lodash'` của V4.PL.0 (V4.PL.0 không còn dùng concat/flatten). KHÔNG giữ dòng `nj-request-scope` vì v3.0.2 đã gỡ gói này khỏi package.json (nestjs-cls thay thế); nếu giữ sẽ trùng định danh và lỗi build |
| `validSigns` (V4.PL.0 dòng ~93-180) | Viết lại: Phase 1 `Promise.all([repository.find({active:true}), appSetting SIGNATURE_IMAGE_TYPE_SIGN_INTERNAL, userService.findAll(userIds), userService.findById(dbUser.id)])`, Phase 2 tải ảnh SharePoint song song | Không đổi thân hàm (chỉ đổi dòng import). Dòng 116 v3.0.2 còn `$or:[{type!=INTERNAL, active:true},{type:INTERNAL}]` | Không (v3.0.2 chưa đụng thân hàm) | LẤY V4.PL.0 cho thân hàm. Xem rủi ro bên dưới |
| `createDigisignInternalAccout` dòng 260 | `missingDepartments.length &&` (truthy) | không đổi (`=== 0`) | Không | NGHI LỖI của V4.PL.0: xem mục rủi ro R1. Cần dev V4.PL.0 xác nhận trước khi lấy |
| `getUsersAndAccounts` pipeline (lưu ý: có thể đây mới là chỗ sửa thật của 112014; `$lookup` localField+foreignField kèm pipeline cần MongoDB >= 5.0, phiên bản Mongo của V4.PL.0: chưa xác minh) | `$lookup` đổi sang `let/pipeline` với `$eq:['$user','$$userId']`; filter account chính `$eq:[$ifNull($$acc.department,null), null]`; `$not:[...]` | không đổi | Không | LẤY V4.PL.0 (về ý đồ tương đương). Chưa chạy thử trên Mongo thật: chưa xác minh |
| tạo account (dòng ~623) | thêm `active: true` vào `addOne` | không đổi | Không | LẤY V4.PL.0, kèm migration cho dữ liệu cũ (R2) |

Rủi ro chi tiết:
- R1 (nghi đảo điều kiện, mức CAO, chưa xác minh bằng chạy): điều kiện gốc là "đã có tài khoản chính VÀ đã đủ tài khoản kiêm nhiệm (không còn thiếu) VÀ bật kiêm nhiệm thì throw 'Người dùng đã tạo tài khoản ký số'". V4.PL.0 đổi `=== 0` thành `.length`, tức throw khi vẫn còn phòng ban kiêm nhiệm CHƯA tạo account, và không throw khi đã đủ. Đây chính là trường hợp cần tạo account kiêm nhiệm, nên có thể chặn tính năng. Ghi chú: pipeline `getUsersAndAccounts` đã lọc bỏ user không thiếu gì (`$match hasMainAccount:false OR missingDepartments != []`), nên nhánh `=== 0` gốc gần như không bao giờ chạy tới; có thể dev V4.PL.0 cố ý sửa theo hướng khác. Phải hỏi tác giả commit 6967757 (thaihk).
- R2 (mức CAO với dữ liệu cũ): `validSigns` bây giờ chỉ lấy account `active: true` cho MỌI loại, kể cả INTERNAL. Entity `DigiSignAccountEntity.active` là `nullable`, không có default (digi-sign-account.entity.ts:36 ở entity). Account INTERNAL đã tạo trước đây không có `active` sẽ biến mất khỏi popup ký số. V4.PL.0 chỉ sửa cho account tạo mới (`active:true` khi tạo). Cần script cập nhật dữ liệu V4.PL.0: set `active:true` cho account type INTERNAL có `active` null (tên giá trị enum TypeSign.INTERNAL: chưa xác minh).
- R3 (thấp): khi truyền `userIds` mà không tìm thấy user nào, V4.PL.0 fallback về chữ ký của người dùng hiện tại (`paginatedUsers.length ? ... : currentUserSign`), bản gốc trả rỗng. Có thể hiện chữ ký của chính người trình thay vì của người ký đích.
- R4 (thấp): `findById` khi user không tồn tại (PLAN-116794 cũng ghi "chưa kiểm chứng").
- R5 (thấp): `Promise.allSettled` nuốt lỗi ảnh SharePoint, không log (PLAN-116794 đã nêu).

File: `libs/00.core-service/README.md` (CONFLICT): do bot DOCS-SYNC. v3.0.2 thêm 1661 dòng, V4.PL.0 thêm 57 dòng. Đề xuất: lấy v3.0.2 và chạy lại bot docs-sync, không gộp tay.

File: `package.json` (CONFLICT, chỉ dòng 4 `version`): v3.0.2 `0.7.81`, V4.PL.0 `0.7.50`. Các phần khác tự gộp: V4.PL.0 đổi script `build` (dòng 10) thành `nx run-many --targets=build,build-js --configuration=production`; v3.0.2 đổi dep `@ngo/backend-entity` 0.2.28, bỏ `express-http-context` và `nj-request-scope`, thêm `nestjs-cls`. Đề xuất: lấy version mới hơn 0.7.81, tăng lên (ví dụ 0.7.82) vì nội dung đã đổi; giữ dep entity 0.2.28 của v3.0.2.

Các file merge sạch (V4.PL.0 thêm):

| File | Thay đổi V4.PL.0 | Nhận xét |
|---|---|---|
| build.js | viết lại: terser JS API `minify`, song song theo CPU (`os.availableParallelism`) | `require('terser')` và `glob` không khai báo trực tiếp trong package.json (chỉ có `terser-webpack-plugin`), chạy được nhờ phụ thuộc bắc cầu. Chỉ dùng trong `build-ts`, không dùng trong `build`. Rủi ro thấp |
| webpack.config.js | `TerserPlugin({ parallel: true })` | thấp |
| package.json script `build` | `nx run-many --targets=build,build-js` (một lệnh) | cần nx >= 16 (repo dùng nx 17.1.3). Thứ tự chạy build rồi build-js chưa xác minh giống bản cũ |
| .plans/PLAN-112754.md, PLAN-116794.md | tài liệu | PLAN-112754 tự ghi rủi ro "bỏ collation vi" nhưng phần code này đã có trong v3.0.2 nên cũng áp dụng cho v3.0.2 |

Phân loại:
1) V4.PL.0 thêm sạch: build.js, webpack.config.js, script build, 2 file plan, README (bot).
2) VÊNH: digi-sign-account.service.ts (import), package.json (version), README.md (bot).
3) V4.PL.0 bớt/lệch: 203 file khác so với v3.0.2 là do cũ (SharePoint upload session `attachment-sp-session/*`, `azure-ad-sync/*`, hàng loạt `.plans/*`, `.codegraph`, README...). Không có xóa cố ý.
4) Setting/config: xem R2 (data fix `active`); app setting key đọc trong validSigns: `SIGNATURE_IMAGE_TYPE_SIGN_INTERNAL` (=1 là chỉ dùng ảnh chữ ký), `ENABLE_INTERNAL_DEPARTMENT_ACCOUNT`, `ENCRYPT_URL_DIGI_SIGN_PDF`. Các key này đã có sẵn (không phải key mới của V4.PL.0). Node: package.json repo này không khai báo engines.

---

## 3. backend-core

### A) Theo commit

| Nhóm | Hash | Nội dung | Ở trong v3.0.2? |
|---|---|---|---|
| Bug 112014 (BE) | 66d56b6 (thaihk, 07-01); merge e897845 | chỉ nâng `@ngo/backend` + yarn.lock | PL-only (phụ thuộc core-lib 112014) |
| Bug 112754 (BE) | de470f1 (sonni, 07-22); merge 69b292e | chỉ nâng version core-lib | tương đương đã có (core-lib v3.0.2) |
| PL_Merge Bug | 66a26a1 (07-29); merge b901126 | nâng core-lib | như trên |
| Pipeline Phú Long | 5226991 (MinhHieu, 07-08); merge afebbcf | `.docker/docker-compose.phulong.yml`: host traefik `phulongsit-api.sharepoint.com.vn` thành `phulong.sharepoint.net.vn` | PL-only |
| Upload ảnh chữ ký | 8700958 (thetv, 10-23); merge 37001ca | `UserController.updateDigiSignatures` (`POST /user/update-digi-sign`): bỏ `@Permissions(ManageUser)`, thêm kiểm tra tay | PL-only |
| update version | 1b60a4b (sonni, 10-26); merge 267b199 | `@ngo/backend` 0.7.50 | PL-only |
| task 117274 | e8a0920 (tienpt, 11-06); merge fd68a19 | Dockerfile: node 20 lên 24, `NODE_OPTIONS="--openssl-legacy-provider --dns-result-order=ipv4first"`. Lý do ipv4first chưa xác minh | node 24 đã có trong v3.0.2; ipv4first là PL-only |

### B) Theo code

| File / hàm | V4.PL.0 | v3.0.2 (kể từ mb) | Loại trừ? | Đề xuất |
|---|---|---|---|---|
| `libs/00.core/src/controllers/user/user.controller.ts:463-480` `updateDigiSignatures` (merge sạch) | bỏ `@Permissions(ManageUser)`. Thêm `@CurrUser() currentUser`; nếu không có quyền ManageUser và `!dbUser.allowManageSignature` thì 403; nếu không phải admin thì ép `updateUserId = currentUser.dbUser.id` | không đổi hàm này (chỉ đổi import, bỏ `fixEntityResponse`, `MinioFileManual`, thêm `MasterDataCacheService`...) | Không | LẤY PL. Kiểm tra: import `HttpException, HttpStatus, CurrUser, ErrorCode, CurrentUser` đều có sẵn trong file kết quả merge (user.controller.ts dòng 9,10,23,26,43). Cần `allowManageSignature` bật cho user (setting dữ liệu, xem mục 4) |
| `Dockerfile` (CONFLICT) | `node:24-alpine` (hai stage); `NODE_OPTIONS="--openssl-legacy-provider --dns-result-order=ipv4first"` | node 24, thêm `RUN apk add python3 make g++ vips-dev`, `npm_config_nodedir`, cài corepack mới, kiểm tra registry npm.fanxipan.net, `yarn install --immutable --inline-builds` có log lỗi, stage runtime thêm `vips vips-dev` và `--platform=linux/amd64` | Không loại trừ về chức năng, nhưng V4.PL.0 Dockerfile (thiếu vips/g++) sẽ hỏng khi gói `sharp` build từ source | GỘP: nền là Dockerfile v3.0.2, chỉ thêm tham số `--dns-result-order=ipv4first` vào dòng 47 `ENV NODE_OPTIONS`. `Dockerfile-job` V4.PL.0 không đổi, v3.0.2 có bản mới; nếu job cũng cần ipv4first thì thêm tương tự (chưa xác minh job có cần) |
| `package.json:63` (CONFLICT) `@ngo/backend` | 0.7.50 | 0.7.81 | Không | Lấy 0.7.81 của v3.0.2, sau khi core-lib hợp nhất và publish bản mới thì nâng lên đúng bản đó (ví dụ 0.7.82) |
| `yarn.lock` (CONFLICT) | khóa `@ngo/backend@0.7.50` + checksum | khóa `@ngo/backend@0.7.81` + `@ngo/backend-entity@0.2.28` + nestjs-cls... (92 dòng đổi) | Không | KHÔNG gộp tay: lấy yarn.lock v3.0.2 rồi chạy `yarn install` lại sau khi chốt version core-lib |
| `.docker/docker-compose.phulong.yml` (merge sạch) | host `phulong.sharepoint.net.vn`; `VAULT_SECRET_PATH=phulongsit` (không đổi); image `registry.fanxipan.net/eofficev4/backend-nodejs-core:phulong`; port 26292 | không đổi | Không | LẤY V4.PL.0 |
| `.azure-pipelines/azure-pipelines.phulong.yml` | không đổi từ 2025-12-24 (client: phulong, template 80.template, `deploy_sit` mặc định false) | template tồn tại | Không | giữ nguyên |

Phân loại:
1) V4.PL.0 thêm sạch: user.controller update-digi-sign, docker-compose.phulong.yml.
2) VÊNH: Dockerfile, package.json, yarn.lock.
3) V4.PL.0 bớt/lệch: các pipeline/compose khách khác (azurek8s-onprem, demov4-en, ocr, pico, sun...), `.plans`, `.headroom/*.db`, `semaphore.ts`, `temp-file-sweeper.ts`, `upload-part-limits.ts`, controller `attachment-sp-session`, `dmsv35-ecm-integration`... V4.PL.0 chưa có vì nhánh cũ. `.nvmrc` v3.0.2 = 24, V4.PL.0 = 20 (V4.PL.0 không sửa .nvmrc dù đã đổi Dockerfile sang 24: lệch nhẹ, lấy 24).
4) Setting/config: xem mục 7.

Lưu ý ẩn: `updateDigiSignatures` ở V4.PL.0 dùng `currentUser.canAccessAny` và `dbUser.allowManageSignature`. `dbUser` lấy từ cache user hiện tại (cùng cơ chế cache 30 phút nói ở PLAN-116794), nên bật `allowManageSignature` cho user có thể mất tối đa TTL mới có hiệu lực (suy luận từ PLAN-116794, chưa xác minh với controller này).

---

## 4. frontend-core (`@ngo/core`)

### A) Theo commit

| Nhóm | Hash | Nội dung | Ở trong v3.0.2? |
|---|---|---|---|
| Bug 111837 chặn trước/sau Date khi paste | fc19d25 (plan), c4dd4cd, 2b14765 (ver), merge e03bc04 | `Json.tsx` `onPaste`: kiểm `daysBeforeBlock/daysAfterBlock` cho cột DATETIME/DATETIMEORIGIN, `message.error` và không nhận paste | Có, giống hệt (v3.0.2 `7b28610`). Net = 0 |
| Bug 112608 lỗi lưu phiếu có file eform | 3afbb6e, 354659e (ver), 8b8cff2; merge 7d59b61, d02fc1c; plan PLAN-112608 | (a) `FormGenerator.syncAttachments`: đặt `atmSyncResolver.current` đồng bộ trước `triggerOnChange`, thêm `Promise.race` fallback 500ms. (b) `NativeCell`: ATTACHMENT gọi `onCellChange` ngay thay vì debounce | (b) có, giống hệt (v3.0.2 `7d9da69 Bug 110420`). (a) KHÔNG có, PL-only |
| Bug 112788 giao diện upload file trong bảng | 55d5e73, 51ff074; merge e2348a5; plan PLAN-112788 | `ResizableColumn.tsx`: `minWidth = c.columnProps?.minWidth \|\| 50` thay `50` cứng | PL-only. Lưu ý: plan nói về minWidth cột, tiêu đề bug nói "lỗi giao diện upload file trong bảng": chưa xác minh khớp bug gốc |
| Bug 112807 config bắt buộc nhập bảng | 00fb333, 8c1b358, a588b14; merge fba532c; plan PLAN-112807 | `Json.tsx`: hoist `fieldRules` thành `useMemo`, hiện dấu `*` khi rỗng và rule đầu `required` | PL-only (đang conflict) |
| PL_Merge Bug (PeoplePicker; bug 112126/112124 theo README V4.PL.0) | 208f8b9 (thetvfxp, 07-29), docs 2a45d02; merge ac38e96 | `PeoplePicker.tsx`: lọc/map "recent" theo type (User/Group) để làm phẳng `item.user`; phần còn lại là format dấu phẩy cuối | Đã có bản tốt hơn: `convertRecentToType` (useRecentPeoplePicker.ts:173) và cờ `ENABLE_PEOPLEPICKER_RECENT_CACHE` |
| Task 115118 tự điền "Ngày nhận" | 2d2642c (merge PR 35994), 68b8a0b, d00a004, bbe601e, 35db789, d8ec0a5 (docs); merge 3f19b41; plan PLAN-115118 | `FormGenerator`: `setDefaultValueIfEmpty`, `isCurUserApproverOfCurStep`; `01.field-base.ts`: `defaultValueInstep?`, `toStepUuid?`; `validate.ts`: EXPRESSION nhận biến `value` | PL-only (merge sạch). Cần frontend-rfa và backend-rfa đi kèm (mục 8) |
| Bug 118749 logout báo không tìm thấy đường dẫn | 9ce750c, b76e41f (ver); merge 1c6816b | `AccessDenied` nhận prop `logOut`; `msal.tsx`: `<AccessDenied logOut={() => instance.logoutRedirect()} />` | Có, giống hệt (msal.tsx:348 v3.0.2). Net = 0 |
| Task 119058 | 7e57900, 8bce681 (upvs); merge 0f4d542, dce2f80 | `Attachment.tsx`: `useFsAccessApi: false` | Có, giống hệt. Net = 0 |
| Task 119011 MobileAppPromotion | ba9258b, 8c2ee53 (xóa test), 27dd2e1, 17645e0; merge 32bffa9 (12-14) | Component mới `mobile-app-promotion/` (+819 dòng), export từ `components/index.ts`, I18N_NS `mobileAppPromotion`, setting `MOBILE_APP_PROMOTION`, `APP_LINK_BASE_URL`; version 2.4.20 | PL-only |

### B) Theo code

File conflict (6 file):

| File | V4.PL.0 | v3.0.2 (kể từ mb) | Loại trừ? | Đề xuất |
|---|---|---|---|---|
| `package.json:4` version | 2.4.20 | 2.4.19 | Không | Lấy 2.4.20 trở lên (khuyến nghị 2.4.21 nếu 2.4.20 đã publish với nội dung PL-only trên npm.fanxipan.net; chưa xác minh registry) |
| `CLAUDE.md:60` (dòng Form Generator) | thêm câu mô tả `defaultValueInstep`/`toStepUuid`/`setDefaultValueIfEmpty` | cùng dòng đó thêm các ghi chú Choice/DateTime (Bug 112359...) | Không, chỉ cùng dòng | GỘP: lấy dòng v3.0.2, nối thêm câu của V4.PL.0 ở cuối |
| `src/contexts/prepare/prepare-settings.ts` (cuối enum `AppSettingCode`, quanh dòng 1398-1440) | thêm `MOBILE_APP_PROMOTION`, `APP_LINK_BASE_URL` | thêm 7 key khác ở cuối enum (`DISABLED_EDIT_DOCUMENT_ATM`, `CUSTOM_API_PREFIX`, `CUSTOM_API_PREFIX_PATHS`, `LIST_VALUE_MEAN_TRUE_IMPORT_EXCEL`, `TABLE_COLUMN_RESIZE_ENABLED`, `KEEP_TABLE_COLUMN_WIDTH_ENABLED`, `GET_REMAININGDAYS_USER`) + nhiều key giữa enum + khối `prepareSettings` xử lý CUSTOM_API_PREFIX | Không (thêm key độc lập) | GỘP: giữ toàn bộ key v3.0.2 và thêm 2 key PL. Kiểm tra không trùng tên khóa trong enum |
| `fields/json/native-table/NativeCell.tsx:135-150` | `if (column.type === "ATTACHMENT") onCellChange(...) else triggerOnChangeRef...` (bản V4.PL.0) | cùng logic (Bug 110420), khác ở dấu phẩy cuối (prettier) | Không, giống hệt về chức năng | LẤY v3.0.2 (chỉ khác format) |
| `people-picker/PeoplePicker.tsx` (9 hunk) | lọc recent theo type, `handleSelected` không useCallback, `sortBy(value...)`, dep mảng không có `enableRecentCache` | `convertRecentToType`, gating `enableRecentCache`, `sortBy(compact(value)...)`, `handleSelected` useCallback, deps thêm `enableRecentCache`, `departmentCodes` | Không loại trừ, v3.0.2 bao trùm | LẤY v3.0.2 cho cả 9 hunk. Hệ quả cấu hình: gợi ý "gần đây" chỉ hiện khi bật setting `ENABLE_PEOPLEPICKER_RECENT_CACHE` (mặc định false, PeoplePicker.tsx v3.0.2 dòng ~378). V4.PL.0 trước đây luôn hiện recent. Cần chốt có bật cho V4.PL.0 không |
| `fields/json/Json.tsx:473-484` | xóa khối `fieldRules` cục bộ trong `validate()`, hoist `useMemo` (V4.PL.0 dòng 409): deps chỉ `[fieldConfig.rules]`; label hiện `iconRequired` khi `(!value \|\| value.length===0) && fieldRules[0].required===true` (kết quả merge dòng 453, 612-621) | reformat prettier cả file + thêm `eformId/eformFunctionService/fieldPath` trong validate + sync value/defaultRows | Không loại trừ, nhưng có rủi ro logic (R6) | GỘP: lấy v3.0.2 làm nền, thêm phần hiện dấu `*` của V4.PL.0 (label) nhưng GIỮ tính `fieldRules` bên trong `validate()` như v3.0.2 để luôn tươi; dùng bản memo riêng chỉ cho label. Xem R6 |

R6 (mức TRUNG BÌNH): `getRules` (validate.ts:131-133 v3.0.2) tính `requiredByExpression` ngay lúc dựng rule, bằng `data.formData`/`data.dataStore` tại thời điểm gọi. Trong V4.PL.0, `fieldRules` được dựng bằng `useMemo` chỉ phụ thuộc `fieldConfig.rules`, nên `formData` bị chụp theo giá trị lúc mount (state `formData` khởi tạo `{}`), và `validate()` dùng bản đó. Hệ quả: rule bảng JSON có `requiredByExpression` hoặc customValidator dựa trên formData/dataStore có thể dùng dữ liệu cũ khi Lưu/Trình, dẫn tới bắt hoặc bỏ sót lỗi. v3.0.2 dựng lại mỗi lần `validate()` nên không có vấn đề này. Cũng lưu ý điều kiện `fieldRules[0].required === true` chỉ xét rule đầu và chỉ xét `required` tĩnh, không xét `requiredByExpression`.

Các file merge sạch (V4.PL.0 thêm hoặc đổi) nhưng cần soi logic:

| File / hàm | V4.PL.0 làm gì | Nhận xét / rủi ro |
|---|---|---|
| `form-generator/FormGenerator.tsx:205-269` `isCurUserApproverOfCurStep`, `setDefaultValueIfEmpty`, `FormGeneratorRef.setDefaultValueIfEmpty` (dòng 101, 360-362) | Điền `defaultValueInstep` khi field trống, đúng bước `toStepUuid`, người dùng là approver, field không ẩn | Chỉ chạy khi nơi gọi (frontend-rfa) gọi `setMainFormDefaultValueIfEmpty()`. Bản v3.0.2 của frontend-rfa không có wiring này, nên nếu chỉ hợp nhất frontend-core thì tính năng nằm im, không hại. Cần `dataStore.curStepApprover` do frontend-rfa truyền (chỉ có ở V4.PL.0, mục 8) |
| `FormGenerator.tsx:~410-430` `syncAttachments` | `Promise.race([ new Promise(set resolver rồi triggerOnChange), timeout 500ms ])`, rồi `atmSyncResolver.current = undefined` | Sửa race của 112608. v3.0.2 đã có cơ chế upload song song/scheduler (SyncOptions: scheduler, uploadLog, resolver) gọi `atmRef.current.sync(undefined, options)`; vòng upload nằm TRƯỚC đoạn này nên không bị 500ms cắt. Rủi ro thấp nhưng nên test lưu phiếu có file lớn trên bản v3.0.2 |
| `field-config/01.field-base.ts` | thêm type `defaultValueInstep`, `toStepUuid` | chỉ type. Thấp |
| `validate.ts:~165` | `evaluate({ value, formData, ... })` cho customValidator EXPRESSION | Đổi ngữ nghĩa: expression nay có thêm biến `value`. Cần cho 115118 (rule "ngày nhận không được tương lai"). Dữ liệu cấu hình cũ không dùng tên `value` thì không ảnh hưởng. Thấp |
| `ResizableColumn.tsx:21,30,31` | minWidth theo cột | v3.0.2 có thêm cờ `TABLE_COLUMN_RESIZE_ENABLED` (resize nâng cao cho DefTable): khác component (DefTable vs native-table) nên không đụng; chưa xác minh hết trường hợp |
| `mobile-app-promotion/*` (MobileAppPromotion.tsx, utils) | component popup/banner gợi ý tải app mobile; đọc setting `MOBILE_APP_PROMOTION` (JSON: enabled, mode suggest/block, deviceTypes, androidUrl, iosUrl, appScheme, message vi/en, dismissDays...), props `isMobileBuild`, `isOfficeAddin` | Chỉ export. Phải có app chủ (frontend-rfa, hoặc admin) mount `<MobileAppPromotion/>` và truyền cờ từ `VITE_FX_MOBILE`, `VITE_FX_OFFICE_ADDIN`. Trong 5 repo này KHÔNG có nơi nào dùng (đã grep). Các AppSettingCode component dùng (`ACTIVE_IPAD_VERSION`, `PRIMARY_BUTTON_COLOR`, `COLOR_BUTTON_PRIMARY`, `TOPBAR_COLOR`, `APP_LOGO_RFA`, `APP_LOGO`, `APP_NAME`) đều có trong enum v3.0.2. Namespace i18n `mobileAppPromotion` cần có hoặc dùng text mặc định `DEFAULT_MOBILE_APP_PROMO_TEXT` của utils |
| `form-generator/README.md`, `people-picker/README.md`, `.plans/PLAN-*` | tài liệu (bot) | README `people-picker` do V4.PL.0 thêm 12 dòng "Fragile Area 6" mô tả fix 112126/112124 bằng code V4.PL.0 (filter+map trong showRecentUsers/handleSearch): sẽ lệch với code v3.0.2 (convertRecentToType). Khác biệt nhỏ: V4.PL.0 giữ item không có `.user` (`: item`), v3.0.2 loại bỏ item không có `.user`. Nên sinh lại README bằng bot sau merge |

Phân loại:
1) V4.PL.0 thêm sạch: 115118 (FormGenerator, field-base, validate), 112608(a), 112788, 119011, README/plan.
2) VÊNH: package.json, CLAUDE.md, prepare-settings.ts, NativeCell.tsx (format), PeoplePicker.tsx (v3.0.2 thắng), Json.tsx (gộp).
3) V4.PL.0 bớt/lệch: V4.PL.0 thiếu hàng loạt của v3.0.2 (upload song song/UploadScheduler, SP session upload `attachment-sp-session-service`, CUSTOM_API_PREFIX, ECM_INVALID_CHARACTER, preview unsupported warning, DefTable resize, related-item lock auto create, logo custom HTML...). Không có xóa cố ý (đã kiểm).
4) Setting/config: xem mục 7.

---

## 5. frontend-admin

### A) Theo commit

| Nhóm | Hash | Nội dung | Ở trong v3.0.2? |
|---|---|---|---|
| Pipeline/compose/env Phú Long | 9bf65ea (MinhHieu, 07-08); merge 5ad69b5 | xem B | PL-only |
| Bug 112754 FE: xuất excel user | eaa332d (sonni, 07-22); merge 95364a3 | `UserList.tsx` `exportExcel`: thêm cột `modified` vào nhánh ngày, đổi định dạng `DD/MM/YYYY` thành `DD/MM/YYYY HH:mm`; plan `.plans/PLAN-112754.md` | PL-only |

### B) Theo code

| File | V4.PL.0 | v3.0.2 | Đề xuất / rủi ro |
|---|---|---|---|
| `01.libs/07.admin/src/pages/public/06.setting/05.users/01.UserList.tsx:569-570` (merge sạch) | `f.includes('date') \|\| f==='created' \|\| f==='modified'` và format `DD/MM/YYYY HH:mm` | file đã đổi 51+/91- ở vùng khác, vùng exportExcel không đổi | LẤY PL. Thay đổi áp cho MỌI cột ngày (không chỉ modified): các cột `date*`, `created` giờ cũng có giờ phút (theo PLAN). Hợp đồng FE-BE: BE `getDataUsers` có `$project modified:1` (user.service.ts:725, :954) nên cột có dữ liệu |
| `.azure-pipelines/azure-pipelines.phulongsit.yml` | template `azure-pipelines.template.loadbalancer80-65.yml` thành `azure-pipelines.80.template.yml`; `tag: 'phulongadmin'` thành `'phulongsit'` | cả hai template đều tồn tại ở v3.0.2 | LẤY V4.PL.0 |
| `.docker/docker-compose.phulongsit.yml` | service `eofficev4-phulong-admin-web` thành `phulongsit-admin-web`; image tag `phulongadmin` thành `phulongsit`; router traefik `phulong-admin-web` thành `eofficev4-phulongsit-admin-web`; rule `Host(phulongsit-api.sharepoint.com.vn) && PathPrefix(/web/admin/)` thành `Host(phulong.sharepoint.net.vn) && PathPrefix(/web/admin)` (bỏ dấu `/` cuối) | LẤY PL. Rủi ro vận hành: đổi tên service và tag, container cũ `eofficev4-phulong-admin-web` trên host (nếu còn) sẽ thành mồ côi, cần dọn |
| `02.apps/01.main/env/phulongsit/.env.production` | API `https://phulong.sharepoint.net.vn/api`; logo `/sites/phulongsit/data/Logo/logo.svg`; loading `/sites/phulongsit/logo/loading.svg`; redirect `https://phulong.sharepoint.net.vn/web/admin/admin.aspx` (trước: phulongsit-api.sharepoint.com.vn, `/sites/phulongsit/eoffice/Logo/...`); giữ `VITE_TENANT=1work`, `VITE_GRAPH_APP_ID=ba343fef-...`, `VITE_NO_PREPARE_SP=YES` | LẤY PL. Đường dẫn logo thay đổi trong SharePoint site `phulongsit`: cần file tồn tại (chưa xác minh) |
| `02.apps/01.main/env/phulonguat/.env.production` | `VITE_REDIRECT_URL` đổi `/admin/admin.aspx` thành `/web/admin/admin.aspx`; bỏ comment `#no onpremise` ở dòng `VITE_NO_PREPARE_SP`; API vẫn `https://eoffice-uat.phulong.com/api`, tenant `diaocphulong` | LẤY V4.PL.0 |

Không có `package.json`/`yarn.lock` thay đổi từ V4.PL.0: sau merge `@ngo/core` = 2.4.19 (v3.0.2), V4.PL.0 cũ ghim 2.1.56. Script `build:phulongsit`, `build:phulonguat`, `serve:phulongsit` có ở cả hai nhánh (02.apps/01.main/package.json dòng 22-23, 31/36). Không thấy env/pipeline `phulongprod` trong repo này (chưa xác minh có repo hạ tầng riêng).

Phân loại:
1) V4.PL.0 thêm sạch: 6 file nêu trên.
2) VÊNH: không có.
3) V4.PL.0 bớt/lệch: v3.0.2 có thêm env/pipeline khách khác, `01.libs/07.admin/src/commons/misc/fieldVisibility.ts`, README, `.plans`, `CLAUDE.md`... V4.PL.0 chưa có (cũ), không xóa cố ý.
4) Setting/config: mục 7.

---

## 6. Kiểm tra logic ngầm xuyên repo (git không báo)

| # | Vấn đề | Chi tiết | Mức |
|---|---|---|---|
| H1 | Bảng version `@ngo/*` | xem bảng dưới | Cao |
| H2 | 112014/116794 chỉ ở core-lib V4.PL.0, backend-core V4.PL.0 chỉ nâng version | Nếu backend-core merge mà không publish core-lib mới, backend-core dùng core-lib cũ (không có fix chữ ký) | Cao |
| H3 | Digi-sign `.length` | R1 mục 2 | Cao (nghi) |
| H4 | Digi-sign `active:true` | R2 mục 2 | Cao |
| H5 | 115118 xuyên 3 repo | frontend-core V4.PL.0 (FormGenerator) + frontend-rfa V4.PL.0 (wiring `setMainFormDefaultValueIfEmpty`, `curStepApprover`) + backend-rfa V4.PL.0 (`resetMarkedFieldsForRequest` trong workflow.service.ts / workflow-start.service.ts) + cấu hình Mongo. Chỉ merge frontend-core thì tính năng không chạy | Trung bình |
| H6 | Json.tsx fieldRules stale | R6 mục 4 | Trung bình |
| H7 | PeoplePicker recent | v3.0.2 mặc định tắt recent (`ENABLE_PEOPLEPICKER_RECENT_CACHE`), V4.PL.0 trước đây bật | Thấp (cấu hình) |
| H8 | 119011 không có nơi dùng | Component đã export nhưng không có consumer trong 5 repo | Thấp |
| H9 | FE-BE `/user/update-digi-sign` | FE (frontend-core user-service.ts:462; frontend-admin UserDetail.tsx:201 truyền id người sửa; frontend-rfa 12.signature/01.SignatureListModal.tsx:86 truyền `currentUser.dbUser.id`) khớp hợp đồng với BE V4.PL.0 (không-admin bị ép `updateUserId` sang chính mình). NHƯNG service không kiểm quyền sở hữu account theo `item.id`/`dataDelete` (xem quyết định 7) | Cao (lỗ hổng phân quyền, suy từ đọc code) |
| H10 | FE-BE xuất excel | FE dùng `modified`; BE v3.0.2 đã trả `modified` | Đã khớp |
| H11 | Contract DTO | `allowManageSignature` có trong validation BE (user.validation.ts:18,119 ở v3.0.2) và entity/FE; V4.PL.0 BE không thêm DTO mới | Đã khớp |

Bảng version (package.json):

| Gói | merge-base | v3.0.2 | V4.PL.0 | Ghi chú |
|---|---|---|---|---|
| `@ngo/backend-entity` (entity repo) | 0.1.68 | 0.2.28 | 0.1.68 | |
| `@ngo/backend` (core-lib), dep entity | 0.5.70 / 0.1.68 | 0.7.81 / 0.2.28 | 0.7.50 / 0.1.68 | V4.PL.0 tự lệch: 0.7.50 chưa publish cùng entity 0.2.x |
| backend-core dep `@ngo/backend` | 0.5.70 | 0.7.81 | 0.7.50 | khớp nội bộ từng nhánh |
| backend-rfa (tham chiếu, ngoài phạm vi) dep backend / entity | - | 0.7.81 / 0.2.28 | 0.6.51 / 0.1.63 | V4.PL.0 backend-rfa lệch với V4.PL.0 backend-core (0.7.50): chưa xác minh có phải bản publish khác |
| `@ngo/core` (frontend-core) | 2.2.7-2 | 2.4.19 | 2.4.20 | |
| frontend-admin dep `@ngo/core` | 2.1.56 | 2.4.19 | 2.1.56 | V4.PL.0 không đổi |
| frontend-rfa (tham chiếu) dep `@ngo/core` | - | 2.4.19 | 2.4.20 | |

Trạng thái publish trên npm.fanxipan.net (0.7.50, 2.4.20 đã publish chưa, nội dung có khớp commit V4.PL.0 không): chưa xác minh.

---

## 7. SETTING / CONFIG cần có (nhóm 4)

| Loại | Mục | Chi tiết / nguồn | Repo |
|---|---|---|---|
| env khách | phulongsit | `02.apps/01.main/env/phulongsit/.env.production`: API/redirect `phulong.sharepoint.net.vn`, logo `/sites/phulongsit/data/Logo/logo.svg`, loading `/sites/phulongsit/logo/loading.svg`, tenant `1work`, graph app `ba343fef-be4a-455d-8d99-75b732cbdda6`, `VITE_NO_PREPARE_SP=YES` | frontend-admin |
| env khách | phulonguat | `https://eoffice-uat.phulong.com/api`, redirect `/web/admin/admin.aspx`, tenant `diaocphulong`, graph app `57c773de-fb14-4f1a-8a23-48253ec504a2`, logo `diaocphulong.sharepoint.com/sites/eoffice-uat/Logo/...` | frontend-admin |
| env khách | phulongprod | Không có trong 5 repo (chưa xác minh) | - |
| env FE | `VITE_FX_MOBILE`, `VITE_FX_OFFICE_ADDIN` | do app chủ truyền vào `MobileAppPromotion` (comment trong MobileAppPromotion.tsx:18-21). Chưa xác minh đã khai báo ở frontend-rfa | frontend-core / rfa |
| docker-compose | backend | `.docker/docker-compose.phulong.yml`: host `phulong.sharepoint.net.vn`, `VAULT_SECRET_PATH=phulongsit`, `VAULT_TOKEN=${VAULT_TOKEN}`, image `backend-nodejs-core:phulong`, port 26292, mạng ngoài `eoffice_default`. Lưu ý: tên "phulong" nhưng secret path là "phulongsit": xác nhận đây là SIT hay production | backend-core |
| docker-compose | admin | `.docker/docker-compose.phulongsit.yml` (đổi tên service/tag, xem mục 5) | frontend-admin |
| Dockerfile | node | V4.PL.0 và v3.0.2 đều `node:24-alpine`; `.nvmrc` v3.0.2=24, V4.PL.0=20; `engines.node >=20.0.0` (package.json backend-core). Thêm `vips`, `python3 make g++` cho `sharp` (chỉ có ở v3.0.2) | backend-core |
| Dockerfile | NODE_OPTIONS | V4.PL.0: `--openssl-legacy-provider --dns-result-order=ipv4first` (task 117274); v3.0.2 chỉ `--openssl-legacy-provider` | backend-core |
| pipeline | BE | `.azure-pipelines/azure-pipelines.phulong.yml` (`client: phulong`, template 80, `deploy_sit` false), pool `eoffice56` | backend-core |
| pipeline | FE | `azure-pipelines.phulongsit.yml` (template 80, tag phulongsit), `azure-pipelines.phulonguat.yml` (template.yml, tag phulonguat, `deploy_sit:false`), pool `Eoffice56` | frontend-admin |
| pipeline | AI review | `azure-pipelines.claude.yml` chứa API key viết cứng + PAT var group `AI-Implement`, clone `ngo-claude-review` | tất cả |
| package.json | version/deps | mục 6 | cả 5 |
| build | build.js / webpack.config.js | build.js: terser song song theo số CPU; webpack: TerserPlugin parallel. Chỉ ảnh hưởng tốc độ build, không đổi output | backend-core-lib |
| setting key DB (app-setting) | `MOBILE_APP_PROMOTION` (JSON), `APP_LINK_BASE_URL` | 119011. `APP_LINK_BASE_URL` mô tả "tên miền gốc link mở app trong email": trong 5 repo không có nơi nào đọc (kể cả BE), chưa xác minh nơi dùng (có thể backend-rfa/mail) | frontend-core |
| setting key DB | `ENABLE_PEOPLEPICKER_RECENT_CACHE` | bật để giữ hành vi recent như V4.PL.0 cũ | frontend-core (v3.0.2) |
| setting key DB | `SIGNATURE_IMAGE_TYPE_SIGN_INTERNAL`, `ENABLE_INTERNAL_DEPARTMENT_ACCOUNT`, `ENCRYPT_URL_DIGI_SIGN_PDF` | đang dùng bởi digi-sign; giá trị trên DB Phú Long: chưa xác minh | backend-core-lib |
| dữ liệu user | `users.allowManageSignature = true` | điều kiện để người không phải admin tự tải ảnh chữ ký qua `/user/update-digi-sign` | backend-core + admin |
| permission | `PermissionType.ManageUser` | không còn bắt buộc trên route `/user/update-digi-sign` (guard `@Permissions` bị gỡ, thay bằng kiểm tra trong thân hàm). Không có permission mới | backend-core |
| migration dữ liệu | digi-sign-accounts | set `active:true` cho account INTERNAL cũ chưa có `active` (R2) | DB |
| migration/entity | entity 0.1.68 sang 0.2.28 | collection/index mới (azureObjectId unique partial, file-cache, email-notification-log, notification-user-state, user-manual-doc...) | DB |
| eform config (115118) | `eFormSettings` JSON của template "Đề nghị đi công tác" (field `ngay_nhan` với `defaultValueInstep`, `toStepUuid`, rules) và lệnh Mongo `db['form-templates'].updateOne({_id: ObjectId('6a5b2295324ce207066ea6c0')}, {$addToSet:{disableWhenCloneRequest:'ngay_nhan'}})` | id/uuid trong PLAN-115118 là của template "Mai test", cần id thật của Phú Long | DB |
| i18n | namespace `mobileAppPromotion`; key `RFA_DETAIL-paste-date-block-violated` | có fallback text mặc định trong code | frontend-core |

---

## 8. Phụ thuộc ngoài 5 repo (chỉ ghi nhận, không phân tích)

- frontend-rfa V4.PL.0: 83 commit không có trong v3.0.2; có wiring cho 115118 (`05.FormGenerators.tsx`, `00.RFADetail.tsx`, `00.RFAMobileDetail.tsx`) và dùng `@ngo/core` 2.4.20.
- backend-rfa V4.PL.0: 88 commit; có `resetMarkedFieldsForRequest` cho 115118; dep `@ngo/backend` 0.6.51 / entity 0.1.63.

---

## QUYẾT ĐỊNH CẦN CHỐT

1. Digi-sign `createDigisignInternalAccout` điều kiện `missingDepartments`
   - Chức năng: tạo tài khoản ký số nội bộ kiêm nhiệm (backend-core-lib digi-sign-account.service.ts:260).
   - Lựa chọn: (a) giữ nguyên `=== 0` của v3.0.2/gốc; (b) lấy `.length` của PL.
   - Đề xuất: (a) cho đến khi tác giả commit 6967757 xác nhận; lý do: V4.PL.0 đảo nghĩa "đã đủ tài khoản" thành "còn thiếu", có thể chặn tạo account kiêm nhiệm. Chưa chạy thử nên ghi nhận là nghi ngờ.

2. Dữ liệu `active` cho tài khoản ký số INTERNAL cũ (112014)
   - Chức năng: danh sách chữ ký trong popup ký số (`validSigns`).
   - Lựa chọn: (a) lấy `active:true` của V4.PL.0 và chạy script set `active:true` cho account INTERNAL cũ; (b) giữ điều kiện cũ `$or` cho INTERNAL (không lọc active), chỉ lấy phần song song/đọc lại user.
   - Đề xuất: (a) kèm script, vì đó là ý đồ fix 112014; nếu chưa kiểm được dữ liệu thật trên DB Phú Long thì dùng (b) tạm.

3. Cách gộp `validSigns` (conflict import)
   - Chức năng: digi-sign-account.service.ts dòng 22-24.
   - Lựa chọn: (a) giữ import v3.0.2 (NJRS_REQUEST từ core-shared) + `import { compact }` của V4.PL.0; (b) giữ import V4.PL.0 (nj-request-scope).
   - Đề xuất: (a). (b) làm hỏng build vì v3.0.2 đã gỡ `nj-request-scope`.

4. Hành vi fallback chữ ký khi `userIds` không có kết quả (V4.PL.0: trả chữ ký người hiện tại)
   - Lựa chọn: (a) chấp nhận như V4.PL.0; (b) sửa trả mảng rỗng như bản gốc.
   - Đề xuất: (b), vì tránh hiện chữ ký của người trình thay cho người ký đích.

5. Version core-lib sau hợp nhất (conflict package.json)
   - Chức năng: `@ngo/backend` (0.7.50 V4.PL.0 vs 0.7.81 v3.0.2) và `@ngo/backend-entity` 0.2.28.
   - Lựa chọn: (a) lấy 0.7.81 nguyên bản; (b) bump 0.7.82 (hoặc cao hơn) sau khi gộp thay đổi V4.PL.0 rồi publish và cập nhật backend-core (và backend-rfa).
   - Đề xuất: (b), vì nội dung đã khác 0.7.81 đã publish. yarn.lock của backend-core tạo lại bằng `yarn install`, không gộp tay.

6. Dockerfile backend-core
   - Lựa chọn: (a) lấy nguyên Dockerfile v3.0.2; (b) lấy v3.0.2 và thêm `--dns-result-order=ipv4first` vào `NODE_OPTIONS`; (c) lấy PL.
   - Đề xuất: (b). (c) thiếu `vips/g++` nên build `sharp` có thể lỗi. Cần xác nhận lý do ipv4first (task 117274) vẫn cần trên máy chủ Phú Long, và có áp cho `Dockerfile-job` không.

7. `/user/update-digi-sign` cho người không phải admin (ảnh chữ ký)
   - Lựa chọn: (a) lấy nguyên thay đổi V4.PL.0 (bỏ `@Permissions`, kiểm `allowManageSignature`, ép `updateUserId`); (b) giữ `@Permissions(ManageUser)` của v3.0.2; (c) gộp: lấy V4.PL.0 và thêm bước ép lọc `dataDelete` và `digiUserData` theo chủ sở hữu `updateUserId`.
   - Đã kiểm `UserService.updateDigiSignatures` (backend-core-lib v3.0.2 user.service.ts:1742 trở đi): chỉ `updateUserId` được ép; còn `digiSignAccountService.updateOne(item.id, { ..., user: updateUserId })` (khoảng dòng 1962-1966 tính theo offset) và `updateOne(e.id, { deleted: true })` cho `dataDelete` (khoảng dòng 1971-1974) đều theo `id` do client gửi, KHÔNG kiểm account có thuộc `updateUserId` không. Tức người có `allowManageSignature` có thể gửi `id` account của người khác để sửa/gán lại về mình hoặc xóa mềm. (Suy từ đọc code, chưa chạy thử.)
   - Đề xuất: (c). Nếu không làm được ngay thì (b) cho đến khi sửa. Cần bật `allowManageSignature` cho user Phú Long cần dùng.

8. Json.tsx (112807 dấu bắt buộc bảng) cách gộp với v3.0.2
   - Lựa chọn: (a) lấy nguyên cách V4.PL.0 (hoist `fieldRules` memo, validate dùng memo); (b) gộp: giữ tính fieldRules trong `validate()` như v3.0.2, memo riêng chỉ cho label; (c) bỏ 112807.
   - Đề xuất: (b) để tránh rule dùng formData cũ (R6). Nếu muốn dấu `*` cũng theo `requiredByExpression` thì cần mở rộng điều kiện (ngoài phạm vi V4.PL.0).

9. PeoplePicker recent
   - Lựa chọn: (a) lấy v3.0.2 và bật setting `ENABLE_PEOPLEPICKER_RECENT_CACHE` cho Phú Long để giữ hành vi V4.PL.0; (b) lấy v3.0.2, để mặc định tắt.
   - Đề xuất: (a) nếu Phú Long đang dùng danh sách gợi ý gần đây (nên hỏi V4.PL.0), nếu không thì (b). Dù chọn gì, lấy code v3.0.2 cho cả 9 hunk.

10. Hạng mục PL-only của frontend-core cần mang sang bản chuẩn: 115118 (FormGenerator), 112608(a), 112788, 119011, validate.ts `value`
    - Lựa chọn: (a) mang hết vào v3.0.2 và publish `@ngo/core` ≥ 2.4.21; (b) mang một phần.
    - Đề xuất: (a) với 112608(a), 112788, validate.ts, 119011 (không phá gì). 115118 mang cả frontend-core + frontend-rfa + backend-rfa cùng lúc (mục 8); nếu RFA chưa sẵn sàng thì vẫn mang frontend-core vì không hại, nhưng ghi rõ là tính năng chưa kích hoạt.

11. Phiên bản `@ngo/core` cho frontend-admin
    - Lựa chọn: (a) giữ 2.4.19 của v3.0.2; (b) nâng bằng đúng bản `@ngo/core` mới (2.4.21+).
    - Đề xuất: (b) cho đồng bộ với frontend-rfa và frontend-core, vì admin không dùng PL-only của core nên rủi ro thấp; (a) chấp nhận nếu muốn giảm phạm vi test.

12. Khóa API viết cứng trong `.azure-pipelines/azure-pipelines.claude.yml`
    - Lựa chọn: (a) gỡ khóa khỏi file, chuyển sang biến pipeline/variable group, và thu hồi khóa cũ; (b) giữ nguyên.
    - Đề xuất: (a). Khóa có ở cả v3.0.2 lẫn V4.PL.0 trong nhiều repo nên không phải vấn đề riêng của V4.PL.0, nhưng nên xử lý khi hợp nhất.

13. Cấu hình môi trường Phú Long
    - Chức năng: `docker-compose.phulong.yml` (BE) và `.env.production` + compose/pipeline (FE admin) chuyển sang `phulong.sharepoint.net.vn`.
    - Lựa chọn: (a) lấy toàn bộ cấu hình V4.PL.0; (b) giữ cấu hình v3.0.2 (hostname cũ `phulongsit-api.sharepoint.com.vn`).
    - Đề xuất: (a). Cần xác nhận: `phulong` (VAULT_SECRET_PATH=phulongsit) là SIT hay prod; đổi tên service/tag admin sẽ để container cũ mồ côi; file logo `/sites/phulongsit/data/Logo/logo.svg` tồn tại; có `phulongprod` ở repo hạ tầng nào.

14. `MobileAppPromotion` (119011) và setting đi kèm
    - Lựa chọn: (a) mang component vào chuẩn và tạo setting `MOBILE_APP_PROMOTION`, `APP_LINK_BASE_URL` trên DB Phú Long khi app chủ mount component; (b) hoãn đến khi có consumer.
    - Đề xuất: (a) mang code (không hại, chỉ export), nhưng chỉ cấu hình setting khi frontend-rfa mount. Cần hỏi nơi dùng `APP_LINK_BASE_URL` (chưa tìm thấy).

15. Các file tài liệu do bot (README.md core-lib, people-picker README, CLAUDE.md)
    - Lựa chọn: (a) lấy v3.0.2 rồi chạy lại bot docs-sync; (b) gộp tay.
    - Đề xuất: (a), riêng CLAUDE.md frontend-core gộp tay đúng 1 câu của V4.PL.0 (xem mục 4).


---

# Cập nhật quét lại ngày 2026-12-17 (tip mới, xem mục 0 của `BAO-CAO-MERGE-PL-V3.0.2.md`)

> Phần dưới thay thế các số liệu và nhận định cũ ở phía trên khi có mâu thuẫn. Chỉ đọc, chưa build/test.

## Rescan 2026-12-17: backend-core-lib + backend-core (V4.PL.0 lên v3.0.2)

Phạm vi: `D:/temp7/v4/backend-core-lib` và `D:/temp7/v4/backend-core`. Chỉ đọc (log/show/diff/cherry/merge-tree), không đổi gì trong repo.

Ref đã quét:

| Repo | `origin/V4.PL.0` | `origin/v3.0.2` | merge-base | PL-only (không tính merge) | chưa có ở v3.0.2 theo `git cherry` |
|---|---|---|---|---|---|
| backend-core-lib | 37ad6fb (2026-12-16) | 9f7d3db (2026-12-10) | b57c0cf | 13 | 12 (`+`), 1 (`-`: 249f6d1) |
| backend-core | 9e85226 (2026-12-16) | 01fcc5c (2026-12-17) | 049fd2b | 9 | 9 |

### Tóm tắt

1. Có 22 commit PL-only (13 core-lib + 9 core). MỚI sau 2026-12-15 (ticket #120044, longh): 5 ở core-lib (f2daf4e, 2ac1899, 98063bc, e3bc594, 0214af0) và 2 ở core (9229150, 17fce3d). Các commit còn lại đã có trong báo cáo cũ.
2. Conflict thực tế bằng `git merge-tree --write-tree`: core-lib 3 file (`README.md`, `digi-sign-account.service.ts`, `package.json`), core 3 file (`Dockerfile`, `package.json`, `yarn.lock`). KHÔNG có file conflict mới so với báo cáo cũ. Độ lớn conflict cũng không đổi (core-lib: 2 hunk import + 1 hunk version + README; core: 3 hunk Dockerfile + 1 hunk version + 3 hunk yarn.lock).
3. Việc #120044 thêm vào core-lib không tạo conflict, nhưng làm thay đổi 3 thứ: (a) thêm tính năng `SIGNATURE_TICK_MODE` (mặc định tắt, 2 AppSetting key), (b) thêm file mới `libs/00.core-shared/src/utils/signature-tick.ts` và 4 export mới mà backend-rfa PL đang import, (c) đẩy version `@ngo/backend` lên 0.7.83.
4. Phát hiện quan trọng nhất: `@ngo/backend@0.7.83` đã được publish từ nhánh PL với dependency CŨ (`@ngo/backend-entity 0.1.68`, `nj-request-scope`, `express-http-context`; xác nhận qua khối `@ngo/backend@npm:0.7.83` trong `yarn.lock` của backend-core PL). Sau merge nội dung core-lib khác hẳn (entity 0.2.28, `nestjs-cls`), npm không cho publish đè, nên BẮT BUỘC dùng version mới (đề xuất 0.7.84 trở lên, xác nhận registry trước). Không được lấy `0.7.83` của PL làm pin ở core/rfa.
5. Số hàm/hằng/export đổi: 20 mục ở bảng B (core-lib 16, core 4), trong đó 2 mục (user.service `getDataUsers`, principal `getDirectManagerLookupStages`) v3.0.2 đã có nội dung tương đương.
6. Rủi ro cao nhất: (R5) `/user/update-digi-sign` của PL (core `user.controller.ts:465`) cho người có `allowManageSignature` gọi mà không kiểm chủ sở hữu từng `item.id`/`dataDelete[].id`; code đọc cho thấy có thể chiếm tài khoản ký người khác (`updateOne(item.id, {user: updateUserId})`) và recycle thư mục SharePoint theo đường dẫn client gửi. Tiếp theo: (N11) điều kiện `missingDepartments.length` (PL) bị ĐẢO so với ý định, chặn việc tạo tài khoản kiêm nhiệm.
7. QĐ MỚI đề xuất: QĐ 33 (SIGNATURE_TICK_MODE), QĐ 34 (kế hoạch version/publish thay cho QĐ 22), QĐ 35 (script `build` core-lib), QĐ 36 (siết fallback `validSigns` thay cho QĐ 19), QĐ 37 (kiểm chủ sở hữu cụ thể cho QĐ 20).

---

### A. Theo commit

Quy ước: `+` = chưa có ở v3.0.2 theo `git cherry` (patch-id), `-` = có patch tương đương. "Nội dung có ở v3.0.2?" là kết quả đọc code (có thể có dù cherry là `+`). Cột MỚI: sau 2026-12-15.

#### A.1 backend-core-lib (`git log --no-merges origin/v3.0.2..origin/V4.PL.0`)

| Hash | Ngày | Tác giả | Ticket | Tác dụng | File chính | cherry | Nội dung có ở v3.0.2? | MỚI? |
|---|---|---|---|---|---|---|---|---|
| 6967757 | 2026-07-01 | thaihk | #112014 (PR 33056) | Sửa lỗi "không thiết lập được chữ ký nội bộ": viết lại `validSigns` (lọc `active:true`, chạy song song, fallback chữ ký người hiện tại), đổi điều kiện `missingDepartments.length`, sửa pipeline `getUsersAndAccounts` (`$lookup let/pipeline`, `$not` dạng mảng), tạo account có `active:true`; build.js terser song song | `digi-sign-account.service.ts`, `build.js`, `webpack.config.js`, `package.json` (0.5.70->0.6.51) | `+` | KHÔNG (v3.0.2 chỉ đổi dòng import `NJRS_REQUEST`) | không |
| 178a336 | 2026-07-01 | AI Docs-Sync Bot | PR 33056 | README cho 112014 | `libs/00.core-service/README.md` (+40) | `+` | không (v3.0.2 README không có mục DigiSign) | không |
| 0b76cb7 | 2026-07-22 | sonni | #112754 | Tối ưu truy vấn danh sách/xuất excel người dùng (`$lookup` localField/foreignField, sort+limit trước lookup, bỏ query count khi export, bỏ `collation vi`, thêm `allowDiskUse`) | `user.service.ts` (`getDataUsers`), `.plans/PLAN-112754.md`, `package.json` (0.6.78) | `+` | CÓ, nội dung giống hệt: v3.0.2 đã có từ `4904a21` (TanDN, 2026-07-04, "Tối ưu aggreate user"). Diff v3.0.2 vs PL ở `user.service.ts` chỉ là import `NJRS_REQUEST` và code riêng của v3.0.2; merge-tree ra đúng bản v3.0.2 | không |
| 249f6d1 | 2026-07-09 | TanDN | (không có) | Thêm pipeline review (`azure-pipelines.claude.yml`; có khóa viết cứng, không chép) | `.azure-pipelines/azure-pipelines.claude.yml` | `-` | CÓ | không |
| e9e8fc8 | 2026-07-29 | thetvfxp (PR 34137) | "PL_Merge Bug" (WI #112957; Bug 112124/112126) | `directManager` + `gender/dob/joinDate` trong `getUserAndGroupInDpm` | `principal.service.ts`, `package.json` (0.6.80) | `+` | CÓ, giống hệt: v3.0.2 có từ `eb89c63` (thetvfxp, 2026-07-06). Merge-tree ra bản v3.0.2 | không |
| a84ecf8 | 2026-07-29 | AI Docs-Sync Bot | PR 34137 | README cho 34137 | `README.md` (+9) | `+` | nội dung README tương ứng đã có ở v3.0.2 (README v3.0.2 dòng 1332-1337, 486-500) | không |
| cf466ee | 2026-10-26 | sonni | #116794 | Popup ký số không hiện chữ ký: `validSigns` đọc lại user bằng `userService.findById` (populate principal) thay vì dùng `dbUser` JWT | `digi-sign-account.service.ts` (`validSigns`:121-137,174-176), `.plans/PLAN-116794.md`, `package.json` (0.7.50) | `+` | KHÔNG | không |
| c92d42d | 2026-10-26 | AI Docs-Sync Bot | PR 36996 | README cho 116794 | `README.md` | `+` | không | không |
| f2daf4e | 2026-12-16 | longh | #120044 | Tính năng `SIGNATURE_TICK_MODE` đầu tiên: `validSigns` + helper (bản 486 dòng đặt ở `core-service/utils`), 2 AppSetting key mới, bump 0.7.51 | `digi-sign-account.service.ts`, `signature-tick.helper.ts` (sau bị chuyển), `core-shared/consts/index.ts` | `+` | KHÔNG | **MỚI** |
| 2ac1899 | 2026-12-16 | longh | #120044 | Chuyển helper sang `libs/00.core-shared/src/utils/signature-tick.ts`, sửa lỗi review | `signature-tick.ts` (+240), `core-shared/utils/index.ts`, service | `+` | KHÔNG | **MỚI** |
| 98063bc | 2026-12-16 | longh | #120044 | Bỏ ảnh tick base64 viết cứng, đơn giản hóa `validSignsTickMode` (ảnh lấy từ `SIGNATURE_TICK_IMAGE_URL`) | `signature-tick.ts`, service | `+` | KHÔNG | **MỚI** |
| e3bc594 | 2026-12-16 | longh | #120044 | Bắt buộc account `active`, sửa tỷ lệ preview CMC/VNPay, hash sha1 cho cache key preview, trì hoãn query `SIGNATURE_INFO_IMG` (khi tắt cờ chỉ đọc 2 key) | `signature-tick.ts`, service | `+` | KHÔNG | **MỚI** |
| 0214af0 | 2026-12-16 | longh | #120044 | Bump `@ngo/backend` lên 0.7.83 (PLAN ghi "0.7.50 -> 0.7.83") | `package.json`, `.plans/PLAN-120044.md` | `+` | KHÔNG | **MỚI** |

Tổng 13 commit: 12 `+`, 1 `-`. Trong 12 `+`: 3 commit là tương đương nội dung đã có (0b76cb7, e9e8fc8, và docs a84ecf8), 3 docs-sync chỉ README.

#### A.2 backend-core

| Hash | Ngày | Tác giả | Ticket | Tác dụng | File chính | cherry | Có ở v3.0.2? | MỚI? |
|---|---|---|---|---|---|---|---|---|
| 66d56b6 | 2026-07-01 | thaihk | #112014 | Chỉ nâng `@ngo/backend` 0.5.70 -> 0.6.51 (+ yarn.lock) | `package.json`, `yarn.lock` | `+` | không (v3.0.2 pin 0.7.81) | không |
| 5226991 | 2026-07-08 | MinhHieu | (không có) | Đổi host traefik của compose Phú Long từ `phulongsit-api.sharepoint.com.vn` sang `phulong.sharepoint.net.vn` | `.docker/docker-compose.phulong.yml:12` | `+` | không; v3.0.2 không đụng file này nên merge sạch (liên quan QĐ 28) | không |
| de470f1 | 2026-07-22 | sonni | #112754 | Nâng `@ngo/backend` 0.6.78 | `package.json`, `yarn.lock` | `+` | phần core-lib đã có (xem A.1) | không |
| 66a26a1 | 2026-07-29 | thetvfxp | "PL_Merge Bug" | Nâng 0.6.80 | `package.json`, `yarn.lock` | `+` | như trên | không |
| 8700958 | 2026-10-23 | thetv | (không số; "[PL - RFA] Lỗi không upload được ảnh chữ ký") | `POST /user/update-digi-sign`: gỡ `@Permissions(ManageUser)`, cho người có `allowManageSignature`, ép `updateUserId = currentUser.dbUser.id` nếu không phải admin | `libs/00.core/src/controllers/user/user.controller.ts:465-483` (`updateDigiSignatures`) | `+` | KHÔNG (v3.0.2 `user.controller.ts:461-473` vẫn `@Permissions(ManageUser)`) | không |
| 1b60a4b | 2026-10-26 | sonni | (không số; "update version") | Nâng 0.7.50 | `package.json`, `yarn.lock` | `+` | không | không |
| e8a0920 | 2026-11-06 | tienpt | "task 117274" | Dockerfile: node 20 -> 24, `ENV NODE_OPTIONS="--openssl-legacy-provider --dns-result-order=ipv4first"` | `Dockerfile:1,15,25` | `+` | MỘT PHẦN: v3.0.2 đã node 24 và thêm vips/g++; chưa có `ipv4first` | không |
| 9229150 | 2026-12-15 | longh | #120044 | Thêm helper `signature-tick.helper.ts` (390 dòng) và logic tick trong `DigiSignAccountController.validSigns` | `digi-sign-account.controller.ts`, `signature-tick.helper.ts` | `+` | KHÔNG; nhưng đã bị 17fce3d xóa nên net = 0 | **MỚI** |
| 17fce3d | 2026-12-16 | longh | #120044 | Xóa helper cục bộ, controller trở lại ủy quyền thuần cho `digiSignAccountService.validSigns`; bump `@ngo/backend` 0.7.83; thêm `.plans/PLAN-120044.md` | `package.json:62`, `yarn.lock`, `.plans/PLAN-120044.md` | `+` | KHÔNG | **MỚI** |

Net diff của core so với merge-base: chỉ 6 file (`.docker/docker-compose.phulong.yml`, `.plans/PLAN-120044.md`, `Dockerfile`, `user.controller.ts`, `package.json`, `yarn.lock`); controller `digi-sign-account.controller.ts` net = 0 so với merge-base (và giống v3.0.2).

---

### B. Theo hàm / hằng / export

Cột "v3.0.2" là trạng thái `origin/v3.0.2` hiện tại. "Cờ" = có nằm sau cờ/AppSetting không. "Đổi hành vi khách khác?" nếu merge theo PL mặc định.

#### B.1 backend-core-lib

| # | Hàm/hằng | PL làm gì (file:dòng ở `origin/V4.PL.0`) | v3.0.2 | Merge-base đổi gì cùng vùng | Tác động khi merge | Đổi hành vi khách khác? | Cờ |
|---|---|---|---|---|---|---|---|
| B1 | `DigiSignAccountService.validSigns` (`digi-sign-account.service.ts:96-203`), commit 6967757 | Lọc `active:true` cho mọi loại chữ ký (dòng 121-127); trước là `$or:[{type != INTERNAL, active:true},{type: INTERNAL}]`. Chữ ký INTERNAL không có `active=true` (null/thiếu) bị loại | `:92-213` bản cũ (`$or` ở :113-117) | v3.0.2 chỉ đổi import (:22,:31) | Hàm nhận bản PL sạch (không conflict ngoài import). Chữ ký INTERNAL cũ có `active` null biến mất ở popup ký | CÓ (mọi khách có INTERNAL tạo trước bản này) | không có cờ. Cần script migrate (R6/QĐ17) |
| B2 | `validSigns` Phase 1 song song (`:119-136`), 6967757 | `Promise.all` gồm `repository.find`, `getValueByKey(SIGNATURE_IMAGE_TYPE_SIGN_INTERNAL)`, `userService.findAll`, `userService.findById`. Thay `userService.paginate` bằng `findAll` (bỏ giới hạn trang mặc định) | tuần tự, dùng `paginate` (:165) | không | Chỉ nhanh hơn, kết quả giống trừ B3 | không | không |
| B3 | `validSigns` fallback `targetUserSign` (`:178-182`), 6967757 | `paginatedUsers.length ? flatMap(...) : currentUserSign`. Khi `userIds` có phần tử nhưng không tìm thấy user nào (id cũ/đã xóa) thì trả chữ ký của NGƯỜI HIỆN TẠI. Cũ: mảng rỗng | `:165-181`: chỉ `if (userIds?.length)`, không tìm thấy => rỗng | không | Hành vi lạ: màn thiết lập vị trí ký có thể gán chữ ký của người trình cho người duyệt đã bị xóa. QĐ 19 | Có thể (chỉ khi id sai) | không. Đề xuất sửa: `userIds?.length ? flatMap : currentUserSign` (QĐ 36) |
| B4 | `validSigns` dùng `findById` thay `dbUser` (`:121-137,174-176`), cf466ee | `currentUser` đọc DB (signatures/fullName/principal/loginName, populate principal) để không dùng dữ liệu JWT/cache 30 phút | dùng `dbUser` (:111-130) | không | Sửa bug 116794. Thêm 1 query/lần gọi | không (sửa lỗi) | không |
| B5 | `validSigns` đầu hàm + `validSignsTickMode` (`:96-112`, `:212-343`), f2daf4e..e3bc594 (#120044) | Đầu `validSigns`: 1 query `appSettingService.findAll({key:{$in:[SIGNATURE_TICK_MODE, SIGNATURE_TICK_IMAGE_URL]}})`; nếu mode bật (true / '1' / 'yes' / 'true') và `resolveTickSignatureAsset` tải được ảnh thì trả `validSignsTickMode`; ngược lại chạy luồng cũ 100%. Trong tick mode: INTERNAL cho phép user chưa có chữ ký/account khi có `userIds` (`allowWithoutAccount`); CMC/VNPAY vẫn cần account `active`; `signatures.signatureUrl` = `tickAsset.sourceUrl` (có thể là data URI tới 2 MB) | không có | v3.0.2 thêm nhiều thứ ở `core-shared/consts` (auto-merge sạch) | Thêm 1 query AppSetting (không cache, vì `findAll` đọc thẳng Mongo) cho MỌI lần `validSigns` của mọi khách. Khi cờ tắt: hành vi giữ nguyên | không (mặc định tắt) | `SIGNATURE_TICK_MODE`, `SIGNATURE_TICK_IMAGE_URL` (bắt buộc, nếu thiếu/lỗi: log warn, rơi về luồng cũ). Rủi ro: `signatureUrl` là data URI sẽ được FE lưu vào vị trí ký, cần test backend-rfa (xem D) |
| B6 | `extractEntityId` (`:205-210`), #120044 | helper private lấy id từ string/ObjectId/entity | không có | không | thêm mới, không xung đột | không | không |
| B7 | `createDigisignInternalAccout` (`:409-423`, điều kiện ở `:419-422`), 6967757 | `missingDepartments.length === 0` đổi thành `missingDepartments.length`. Aggregate chỉ trả user có `hasMainAccount:false` hoặc `missingDepartments` không rỗng (`:633-636`), nên với `hasMainAccount && enableInternalDepartmentAccount` thì `.length` luôn truthy => LUÔN throw 'Người dùng đã tạo tài khoản ký số'. Tức PL chặn đúng ca cần tạo account kiêm nhiệm (README PL mô tả ngược ý). Bản `=== 0` cũ thì không bao giờ throw ở nhánh này (đúng, vì user đủ account không được aggregate trả về, đã bị `!userAndAccounts` bắt) | `:279-296` (`=== 0` ở :291) | không | Nếu lấy bản PL: không tạo được account kiêm nhiệm khi bật `ENABLE_INTERNAL_DEPARTMENT_ACCOUNT` | CÓ (nếu khách bật cờ kiêm nhiệm) | `ENABLE_INTERNAL_DEPARTMENT_ACCOUNT`. Giữ `=== 0` (QĐ 18) |
| B8 | `getUsersAndAccounts` (`:526-652`), 6967757 | `$lookup` đổi sang `let/pipeline/$expr` (match `user`, INTERNAL, `autoCreated:true`, `deleted != true`); `$not` thành dạng mảng `[ ... ]`; `cond: {$eq:[{$ifNull:['$$acc.department',null]},null]}` thay cho `$not:[$ifNull]`; gộp 2 spread `departmentIds`/`accountDepartments`; `$match` gọn | `:396-532` bản gốc | không | Sửa cú pháp `$not` (bản cũ `$not:{...}` sai trong `$expr`). Kết quả `missingDepartments` đổi khi bật kiêm nhiệm: PL chạy đúng; bản cũ có thể trả sai | Có (chỉ khách bật kiêm nhiệm), theo hướng đúng hơn | `ENABLE_INTERNAL_DEPARTMENT_ACCOUNT` |
| B9 | `createDigiSignAccount` (`:737-806`, `active: true` ở `:784`), 6967757 | Account tự tạo cho INTERNAL có `active:true` | `:616` không có | không | Bắt buộc đi cùng B1 để account mới hiện lên; account cũ vẫn thiếu | Có (account mới) | không |
| B10 | Import `compact, uniq` / `NJRS_REQUEST` (`:23-24`) | PL import `nj-request-scope` (`:24`) và xoá `concat, flatten` (không còn dùng); thêm import `buildTickPreviewDataUri, computeTickSignatureSizes, resolveTickSignatureAsset` | v3.0.2 import `NJRS_REQUEST` từ `core-shared` (`:31`), còn dùng `concat/flatten` tại :169,:208 | v3.0.2 gỡ gói `nj-request-scope` (PLAN-114317) | CONFLICT chính (xem C). Lấy `nj-request-scope` sẽ lỗi build | không | không |
| B11 | `core-shared/src/utils/signature-tick.ts` (mới, `:1-221`): `ImageDimensions`, `TickSignatureAsset`, `DigiSignAccountLike`, `clearTickAssetCache`, `computeTickSignatureSizes`, `resolveTickSignatureAsset`, `buildTickPreviewDataUri`, `resolveTickDigiSignAccount` | Export qua `core-shared/src/utils/index.ts` (`export * from './signature-tick'`). Dùng `sharp`, `axios`, `crypto`; cache 60s tối đa 20 mục; giới hạn ảnh 2 MB, định dạng PNG/JPEG; tải qua data URI / http(s) / SharePoint | không | v3.0.2 `core-shared/utils/index.ts` thêm `cosmos-oidc-patch` (auto-merge sạch, cả hai export giữ) | Không trùng tên với export có sẵn (đã grep trên v3.0.2). `sharp ^0.32.6` có ở cả hai nhánh. backend-rfa PL import `computeTickSignatureSizes`, `resolveTickDigiSignAccount`, `resolveTickSignatureAsset` (`jobs/rfa-jobs/.../digi-sign.service.ts:23-33`, `libs/rfa/.../request.service.ts:40,4345,5511`) => core-lib phải publish trước backend-rfa | không | không |
| B12 | `AppSettingKey.SIGNATURE_TICK_MODE`, `SIGNATURE_TICK_IMAGE_URL` (`core-shared/src/consts/index.ts:158,161`) | Enum thêm 2 key | v3.0.2 có thêm 75 dòng enum riêng; auto-merge sạch (merged `:163,:166`) | không | an toàn | không | các key chính là cờ |
| B13 | `UserService.getDataUsers` (user.service.ts `:630`, khối tối ưu `:660-716`), 0b76cb7 | Bản PL của tối ưu aggregate user (xem A.1) | `user.service.ts:761`, `:857-859` có đủ (`relationOrderFields`, `canSortBeforeLookup`, `allowDiskUse`) | v3.0.2 4904a21 | không gì thêm: merge-tree cho kết quả = v3.0.2 | không | không |
| B14 | `PrincipalService.getDirectManagerLookupStages` (PL `principal.service.ts:317`, gọi `:559`), e9e8fc8 | `$lookup` directManager + 4 field `$project` | v3.0.2 `:320`, gọi `:569`, giống hệt | không | không gì thêm | không | không |
| B15 | `build.js`, `webpack.config.js` (6967757) | `build.js`: terser chạy song song `availableParallelism-1`; `webpack.config.js`: `TerserPlugin({parallel:true})`; `package.json` script `build` thành `nx run-many --targets=build,build-js` | `build.js` và `package.json` script cũ (tuần tự); chỉ v3.0.2 không đụng | không | Merge sạch lấy bản PL. Output giống, chỉ nhanh hơn; cần `yarn build` thử trước khi publish (QĐ 35) | không | không |
| B16 | `DigiSignAccountService.validSigns` kiểu trả về `FilteredSign[]` (`:96`) | Chữ ký hàm đổi từ kiểu inline sang `FilteredSign` (cùng cấu trúc, `description` thêm mặc định `''`) | `:92-107` kiểu inline | không | `description` giờ là `''` thay vì `undefined`: FE có kiểm `=== undefined` sẽ khác (chưa xác minh) | nhỏ | không |

#### B.2 backend-core

| # | Hàm/hằng | PL làm gì | v3.0.2 | Tác động | Đổi hành vi khách khác? | Cờ |
|---|---|---|---|---|---|---|
| B17 | `UserController.updateDigiSignatures` (`user.controller.ts:465-483`), 8700958 | Gỡ `@Permissions(ManageUser)`. Trong thân: nếu không có `ManageUser` và không có `dbUser.allowManageSignature` thì 403; nếu không phải admin, ép `updateUserId = currentUser.dbUser.id`. `userService.updateDigiSignatures` (core-lib `user.service.ts:1742` ở v3.0.2) KHÔNG đổi và không kiểm quyền sở hữu: với `digiUserData[i].id` có sẵn thì `updateOne(item.id, {...item, user: updateUserId})` (`:1962`), với `dataDelete[i]` thì recycle thư mục SharePoint theo `signatureUrl`/`fullInfoSignatureUrl` do client gửi và `updateOne(e.id,{deleted:true})` (`:1970-1973`) | `user.controller.ts:461-473` giữ `@Permissions(ManageUser)`, không kiểm | Mở cho người có `allowManageSignature`. Lỗ hổng: người này có thể (1) chiếm tài khoản ký của người khác bằng id (gán `user` về mình, đổi password), (2) xóa mềm account người khác, (3) recycle thư mục SharePoint bất kỳ. Lỗ hổng cho admin đã có từ trước, nay mở thêm cho nhóm `allowManageSignature` | CÓ (mọi khách có người `allowManageSignature=true`; mặc định field null nên chưa ai có) | `users.allowManageSignature`. Đề xuất QĐ 37 |
| B18 | `Dockerfile` (`:1,15,25`), e8a0920 | node 24, `NODE_OPTIONS="--openssl-legacy-provider --dns-result-order=ipv4first"`; KHÔNG có `vips`, `python3 make g++` | v3.0.2 có `RUN apk add python3 make g++ vips-dev` (:2), `ENV npm_config_nodedir`, update corepack, kiểm tra registry, `yarn install --immutable --inline-builds`, runtime thêm `vips vips-dev` (:48), `FROM --platform=linux/amd64` ở stage cuối (:37) | Conflict 3 hunk. Lấy v3.0.2 + chỉ chèn `--dns-result-order=ipv4first`. `Dockerfile-job` PL không đổi nên không có ipv4first (backend-rfa PL có) | `ipv4first` đổi cách resolve DNS của node cho mọi khách (ưu tiên IPv4). Chưa rõ lý do | không |
| B19 | `.docker/docker-compose.phulong.yml:12` (5226991) | Host `phulong.sharepoint.net.vn` | không đổi | Merge sạch | chỉ Phú Long | không |
| B20 | `package.json:62` + `yarn.lock` (`@ngo/backend`) | 0.7.83 (đã publish kèm deps cũ) | 0.7.81 | Conflict. Xem C và E | có | không |

(B1-B16 thuộc core-lib, B17-B20 thuộc core: tổng 20 mục. B13 và B14 đã có nội dung tương đương ở v3.0.2.)

---

### C. Conflict hiện tại (`git merge-tree --write-tree --name-only origin/v3.0.2 origin/V4.PL.0`)

#### C.1 backend-core-lib: 3 file (giống hệt báo cáo cũ: không có file mới)

Các file auto-merge sạch đáng chú ý (không conflict): `principal.service.ts`, `user.service.ts`, `core-shared/src/consts/index.ts`.

| File | Hunk conflict | Cách giải đề xuất |
|---|---|---|
| `libs/00.core-service/src/services/digi-sign-account/digi-sign-account.service.ts` | Hunk 1 (`:23-28` merged): v3.0.2 `import { compact, concat, flatten } from 'lodash';` vs PL `import { compact, uniq } from 'lodash'; import { NJRS_REQUEST } from 'nj-request-scope';` | Lấy `import { compact, uniq } from 'lodash';`, BỎ `import ... 'nj-request-scope'` (`concat`, `flatten` không còn dùng sau bản PL; còn dùng `uniq` ở `:237`) |
| (cùng file) | Hunk 2 (`:39-43` merged): v3.0.2 thêm `NJRS_REQUEST,` vs PL thêm `resolveTickSignatureAsset,` trong import `'../../../../00.core-shared/src'` | Giữ CẢ HAI, theo thứ tự `environment, NJRS_REQUEST, resolveTickSignatureAsset, urlJoin` (`buildTickPreviewDataUri`, `computeTickSignatureSizes` đã ở ngoài hunk). Mọi thân hàm còn lại lấy bản PL (không conflict) |
| `package.json` | Hunk duy nhất: `"version": "0.7.81"` vs `"0.7.83"` | Đặt version MỚI (đề xuất 0.7.84, xem E). Tất cả phần khác auto-merge đúng: dependency của v3.0.2 (`@ngo/backend-entity 0.2.28`, `nestjs-cls`, bỏ `nj-request-scope`/`express-http-context`) cộng script `build` của PL |
| `libs/00.core-service/README.md` | Một hunk lớn: v3.0.2 block `--- ## Services ...` (1660 dòng) vs PL block (57 dòng: bảng `Services` + 4 mục "Điểm dễ vỡ" DigiSign + 1 mục Principal) | File bot (QĐ 32): lấy bản v3.0.2. Nếu muốn giữ tri thức PL, thêm sau mục "Điểm dễ vỡ" của v3.0.2 các mục DigiSign (validSigns active, song song, 116794, getUsersAndAccounts). Không chép mục `missingDepartments` y nguyên vì mô tả ngược ý (xem B7); mục Principal đã có ở v3.0.2 (`README.md:1332-1337`). Hoặc chạy lại docs-sync bot |

Sau giải, cần `tsc`/`yarn build-ts`: lint `noUnusedLocals` sẽ bắt nếu quên bỏ `concat/flatten`.

#### C.2 backend-core: 3 file (giống hệt báo cáo cũ)

`libs/00.core/src/controllers/user/user.controller.ts` auto-merge sạch (PL sửa `:465-483`, v3.0.2 sửa cache/stripPII/permission nơi khác); imports `HttpException`, `HttpStatus`, `CurrUser`, `CurrentUser`, `ErrorCode` đều có sẵn trong bản merged.

| File | Hunk | Cách giải |
|---|---|---|
| `Dockerfile` | H1 (`:2-5`): v3.0.2 `RUN apk add --no-cache python3 make g++ vips-dev` vs PL rỗng | Giữ dòng v3.0.2 (cần cho build `sharp`) |
| (cùng file) | H2 (`:40-44`): v3.0.2 `FROM --platform=linux/amd64 node:24-alpine` vs PL `FROM node:24-alpine` | Lấy v3.0.2 (có `--platform`) |
| (cùng file) | H3 (`:54-60`): v3.0.2 `ENV NODE_OPTIONS --openssl-legacy-provider` + `apk add ... vips vips-dev` vs PL `ENV NODE_OPTIONS="--openssl-legacy-provider --dns-result-order=ipv4first"` + `apk add ...` thiếu vips | Dòng ENV lấy PL (`ipv4first`), dòng `RUN apk add` lấy v3.0.2 (có `vips vips-dev`). Nếu QĐ 24 chốt bỏ ipv4first thì lấy trọn v3.0.2 |
| `package.json:64-68` | `@ngo/backend` `0.7.81` vs `0.7.83` | Đặt đúng version core-lib mới sau khi publish (xem E). Script `rfa-platform` của v3.0.2 auto-merge giữ |
| `yarn.lock` | 3 hunk (`:3870-3878` khóa + resolution, `:3965-3969` checksum, `:13893-13897` workspace dep) | KHÔNG gộp tay. Lấy `yarn.lock` v3.0.2, đổi `package.json`, rồi `yarn install` (cần truy cập `npm.fanxipan.net`) để sinh lại khối `@ngo/backend` mới + checksum |

Tách bạch so với báo cáo cũ: file conflict không đổi. Điểm khác duy nhất là giá trị: PL core-lib 0.7.50 -> 0.7.83; PL core `@ngo/backend` 0.7.50 -> 0.7.83 (cả hai đều là version trỏ tới bản publish từ nhánh PL).

---

### D. Đối chiếu quyết định cũ (BAO-CAO mục 4, 6, 8; PHU-LUC-A-core)

| Hạng mục | Kết luận | Lý do (có bằng chứng) | Đề xuất |
|---|---|---|---|
| QĐ 17: chữ ký INTERNAL `active` (112014) | GIỮ NGUYÊN lựa chọn (a) kèm script migrate, nhưng nâng mức: tick mode KHÔNG thay thế được script | `validSigns` luồng thường (`:125`) và tick mode (`:246`) đều lọc `active:true`. Trong tick mode, INTERNAL của người hiện tại vẫn cần account `active` (`emitSignsForType` không bật `allowWithoutAccount` khi `userIds` rỗng), chỉ khi có `userIds` mới sinh chữ ký "không account". Entity `active` nullable (`digi-sign-account.entity.ts:36` v3.0.2), `createDigiSignAccount` ở v3.0.2 không set `active`; `updateDigiSignatures` chỉ lưu `active` nếu FE gửi (interface FE có trường `active?`, `frontend-admin src/services/digi-sign-account/digi-sign-account.ts:21`, chưa xác minh form) | Script (mongo): `db['digi-sign-accounts'].updateMany({type:'internal', deleted:{$ne:true}, active:{$ne:false}}, {$set:{active:true}})` (loại các bản ghi cố ý tắt `false`). Chạy TRƯỚC khi lên PL tip. Kiểm kỳ vọng: đếm account INTERNAL có `active` null trước/sau |
| QĐ 19: fallback chữ ký khi `userIds` rỗng | ĐIỀU CHỈNH: "userIds rỗng" thực ra giống cũ; khác biệt thật là "userIds có nhưng không tìm thấy user" (`:178-182`) | Cũ: `if (userIds?.length)` mới truy vấn; rỗng => chữ ký người hiện tại (giống PL). Khi `userIds` có phần tử mà DB không trả user (id sai/đã xóa), PL trả chữ ký người hiện tại, cũ trả rỗng. Tick mode (`:225-228,:289-291`) đã dùng `hasExplicitUserIds` đúng cách | QĐ 36 (mới): sửa điều kiện thành `userIds?.length ? flatMap(...) : currentUserSign` khi merge; không đổi gì khác |
| QĐ 20: `/user/update-digi-sign` | GIỮ NGUYÊN hướng (c) và CỤ THỂ HÓA; lỗ hổng xác nhận lại bằng code; #120044 không đụng | Xem B17. Controller PL (`:472-482`) ép `updateUserId` nhưng service (`user.service.ts:1742,1953-1973` ở v3.0.2) không kiểm `item.id`/`dataDelete[].id` và nhận URL từ client | QĐ 37 (mới): nếu muốn mở cho `allowManageSignature`, thêm trong controller nhánh không-admin: lấy `digiSignAccountService.findAll({user: dbUser.id, deleted:{$ne:true}})`, 403 nếu `digiUserData[].id` hoặc `dataDelete[].id` không thuộc tập này; ghi đè `user` và `deleted/active/cert/autoCreated/password` không nhận từ client; `signatureUrl`/`fullInfoSignatureUrl` của `dataDelete` lấy từ DB, không từ body. Chưa làm được thì QĐ 20(b): giữ `@Permissions(ManageUser)` |
| QĐ 21: guard `firstDownloadStarted` (119082) | KHÔNG THUỘC 2 repo này; không đổi | Code ở frontend-core/`@ngo/core` (`UpdatePositionDigitalSignModal`). #120044 ở 2 repo này không có FE | Giữ (a). Bổ sung ca test: ký số khi bật `SIGNATURE_TICK_MODE` (ảnh tick thay chữ ký tay trong modal) |
| QĐ 22: version | THAY ĐỔI | Báo cáo cũ đề xuất "core-lib >= 0.7.82". Nay PL đã dùng 0.7.83 cho core-lib, backend-core và backend-rfa (rfa pin 0.7.83 + entity 0.1.63). Bản 0.7.83 trên registry chứa dependency PL cũ (entity 0.1.68, `nj-request-scope`, `express-http-context`; thấy ở `backend-core yarn.lock` PL, khối `@ngo/backend@npm:0.7.83`) | QĐ 34 (mới, thay QĐ 22): bump core-lib lên version CHƯA từng publish (đề xuất 0.7.84; kiểm `npm view @ngo/backend versions --registry https://npm.fanxipan.net/` vì chưa xác minh 0.7.82/0.7.84 có ai publish), pin đồng thời ở backend-core và backend-rfa; tuyệt đối không giữ 0.7.83 |
| QĐ 24: Dockerfile backend-core | GIỮ NGUYÊN (b): v3.0.2 + `ipv4first` | Xem C.2; `e8a0920` không đổi thêm. `Dockerfile-job` PL không đổi | Giữ. Thêm: không áp ipv4first cho `Dockerfile-job` trừ khi V4.PL.0 xác nhận cần |
| R3 (ký số V16 119082) | Mức giữ Cao; thêm ca test | Không đụng ở 2 repo này. Tick mode thêm đường mới: `signatures.signatureUrl` = URL/data URI của ảnh tick (`:325-333`) | Thêm vào kế hoạch test: ký INTERNAL/CMC/VNPAY khi bật tick; xác nhận backend-rfa không gọi `getFileByServerRelativePath(signatureUrl)` với data URI (QĐ 33) |
| R4 (lệch version `@ngo/*`) | THAY ĐỔI (xấu hơn một chút) | Trước: PL core-lib 0.7.50 / core 0.7.50. Nay đồng bộ 0.7.83 giữa 3 repo PL nhưng bản publish vẫn gắn entity 0.1.68. Merge phải ép về entity 0.2.28 (do `package.json` auto-merge đã giữ 0.2.28 của v3.0.2) | Như QĐ 34. Thêm kiểm tra: sau publish, `yarn.lock` backend-core mới phải liệt kê `@ngo/backend-entity: npm:0.2.28` và `nestjs-cls` trong khối `@ngo/backend` |
| R6 (INTERNAL cũ biến mất, N10) | GIỮ NGUYÊN Cao | Như QĐ 17 | Script migrate là điều kiện trước khi bật (không có sẵn trong repo; phải tạo) |
| N11 / QĐ 18 | GIỮ lựa chọn (a) `=== 0`, nâng chắc chắn từ "nghi" lên "xác nhận là lỗi PL" | B7: với user `hasMainAccount` được aggregate trả về thì `missingDepartments` luôn khác rỗng, nên `.length` luôn throw | Không lấy `.length`; báo thetvfxp/thaihk (tác giả 6967757) |
| N13 / R5 | GIỮ Cao, nay có dẫn chứng thêm (hijack, recycle) | B17 | QĐ 37 |

#### D.1 Quyết định MỚI đề xuất (ngoài 32 QĐ)

| QĐ | Chức năng | Lựa chọn | Đề xuất |
|---|---|---|---|
| 33 | `SIGNATURE_TICK_MODE` / `SIGNATURE_TICK_IMAGE_URL` (#120044) | (a) mang nguyên (tắt mặc định); (b) hoãn | **a**. Điều kiện: seed `SIGNATURE_TICK_IMAGE_URL` (PNG/JPEG hợp lệ ≤ 2 MB) trước khi bật mode, nếu thiếu thì tự rơi về luồng cũ nhưng log warn. Chấp nhận 1 query AppSetting thêm mỗi lần `validSigns` (không cache); nếu muốn tránh thì sau merge thêm cache ngắn. Xác nhận với backend-rfa: khi `SIGNATURE_TICK_IMAGE_URL` là data URI thì `signatures.signatureUrl` chứa cả chuỗi base64 (tới ~2 MB) và bị lưu vào vị trí ký. Phụ thuộc: backend-rfa đã import 3 hàm tick, cần core-lib publish trước |
| 34 | Version `@ngo/backend` sau merge (thay QĐ 22) | (a) 0.7.83 của PL; (b) version mới chưa publish | **b** (xem D). Pin cùng lúc ở backend-core và backend-rfa |
| 35 | Script `build` và `build.js` của core-lib | (a) lấy PL (`nx run-many --targets=build,build-js`, terser song song); (b) giữ v3.0.2 | **a** nhưng bắt buộc `yarn build` chạy xanh và so sánh `dist` (số file, chạy thử `node -e "require('./dist/ts/src')"`) trước khi `npm publish`; nếu khác thì (b) |
| 36 | Fallback `validSigns` khi `userIds` có nhưng không tìm thấy user (thay QĐ 19) | (a) như PL; (b) `userIds?.length ? flatMap : currentUserSign` | **b** |
| 37 | Quyền sở hữu cho `/user/update-digi-sign` (cụ thể hóa QĐ 20) | (a) lọc chủ sở hữu theo id (mô tả ở D); (b) giữ `@Permissions(ManageUser)` | **a** nếu làm được trong cùng đợt, nếu chưa thì **b** tạm |

---

### E. Thứ tự merge và việc bắt buộc riêng cho 2 repo

1. (Không làm gì) `backend-core-entity`: PL không có commit riêng; backend-core-lib dùng entity 0.2.28 của v3.0.2.
2. Chốt trước: QĐ 17 (script `active`), QĐ 18 (`=== 0`), QĐ 33-37.
3. `backend-core-lib`: tạo nhánh merge từ `origin/v3.0.2`, merge `origin/V4.PL.0`, giải 3 file theo C.1.
   - Sửa tay B3 theo QĐ 36 nếu chốt (`digi-sign-account.service.ts:178`).
   - `package.json`: version mới (0.7.84), giữ dependency v3.0.2 (không có `nj-request-scope`, không có `express-http-context`).
   - Kiểm tra bằng `grep -rn "nj-request-scope" libs --include="*.ts"` (kỳ vọng: rỗng ở bản merged; PL tip có nhiều file còn import cũ nhưng chúng ăn bản v3.0.2 khi merge, chỉ cần rà `grep` để chắc).
   - `yarn build-ts` (hoặc `yarn build`) xanh, rồi `yarn release` => publish `@ngo/backend@<version mới>` lên `https://npm.fanxipan.net/`. Không publish đè 0.7.83.
4. `backend-core`: merge, giải 3 file theo C.2.
   - `package.json`: `@ngo/backend` = version vừa publish.
   - `yarn.lock`: lấy bản v3.0.2, chạy `yarn install` (không gộp tay; yêu cầu registry nội bộ truy cập được và `.yarnrc.yml` hiện dùng `--immutable` ở Dockerfile, nên phải commit lockfile mới). Kiểm khối `@ngo/backend` mới.
   - Dockerfile theo C.2; chạy thử `docker build` trên agent (cần `vips-dev` và node headers).
   - Giữ nguyên `updateDigiSignatures` của PL hoặc áp QĐ 37.
5. Cùng đợt: backend-rfa phải pin cùng version `@ngo/backend` (PL rfa đang pin 0.7.83 + entity 0.1.63; theo v3.0.2 phải là entity 0.2.28). backend-rfa chỉ merge SAU khi core-lib publish (vì import 3 hàm tick từ `@ngo/backend`).
6. Dữ liệu/setting trước khi bật: script `active:true` cho INTERNAL; AppSetting `ENABLE_INTERNAL_DEPARTMENT_ACCOUNT`, `SIGNATURE_IMAGE_TYPE_SIGN_INTERNAL`, `ENCRYPT_URL_DIGI_SIGN_PDF` (kiểm giá trị trên DB PL); `SIGNATURE_TICK_MODE=true` và `SIGNATURE_TICK_IMAGE_URL` chỉ nếu Phú Long cần dấu tích; `users.allowManageSignature=true` cho người cần tự tải ảnh.
7. Bảo mật ngoài phạm vi merge: `.azure-pipelines/azure-pipelines.claude.yml` ở cả core-lib và core có khóa API và PAT viết cứng (cả hai nhánh, không chép giá trị). Đề nghị thu hồi/xoay và chuyển sang variable group (QĐ 30).
8. Smoke test sau merge: `POST /api/digi-sign-accounts/validSigns` với `type` INTERNAL/CMC/VNPAY, có và không `userIds`, có `userIds` sai; tạo account INTERNAL (bật/tắt kiêm nhiệm); `/user/update-digi-sign` với admin, người `allowManageSignature`, người thường; xuất excel người dùng (đã có ở v3.0.2); bật/tắt `SIGNATURE_TICK_MODE`.

---

### Câu hỏi cần quyết / xác minh

1. Registry `npm.fanxipan.net`: 0.7.82, 0.7.83, 0.7.84 đã tồn tại chưa, và ai publish (PL hay Doji)? Cần để chọn version mới (QĐ 34). Chưa xác minh (không truy cập được registry từ đây).
2. Phú Long có account ký INTERNAL cũ (`active` null) không, bao nhiêu? Và form tạo/sửa chữ ký ở frontend-admin có gửi `active` không? (QĐ 17.) Chưa xác minh.
3. Phú Long có bật `ENABLE_INTERNAL_DEPARTMENT_ACCOUNT` không? Nếu có thì N11 chặn thật. Tác giả 6967757 (thaihk) xác nhận lại ý định.
4. `SIGNATURE_TICK_IMAGE_URL` Phú Long dự kiến dùng dạng nào (data URI, http, SharePoint)? Nếu data URI: backend-rfa xử lý `signatures.signatureUrl` ra sao? (QĐ 33; chưa chạy thật.)
5. Có cần mở `/user/update-digi-sign` cho `allowManageSignature` trong đợt này, hay giữ `ManageUser` (QĐ 37)?
6. `--dns-result-order=ipv4first` còn cần không (task 117274 không có mô tả ngoài tên task)? Hỏi tienpt.
7. Chưa chạy build/test/`tsc` trên bản merge; mọi nhận định về compile (import, `noUnusedLocals`, DI) là đọc code.
8. Chưa xác minh được FE (frontend-core/frontend-admin) có dùng `description` `undefined` từ `validSigns` hay không (B16).

## Quét lại frontend-core và frontend-admin: V4.PL.0 lên v3.0.2

Ngày quét: 2026-12-17. Chỉ đọc, không đổi gì trong `D:/temp7/v4/*`.
Tip đã đối chiếu với `PIN-COMMIT-PHULONG-V3.0.2.md`:

| Repo | `V4.PL.0` | `v3.0.2` | Merge-base |
|---|---|---|---|
| frontend-core | `32bffa98231d` (2026-12-14) | `8b3b26070e18` (2026-12-10) | `ec6b1cf72f` |
| frontend-admin | `95364a3b90ac` (2026-07-22) | `fd38c1b6ab81` (2026-12-17) | `b264d57ad8` |

### Tóm tắt

- **Không có commit PL mới sau 2026-12-15** ở cả hai repo. Commit PL mới nhất của frontend-core là 2026-12-14 (119011). Số liệu khớp bản cũ: 28 commit không-merge, 26 chưa có theo `git cherry`.
- **frontend-core**: 28 commit PL-only. `git cherry` báo 26 chưa có, nhưng quét theo nội dung thì **chỉ 5 hạng mục code thực sự chưa có ở v3.0.2**: 112807, 112788, 112608 phần `syncAttachments`, 115118, 119011 (còn lại là đổi version, tài liệu, hoặc đã có). Cherry đếm thừa vì 118749, 119058, 112608 phần NativeCell đã có ở v3.0.2 dưới dạng commit khác (prettier hoặc ticket khác).
- **Conflict hiện tại: 6 file, đúng như báo cáo cũ** (CLAUDE.md, package.json, Json.tsx, NativeCell.tsx, PeoplePicker.tsx, prepare-settings.ts). Không thêm file conflict mới. frontend-admin: 0 conflict, `merge-tree` sạch.
- **Không có file mới** ngoài danh sách cũ. File mới do PL thêm (không conflict): thư mục `mobile-app-promotion/` (3 file sau khi xóa test), `.plans/PLAN-{111837,112608,112788,112807,115118}.md`, README bot.
- **Rủi ro cao nhất: "conflict ngầm" ở `Json.tsx` (112807)**. Merge theo PL sẽ làm `fieldRules` đóng băng `formData` lúc mount. Rule `requiredByExpression` của bảng JSON có thể không còn bắt buộc khi Lưu/Trình, tức là hồi quy so với v3.0.2. Phải giải theo QĐ 8(b), cách làm chi tiết ở mục C.
- Rủi ro thứ hai là cấu hình: PeoplePicker lấy code v3.0.2 thì "gợi ý gần đây" của Phú Long **tắt** cho đến khi bật `ENABLE_PEOPLEPICKER_RECENT_CACHE`.
- **QĐ mới**: Q-N1 (`MobileAppPromotion` đã có chỗ dùng ở frontend-rfa, nên thứ tự bump `@ngo/core` thành ràng buộc cứng), Q-N2 (đổi định dạng ngày xuất Excel user ở frontend-admin ảnh hưởng mọi khách). Chi tiết mục D.
- `@ngo/core` sau merge phải ≥ 2.4.21 (mục E).

---

### A. Theo commit (frontend-core)

Nguồn: `git log --no-merges origin/v3.0.2..origin/V4.PL.0` (28 commit) và `git cherry`. Cột "Có ở v3.0.2?" là kết quả đọc nội dung, không chỉ theo cherry. Cột "Sau 12-15?" đều là Không.

| Hash | Ngày | Tác giả | Ticket | Tác dụng | File chính | Cherry | Có ở v3.0.2 (theo nội dung)? |
|---|---|---|---|---|---|---|---|
| `fc19d25` | 06-24 | hadh | 111837 | Tài liệu plan chặn trước/sau Date khi paste | `.plans/PLAN-111837.md` | `-` | Có |
| `c4dd4cd` | 06-24 | hadh | 111837 | `onPaste` kiểm `daysBeforeBlock/daysAfterBlock`, hủy lô paste | `Json.tsx` | `-` | Có, giống hệt (`Json.tsx:801+`, i18n key `paste-date-block-violated`) |
| `2b14765` | 06-25 | hadh | (ver) | Đổi version | `package.json` | `+` | Không cần (version) |
| `3afbb6e` | 07-21 | hadh | 112608 | `syncAttachments`: set resolver trước `triggerOnChange`, thêm `Promise.race` 500ms | `FormGenerator.tsx`, `PLAN-112608.md` | `+` | **KHÔNG** (v3.0.2 `FormGenerator.tsx:430-435` vẫn là bản cũ) |
| `354659e` | 07-21 | hadh | (ver) | Đổi version | `package.json` | `+` | Không cần |
| `8b8cff2` | 07-21 | hadh | 112608 | `NativeCell`: ATTACHMENT gọi `onCellChange` ngay, không debounce | `NativeCell.tsx` | `+` | Có (cùng logic, v3.0.2 chỉ khác dấu phẩy prettier). Đây là lý do conflict NativeCell chỉ về format |
| `55d5e73` | 07-23 | sonni | 112788 | `minWidth = c.columnProps?.minWidth \|\| 50` thay số 50 cứng | `ResizableColumn.tsx`, `PLAN-112788.md` | `+` | **KHÔNG** |
| `51ff074` | 07-23 | sonni | (ver) | Đổi version | `package.json` | `+` | Không cần |
| `00fb333` | 07-23 | sonni | 112807 | Hoist `fieldRules` thành `useMemo`; hiện `*` khi bảng rỗng và rule đầu `required` | `Json.tsx`, `PLAN-112807.md` | `+` | **KHÔNG** (đang conflict) |
| `8c1b358`, `a588b14` | 07-23 | sonni | (ver) | Đổi version | `package.json` | `+` | Không cần |
| `c3e7d9e` | 07-23 | Docs-Sync Bot | PR 33958 | README form-generator | `form-generator/README.md` | `+` | Tài liệu, auto-merge |
| `208f8b9` | 07-29 | thetvfxp | "PL_Merge Bug" (112126/112124) | PeoplePicker: lọc và làm phẳng "recent" theo type; phần lớn còn lại là prettier dấu phẩy | `PeoplePicker.tsx` | `+` | Có bản **thay thế tốt hơn** (`convertRecentToType` ở `useRecentPeoplePicker.ts:173`, kèm cờ `enableRecentCache`) |
| `2a45d02` | 07-29 | Docs-Sync Bot | PR 34135 | README people-picker "Fragile Area 6" | `people-picker/README.md` | `+` | Tài liệu; sẽ lệch với code v3.0.2, cần sinh lại |
| `2d2642c` (merge PR 35994), `68b8a0b`, `d00a004`, `35db789`, `bbe601e`, `d8ec0a5` | 09-24 | tienpt, bot | 115118 | Tự điền field trống theo bước: `setDefaultValueIfEmpty`, `defaultValueInstep`, `toStepUuid`, `validate.ts` thêm biến `value`. `bbe601e` là pipeline claude, `d8ec0a5` là README/CLAUDE.md | `FormGenerator.tsx`, `01.field-base.ts`, `validate.ts`, `PLAN-115118.md`, `CLAUDE.md` | `+` | **KHÔNG** (v3.0.2 không có `setDefaultValueIfEmpty`, `defaultValueInstep`, `toStepUuid`). Riêng `azure-pipelines.claude.yml` hai bên giống hệt |
| `9ce750c` | 11-27 | thetv | 118749 | `AccessDenied` nhận prop `logOut`; `msal.tsx` truyền `instance.logoutRedirect()` | `AccessDenied.tsx`, `msal.tsx` | `+` | Có, giống hệt (`msal.tsx:348`, `AccessDenied.tsx:6-60`) |
| `b76e41f` | 11-27 | thetv | (ver) | Nâng version | `package.json` | `+` | Không cần |
| `7e57900` | 12-02 | tienpt | 119058 | `useFsAccessApi: false` cho dropzone | `Attachment.tsx` | `+` | Có (`Attachment.tsx:795` v3.0.2) |
| `8bce681` | 12-05 | tienpt | (ver) | "upvs" | `package.json` | `+` | Không cần |
| `ba9258b` | 12-14 | longh | 119011 | Thêm component `MobileAppPromotion` + utils + test; export; `I18N_NS`; 2 AppSettingCode; bump 2.4.20 | `mobile-app-promotion/*`, `components/index.ts`, `constants/index.tsx`, `prepare-settings.ts` | `+` | **KHÔNG** |
| `8c2ee53` | 12-14 | longh | 119011 | Xóa file test `.mjs` | `mobile-app-promotion.test.mjs` | `+` | Không (xóa test mới thêm) |
| `27dd2e1` | 12-14 | longh | 119011 | Chỉnh spacing 320px, `onError` cho logo, version 2.4.19-2 | `MobileAppPromotion.tsx` | `+` | Không |
| `17645e0` | 12-14 | longh | 119011 | Đặt version 2.4.20 | `package.json` | `+` | Không |

Ghi chú: danh sách đầy đủ 28 hash đã khớp với `git log`. Cherry `-` chỉ có 2 commit (`fc19d25`, `c4dd4cd`, cùng ticket 111837). 26 commit còn lại là `+`, nhưng nhiều commit trong số đó là đổi version/tài liệu hoặc đã có nội dung tương đương ở v3.0.2 (xem cột cuối).

### A2. Theo commit (frontend-admin)

| Hash | Ngày | Tác giả | Ticket | Tác dụng | File chính | Cherry | Có ở v3.0.2? | Sau 12-15? |
|---|---|---|---|---|---|---|---|---|
| `9bf65ea` | 07-08 | MinhHieu | (pipeline PL) | Chuyển template pipeline sang `azure-pipelines.80.template.yml`; đổi tag `phulongsit`; đổi host sang `phulong.sharepoint.net.vn` | `azure-pipelines.phulongsit.yml`, `docker-compose.phulongsit.yml`, `env/phulongsit/.env.production`, `env/phulonguat/.env.production` | `+` | Không. v3.0.2 không đụng 4 file này | Không |
| `eaa332d` | 07-22 | sonni | 112754 | Xuất Excel user: thêm cột `modified` vào nhánh ngày, đổi định dạng `DD/MM/YYYY` thành `DD/MM/YYYY HH:mm` | `01.UserList.tsx:569-570` (`exportExcel`), `PLAN-112754.md` | `+` | Không | Không |

---

### B. Theo hàm / component (frontend-core + frontend-admin)

Ký hiệu trạng thái trên v3.0.2: Có = giống hệt; Khác = có bản khác; Không = chưa có. "Cờ" là cờ AppSetting hoặc cấu hình bao quanh.

| # | Hàm / component / prop / hằng | PL làm gì (file:dòng trên V4.PL.0) | Trạng thái v3.0.2 | Merge-base đổi gì cùng vùng (v3.0.2) | Đổi hành vi khách khác mặc định? | Cờ |
|---|---|---|---|---|---|---|
| 1 | `JsonField` `fieldRules` (`useMemo`, `Json.tsx:409-417`; bỏ khối cục bộ trong `validate` dòng 419+) | Tính rule của cả bảng một lần, deps chỉ `[fieldConfig.rules]` | Khác: v3.0.2 tính `fieldRules` trong `validate` (`:453+`, `:473-482` ở merge) | Prettier toàn file; thêm `eformId/eformTemplateId/eformFunctionService`; effect sync `value`, restore default rows, total row | **Có, hồi quy ngầm.** `formData` chụp lúc mount (`{}`), nên `requiredByExpression` không còn theo dữ liệu form. Phải giải theo QĐ 8(b) | Không |
| 2 | `JsonField` `label` (`Json.tsx:522-541`; v3.0.2 `:590`) | Hiện `iconRequired` khi bảng rỗng và `fieldRules[0].required === true`. Gỡ class `required-mark hidden` | v3.0.2 vẫn `hidden` từ 2024 (`required-mark hidden`, `:600`) | Như dòng 1 | **Có**: mọi khách có bảng JSON rule `required` sẽ thấy dấu `*` khi bảng rỗng (đây là mục đích fix 112807). Chỉ xét rule đầu tiên | Không |
| 3 | `JsonField` `onPaste` chặn Date 111837 (`Json.tsx:736-775`) | Kiểm khối ngày khi paste | **Có, giống hệt** (`:801+`) | Prettier | Không (net 0) | Không |
| 4 | `NativeCell` `internalOnChange` (`NativeCell.tsx:124-150`) | ATTACHMENT gọi `onCellChange` ngay, còn lại debounce | **Có** (cùng logic, v3.0.2 thêm dấu phẩy) | Prettier cả file | Không | Không |
| 5 | `FormGenerator` `syncAttachments` (`FormGenerator.tsx:403-428`, `Promise.race` ở `:421`) | Đặt resolver trước `triggerOnChange`, thêm timeout 500ms, rồi xóa resolver | **Không** (v3.0.2 `:415-437` bản cũ) | v3.0.2 thêm `SyncOptions`/scheduler upload ở vòng trước đoạn này; PL không đụng | Thấp: chỉ rút ngắn chờ khi debounce không bắn. Vòng upload nằm trước nên không bị cắt 500ms. Test lưu phiếu có file lớn | Không |
| 6 | `ResizableColumn` `onResize` (`ResizableColumn.tsx:21,30,31`) | `minWidth` theo `columnProps.minWidth`, mặc định 50 | **Không** | Không đổi | Không: mặc định vẫn 50 khi cột không khai `minWidth` | Không (theo cấu hình cột) |
| 7 | `FormGenerator` `isCurUserApproverOfCurStep` (`:204-215`), `setDefaultValueIfEmpty` (`:216-269`), `FormGeneratorRef.setDefaultValueIfEmpty` (`:101,360-362`) | Tự điền field trống khi đúng bước `toStepUuid`, người dùng là approver, field không ẩn | **Không** | v3.0.2 thêm `eformId/eformTemplateId`, gom lỗi `validate` bằng `Promise.all`, map PEOPLE default | Không: chỉ chạy khi nơi gọi gọi `setDefaultValueIfEmpty()` (frontend-rfa V4.PL.0, `05.FormGenerators.tsx:248`). frontend-rfa v3.0.2 không gọi | Cấu hình field `defaultValueInstep` |
| 8 | `FieldBaseConfig.defaultValueInstep?`, `toStepUuid?` (`01.field-base.ts:79-97`) | Thêm kiểu | **Không** | v3.0.2 +20 dòng cùng file (type khác) | Không (chỉ type) | Không |
| 9 | `getRules` nhánh `EXPRESSION` (`validate.ts:157`) | Thêm biến `value` vào context `evaluate` | **Không** | v3.0.2 thêm nhánh `FUNCTION` và tham số `eformId/.../fieldPath` ở chỗ khác trong hàm; hunk khác nhau nên auto-merge | Thấp: expression cũ không dùng tên `value` thì không đổi. Cần cho 115118 | Không |
| 10 | `PeoplePicker` `showRecentUsers` (`:398-414`; v3.0.2 `:442`) | Lọc recent theo `type`, map `item.user` thành `{...user, principal: id}` | Khác (tốt hơn): `convertRecentToType` + `enableRecentCache` | Thêm `enableRecentCache`, `departmentCodes`, `compact(value)`, `useCallback` | **Có, mất hành vi**: v3.0.2 mặc định **tắt** recent (`ENABLE_PEOPLEPICKER_RECENT_CACHE`, `:378`), V4.PL.0 cũ luôn bật | `ENABLE_PEOPLEPICKER_RECENT_CACHE` (default false) |
| 11 | `PeoplePicker` `handleSearch` (`:569-595`; v3.0.2 `:618`) | Cùng pattern recent | Khác (như dòng 10) | Như dòng 10, thêm `setSearchValue(text)` | Như dòng 10 | Như dòng 10 |
| 12 | `PeoplePicker` `handleSelected` (`:1570`; v3.0.2 `:1643`) | Không `useCallback`, luôn `addRecentPeople` | Khác: `useCallback`, chỉ thêm recent khi `enableRecentCache` | | Như dòng 10 | Như dòng 10 |
| 13 | `PeoplePicker` 6 hunk còn lại (dep array, `sortBy(value...)`, className) | Chỉ prettier hoặc phiên bản cũ hơn | v3.0.2 bao trùm (`sortBy(compact(value))`, `departmentCodes`, `pp-bordered`) | | Không | Không |
| 14 | Props `canSelectAllUsersInGroup`, `canSelectUsersInGroupSetting` (v3.0.2 `PeoplePicker.tsx:201,233,321,330,387-392`) | PL **cũng có** `canSelectAllUsersInGroup` (`:182,288,343`) từ trước merge-base; `canSelectUsersInGroupSetting` chỉ có ở v3.0.2 | Có | Không chồng chéo: PL không thêm/đổi hai prop này; nằm ngoài các hunk conflict | Không | Theo prop |
| 15 | `PEOPLEPICKER_SORT_JOB_LEVEL_ENABLED` | Không có trong frontend-core/rfa/admin cả hai nhánh | Chỉ có ở **backend-core** v3.0.2 (`principal.controller.ts:62-65`) | | Không liên quan frontend-core | Cờ BE |
| 16 | `Attachment` dropzone `useFsAccessApi: false` (`Attachment.tsx:693`; v3.0.2 `:795`) | Tắt File System Access API | **Có** | | Không (net 0) | Không |
| 17 | `AccessDenied` prop `logOut` (`AccessDenied.tsx:6-9`), `msal.tsx:348` | Logout bằng `instance.logoutRedirect()` | **Có, giống hệt** | | Không (net 0) | Không |
| 18 | `MobileAppPromotion` (`MobileAppPromotion.tsx:61`), `parseMobileAppPromotionConfig` (utils `:101`), `evaluateMobileAppPromotion` (`:301`), cùng ~20 hàm utils | Popup/banner gợi ý tải app mobile. Trả `null` khi setting rỗng hoặc `enabled !== true` (`:247`; utils `:101-120`) | **Không** | | Không (mặc định không hiển thị). Dùng các AppSettingCode `ACTIVE_IPAD_VERSION`, `PRIMARY_BUTTON_COLOR`, `COLOR_BUTTON_PRIMARY`, `TOPBAR_COLOR`, `APP_LOGO_RFA`, `APP_LOGO`, `APP_NAME`, `config.FX_MOBILE`: **tất cả có ở v3.0.2** | `AppSettingCode.MOBILE_APP_PROMOTION` (JSON, `enabled:true`) |
| 19 | `AppSettingCode.MOBILE_APP_PROMOTION`, `APP_LINK_BASE_URL` (`prepare-settings.ts:1403,1406`) | Thêm 2 key cuối enum | **Không** | v3.0.2 thêm 7 key cuối enum + khối `CUSTOM_API_PREFIX` | Không | Không |
| 20 | `I18N_NS.MOBILE_APP_PROMOTION` = `"mobileAppPromotion"` (`constants/index.tsx:396`), `export * from './mobile-app-promotion'` (`components/index.ts`) | Namespace và export | **Không** | | Không. Component có `defaultValue` cho mọi chuỗi | Không |
| 21 | frontend-admin `UsersList.exportExcel` (`01.UserList.tsx:569-570`) | `f==='modified'` vào nhánh ngày; định dạng `DD/MM/YYYY HH:mm` | **Không** | v3.0.2 đã bỏ `checkCanDeactiveUser`, đổi `handleDeactiveUser`/`handleDeleteUser`; không đụng hai dòng này, merge sạch | **Có**: mọi khách xuất Excel user thấy cột ngày có thêm giờ:phút, và trường chứa chữ `date` cũng đổi. Plan 112754 xác nhận | Không |
| 22 | frontend-admin pipeline/docker/env `phulongsit`, `phulonguat` (`9bf65ea`) | Host mới `phulong.sharepoint.net.vn`, tag `phulongsit`, template `80` | Không đụng ở v3.0.2 | v3.0.2 chỉ thêm env/pipeline `rfa-platform` (#120198) và template 54/55 | Chỉ Phú Long | Theo env |

Đã đếm: **22 mục hàm/component/prop/hằng**. Chưa có ở v3.0.2: dòng 1, 2, 5, 6, 7, 8, 9, 18, 19, 20 (frontend-core), 21 và 22 (frontend-admin). Các dòng còn lại đã có hoặc v3.0.2 có bản thay thế.

#### Soi các ticket được nhắc

- **115118**: xem dòng 7, 8, 9. Ngữ nghĩa tự điền "Ngày nhận" chỉ hoạt động khi cả frontend-rfa (truyền `curStepApprover`, gọi `setDefaultValueIfEmpty`) và backend-rfa (reset khi Trả lại/Trình lại, theo comment `toStepUuid` ở `01.field-base.ts:94-97`) đi cùng. Chỉ merge frontend-core thì nằm im, không hại.
- **112608**: tách làm hai. NativeCell đã có (dòng 4). `syncAttachments` chưa có (dòng 5).
- **112788**: dòng 6. Plan nói về `minWidth` cột, còn tiêu đề bug là "lỗi giao diện khi upload file trong bảng". Chưa xác minh khớp bug gốc (xem câu hỏi cuối).
- **119011**: dòng 18, 19, 20. frontend-rfa V4.PL.0 **đã mount** `<MobileAppPromotion>` ở `02.apps/01.main/src/app/App.tsx:63` (trong `ExpirationProvider`, truyền `isMobileBuild={appConfig.FX_MOBILE}`, `isOfficeAddin`, `fallbackLogoUrl`). Khác với bản cũ nói "không có nơi nào dùng": nay đã xác định nơi dùng là frontend-rfa. `APP_LINK_BASE_URL` vẫn **không có nơi nào đọc** trong frontend-core/rfa/admin.
- **`validate.ts value`**: dòng 9.
- **eForm `Json.tsx` 112807 dấu `*`**: dòng 1, 2.
- **`NativeCell.tsx`**: dòng 4. Hai hunk chỉ khác dấu phẩy.
- **`PeoplePicker.tsx`**: dòng 10 đến 15. Hai prop Doji nằm ngoài vùng PL đổi, không chồng.
- **`prepare-settings.ts`**: dòng 19.
- **112754 (admin)**: dòng 21.

---

### C. Conflict hiện tại (`git merge-tree --write-tree --name-only origin/v3.0.2 origin/V4.PL.0`)

#### frontend-core: 6 file conflict (khớp báo cáo cũ)

Tree trung gian: `7a79af833cfd` (không ghi vào repo). Các file khác (FormGenerator.tsx, validate.ts, 01.field-base.ts, Attachment.tsx, msal.tsx, AccessDenied.tsx, components/index.ts, constants/index.tsx, READMEs) auto-merge sạch.

| File | Hunk | Giải |
|---|---|---|
| `package.json:3-7` | `"version"`: v3.0.2 `2.4.19` vs PL `2.4.20` | Lấy số mới hơn cả hai: **2.4.21** (xem mục E). Không lấy 2.4.20 vì npm có thể đã có bản 2.4.20 với nội dung PL-only |
| `CLAUDE.md:60-66` | Cùng dòng "Form Generator": v3.0.2 thêm ghi chú Choice/DateTime/validate/Attachment; PL thêm đoạn `defaultValueInstep`/`toStepUuid`/`setDefaultValueIfEmpty` | **Gộp**: giữ nguyên dòng v3.0.2, nối vào cuối câu "Step-scoped default values: `defaultValueInstep` + `toStepUuid` on `FieldBaseConfig` ... kept separate from the original `setDefaultValue()`." (văn bản PL ở commit `d8ec0a5`) |
| `prepare-settings.ts:1419-1447` | Cùng chỗ cuối enum `AppSettingCode`: v3.0.2 thêm 7 key (`DISABLED_EDIT_DOCUMENT_ATM`, `CUSTOM_API_PREFIX`, `CUSTOM_API_PREFIX_PATHS`, `LIST_VALUE_MEAN_TRUE_IMPORT_EXCEL`, `TABLE_COLUMN_RESIZE_ENABLED`, `KEEP_TABLE_COLUMN_WIDTH_ENABLED`, `GET_REMAININGDAYS_USER`); PL thêm `MOBILE_APP_PROMOTION`, `APP_LINK_BASE_URL` | **Gộp cả hai**: giữ khối v3.0.2, rồi nối 2 key PL ngay sau. Hai tên không trùng ở v3.0.2 (đã grep). Giữ nguyên dấu phẩy/blank line |
| `NativeCell.tsx:144-148` và `:153-164` | Chỉ khác dấu phẩy cuối và cách xuống dòng mảng deps | **Lấy v3.0.2** cả hai hunk (logic giống hệt) |
| `PeoplePicker.tsx` (9 hunk: `:424`, `:447`, `:522`, `:649`, `:679`, `:707`, `:908`, `:1701`, `:2050`) | PL: recent không gating, `sortBy(value...)`, `handleSelected` thường, className không `pp-bordered`; v3.0.2: `convertRecentToType`, `enableRecentCache`, `sortBy(compact(value))`, `departmentCodes`, `useCallback`, `pp-bordered` | **Lấy v3.0.2 cả 9 hunk** (v3.0.2 bao trùm chức năng PL; PL chỉ khác ở `: item` giữ item không có `.user`, v3.0.2 loại item đó, rủi ro không đáng kể). Hệ quả cấu hình ở QĐ 25 |
| `Json.tsx:473-484` | PL xóa khối `fieldRules` trong `validate`; v3.0.2 giữ | **Gộp theo QĐ 8(b)**, xem chi tiết bên dưới |

##### Chi tiết giải `Json.tsx` (QĐ 8b, đã kiểm lại)

Vấn đề cụ thể: kết quả merge hiện có hai `fieldRules` (một memo ngoài ở `:453`, một khối cục bộ nếu lấy phía v3.0.2). Nếu lấy phía PL (xóa khối cục bộ), `validate` (`:455`, deps `:555+`) dùng `fieldRules` từ memo với deps `[fieldConfig.rules]`, nên `formData`, `dataStore`, `getExpr`, `validatorStore` bị đóng băng lúc mount. `validate` cũng **không** liệt kê `fieldRules` trong deps. `getRules` đánh giá `requiredByExpression` bằng `data.formData` ngay khi dựng rule (`validate.ts:131-133` v3.0.2).

Cách giải cụ thể:
1. Hunk `:473-484`: **lấy phía v3.0.2** (giữ khối `fieldRules = getRules(...)` trong `validate`). Như vậy `validate` luôn dùng `formData` mới nhất, đúng hành vi v3.0.2.
2. Memo ngoài `:453-461` (PL): đổi tên `labelRules` (tránh shadow `fieldRules` trong `validate`), sửa deps thành `[fieldConfig.rules, dataStore, getExpr, validatorStore, formData]`.
3. `label` (`:603-621`): dùng `labelRules` thay `fieldRules` ở điều kiện hiện `*` và trong deps `[..., labelRules, t, value]`.
4. Giữ nguyên `iconRequired` import (có sẵn `:32`).
5. Hạn chế còn lại: dấu `*` chỉ xét `labelRules[0].required`, nên bảng có rule đầu không phải `required` sẽ không hiện `*`. Đây là giới hạn của bản PL, không do merge.

#### frontend-admin: 0 conflict

`merge-tree` sạch. `01.UserList.tsx` auto-merge (hai dòng PL không bị v3.0.2 đụng).

#### Conflict ngầm (git không báo)

| # | Mô tả | Mức | Hành động |
|---|---|---|---|
| N1 | **`Json.tsx` memo `fieldRules` đóng băng `formData`** nếu merge theo PL (xem trên) | Trung bình, hồi quy logic | Giải theo QĐ 8(b) |
| N2 | **PeoplePicker recent mặc định tắt** sau merge: `ENABLE_PEOPLEPICKER_RECENT_CACHE` default `false` (`PeoplePicker.tsx:378-383` v3.0.2). Phú Long hiện luôn bật. README `people-picker` do PL thêm "Fragile Area 6" sẽ mô tả code không còn tồn tại | Thấp (cấu hình) | Bật setting cho Phú Long (QĐ 25); sinh lại README |
| N3 | **`@ngo/core` frontend-rfa V4.PL.0 phụ thuộc 2.4.20** (`package.json:161`) và import `MobileAppPromotion` (`App.tsx:10,63`). Nếu merge frontend-rfa trước khi publish core mới, build lỗi `MobileAppPromotion` không tồn tại | Cao nếu sai thứ tự | Thứ tự merge ở mục E |
| N4 | **115118 ba repo**: FE-core merge mà FE-rfa/BE-rfa không cùng merge thì tính năng im, nhưng `toStepUuid` do BE reset | Thấp | QĐ 26 |
| N5 | **admin Excel**: `f.toLocaleLowerCase().includes('date')` giờ hiển thị giờ:phút cho mọi cột ngày (xem dòng 21 bảng B) | Thấp (hiển thị) | Q-N2 |
| N6 | **frontend-admin pin `@ngo/core`**: V4.PL.0 `2.1.56`, v3.0.2 `2.4.19`. Merge giữ `2.4.19` của v3.0.2 (PL không đổi dòng này), không conflict. Admin không dùng thành phần PL-only của core | Thấp | QĐ 22: nâng admin lên bản core mới sau publish |
| N7 | **File bot**: `README`, `.plans/*` lệch code sau merge | Thấp | QĐ 32 |

Cũng đã kiểm: `azure-pipelines.claude.yml` hai nhánh giống hệt ở frontend-core; file này (và một biến khóa API viết cứng, không chép vào đây) tồn tại ở **cả hai** tip của frontend-core và ở v3.0.2 của frontend-admin. Xem QĐ cũ số 12 của phụ lục (thu hồi khóa, chuyển sang biến pipeline). Chưa đổi gì.

---

### D. Đối chiếu QĐ cũ (mục 8 của `BAO-CAO-MERGE-PL-V3.0.2.md`)

| QĐ | Nội dung | Còn đúng? | Ghi chú |
|---|---|---|---|
| 8 | `Json.tsx` 112807: chọn (b) gộp | **Đúng, xác nhận lại** | Làm rõ cách làm ở mục C: lấy hunk v3.0.2, đổi tên memo PL thành `labelRules`, deps đầy đủ, label dùng `labelRules`. Tránh N1 |
| 9 | `APP_LINK_BASE_URL` / `buildRfaEmailLink` | Đúng một phần | Frontend: `APP_LINK_BASE_URL` chỉ là enum, **không có nơi nào đọc** ở frontend-core/rfa/admin. Phần email thuộc backend (ngoài phạm vi quét này). Vẫn cần xác nhận route `/open/rfa/{id}` |
| 22 | Version sau gộp: bump, publish `@ngo/core` | **Đúng, cụ thể hóa**: `@ngo/core` 2.4.21 (không phải 2.4.20) | Mục E |
| 25 | PeoplePicker recent: (a) lấy v3.0.2 + bật cờ | **Đúng** | Thêm: H7 vẫn thấp; PL hiện luôn bật recent. Bật `ENABLE_PEOPLEPICKER_RECENT_CACHE` ở DB của Phú Long khi go-live |
| 26 | Mang PL-only: 115118, 112608(a), 112788, 119011, `validate.ts value` | **Đúng** | Sửa nhãn: "112608(a)" là `syncAttachments`, phần "(b)" (NativeCell) đã có ở v3.0.2. 111837, 118749, 119058 không cần mang (net 0). Danh sách mang sang cho frontend-core: 5 mục |
| 27 | `MobileAppPromotion` 119011: (a) mang code | **Đúng; cập nhật** | Nơi dùng đã xác định: frontend-rfa V4.PL.0 `App.tsx:63`. Vì vậy **phải** mang frontend-rfa cùng (xem Q-N1). `APP_LINK_BASE_URL` vẫn chưa có người đọc |
| 28 | Môi trường V4.PL.0 (`phulong.sharepoint.net.vn`) | **Đúng với frontend-admin** | `9bf65ea`: `phulongsit`/`phulonguat` đổi host sang `phulong.sharepoint.net.vn`, template `80`, tag `phulongsit`; v3.0.2 không đụng. Vẫn cần xác nhận `phulong` là SIT hay prod. Lưu ý `VITE_REDIRECT_URL` trong `env/phulongsit` đã dời xuống cuối file, nội dung vẫn đủ |
| 32 | File bot: lấy v3.0.2; CLAUDE.md gộp 1 câu | **Đúng** | CLAUDE.md gộp như mục C. `.plans/*` giữ cả hai (PL thêm 5 plan, không trùng tên với v3.0.2) |

Phụ lục A cũ (`PHU-LUC-A-core.md` mục 4): **các kết luận còn đúng**, số commit và 6 file conflict khớp. Chỉnh sửa nhỏ: (1) "không có nơi nào dùng `MobileAppPromotion`" chỉ đúng khi chỉ xét 5 repo core; nay xác định frontend-rfa V4.PL.0 dùng; (2) cherry báo 26 `+` nhưng chỉ 5 hạng mục code thực sự chưa có theo nội dung (đã nêu ở mục A).

**QĐ mới**
- **Q-N1 (mới)**: Thứ tự merge phải là `frontend-core` publish `@ngo/core` ≥ 2.4.21 **trước**, sau đó mới merge frontend-rfa và frontend-admin (mục E). Đề xuất: bắt buộc.
- **Q-N2 (mới)**: Định dạng ngày xuất Excel user ở frontend-admin (`DD/MM/YYYY HH:mm`) áp dụng cho mọi khách. Lựa chọn: (a) mang nguyên, (b) mang nhưng chỉ cho cột `modified`/`created`. Đề xuất (a) nếu khách khác chấp nhận có giờ; hỏi PL vì trường chứa `date` (ví dụ ngày sinh) cũng bị hiển thị giờ `00:00`.
- **Q-N3 (mới)**: Cách xử lý `fieldRules[0].required` chỉ xét rule đầu tiên khi hiện `*` bảng. Lựa chọn: (a) giữ như PL; (b) dùng `some(r => r.required)`. Đề xuất (a) để khớp bản PL đã test; (b) nếu cấu hình khách có nhiều rule.

---

### E. Version `@ngo/core` và thứ tự merge

| Repo | Pin hiện tại v3.0.2 | Pin V4.PL.0 | Đề xuất sau merge |
|---|---|---|---|
| frontend-core (tự thân) | `2.4.19` | `2.4.20` | **2.4.21** (nội dung mới khác cả hai; 2.4.20 PL có thể đã publish bản PL-only) |
| frontend-rfa | `2.4.19` | `2.4.20` | `2.4.21` (cần core mới vì import `MobileAppPromotion`) |
| frontend-admin | `2.4.19` | `2.1.56` (cũ) | `2.4.21` cho đồng bộ (admin không dùng thành phần PL-only; giữ `2.4.19` cũng chạy được) |

Thứ tự khuyến nghị:
1. backend-core-entity, backend-core-lib, backend-core (nếu có phụ thuộc BE-FE: ví dụ `toStepUuid`, 115118).
2. **frontend-core**: merge, giải 6 conflict như mục C, đổi version thành 2.4.21, build, publish `@ngo/core`.
3. frontend-rfa: merge, nâng `@ngo/core` lên 2.4.21, `yarn install`.
4. frontend-admin: merge (0 conflict), nâng `@ngo/core` lên 2.4.21.
5. Bật `ENABLE_PEOPLEPICKER_RECENT_CACHE` trong DB Phú Long khi triển khai.

---

### Câu hỏi cần quyết/xác minh

1. `@ngo/core` 2.4.20 đã được publish lên registry với nội dung PL-only chưa? (Quyết định 2.4.21 vs 2.4.20; tôi không truy cập được registry.)
2. Phú Long có đang dùng "gợi ý gần đây" của PeoplePicker không (QĐ 25)? Nếu có, cần bật `ENABLE_PEOPLEPICKER_RECENT_CACHE`.
3. Bug 112788: cấu hình PL có bảng JSON cột `ATTACHMENT` đặt `columnProps.minWidth` không? Plan chỉ nói `minWidth`, chưa xác minh khớp lỗi "giao diện upload file trong bảng".
4. `APP_LINK_BASE_URL` do thành phần nào đọc (BE email?). Ba repo frontend không đọc.
5. 115118 có kích hoạt cùng đợt không (cần frontend-rfa và backend-rfa V4.PL.0)? Nếu không, vẫn mang frontend-core nhưng ghi "chưa kích hoạt".
6. Có chấp nhận Q-N2 (định dạng ngày Excel có giờ:phút cho mọi khách) không?
7. Khóa API viết cứng trong `.azure-pipelines/azure-pipelines.claude.yml` (có ở frontend-core hai nhánh, frontend-admin v3.0.2): đã xử lý/thu hồi chưa (QĐ cũ số 12).
8. `phulong.sharepoint.net.vn` là SIT hay prod (QĐ 28)?
9. Cần xác minh thêm bằng build/test thật (không thực hiện được vì chỉ đọc): kết quả merge `Json.tsx` sau khi áp cách giải ở mục C biên dịch được (không còn `fieldRules` trùng tên), và `validate` có deps đúng.
