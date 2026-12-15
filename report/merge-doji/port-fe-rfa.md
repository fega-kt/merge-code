# Port FE RFA (giai doan 2) - repo D:/temp7/v4/frontend-rfa (merge/doji), chua commit

1. RFANewComment.tsx: them `setLoading={setLoading}` cho 2 `<Comment` (Doji a6aa15016a). Khong co.
2. 01.RFAList.tsx (~716) va 07.search/01.SearchList.tsx (~337): `formatDate: colConfig?.formatDate ?? colConfig?.format` (Doji 8996e03b5c). Khong co. `format?` da co trong PrimitiveColumnConfig.
3. STT 87 request-service.ts getInfoStepWithSign: chen khoi EXPORT_EFORM_MERGE_FIELD_CONFIG sau `const itemStep`, truoc `taskLasts.forEach`.
   - Doc setting: `preparedDataSt?.getSettingAsObject<ExportEformMergeFieldConfig[]>('EXPORT_EFORM_MERGE_FIELD_CONFIG')`; chep interface ExportEformMergeFieldConfig; import `first` tu lodash.
   - Dung `signList[index]` co san (khong goi getBase64Signature voi pnp).
   - Nhanh EXPORT_E_FORM_FOLLOW_UUID tra ve som truoc `itemStep` -> khi co ca hai thi cau hinh merge field bi bo qua (dung theo Excel cot H, chua doi).
   - Khong setting / khong co templateId khop -> chay tiep nhanh v3.0.1 cu, hanh vi khong doi.
Khong dung: break/send (STT 67, 84), ky so, recall, requestTaskAttachments. Khong build (khong co node_modules); ClientLogo.tsx va SearchList.tsx giu nguyen phan cu.
Cau hoi mo (Excel cot I): Doji co dat AppSetting EXPORT_EFORM_MERGE_FIELD_CONFIG tren production khong.
