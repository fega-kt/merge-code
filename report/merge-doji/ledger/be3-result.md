# be3 result (36 commit, repo Doji D:/temp7/ngo-backend)

| SHA | Ticket/tiêu đề | Trạng thái | Chứng cứ / STT / việc cần làm |
|---|---|---|---|
| 0c69b364c8 | refactor (principal.dal jobLevel $toInt -> $convert) | DA-PORT | (liên quan XUNG-DOT STT 9, BE Core U13, Tìm kiếm người và nhóm; Excel: GOP, đã chốt) Đã port trong working tree: backend-core-lib/libs/00.core-service/src/services/principal/principal.dal.ts:478 (`$convert {input:'$user.jobLevel', to:'int', onError:'z', onNull:'z'}`) trong nhánh `sortByJobLevel` (cờ tham số). v3.0.1 không có sort jobLevel ở search nên không CO-SAN. |
| fb7dfe5c33 | Bug 104127: Room web - lỗi nút [Thêm mới] màn Phân quyền phòng họp (thêm POST /user/clear-cache-by-login-name + UserService.clearCacheByLoginName; package.json thêm script dojisit) | NGOAI-PHAM-VI | Chức năng gốc là phòng họp. Code chạm core nhưng không có caller trong ngo-backend/libs (grep) và không có trong ngo-frontend deploy/doji (git grep), tức chỉ client phòng họp ngoài gọi. v3.0.1 chưa có (grep clearCacheByLoginName/clear-cache-by-login-name = 0 trong 4 repo BE). KHONG-CHAC nếu PM muốn giữ: endpoint tuỳ chọn, ghi chú xóa key `CURRENT_USER_\|<loginName>` KHÔNG lowercase trong khi auth.guard.ts:561 của v3.0.1 lowercase key, và endpoint không có @Permissions (rủi ro). Đề xuất bỏ. package.json: script env, bỏ |
| 342e4b6fa3 | update domain api Doji SIT | NGOAI-PHAM-VI | docker-compose.doji.yml (env/deploy) |
| 4f85499050 | update domain api Doji SIT | NGOAI-PHAM-VI | docker-compose.doji.yml (env/deploy) |
| f81edb6abc | docs: PLAN-116757 mail báo cáo hoàn thành | NGOAI-PHAM-VI | Tài liệu .plans, thuộc AM |
| 9cd3b1ebbf | Task 116757: email Báo cáo hoàn thành cho Người giao | NGOAI-PHAM-VI | AM (libs/am), ngoài phạm vi |
| 3af68b1792 | docs: PLAN-116757 (trùng f81edb6abc, bản cherry-pick) | NGOAI-PHAM-VI | Tài liệu .plans, AM |
| 416f8d89e5 | Task 116757 (trùng 9cd3b1ebbf, bản cherry-pick) | NGOAI-PHAM-VI | AM (libs/am) |
| 99f4e7e37d | Phiếu giao việc đã giao (Chủ thể giao việc) 116762 | NGOAI-PHAM-VI | AM (assignment), package.json chỉ là script env |
| 67cd458294 | Bổ sung theo comment (116762) | NGOAI-PHAM-VI | AM (assignment) |
| 3eda738fdd | Merge PR 37247 116762 into deploy/doji | NGOAI-PHAM-VI | Merge commit, toàn file AM |
| 3c8c6d4f55 | Bổ sung view phiếu giao việc do tôi quản lý 116763 | NGOAI-PHAM-VI | AM; azure-pipelines.claude.yml là build/CI |
| 0afd68b139 | Merge PR 37256 116763 into deploy/doji | NGOAI-PHAM-VI | Merge commit, AM + CI |
| 9e874f4b35 | save để deploy test power automate (report-complete) | NGOAI-PHAM-VI | AM report-complete, Power Automate |
| b3e2e7f957 | Merge branch deploy/dojisit into users/sonni/116759-task | NGOAI-PHAM-VI | Merge commit không đổi file, AM |
| 26f6100864 | revert hard code (report-complete automate) | NGOAI-PHAM-VI | AM |
| 8304ee51de | PLAN 116759, bỏ deadline ở reject | NGOAI-PHAM-VI | AM |
| 58631625e7 | resolve comment 116759 | NGOAI-PHAM-VI | AM |
| e9c53b965a | Task 116965: UC05-01 hoàn thành phiếu cho người giao việc | NGOAI-PHAM-VI | AM |
| 694392f283 | resolve comment 116965 | NGOAI-PHAM-VI | AM |
| 76be5bd918 | Task 116764: UC03 đếm số lượt báo cáo hoàn thành | NGOAI-PHAM-VI | AM (report-complete, assignment-list) |
| 9bab4d6c90 | Task 116764 (tiếp) | NGOAI-PHAM-VI | AM |
| eb661388cf | Task 116764 (tiếp) | NGOAI-PHAM-VI | AM |
| 0e90270e43 | Task 116966: UC05-02 tự động hoàn thành khi gửi báo cáo hoàn thành (assignment.entity) | NGOAI-PHAM-VI | AM entity |
| 536c5b5dce | Task 116759: Phê duyệt/Từ chối Báo cáo hoàn thành từ email | NGOAI-PHAM-VI | AM |
| bfe663a51f | [#117108] report-complete auto approve | NGOAI-PHAM-VI | AM |
| 4bc8c98b29 | resolve comment 117108 | NGOAI-PHAM-VI | AM |
| c1f992fd3b | [#116766] email plan (plan.controller, notification.entity AM) | NGOAI-PHAM-VI | AM (libs/am) |
| 0187f0ab97 | resolve comment 116766 | NGOAI-PHAM-VI | AM |
| 830fcd2939 | Task 117054: UC04-01 cảnh báo phiếu đến/quá hạn (am-jobs) | NGOAI-PHAM-VI | AM jobs |
| 3a79145369 | resolve comment 117054 | NGOAI-PHAM-VI | AM jobs |
| aeff4e6813 | [#117153] email + thông báo Rủi ro và Vấn đề phát sinh | NGOAI-PHAM-VI | AM (risk) |
| 7faac42b44 | resolve comment 117153 | NGOAI-PHAM-VI | AM |
| 558358c074 | resolve comment 117153 | NGOAI-PHAM-VI | AM |
| 888a034f4b | Task 117160: UC06-03 email khi chỉnh sửa Phiếu giao việc | NGOAI-PHAM-VI | AM |
| 3fee6b8a51 | [#117326] report-complete attachment link | NGOAI-PHAM-VI | AM |

## Danh sách CAN-PORT gom theo repo đích

Không có. Toàn bộ 36 commit là DA-PORT (1, STT 9), NGOAI-PHAM-VI (35). Ghi chú: fb7dfe5c33 là ứng viên tuỳ chọn (backend-core-lib user.service.ts + backend-core user.controller.ts) nếu PM xác nhận cần endpoint xóa cache theo loginName cho client phòng họp; mặc định bỏ.
