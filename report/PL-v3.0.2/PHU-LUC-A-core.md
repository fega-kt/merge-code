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
