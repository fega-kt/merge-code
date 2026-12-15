# Review be-core (backend-core, backend-core-lib, backend-core-entity)

Phạm vi: git diff working tree 3 repo ở D:/temp7/v4. Đối chiếu Doji gốc ở D:/temp7/ngo-backend.

Tổng: BLOCKER 0, MAJOR 1, MINOR 2, NIT 2.

## Kết quả tsc
- backend-core-lib (`libs/00.core-service/tsconfig.lib.json`): chỉ có TS4115 (thiếu `override`) ở `principal-base.service.ts:15` và `principal.service.ts:29`. Đây là constructor, không nằm trong dòng đã sửa (diff chỉ thêm 1 dòng kiểu ở dòng 57), nhiều khả năng do lệch phiên bản TS/cấu hình, không phải lỗi do merge. Không có lỗi ở principal.dal.ts và related-item.service.ts.
- backend-core-entity (`libs/00.core/tsconfig.lib.json`): không lỗi ở related-item.entity.ts.
- backend-core (`libs/00.core/tsconfig.lib.json`): xem mục cuối (chạy nền, kết quả bổ sung nếu có).

## Phát hiện

### MAJOR
1. `backend-core-lib/libs/00.core-service/src/services/principal/principal.dal.ts` nhánh `departmentCode/departmentCodes` (khoảng dòng 276-343): nhánh này `return repo.aggregate([... ...this.pipelineSearch])` sớm, trước đoạn pipeline đã thêm `sortByJobLevel`. `pipelineSearch` (dòng 45-~210) không có `$sort`, chỉ `$limit 10` cứng. Hệ quả: khi FE gửi `sortByJobLevel: true` kèm `departmentCode(s)`, cờ bị bỏ qua hoàn toàn. Doji gốc (ngo-backend principal.dal.ts dòng 192-223) có `$addFields/$sort/$project` ngay trong `pipelineSearch` nên nhánh phòng ban luôn được sort. Đây là sai khác hành vi so với Doji với đúng tình huống chọn người theo phòng ban. Ngoài ra `userService.findAll(..., { limit })` cắt N user trước khi sort nên dù thêm sort ở pipeline cũng không lấy đúng "N người cấp cao nhất"; cần thêm `orderBy` hoặc bỏ limit ở bước findAll khi cờ bật. Sửa đề xuất: khi `query.sortByJobLevel`, chèn khối `$addFields/$sort/$project` trước `$limit` của pipelineSearch (tạo `pipelineSearchSorted` có điều kiện) và không cắt limit ở findAll (hoặc sort bằng JS theo jobLevel rồi mới slice). Cần xác nhận với PM nhánh phòng ban có thuộc phạm vi cờ này không.

### MINOR
2. `principal.dal.ts:486-487`: `$sort` rồi `$project: { jobLevelSort: 0 }` rồi `$limit`. Có `$project` chen giữa nên MongoDB không gộp được `$sort`+`$limit` (top-k), phải sort toàn bộ tập sau `$match` (giới hạn 100MB bộ nhớ nếu không `allowDiskUse`). Cú pháp đúng (đã đọc: `$cond/$convert/$sort/$project` hợp lệ, sort đứng TRƯỚC `$limit`, field `user.jobLevel` có trong `$project` của lookup users dòng 379 nên dùng được). Sửa đề xuất: bỏ `$project` chen giữa, đặt `{ $project: { jobLevelSort: 0 } }` sau `$limit` (sau lookup), để `$sort`+`$limit` liền nhau; và thêm tie-breaker `_id: 1` vào `$sort` cho kết quả ổn định.
3. `principal.dal.ts:571-594` (sort `group.users` trong lookup): `jobLevelSort` là string (`'a'` hoặc `'$jobLevel'`), nên "10" xếp trước "2" (so sánh chuỗi). Giống đoạn gốc đã có ở dòng 668-684 và Doji, nên giữ nhất quán được; nhưng khác với `$convert to int` ở sort cấp principal (dòng 478) nên thứ tự user trong nhóm và thứ tự principal không cùng quy tắc. Chấp nhận được; ghi nhận.

### NIT
4. `$not: { $gt: ['$user.jobLevel', ''] }` (dòng 474) đã bao gồm hai điều kiện null/'' trước nó, thừa; copy nguyên từ Doji nên giữ.
5. package.json `dojisit` dùng `--mount-path=eofficev3` khác các script khác (`eofficev4`) nhưng đúng với Doji gốc (dòng 27 ngo-backend) và Doji chạy v3; chấp nhận. Thêm `cross-env NODE_ENV=development NODE_OPTIONS=--openssl-legacy-provider` theo chuẩn script v4, khác Doji gốc (không có) nhưng vô hại. Thứ tự chữ cái đúng (sau build:job, trước feconsit).

## Từng file
- `backend-core/libs/00.core/src/controllers/principal/validations.ts`: thêm `sortByJobLevel: z.boolean().optional()` vào `searchValidation`. Cần thiết vì Zod `z.object` strip key lạ. Ổn. (`searchAdvanceValidation` không đụng; không có yêu cầu.)
- `backend-core/.../principal.controller.ts`: kiểu body có `sortByJobLevel`, `data` đi cả vào `buildKey` (cache key phân biệt có/không cờ, không lẫn cache) và `principalService.search(data)`. Ổn.
- `backend-core/package.json`: xem NIT 5.
- `principal.service.ts`: chữ ký `search` thêm `sortByJobLevel?` khớp `IPrincipalDAL`. Ổn. Grep: `principalService.search` chỉ gọi từ controller; tham số thêm tùy chọn nên không phá nơi gọi khác.
- `principal.dal.ts`: cờ tắt -> spread `[]`, pipeline y hệt v3.0.1 (đã đọc, sạch). Cờ bật: xem MAJOR 1, MINOR 2-3. Nhánh `includes`/`exclude` không ảnh hưởng.
- `related-item.service.ts`: `IRelatedItemCreateResult.autoCreate?` và `autoCreate: item.autoCreate` khớp Doji (dòng 177). Item không có cột -> `undefined`, không crash. Ổn.
- `related-item.entity.ts`: `@Property({ type: types.boolean, nullable: true }) autoCreate?: boolean` khớp Doji (entity Doji dòng 30-31). Mongo không cần migration; doc cũ = undefined. Ổn, không đụng index.

## Lưu ý liên repo (ngoài phạm vi repo được giao)
- Doji ghi `autoCreate: true` khi tạo related item ở `libs/rfa/src/services/request/request.service.ts:594` (nhánh `condition?.relatedItem`). Cần người rà soát backend-rfa kiểm tra đã port dòng này chưa; nếu chưa thì cột vẫn trả về nhưng luôn rỗng. Grep ở backend-core* không thấy chỗ nào ghi `autoCreate`.
- Entity `@ngo/backend-entity` trong node_modules của lib/core phải được build lại có `autoCreate` thì `item.autoCreate` mới đúng kiểu khi build thật (tsc local của lib không báo lỗi nên bản local đang có trường này).
