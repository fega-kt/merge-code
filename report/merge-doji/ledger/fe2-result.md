# Ledger fe2 (repo Doji: D:/temp7/ngo-frontend, 34 commit)

Nen v3.0.1 doc bang `git show refs/remotes/origin/v3.0.1:<path>` o `D:/temp7/v4/*`. Tat ca commit AM (`01.libs/03.am`) la NGOAI-PHAM-VI (AM). Excel = `BANG-101-DIEM-CONFLICT-DOJI.xlsx`.

| SHA | Ticket/tieu de | Trang thai | Chung cu / STT / viec can lam |
|---|---|---|---|
| 6aa4ee8806 | 90082 TMS hover nut bao cao hoan thanh, text rating | NGOAI-PHAM-VI | Chi sua `01.libs/03.am` (ReportCompleteTab MemberRate/WorkRate): AM. |
| d358d11f7a | update PR | NGOAI-PHAM-VI | Chi sua AM (ReportCompleteCreateModal/Draft): AM. |
| eb8ef9ef2b | update PR | NGOAI-PHAM-VI | Chi sua AM (ProgressReportModal): AM. |
| 15f6c58d0e | 85864 loi import excel phong ban so do to chuc | XUNG-DOT | STT 91 (FE Settings/Admin U-03, Chien luoc NEN, da chot, ghi chu v4 = lay v3.0.1): dung `ImportExcelDepartmentModal` cua v3.0.1, bo `OrgChartImportExcel` Doji. Phan RFA cua commit (`01.rfa/.../01.org-chart/01.OrgChart.tsx` bo cot isPnl khoi export; `02.OrgChartImportExcel.tsx` doi `if`->`else if`, parse `level` thanh so, `isPnl` chi nhan 1/yes/true, bo isPnl khoi template) v3.0.1 da co tuong duong: `frontend-rfa/01.libs/01.rfa/src/pages/06.setting/01.org-chart/03.ImportExcelDepartmentModal.tsx:107` (header khong co isPnl), :166-181 (chuoi else-if, level). Khac nho: v3.0.1 isPnl lay nguyen gia tri o (khong chuan hoa 1/yes/true) - theo Excel lay v3. Phan dms/am: ngoai pham vi. |
| 852c132631 | 88466 DOJI Office setting thay nen dong ho thoi gian | NGOAI-PHAM-VI | Chi sua AM (am-icons, DueDateRender, full-modal scss): AM. |
| 0935f95eeb | 86857 bo sung cot trong cac bao cao | NGOAI-PHAM-VI | Chi sua AM (04.report/01.assignments): AM. |
| 722a1644c4 | update (home option2 goi API dem + package.json) | NHIEU-COMMIT | Bi ghi de boi 5449cb39f0, eb4d1f47bc, 47a8a1376c (cung file ContentOption2.tsx); xet o 47a8a1376c. package.json: build/deploy, ngoai pham vi. |
| 5449cb39f0 | update home | NHIEU-COMMIT | Ghi de boi 47a8a1376c; xet o 47a8a1376c. |
| eb4d1f47bc | update home | NHIEU-COMMIT | Chi doi mau so dem thanh `#B11B1B`; ghi de boi 47a8a1376c; xet o 47a8a1376c. |
| da65485400 | 90731 logic update form TMS | NGOAI-PHAM-VI | Chi sua AM (04.GeneralTabDetail): AM. |
| 47a8a1376c | update Home (ban cuoi ContentOption2) | DA-PORT | Da port o working tree `D:/temp7/v4/frontend-admin/01.libs/04.home/src/pages/protected/03.HomeContentOption2/ContentOption2Grid.tsx` (axios.post tung `CAT[].URL`, header `fx-authorization`, gan `count` theo `FIELDCOUNT`, mau `#B11B1B`, badge 99+) + `ContentOption2.tsx` (chon bien the) + `commons/misc/const.ts` (co `HOME_OPTION2_GRID_ENABLED`, mac dinh tat). Luu y: Doji hien "(n)" chu do, ban port hien badge tron; khac kieu hien thi, chap nhan theo quyet dinh port truoc. |
| f38ccc2aca | 90728 checkbox cho/khong cho Chu tri doi nguoi phoi hop | NGOAI-PHAM-VI | Chi sua AM (assignment.ts, BriefAndTabs, GeneralTabForce...): AM. |
| a6410368ff | 90732 option tat nhan email thong bao (modal gioi han thoi gian) | XUNG-DOT | STT 40 (FE Core U04 NotificationLimitsModal; da chot, ghi chu v3): lay v3.0.1, KHONG port checkbox `disableSendEmail` va field `disableSendEmail` o `core/src/services/user/user.ts` (v3.0.1 `NotificationLimitsModal.tsx` chi co `enableOverDateLimits`). Dieu kien: Excel H de xuat co AppSetting `USER_DISABLE_SEND_EMAIL_ENABLED` nhung ghi chu "v3" = bo. |
| e0a33fd033 | 90849 cho nguoi tao/nguoi giao viec tao KHCV | NGOAI-PHAM-VI | Chi sua AM (const.ts, PlanTaskCard): AM. |
| 5cb6bdc999 | 90736 tinh nang recall phe duyet (ban dau) | XUNG-DOT | STT 57 (FE RFA-A U01, Chien luoc NEN, trang thai "check voi pm", mac dinh dung revoke v3.0.1). v3.0.1 co tuong duong: `frontend-rfa/01.libs/01.rfa/src/commons/services/workflow-actions/workflow-actions-service.ts:252-253` (`recallWorkflow` goi endpoint `revoke-workflow`), `01.rfa-detail/98.other-modals/RFARevokeModal.tsx:163,183`, nut o `01.rfa-detail/04.rfa-action-bar/ActionBar.tsx:647-669`; thong bao `HAS_REVOKE_TASK` (`frontend-core/src/components/notification/entity/notification-rfa.ts:38,97`) thay cho `HAS_RECALL_TASK`. Phan `02.UserDetail.tsx` them truong `jobLevel` (InputNumber): v3.0.1 da co `frontend-rfa/.../06.setting/05.users/03.UserDetail.tsx:413` (+ `frontend-admin/.../05.users/03.UserDetail.tsx:431,1166-1175`) = CO-SAN. package.json: ngoai pham vi. Cho PM chot STT 57. |
| dbc0a4c220 | 90103 dieu chinh bao cao hoan thanh | NGOAI-PHAM-VI | Chi sua AM (report-complete): AM. |
| ce19e9dcd6 | 90103 dieu chinh bao cao hoan thanh | NGOAI-PHAM-VI | Chi sua AM (ReportCompleteApproval4): AM. |
| 00a66dda77 | 90729 hoan thanh cong viec nhanh | NGOAI-PHAM-VI | Chi sua AM (FastCompleted): AM. |
| dedc45757c | 90731 logic update form TMS | NGOAI-PHAM-VI | Phan core chi them enum `EXTEND_DEADLINE_URGEN` (`01.core/.../prepare-settings.ts:433`), chi duoc dung o AM (`03.am/.../04.GeneralTabDetail.tsx:174-175`); v3.0.1 khong co va khong can vi AM ngoai pham vi. |
| b8cb802f5e | 90732 tat nhan email (lan 2: luu khung gio ca ngay khi tick) | XUNG-DOT | STT 40, v3: bo (cung quyet dinh voi a6410368ff). |
| c730e04311 | xoa comment | NGOAI-PHAM-VI | Chi doi comment JSDoc trong `01.core/.../notification-rfa.ts`, khong doi code. |
| b24abc6849 | 90728 checkbox Chu tri doi nguoi phoi hop (lan 2) | NGOAI-PHAM-VI | Chi sua AM: AM. |
| 441b3c3e16 | update giao dien pgv | NGOAI-PHAM-VI | Chi sua AM (GeneralTabDetail): AM. |
| 92f09b72cd | loi xuat excel bao cao | NGOAI-PHAM-VI | Chi sua AM: AM. |
| 12dd5db5b1 | 90729 hoan thanh cong viec nhanh | NGOAI-PHAM-VI | Chi sua AM (activity log, ModalEditRoles, FastCompleted): AM. |
| 818e868f10 | loi cot ngay bat dau khong co background | NGOAI-PHAM-VI | Chi sua AM (bao cao): AM. |
| d71f3b6e85 | them truong joblevel khi xuat excel | CO-SAN | Commit chi them `jobLevel` vao header mau/xuat cua `01.rfa/.../05.users/03.ImportExcelModal.tsx` (phan con lai la doi dau nhay). v3.0.1 da thay modal bang `07.ImportExcelUserModal.tsx` co cot jobLevel: `frontend-rfa/01.libs/01.rfa/src/pages/06.setting/05.users/07.ImportExcelUserModal.tsx:527-535` va `frontend-admin/01.libs/07.admin/src/pages/public/06.setting/05.users/07.ImportExcelUserModal.tsx:624-636`. KHONG-CHAC nho: chua kiem file mau excel tai ve (v3.0.1 lay mau tu AppSetting `USER_TEMPLATE_IMPORT_EXCEL_INFO`) co cot jobLevel hay khong - la du lieu, khong phai code. |
| 8d5eb21901 | update mobile doji | XUNG-DOT | Hon hop. (a) `01.core/.../TinyMCE.tsx`: STT 53 (FE Core U27, Chien luoc GOP, da chot, ghi chu v4): H yeu cau lay v3.0.1 roi khoi phuc dieu kien toolbar mobile cua Doji; v3.0.1 `frontend-core/src/components/TinyMCE.tsx:329` van la `tools.length > 0 && !isMobile`; xem muc CAN-PORT. (b) `tinymce.module.scss`: them `@media (max-width:768px) .tox .tox-toolbar--scrolling {flex-wrap:wrap; width:calc(100vw - 36px)}`; v3.0.1 `tinymce.module.scss` khong co: xem CAN-PORT. (c) `01.rfa/.../03.rfa-mobile-detail/00.RFAMobileDetail.tsx` + `03.ButtonAction.tsx`: them nut "Phe duyet lai" tren mobile (`showRecallButton`, goi `recallWorkflow`): thuoc STT 57, cho PM; v3.0.1 mobile KHONG co nut revoke (grep `revoke|recall` trong `03.rfa-mobile-detail` rong), Excel khong noi den mobile - hoi PM. (d) Phan `03.am`: ngoai pham vi. |
| cca9742e52 | them modal xac nhan phe duyet lai | XUNG-DOT | STT 57 (cho PM). Them `RFARecallModal.tsx` (nhap comment), co AppSetting `RFA_SHOW_RECALL_BUTTON` (`prepare-settings.ts`), `recallWorkflow(..., comment)`. v3.0.1 co `RFARevokeModal.tsx` + `workflow-actions-service.ts:252` (da co `comment`); `RFA_SHOW_RECALL_BUTTON` khong con trong v3.0.1. Chi khi PM can dieu kien nut cu thi them lai enum + nhanh `showRecallButton` sau co. |
| cb12e4ea55 | update (doi thu tu nut recall) | XUNG-DOT | Phan RFA (`ActionBar.tsx`, doi vi tri nut recall) thuoc STT 57. Phan `03.am` bao cao: ngoai pham vi. |
| 1c0702e96f | loi xuat excel sai truong phan tram | NGOAI-PHAM-VI | Chi sua AM (bao cao): AM. |
| a5e675606a | loi recall | XUNG-DOT | STT 57: sua dieu kien tinh `showRecallButton` o desktop ActionBar; thuoc luong recall, cho PM. |
| 1513dd1254 | loi recall | XUNG-DOT | STT 57: tuong tu a5e675606a cho `00.RFAMobileDetail.tsx` (mobile) + `03.ButtonAction.tsx` (`stepDeactive?`); mobile khong co revoke o v3.0.1 (xem 8d5eb21901). |
| 1bfb1df90f | Merged PR 18341: pick code v35 | NGOAI-PHAM-VI | Chi sua AM (plan Bryntum Gantt, ProgressCard...): AM. |

Dem: NGOAI-PHAM-VI 20, XUNG-DOT 9, NHIEU-COMMIT 3, DA-PORT 1, CO-SAN 1, CAN-PORT 0 (muc duoi la viec con lai cua commit XUNG-DOT).

## Danh sach CAN-PORT gom theo repo dich

Khong co commit nao thuan CAN-PORT. Hai hang muc con lai trong commit `8d5eb21901`, thuoc STT 53 (Excel noi ro "GOP" = lay v3.0.1 + khoi phuc dieu kien Doji):

| Repo dich | File | Viec |
|---|---|---|
| frontend-core | `src/components/TinyMCE.tsx` (dong 329) | Doi `toolbar: tools.length > 0 && !isMobile ? tools.join(' \| ') : false` thanh `toolbar: tools.length > 0 && (!isMobile \|\| (Array.isArray(toolbar) && toolbar?.length)) ? tools.join(' \| ') : false` (prop `toolbar?: string[] \| false` da co o dong 138). Khong can co AppSetting: chi hien khi caller truyen `toolbar` ro rang tren mobile. Ghi chu Excel STT 53 la "v4": neu PM hieu la bo thi bo qua; H lai ghi khoi phuc. |
| frontend-core | `src/components/tinymce.module.scss` | Them trong khoi `:global {}`: `@media (max-width: 768px) { .tox .tox-toolbar--scrolling { flex-wrap: wrap !important; width: calc(100vw - 36px); } }`. Khong can co. Chi co y nghia khi toolbar mobile duoc bat (muc tren). |

Cho PM (khong phai CAN-PORT): STT 57 (recall -> revoke, gom 5cb6bdc999, cca9742e52, cb12e4ea55, a5e675606a, 1513dd1254, mot phan 8d5eb21901) va khoang trong mobile: v3.0.1 khong co nut revoke tren mobile RFA.
