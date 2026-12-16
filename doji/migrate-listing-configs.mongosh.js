// listing-configs: chỉnh config danh sách của Doji cho khớp code v3.0.2
//
// Vì sao cần:
//  1. v3.0.2 getMyRequests chỉ trả về bộ trường cố định + các trường khai báo trong `selectFields`.
//     Config Doji không có selectFields -> các cột code/title/created... trống (request.dal.ts).
//  2. FE v3.0.2 (RFAList / RFATodoList) chỉ vẽ cột theo dataIndex: counter, code, title, requestType,
//     requestedDepartment, requester, ... Config Doji dùng tên cũ id/unit/requestTypeId/requesterId
//     nên các cột đó bị bỏ qua.
//
// Chạy:  mongosh "mongodb://<user>@<host>:27017/<db>?authSource=admin" --file migrate-listing-configs.mongosh.js
// Mặc định chỉ ĐẾM (dry-run). Muốn ghi thật: đặt APPLY = true.
// Chạy lại được: không ghi đè selectFields đã có, không đổi lại tên cột đã đúng.
// Backup: collection `listing-configs_backup_v302` (dừng nếu đã tồn tại, tránh mất bản gốc).
const APPLY = false;

// Đổi tên dataIndex cũ -> mới (áp cho mọi config)
const RENAME = { id: 'counter', unit: 'requestedDepartment', requestTypeId: 'requestType', requesterId: 'requester' };

// Trường + populate cho danh sách theo phiếu (MY_REQUEST / SEARCH, đi qua getMyRequests)
const COMMON = ['counter', 'code', 'title', 'created'];
const TYPE = ['requestType._id', 'requestType.title'];
const DATES = ['submissionForApprovalDate', 'approvalDate'];
const ADDITIONAL = ['additional.value', 'additional.Advances', 'additional.Payment', 'additional.Refund'];

// Danh sách TODO (đi qua workflow-task), mẫu lấy từ /rfa/rfas/todo đang chạy
const TODO_SELECT = [
  'round', 'created', 'request.counter', 'request.title', 'request.code', 'request.requestedDepartment',
  'request.requester', 'request.submissionForApprovalDate', 'request.requestType._id', 'request.requestType.title',
];
const TODO_POPULATE = ['request.requester', 'request.requestedDepartment', 'request.requestType'];

const SPEC = {
  '/rfa/my/draft': {
    selectFields: [...COMMON, 'createdBy', ...TYPE, 'requestedDepartment'],
    populateFields: ['requestType', 'requestedDepartment', 'createdBy'],
  },
  '/rfa/my/approving': {
    selectFields: [...COMMON, 'submissionForApprovalDate', ...TYPE, 'requestedDepartment', 'currentStep'],
    populateFields: ['requestType', 'requestedDepartment'],
  },
  '/rfa/my/approved': {
    selectFields: [...COMMON, ...DATES, ...TYPE, 'requestedDepartment', 'currentStep'],
    populateFields: ['requestType', 'requestedDepartment'],
  },
  '/rfa/my/all': {
    selectFields: [...COMMON, ...DATES, ...TYPE, 'requestedDepartment', 'currentStep', ...ADDITIONAL],
    populateFields: ['requestType', 'requestedDepartment'],
  },
  '/rfa/my/shared-with': {
    selectFields: [...COMMON, ...DATES, ...TYPE, 'requestedDepartment', 'currentStep'],
    populateFields: ['requestType', 'requestedDepartment'],
  },
  '/rfa/search': {
    selectFields: [...COMMON, ...DATES, 'requestedDepartment', ...ADDITIONAL],
    populateFields: ['requestedDepartment'],
  },
  // TODO: todo/active đã có selectFields. upcoming/all chưa có -> thêm theo mẫu todo (CHƯA KIỂM TRA TRÊN GIAO DIỆN)
  // upcoming lấy từ bảng requests (getPipelineUpComingRequest) nên tên trường là cấp trên cùng, KHÔNG có tiền tố "request.".
  // Bộ trường mặc định đã có counter/title/code/requestType/requestedDepartment/requester/status... nên chỉ khai báo thêm
  // trường ngoài danh sách đó. Không thêm 'requestType._id' vì sẽ xung đột path với 'requestType' mặc định.
  '/rfa/rfas/upcoming': { selectFields: ['created', 'customStatus'], populateFields: ['requestType', 'requestedDepartment'] },
  '/rfa/rfas/all': { selectFields: TODO_SELECT, populateFields: TODO_POPULATE },
};

const docs = db.getCollection('listing-configs').find({ deleted: { $ne: true } }).toArray();
const ops = [];
const backup = [];
let nRename = 0;
let nSelect = 0;

for (const d of docs) {
  const set = {};
  const cols = d.columnConfigs || [];
  let changed = false;
  const newCols = cols.map((c) => {
    if (RENAME[c.dataIndex] && !cols.some((x) => x.dataIndex === RENAME[c.dataIndex])) {
      changed = true;
      nRename++;
      return { ...c, dataIndex: RENAME[c.dataIndex] };
    }
    return c;
  });
  if (changed) set.columnConfigs = newCols;

  const spec = SPEC[d.pathName];
  if (spec && !(d.selectFields && d.selectFields.length)) {
    set.selectFields = spec.selectFields;
    set.populateFields = spec.populateFields;
    nSelect++;
  }

  if (Object.keys(set).length) {
    ops.push({ updateOne: { filter: { _id: d._id }, update: { $set: set } } });
    backup.push(d); // lưu nguyên bản ghi cũ
    print(`${d.pathName}: ${Object.keys(set).join(', ')}`);
  }
}

print(`\nTổng config: ${docs.length} | sẽ ghi: ${ops.length} | đổi tên cột: ${nRename} | thêm selectFields: ${nSelect}`);

if (!APPLY) {
  print('DRY-RUN. Đặt APPLY = true để ghi thật.');
} else if (!ops.length) {
  print('Không có gì để ghi.');
} else {
  if (db.getCollectionNames().includes('listing-configs_backup_v302')) {
    throw new Error('listing-configs_backup_v302 đã tồn tại (đã chạy trước đó). Kiểm tra hoặc drop nó rồi mới chạy lại.');
  }
  db.getCollection('listing-configs_backup_v302').insertMany(backup);
  const r = db.getCollection('listing-configs').bulkWrite(ops, { ordered: false });
  print('ĐÃ GHI:', JSON.stringify(r));
  print('Rollback: db["listing-configs_backup_v302"].find().forEach(d => db["listing-configs"].replaceOne({_id: d._id}, d))');
}
