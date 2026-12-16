#!/usr/bin/env node
/**
 * Migrate data Doji len v3.0.2. Chay 1 lenh, khong can sua file.
 *
 * Cau hinh bang bien moi truong (cung ten voi env cua app):
 *   DB_URL        vi du mongodb://192.168.1.170:27017
 *   DB_NAME       vi du rfa-platform
 *   DB_USER       tai khoan
 *   DB_PASSWORD   mat khau
 *   DB_AUTH_SOURCE (tuy chon, mac dinh admin)
 *
 * Cach chay:
 *   npm install
 *   node migrate-doji.js --dry-run     # chi dem, khong ghi gi
 *   node migrate-doji.js               # chay that, tu backup truoc khi sua
 *   node migrate-doji.js --rollback migrate-backup-<thoi-gian>   # hoan tac
 *
 * Dac diem: chay lai nhieu lan van an toan (chi sua ban ghi chua migrate),
 * khong ghi de AppSetting da co, backup gia tri cu vao thu muc migrate-backup-*.
 */
const fs = require('fs');
const path = require('path');
const { MongoClient } = require('mongodb');

const DRY = process.argv.includes('--dry-run');
const rbIdx = process.argv.indexOf('--rollback');
const ROLLBACK_DIR = rbIdx > -1 ? process.argv[rbIdx + 1] : null;

const { DB_URL, DB_NAME, DB_USER, DB_PASSWORD, DB_AUTH_SOURCE } = process.env;
if (!DB_URL || !DB_NAME) {
  console.error('Thieu DB_URL hoac DB_NAME (dat bien moi truong).');
  process.exit(1);
}

const BACKUP_DIR = ROLLBACK_DIR || `migrate-backup-${new Date().toISOString().replace(/[:.]/g, '-')}`;
const summary = [];
const log = (s) => console.log(s);

// Giong UserService.removeVietnameseTones cua v3.0.2
const removeTones = (str) =>
  (str || '')
    .replace(/\$/gi, '')
    .normalize('NFD')
    .replace(/[̀-ͯ]/g, '')
    .toLowerCase()
    .replace(/đ/g, 'd');

/** Luu gia tri cu (cac field se bi sua) de rollback. */
function backup(step, collection, docs, fields) {
  if (DRY || !docs.length) return;
  fs.mkdirSync(BACKUP_DIR, { recursive: true });
  const rows = docs.map((d) => ({
    _id: d._id,
    before: Object.fromEntries(fields.map((f) => [f, d[f] === undefined ? { __unset: true } : d[f]])),
  }));
  fs.writeFileSync(path.join(BACKUP_DIR, `${step}.json`), JSON.stringify({ collection, rows }));
}

async function rollback(db) {
  const { EJSON } = require('mongodb');
  const files = fs.readdirSync(ROLLBACK_DIR).filter((f) => f.endsWith('.json'));
  for (const f of files) {
    const { collection, rows } = EJSON.parse(fs.readFileSync(path.join(ROLLBACK_DIR, f), 'utf8'));
    let n = 0;
    for (const r of rows) {
      const $set = {};
      const $unset = {};
      for (const [k, v] of Object.entries(r.before)) (v && v.__unset ? ($unset[k] = '') : ($set[k] = v));
      const upd = {};
      if (Object.keys($set).length) upd.$set = $set;
      if (Object.keys($unset).length) upd.$unset = $unset;
      if (Object.keys(upd).length) n += (await db.collection(collection).updateOne({ _id: r._id }, upd)).modifiedCount;
    }
    log(`[rollback] ${f}: khoi phuc ${n}/${rows.length}`);
  }
}

// 1. workshift: department = pnl
async function workshift(db) {
  const col = db.collection('workshift');
  const flt = { pnl: { $type: 'objectId' }, $or: [{ department: { $exists: false } }, { department: null }] };
  const docs = await col.find(flt, { projection: { department: 1 } }).toArray();
  backup('01-workshift', 'workshift', docs, ['department']);
  if (!DRY && docs.length) await col.updateMany(flt, [{ $set: { department: '$pnl' } }]);
  summary.push(['workshift: gan department = pnl', docs.length]);
}

// 2. groups: description = displayName (neu khac name), dung unsignedName
async function groups(db) {
  const col = db.collection('groups');
  const docs = await col
    .find({}, { projection: { name: 1, displayName: 1, SPGroupName: 1, description: 1, unsignedName: 1 } })
    .toArray();
  const ops = [];
  const touched = [];
  let nDesc = 0;
  let nUnsigned = 0;
  for (const g of docs) {
    const set = {};
    if (g.displayName && g.displayName !== g.name && !g.description) {
      set.description = g.displayName;
      nDesc++;
    }
    if (!g.unsignedName) {
      const desc = set.description ?? g.description ?? '';
      const name = g.name || '';
      const sp = g.SPGroupName || '';
      set.unsignedName = [name, sp, desc, removeTones(name), removeTones(sp), removeTones(desc)]
        .filter(Boolean)
        .map((d) => `${d}`.toLowerCase())
        .join(', ');
      nUnsigned++;
    }
    if (Object.keys(set).length) {
      touched.push(g);
      ops.push({ updateOne: { filter: { _id: g._id }, update: { $set: set } } });
    }
  }
  backup('02-groups', 'groups', touched, ['description', 'unsignedName']);
  if (!DRY && ops.length) await col.bulkWrite(ops, { ordered: false });
  summary.push(['groups: copy displayName -> description', nDesc]);
  summary.push(['groups: dung unsignedName', nUnsigned]);
}

// 3. email template: TASK_RECALL -> TASK_REVOKE
async function emailTemplate(db) {
  const col = db.collection('workflow_emails');
  const hasNew = await col.countDocuments({ code: 'TASK_REVOKE' });
  const docs = hasNew ? [] : await col.find({ code: 'TASK_RECALL' }, { projection: { code: 1 } }).toArray();
  backup('03-email-template', 'workflow_emails', docs, ['code']);
  if (!DRY && docs.length) await col.updateMany({ code: 'TASK_RECALL' }, { $set: { code: 'TASK_REVOKE' } });
  summary.push([hasNew ? 'email: da co TASK_REVOKE, bo qua' : 'email: doi TASK_RECALL -> TASK_REVOKE', docs.length]);
}

// 4. quyen AccessAdminPage cho vai tro quan tri
async function adminRight(db) {
  const col = db.collection('roles');
  const ADMIN_TITLE = 'Quản trị hệ thống RFA';
  const flt = { title: ADMIN_TITLE, rights: { $ne: 'AccessAdminPage' } };
  const docs = await col.find(flt, { projection: { rights: 1 } }).toArray();
  const found = await col.countDocuments({ title: ADMIN_TITLE });
  backup('04-admin-right', 'roles', docs, ['rights']);
  if (!DRY && docs.length) await col.updateMany(flt, { $addToSet: { rights: 'AccessAdminPage' } });
  summary.push([found ? 'roles: them AccessAdminPage cho vai tro quan tri' : `roles: KHONG tim thay vai tro "${ADMIN_TITLE}"`, docs.length]);
}

// 5. AppSetting: chi them khoa con thieu, khong ghi de
const SEED = [
  ['HOME_OPTION2_GRID_ENABLED', true, 'BOOLEAN'],
  ['RFA_CREATE_FROM_RFA_INHERIT_RELATED_ITEMS_ENABLED', true, 'BOOLEAN'],
  ['RELATED_ITEM_LOCK_AUTO_CREATE_ENABLED', true, 'BOOLEAN'],
  ['PEOPLEPICKER_SORT_JOB_LEVEL_ENABLED', true, 'BOOLEAN'],
  ['PEOPLEPICKER_LIMIT_BY_PNL_ENABLED', true, 'BOOLEAN'],
  ['LOGO_APP_CUSTOM_HTML_ENABLED', true, 'BOOLEAN'],
  ['PREVIEW_UNSUPPORTED_WARNING_ENABLED', true, 'BOOLEAN'],
  ['NON_AWAIT_BREAK_PMS_REQUEST', true, 'BOOLEAN'],
  ['DASHBOARD_RFA_VERSION', 'v2', 'STRING'],
  ['UPCOMING_DUE_JOB_SEND_MAIL_BEFORE_HOURS', 24, 'NUMBER'],
  // UPCOMING_OVER_DUE_JOB_SEND_MAIL_BEFORE_HOURS khong can: mac dinh code = 24
];
const TYPE_UPLOAD = { RFA: 'BackendSharepointBE', ADMIN: 'BackendSharepointBE', ECM: 'BackendSharepointBE' };

async function appSettings(db) {
  const col = db.collection('app-settings');
  const now = new Date();
  let added = 0;
  const addedKeys = [];
  for (const [key, value, dataType] of SEED) {
    if (await col.countDocuments({ key })) continue;
    addedKeys.push(key);
    added++;
    if (!DRY)
      await col.insertOne({
        key, value, dataType, type: 'rfa', isShow: true, description: 'migrate Doji len v3.0.2', created: now, modified: now,
      });
  }
  // TYPE_UPLOAD: them khoa app con thieu, giu nguyen khoa da co
  const tu = await col.findOne({ key: 'TYPE_UPLOAD' });
  if (!tu) {
    added++;
    addedKeys.push('TYPE_UPLOAD');
    if (!DRY)
      await col.insertOne({
        key: 'TYPE_UPLOAD', value: TYPE_UPLOAD, dataType: 'JSON', type: 'rfa', isShow: true,
        description: 'migrate Doji len v3.0.2', created: now, modified: now,
      });
  } else {
    const cur = tu.value && typeof tu.value === 'object' ? tu.value : {};
    const missing = Object.keys(TYPE_UPLOAD).filter((k) => !cur[k]);
    if (missing.length) {
      backup('05-type-upload', 'app-settings', [tu], ['value']);
      added++;
      addedKeys.push(`TYPE_UPLOAD(+${missing.join(',')})`);
      if (!DRY) {
        const $set = { modified: now };
        for (const k of missing) $set[`value.${k}`] = TYPE_UPLOAD[k];
        await col.updateOne({ _id: tu._id }, { $set });
      }
    }
  }
  // Rollback cho khoa moi them: luu danh sach key de xoa
  if (!DRY && addedKeys.length) {
    fs.mkdirSync(BACKUP_DIR, { recursive: true });
    fs.writeFileSync(path.join(BACKUP_DIR, '05-appsettings-added-keys.txt'), addedKeys.join('\n'));
  }
  summary.push([`app-settings: them khoa con thieu${addedKeys.length ? ' (' + addedKeys.join(', ') + ')' : ''}`, added]);
}

// 6. Kiem tra (khong tu sua, can quyet dinh / viec khac)
async function checks(db) {
  const noCat = await db
    .collection('workflow-settings')
    .countDocuments({ deleted: { $ne: true }, $or: [{ category: { $exists: false } }, { category: null }] });
  summary.push(['CAN LAM TAY: workflow-settings dang dung thieu category (can chon category mac dinh)', noCat]);
  const pnl = await db
    .collection('departments')
    .countDocuments({ isPnl: true, deleted: { $ne: true }, deactive: { $ne: true } });
  summary.push(['CAN CHOT: so don vi isPnl dang hoat dong (nen la 1)', pnl]);
  const noHandler = await db.collection('requests').countDocuments({ currentHandler: { $exists: false } });
  summary.push(['CAN CHAY JOB update-user-handle-request: phieu chua co currentHandler', noHandler]);
  const ws = await db.collection('workshift').aggregate([{ $group: { _id: null, mx: { $max: '$toTime' } } }]).toArray();
  summary.push([`CAN TAO CA LAM VIEC: ca cuoi cung het han ${ws[0]?.mx?.toISOString().slice(0, 10) ?? 'khong co'}`, 0]);
}

(async () => {
  const client = new MongoClient(DB_URL, {
    auth: DB_USER ? { username: DB_USER, password: DB_PASSWORD } : undefined,
    authSource: DB_AUTH_SOURCE || 'admin',
    serverSelectionTimeoutMS: 10000,
  });
  await client.connect();
  const db = client.db(DB_NAME);
  log(`${ROLLBACK_DIR ? 'ROLLBACK' : DRY ? 'DRY-RUN (khong ghi)' : 'CHAY THAT'} tren db "${DB_NAME}"`);
  try {
    if (ROLLBACK_DIR) {
      await rollback(db);
    } else {
      await workshift(db);
      await groups(db);
      await emailTemplate(db);
      await adminRight(db);
      await appSettings(db);
      await checks(db);
      log('\n=== Ket qua ===');
      for (const [name, n] of summary) log(`${String(n).padStart(6)}  ${name}`);
      if (!DRY && fs.existsSync(BACKUP_DIR)) log(`\nBackup (de rollback): ${BACKUP_DIR}`);
    }
  } finally {
    await client.close();
  }
})().catch((e) => {
  console.error('LOI:', e.message);
  process.exit(1);
});
