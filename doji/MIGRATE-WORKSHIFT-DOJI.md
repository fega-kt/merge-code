# Migrate `workshift` cho Doji lên v3.0.2

Checklist chung: [../CHECKLIST-CONFIG-DOJI-V3.0.1.md](../CHECKLIST-CONFIG-DOJI-V3.0.1.md) (mục 3, STT 17 và 95).

> Bước này đã nằm trong script chạy tự động [migrate/README.md](migrate/README.md); file này giữ lại để giải thích lý do và kết quả.

> **Khi nào không cần migrate:** nếu mọi ca đã có `department` và `department` bằng `pnl` (bước 1 ra 0, hoặc bước 4 cho số ca bằng tổng số ca) thì **không cần chạy gì thêm**. Chỉ migrate khi còn ca thiếu `department`. Chạy lại luôn an toàn, vì chỉ sửa ca chưa có `department`.

## 1. Vì sao cần migrate

Code v3.0.2 (`workshift.service.ts`) lọc ca làm việc theo `department`: `getEndDate` và `handleGetDateActualEndDate` tìm theo `department` của đơn vị `isPnl` đang hoạt động. Ca cũ của Doji chỉ có `pnl`, nên không tìm thấy ca và báo "Không có ca làm việc nào để tính duedate". `getRemindDate`, `getDuration` và nhánh cuối của `getDueDate` vẫn tra theo `pnl`, nên giữ nguyên `pnl` và thêm `department`, không xóa `pnl`.

Cách làm: gán `department` = `pnl` cho mọi ca có `pnl` mà chưa có `department`. Không đổi trường khác.

## 2. Script (mongosh)

Collection tên số ít: `workshift`.

```js
// 1. Đếm trước: ca có pnl mà chưa có department
db.workshift.countDocuments({
  pnl: { $type: "objectId" },
  $or: [{ department: { $exists: false } }, { department: null }]
})

// 2. Lưu danh sách id để rollback (copy kết quả ra file trước khi chạy bước 3)
db.workshift.find(
  { pnl: { $type: "objectId" }, $or: [{ department: { $exists: false } }, { department: null }] },
  { _id: 1 }
).toArray()

// 3. Migrate: department = pnl
db.workshift.updateMany(
  { pnl: { $type: "objectId" }, $or: [{ department: { $exists: false } }, { department: null }] },
  [{ $set: { department: "$pnl" } }]
)

// 4. Kiểm lại: kỳ vọng 0, và bằng tổng số ca
db.workshift.countDocuments({ department: { $exists: false } })
db.workshift.countDocuments({ $expr: { $eq: ["$department", "$pnl"] } })

// Rollback (thay <ids> bằng danh sách id đã lưu ở bước 2)
db.workshift.updateMany({ _id: { $in: [<ids>] } }, { $unset: { department: "" } })
```

## 3. Kết quả đã chạy trên SIT (16/12/2026)

| Mục | Giá trị |
|---|---|
| Tổng số ca | 1246 |
| Ca khớp điều kiện migrate | 1246 |
| Ca được sửa | 1246 |
| Sau migrate: ca thiếu `department` | 0 |
| Sau migrate: ca có `department` = `pnl` | 1246 |
| Danh sách id (rollback) | `scratchpad/workshift-migrated-ids.json`, máy chạy migrate |

Dữ liệu trước migrate: ca thuộc 2 đơn vị `isPnl`:

| Đơn vị | id | Số ca | Năm |
|---|---|---|---|
| Trụ sở chính | `6226faa86ddd87575baf99bc` | 1150 | 2024, 2025 |
| DOJI GROUP | `671b1f5c19c89288b518f165` | 96 | 2026 |

## 4. Việc còn lại sau migrate

- ✅ Chốt hai đơn vị `isPnl`: v3.0.2 `getEndDate` chọn đơn vị `isPnl` đầu tiên (hiện ra `DOJI GROUP`), nên ca 2024–2025 của `Trụ sở chính` không dùng được khi tính hạn. Quyết định có tắt `isPnl` của một đơn vị không. **Chỉ xảy ra trên SIT. Prod chỉ có 1 đơn vị `isPnl` nên bỏ qua.**
- [ ] Tạo ca làm việc **năm 2027** cho `DOJI GROUP`. Ca hiện chỉ phủ tới 31/12/2026; thiếu thì hai job mail (`overdue-mail`, `notificationNeedToHandleMail`) không gửi và `getEndDate` báo lỗi.

## 5. Khi chạy trên prod

- Chạy bước 1 trước và so với số ca thực tế; prod có thể khác SIT.
- Kiểm số đơn vị `isPnl` đang hoạt động (`db.departments.find({ isPnl: true, deleted: { $ne: true }, deactive: { $ne: true } })`) để biết v3.0.2 sẽ chọn đơn vị nào.
- Backup collection `workshift` (hoặc lưu danh sách id ở bước 2) trước khi chạy bước 3.
