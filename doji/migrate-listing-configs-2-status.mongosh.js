// listing-configs (bước 2): bổ sung trường còn thiếu trong selectFields để các cột lên dữ liệu
//
// Vì sao:
//  - cột Trạng thái đọc request.status + request.customStatus (danh sách TODO) hoặc status + customStatus
//    (danh sách theo phiếu);
//  - cột Thời hạn của /rfa/rfas/todo đọc dueDate của task.
//  selectFields chưa có các trường này -> ô trống.
//  - cột Thời hạn của /rfa/rfas/todo cần focusable: true thì mới hiện màu đỏ/cam khi trễ/sắp đến hạn;
//  - cột "Lựa chọn của bạn" (outcome) của /rfa/rfas/active cần focusable: true thì icon và chữ mới nằm cùng hàng.
// Chạy sau migrate-listing-configs.mongosh.js. Chỉ THÊM trường / bật focusable, không xóa gì, chạy lại được
// (config nào đã đủ thì in "đã đủ"). Mỗi lần ghi tạo một backup mới có hậu tố thời gian.
//
// Chạy:  mongosh "mongodb://<user>@<host>:27017/<db>?authSource=admin" --file migrate-listing-configs-2-status.mongosh.js
// Mặc định chỉ ĐẾM (dry-run). Muốn ghi thật: đặt APPLY = true.
const APPLY = false;

const ADD = {
  // TODO: cột requestStatus / status đọc record.request.status, record.request.customStatus; cột dueDate đọc dueDate
  '/rfa/rfas/todo': ['request.status', 'request.customStatus', 'dueDate'],
  // upcoming lấy từ bảng requests nên không có tiền tố "request." (status đã nằm trong bộ trường mặc định)
  '/rfa/rfas/upcoming': ['customStatus'],
  '/rfa/rfas/active': ['request.status', 'request.customStatus'],
  // Cột Ngày phê duyệt + 4 cột tiền (additional.* nằm ngay trên bản ghi request, không phải e-forms)
  '/rfa/rfas/all': [
    'request.status', 'request.customStatus', 'request.approvalDate',
    'request.additional.value', 'request.additional.Advances', 'request.additional.Payment', 'request.additional.Refund',
  ],
  // Mua sắm: các cột additional.* theo phiếu (bản ghi phẳng, không có tiền tố request.)
  '/rfa/rfas/kt': ['counter'], // cột ID đọc counter, config cũ chưa khai báo
  '/rfa/rfas/muasam': [
    'counter',
    'additional.desiredDate', 'additional.value', 'additional.dinhmuc', 'additional.hanmuc', 'additional.danhmuc',
  ],
  // Theo phiếu: status nằm trong bộ trường mặc định, chỉ thiếu customStatus
  '/rfa/my/all': ['status', 'customStatus'],
  '/rfa/my/shared-with': ['status', 'customStatus'],
  '/rfa/search': ['status', 'customStatus'],
};

// Cột cần bật focusable: true.
// Lý do: FocusableLink bị disabled (focusable: false) chỉ trả về <span> thuần và BỎ className
// (frontend-core/.../FocusableLink.tsx) -> mất màu đỏ/cam của Thời hạn. Bật focusable thì màu hiện lên,
// đổi lại ô này bấm được để mở phiếu (như cột Tiêu đề).
const FOCUSABLE = {
  '/rfa/rfas/todo': ['dueDate'], // màu đỏ/cam của Thời hạn
  '/rfa/rfas/active': ['outcome'], // cột "Lựa chọn của bạn": mất flex nên icon và chữ xếp dọc
};

// Sửa config đã lỡ ghi sai tên trường (copy mẫu của todo, có tiền tố "request."). Chỉ kích hoạt khi selectFields hiện có
// chứa trường bắt đầu bằng "request." -> thay đúng giá trị. Làm Loại yêu cầu / Đơn vị trình của /rfa/rfas/upcoming trống.
const FIX = {
  '/rfa/rfas/upcoming': { selectFields: ['created', 'customStatus'], populateFields: ['requestType', 'requestedDepartment'] },
};

const col = db.getCollection('listing-configs');
const ops = [];
const backup = [];

const paths = Array.from(new Set([...Object.keys(ADD), ...Object.keys(FOCUSABLE), ...Object.keys(FIX)]));
for (const pathName of paths) {
  const d = col.findOne({ pathName, deleted: { $ne: true } });
  if (!d) { print(`${pathName}: KHÔNG tìm thấy config`); continue; }

  const update = {};
  const notes = [];
  const options = {};

  const fix = FIX[pathName];
  const needFix = !!fix && (d.selectFields || []).some((f) => typeof f === 'string' && f.startsWith('request.'));
  if (needFix) {
    update.$set = { selectFields: fix.selectFields, populateFields: fix.populateFields };
    notes.push(`sửa selectFields -> ${fix.selectFields.join(', ')} | populateFields -> ${fix.populateFields.join(', ')}`);
  }

  const fields = needFix ? [] : ADD[pathName] || [];
  if (fields.length) {
    if (!d.selectFields || !d.selectFields.length) {
      print(`${pathName}: chưa có selectFields (chạy migrate-listing-configs trước), bỏ qua phần selectFields`);
    } else {
      const missing = fields.filter((f) => !d.selectFields.includes(f));
      if (missing.length) {
        update.$addToSet = { selectFields: { $each: missing } };
        notes.push(`thêm selectFields: ${missing.join(', ')}`);
      }
    }
  }

  const focus = (FOCUSABLE[pathName] || []).filter((idx) =>
    (d.columnConfigs || []).some((c) => c.dataIndex === idx && c.focusable !== true));
  if (focus.length) {
    update.$set = { ...(update.$set || {}), 'columnConfigs.$[c].focusable': true };
    options.arrayFilters = [{ 'c.dataIndex': { $in: focus } }];
    notes.push(`bật focusable: ${focus.join(', ')}`);
  }

  if (!notes.length) { print(`${pathName}: đã đủ`); continue; }
  print(`${pathName}: ${notes.join(' | ')}`);
  ops.push({ updateOne: { filter: { _id: d._id }, update, ...options } });
  backup.push(d);
}

print(`\nSẽ ghi: ${ops.length} config`);

if (!APPLY) {
  print('DRY-RUN. Đặt APPLY = true để ghi thật.');
} else if (!ops.length) {
  print('Không có gì để ghi.');
} else {
  // Backup mới mỗi lần chạy (không ghi đè backup của lần trước)
  const bk = 'listing-configs_backup_v302_2_' + new Date().toISOString().replace(/[-:T.Z]/g, '').slice(0, 14);
  if (db.getCollectionNames().includes(bk)) {
    throw new Error(bk + ' đã tồn tại. Chờ một phút rồi chạy lại.');
  }
  db.getCollection(bk).insertMany(backup);
  const r = col.bulkWrite(ops, { ordered: false });
  print('ĐÃ GHI:', JSON.stringify(r));
  print('Backup: ' + bk);
  print('Rollback: db.getCollection("' + bk + '").find().forEach(function (d) { db.getCollection("listing-configs").replaceOne({ _id: d._id }, d); })');
}
