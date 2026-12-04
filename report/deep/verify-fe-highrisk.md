# Kiểm chứng phản biện chéo — Rủi ro Cao, Bug v4 & Commit Doji 2025–2026 (Frontend)

Phạm vi đối chiếu: `D:\temp7\ngo-frontend` (Doji) vs `D:\temp7\v4\frontend-rfa`, `frontend-core`, `frontend-admin`; rà soát git log 2025-12-01..2026-12-04 trên `D:\temp7\ngo-frontend` và `D:\temp7\ngo-backend`.

---

## Phần 1 — Kiểm chứng các nhận định rủi ro Cao & Bug v4

### 1. `02.WorkflowDelegationDetail.tsx` (v4)
- **Kết luận: XÁC NHẬN (cả 2 bug đều có thật, thậm chí nghiêm trọng hơn nhận định ban đầu).**
- **Bug 1 — Chặn user thường không có quyền `CanDelegation`:**
  - `D:\temp7\v4\frontend-rfa\01.libs\01.rfa\src\pages\04.workflow-delegation\02.WorkflowDelegationDetail.tsx:383-425`: `Form.Item name="originalApprover"` chỉ render khi `currentUser.canAccessAny([PermissionType.CanDelegation])`.
  - `02.WorkflowDelegationDetail.tsx:234-245`: `saveResult()` gọi `const rawValue = await this.formRef.current?.getFieldsValue();` rồi kiểm tra `if (!rawValue.originalApprover || ...)` và `return` lỗi `'Vui lòng nhập các trường còn thiếu'`.
  - Vì AntD `getFieldsValue()` chỉ trả về field đang mounted, user không có `CanDelegation` có `rawValue.originalApprover === undefined` **khi tạo mới lẫn khi sửa** -> bị chặn 100%, không bao giờ chạy tới fallback gán `this.props.currentUser.dbUser.id` ở dòng `258-260`. (Bên Doji `ngo-frontend/.../WorkflowDelegationDetail.tsx:296-314` không có pre-check `rawValue`, chỉ gọi `validateFields()`).
- **Bug 2 — Nhánh `catch` quên `return`:**
  - `02.WorkflowDelegationDetail.tsx:280-314`: trong `catch (e)` của `addAndUpdateDelegation`, nhánh `else` (dòng `296-301`) hiện thông báo ERROR `'Tạo ủy quyền thất bại'` nhưng **không `return`**, rơi thẳng xuống dòng `303-314` gọi `reloadList()`, hiện thêm thông báo SUCCESS `'Đã tạo ủy quyền thành công'` và `this.closeModal()`. (Nhánh timeout dòng `283-295` cũng quên `return` nếu `this.props.reloadList` falsy).

### 2. `RFARevokeModal.tsx`, `99.WorkflowStage.tsx`, `03.rfa-mobile-detail`
- **`RFARevokeModal.tsx` (Bug #97649 — thiếu check `pingpongTasks`):** **XÁC NHẬN.**
  - Doji fix Bug #97649 ở commit `1da2aea581` (`ngo-frontend/.../rfa-action-bar/ActionBar.tsx:1225-1236`): chặn nút recall nếu bước sau có `supportTask` (chưa `deleted`) **hoặc** `taskPingPong` (`wfInfo.getPingPongTaskInfos()`).
  - V4 `frontend-rfa/.../01.rfa-detail/98.other-modals/RFARevokeModal.tsx:88-107` chỉ kiểm tra `workflow.supportTasks` (`spTasksNotComplete`, `checkSupportTaskInCurrentStep`), hoàn toàn **không kiểm tra `pingpongTasks`** (và không lọc `!item.deleted`).
- **`09.workflow-stage/99.WorkflowStage.tsx` (Bug #97311 — mất fix `RECALL_TASK`):** **XÁC NHẬN.**
  - Doji commit `892a446c50` (`ngo-frontend/.../09.workflow-stage/99.WorkflowStage.tsx:996-1001`) gán `actDescription = lastAction?.description` khi `task.status === TaskStatus.IN_PROGRESS && lastAction?.actionType === WorkflowActionType.RECALL_TASK`.
  - V4 `frontend-rfa/.../09.workflow-stage/99.WorkflowStage.tsx:1630-1638` không có nhánh `RECALL_TASK` (grep `RECALL_TASK` = 0 kết quả).
- **`03.rfa-mobile-detail` (mất Recall + DigitalSign):** **ĐIỀU CHỈNH (Xác nhận mất Recall + Embedded DigitalSign, nhưng vẫn còn DigitalSigningCard & Stamp/digSignature).**
  - **Recall — XÁC NHẬN MẤT:** Doji có `showRecallButton` + `recallWorkflow` tại `00.RFAMobileDetail.tsx:1523, 2942` và `03.ButtonAction.tsx:1252, 1953-1964`; v4 mất hoàn toàn (grep `recall`/`revoke` = 0).
  - **DigitalSign — ĐIỀU CHỈNH:** V4 vẫn còn `<DigitalSigningCard>` (`00.RFAMobileDetail.tsx:1611`) và nút `digitalSignature` cho `TaskType.digSignature` mở `stampModal` (`03.ButtonAction.tsx:1381-1391`). Phần **bị mất** ở v4 là nút `embeddedSign` (`TaskType.embeddedDigitalSignature`) và `<DigitalSignModal>` (có bên Doji tại `03.ButtonAction.tsx:57, 156, 1324-1337, 2060-2061`).

### 3. `01.RFAList.tsx`, `formatDecimalNumber`, `preview-support.ts`, `related-item`
- **`01.RFAList.tsx` (`colConfig.format` vs `colConfig.formatDate`, Task 113900):** **XÁC NHẬN + BỔ SUNG `01.SearchList.tsx`.**
  - Doji commit `8996e03b5c` đọc `colConfig.format` ở cả `01.RFAList.tsx:93, 465, 1245-1246` **và** `07.search/01.SearchList.tsx:56, 246, 635`.
  - V4 `01.RFAList.tsx:137, 716, 1769, 1775` đọc `colConfig?.formatDate` (khác tên key với DB setting Doji); v4 `07.search/01.SearchList.tsx` hoàn toàn không có cả `format` lẫn `formatDate`.
- **`formatDecimalNumber` (`fd7e415e17`):** **ĐIỀU CHỈNH.**
  - Xác nhận v4 chưa có `formatDecimalNumber` (grep = 0 ở `frontend-core` và `frontend-rfa`).
  - **Lưu ý quan trọng khi port:** commit `4bf9b1313e` (2026-09-26, "Doji - RFA - Ấn Enter bị mất số") đã **gỡ `formatDecimalNumber` khỏi `Number.tsx`** và chỉ giữ lại ở `Calculator.tsx`, `Footer.tsx`, `NativeFooter.tsx`, `format-utils.ts`. Khi port sang v4 phải port kèm cả `4bf9b1313e` + `e347ff29a3` (không port mù `fd7e415e17` vào `Number.tsx`).
- **`preview-support.ts` (Bug 117564 / 118214):** **ĐIỀU CHỈNH.**
  - Xác nhận v4 không có `preview-support.ts` (`e67a9d3fca`) và fix hiển thị lại thông báo (`d855d69025`).
  - Tuy nhiên v4 `frontend-core/src/components/attachment/modals/preview/Preview.tsx:51, 118-271` đã chuyển sang kiến trúc preview mới (PDF Range Transport, OnlyOffice, Video, fallback `<PreviewUnavailable />` trong modal) thay vì toast chặn trước khi mở modal -> cần test hành vi fallback của v4 thay vì port nguyên xi `preview-support.ts`.
- **`related-item` (`autoCreate` khóa xóa):** **XÁC NHẬN.**
  - Doji `ngo-frontend/01.libs/01.core/src/components/related-item/Group.tsx:48`: `canRemoveItem={!item?.autoCreate && canRemoveItem}`.
  - V4 `frontend-core/src/components/related-item/Group.tsx:64`: truyền thẳng `canRemoveItem={canRemoveItem}`, không kiểm tra `item?.autoCreate`.

### 4. `01.RequestTypeDetail.tsx:610`, `07.document-template`, `16.app-settings`, `CarList.tsx`
- **`01.RequestTypeDetail.tsx:610` (đảo điều kiện `presentationCode`):** **XÁC NHẬN.**
  - `frontend-rfa/.../12.request-type/06.RequestTypeDetail/01.RequestTypeDetail.tsx`: dòng `586-588` (update) và `594-596` (add) đều viết `if (!postedData.presentationCode) { postedData.allowChangePresentationCode = false; }`, nhưng dòng `610-612` (gọi `update` ngay sau `add` để lưu icon) lại viết ngược `if (newFormData?.presentationCode) { newFormData.allowChangePresentationCode = false; }` (thiếu `!`) -> mọi request type mới có `presentationCode` đều bị ép `allowChangePresentationCode = false`.
- **`07.document-template` (bỏ `PublishingStatus` + xóa cứng):** **ĐIỀU CHỈNH (xác nhận logic chính, chỉnh chi tiết file Detail).**
  - List v4 `00.DocumentTemplateList.tsx:113, 277, 329, 384`: bỏ hoàn toàn lọc/chuyển trạng thái `PublishingStatus` (DRAFT/PUBLISHED/ARCHIVED của Doji `01.DocumentTemplateList.tsx:290-404`), chuyển sang `deleted` (active/deactive) và **xóa vĩnh viễn** qua `proposalDocumentTemplateService.deleteDocumentTemplate(...)` (dòng `363-384`).
  - Lưu ý nhỏ: `02.DocumentTemplateDetail.tsx:97, 159` ở v4 vẫn còn sót gán `status: PublishingStatus.DRAFT` khi tạo mới, nhưng UI đã render theo `deleted` (dòng `309, 353`).
- **`16.app-settings` (`finally` gọi `closeModal()`):** **XÁC NHẬN.**
  - `frontend-rfa/.../16.app-settings/02.AppSettingsDetail.tsx:160-169, 194-206`: dù bị trùng key (`return` sớm ở dòng `168`) hay lỗi API (`catch` ở dòng `194`), khối `finally` (dòng `199-206`) luôn gọi `this.closeModal()` và `this.resolve!(...)` -> đóng modal và mất toàn bộ dữ liệu user đang nhập.
- **`CarList.tsx` (`record.driver.fullName`):** **XÁC NHẬN (với lưu ý 2 trường hợp data cũ).**
  - Doji `CarList.tsx:229, 247`: `record.driver` là `string` (`{record.driver ?? ""}`), `record.account` mới là `UserEntity` (`record.account?.fullName ?? ""`).
  - V4 `CarList.tsx:256`: viết `{record.driver.fullName ?? ''}` **không có optional chaining `?.`**. Nếu data cũ `driver` là `null`/`undefined` -> **crash trang** (`TypeError`); nếu `driver` là `string` chưa migrate -> không crash nhưng trả `undefined` -> mất hiển thị tên tài xế.

### 5. `main/App.tsx` (`ENABLE_AUTO_LOGOUT`) và `ServiceBase` (3 header CORS)
- **`main/App.tsx` (`ENABLE_AUTO_LOGOUT`):** **XÁC NHẬN (và phát hiện lệch giữa `frontend-rfa` vs `frontend-admin`).**
  - Doji `ngo-frontend/02.apps/01.main/src/app/App.tsx:93` có `ENABLE_AUTO_LOGOUT`.
  - V4 `frontend-rfa/02.apps/01.main/src/app/App.tsx` **đã bỏ** (0 kết quả), trong khi `frontend-admin/02.apps/01.main/src/app/App.tsx:57` **vẫn giữ** -> lệch hành vi bảo mật giữa 2 micro-app.
- **`ServiceBase` (thêm 3 header CORS):** **ĐIỀU CHỈNH (chỉ thêm mới 2 header, không phải 3).**
  - Doji `ngo-frontend/01.libs/01.core/src/services/servicebase.ts:192-195` **đã có sẵn** header `fx-request-id` (giá trị `new Date().getTime()`).
  - V4 `frontend-core/src/services/servicebase.ts:294-306` đổi `fx-request-id` sang `uuidv4()` và **thêm mới 2 header CORS**: `x-session-id` (dòng `295, 303`) và `fx-authorization-type` (dòng `306`). Gateway/CORS backend phải allow thêm ít nhất 2 header mới này (và giữ `fx-request-id`).

---

## Phần 2 — Rà soát toàn bộ commit Doji 2025-12-01..2026-12-04 (RFA & Core)

### 2.1. `ngo-frontend` (`01.libs/01.rfa`, `01.libs/01.core`, `02.apps/01.main`) — 20 commit

| Nhóm / Ticket | Commit (ngày) | Trạng thái trên v4 | Hành động |
|---|---|---|---|
| **Task 118030** — Gộp API xử lý quy trình RFA về 1 API | `92173887cd` (2026-11-18) | **V4 ĐÃ CÓ** (`frontend-rfa/.../workflow-actions-service.ts:6,54-184` có `ISendMailByTemplate`, `rfaRelatedItemsId`) | Kiểm tra đối chiếu chi tiết payload/BE `c4ed6fc208`, không cần port lại từ đầu |
| **Bug 117452** — Tắt hiển thị SLA nhưng vẫn bắt nhập khi thêm bước | `775f9d690d` (2026-11-09) | **V4 ĐÃ CÓ** (`02.WorkflowStageConfig.tsx:66-81` đã check `showSLA`) | Không cần port |
| **Task 113900** — Format trường thời gian màn Mua sắm (`colConfig.format`) | `8996e03b5c` (2026-08-20) | **CHƯA ĐỒNG BỘ** (v4 dùng `formatDate` ở `RFAList`, thiếu hẳn ở `SearchList`) | **CẦN PORT / MAP KEY** (`format` \|\| `formatDate`) |
| **Chuỗi số tiền / thập phân / Enter** (Task 112114, 113901, 114849, 115244) | `680f3c1196` (07-04), `61222d4c7b` / `e9ea0df173` / `bd41f1ad1b` (07-08..15), `2fe8d0ecaa` (07-24), `a67fc95851` (08-18), `fd7e415e17` (09-21), `4bf9b1313e` / `e347ff29a3` (09-26) | V4 có `precision` cơ bản (`Number.tsx:109`, `Footer.tsx:34`), **CHƯA CÓ** `formatDecimalNumber` (`Calculator`/`Footer`/`NativeFooter`), fix `a67fc95851`, `2fe8d0ecaa`, `4bf9b1313e` (Enter mất số) | **CẦN KIỂM TRA & PORT CẢ CHUỖI** (lưu ý `4bf9b1313e` đã bỏ `formatDecimalNumber` ở `Number.tsx`) |
| **Bug 117564 + 118214** — Preview file không hỗ trợ | `e67a9d3fca` (11-10), `284c3ebca1` / `2051794b39` (11-11), `d855d69025` (11-18) | V4 dùng `Preview.tsx` + `<PreviewUnavailable />` (khác kiến trúc) | Test UX file không hỗ trợ trên v4; không port mù `preview-support.ts` |
| **Config SIT Doji** | `980199077e` (2026-08-05) | Chỉ sửa domain SIT | Bỏ qua (env config) |
| **TMS/PGV chạm nhẹ `01.core`** | `5dc30f40be` (`PageContainer.tsx`), `38db22f1d0` & `e2cb2d671e` (`notification-am.ts`, `notification-icon.tsx`) | Thuộc module AM/TMS (`03.am`), không ảnh hưởng RFA | Ngoài scope RFA (chỉ lưu ý nếu migrate AM) |

### 2.2. `ngo-backend` (RFA & Core) — Các commit chạm `libs/rfa`, `libs/00.core`, `libs/00.core-service`
- **Lưu ý đường dẫn:** thư mục thật trong `ngo-backend` là `libs/00.core-service` (không phải `libs/core-service`), nên lệnh filter cũ bỏ sót `0c69b364c`.
- Danh sách đầy đủ commit BE 2025-12-01..2026-12-04 chạm RFA/Core:
  1. `098050283b` + `c4ed6fc208` (2026-11-18) — **Task 118030**: Đưa các API xử lý quy trình RFA về 1 API (`libs/rfa` — 18 file; cần đối chiếu nhanh với `v4/backend-rfa`).
  2. `fb7dfe5c33` (2025-12-15) — **Bug 104127**: Room web — lỗi nút Thêm mới phân quyền phòng họp (`libs/00.core/src/controllers/user/user.controller.ts`, `libs/00.core-service/src/services/user/user.service.ts`).
  3. `0c69b364c` (2025-12-10) — `refactor` (`libs/00.core-service/src/services/principal/principal.dal.ts`).
  4. Các commit 2026 còn lại (như `117565` FE `5e61762143`, `117563` BE `f6ec0be46`, `118171`, `118190`, `118623`, `118984`, `119098`, `119099`...) đều nằm trong module **AM/TMS/PGV** (`libs/am` / `01.libs/03.am`), không chạm RFA/Core.
