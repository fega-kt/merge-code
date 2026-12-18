# Kế hoạch merge Phú Long (V4.PL.0) lên v3.0.2, kết hợp test và sinh spec bằng RFA-V4

Ngày lập: 2026-12-18. Căn cứ: `phulong/CHOT-QUYET-DINH-PL.xlsx` (45 QĐ đã chốt, cột CHỐT + "Ghi chú của bạn" là chuẩn), báo cáo `BAO-CAO-MERGE-PL-V3.0.2.md`, quy ước của `D:\AI-Agent\RFA-V4\CLAUDE.md`.

## 0. Hai nơi, hai vai trò

| Nơi | Vai trò | Ràng buộc |
|---|---|---|
| `D:\temp7\v4\*` (7 repo, đang ở `v3.0.2`) | **Nơi merge.** Nhánh `merge/V4.PL.0-into-v3.0.2` (backend-rfa đã có sẵn nhánh local) | Chỉ push nhánh merge, không push `v3.0.2` |
| `D:\AI-Agent\RFA-V4` | **Nơi test + sinh spec.** `repos/` là bản đọc, git-ignore, pin `v3.0.2` (`repos/source-lock.tsv`, `docs/srs/source-pins.tsv`) | Không sửa code trong `repos/`. Core / admin / dotnet là vùng ngoài phạm vi (hook `outside-scope-guard` chặn, cần Human đồng ý). Cấm push thẳng `master`/`v3.0.x`, agent không tự merge PR |

Hệ quả: merge xong ở `temp7`, rồi **đổi pin của RFA-V4 sang nhánh merge** để chạy test. Việc đổi pin là "version nguồn mới" nên đi theo routing B03 của RFA-V4, không refresh âm thầm. Cần bạn đồng ý trước.

## 1. Giai đoạn P0: chuẩn bị (không đụng code)

1. Việc của bạn (sheet "Việc trước merge"): kiểm npm `@ngo/backend` 0.7.83 và `@ngo/core` 2.4.20; quyền publish `@ngo/*`; thu hồi khóa API trong `azure-pipelines.claude.yml`; phát lệnh "bắt đầu merge".
2. Fetch lại 7 repo với **refspec rõ** cho `V4.PL.0` và `v3.0.2` (fetch trơn không cập nhật hai ref này), đối chiếu `git ls-remote`, ghim SHA vào báo cáo.
3. **Chạy baseline trên v3.0.2 trong RFA-V4 trước** (`npm run e2e:run -- --no-interactive`) để biết suite hiện đỏ/xanh ở đâu. Không có baseline thì không phân biệt được lỗi do merge hay lỗi cũ. Suite hiện có 60 ca (smoke + FL-01..FL-12); lần chạy 2026-12-14 là 50 Pass, 10 "lỗi đã biết" (`test.fail()`, tính là kết quả mong đợi). Phủ tốt: workflow cơ bản/nâng cao, tự skip/tự duyệt, CRUD, admin, RBAC. **Không có ca nào cho tính năng chỉ có ở Phú Long**, phải viết ở P3 (chỉ viết kiểm chứng được sau khi merge). Môi trường E2E tắt RabbitMQ/Redis/ES/OneSignal, DB là metadata SIT (không phải Phú Long), nên email, Power Automate, DMS, ký số thật, Vault và job `rfa-jobs` không test tự động được, chuyển thành checklist UAT hoặc test đơn vị.
4. Lưu ý: không có quyền vào DB Phú Long, nên mọi cấu hình của họ là `[UNVERIFIED]`. E2E chỉ chạy trên metadata local `rfa_e2e`.

## 2. Giai đoạn P1: merge theo thứ tự repo (ở `D:\temp7\v4`)

Mỗi repo: cắt `merge/V4.PL.0-into-v3.0.2` từ `v3.0.2`, merge `origin/V4.PL.0`, giải conflict, commit, rồi qua **cổng build** mới sang repo kế.

| # | Repo | Việc chính (theo QĐ) | Cổng |
|---|---|---|---|
| 1 | backend-core-entity | Không làm gì | - |
| 2 | backend-core-lib | 3 conflict (V8). QĐ 44 bỏ qua script build | build, publish (bạn làm) |
| 3 | backend-core | Dockerfile giữ `ipv4first` (QĐ 24). QĐ 20/40: `/user/update-digi-sign` giữ kiểm ManageUser, mongo v4. QĐ 17: lấy chữ ký nội bộ active, **không** viết script migrate. QĐ 41: fallback validSigns trả mảng rỗng | build, publish `@ngo/backend` (bạn làm) |
| 4 | frontend-core | 6 conflict (V14). QĐ 26: mang hết phần chỉ có ở Phú Long | build, publish `@ngo/core` ≥ 2.4.21 (bạn làm) |
| 5 | backend-rfa | 22 file. Xem bảng quyết định bên dưới. **Loại hẳn #120214 DMS (QĐ 37)** | `tsc`, test đơn vị |
| 6 | frontend-rfa | 19 file. QĐ 4: giữ v3.0.2 và hoàn nguyên tay 3 hunk `wfStageEdit`. QĐ 9/45: kiểm route `/open/rfa/{id}` | build |
| 7 | frontend-admin | Chỉ nâng `@ngo/core` | build |

Bảng quyết định cho backend-rfa / frontend-rfa:

| Lấy Phú Long | Chọn phương án | Việc kèm theo |
|---|---|---|
| QĐ 1, 3, 6, 8, 9, 10, 19, 26, 42, 43, 45 | QĐ 7=b, 11=b, 13=b; 12, 14, 16, 25, 27 = a | QĐ 5: CONTAIN làm giống ADO. QĐ 15: lấy `skip-task-overdue.ts` v3.0.2 và thêm key config (mặc định 0 tiếng). QĐ 2: merge xong mới test |

Mang thêm: #120044 (33), #120252 (34), #120248 (35), #119952 (36). Bỏ ra: #120214 (37). QĐ 22/23/38 bỏ qua nên `package.json` backend-rfa không tự nâng `@ngo/backend`; nếu bạn vẫn publish bản mới thì phải xong trước khi build backend-rfa.

Quy tắc commit: một commit merge mỗi repo, sau đó mỗi nhóm QĐ một commit vá, ghi rõ số QĐ trong message. Không push, không publish npm khi chưa hỏi bạn.

## 3. Giai đoạn P2: đưa bản merge vào RFA-V4 để test

1. Xin bạn đồng ý: đổi `repos/source-lock.tsv` và `docs/srs/source-pins.tsv` sang nhánh merge (nhánh RFA-V4 `chore/pl-merge-test` cắt từ `origin/master`, theo quy ước repo).
2. `repos/` chứa cả Core / admin, là vùng ngoài phạm vi của RFA-V4. Việc đọc thì được, nhưng nếu phải chỉnh để chạy thì phải hỏi bạn.
3. Điểm chưa rõ cần thử: e2e chạy 3 app (`Core-BE :28290`, `RFA-BE :28291`, `RFA-FE :26117`) dùng `@ngo/*` từ registry hay từ source. Nếu từ registry thì chưa publish bản mới là chưa test được. Sẽ xác nhận bằng một lần chạy smoke.

## 4. Giai đoạn P3: test

Chạy `npm run e2e:run -- --no-interactive`, so với baseline của P0. Viết ca mới theo quy ước RFA-V4 (`e2e/tests/<id>-<slug>.mt.spec.ts`, nhãn `#<id> AC-n`, không `skip/fixme/waitForTimeout`, chỉ ghi vào DB `rfa_e2e*`).

| Nhóm | QĐ liên quan | Ca cần có |
|---|---|---|
| Luồng cốt lõi | 2, 10 | Tạo, trình, trả lại, từ chối; trình lỗi phải throw; tự duyệt khi trùng người trình |
| Bỏ qua nếu trùng | 1 | Phiếu trùng bước thì bỏ qua đúng bản Phú Long |
| Job quá hạn | 15 | `hoursSkip=0` skip ngay; trả lại/từ chối không còn gọi tiếp duyệt (cần seed bước và hạn) |
| Xuất tờ trình | 3, 36 | Phiếu không cấu hình mẫu thì **không** tự xuất mẫu (QĐ 3 là hành vi mới so với khách khác); watermark nhiều bước |
| Ký số | 17, 21, 33, 41 | Chữ ký nội bộ, guard 119082, tick xanh |
| Quyền | 20, 40 | `/user/update-digi-sign` từ chối người không có ManageUser |
| Thông báo và email | 11, 14 | Email theo `workEmail || loginName`; thông báo Từ chối |
| Giao diện | 4, 8, 12, 29, 43 | `wfStageEdit`, dấu `*` bảng JSON, `customStatusEn`, banner lỗi lưu quy trình |
| Tải tài liệu, ủy quyền | 34, 35 | Phiếu đã duyệt chặn tải một phần; ủy quyền khi `requestTypes` rỗng |
| Export | 16, 42 | Excel async; ngày `DD/MM/YYYY HH:mm` |

Ca chỉ kiểm tay (Power Automate, Vault, ký số thật VNPAY/CMC, DMS, mobile): ghi `<!-- manual-only: AC-n -->` và đưa vào checklist UAT.

Điều kiện đạt: không có ca nào đỏ mới so với baseline; ca đỏ cũ ghi lại riêng; `tsc` và build 7 repo xanh.

## 5. Giai đoạn P4: sinh spec

Làm trong RFA-V4, theo luồng sẵn có của họ, không tự chế:
1. `node scripts/ai/ba/drift.mjs` để lấy danh sách lệch giữa SRS (`docs/srs/RFA/`) và code đã merge.
2. Mỗi tính năng mới hoặc đổi hành vi: `/srs-gap` (code có, SRS thiếu/sai) hoặc `/ba-impact` nếu là thay đổi yêu cầu. Gom theo nhóm ở bảng P3. Cổng GB do bạn ký (có thể bảo agent ghi hộ trong chat).
3. Cập nhật `docs/srs/traceability-matrix.md`, chạy `npm run test:matrix` để sinh `docs/qa/test-matrix.md` nối spec với ca test.
4. Các hành vi **khác với khách khác** phải ghi rõ trong spec: QĐ 3 (không tự xuất mẫu), QĐ 6, 10, 42 (đổi cho mọi khách), QĐ 13 (cần cờ job).
5. Cấu hình Phú Long là `[UNVERIFIED]`; spec chỉ ghi tên setting và mặc định theo code, không ghi giá trị.

## 6. Giai đoạn P5: sau merge

1. Chạy query chuyển chữ ký nội bộ active (QĐ 17), viết riêng, không nằm trong merge.
2. Seed/config trên Phú Long: mục 7 của báo cáo (AppSetting, `APP_LINK_BASE_URL`, `ENABLE_JOB_UPDATE_USER_HANDLE`, SIGNATURE_TICK_*, v.v.). Việc của bên triển khai.
3. UAT các mục `manual-only`. Cập nhật báo cáo và sheet "Chỉ có ở Phú Long/v3.0.2" (N5 DMS đổi thành "không mang").

## 7. Rủi ro chính

- Core và frontend-core nằm ngoài phạm vi RFA-V4, nhưng phải merge (QĐ 17, 20, 26, 40). Cần bạn cho phép rõ ràng khi chạm vùng này.
- Độ phủ E2E hiện tại có thể rất thấp, nên "xanh" chưa chứng minh được merge đúng. Vì vậy P3 phải viết ca mới.
- Thiếu cấu hình thật của Phú Long: lỗi do dữ liệu/config chỉ lộ ra ở UAT.
- Lệch version `@ngo/*` (QĐ 22/23/38 bỏ qua) có thể làm build backend-rfa lỗi.

## 8. Cần bạn trả lời trước khi bắt đầu

1. Cho phép đổi pin RFA-V4 sang nhánh merge (nhánh `chore/pl-merge-test`).
2. E2E dùng `@ngo/*` từ registry hay build từ source? Nếu chưa biết, tôi thử bằng smoke ở P3.
3. Ai publish npm và khi nào (bạn hay pipeline).
