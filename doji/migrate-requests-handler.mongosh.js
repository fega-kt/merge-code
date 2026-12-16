// Điền requests.currentHandler / requests.processedBy trực tiếp bằng aggregation.
// Tương đương job rfa-jobs `update-user-handle-request` (không cần bật ENABLE_JOB_UPDATE_USER_HANDLE, không cần chờ cron 22:00).
//
// Chạy:  mongosh "mongodb://<user>@<host>:27017/<db>?authSource=admin" --file migrate-requests-handler.mongosh.js
// Mặc định chỉ ĐẾM (dry-run). Muốn ghi thật: đặt APPLY = true.
const APPLY = false;

const pipeline = [
  { $match: { status: { $ne: 'draft' } } }, // job bỏ qua phiếu Draft
  {
    $lookup: {
      from: 'workflow-tasks',
      let: { rid: '$_id' },
      pipeline: [
        { $match: { $expr: { $eq: ['$request', '$$rid'] }, deleted: { $ne: true } } },
        { $project: { approver: 1, status: 1, outcome: 1 } },
      ],
      as: 't',
    },
  },
  {
    $set: {
      // processedBy: task đã xử lý xong
      _proc: {
        $map: {
          input: {
            $filter: {
              input: '$t', as: 'k',
              cond: {
                $and: [
                  { $ne: ['$$k.approver', null] },
                  {
                    $or: [
                      { $eq: ['$$k.status', 'completed'] },
                      { $and: [{ $eq: ['$$k.status', 'request to support'] }, { $eq: ['$$k.outcome', 'approved'] }] },
                      { $and: [{ $eq: ['$$k.status', 'request to update'] }, { $eq: ['$$k.outcome', 'approved'] }] },
                      { $and: [{ $eq: ['$$k.status', 'pending'] }, { $eq: ['$$k.outcome', 'draft'] }] },
                    ],
                  },
                ],
              },
            },
          },
          as: 'x', in: '$$x.approver',
        },
      },
      // currentHandler: task đang chờ xử lý
      _cur: {
        $map: {
          input: {
            $filter: {
              input: '$t', as: 'k',
              cond: {
                $and: [
                  { $ne: ['$$k.approver', null] },
                  {
                    $or: [
                      { $eq: ['$$k.status', 'in-progress'] },
                      { $and: [{ $eq: ['$$k.status', 'request to support'] }, { $eq: ['$$k.outcome', 'draft'] }] },
                      { $and: [{ $eq: ['$$k.status', 'request to update'] }, { $eq: ['$$k.outcome', 'draft'] }] },
                    ],
                  },
                ],
              },
            },
          },
          as: 'x', in: '$$x.approver',
        },
      },
    },
  },
  // phiếu Returned mà không còn ai đang xử lý -> người tạo phiếu là currentHandler
  { $lookup: { from: 'principals', localField: 'requester', foreignField: 'user', as: '_rp' } },
  {
    $set: {
      currentHandler: {
        $setUnion: [
          {
            $cond: [
              { $and: [{ $eq: ['$status', 'returned'] }, { $eq: [{ $size: '$_cur' }, 0] }, { $gt: [{ $size: '$_rp' }, 0] }] },
              [{ $first: '$_rp._id' }],
              '$_cur',
            ],
          },
          [],
        ],
      },
      processedBy: { $setUnion: ['$_proc', []] },
    },
  },
  { $project: { currentHandler: 1, processedBy: 1 } },
];

const before = {
  total: db.requests.countDocuments({}),
  nonDraft: db.requests.countDocuments({ status: { $ne: 'draft' } }),
  currentHandler: db.requests.countDocuments({ 'currentHandler.0': { $exists: true } }),
  processedBy: db.requests.countDocuments({ 'processedBy.0': { $exists: true } }),
};
print('TRƯỚC:', JSON.stringify(before));

if (!APPLY) {
  const rows = db.requests.aggregate(pipeline).toArray();
  print('DRY-RUN: sẽ ghi', rows.length, 'phiếu;',
    'có currentHandler:', rows.filter((r) => r.currentHandler.length).length,
    '; có processedBy:', rows.filter((r) => r.processedBy.length).length);
  print('Đặt APPLY = true để ghi thật. Nên backup collection requests trước.');
} else {
  // Không ghi đè backup cũ: chạy lần 2 sẽ làm mất dữ liệu gốc dùng để rollback
  if (db.getCollectionNames().includes('requests_handler_backup')) {
    throw new Error('requests_handler_backup đã tồn tại (đã chạy trước đó). Kiểm tra hoặc drop nó rồi mới chạy lại.');
  }
  // Backup 2 trường cũ để rollback
  db.requests.aggregate([
    { $project: { currentHandler: 1, processedBy: 1 } },
    { $out: 'requests_handler_backup' },
  ]);
  // Chỉ ghi đè 2 trường, không đụng `modified`
  db.requests.aggregate([
    ...pipeline,
    { $merge: { into: 'requests', on: '_id', whenMatched: 'merge', whenNotMatched: 'discard' } },
  ]);
  const after = {
    currentHandler: db.requests.countDocuments({ 'currentHandler.0': { $exists: true } }),
    processedBy: db.requests.countDocuments({ 'processedBy.0': { $exists: true } }),
  };
  print('SAU:', JSON.stringify(after));
  print('Rollback: db.requests_handler_backup.find().forEach(d => db.requests.updateOne({_id: d._id}, {$set: {currentHandler: d.currentHandler ?? [], processedBy: d.processedBy ?? []}}))');
}
