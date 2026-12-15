# Review be-rfa (D:/temp7/v4/backend-rfa, working tree chua commit)

tsc: `npx tsc --noEmit -p apps/api/tsconfig.app.json` -> 0 loi (khong co loi o file nao).

## Phat hien
### MAJOR
1. Hanh vi doi ca khi co tat: 5 service workflow (approve/reject/return/keep-decision/request-to-change; approve:1145, keep-decision:285, reject:496, return:661, request-to-change:477) truoc day chi goi `updateReferrers` (khong gui mail). Nay goi `updateReferrersAndNotify` => neu payload `updateReferrers.isSendEmailNotification` = true va co `sendTo` thi se GUI MAIL (sendMailUpdateReferrers) -- khong phu thuoc co AppSetting. Doji goc cung lam vay (qua workflow-sendemail.runExtrasAfterWfAction) nen dung y Doji, nhung voi v3.0.1 la thay doi hanh vi. Can xac nhan FE v3.0.1 khong dong thoi goi /update-referrers (se gui mail 2 lan) va chap nhan gui mail. De xuat: neu muon giu y het v3.0.1 khi chua bat, bo qua mail o nhanh workflow (hoac gate bang co).

### MINOR
2. request.controller.ts: sau refactor, `taskService`, `principalService`, `emailService` van con dung o cho khac (update-transferees...) nen khong thua; import `_`/RfaStatus/TaskStatus da bo dung (khong con tham chieu). OK.
3. request.service.ts:1064-1076 (createdNewRequestFromRequest): khac Doji o cho chi ke thua khi co `!urlCreateAPI` (Doji khong gate urlCreateAPI) va khi co tat KHONG set idsRelatedItems (Doji luon set `[]`). Khi tat: newRequest khong co key idsRelatedItems, relatedIts = [newItem] nhu v3.0.1 -> giu nguyen hanh vi (da doc nhanh tat). Khac biet voi Doji la co chu y, chap nhan duoc.
4. Entity `idsRelatedItems` them cot nullable types.array o RequestEntity: khong them index, khong anh huong khach khac (nullable). Can nho migrate/seed AppSetting `RFA_CREATE_FROM_RFA_INHERIT_RELATED_ITEMS_ENABLED` (chi khai bao enum o consts/index.ts; khong co seed/FE tham chieu trong D:/temp7 -> FE khong can neu chi la cau hinh BE).

### NIT
5. package.json: them script `dojisit`, `dojisit:rfa-jobs` (mount-path eofficev3) - khong anh huong runtime.

## Da doc, on
- consts/index.ts: enum them dung, khong trung gia tri.
- request.service.ts updateReferrersAndNotify: chu ky `IUpdateReferrers` khop (requestId,newReferrers,action,sendTo,note,sendCc,taskId,customEmailCode,isSendEmailNotification); import maxBy/filter/compact/TaskStatus/RfaStatus/IUpdateReferrers co du; logic giong het code goc trong controller.
- request.controller.ts /update-referrers: giu check quyen `checkPermissionView`, goi service dung kieu (data khop IUpdateReferrers).
- workflow-actions.controller.ts + validation: `shareOutside` them vao applyChange, skip, va Joi cho request-to-change/skip/reject/return/keep-decision (IShareOutside da import). approve validation da co san tu truoc (khong thay doi).
- workflow-request-to-change applyChange & workflow-skip: tham so shareOutside la tham so cuoi, optional -> cac noi goi cu khong vo; shareOutside goi `requestService.shareOutside(requestId, mails, [], note, attachments, taskId, cc)` dung chu ky nhu o cac service khac; chay nen co `.catch`.
- workflow-revoke.service.ts: `completedDate: null` hop le (tsc ok), cung y voi Doji (recall).
- related-item.service.ts: `status: req?.status` ok (tsc ok).
- Thong bao: `logger` co khai bao o ca 6 service workflow da sua.
