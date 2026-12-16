// groups (STT 92): làm CHUNG 2 việc trong 1 lần chạy
//   1. description = displayName (nếu displayName khác name và nhóm chưa có description)
//   2. dựng unsignedName cho nhóm chưa có (tính SAU bước 1, nên đã gồm description mới)
// Làm TRƯỚC khi chạy BE v3.
//
// Chạy:  mongosh "mongodb://<user>@<host>:27017/<db>?authSource=admin" --file migrate-groups.mongosh.js
// Mặc định chỉ ĐẾM (dry-run). Muốn ghi thật: đặt APPLY = true.
// Chạy lại được: chỉ ghi nhóm còn thiếu, không ghi đè dữ liệu đã có.
const APPLY = false;

// Giống removeVietnameseTones của BE v3: bỏ $, bỏ dấu, lowercase, đ -> d
const removeTones = (s) =>
  (s || '')
    .replace(/\$/g, '')
    .normalize('NFD')
    .replace(/[̀-ͯ]/g, '')
    .toLowerCase()
    .replace(/đ/g, 'd');

const groups = db.groups
  .find({}, { name: 1, displayName: 1, SPGroupName: 1, description: 1, unsignedName: 1 })
  .toArray();

const ops = [];
const backup = [];
let nDesc = 0;
let nUnsigned = 0;

for (const g of groups) {
  const set = {};
  if (g.displayName && g.displayName !== g.name && !g.description) {
    set.description = g.displayName;
    nDesc++;
  }
  if (!g.unsignedName) {
    const name = g.name || '';
    const sp = g.SPGroupName || '';
    const desc = set.description ?? g.description ?? '';
    set.unsignedName = [name, sp, desc, removeTones(name), removeTones(sp), removeTones(desc)]
      .filter(Boolean)
      .map((d) => `${d}`.toLowerCase())
      .join(', ');
    nUnsigned++;
  }
  if (Object.keys(set).length) {
    ops.push({ updateOne: { filter: { _id: g._id }, update: { $set: set } } });
    backup.push({ _id: g._id, description: g.description ?? null, unsignedName: g.unsignedName ?? null, hadDescription: 'description' in g, hadUnsignedName: 'unsignedName' in g });
  }
}

print(`Tổng nhóm: ${groups.length}`);
print(`Sẽ copy displayName -> description: ${nDesc}`);
print(`Sẽ dựng unsignedName: ${nUnsigned}`);
print(`Tổng nhóm sẽ ghi: ${ops.length}`);
if (ops.length) print('Ví dụ:', JSON.stringify(ops[0].updateOne.update.$set));

if (!APPLY) {
  print('DRY-RUN. Đặt APPLY = true để ghi thật.');
} else if (!ops.length) {
  print('Không có gì để ghi.');
} else {
  // Không ghi đè backup cũ: chạy lần 2 sẽ làm mất dữ liệu gốc dùng để rollback
  if (db.getCollectionNames().includes('groups_migrate_backup')) {
    throw new Error('groups_migrate_backup đã tồn tại (đã chạy trước đó). Kiểm tra hoặc drop nó rồi mới chạy lại.');
  }
  db.groups_migrate_backup.insertMany(backup);
  const r = db.groups.bulkWrite(ops, { ordered: false });
  print('ĐÃ GHI: modified =', r.modifiedCount);
  print('Còn thiếu unsignedName:', db.groups.countDocuments({ $or: [{ unsignedName: { $exists: false } }, { unsignedName: null }, { unsignedName: '' }] }));
  print('Rollback: dùng đoạn lệnh ở cuối file này (đọc từ groups_migrate_backup).');
}

// Rollback (chạy riêng khi cần):
//   db.groups_migrate_backup.find().forEach((d) => {
//     const $set = {}, $unset = {};
//     d.hadDescription ? ($set.description = d.description) : ($unset.description = '');
//     d.hadUnsignedName ? ($set.unsignedName = d.unsignedName) : ($unset.unsignedName = '');
//     const u = {};
//     if (Object.keys($set).length) u.$set = $set;
//     if (Object.keys($unset).length) u.$unset = $unset;
//     db.groups.updateOne({ _id: d._id }, u);
//   });
