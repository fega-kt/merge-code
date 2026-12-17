// groups.app: gán "Toàn bộ" cho mọi nhóm chưa có "Phân hệ sử dụng"
//   1. Thêm danh mục reference-data `type = "Phân hệ sử dụng"`, title "Toàn bộ" (nếu chưa có)
//   2. groups chưa có `app` (thiếu / null / mảng rỗng) -> app = ["Toàn bộ"]
//
// Vì sao: v4 có trường "Phân hệ sử dụng" (Admin > Nhóm, bắt buộc, dropdown lấy từ reference-data), Doji cũ không có
// nên mọi nhóm đều trống `app` -> mở nhóm lên là ô đỏ, không lưu được. Afo cũng gán "Toàn bộ" cho 132/142 nhóm.
// Danh mục này nằm ở RFA > Cài đặt > Tham chiếu dữ liệu (/rfa/setting/ref-data), có thể thêm giá trị khác sau.
//
// Chạy:  mongosh "mongodb://<user>@<host>:27017/<db>?authSource=admin" --file migrate-group-app.mongosh.js
// Mặc định chỉ ĐẾM (dry-run). Muốn ghi thật: đặt APPLY = true.
// Chạy lại được: chỉ ghi nhóm còn thiếu `app`, không ghi đè nhóm đã được chọn phân hệ. Nhóm đã xóa (deleted) bỏ qua.
// Backup: collection groups_app_backup_<thời gian> (chỉ lưu _id + app cũ của các nhóm bị sửa).
const APPLY = false;

// Danh mục cần có. Muốn thêm giống Afo: 'Quản lý điều hành', 'Quản lý văn bản', 'Quản lý Quy trình phê duyệt', 'Cổng thông tin nội bộ'
const SEED_TITLES = ['Toàn bộ'];
const APP_VALUE = ['Toàn bộ'];

const ref = db.getCollection('reference-data');
const groups = db.getCollection('groups');

// 1. Danh mục
const missingTitles = SEED_TITLES.filter(
  (t) => !ref.findOne({ type: 'Phân hệ sử dụng', title: t, deleted: { $ne: true } }),
);
print(`reference-data "Phân hệ sử dụng": thiếu ${missingTitles.length}/${SEED_TITLES.length} -> ${missingTitles.join(', ') || '(đã đủ)'}`);

// 2. Nhóm
const filter = {
  deleted: { $ne: true },
  $or: [{ app: { $exists: false } }, { app: null }, { app: { $size: 0 } }],
};
const toFix = groups.find(filter, { app: 1 }).toArray();
print(`groups: ${toFix.length} nhóm chưa có app (tổng nhóm còn hoạt động: ${groups.countDocuments({ deleted: { $ne: true } })})`);

if (!APPLY) {
  print('DRY-RUN. Đặt APPLY = true để ghi thật.');
} else {
  if (missingTitles.length) {
    const now = new Date();
    ref.insertMany(
      missingTitles.map((t) => ({ type: 'Phân hệ sử dụng', title: t, additional: {}, created: now, modified: now })),
    );
    print(`ĐÃ THÊM reference-data: ${missingTitles.join(', ')}`);
  }
  if (!toFix.length) {
    print('Không có nhóm nào cần ghi.');
  } else {
    const bk = 'groups_app_backup_' + new Date().toISOString().replace(/[-:T.Z]/g, '').slice(0, 14);
    if (db.getCollectionNames().includes(bk)) throw new Error(bk + ' đã tồn tại. Chờ một phút rồi chạy lại.');
    db.getCollection(bk).insertMany(toFix.map((g) => ({ _id: g._id, app: g.app === undefined ? null : g.app })));
    const r = groups.updateMany(filter, { $set: { app: APP_VALUE } });
    print(`ĐÃ GHI groups: ${r.modifiedCount}/${toFix.length}`);
    print('Backup: ' + bk);
    print(
      'Rollback: db.getCollection("' + bk + '").find().forEach(function (b) { ' +
        'db.getCollection("groups").updateOne({ _id: b._id }, b.app === null ? { $unset: { app: "" } } : { $set: { app: b.app } }); })',
    );
  }
}
