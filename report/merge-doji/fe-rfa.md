# Báo cáo fe-rfa: merge Doji -> v3.0.1 (D:/temp7/v4/frontend-rfa, nhánh merge/doji)

Theo chỉ đạo mới của user: KHÔNG commit. Thay đổi để ở working tree (chưa commit). Cột "SHA mới" = "đã sửa file X".
Phạm vi quét: `git log --no-merges v3/main..deploy/doji -- 01.libs/01.rfa 02.apps/01.main` (50 commit). Cấu trúc v3.0.1 đã đổi tên thư mục (`rfa-detail-new` -> `01.rfa-detail`, `04.rfa-action-bar`...), nên so theo chức năng.

## Đã sửa (working tree)
- `01.libs/01.rfa/src/pages/07.search/01.SearchList.tsx`: thêm `formatDate` cho cột tuỳ biến (Task 113900, 8996e03b5c). Dùng tên `formatDate` như RFAList/listing-config của v3.0.1 (Doji dùng `format`). Chỉ có tác dụng khi cấu hình cột có `formatDate`, không đổi hành vi mặc định.

## Bảng commit/nhóm Doji
| SHA Doji | Mô tả | Quyết định |
|---|---|---|
| 8996e03b5c | 113900 cột thời gian + format ở RFAList/SearchList | RFAList: v3.0.1 đã có `formatDate`. SearchList: đã sửa file SearchList.tsx |
| 775f9d690d | 117452 tắt hạn xử lý vẫn bắt nhập (WorkflowStageConfig + wfRights) | Đã có sẵn trong v3.0.1 (giống hệt), không cần port |
| 05f0a95967 | chọn toàn bộ user trong group (WorkflowConfigStepPO) | Đã có sẵn trong v3.0.1 (`canSelectAllUsersInGroup`) |
| 883b0c46ac, d56dba8f43 | 92281 nút tạo phiếu từ phiếu đã duyệt (func-config, createBTERFromBTA, item1..10) | Đã có sẵn trong v3.0.1 (func-config, ActionBar, request.ts) |
| 6636d87809 | xóa phiếu qua deleteItemsFollowConfig; populate `item1` ở todo | Xóa: đã có trong v3.0.1. `item1` populate trong todo: bỏ vì todo v3.0.1 cấu trúc khác, không có luồng mở itemId đó (item1 phục vụ nhánh xe/phòng họp) |
| 97b7fcb391 | 101552 danh sách tham chiếu (phân trang theo setting) | Đã có sẵn trong v3.0.1 (`00.ReferenceDataList.tsx` dùng defaultPageSize) |
| 11ac191004 | upload file (bỏ await breakPermissions, useBackendService) | Bỏ vì v3.0.1 thắng: đã có fix upload riêng (setting `NON_AWAIT_BREAK_PMS_REQUEST`, commit e99c8236/c5f03067) |
| a6aa15016a | 91985 loading khi đăng trao đổi (`setLoading` cho Comment) | Cần repo khác (frontend-core Comment v3.0.1 chưa có prop `setLoading`); chưa port phía RFA để tránh lỗi TS |
| 4e1446a194, c9cc956903 | chữ ký số / quản lý chữ ký (CreateSignatureModal) | Bỏ vì v3.0.1 thắng (STT 77, 58: Doji không dùng ký số) |
| 44c91080f9, 5111da8ec5, d39aee77ce | 91809 in chữ ký ảnh theo tên bước (request-service getInfoStepWithSign) | Bỏ vì v3.0.1 thắng (STT 87) |
| 5cb6bdc999, cca9742e52, cb12e4ea55, a5e675606a, 1513dd1254, 575aaf3254, 7a594df87c, d9af59f99c, 1da2aea581, 8d5eb21901 | Recall / "Phê duyệt lại" (ActionBar, RFARecallModal, mobile ButtonAction/RFAMobileDetail, workflow-actions-service) | Chờ PM (STT 57). Không làm |
| 892a446c50 | 97311 hiển thị mô tả recall ở WorkflowStage | Chờ PM (STT 76/57, gắn recall) |
| 7b4e2bed95 | 96942 sơ đồ tiến trình: getTasksInStep / firstTask khi RETURNED | Cần quyết định: sửa `99.WorkflowStage.tsx`, cùng vùng STT 76 (check với PM) nên không làm; hỏi PM khi chốt 76 |
| 92173887cd | 118030 gom API xử lý quy trình về 1 API (WorkflowActionModal, workflow-service, mobile) | Bỏ vì v3.0.1 thắng (STT 84, 67) |
| a374eabd0c, 8b0267e827, d71f3b6e85, eb04091ca0 | import/export excel user (UserList, ImportExcelModal) | Bỏ vì v3.0.1 thắng (STT 93: màn user nằm ở frontend-admin, lấy v3.0.1) |
| bfb9dccc23, c1e8368e43, 8d913746c7, 670a2fddc4 | 92488 thêm nhanh người dùng (UserDetail, OrgChart) | Bỏ vì v3.0.1 thắng (STT 89, 93) |
| 15f6c58d0e, 9d79c5aa9b, f74e8c2710, d7123ad5a4, 7ef75c32f1, 5990a43d79, bfa23567fb | Org chart: import excel phòng ban, cập nhật phòng ban, fix cây | Bỏ vì v3.0.1 thắng (STT 89-91) |
| 85b66487d2, 7aaac005ea, 9bf9e04da9, d326efdf70, 722a1644c4, 7dc2296758, 835f1fb32e, 980199077e | 02.apps/01.main: build/env dojisit, version fanxipan-cli | Ngoài phạm vi merge code (cấu hình deploy/env của Doji, có URL SIT); không bịa, không port. Cần người triển khai quyết định |
| (đã port trước) | ClientLogo (STT 66), sortByJobLevel (9), PEOPLEPICKER (47), RELATED_ITEM_LOCK (50) | Đã port, không làm lại (0bf83002 là ClientLogo) |

## Chờ PM / không làm
STT 57 (recall, kéo theo toàn bộ nhóm recall ở trên), 74 (dashboard RFA), 76 (WorkflowStage), 22, 36 (không thuộc FE RFA qua commit nào ở trên).
Dashboard (STT 74) và các báo cáo/quy trình (STT 68-75): Doji không có commit riêng ở `01.libs/01.rfa` thuộc nhóm này ngoài các mục trên; xe/phòng họp bỏ.

## Cần repo khác
- frontend-core: thêm prop `setLoading` cho `Comment` (`src/components/comment/Comment.tsx`, `Input.tsx`, `context.tsx`: gọi `setLoading(true/false)` quanh onSave; Doji core có sẵn). Sau đó RFA thêm `setLoading={setLoading}` vào 2 chỗ `<Comment>`/`attachmentUseBackendSerive` trong `commons/components/comment/RFANewComment.tsx` (hiện RFANewComment.tsx v3.0.1 có sẵn state `setLoading`).
- frontend-admin: toàn bộ nhóm org-chart/user (STT 89-93) do agent/repo đó xử lý.
