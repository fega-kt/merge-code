# Review fe-admin (frontend-admin + scripts-local)

Phạm vi: `D:/temp7/v4/frontend-admin` (working tree chưa commit, chưa có node_modules nên không chạy tsc, chỉ đọc code) và `d:/project_ai/merge-code/scripts-local/*.ps1` (không chạy script).
Đối chiếu Doji: `D:/temp7/ngo-frontend` (deploy/doji).

Tổng: BLOCKER 0, MAJOR 3 (đều ở scripts-local), MINOR 6, NIT 3.

## A. frontend-admin

### 01.libs/04.home/.../03.HomeContentOption2/ContentOption2Grid.tsx (mới) - đã đọc, ổn
- Khác bản Doji (`git show HEAD:` ở ngo-frontend) duy nhất ở tên export `HomeContentOption2Grid` (diff 1 dòng). Import đủ (`useCurrentUser`, `usePreparedData`, `AppSettingCode`, `axios`, `React`, hooks), deps `useCallback [currentUser.token, settings]` đủ, `CatItem` export không đụng tên khác. File UTF-8 chuẩn (tiếng Việt hiển thị mojibake chỉ do console PowerShell).
- NIT: `fetchData` không xử lý trường hợp `CAT` rỗng/undefined (`apiGetItem.map` ném lỗi, bị catch bắt và `console.error`). Hành vi y hệt Doji, nên giữ nguyên. Cờ tắt thì không chạy.

### ContentOption2.tsx - nhánh cờ bật: ổn. Nhánh Legacy (cờ tắt): MINOR, KHÔNG còn giữ nguyên 100% v3.0.1
- Wrapper `HomeContentOption2` (dòng 114-119) dùng hook đúng quy tắc (không có hook trong nhánh điều kiện; mỗi nhánh là component riêng). `getSettingAsBoolean(code: AppSettingCode | string)` có sẵn trong `frontend-core/src/contexts/prepare/prepare-settings.ts:1467`, enum string gán được cho `string`. Cờ chưa đặt thì `getSettingValue` rỗng, trả false (Legacy). Import `../../../commons/misc/const` đúng đường dẫn (pages/protected/03.xxx lên 3 cấp là `src/`). `AppHomeConfig` từ `../../../App` vẫn dùng ở Legacy (dòng 14). `import React` giữ lại là cần vì `jsx: "react"` ở tsconfig; `useCallback/useEffect` đã bỏ đúng (Legacy không còn dùng). Chỉ gọi site ở `App.tsx:67`, chữ ký không đổi.
- MINOR (ContentOption2.tsx:52 và bỏ `id` ở dòng ~60): Legacy bị đổi hành vi so với v3.0.1: v3.0.1 gán `.onclick` bằng `getElementById(item.NAVIGATE)` lên div bên trong; bản mới `onClick={() => window.open(item.NAVIGATE,'_self')}` trên thẻ ngoài. Khác biệt thực tế: (1) bấm vào phần padding của thẻ cũng điều hướng (đúng ý thẻ `cursor-pointer`, giống chú thích ở Grid); (2) nếu `NAVIGATE` rỗng/undefined, v3.0.1 không làm gì (getElementById trả null), bản mới gọi `window.open(undefined,'_self')` và có thể điều hướng sang about:blank/"undefined"; (3) bỏ `id={item.NAVIGATE}` nên mọi CSS/script bên ngoài chọn theo id đó sẽ mất (grep trong 04.home/07.admin không thấy nơi dùng `getElementById`). Đề xuất: nếu muốn cờ tắt đúng nguyên v3.0.1 thì hoàn lại handleClick+id; hoặc giữ onClick nhưng thêm guard `item?.NAVIGATE &&`. Đây là sửa lỗi có chủ ý (ledger fe2/fe3 chưa ghi quyết định cho phần Legacy), nên xin xác nhận PM.

### commons/misc/const.ts - đã đọc, ổn
- `HOME_OPTION2_GRID_ENABLED` thêm đúng vào `AppSettingCodeAdmin` (dòng 244-245), không trùng khóa. Backend không khai báo/seed khóa này (cũng như `HIDE_GROUP_MANUAL_CREATED`, `DISABLE_SHAREPOINT`: các khóa Admin chỉ có ở FE), nên bật cờ phải tạo AppSetting trong DB thủ công. Ghi chú vận hành, không phải lỗi.

### package.json (root) và 02.apps/01.main/package.json
- Đã đọc, ổn về cú pháp: root `"dojisit": "lerna exec --scope @ngo/main -- yarn serve:dojisit"` khớp Doji; `serve:dojisit` có trong 02.apps/01.main.
- NIT: Doji `serve:dojisit` không có `--host`, bản v4 có (đúng chuẩn các serve khác của v4, chấp nhận được).
- MINOR: Doji có `build:dojisit` (`cross-env ENV_FOLDER=dojisit yarn build`), bản mới không thêm, và `env/dojisit` thiếu `.env.production` (Doji có). `vite build`/`yarn build` với ENV_FOLDER=dojisit sẽ ném lỗi vì không đọc được .env.production. Nếu chỉ dùng dev thì bỏ qua; nếu cần build thì thêm cả hai (cần giá trị URL thật, nên chưa thể tự suy ra).

### 02.apps/01.main/env/dojisit/.env.development
- Joi (`02.apps/01.main/vite.config.ts`): khóa bắt buộc `VITE_BACKEND_API_CORE`, `VITE_LOGO_URL`, `VITE_LOGO_LOADING_URL` đều có. Joi.object mặc định cấm khóa lạ; 7 khóa trong file (`VITE_BACKEND_API_CORE, VITE_TENANT, VITE_GRAPH_APP_ID, VITE_AZURE_FUNCTION_API, VITE_LOGO_URL, VITE_LOGO_LOADING_URL, VITE_NO_PREPARE_SP`) đều nằm trong schema (NO_PREPARE_SP phải là YES/NO, đang là YES). Hợp lệ.
- MINOR: file là bản mẫu từ ngosit (tenant 1work, graph app id, logo của ngosit) chứ không phải giá trị Doji; Doji gốc dùng khóa cũ `VITE_BACKEND_API` (đã được đổi đúng sang `_CORE`, port 26293 thành 28290). Đã bỏ `VITE_ECM_API_URL`, `VITE_STAMP_API_URL`, `VITE_FROALA_KEY`, `VITE_*_ADD_IN` của Doji (đều hợp lệ trong Joi) nên trình soạn thảo Froala/ký số/add-in có thể không chạy khi dev. `VITE_NO_PREPARE_SP=YES` bỏ qua prepare SharePoint (`frontend-core/src/contexts/prepare/prepare-sp.ts:39`), nên `sp?.webUrl` là undefined và ảnh banner/icon trang chủ Option2 sẽ trỏ `undefined/...` khi chạy local (chỉ ảnh hưởng xem thử UI).

## B. scripts-local

### MAJOR
1. `config.ps1:20-21` (`Invoke-InRepo`): `cmd /c ... | Tee-Object` phát từng dòng log ra pipeline, nên hàm trả về mảng (log + $true/$false) chứ không phải bool. Hậu quả: `02-overlay-local-code.ps1:9,16` `if (-not (Invoke-InRepo ...))` không bao giờ `exit 1` dù build hỏng (mảng khác rỗng là truthy); `03-typecheck.ps1:15` `[bool]$ok` luôn True nên bảng kết quả báo Ok cho cả repo tsc lỗi. Sửa: `cmd /c "$Cmd" 2>&1 | Tee-Object -FilePath $log | Out-Host` (và các `return` giữ nguyên), hoặc trả `$LASTEXITCODE -eq 0` qua biến script-scope.
2. `03-typecheck.ps1:9` (FeCore): `D:\temp7\v4\frontend-core\tsconfig.json` có `"extends": "../../tsconfig.json"` trỏ tới `D:\temp7\tsconfig.json`, file này không tồn tại (đã kiểm tra), nên tsc sẽ báo TS5083 ngay. Cấu trúc đó chỉ đúng khi frontend-core nằm trong `node_modules/@ngo/core`. Sửa: bỏ dòng FeCore (code của core đã được typecheck gián tiếp qua FeRfa/FeAdmin sau overlay) hoặc dùng tsconfig tạm ở `frontend-rfa/tsconfig.json`.
3. `02-overlay-local-code.ps1:30-36`: overlay `frontend-core` (version 2.4.13) vào `frontend-admin/node_modules/@ngo/core`, nhưng admin khai báo `@ngo/core 2.2.50` (`frontend-admin/package.json:158`; rfa mới là 2.4.13). Chỉ thay `src` + `index.ts` còn `package.json` giữ 2.2.50, nên admin có thể gặp lỗi TS/hành vi giả do lệch phiên bản core, không phản ánh đúng nền v3.0.1 của admin. Sửa: không overlay FeAdmin (admin không có thay đổi core nào), hoặc xác nhận admin cần core 2.4.13.

### MINOR
- `04-run-backend.ps1:6-8`: kiểm tra `.env.development` ở gốc repo là sai chỗ; file thật nằm ở `backend-core/apps/api/env/.env.development` và `backend-rfa/apps/api/env/.env.development` (đều tồn tại), và thông báo "libs/00.core-shared/..." chỉ có trong backend-core-lib. Kết quả: luôn in cảnh báo sai. Ngoài ra script chạy `yarn nx serve api` thô, trong khi các script của repo dùng `NODE_ENV=development NODE_OPTIONS=--openssl-legacy-provider fanxipan run ... -- nx serve api` (xem `backend-core/package.json:10` mục `dojisit`); cần xác nhận cách nạp env/cổng có hoạt động không khi không qua fanxipan.
- `02b-restore.ps1`: không hoàn tác `backend-core-lib/node_modules/@ngo/backend-entity` (02:11-15 có tạo `dist.orig` ở đó) và không chạy lại `node scripts/copyCore.js` nên `01.libs/01.core` (gitignored) của FeRfa/FeAdmin vẫn là bản đã overlay sau khi restore.
- `01-install.ps1:9`: `postinstall` của frontend-admin chạy `npx sort-package-json` (và backend-core cũng vậy), sẽ sắp xếp lại và có thể làm bẩn `package.json` đã sửa (`dojisit`, `serve:dojisit`) khi cài. Nên chạy `git diff package.json` sau cài; không nguy hiểm nhưng dễ gây diff nhiễu.
- `02-overlay-local-code.ps1:14,25,34`: `robocopy /MIR` không kiểm tra mã thoát (>=8 là lỗi) và dùng `/MIR` nên nếu `dist` nguồn rỗng do build hỏng (xem MAJOR 1) thì sẽ xóa sạch `dist` đích; nên kiểm tra `Test-Path "$src\ts"` trước khi mirror.

### NIT
- `03-typecheck.ps1:18` ghi "so với `git stash`" trong khi quy ước repo cấm stash khi rà soát; ghi "so với base v3.0.1" cho an toàn.
- `05-run-frontend.ps1` chỉ chạy frontend-rfa; chưa có đường chạy frontend-admin (`yarn dojisit`/`serve:dojisit` cần `fanxipan proxy`).
- `01-install.ps1:5` `corepack enable` có thể cần quyền admin trên Windows (đã `2>$null`, không chặn).

### Đã kiểm chứng đúng
- tsconfig tồn tại: `backend-core-entity/tsconfig.app.json`, `backend-core-lib/tsconfig.app.json`, `backend-core/apps/api/tsconfig.app.json`, `backend-rfa/apps/api/tsconfig.app.json`, `frontend-rfa/02.apps/01.main/tsconfig.json`, `frontend-admin/02.apps/01.main/tsconfig.json`.
- Tên package: `@ngo/backend-entity` (entity), `@ngo/backend` (lib), `@ngo/core`; `backend-core/backend-rfa/node_modules/@ngo/{backend,backend-entity}` có thật; layout `dist/ts/src/index.js` của entity/lib khớp `main` của package trong node_modules nên robocopy dist-sang-dist là đúng. `yarn build-ts` có ở entity và lib. `scripts/copyCore.js` có ở frontend-rfa và frontend-admin. Env `ngositonprem` có thật ở frontend-rfa.
- Backup dist.orig/core.orig chỉ tạo 1 lần (guard `Test-Path`), nên overlay chạy lại an toàn; `$LogDir` trong `scripts-local/logs` không ghi đè mã nguồn repo.
