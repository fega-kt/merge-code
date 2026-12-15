# be4 result (34 commit, repo Doji D:/temp7/ngo-backend, đối chiếu backend-rfa v3.0.1)

| SHA | Ticket/tiêu đề | Trạng thái | Chứng cứ / STT / việc cần làm |
|---|---|---|---|
| 67eb96620a | Bug 117333: Phê duyệt hoàn thành: Người dùng thao tác được đồng thời và ghi nhận nhiều kết quả cùng lúc | NGOAI-PHAM-VI | AM (libs/am hoặc jobs/am-jobs), ngoài phạm vi core+rfa |
| d4ff9f4377 | resolve comment | NGOAI-PHAM-VI | AM (libs/am hoặc jobs/am-jobs), ngoài phạm vi core+rfa |
| 1b17358c6c | resolve comment | NGOAI-PHAM-VI | AM (libs/am hoặc jobs/am-jobs), ngoài phạm vi core+rfa |
| 3f11268e78 | task 117311 | NGOAI-PHAM-VI | Chỉ sửa Dockerfile (build/deploy) |
| 6bddb4efcb | resolve comment | NGOAI-PHAM-VI | AM (libs/am hoặc jobs/am-jobs), ngoài phạm vi core+rfa |
| 44d0310db7 | resolve conflict | NGOAI-PHAM-VI | AM (libs/am hoặc jobs/am-jobs), ngoài phạm vi core+rfa |
| f90c161b57 | [#117493] Bug 117493: Thiết lập PGV: Không lưu được thay đổi thiết lập báo cáo | NGOAI-PHAM-VI | AM (libs/am hoặc jobs/am-jobs), ngoài phạm vi core+rfa |
| f6ec0be468 | Bug 117563: Emai phê duyệt: không mở được preview file đính kèm | NGOAI-PHAM-VI | AM (libs/am hoặc jobs/am-jobs), ngoài phạm vi core+rfa |
| 328df2d909 | Task 117691: Cập nhật THÊM logic cho Task 117108: UC05-02 - Xử lý Gửi báo cáo hoàn thành theo Thiết lập báo cáo hoàn thành | NGOAI-PHAM-VI | AM (libs/am hoặc jobs/am-jobs), ngoài phạm vi core+rfa |
| 97254c4760 | fix url | NGOAI-PHAM-VI | AM (libs/am hoặc jobs/am-jobs), ngoài phạm vi core+rfa |
| 79f024440b | [#118190] Bug 118190: Hoàn thành PGV: Chủ động hoàn thành ở tab Hoàn thành không có dữ liệu gì | NGOAI-PHAM-VI | AM (libs/am hoặc jobs/am-jobs), ngoài phạm vi core+rfa |
| 70ada12e8d | [#118171] Bug 118171: Báo Cáo hoàn thành: Reload khi bấm gửi báo cáo số lượt đếm không tăng khi gửi báo cáo | NGOAI-PHAM-VI | AM (libs/am hoặc jobs/am-jobs), ngoài phạm vi core+rfa |
| e9347fb34d | Revert "[#118190] Bug 118190: Hoàn thành PGV: Chủ động hoàn thành ở tab Hoàn thành không có dữ liệu gì" | NGOAI-PHAM-VI | AM (libs/am hoặc jobs/am-jobs), ngoài phạm vi core+rfa |
| 8f5b254744 | [#118190] Bug 118190: Chủ động hoàn thành tạo báo cáo hoàn thành đã duyệt để tab Hoàn thành có dữ liệu | NGOAI-PHAM-VI | AM (libs/am hoặc jobs/am-jobs), ngoài phạm vi core+rfa |
| 3e394ec9e2 | [#118190] Bug 118190: Chủ động hoàn thành tính 1 lượt báo cáo (submitCount = 1) | NGOAI-PHAM-VI | AM (libs/am hoặc jobs/am-jobs), ngoài phạm vi core+rfa |
| d62957a37a | [#118190] Bug 118190: Lưu tài liệu đính kèm của báo cáo chủ động hoàn thành đúng thư mục AWI/<reportId> | NGOAI-PHAM-VI | AM (libs/am hoặc jobs/am-jobs), ngoài phạm vi core+rfa |
| a2f0444d88 | [#118190] Bug 118190: Chặn reportId do client gửi trùng báo cáo đã có | NGOAI-PHAM-VI | AM (libs/am hoặc jobs/am-jobs), ngoài phạm vi core+rfa |
| 098050283b | Task 118030: Đưa các api xử lý quy trình RFA về 1 API | XUNG-DOT | STT 26 (BE RFA U7, GOP, ghi chú v4, đã chốt). v3.0.1 đã có sẵn API gộp: workflow-actions.controller.ts:80-98 (/start/:id nhận rfaRelatedItemsId, check người tạo/người trình), :148 request-to-change, :185 approve, :238 skip (:256 sendMailAfterWfAction), :259 reject, :291 return, :354 keep-decision, :377 request-to-support, :401 submit-support đều có requestId/sendMail/sendMailByTemplate/updateReferrers; workflow.controller.ts:388,429 (userCanSee/newApproversId tự phân quyền, workflow-approver-and-step.service.ts:629,1052); request.controller.ts:736-753 change-requester có requestId + breakPermissionAfterChangeRequester. Phần lệch: Joi thiếu shareOutside ở request-to-change/reject/return/keep-decision/skip (workflow-actions.validation.ts:24-118) => làm theo Excel 26 (thêm Joi.object().allow(null)). Ngoài Excel 26 còn 2 điểm Doji sửa mà v3.0.1 chưa có, xem mục CAN-PORT (updateReferrersAndNotify; apply-change/skip chưa truyền shareOutside). Không port: ký số gộp vào /approve (Doji cũng không port). |
| c4ed6fc208 | update | NHIEU-COMMIT | Thuộc Task 118030, chỉ thêm forwardRef DI cho WorkflowSendEmailService/RequestService ở 5 service workflow để chạy runAfterWfAction; xét ở 098050283b. v3.0.1 gọi sendMailAfterWfAction ở controller nên không cần. |
| 7a1eb4579a | update | NGOAI-PHAM-VI | Chỉ sửa .plans/PLAN-118030.md (tài liệu) |
| adb5a3a2ee | bug 118171 | NGOAI-PHAM-VI | AM (libs/am hoặc jobs/am-jobs), ngoài phạm vi core+rfa |
| a7da6ce6a2 | Merged PR 37482: task 117311 | NGOAI-PHAM-VI | Chỉ sửa Dockerfile (build/deploy) |
| 5244eef976 | Merged PR 38153: bug 118171 | NGOAI-PHAM-VI | AM (libs/am hoặc jobs/am-jobs), ngoài phạm vi core+rfa |
| 8fe658e44d | Merged PR 37974: [#118171] Bug 118171: Báo Cáo hoàn thành: Reload khi bấm gửi báo cáo số lượt... | NGOAI-PHAM-VI | AM (libs/am hoặc jobs/am-jobs), ngoài phạm vi core+rfa |
| 7a835b29e2 | Bug 118356: Rủi ro: Tạo thành công rủi ro bị mất quyền truy cập xem chi tiết PGV | NGOAI-PHAM-VI | AM (libs/am hoặc jobs/am-jobs), ngoài phạm vi core+rfa |
| 7e493601ff | Bug 118397: Rủi ro: Nội dung Email thông báo Rủi ro hiển thị sai mergeField | NGOAI-PHAM-VI | AM (libs/am hoặc jobs/am-jobs), ngoài phạm vi core+rfa |
| 3758740026 | Bug 118423: Hoàn thành PGV: Chủ động hoàn thành nhưng số Lần gửi báo cáo bị tăng lên | NGOAI-PHAM-VI | AM (libs/am hoặc jobs/am-jobs), ngoài phạm vi core+rfa |
| e696a6164a | Bug 118453: KHCV: Nội dung Email thông báo thiếu thông tin Danh sách thành viên | NGOAI-PHAM-VI | AM (libs/am hoặc jobs/am-jobs), ngoài phạm vi core+rfa |
| 6fdc6fc110 | Bug 118453: KHCV: Nội dung Email thông báo thiếu thông tin Danh sách thành viên | NGOAI-PHAM-VI | AM (libs/am hoặc jobs/am-jobs), ngoài phạm vi core+rfa |
| ac76d80761 | [#117328] Bug 117328: Từ chối báo cáo hoàn thành qua email: lưu ghi chú mới nhất và giữ xuống dòng | NGOAI-PHAM-VI | AM (libs/am hoặc jobs/am-jobs), ngoài phạm vi core+rfa |
| 6a3022efe0 | Task 118623: UC04 - 01 - Cập nhật thiết lập gửi thông báo đến hạn / quá hạn | NGOAI-PHAM-VI | AM (libs/am hoặc jobs/am-jobs), ngoài phạm vi core+rfa |
| 7b3eb2f4cd | Task 118623: sửa theo review - cảnh báo quá hạn kiểm tra trực tiếp ngày gửi, thoát sớm | NGOAI-PHAM-VI | AM (libs/am hoặc jobs/am-jobs), ngoài phạm vi core+rfa |
| f91b1591b0 | Task 118623: sửa theo review - giới hạn cận trên deadline cho truy vấn ứng viên cảnh báo đến hạn | NGOAI-PHAM-VI | AM (libs/am hoặc jobs/am-jobs), ngoài phạm vi core+rfa |
| 43f8092f74 | Bug 118984: Thong bao qua han PGV - gui ca phieu Chua thuc hien da qua han | NGOAI-PHAM-VI | AM (libs/am hoặc jobs/am-jobs), ngoài phạm vi core+rfa |

## Danh sách CAN-PORT gom theo repo đích

Không có commit nào ở trạng thái CAN-PORT thuần. Hai điểm phụ nằm trong commit 098050283b (Excel STT 26 không phủ), đề nghị agent giai đoạn 2 cân nhắc, đều nhỏ và không cần cờ AppSetting:

Repo đích: D:/temp7/v4/backend-rfa
1. `libs/rfa/src/services/request/request.service.ts` + `controllers/request/request.controller.ts` (v3.0.1 dòng 299-370): thêm `RequestService.updateReferrersAndNotify(data)` (chuyển nguyên khối gửi mail trong controller `/update-referrers`: lấy attachments task con mới nhất, `emailService.sendMailUpdateReferrers`, chỉ gửi khi `sendTo && isSendEmailNotification && status !== Draft`), controller gọi lại hàm này. Các service workflow-approve (dòng 1144), reject, return, keep-decision, request-to-change đang gọi thẳng `requestService.updateReferrers` nên mất mail SHARE_REQUEST_WORKFLOW_ACTION; đổi sang `updateReferrersAndNotify(...).catch(log)`. Phụ thuộc: không. KHONG-CHAC về mức ưu tiên: đây là sửa lỗi Doji tự làm, v3.0.1 vẫn có lỗi gốc.
2. `libs/rfa/src/controllers/workflow-actions/workflow-actions.controller.ts` (:173 apply-change, :238 skip): hiện không nhận/truyền `shareOutside` (Doji truyền ở skip và apply-change, kèm Joi). Nếu Doji FE còn gửi `shareOutside` ở hai route này thì cần thêm vào Joi + service skip/applyChange. Gộp chung việc Joi của STT 26.
