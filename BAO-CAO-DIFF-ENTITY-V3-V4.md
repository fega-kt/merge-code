# Báo cáo diff entity v3 vs v4 — backend

> Phạm vi: các class, interface, enum nằm trong thư mục `entities` hoặc file `*.entity.ts`. **v3:** `ngo-backend/libs/rfa` và `libs/00.core-service`. **v4:** `backend-core-entity` (00.core, 01.ecm, 02.rfa), `backend-rfa/libs/rfa`, `backend-core-lib`, `backend-core`.
> Cách làm: tree-sitter đọc từng class/interface/enum, ghép theo **tên**, so tên trường, kiểu, dấu `?` (tùy chọn), decorator, giá trị enum. Chưa có người duyệt.

## 1. Tổng quan

- Entity/kiểu của v3 trong phạm vi: 163. Giống hệt ở v4: 126. Có khác biệt: 36. Chỉ có ở v3: 1.
- Tổng số thay đổi trường: **thêm 130**, **bớt 9**, **đổi kiểu 7**, đổi tùy chọn 1, đổi decorator 8.
- Kiểu chỉ có ở v4 (mới): backend-core-entity/00.core: 63, backend-core-entity/01.ecm: 54, backend-core-entity/02.rfa: 320, backend-rfa/rfa: 14.

> Thứ cần xem trước cho **migrate dữ liệu**: trường bớt, đổi kiểu, giá trị enum bớt. Trường thêm ở v4 thường chỉ cần giá trị mặc định hoặc seed.

## 2. Trường bớt hoặc đổi kiểu (ưu tiên cao)

### `UserEntity` (class)
- v3: `00.core-service/src/entities/user/user.entity.ts` → v4: `00.core/src/entities/user/user.entity.ts`
- **Bớt ở v4:** `disableSendEmail`, `syncStatus`
- Thêm ở v4: `azureObjectId`, `branch`, `employeeId`, `exceptation`, `identification`, `isTwoFactorEnabled`, `mainPernr`, `positionCode`, `qrExpiryDate`, `seniorityDate`, `tin`, `twoFactorSecret`

### `RequestTypeEntity` (class)
- v3: `rfa/src/entities/request-type/request-type.entity.ts` → v4: `02.rfa/src/entities/request-type/request-type.entity.ts`
- **Đổi kiểu** `exportTemplates`: `:AttachmentEntity[]` → `:RFAAttachmentEntity[]`
- **Đổi kiểu** `icon`: `:AttachmentEntity[]` → `:RFAAttachmentEntity[]`
- Thêm ở v4: `autoApproveRequestToCancel`, `disableWith`, `disableWithDepartments`, `folderSyncDTR`, `groupAdmin`, `userGroupNeedShareWithRequester`, `userGroupRequester`

### `RequestEntity` (class)
- v3: `rfa/src/entities/request/request.entity.ts` → v4: `02.rfa/src/entities/request/request.entity.ts`
- **Bớt ở v4:** `idsRelatedItems`
- **Đổi kiểu** `pdfFiles`: `:AttachmentEntity[]` → `:RFAAttachmentEntity[]`
- Thêm ở v4: `currentHandler`, `documentBorrowStatus`, `processedBy`, `urlDTR`, `usersViewed`

### `HandOverEntity` (class)
- v3: `rfa/src/entities/hand-over/hand-over.entity.ts` → v4: `02.rfa/src/entities/hand-over/hand-over.entity.ts`
- **Bớt ở v4:** `title`, `to`
- **Đổi kiểu** `from`: `:PrincipalEntity` → `:UserEntity`
- Thêm ở v4: `history`

### `CarEntity` (class)
- v3: `rfa/src/entities/car/car.entity.ts` → v4: `02.rfa/src/entities/car/car.entity.ts`
- **Bớt ở v4:** `email`, `tel`
- **Đổi kiểu** `driver`: `:string` → `:DriverEntity`

### `NotifAction` (enum)
- v3: `rfa/src/entities/notification/notification.entity.ts` → v4: `rfa/src/entities/notification/notification.entity.ts`
- **Bớt ở v4:** `HAS_RECALL_TASK`
- Thêm ở v4: `EXPORT_DATA_EXCEL_FILE`, `HAS_REVOKE_TASK`, `NO_ACTION`, `REMOVE_SHARE`, `SUBMIT_NEXT_APPROVERS`

### `AppSettingEntity` (class)
- v3: `00.core-service/src/entities/app-setting/app-setting.entity.ts` → v4: `00.core/src/entities/app-setting/app-setting.entity.ts`
- **Đổi kiểu** `value`: `:string` → `:any`
- Thêm ở v4: `dataType`

### `ActivityLogEntity` (class)
- v3: `00.core-service/src/entities/activity-log/activity-log.entity.ts` → v4: `00.core/src/entities/activity-log/activity-log.entity.ts`
- **Đổi kiểu** `type`: `:'system'|'user'` → `:'system'|'user'|'ecm'`

### `RelatedItemEntity` (class)
- v3: `00.core-service/src/entities/related-item/related-item.entity.ts` → v4: `00.core/src/entities/related-item/related-item.entity.ts`
- **Bớt ở v4:** `autoCreate`

## 3. Chỉ thêm trường ở v4

- `ListingConfigEntity` (class): thêm `app`, `classify`, `dataScopeSettings`, `exportExcelType`, `isVisibleToAllUsers`, `notShowSidebar`, `note`, `parentCategory`, `populateFields`, `quickFilterConfigs`, `requestType`, `rights` …(+2)
- `DigiSignAccountEntity` (class): thêm `active`, `autoCreated`, `cert`, `department`, `description`, `digitalCertificates`, `fileName`, `fullInfoSignatureSize`, `fullInfoSignatureUrl`, `identification`, `signatureSize`, `signatureUrl` …(+1)
- `NotificationEntity` (class): thêm `ExpiryDate`, `IdItemSp`, `PublishDate`, `iconUrl`, `idItem`, `notifAction`, `oneSignalId`, `type`
- `RelatedItemSettingType` (enum): thêm `ECM`, `ECM_BOR`, `ECM_CHILD`, `ECM_TL`, `PM`, `PM_PLAN`, `PM_PLAN_TASK`
- `DepartmentEntity` (class): thêm `codeHrm`, `deactive`, `departmentIdHrm`, `documentManagementPrincipal`, `managers`, `viceHeadOfDepartment`
- `I18nEntity` (class): thêm `composition`, `division`, `enMobile`, `reference`, `viMobile`
- `NotifyApp` (enum): thêm `CONTRACT`, `ECM`, `INTRANET`, `PM`, `STORE`
- `GroupEntity` (class): thêm `app`, `description`, `exceptation`, `unsignedName`
- `I18N_NS` (enum): thêm `NOTIFICATION_CONTRACT`, `NOTIFICATION_INTRANET`, `NOTIFICATION_PM`, `NOTIFICATION_STORE`
- `ColumnConfig` (interface): thêm `allowEditWithSteps`, `allowShowWithSteps`, `dataIndexExcel`
- `I18nDataExcel` (interface): thêm `composition`, `division`, `reference`
- `RelatedItemSettingEntity` (class): thêm `configColumns`, `keyTranslate`, `permissionDownloadApiUrl`
- `WorkflowEmailEntity` (class): thêm `message`, `notificationType`, `title`
- `AttachmentEntity` (interface): thêm `exportConfigs`, `pos`
- `DepartmentInfo` (interface): thêm `branch`, `employeeId`
- `DigiSignQueueEntity` (class): thêm `countSign`, `type`
- `IUser` (interface): thêm `isTwoFactorEnabled`, `twoFactorSecret`
- `Signature` (interface): thêm `department`, `type`
- `WorkShiftEntity` (class): thêm `department`, `principals`
- `WorkflowActionType` (enum): thêm `COPY_STEP`, `REVOKE_TASK`
- `CurrentUser` (interface): thêm `idsCurrentAndParentDepartment`
- `EformSettingEntity` (class): thêm `mappingRules`
- `I18nFilterValue` (interface): thêm `reference`
- `ListingType` (enum): thêm `TODO_REQUEST`
- `ReferenceDataEntity` (class): thêm `permission`
- `RequestCategoryEntity` (class): thêm `groupAdmin`
- `WorkflowTaskEntity` (class): thêm `jobAction`

## 4. Kiểu chỉ có ở v3 (không còn ở v4)

- `ATMItem` (interface, 17 trường) — `00.core-service/src/entities/index.ts`

## 5. Hạn chế
- Ghép theo **tên** class/interface/enum. Cùng tên nhưng khác ý nghĩa ở hai nơi sẽ bị so nhầm. v4 có nhiều tên được định nghĩa ở nhiều thư viện (ví dụ `AttachmentEntity` ở `01.ecm` và `backend-rfa`); tôi chọn bản giống v3 nhất.
- Chỉ so các lib của v3 có đối ứng ở v4 (`rfa`, `00.core-service`). Các lib `am`, `dms`, `tvtl`, `tvtl-tt`, `intranet`, `dataroom` của v3 chưa so, vì cùng tên (ví dụ `AttachmentEntity`) được định nghĩa riêng ở nhiều lib nên dễ so nhầm.
- Chỉ so cấu trúc khai báo (tên, kiểu, tùy chọn, decorator). Không so ràng buộc ở DB, index, tên collection, hay logic seed. Cần đối chiếu thêm với schema thật khi lập kế hoạch migrate.
- Kiểu (type) so bằng chuỗi sau khi bỏ khoảng trắng nên có thể báo khác khi chỉ đổi cách viết.
- Chưa chạy migrate hay kiểm dữ liệu thật.
