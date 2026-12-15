# fe5-result (Doji ngo-frontend, 34 commit, nền v3.0.1)

Quy ước: FE-rfa = `D:/temp7/v4/frontend-rfa`, FE-core = `D:/temp7/v4/frontend-core`, BE-rfa = `D:/temp7/v4/backend-rfa`. Dòng v3.0.1 lấy từ `refs/remotes/origin/v3.0.1`.

| SHA | Ticket/tiêu đề | Trạng thái | Chứng cứ / STT / việc cần làm |
|---|---|---|---|
| 691fdba22d | Bug 117333 Phê duyệt hoàn thành đồng thời nhiều kết quả (AM ReportComplete) | NGOAI-PHAM-VI | AM (01.libs/03.am) |
| 934a35a06d | Bug 117501 Thiết lập PGV lỗi UI màn nhỏ | NGOAI-PHAM-VI | AM |
| 0b08c7b5c9 | Bug 117500 Thiết lập PGV chưa có thông báo lưu | NGOAI-PHAM-VI | AM |
| 10141284d0 | Bug 117493 Thiết lập PGV không lưu thiết lập báo cáo | NGOAI-PHAM-VI | AM |
| 98bdab9f31 | Bug 117503 Thiết lập PGV Tab+Enter radio | NGOAI-PHAM-VI | AM |
| c992d03df3 | Merge deploy/doji vào users/sonni/117503 | NGOAI-PHAM-VI | Merge commit nhánh AM (không có file danh sách) |
| 775f9d690d | Bug 117452 Doji-RFA tắt hiển thị hạn xử lý nhưng vẫn bắt nhập khi thêm bước | CO-SAN | FE-rfa `01.libs/01.rfa/src/pages/09.workflow-stage/02.WorkflowStageConfig.tsx:31,35` (prop wfRights), `:66-69` (showSLA = configStepDuedateModeDisplay === HAS_PERMISSION), `:81` (`!item.dueDate && showSLA`); `99.WorkflowStage.tsx:2141` truyền `wfRights={wfRights}` cho WorkflowStageConfig. Giống hệt logic Doji. |
| e67a9d3fca | bug 117564 Preview file định dạng không hỗ trợ (preview-support.ts + Preview.tsx) | DA-PORT | FE-core working tree: `src/utils/preview-support.ts` (mới), `src/components/attachment/modals/preview/Preview.tsx:~677-699` (blockUnsupportedPreview, cờ `AppSettingCode.PREVIEW_UNSUPPORTED_WARNING_ENABLED`, prepare-settings.ts:1371). Phần dư nhỏ: Doji bọc `getPreviewUrl` trong try/catch (hasError -> message.warning + onLoad) trong FilePreview; bản port chưa có (xem mục CAN-PORT, tùy chọn). |
| 5e61762143 | Bug 117565 Email phê duyệt ghi chú xuống dòng (AM ActivityLog) | NGOAI-PHAM-VI | AM |
| 284c3ebca1 | fix cmt (Preview: chuyển message.warning vào FilePreview/Preview, bỏ UnsupportedPreview) | DA-PORT | Gộp cùng e67a9d3fca: FE-core Preview.tsx dạng cuối (useEffect warning ở cấp Preview, không còn component UnsupportedPreview). |
| 2051794b39 | sửa key i18n (`-message-preview-unsupported`) | DA-PORT | FE-core Preview.tsx:~693 dùng đúng key `${I18N_NS.COMMON}-message-preview-unsupported`. |
| cd54732bd1 | Bug 117932 Thiết lập cảnh báo nút Khôi phục mặc định (AM) | NGOAI-PHAM-VI | AM |
| 83a94ee437 | Bug 118190 Chủ động hoàn thành tab Hoàn thành (AM) | NGOAI-PHAM-VI | AM; bị revert bởi 0c9eafa44f |
| 6b865f3036 | Bug 118190 Áp dụng chủ động hoàn thành tab kiểu 3,4 (AM) | NGOAI-PHAM-VI | AM; bị revert bởi 6c1d17f00d |
| 6c1d17f00d | Revert 6b865f3036 | NGOAI-PHAM-VI | AM |
| 0c9eafa44f | Revert 83a94ee437 | NGOAI-PHAM-VI | AM |
| 241516462e | Bug 118190 Chủ động hoàn thành upload vào AWI/<reportId> (AM) | NGOAI-PHAM-VI | AM |
| dff73eced7 | Bug 118190 reportId dùng crypto.getRandomValues (AM) | NGOAI-PHAM-VI | AM |
| d855d69025 | Bug 118214 Thông báo Preview không hiện khi bấm lại (setVisible sau setCurrentItem; điều kiện `visible &&`) | DA-PORT | FE-core Preview.tsx: useEffect có `visible && currentItem && blockUnsupportedPreview`, deps gồm `visible` (đã port). Phần `setVisible(true)` đặt sau `setCurrentItem/setItems` trong handle `open`: nên kiểm lại thứ tự khi port final (KHONG-CHAC, thứ tự cosmetic). |
| 92173887cd | Task 118030 Đưa API xử lý quy trình RFA về 1 API (FE) | CAN-PORT | Đa số CO-SAN ở v3.0.1: FE-rfa `commons/services/workflow-actions/workflow-actions-service.ts:6,26,38` (ISendMailByTemplate/IUpdateReferrers/IShareOutside), `:54` startWorkflow(requestId, rfaRelatedItemsId), approve/reject/return/skip/keepDecision có requestId + payload; `workflow-service.ts:223` userCanSee, `:257` newApproversId; `request-service.ts:2204` changeRequester(..., requestId); `WorkflowActionModal.tsx:989-1117` dựng payload, `:1355-1471` truyền vào API; `00.RFADetail.tsx:4178` startWorkflow kèm related items (không còn break/send). PHẦN DƯ chưa có ở v3.0.1, xem mục CAN-PORT. Phụ thuộc BE 118030 (chunk BE). |
| e4dcfba632 | Bug 118341 KHCV tab Kế hoạch trắng trang (AM PlanTab) | NGOAI-PHAM-VI | AM |
| 4531dfe0f1 | Bug 118341 (lần 2) | NGOAI-PHAM-VI | AM |
| 873edcb355 | Bug 118328 Chi tiết PGV text tràn nút | NGOAI-PHAM-VI | AM |
| 22b9bb798d | Bug 118397 Email Rủi ro sai mergeField | NGOAI-PHAM-VI | AM |
| 63fc1f3698 | fix Rủi ro: bấm thông báo sai link | NGOAI-PHAM-VI | AM |
| ab58fdec81 | Bug 118458 Cập nhật gửi email PGV lỗi UI | NGOAI-PHAM-VI | AM |
| 8c5a439f64 | Bug 118650 Danh sách PGV mất order | NGOAI-PHAM-VI | AM |
| 2aa66a51a6 | Task 118623 Thiết lập gửi thông báo đến hạn/quá hạn | NGOAI-PHAM-VI | AM |
| 6e4a1070c4 | Task 118623 sửa theo review | NGOAI-PHAM-VI | AM |
| eb39b41d40 | Task 118623 cập nhật plan | NGOAI-PHAM-VI | Chỉ .plans, thuộc AM |
| 3d4c489252 | Bug 118757 Danh sách PGV trang 2 | NGOAI-PHAM-VI | AM |
| 0c1a85b0d4 | Bug 118757 (chỉ .plans) | NGOAI-PHAM-VI | Tài liệu plan, AM |
| f9bf20018a | Bug 119098 Căn cột danh sách báo cáo hoàn thành | NGOAI-PHAM-VI | AM |
| b4e20bfe00 | Bug 119099 UI mục kết quả thực hiện | NGOAI-PHAM-VI | AM |

## Danh sách CAN-PORT gom theo repo đích

### frontend-rfa (`D:/temp7/v4/frontend-rfa`), từ 92173887cd (PHẦN DƯ; mô tả tham chiếu `.plans/PLAN-118030.md` của Doji). Phụ thuộc: BE 118030 phải xử lý break-permission + gửi mail trong các API tương ứng (BE v3.0.1: start đã tự làm ở workflow-start.service.ts:723-724, restart `:805` thì chưa thấy). Nên cờ: không cần cờ FE nếu BE đi cùng cùng đợt (deploy FE+BE cùng nhau), nếu BE chưa có thì KHÔNG port các bước "bỏ" để tránh mất mail/phân quyền.
1. `01.libs/01.rfa/src/commons/services/workflow-actions/workflow-actions-service.ts`:
   - `requestToChange` thêm tham số cuối `requestTaskAttachments?: ATMItem[]` và gửi trong body (v3.0.1 hiện có `requestToChangeDuedate`, giữ lại, thêm cạnh).
   - `applyChange(requestId, taskId, approverNote?, shareOutside?: IShareOutside)` gửi shareOutside (v3.0.1 hiện chỉ 3 tham số, dòng ~80).
   - `requestToSupport` thêm `requestTaskAttachments?: ATMItem[]` sau `isSupervisor` (dòng ~227), gửi trong body.
2. `commons/components/WorkflowAction/WorkflowActionModal.tsx`: truyền các tham số mới trên (requestTaskAttachments cho requestToChange/requestToSupport, shareOutside cho applyChange; nhiều task: chỉ task đầu gửi shareOutside); bỏ ghi `requestTaskAttachments` sau action trừ `editSupervisor`; bỏ `breakPermissionAfterRequestToChange/ApplyChange/RequestToSupport/SubmitSupport` + `sendMailAfterAction` còn lại; `shareOutside` cuối onOk chỉ chạy cho action BE chưa xử lý (cờ `shareOutsideByBE=false`, vd yêu cầu huỷ). Hiện v3.0.1 còn `workflowService.breakPermissionAfterAddTask` ở dòng 1841 (Doji đã bỏ vì BE tự làm: addApprover/changeApprover/addChecker/changeChecker).
3. `pages/01.rfa/01.rfa-detail/98.other-modals/stamp-modal/StampModal.tsx:~277-280`: `approveWorkflow(curTask.id, comment, undefined, undefined, undefined, lastestInfoRfa?.id)` và bỏ `workflowService.breakPermissionAfterActionWorkflow` (+ import workflowService nếu không còn dùng).
4. `pages/01.rfa/01.rfa-detail/08.digital-sign/UpdatePositionDigitalSignModal.tsx:~513` (Doji: `digital-sign/DigitalSignModal.tsx`): `approveWorkflow(task.id, comment, undefined, selectedDepartment, undefined, rfa.id)` và bỏ `sendMailAfterApprove` + `breakPermissionAfterActionWorkflow`. Ghi chú: Excel nói "bỏ ký số" (quyết định dev), nên bỏ qua mục 4 nếu màn ký số bị loại; kiểm lại KHÔNG CÓ DÒNG EXCEL cụ thể.
5. Trình lại (restart): `pages/01.rfa/01.rfa-detail/04.rfa-action-bar/ActionBar.tsx:~2083-2084,2132-2133`, `03.rfa-mobile-detail/03.ButtonAction.tsx:~511-512`, `03.rfa-mobile-detail/00.RFAMobileDetail.tsx:~2298-2299`: bỏ `breakPermissionAfterStartWorkflow` + `sendEmailAfterStartWorkflow` sau `restartWorkflow/startWorkflow`, chỉ khi BE tự làm (xem phụ thuộc). Nhánh `cancelByJob` (amv) giữ nguyên break/send.
   - Cảnh báo: mục 5 và phần bỏ ở mục 2 tùy BE; nếu chưa chắc, đánh dấu CHO-BE và để giai đoạn 2 quyết.

### frontend-core (`D:/temp7/v4/frontend-core`), tùy chọn, từ e67a9d3fca
- `src/components/attachment/modals/preview/Preview.tsx` (FilePreview, quanh dòng 308): bọc `await getPreviewUrl(...)` trong try/catch; khi lỗi `setHasError(true)`, `message.warning(t('common-message-preview-unsupported', ...))`, luôn gọi `onLoad()` ở finally, `if (hasError) return null`. Cờ: dùng chung `PREVIEW_UNSUPPORTED_WARNING_ENABLED` (mặc định tắt giữ hành vi cũ). Mức ưu tiên thấp, KHONG-CHAC Doji có cần cho lỗi mạng hay không.
