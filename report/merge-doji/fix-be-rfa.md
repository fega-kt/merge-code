# Fix MAJOR be-rfa: mail chia se trong action quy trinh

- Them AppSetting `RFA_WORKFLOW_ACTION_NOTIFY_REFERRERS_ENABLED` (libs/rfa/src/consts/index.ts, canh cờ INHERIT_RELATED_ITEMS), mac dinh TAT.
- request.service.ts: them `updateReferrersOnWorkflowAction(data)`; doc co bang `appSettingService.getValueByKeyAsBoolean` (cung cach co kia), chi doc khi payload co updateReferrers. Tat -> `updateReferrers(requestId,newReferrers,action,sendTo,note,sendCc)` nhu v3.0.1 goc; bat -> `updateReferrersAndNotify(data)`.
- 5 service (approve, reject, return, keep-decision, request-to-change) goi helper + `.catch(log)` (keep-decision khong inject AppSettingService nen dat helper o RequestService).
- Controller `/update-referrers` giu nguyen (van gui mail).
- `npx tsc --noEmit -p apps/api/tsconfig.app.json`: 0 loi.
- Can seed AppSetting khi muon bat cho Doji.
