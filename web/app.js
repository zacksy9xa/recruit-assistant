/* 聘策 · 智能招聘辅助系统 —— 前端交互（原生 JS 单页应用） */
'use strict';

/* ============================== 基础工具 ============================== */
const ICONS = {
  grid: '<rect x="3" y="3" width="7" height="7" rx="1.5"/><rect x="14" y="3" width="7" height="7" rx="1.5"/><rect x="3" y="14" width="7" height="7" rx="1.5"/><rect x="14" y="14" width="7" height="7" rx="1.5"/>',
  briefcase: '<rect x="2" y="7" width="20" height="14" rx="2.5"/><path d="M16 21V5a2 2 0 0 0-2-2h-4a2 2 0 0 0-2 2v16"/>',
  file: '<path d="M14 2H6a2 2 0 0 0-2 2v16a2 2 0 0 0 2 2h12a2 2 0 0 0 2-2V8z"/><path d="M14 2v6h6"/><path d="M16 13H8"/><path d="M16 17H8"/><path d="M10 9H8"/>',
  sparkles: '<path d="M12 3l1.9 5.1L19 10l-5.1 1.9L12 17l-1.9-5.1L5 10l5.1-1.9z"/><path d="M19 15l.9 2.1L22 18l-2.1.9L19 21l-.9-2.1L16 18l2.1-.9z"/>',
  book: '<path d="M4 19.5A2.5 2.5 0 0 1 6.5 17H20"/><path d="M6.5 2H20v20H6.5A2.5 2.5 0 0 1 4 19.5v-15A2.5 2.5 0 0 1 6.5 2z"/>',
  activity: '<path d="M22 12h-4l-3 9L9 3l-3 9H2"/>',
  plus: '<path d="M12 5v14M5 12h14"/>',
  search: '<circle cx="11" cy="11" r="7"/><path d="M21 21l-4.3-4.3"/>',
  upload: '<path d="M21 15v4a2 2 0 0 1-2 2H5a2 2 0 0 1-2-2v-4"/><path d="M17 8l-5-5-5 5"/><path d="M12 3v12"/>',
  refresh: '<path d="M21 12a9 9 0 1 1-2.6-6.4"/><path d="M21 3v6h-6"/>',
  chevronRight: '<path d="M9 18l6-6-6-6"/>',
  chevronDown: '<path d="M6 9l6 6 6-6"/>',
  arrowLeft: '<path d="M19 12H5"/><path d="M12 19l-7-7 7-7"/>',
  arrowRight: '<path d="M5 12h14M12 5l7 7-7 7"/>',
  download: '<path d="M21 15v4a2 2 0 0 1-2 2H5a2 2 0 0 1-2-2v-4"/><path d="M7 10l5 5 5-5"/><path d="M12 15V3"/>',
  edit: '<path d="M11 4H4a2 2 0 0 0-2 2v14a2 2 0 0 0 2 2h14a2 2 0 0 0 2-2v-7"/><path d="M18.5 2.5a2.1 2.1 0 0 1 3 3L12 15l-4 1 1-4z"/>',
  trash: '<path d="M3 6h18"/><path d="M8 6V4a2 2 0 0 1 2-2h4a2 2 0 0 1 2 2v2"/><path d="M19 6l-1 14a2 2 0 0 1-2 2H8a2 2 0 0 1-2-2L5 6"/>',
  x: '<path d="M18 6L6 18M6 6l12 12"/>',
  check: '<path d="M20 6L9 17l-5-5"/>',
  checkCircle: '<circle cx="12" cy="12" r="9"/><path d="M8.5 12.5l2.3 2.3 4.7-5.1"/>',
  alert: '<path d="M10.3 3.9L1.8 18a2 2 0 0 0 1.7 3h17a2 2 0 0 0 1.7-3L13.7 3.9a2 2 0 0 0-3.4 0z"/><path d="M12 9v4"/><path d="M12 17h.01"/>',
  info: '<circle cx="12" cy="12" r="9"/><path d="M12 11v5"/><path d="M12 8h.01"/>',
  clock: '<circle cx="12" cy="12" r="9"/><path d="M12 7v5l3 2"/>',
  users: '<path d="M17 21v-2a4 4 0 0 0-4-4H5a4 4 0 0 0-4 4v2"/><circle cx="9" cy="7" r="4"/><path d="M23 21v-2a4 4 0 0 0-3-3.87"/><path d="M16 3.13a4 4 0 0 1 0 7.75"/>',
  shield: '<path d="M12 22s8-4 8-10V5l-8-3-8 3v7c0 6 8 10 8 10z"/><path d="M9 12l2 2 4-4"/>',
  link: '<path d="M10 13a5 5 0 0 0 7.5.5l3-3a5 5 0 0 0-7-7l-1.7 1.7"/><path d="M14 11a5 5 0 0 0-7.5-.5l-3 3a5 5 0 0 0 7 7l1.7-1.7"/>',
  pin: '<path d="M20 10c0 6-8 12-8 12s-8-6-8-12a8 8 0 0 1 16 0z"/><circle cx="12" cy="10" r="3"/>',
  cap: '<path d="M22 10L12 5 2 10l10 5 10-5z"/><path d="M6 12v5c0 1.7 2.7 3 6 3s6-1.3 6-3v-5"/>',
  target: '<circle cx="12" cy="12" r="10"/><circle cx="12" cy="12" r="6"/><circle cx="12" cy="12" r="2"/>',
  star: '<path d="M12 2l3.1 6.3 6.9 1-5 4.9 1.2 6.8L12 17.8 5.8 21l1.2-6.8-5-4.9 6.9-1z"/>',
  zap: '<path d="M13 2L3 14h9l-1 8 10-12h-9z"/>',
  eye: '<path d="M1 12s4-8 11-8 11 8 11 8-4 8-11 8-11-8-11-8z"/><circle cx="12" cy="12" r="3"/>',
  bot: '<rect x="4" y="8" width="16" height="12" rx="3"/><path d="M9 13h.01M15 13h.01"/><path d="M9 16c.8.7 1.8 1 3 1s2.2-.3 3-1"/><path d="M12 4v4"/><circle cx="12" cy="3" r="1"/>',
  list: '<path d="M8 6h13M8 12h13M8 18h13"/><path d="M3 6h.01M3 12h.01M3 18h.01"/>',
  send: '<path d="M22 2L11 13"/><path d="M22 2l-7 20-4-9-9-4z"/>',
  layers: '<path d="M12 2l9 5-9 5-9-5 9-5z"/><path d="M3 12l9 5 9-5"/><path d="M3 17l9 5 9-5"/>',
  searchCheck: '<circle cx="11" cy="11" r="7"/><path d="M21 21l-4.3-4.3"/><path d="M8.5 11.2l1.8 1.8 3.4-3.6"/>'
};

function ic(name, size = 18, cls = '') {
  const p = ICONS[name] || '';
  return '<svg class="ic ' + cls + '" width="' + size + '" height="' + size + '" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.8" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true">' + p + '</svg>';
}

const $ = (sel, root = document) => root.querySelector(sel);
const $$ = (sel, root = document) => Array.from(root.querySelectorAll(sel));
const sleep = (ms) => new Promise((r) => setTimeout(r, ms));

function esc(v) {
  if (v === null || v === undefined) return '';
  return String(v).replace(/&/g, '&amp;').replace(/</g, '&lt;').replace(/>/g, '&gt;').replace(/"/g, '&quot;').replace(/'/g, '&#39;');
}

async function api(path, opts = {}) {
  const init = { method: opts.method || 'GET', headers: {} };
  if (opts.body !== undefined) {
    init.headers['Content-Type'] = 'application/json';
    init.body = JSON.stringify(opts.body);
  }
  let res;
  try {
    res = await fetch('/api' + path, init);
  } catch (e) {
    throw new Error('无法连接服务，请确认本地服务仍在运行');
  }
  let data = null;
  try { data = await res.json(); } catch (e) { data = null; }
  if (!res.ok) {
    const msg = data && data.error ? data.error : ('请求失败（' + res.status + '）');
    throw new Error(msg);
  }
  return data;
}

function fmtTime(s) {
  if (!s) return '';
  const parts = String(s).split(' ');
  const d = parts[0], t = parts[1] || '';
  const hm = t.slice(0, 5);
  const now = new Date();
  const today = now.getFullYear() + '-' + String(now.getMonth() + 1).padStart(2, '0') + '-' + String(now.getDate()).padStart(2, '0');
  if (d === today) return '今天 ' + hm;
  return d.slice(5) + ' ' + hm;
}
function fmtClock(s) { return s ? (String(s).split(' ')[1] || s) : ''; }
function fmtPct(x, digits = 1) { return x === null || x === undefined ? '—' : (x * 100).toFixed(digits) + '%'; }
function fmtMs(ms) {
  if (ms === null || ms === undefined) return '';
  if (ms >= 1000) return (ms / 1000).toFixed(2) + ' s';
  if (ms >= 10) return ms.toFixed(1) + ' ms';
  return ms.toFixed(3) + ' ms';
}

const AVATAR_PALETTE = ['#2F5BEA', '#6D4AE0', '#0E9384', '#D9772B', '#C7446E', '#2D7CB8', '#7C6230'];
function avatar(name, size = 36) {
  const n = (name || '?').trim();
  const ch = n ? n[0] : '?';
  let h = 0;
  for (let i = 0; i < n.length; i += 1) h = (h * 31 + n.charCodeAt(i)) % 9973;
  const color = AVATAR_PALETTE[h % AVATAR_PALETTE.length];
  const fs = Math.round(size * 0.42);
  return '<div class="avatar" style="width:' + size + 'px;height:' + size + 'px;background:' + color + ';font-size:' + fs + 'px">' + esc(ch) + '</div>';
}

function scoreTone(score) {
  const s = Number(score) || 0;
  if (s >= 85) return { color: '#0E9F6E', soft: '#E4F6EE', label: '强烈推荐', cls: 'tone-green' };
  if (s >= 75) return { color: '#2F5BEA', soft: '#E9EEFF', label: '推荐', cls: 'tone-blue' };
  if (s >= 60) return { color: '#D9821F', soft: '#FDF1E2', label: '待定', cls: 'tone-amber' };
  return { color: '#D94848', soft: '#FCE9E9', label: '不推荐', cls: 'tone-red' };
}

function ringHtml(value, opts = {}) {
  const size = opts.size || 120;
  const color = opts.color || '#2F5BEA';
  const track = opts.track || 'rgba(15,23,42,.08)';
  const suffix = opts.suffix === undefined ? '/ 100' : opts.suffix;
  const v = Math.max(0, Math.min(100, Number(value) || 0));
  const r = (size - 14) / 2;
  const c = Math.PI * 2 * r;
  const dash = (c * v) / 100;
  const valTxt = opts.text !== undefined ? opts.text : (Number(value) || 0).toFixed(0);
  return '<div class="ring-wrap" style="width:' + size + 'px;height:' + size + 'px">' +
    '<svg width="' + size + '" height="' + size + '" viewBox="0 0 ' + size + ' ' + size + '">' +
    '<circle cx="' + size / 2 + '" cy="' + size / 2 + '" r="' + r + '" fill="none" stroke="' + track + '" stroke-width="8"/>' +
    '<circle cx="' + size / 2 + '" cy="' + size / 2 + '" r="' + r + '" fill="none" stroke="' + color + '" stroke-width="8" stroke-linecap="round" stroke-dasharray="' + dash.toFixed(1) + ' ' + c.toFixed(1) + '" transform="rotate(-90 ' + size / 2 + ' ' + size / 2 + ')"/>' +
    '</svg><div class="ring-center"><div class="ring-value" style="color:' + color + '">' + esc(valTxt) + '</div><div class="ring-unit">' + esc(suffix) + '</div></div></div>';
}
function scoreRing(score, size = 118) {
  const tone = scoreTone(score);
  return ringHtml(score, { size, color: tone.color });
}

function emptyState(iconName, title, desc, actionHtml = '') {
  return '<div class="empty-state"><div class="empty-icon">' + ic(iconName, 26) + '</div><h3>' + esc(title) + '</h3><p>' + esc(desc) + '</p>' + (actionHtml || '') + '</div>';
}

function actorClass(actor) {
  const a = actor || '';
  if (a.indexOf('岗位画像') >= 0) return 'a-violet';
  if (a.indexOf('简历解析') >= 0) return 'a-blue';
  if (a.indexOf('人岗匹配') >= 0) return 'a-teal';
  if (a.indexOf('面试提问') >= 0) return 'a-amber';
  if (a.indexOf('综合评价') >= 0) return 'a-green';
  if (a.indexOf('主控') >= 0) return 'a-navy';
  if (a.indexOf('工具') >= 0) return 'a-slate';
  if (a.indexOf('人工') >= 0) return 'a-rose';
  return 'a-gray';
}
function actorBadge(actor) {
  return '<span class="actor-badge ' + actorClass(actor) + '">' + esc(actor || '系统') + '</span>';
}

function setLoading(btn, text) {
  if (!btn || btn.dataset.loading === '1') return;
  btn.dataset.html = btn.innerHTML;
  btn.dataset.loading = '1';
  btn.disabled = true;
  btn.innerHTML = '<span class="spinner"></span>' + esc(text || '处理中…');
}
function clearLoading(btn) {
  if (!btn || btn.dataset.loading !== '1') return;
  btn.innerHTML = btn.dataset.html;
  btn.disabled = false;
  btn.dataset.loading = '0';
}

/* ============================== 全局状态 ============================== */
const state = {
  view: 'dashboard',
  jobs: [],
  resumes: [],
  dashboard: null,
  ranking: null,
  detail: null,
  selectedJobId: null,
  resumeQuery: '',
  kb: null,
  kbQuery: '',
  kbFilter: 'all',
  logsData: null,
  logGroup: ''
};

const VIEW_META = {
  dashboard: { title: '工作台', sub: '招聘进度、智能体运行状态与最新动态一目了然' },
  jobs: { title: '岗位管理', sub: '粘贴岗位说明，自动抽取岗位画像并生成岗位评分标准' },
  resumes: { title: '简历库', sub: '维护候选人简历，自动解析为 8 个结构化字段' },
  match: { title: '智能匹配', sub: '多智能体协作 + 岗位知识库检索，输出带证据的匹配评价' },
  kb: { title: '岗位知识库', sub: '评分标准、通用能力模型与技能词表，支持 BM25 实时检索' },
  logs: { title: '运行日志', sub: '记录每一次智能体推理、工具调用、校验与人工复核' }
};

/* ============================== 弹窗 / 轻提示 ============================== */
function openModal(opts) {
  const root = document.getElementById('modal-root');
  const wide = opts.wide ? ' wide' : '';
  root.innerHTML = '<div class="modal-backdrop" data-backdrop="1"></div>' +
    '<div class="modal-panel' + wide + '" role="dialog" aria-modal="true">' +
    '<div class="modal-head"><div class="modal-head-text"><h2>' + esc(opts.title || '') + '</h2>' +
    (opts.subtitle ? '<p>' + esc(opts.subtitle) + '</p>' : '') + '</div>' +
    '<button type="button" class="icon-btn" data-close-modal aria-label="关闭">' + ic('x', 20) + '</button></div>' +
    '<div class="modal-body">' + (opts.body || '') + '</div>' +
    (opts.footer ? '<div class="modal-foot">' + opts.footer + '</div>' : '') + '</div>';
  document.body.classList.add('modal-open');
  const backdrop = root.querySelector('[data-backdrop]');
  if (backdrop) backdrop.addEventListener('click', () => { if (opts.dismissible !== false) closeModal(); });
  if (opts.onMount) opts.onMount(root);
  const firstInput = root.querySelector('input:not([type=file]):not([type=hidden]), textarea, select');
  if (firstInput && opts.focus !== false) setTimeout(() => { try { firstInput.focus(); } catch (e) { /* ignore */ } }, 60);
}

function closeModal() {
  const root = document.getElementById('modal-root');
  if (!root.innerHTML) return;
  root.innerHTML = '';
  document.body.classList.remove('modal-open');
}

function confirmDialog(opts) {
  openModal({
    title: opts.title || '请确认',
    body: '<div class="confirm-body"><div class="confirm-icon ' + (opts.danger === false ? '' : 'danger') + '">' + ic('alert', 22) + '</div><p>' + (opts.messageHtml || esc(opts.message || '')) + '</p></div>',
    footer: '<button type="button" class="btn ghost" data-close-modal>取消</button><button type="button" class="btn ' + (opts.danger === false ? 'primary' : 'danger') + '" id="confirm-yes">' + esc(opts.confirmText || '确认') + '</button>',
    onMount(root) {
      root.querySelector('#confirm-yes').addEventListener('click', () => {
        closeModal();
        if (opts.onConfirm) opts.onConfirm();
      });
    },
    focus: false
  });
}

function toast(msg, type = 'success') {
  const root = document.getElementById('toast-root');
  const el = document.createElement('div');
  el.className = 'toast ' + type;
  el.innerHTML = ic(type === 'error' ? 'alert' : type === 'info' ? 'info' : 'checkCircle', 18) + '<span>' + esc(msg) + '</span>';
  root.appendChild(el);
  requestAnimationFrame(() => el.classList.add('show'));
  setTimeout(() => {
    el.classList.remove('show');
    setTimeout(() => el.remove(), 260);
  }, 3400);
}

/* ============================== 外壳：侧栏 + 顶栏 ============================== */
const NAV_GROUPS = [
  { label: '总览', items: [['dashboard', '工作台', 'grid']] },
  { label: '招聘流程', items: [['jobs', '岗位管理', 'briefcase'], ['resumes', '简历库', 'file'], ['match', '智能匹配', 'sparkles']] },
  { label: '知识与运维', items: [['kb', '知识库', 'book'], ['logs', '运行日志', 'activity']] }
];

function sidebarHtml(active) {
  let nav = '';
  NAV_GROUPS.forEach((g) => {
    nav += '<div class="nav-label">' + esc(g.label) + '</div>';
    g.items.forEach((it) => {
      const key = it[0];
      nav += '<a class="nav-item' + (key === active ? ' active' : '') + '" href="#/' + key + '">' +
        '<span class="nav-ic">' + ic(it[2], 18) + '</span><span>' + esc(it[1]) + '</span>' +
        (key === 'match' ? '<span class="nav-ai">AI</span>' : '') + '</a>';
    });
  });
  return '<aside class="sidebar">' +
    '<div class="brand"><div class="brand-logo">' + ic('sparkles', 22) + '</div>' +
    '<div><div class="brand-name">聘策<span class="brand-ai">AI</span></div><div class="brand-sub">智能招聘辅助系统</div></div></div>' +
    '<nav class="nav">' + nav + '</nav>' +
    '<div class="sidebar-foot"><div class="engine-card">' +
    '<div class="engine-status"><span class="pulse"></span>离线引擎运行中</div>' +
    '<div class="engine-title">多智能体 + RAG</div>' +
    '<div class="engine-desc">5 类子智能体 · BM25 检索<br>结构化校验 · 证据可追溯</div></div>' +
    '<div class="sidebar-ver">专业综合实训-2 · 项目四 · v1.2</div></div></aside>';
}

function userChipHtml() {
  return '<div class="user-chip"><div class="user-avatar">HR</div><div class="user-meta"><div class="user-name">招聘专员</div><div class="user-role">管理员 · 本地模式</div></div></div>';
}

function layoutHtml(opts) {
  return '<div class="shell">' + sidebarHtml(opts.active || opts.view) +
    '<main class="main"><header class="topbar">' +
    '<div class="topbar-titles"><h1>' + esc(opts.title) + '</h1><p>' + esc(opts.sub) + '</p></div>' +
    '<div class="topbar-right">' + (opts.actions || '') + userChipHtml() + '</div>' +
    '</header><div class="content" id="view-root">' + opts.content + '</div></main></div>';
}

function mountApp(html) {
  document.getElementById('app').innerHTML = html;
  if (window.closeSidebarOnMobile) window.closeSidebarOnMobile();
}

function renderLoading(view) {
  const meta = VIEW_META[view] || VIEW_META.dashboard;
  const content = '<div class="skeleton-wrap">' +
    '<div class="skeleton sk-hero"></div>' +
    '<div class="sk-row"><div class="skeleton sk-card"></div><div class="skeleton sk-card"></div><div class="skeleton sk-card"></div><div class="skeleton sk-card"></div></div>' +
    '<div class="sk-row"><div class="skeleton sk-panel" style="flex:1.6"></div><div class="skeleton sk-panel" style="flex:1"></div></div></div>';
  mountApp(layoutHtml({ view, title: meta.title, sub: meta.sub, content }));
}

function renderError(err) {
  const meta = VIEW_META[state.view] || VIEW_META.dashboard;
  const content = emptyState('alert', '页面加载失败', (err && err.message) || '未知错误', '<button class="btn primary" data-retry>重新加载</button>');
  mountApp(layoutHtml({ view: state.view, title: meta.title, sub: meta.sub, content }));
}

/* ============================== 工作台 ============================== */
const PIPELINE_STEPS = [
  ['01', '岗位画像智能体', '解析硬性/加分技能、学历与年限门槛，检索岗位评分标准', 'briefcase'],
  ['02', '简历解析智能体', '分区块解析 8 个字段并归一化学历、日期与技能列表', 'file'],
  ['03', '人岗匹配智能体', '按知识库权重逐项计分，每条评分附简历原文与知识库引用', 'target'],
  ['04', '面试提问智能体', '按“权重 × 失分”挑选最值得追问的维度生成面试追问题', 'send'],
  ['05', '综合评价智能体', '汇总加权总分，生成带引用依据的评价结论', 'star']
];

function renderDashboard() {
  const d = state.dashboard;
  const s = d.stats;
  const citePct = s.citation_rate === null ? 0 : s.citation_rate * 100;

  const kpis = [
    { icon: 'briefcase', tone: 'blue', label: '在招岗位', value: s.jobs, sub: s.jobs + ' 个岗位已生成评分标准' },
    { icon: 'users', tone: 'violet', label: '候选简历', value: s.resumes, sub: '结构化解析入库' },
    { icon: 'target', tone: 'teal', label: '已完成评测', value: s.evaluations, sub: '人工复核 ' + s.manual_evals + ' 份' },
    { icon: 'star', tone: 'amber', label: '平均综合得分', value: s.avg_score === null ? '—' : s.avg_score, sub: '60 分以上为待定线' }
  ];
  const kpiHtml = kpis.map((k) => '<div class="kpi-card"><div class="kpi-icon tone-' + k.tone + '">' + ic(k.icon, 20) + '</div>' +
    '<div class="kpi-info"><div class="kpi-label">' + esc(k.label) + '</div><div class="kpi-value">' + esc(k.value) + '</div><div class="kpi-sub">' + esc(k.sub) + '</div></div></div>').join('');

  const hero = '<section class="hero">' +
    '<div class="hero-text"><div class="hero-eyebrow">WORKBENCH · 智能招聘工作台</div>' +
    '<h2>让每一次筛选，都有据可查。</h2>' +
    '<p>岗位画像、简历解析、人岗匹配、面试提问与综合评价由 5 类子智能体分工完成，每条结论都附简历原文与知识库依据。</p>' +
    '<div class="hero-actions"><a class="btn light" href="#/match">' + ic('sparkles', 16) + ' 开始智能匹配</a>' +
    '<a class="btn ghost-light" href="#/jobs">' + ic('briefcase', 16) + ' 管理岗位</a></div></div>' +
    '<div class="hero-proof"><div class="hero-ring">' + ringHtml(citePct, { size: 108, color: '#6EE7B7', track: 'rgba(255,255,255,.18)', suffix: '%' }) + '</div>' +
    '<div class="hero-proof-text"><div class="hero-proof-label">结论证据引用率</div>' +
    '<div class="hero-proof-value">' + s.citation_valid + ' / ' + s.citation_total + ' 条可核验</div>' +
    '<div class="hero-proof-sub">一次校验通过率 ' + fmtPct(s.first_pass_rate) + ' · 引用可追溯</div></div></div>' +
    '</section>';

  const jobRows = d.jobs.length ? d.jobs.map((j) => '<a class="job-row" href="#/match/' + encodeURIComponent(j.id) + '">' +
    '<div class="job-row-logo">' + ic('briefcase', 19) + '</div>' +
    '<div class="job-row-main"><div class="job-row-title">' + esc(j.title) + '<span class="badge city">' + ic('pin', 12) + esc(j.city || '不限') + '</span></div>' +
    '<div class="job-row-sub">硬性 ' + j.must.length + ' 项 · 加分 ' + j.nice.length + ' 项 · ' + esc(j.min_degree) + '及以上 · ' + j.min_years + ' 年经验</div></div>' +
    '<div class="job-row-num"><div class="job-row-avg">' + (j.avg_score === null ? '—' : j.avg_score) + '</div><div class="job-row-cap">平均分 · ' + j.eval_count + ' 人</div></div>' +
    '<div class="job-row-top">' + (j.top_name ? '<span class="top-name">' + esc(j.top_name) + '</span><span class="top-score">' + j.top_score + '</span>' : '<span class="muted">暂无评测</span>') + '</div>' +
    '<span class="row-arrow">' + ic('chevronRight', 18) + '</span></a>').join('')
    : emptyState('briefcase', '还没有岗位', '先创建一个岗位并粘贴 JD，系统会自动生成岗位画像与评分标准。', '<a class="btn primary sm" href="#/jobs">去创建岗位</a>');

  const stepsHtml = PIPELINE_STEPS.map((st, i) => '<div class="pipe-step">' +
    '<div class="pipe-index">' + st[0] + '</div>' +
    '<div class="pipe-body"><div class="pipe-name">' + ic(st[3], 15) + esc(st[1]) + '</div><div class="pipe-desc">' + esc(st[2]) + '</div></div>' +
    (i < PIPELINE_STEPS.length - 1 ? '<div class="pipe-connector"></div>' : '') + '</div>').join('');

  const recentHtml = d.recent.length ? d.recent.map((r) => '<a class="recent-item" href="#/match/' + encodeURIComponent(r.job_id) + '/' + r.id + '">' +
    avatar(r.name || r.resume_id, 34) + '<div class="recent-main"><div class="recent-name">' + esc(r.name || r.resume_id) + (r.manual ? '<span class="badge manual">人工复核</span>' : '') + '</div>' +
    '<div class="recent-sub">' + esc(r.job_title || r.job_id) + ' · ' + fmtTime(r.updated_at) + '</div></div>' +
    '<div class="recent-score" style="color:' + scoreTone(r.score).color + '">' + Number(r.score).toFixed(1) + '</div></a>').join('')
    : '<div class="empty-inline">' + ic('info', 18) + ' 还没有评测记录，选择一个岗位开始匹配吧</div>';

  const logsHtml = d.logs.length ? d.logs.map((l) => '<div class="mini-log"><span class="mini-log-time">' + esc(fmtClock(l.ts)) + '</span>' +
    actorBadge(l.actor) + '<span class="mini-log-action">' + esc(l.action) + '</span></div>').join('')
    : '<div class="empty-inline">' + ic('info', 18) + ' 暂无日志</div>';

  const content = hero + '<div class="kpi-grid">' + kpiHtml + '</div>' +
    '<div class="dash-grid"><section class="card"><div class="card-head"><div><h3>岗位匹配概览</h3><p class="card-sub">各岗位平均分与当前排名第一的候选人</p></div>' +
    '<a class="link-more" href="#/jobs">管理岗位 ' + ic('arrowRight', 14) + '</a></div><div class="job-rows">' + jobRows + '</div></section>' +
    '<section class="card pipeline-card"><div class="card-head"><div><h3>多智能体流水线</h3><p class="card-sub">单次匹配由主控依次调度 5 类子智能体</p></div>' +
    '<span class="badge ai">' + ic('zap', 12) + '离线引擎</span></div><div class="pipeline">' + stepsHtml + '</div>' +
    '<div class="pipe-tags"><span class="tag-soft">BM25 字二元组检索</span><span class="tag-soft">结构化 + 引用可追溯校验</span><span class="tag-soft">失败自动重试 ≤ 2 次</span></div></section></div>' +
    '<div class="dash-grid dash-grid-even"><section class="card"><div class="card-head"><div><h3>最近评测</h3><p class="card-sub">按最近更新时间排序</p></div>' +
    '<a class="link-more" href="#/match">查看全部 ' + ic('arrowRight', 14) + '</a></div><div class="recent-list">' + recentHtml + '</div></section>' +
    '<section class="card"><div class="card-head"><div><h3>最新运行日志</h3><p class="card-sub">智能体 / 工具 / 人工操作</p></div>' +
    '<a class="link-more" href="#/logs">全部日志 ' + ic('arrowRight', 14) + '</a></div><div class="mini-logs">' + logsHtml + '</div></section></div>';

  mountApp(layoutHtml({ view: 'dashboard', title: VIEW_META.dashboard.title, sub: VIEW_META.dashboard.sub, content }));
}

/* ============================== 岗位管理 ============================== */
function renderJobs() {
  const jobs = state.jobs;
  let grid;
  if (!jobs.length) {
    grid = '<div class="card">' + emptyState('briefcase', '还没有岗位', '粘贴一份岗位说明（JD），系统会自动抽取画像并生成 4 条评分标准写入知识库。', '<button type="button" class="btn primary" data-action="new-job">' + ic('plus', 16) + ' 新建岗位</button>') + '</div>';
  } else {
    grid = '<div class="job-grid">' + jobs.map((j) => {
      const mustChips = j.must.map((s) => '<span class="chip">' + esc(s) + '</span>').join('') || '<span class="muted">未设置</span>';
      const niceChips = j.nice.length ? j.nice.map((s) => '<span class="chip nice">' + esc(s) + '</span>').join('') : '<span class="muted">未设置</span>';
      const desc = (j.text || '').replace(/\s+/g, ' ').slice(0, 96);
      return '<article class="job-card">' +
        '<div class="job-card-head"><div class="job-logo">' + ic('briefcase', 20) + '</div>' +
        '<div class="job-head-main"><h3>' + esc(j.title) + '</h3>' +
        '<div class="job-meta">' + ic('pin', 13) + esc(j.city || '不限') + '<span class="dot-sep">·</span>' + esc(j.min_degree) + '及以上<span class="dot-sep">·</span>' + j.min_years + ' 年经验</div></div>' +
        '<div class="job-avg-box"><div class="job-avg-num">' + (j.avg_score === null ? '—' : j.avg_score) + '</div><div class="job-avg-cap">平均分</div></div></div>' +
        '<div class="job-section"><span class="tag-label">硬性</span><div class="chip-row">' + mustChips + '</div></div>' +
        '<div class="job-section"><span class="tag-label nice">加分</span><div class="chip-row">' + niceChips + '</div></div>' +
        '<p class="job-desc">' + esc(desc) + (j.text && j.text.length > 96 ? '…' : '') + '</p>' +
        '<div class="job-stats"><span>' + ic('users', 14) + ' 已评测 ' + j.eval_count + ' 人</span>' +
        (j.top_name ? '<span>' + ic('star', 14) + ' 最高 ' + j.top_score + ' 分 · ' + esc(j.top_name) + '</span>' : '<span>尚未评测</span>') + '</div>' +
        '<div class="job-actions"><a class="btn primary sm" href="#/match/' + encodeURIComponent(j.id) + '">' + ic('sparkles', 15) + ' 查看排行</a>' +
        '<button type="button" class="btn ghost sm" data-action="edit-job" data-id="' + esc(j.id) + '">' + ic('edit', 14) + ' 编辑</button>' +
        '<button type="button" class="btn ghost sm danger-text" data-action="del-job" data-id="' + esc(j.id) + '">' + ic('trash', 14) + ' 删除</button></div></article>';
    }).join('') + '</div>';
  }
  const content = '<div class="page-toolbar"><div class="page-toolbar-info"><span class="pill-count">共 ' + jobs.length + ' 个岗位</span><span class="muted">修改岗位画像会同步重写该岗位的 4 条知识库评分标准</span></div>' +
    '<button type="button" class="btn primary" data-action="new-job">' + ic('plus', 16) + ' 新建岗位</button></div>' + grid;
  mountApp(layoutHtml({ view: 'jobs', title: VIEW_META.jobs.title, sub: VIEW_META.jobs.sub, content }));
}

function createTagInput(container, initial) {
  let tags = (initial || []).slice();
  container.innerHTML = '';
  container.classList.add('tag-box');
  const chipsWrap = document.createElement('span');
  chipsWrap.className = 'tag-chips';
  const input = document.createElement('input');
  input.className = 'tag-field';
  input.placeholder = '输入后按回车或逗号添加';
  input.autocomplete = 'off';
  container.appendChild(chipsWrap);
  container.appendChild(input);

  function paint() {
    chipsWrap.innerHTML = tags.map((t, i) => '<span class="tag-chip"><span>' + esc(t) + '</span><button type="button" data-i="' + i + '" aria-label="移除">×</button></span>').join('');
  }
  function add(text) {
    String(text || '').split(/[,，、;；\n]+/).forEach((raw) => {
      const t = raw.trim();
      if (t && t.length <= 24 && tags.indexOf(t) < 0) tags.push(t);
    });
    paint();
  }
  chipsWrap.addEventListener('click', (e) => {
    const btn = e.target.closest('button[data-i]');
    if (btn) {
      tags.splice(Number(btn.dataset.i), 1);
      paint();
      input.focus();
    } else {
      input.focus();
    }
  });
  input.addEventListener('keydown', (e) => {
    if (e.isComposing) return;
    if (e.key === 'Enter' || e.key === ',' || e.key === '，') {
      e.preventDefault();
      if (input.value.trim()) { add(input.value); input.value = ''; }
      else if (e.key === 'Enter') { /* 允许空回车 */ }
    } else if (e.key === 'Backspace' && !input.value && tags.length) {
      tags.pop();
      paint();
    }
  });
  input.addEventListener('blur', () => {
    if (input.value.trim()) { add(input.value); input.value = ''; }
  });
  container.addEventListener('click', (e) => { if (e.target === container || e.target === chipsWrap) input.focus(); });
  paint();
  return {
    getTags() { if (input.value.trim()) { add(input.value); input.value = ''; } return tags.slice(); },
    setTags(arr) { tags = []; add((arr || []).join(',')); }
  };
}

function openJobModal(job) {
  const editing = !!job;
  const body = '<div class="job-editor">' +
    '<div class="editor-left"><div class="field-head"><label class="field-label" for="jd-text">岗位说明 JD</label><span class="hint">粘贴完整 JD，或先点“智能解析画像”</span></div>' +
    '<textarea id="jd-text" class="jd-textarea" placeholder="示例：&#10;岗位名称：后端开发工程师（Java 方向）&#10;工作地点：成都&#10;任职要求：&#10;1. 本科及以上学历，2 年以上工作经验；&#10;2. 精通 Java、Spring Boot、MySQL、Redis；&#10;3. 熟悉微服务架构，有 Kafka、Docker 使用经验者优先。">' + esc(editing ? job.text : '') + '</textarea>' +
    '<div class="editor-tools"><button type="button" class="btn soft sm" data-action="extract-profile">' + ic('sparkles', 15) + ' 智能解析画像</button><span class="hint" id="extract-hint">自动填充右侧字段，仍可手动修改</span></div></div>' +
    '<div class="editor-right"><div class="grid-2">' +
    '<label class="field"><span class="field-label">岗位名称</span><input id="jd-title" type="text" maxlength="40" placeholder="如：后端开发工程师" value="' + esc(editing ? job.title : '') + '"></label>' +
    '<label class="field"><span class="field-label">工作城市</span><input id="jd-city" type="text" maxlength="20" placeholder="如：成都" value="' + esc(editing ? job.city : '') + '"></label>' +
    '<label class="field"><span class="field-label">最低学历</span><div class="select-wrap"><select id="jd-degree">' + DEGREE_OPTIONS_HTML(editing ? job.min_degree : '本科') + '</select>' + ic('chevronDown', 16, 'select-chevron') + '</div></label>' +
    '<label class="field"><span class="field-label">最低工作年限（年）</span><input id="jd-years" type="number" min="0" max="30" value="' + (editing ? job.min_years : 0) + '"></label>' +
    '</div><div class="field"><div class="field-head"><span class="field-label">硬性技能</span><span class="hint">回车 / 逗号添加</span></div><div id="must-tags"></div></div>' +
    '<div class="field"><div class="field-head"><span class="field-label">加分技能</span><span class="hint">选填，没有可留空</span></div><div id="nice-tags"></div></div>' +
    '<div class="note-box">' + ic('shield', 16) + '<span>保存后自动生成 4 条评分标准（硬性 0.55 / 加分 0.20 / 经验 0.15 / 学历 0.10）写入岗位知识库' + (editing ? '；修改岗位会清空该岗位已有评测结果。' : '。') + '</span></div></div></div>';
  openModal({
    title: editing ? '编辑岗位' : '新建岗位',
    subtitle: '系统自动抽取岗位画像，确认或微调后保存生效',
    wide: true,
    body,
    footer: '<button type="button" class="btn ghost" data-close-modal>取消</button><button type="button" class="btn primary" id="btn-save-job">' + ic('check', 16) + (editing ? ' 保存修改' : ' 创建岗位') + '</button>',
    onMount(root) {
      const mustInput = createTagInput(root.querySelector('#must-tags'), editing ? job.must : []);
      const niceInput = createTagInput(root.querySelector('#nice-tags'), editing ? job.nice : []);
      root.querySelector('[data-action="extract-profile"]').addEventListener('click', async (e) => {
        const btn = e.currentTarget;
        const text = root.querySelector('#jd-text').value.trim();
        if (text.length < 10) { toast('请先粘贴岗位说明（至少 10 个字）', 'error'); return; }
        setLoading(btn, '解析中…');
        try {
          const res = await api('/jobs/extract', { method: 'POST', body: { text } });
          const p = res.profile;
          root.querySelector('#jd-title').value = p.title || '';
          root.querySelector('#jd-city').value = p.city || '';
          root.querySelector('#jd-degree').value = p.min_degree || '本科';
          root.querySelector('#jd-years').value = p.min_years || 0;
          mustInput.setTags(p.must || []);
          niceInput.setTags(p.nice || []);
          root.querySelector('#extract-hint').textContent = '已抽取：硬性 ' + (p.must || []).length + ' 项、加分 ' + (p.nice || []).length + ' 项，可继续手动调整';
          toast('岗位画像解析完成，请核对右侧字段', 'success');
        } catch (err) {
          toast(err.message, 'error');
        } finally {
          clearLoading(btn);
        }
      });
      root.querySelector('#btn-save-job').addEventListener('click', async (e) => {
        const btn = e.currentTarget;
        const payload = {
          title: root.querySelector('#jd-title').value.trim(),
          city: root.querySelector('#jd-city').value.trim(),
          min_degree: root.querySelector('#jd-degree').value,
          min_years: Number(root.querySelector('#jd-years').value || 0),
          must: mustInput.getTags(),
          nice: niceInput.getTags(),
          text: root.querySelector('#jd-text').value.trim()
        };
        if (!payload.text || payload.text.length < 10) { toast('请粘贴完整的岗位说明（至少 10 个字）', 'error'); return; }
        if (!payload.title) { toast('请填写岗位名称', 'error'); return; }
        if (!payload.must.length) { toast('硬性技能至少填写 1 项，可先点击“智能解析画像”', 'error'); return; }
        setLoading(btn, editing ? '保存中…' : '创建中…');
        try {
          if (editing) {
            const res = await api('/jobs/' + encodeURIComponent(job.id), { method: 'PUT', body: payload });
            closeModal();
            toast(res.cleared_evaluations ? ('岗位已更新，原有 ' + res.cleared_evaluations + ' 条评测已清空，请重新匹配') : '岗位已更新，评分标准已重写', 'success');
          } else {
            const res = await api('/jobs', { method: 'POST', body: payload });
            closeModal();
            toast('岗位已创建，并生成 4 条评分标准写入知识库', 'success');
            state.selectedJobId = res.job.id;
          }
          if (state.view === 'jobs') navigate(); else location.hash = '#/jobs';
        } catch (err) {
          toast(err.message, 'error');
          clearLoading(btn);
        }
      });
    }
  });
}
function DEGREE_OPTIONS_HTML(selected) {
  return ['专科', '本科', '硕士', '博士'].map((d) => '<option value="' + d + '"' + (d === selected ? ' selected' : '') + '>' + d + '</option>').join('');
}

/* ============================== 简历库 ============================== */
const SAMPLE_RESUME = '姓名：林晓舟\n性别：女\n电话：13800009999\n邮箱：linxz@example.com\n学历：本科\n毕业院校：重庆邮电大学\n专业：软件工程\n毕业时间：2022年6月\n工作经验：3年\n期望城市：成都\n技能：Java、Spring Boot、MySQL、Redis、Docker';

function renderResumes() {
  const list = state.resumes;
  const rows = list.map((r) => {
    const f = r.fields || {};
    const skills = f.skills || [];
    const hay = [r.name, r.id, f.degree, f.school, f.major, f.city, (skills || []).join(' ')].join(' ').toLowerCase();
    return '<tr class="clickable-row" data-action="view-resume" data-id="' + esc(r.id) + '" data-search="' + esc(hay) + '">' +
      '<td><div class="person">' + avatar(r.name || r.id, 36) + '<div><div class="person-name">' + esc(r.name || '未命名') + '</div>' +
      '<div class="person-id">' + esc(r.id) + ' · ' + (r.status === '已解析' ? '已解析' : '<span class="status-warn">待补全</span>') + '</div></div></div></td>' +
      '<td><div class="edu-line"><span class="deg-badge">' + esc(f.degree || '—') + '</span><span class="edu-school">' + esc(f.school || '—') + '</span></div><div class="cell-sub">' + esc(f.major || '—') + '</div></td>' +
      '<td class="nowrap">' + esc(f.grad_date || '—') + '</td>' +
      '<td class="nowrap">' + (f.years === null || f.years === undefined ? '—' : f.years + ' 年') + '</td>' +
      '<td class="nowrap">' + esc(f.city || '—') + '</td>' +
      '<td><div class="chip-row">' + (skills.slice(0, 4).map((s) => '<span class="chip sm">' + esc(s) + '</span>').join('') || '<span class="muted">—</span>') + (skills.length > 4 ? '<span class="chip sm more">+' + (skills.length - 4) + '</span>' : '') + '</div></td>' +
      '<td class="td-actions"><button type="button" class="icon-btn" title="查看" data-action="view-resume" data-id="' + esc(r.id) + '">' + ic('eye', 17) + '</button>' +
      '<button type="button" class="icon-btn" title="编辑" data-action="edit-resume" data-id="' + esc(r.id) + '">' + ic('edit', 17) + '</button>' +
      '<button type="button" class="icon-btn danger" title="删除" data-action="del-resume" data-id="' + esc(r.id) + '">' + ic('trash', 17) + '</button></td></tr>';
  }).join('');

  const parsed = list.filter((r) => r.status === '已解析').length;
  const table = list.length ? '<div class="table-wrap"><table class="data-table resume-table"><thead><tr><th>候选人</th><th>学历 / 院校</th><th>毕业时间</th><th>工作年限</th><th>期望城市</th><th>技能</th><th class="th-actions">操作</th></tr></thead><tbody id="resume-tbody">' + rows + '</tbody></table></div>'
    : emptyState('file', '简历库为空', '添加一份简历（粘贴文本或上传 .txt / .md / .docx），系统会自动解析字段。', '<button type="button" class="btn primary" data-action="add-resume">' + ic('plus', 16) + ' 添加简历</button>');

  const content = '<div class="page-toolbar"><div class="page-toolbar-info"><span class="pill-count" id="resume-count">共 ' + list.length + ' 份简历 · 已解析 ' + parsed + ' 份</span>' +
    '<div class="search-box"><span class="search-ic">' + ic('search', 16) + '</span><input type="text" id="resume-search" placeholder="搜索姓名、院校、专业、技能…" value="' + esc(state.resumeQuery) + '"></div></div>' +
    '<button type="button" class="btn primary" data-action="add-resume">' + ic('plus', 16) + ' 添加简历</button></div>' +
    '<div class="card table-card">' + table + '</div>';

  mountApp(layoutHtml({ view: 'resumes', title: VIEW_META.resumes.title, sub: VIEW_META.resumes.sub, content }));

  const search = document.getElementById('resume-search');
  if (search) {
    const apply = () => {
      const q = search.value.trim().toLowerCase();
      state.resumeQuery = search.value;
      let shown = 0;
      $$('#resume-tbody tr').forEach((tr) => {
        const hit = !q || (tr.dataset.search || '').indexOf(q) >= 0;
        tr.style.display = hit ? '' : 'none';
        if (hit) shown += 1;
      });
      const countEl = document.getElementById('resume-count');
      if (countEl) countEl.textContent = q ? ('筛选出 ' + shown + ' / ' + list.length + ' 份简历') : ('共 ' + list.length + ' 份简历 · 已解析 ' + parsed + ' 份');
    };
    search.addEventListener('input', apply);
    if (state.resumeQuery) apply();
  }
}

function openResumeViewModal(r) {
  const f = r.fields || {};
  const fieldsHtml = [
    ['姓名', f.name], ['学历', f.degree], ['毕业院校', f.school], ['专业', f.major],
    ['毕业时间', f.grad_date], ['工作年限', f.years === null || f.years === undefined ? null : f.years + ' 年'],
    ['期望城市', f.city], ['简历编号', r.id]
  ].map((it) => '<div class="info-cell"><div class="info-label">' + esc(it[0]) + '</div><div class="info-value">' + esc(it[1] === null || it[1] === undefined || it[1] === '' ? '—' : it[1]) + '</div></div>').join('');
  const skills = (f.skills || []).map((s) => '<span class="chip">' + esc(s) + '</span>').join('') || '<span class="muted">—</span>';
  openModal({
    title: r.name || '候选人简历',
    subtitle: '简历编号 ' + r.id + ' · 解析状态：' + r.status + ' · 入库时间 ' + r.created_at,
    wide: true,
    body: '<div class="info-grid">' + fieldsHtml + '</div>' +
      '<div class="detail-block"><div class="block-title">技能列表</div><div class="chip-row">' + skills + '</div></div>' +
      '<div class="detail-block"><div class="block-title">简历原文</div><pre class="resume-fulltext">' + esc(r.text) + '</pre></div>',
    footer: '<button type="button" class="btn ghost danger-text" id="resume-modal-del">' + ic('trash', 15) + ' 删除简历</button>' +
      '<span class="flex-spacer"></span><button type="button" class="btn ghost" data-close-modal>关闭</button>' +
      '<button type="button" class="btn primary" id="resume-modal-edit">' + ic('edit', 15) + ' 编辑简历</button>',
    onMount(root) {
      root.querySelector('#resume-modal-edit').addEventListener('click', () => { closeModal(); openResumeEditModal(r); });
      root.querySelector('#resume-modal-del').addEventListener('click', () => { closeModal(); askDeleteResume(r); });
    }
  });
}

function openResumeAddModal() {
  openModal({
    title: '添加简历',
    subtitle: '上传文件或粘贴文本，系统自动解析 8 个结构化字段',
    wide: true,
    body: '<div class="upload-box" id="upload-box"><div class="upload-icon">' + ic('upload', 24) + '</div>' +
      '<div class="upload-title">上传简历文件</div><div class="upload-desc">支持 .txt、.md、.docx，拖拽到此处或点击选择</div>' +
      '<input type="file" id="resume-file" accept=".txt,.md,.docx,.markdown" hidden></div>' +
      '<div class="or-divider"><span>或直接粘贴简历文本</span></div>' +
      '<div class="field-head"><label class="field-label" for="resume-text">简历文本</label><button type="button" class="link-btn" data-action="fill-sample">填入示例简历</button></div>' +
      '<textarea id="resume-text" class="resume-textarea" placeholder="示例：&#10;姓名：李想&#10;学历：本科&#10;毕业院校：四川大学&#10;专业：软件工程&#10;毕业时间：2022年6月&#10;工作经验：2年&#10;期望城市：成都&#10;技能：Java、Spring Boot、MySQL、Redis"></textarea>',
    footer: '<button type="button" class="btn ghost" data-close-modal>取消</button><button type="button" class="btn primary" id="btn-save-resume">' + ic('sparkles', 16) + ' 解析并保存</button>',
    onMount(root) {
      const fileInput = root.querySelector('#resume-file');
      const box = root.querySelector('#upload-box');
      const textarea = root.querySelector('#resume-text');
      const saveBtn = root.querySelector('#btn-save-resume');

      async function importFile(file) {
        if (!file) return;
        box.classList.add('dragging');
        clearLoading(saveBtn);
        setLoading(saveBtn, '正在解析文件…');
        try {
          const b64 = await new Promise((resolve, reject) => {
            const fr = new FileReader();
            fr.onload = () => resolve(String(fr.result).split(',')[1] || '');
            fr.onerror = () => reject(new Error('读取文件失败'));
            fr.readAsDataURL(file);
          });
          const res = await api('/resumes/import', { method: 'POST', body: { filename: file.name, content_base64: b64 } });
          closeModal();
          const name = res.resume.fields.name || res.resume.name;
          toast('已导入并解析「' + name + '」' + (res.warnings.length ? '（' + res.warnings[0] + '）' : '，8 个字段全部识别'), res.warnings.length ? 'info' : 'success');
          navigate();
        } catch (err) {
          toast(err.message, 'error');
          clearLoading(saveBtn);
        } finally {
          box.classList.remove('dragging');
        }
      }

      box.addEventListener('click', () => fileInput.click());
      fileInput.addEventListener('change', () => { if (fileInput.files[0]) importFile(fileInput.files[0]); });
      box.addEventListener('dragover', (e) => { e.preventDefault(); box.classList.add('dragging'); });
      box.addEventListener('dragleave', () => box.classList.remove('dragging'));
      box.addEventListener('drop', (e) => { e.preventDefault(); box.classList.remove('dragging'); if (e.dataTransfer.files[0]) importFile(e.dataTransfer.files[0]); });

      saveBtn.addEventListener('click', async () => {
        const text = textarea.value.trim();
        if (text.length < 15) { toast('请粘贴完整的简历文本（至少 15 个字）', 'error'); return; }
        setLoading(saveBtn, '解析中…');
        try {
          const res = await api('/resumes', { method: 'POST', body: { text } });
          closeModal();
          const name = res.resume.fields.name || res.resume.name;
          toast('已解析并保存「' + name + '」' + (res.warnings.length ? '（' + res.warnings[0] + '）' : '，8 个字段全部识别'), res.warnings.length ? 'info' : 'success');
          navigate();
        } catch (err) {
          toast(err.message, 'error');
          clearLoading(saveBtn);
        }
      });
    }
  });
}

function openResumeEditModal(r) {
  openModal({
    title: '编辑简历',
    subtitle: '修改文本后重新解析 8 个字段；该简历已有的评测结果将被清空，需要重新匹配',
    wide: true,
    body: '<label class="field-label" for="resume-edit-text">简历文本</label><textarea id="resume-edit-text" class="resume-textarea tall">' + esc(r.text) + '</textarea>',
    footer: '<button type="button" class="btn ghost" data-close-modal>取消</button><button type="button" class="btn primary" id="btn-update-resume">' + ic('check', 16) + ' 重新解析并保存</button>',
    onMount(root) {
      const btn = root.querySelector('#btn-update-resume');
      btn.addEventListener('click', async () => {
        const text = root.querySelector('#resume-edit-text').value.trim();
        if (text.length < 15) { toast('简历文本过短（至少 15 个字）', 'error'); return; }
        setLoading(btn, '保存中…');
        try {
          const res = await api('/resumes/' + encodeURIComponent(r.id), { method: 'PUT', body: { text } });
          closeModal();
          toast('简历已更新并重新解析' + (res.cleared_evaluations ? '，已清空 ' + res.cleared_evaluations + ' 条旧评测' : '') + (res.warnings.length ? '（' + res.warnings[0] + '）' : ''), 'success');
          if (state.view === 'resumes') navigate(); else location.hash = '#/resumes';
        } catch (err) {
          toast(err.message, 'error');
          clearLoading(btn);
        }
      });
    }
  });
}

function askDeleteResume(r) {
  confirmDialog({
    title: '删除简历',
    message: '确定删除候选人「' + (r.name || r.id) + '」（' + r.id + '）吗？其评测结果与修改记录也会一并删除，且无法恢复。',
    confirmText: '删除简历',
    onConfirm: async () => {
      try {
        await api('/resumes/' + encodeURIComponent(r.id), { method: 'DELETE' });
        toast('已删除简历 ' + r.id, 'success');
        if (state.view === 'resumes') navigate(); else location.hash = '#/resumes';
      } catch (err) { toast(err.message, 'error'); }
    }
  });
}

/* ============================== 智能匹配：排行 ============================== */
const CRITERIA = ['硬性技能', '加分技能', '工作经验', '学历门槛'];

function renderMatch() {
  const jobs = state.jobs;
  if (!jobs.length) {
    mountApp(layoutHtml({ view: 'match', title: VIEW_META.match.title, sub: VIEW_META.match.sub, content: '<div class="card">' + emptyState('briefcase', '还没有岗位', '智能匹配需要一个岗位作为依据，请先创建岗位。', '<a class="btn primary sm" href="#/jobs">去创建岗位</a>') + '</div>' }));
    return;
  }
  const r = state.ranking;
  const job = r ? r.job : jobs.find((j) => j.id === state.selectedJobId) || jobs[0];
  const options = jobs.map((j) => '<option value="' + esc(j.id) + '"' + (j.id === job.id ? ' selected' : '') + '>' + esc(j.title) + '</option>').join('');

  const matchBar = '<div class="card match-bar"><div class="match-left">' +
    '<div class="select-block"><div class="field-mini">当前岗位</div><div class="select-wrap wide"><select id="match-job">' + options + '</select>' + ic('chevronDown', 16, 'select-chevron') + '</div></div>' +
    '<div class="match-job-meta"><div class="match-job-title">' + esc(job.title) + '<span class="badge city">' + ic('pin', 12) + esc(job.city || '不限') + '</span></div>' +
    '<div class="job-row-sub">' + esc(job.min_degree) + '及以上 · ' + job.min_years + ' 年经验 · 硬性 ' + job.must.length + ' 项 / 加分 ' + job.nice.length + ' 项</div>' +
    '<div class="chip-row tight">' + job.must.slice(0, 6).map((s) => '<span class="chip sm">' + esc(s) + '</span>').join('') + '</div></div></div>' +
    '<div class="match-actions"><button type="button" class="btn primary" id="btn-run-match" data-action="run-match">' + ic('refresh', 16) + ' 对全部简历重新匹配</button></div></div>';

  let main;
  if (!r || !r.rows.length) {
    main = '<div class="card">' + emptyState('sparkles', '这个岗位还没有评测结果', '点击“对全部简历重新匹配”，5 类子智能体会为简历库中的每份简历生成带证据的匹配评价。', '<button type="button" class="btn primary" data-action="run-match">' + ic('sparkles', 16) + ' 开始智能匹配</button>') + '</div>';
  } else {
    const stats = r.stats;
    const lastUpdate = r.rows.map((x) => x.updated_at || '').sort().pop();
    const statHtml = '<div class="rank-stats">' +
      '<div class="rank-stat"><div class="rs-val">' + stats.count + '</div><div class="rs-label">参与评测</div></div>' +
      '<div class="rank-stat"><div class="rs-val">' + (stats.avg_score === null ? '—' : stats.avg_score) + '</div><div class="rs-label">平均分</div></div>' +
      '<div class="rank-stat"><div class="rs-val">' + (stats.top_score === null ? '—' : stats.top_score) + '</div><div class="rs-label">最高分</div></div>' +
      '<div class="rank-stat"><div class="rs-val">' + (stats.citation_rate === null ? '—' : fmtPct(stats.citation_rate)) + '</div><div class="rs-label">证据可核验率</div></div></div>';

    const rowsHtml = r.rows.map((row) => {
      const tone = scoreTone(row.score);
      const critCells = CRITERIA.map((name) => {
        const it = row.items.find((x) => x.criterion === name);
        if (!it) return '<td class="crit-td"><span class="muted">—</span></td>';
        const t = scoreTone(it.score);
        return '<td class="crit-td"><div class="mini-score"><span style="color:' + t.color + '">' + it.score.toFixed(0) + '</span>' +
          '<div class="mini-bar"><i style="width:' + Math.max(2, Math.min(100, it.score)) + '%;background:' + t.color + '"></i></div></div></td>';
      }).join('');
      const rankCls = row.rank <= 3 ? ' rank-' + row.rank : '';
      return '<tr class="clickable-row rank-row" data-goto="#/match/' + encodeURIComponent(r.job.id) + '/' + row.id + '">' +
        '<td><div class="rank-badge' + rankCls + '">' + row.rank + '</div></td>' +
        '<td><div class="person">' + avatar(row.name, 38) + '<div><div class="person-name">' + esc(row.name) + ' ' + (row.manual ? '<span class="badge manual">人工复核</span>' : '') + '</div>' +
        '<div class="person-id">' + esc(row.degree || '—') + ' · ' + esc(row.school || '—') + ' · ' + (row.years === null || row.years === undefined ? '—' : row.years + ' 年') + '</div></div></div></td>' +
        '<td><div class="score-cell"><span class="score-num" style="color:' + tone.color + '">' + row.score.toFixed(1) + '</span>' +
        '<div class="score-bar"><i style="width:' + Math.max(2, Math.min(100, row.score)) + '%;background:' + tone.color + '"></i></div></div></td>' +
        critCells +
        '<td class="td-actions"><span class="row-link">查看详情 ' + ic('chevronRight', 15) + '</span></td></tr>';
    }).join('');

    main = '<div class="card rank-card"><div class="rank-head"><div><h3>匹配排行</h3><p class="card-sub">按综合得分降序 · 更新于 ' + fmtTime(lastUpdate) + ' · 点击任意一行查看评分依据</p></div>' + statHtml + '</div>' +
      '<div class="table-wrap"><table class="data-table rank-table"><thead><tr><th class="th-rank">排名</th><th>候选人</th><th>综合得分</th>' +
      CRITERIA.map((c) => '<th class="th-crit">' + c + '</th>').join('') + '<th class="th-actions"></th></tr></thead><tbody>' + rowsHtml + '</tbody></table></div>' +
      '<div class="rank-foot">' + ic('shield', 14) + ' 每条评分均附简历原文与知识库条目引用，可点击任意候选人进入详情查看或人工复核改分</div></div>';
  }

  mountApp(layoutHtml({ view: 'match', title: VIEW_META.match.title, sub: VIEW_META.match.sub, content: matchBar + main }));

  const sel = document.getElementById('match-job');
  if (sel) sel.addEventListener('change', () => { state.selectedJobId = sel.value; location.hash = '#/match/' + encodeURIComponent(sel.value); });
}

async function runMatch(btn) {
  const jobId = state.selectedJobId || (state.jobs[0] && state.jobs[0].id);
  if (!jobId) return;
  setLoading(btn, '多智能体运行中…');
  try {
    const [res] = await Promise.all([
      api('/match', { method: 'POST', body: { job_id: jobId } }),
      sleep(700)
    ]);
    state.ranking = res;
    state.selectedJobId = jobId;
    renderMatch();
    toast('已完成 ' + res.ran + ' 份简历评测，流水线耗时 ' + fmtMs(res.elapsed_ms), 'success');
  } catch (err) {
    toast(err.message, 'error');
    clearLoading(btn);
  }
}

/* ============================== 智能匹配：评价详情 ============================== */
function renderBreadcrumb(jobId) {
  return '<a class="back-link" href="#/match/' + encodeURIComponent(jobId) + '">' + ic('arrowLeft', 16) + ' 返回「' + esc((state.ranking && state.ranking.job && state.ranking.job.title) || '岗位') + '」排行</a>';
}

function renderEvalDetail() {
  const d = state.detail;
  if (!d) { navigate(); return; }
  const ev = d.evaluation, out = ev.output, meta = ev.meta, job = d.job, res = d.resume, edits = d.edits, kbMap = d.kb_map || {};
  const f = out.fields || {};
  const tone = scoreTone(ev.score);
  const jobId = ev.job_id;

  const header = '<div class="eval-hero card">' +
    '<div class="eval-hero-left">' + avatar(f.name || res.name, 64) +
    '<div class="eval-hero-main"><div class="eval-name-line"><h2>' + esc(f.name || res.name) + '</h2>' +
    (ev.manual ? '<span class="badge manual">' + ic('edit', 12) + ' 含人工复核调整</span>' : '') +
    '<span class="badge ' + tone.cls + '">' + tone.label + '</span></div>' +
    '<div class="eval-job-line">应聘岗位：<b>' + esc(job ? job.title : '—') + '</b>' + (job && job.city ? '<span class="badge city">' + ic('pin', 12) + esc(job.city) + '</span>' : '') + '</div>' +
    '<div class="eval-facts">' +
    '<span>' + ic('cap', 14) + esc(f.degree || '—') + ' · ' + esc(f.school || '—') + ' · ' + esc(f.major || '—') + '</span>' +
    '<span>' + ic('clock', 14) + (f.years === null || f.years === undefined ? '—' : f.years + ' 年工作经验') + '</span>' +
    '<span>' + ic('pin', 14) + '期望城市 ' + esc(f.city || '—') + '</span>' +
    '<span>' + ic('file', 14) + '简历 ' + esc(res.id) + ' · 评价 #' + ev.id + '</span></div>' +
    '<div class="eval-skills">' + (f.skills || []).map((s) => '<span class="chip sm">' + esc(s) + '</span>').join('') + '</div>' +
    '</div></div>' +
    '<div class="eval-hero-right"><div class="score-ring-box">' + scoreRing(ev.score, 112) + '<div class="score-ring-caption">综合评价得分</div></div>' +
    '<div class="eval-hero-actions"><a class="btn primary sm" href="/api/evaluations/' + ev.id + '/export?format=md" download>' + ic('download', 15) + ' 导出评审报告</a>' +
    '<button type="button" class="btn ghost sm" data-action="reload-detail">' + ic('refresh', 14) + ' 刷新</button></div></div></div>' +
    '<div class="eval-meta-strip"><span>' + ic('shield', 14) + ' 引用可核验 ' + meta.citations_valid + ' / ' + meta.citations_total + ' 条</span>' +
    '<span>' + ic('checkCircle', 14) + ' 首次校验' + (meta.first_pass_valid ? '通过' : '未通过') + ' · 重试 ' + meta.retries + ' 次</span>' +
    '<span>' + ic('clock', 14) + ' 最近更新 ' + fmtTime(ev.updated_at) + '</span>' +
    '<span>' + ic('book', 14) + ' 命中知识库 ' + (meta.kb_used || []).length + ' 条</span></div>';

  const itemsHtml = out.match_items.map((it, idx) => {
    const t = scoreTone(it.score);
    const adjusted = !!it.manual_adjusted;
    const sysScore = it.system_score === undefined ? it.score : it.system_score;
    const cits = (it.citations || []).map((c) => {
      if (c.source === 'resume') {
        return '<div class="cite resume-cite"><div class="cite-label">' + ic('file', 14) + ' 简历原文</div>' +
          '<div class="cite-quote"><mark>' + esc(c.quote).replace(/\n/g, '<br>') + '</mark></div></div>';
      }
      const doc = kbMap[c.id];
      return '<button type="button" class="cite kb-cite" data-action="open-doc" data-id="' + esc(c.id) + '">' +
        '<div class="cite-label">' + ic('book', 14) + ' 知识库条目</div><div class="cite-title">' + esc(doc ? doc.title : c.id) + '</div><div class="cite-id">' + esc(c.id) + '</div></button>';
    }).join('');
    return '<div class="criterion-card" data-crit="' + idx + '">' +
      '<div class="crit-head"><div class="crit-title-wrap"><span class="crit-index">0' + (idx + 1) + '</span><h4>' + esc(it.criterion) + '</h4>' +
      '<span class="weight-pill">权重 ' + (it.weight * 100).toFixed(0) + '%</span>' + (adjusted ? '<span class="badge manual">人工已调整</span>' : '') + '</div>' +
      '<div class="crit-score-wrap"><span class="crit-score" style="color:' + t.color + '">' + it.score.toFixed(0) + '</span><span class="crit-unit">/ 100</span></div></div>' +
      '<div class="progress"><div class="progress-bar" style="width:' + Math.max(1, Math.min(100, it.score)) + '%;background:' + t.color + '"></div></div>' +
      '<p class="crit-rationale">' + esc(it.rationale) + '</p>' +
      '<div class="crit-cites">' + cits + '</div>' +
      '<div class="crit-foot">' + (adjusted
        ? '<span class="manual-flag">' + ic('edit', 13) + ' 系统原始分 ' + Number(sysScore).toFixed(0) + ' → 当前 ' + it.score.toFixed(0) + ' 分</span>'
        : '<span class="foot-hint">' + ic('shield', 13) + ' 评分依据可在上方简历原文与知识库条目中核验</span>') +
      '<button type="button" class="btn ghost sm" data-action="edit-score" data-idx="' + idx + '">' + ic('edit', 14) + ' 人工复核改分</button></div>' +
      '<div class="score-editor" id="score-editor-' + idx + '" hidden>' +
      '<div class="score-editor-row"><label class="se-field"><span>调整后分数（0–100）</span><input type="number" id="score-input-' + idx + '" min="0" max="100" step="0.5" value="' + it.score + '"></label>' +
      '<label class="se-field grow"><span>修改理由（必填，将写入修改记录）</span><input type="text" id="reason-input-' + idx + '" maxlength="200" placeholder="例如：候选人有 2 年微服务项目经验，技能栏未列出但项目经历可佐证"></label>' +
      '<label class="se-field narrow"><span>操作人</span><input type="text" id="operator-input-' + idx + '" maxlength="20" value="招聘专员"></label></div>' +
      '<div class="score-editor-actions"><span class="hint">修改后会按权重重算总分，并保留修改前后分数、理由、操作人与时间</span>' +
      '<button type="button" class="btn ghost sm" data-action="cancel-score" data-idx="' + idx + '">取消</button>' +
      '<button type="button" class="btn primary sm" data-action="save-score" data-idx="' + idx + '">' + ic('check', 14) + ' 保存修改</button></div></div></div>';
  }).join('');

  const questions = (out.interview_questions || []).length
    ? out.interview_questions.map((q, i) => {
      const qc = (q.citations || []).map((c) => {
        if (c.source === 'kb') {
          const doc = kbMap[c.id];
          return '<button type="button" class="q-cite kb" data-action="open-doc" data-id="' + esc(c.id) + '">' + ic('book', 13) + ' ' + esc(doc ? doc.title : c.id) + '</button>';
        }
        const quote = String(c.quote || '').replace(/\n/g, ' / ');
        return '<span class="q-cite resume">' + ic('file', 13) + ' “' + esc(quote.length > 46 ? quote.slice(0, 46) + '…' : quote) + '”</span>';
      }).join('');
      return '<div class="question-item"><div class="q-num">Q' + (i + 1) + '</div><div class="q-body"><p class="q-text">' + esc(q.question) + '</p><div class="q-cites">' + qc + '</div></div></div>';
    }).join('')
    : '<div class="empty-inline">' + ic('info', 18) + ' 所有评分维度均达到要求，未生成追问</div>';

  const citeList = (out.citations || []).map((c) => {
    if (c.source === 'resume') {
      const q = String(c.quote || '');
      return '<div class="side-cite resume"><div class="side-cite-label">' + ic('file', 13) + ' 简历原文</div><div class="side-cite-quote">' + esc(q.length > 90 ? q.slice(0, 90) + '…' : q) + '</div></div>';
    }
    const doc = kbMap[c.id];
    return '<button type="button" class="side-cite kb" data-action="open-doc" data-id="' + esc(c.id) + '"><div class="side-cite-label">' + ic('book', 13) + ' 知识库条目</div><div class="side-cite-title">' + esc(doc ? doc.title : c.id) + '</div></button>';
  }).join('');

  const editsHtml = edits.length ? '<div class="edit-timeline">' + edits.slice().reverse().map((e) => '<div class="edit-item"><div class="edit-dot"></div><div class="edit-body">' +
    '<div class="edit-line"><b>' + esc(e.criterion) + '</b><span class="score-old">' + Number(e.old_score).toFixed(0) + '</span><span class="edit-arrow">→</span><span class="score-new">' + Number(e.new_score).toFixed(0) + '</span></div>' +
    '<div class="edit-total">总分 ' + Number(e.old_total).toFixed(2) + ' → ' + Number(e.new_total).toFixed(2) + '</div>' +
    '<div class="edit-reason">' + esc(e.reason) + '</div><div class="edit-meta">' + esc(e.operator) + ' · ' + esc(e.created_at) + '</div></div></div>').join('') + '</div>'
    : '<div class="empty-inline small">' + ic('shield', 17) + ' 暂无人工改分记录，当前为系统原始评分</div>';

  const content = renderBreadcrumb(jobId) + header +
    '<div class="eval-grid"><div class="eval-main">' +
    '<section class="card"><div class="card-head"><div><h3>评价综述</h3><p class="card-sub">由综合评价智能体汇总生成，人工改分后自动重算</p></div>' + ic('sparkles', 18, 'head-ic') + '</div>' +
    '<p class="summary-text">' + esc(out.summary) + '</p>' +
    '<div class="review-note"><div class="field-head"><label class="field-label" for="review-note">复核意见</label><span class="hint">将随评审报告一起导出</span></div>' +
    '<textarea id="review-note" rows="2" placeholder="填写复核意见，例如：建议进入二面，重点核实微服务项目的实际承担范围…">' + esc(ev.review_note || '') + '</textarea>' +
    '<div class="review-note-foot"><span class="hint" id="note-saved-hint">' + (ev.review_note ? '已保存的复核意见' : '尚未填写复核意见') + '</span><button type="button" class="btn ghost sm" data-action="save-note">' + ic('check', 14) + ' 保存复核意见</button></div></div></section>' +
    '<section class="card"><div class="card-head"><div><h3>分项评分与证据</h3><p class="card-sub">共 ' + out.match_items.length + ' 个维度，每条评分均可追溯</p></div><span class="tag-soft">权重合计 ' + (out.match_items.reduce((a, x) => a + x.weight, 0)).toFixed(2) + '</span></div>' +
    '<div class="criteria-list">' + itemsHtml + '</div></section>' +
    '<section class="card"><div class="card-head"><div><h3>面试追问题</h3><p class="card-sub">按“权重 × 失分”排序，优先追问最值得核实的短板维度</p></div><span class="badge soft">' + (out.interview_questions || []).length + ' 道</span></div>' +
    '<div class="question-list">' + questions + '</div></section>' +
    '</div><aside class="eval-side">' +
    '<section class="card"><div class="card-head"><div><h3>证据引用</h3><p class="card-sub">共 ' + (out.citations || []).length + ' 条，全部可核验</p></div></div><div class="side-cites">' + citeList + '</div></section>' +
    '<section class="card"><div class="card-head"><div><h3>人工修改记录</h3><p class="card-sub">' + edits.length + ' 次修改 · 完整率 100%</p></div></div>' + editsHtml + '</section>' +
    '<section class="card side-tip"><div class="side-tip-title">' + ic('info', 16) + ' 评分说明</div><p>综合得分 = Σ（分项得分 × 权重）。系统评分由知识库中的评分标准计算，人工复核改分后按同一公式重算，并保留修改前后分值、理由、操作人与时间。</p></section>' +
    '</aside></div>';

  mountApp(layoutHtml({ view: 'match', active: 'match', title: '评价详情', sub: '查看分项评分、证据引用与面试追问题，可人工复核改分', content }));
}

/* ============================== 知识库 ============================== */
function renderKb() {
  const data = state.kb || { docs: [], total: 0, available: 0, query: '' };
  const query = state.kbQuery || '';
  const examples = ['硬性技能 评分标准 权重', '学历门槛 评分标准', '工作经验 评分标准', '通用能力模型', '面试提问'];
  let docs = data.docs || [];
  if (state.kbFilter === 'generic') docs = docs.filter((d) => !d.job_id);
  if (state.kbFilter === 'job') docs = docs.filter((d) => !!d.job_id);
  const maxScore = docs.reduce((m, d) => Math.max(m, d.score || 0), 0) || 1;

  const cards = docs.length ? docs.map((d) => {
    const pct = d.score ? Math.max(8, Math.round((d.score / maxScore) * 100)) : null;
    return '<article class="kb-card"><div class="kb-card-head"><div class="kb-icon ' + (d.job_id ? 'job' : 'generic') + '">' + ic(d.job_id ? 'briefcase' : 'book', 18) + '</div>' +
      '<div class="kb-head-main"><h4>' + esc(d.title) + '</h4><div class="kb-meta"><span class="badge ' + (d.job_id ? 'soft' : 'generic') + '">' + esc(d.kind) + '</span>' + (d.job_title ? '<span class="kb-job">' + esc(d.job_title) + '</span>' : '') + '<code class="kb-id">' + esc(d.id) + '</code></div></div>' +
      (d.score !== null && d.score !== undefined ? '<div class="kb-score"><span class="kb-score-num">' + Number(d.score).toFixed(2) + '</span><span class="kb-score-label">BM25</span></div>' : '') + '</div>' +
      '<p class="kb-text">' + esc(d.text) + '</p>' +
      (pct !== null ? '<div class="kb-relevance"><div class="kb-relevance-bar"><i style="width:' + pct + '%"></i></div><span>相关度</span></div>' : '') + '</article>';
  }).join('') : emptyState('search', '没有找到相关内容', '换一个关键词试试，或清空检索词查看全部知识库条目。', '<button type="button" class="btn ghost sm" data-action="kb-clear">清空检索</button>');

  const content = '<section class="kb-hero"><div class="kb-hero-text"><div class="hero-eyebrow light">KNOWLEDGE BASE</div><h2>岗位知识库</h2><p>评分标准、通用能力模型与技能词表是 RAG 的依据来源；输入任意问题即可看到 BM25 的真实检索结果与相关度。</p></div>' +
    '<div class="kb-search"><span class="search-ic">' + ic('search', 18) + '</span><input type="text" id="kb-query" value="' + esc(query) + '" placeholder="搜索知识库，例如：硬性技能 权重、学历门槛…"><button type="button" class="btn light" data-action="kb-search">检索</button></div>' +
    '<div class="kb-examples"><span>试试：</span>' + examples.map((e) => '<button type="button" class="kb-example" data-action="kb-example" data-q="' + esc(e) + '">' + esc(e) + '</button>').join('') + '</div></section>' +
    '<div class="kb-toolbar"><div class="tabs"><button type="button" class="tab' + (state.kbFilter === 'all' ? ' active' : '') + '" data-action="kb-filter" data-filter="all">全部 <span>' + (data.docs || []).length + '</span></button>' +
    '<button type="button" class="tab' + (state.kbFilter === 'generic' ? ' active' : '') + '" data-action="kb-filter" data-filter="generic">通用知识</button>' +
    '<button type="button" class="tab' + (state.kbFilter === 'job' ? ' active' : '') + '" data-action="kb-filter" data-filter="job">岗位评分标准</button></div>' +
    '<div class="kb-summary">' + (query ? '检索“' + esc(query) + '”命中 ' + (data.total || 0) + ' 条' : '知识库共 ' + (data.available || 0) + ' 条') + '</div></div>' +
    '<div class="kb-grid">' + cards + '</div>';

  mountApp(layoutHtml({ view: 'kb', title: VIEW_META.kb.title, sub: VIEW_META.kb.sub, content }));

  const input = document.getElementById('kb-query');
  if (input) input.addEventListener('keydown', (e) => { if (e.key === 'Enter') { e.preventDefault(); doKbSearch(input.value); } });
}

function doKbSearch(value) {
  state.kbQuery = (value || '').trim();
  navigate();
}

/* ============================== 运行日志 ============================== */
function renderLogs() {
  const data = state.logsData || { logs: [], total: 0 };
  const groups = [['', '全部'], ['agent', '智能体'], ['tool', '工具调用'], ['human', '人工复核'], ['system', '系统']];
  const tabs = groups.map((g) => '<button type="button" class="tab' + (state.logGroup === g[0] ? ' active' : '') + '" data-action="log-group" data-group="' + g[0] + '">' + g[1] + '</button>').join('');

  const rows = data.logs.length ? data.logs.map((l) => '<div class="log-row ' + (l.status === 'error' ? 'error' : '') + '">' +
    '<div class="log-time"><div class="log-clock">' + esc(fmtClock(l.ts)) + '</div><div class="log-date">' + esc((l.ts || '').slice(5, 10)) + '</div></div>' +
    '<div class="log-actor">' + actorBadge(l.actor) + '</div>' +
    '<div class="log-main"><div class="log-action">' + esc(l.action) + '</div><div class="log-detail">' + esc(l.detail) + '</div></div>' +
    '<div class="log-dur">' + (l.duration_ms === null || l.duration_ms === undefined ? '' : fmtMs(Number(l.duration_ms))) + '</div></div>').join('')
    : emptyState('activity', '暂无日志', '运行一次智能匹配或人工复核后，这里会出现详细的调用记录。');

  const content = '<div class="card log-card"><div class="log-toolbar"><div class="tabs">' + tabs + '</div>' +
    '<div class="log-toolbar-right"><span class="hint">共 ' + data.total + ' 条记录' + (data.total > data.logs.length ? '，显示最新 ' + data.logs.length + ' 条' : '') + '</span>' +
    '<button type="button" class="btn ghost sm" data-action="refresh-logs">' + ic('refresh', 14) + ' 刷新</button></div></div>' +
    '<div class="log-list">' + rows + '</div></div>';

  mountApp(layoutHtml({ view: 'logs', title: VIEW_META.logs.title, sub: VIEW_META.logs.sub, content }));
}

/* ============================== 文档弹窗 ============================== */
function openDocModal(docId) {
  const d = state.detail;
  const doc = d && d.kb_map ? d.kb_map[docId] : null;
  if (!doc) { toast('未找到该知识库条目', 'error'); return; }
  openModal({
    title: doc.title || docId,
    subtitle: '知识库条目 · ' + docId + (doc.job_id ? ' · 岗位专属评分标准' : ' · 通用知识'),
    body: '<div class="doc-detail"><div class="doc-quote-mark">' + ic('book', 20) + '</div><p class="doc-text">' + esc(doc.text) + '</p>' +
      '<div class="note-box">' + ic('shield', 16) + '<span>该条目由人岗匹配智能体通过 BM25 检索命中，并作为评分与追问的依据写入引用。</span></div></div>',
    footer: '<button type="button" class="btn primary" data-close-modal>知道了</button>',
    focus: false
  });
}

/* ============================== 交互动作 ============================== */
async function handleAction(action, el, event) {
  if (action === 'new-job') { openJobModal(null); return; }
  if (action === 'edit-job') {
    const job = state.jobs.find((j) => j.id === el.dataset.id);
    if (job) openJobModal(job);
    return;
  }
  if (action === 'del-job') {
    const job = state.jobs.find((j) => j.id === el.dataset.id);
    if (!job) return;
    confirmDialog({
      title: '删除岗位',
      message: '确定删除岗位「' + job.title + '」吗？该岗位的 ' + job.eval_count + ' 条评测结果与 4 条岗位评分标准会一并删除，且无法恢复。',
      confirmText: '删除岗位',
      onConfirm: async () => {
        try {
          await api('/jobs/' + encodeURIComponent(job.id), { method: 'DELETE' });
          toast('已删除岗位「' + job.title + '」', 'success');
          if (state.selectedJobId === job.id) state.selectedJobId = null;
          if (state.view === 'jobs') navigate(); else location.hash = '#/jobs';
        } catch (err) { toast(err.message, 'error'); }
      }
    });
    return;
  }
  if (action === 'add-resume') { openResumeAddModal(); return; }
  if (action === 'view-resume') {
    const r = state.resumes.find((x) => x.id === el.dataset.id);
    if (r) openResumeViewModal(r);
    return;
  }
  if (action === 'edit-resume') {
    const r = state.resumes.find((x) => x.id === el.dataset.id);
    if (r) openResumeEditModal(r);
    return;
  }
  if (action === 'del-resume') {
    const r = state.resumes.find((x) => x.id === el.dataset.id);
    if (r) askDeleteResume(r);
    return;
  }
  if (action === 'fill-sample') {
    const ta = document.querySelector('#resume-text');
    if (ta) { ta.value = SAMPLE_RESUME; ta.focus(); toast('已填入示例简历，可直接点击“解析并保存”', 'info'); }
    return;
  }
  if (action === 'run-match') { await runMatch(el); return; }
  if (action === 'edit-score') {
    const idx = el.dataset.idx;
    const box = document.getElementById('score-editor-' + idx);
    if (!box) return;
    box.hidden = false;
    el.style.display = 'none';
    const inp = document.getElementById('score-input-' + idx);
    if (inp) { inp.focus(); inp.select(); }
    return;
  }
  if (action === 'cancel-score') {
    const idx = el.dataset.idx;
    const box = document.getElementById('score-editor-' + idx);
    if (box) box.hidden = true;
    const btns = document.querySelectorAll('[data-action="edit-score"][data-idx="' + idx + '"]');
    btns.forEach((b) => { b.style.display = ''; });
    return;
  }
  if (action === 'save-score') {
    const idx = el.dataset.idx;
    const scoreRaw = document.getElementById('score-input-' + idx).value;
    const reason = document.getElementById('reason-input-' + idx).value.trim();
    const operator = document.getElementById('operator-input-' + idx).value.trim() || '招聘专员';
    const score = Number(scoreRaw);
    if (scoreRaw === '' || Number.isNaN(score) || score < 0 || score > 100) { toast('请输入 0～100 之间的分数', 'error'); return; }
    if (reason.length < 2) { toast('请填写修改理由（至少 2 个字）', 'error'); return; }
    const eid = state.detail.evaluation.id;
    setLoading(el, '保存中…');
    try {
      const newDetail = await api('/evaluations/' + eid + '/items/' + idx, { method: 'PATCH', body: { score: score, reason: reason, operator: operator } });
      state.detail = newDetail;
      state.ranking = await api('/ranking?job_id=' + encodeURIComponent(newDetail.evaluation.job_id));
      const y = window.scrollY;
      renderEvalDetail();
      window.scrollTo(0, y);
      toast('评分修改已保存，并写入人工修改记录', 'success');
    } catch (err) {
      toast(err.message, 'error');
      clearLoading(el);
    }
    return;
  }
  if (action === 'save-note') {
    const ta = document.getElementById('review-note');
    if (!ta) return;
    setLoading(el, '保存中…');
    try {
      const newDetail = await api('/evaluations/' + state.detail.evaluation.id, { method: 'PATCH', body: { review_note: ta.value } });
      state.detail = newDetail;
      const hint = document.getElementById('note-saved-hint');
      if (hint) hint.textContent = '已保存的复核意见 · ' + fmtTime(newDetail.evaluation.updated_at);
      toast('复核意见已保存', 'success');
      clearLoading(el);
    } catch (err) {
      toast(err.message, 'error');
      clearLoading(el);
    }
    return;
  }
  if (action === 'reload-detail') {
    try {
      const eid = state.detail.evaluation.id;
      state.detail = await api('/evaluations/' + eid);
      state.ranking = await api('/ranking?job_id=' + encodeURIComponent(state.detail.evaluation.job_id));
      const y = window.scrollY;
      renderEvalDetail();
      window.scrollTo(0, y);
      toast('已刷新最新数据', 'info');
    } catch (err) { toast(err.message, 'error'); }
    return;
  }
  if (action === 'open-doc') { openDocModal(el.dataset.id); return; }
  if (action === 'kb-search') {
    const input = document.getElementById('kb-query');
    doKbSearch(input ? input.value : '');
    return;
  }
  if (action === 'kb-example') {
    doKbSearch(el.dataset.q || '');
    return;
  }
  if (action === 'kb-filter') {
    state.kbFilter = el.dataset.filter || 'all';
    renderKb();
    return;
  }
  if (action === 'kb-clear') {
    state.kbQuery = '';
    state.kbFilter = 'all';
    navigate();
    return;
  }
  if (action === 'log-group') {
    state.logGroup = el.dataset.group || '';
    const data = await loadLogs();
    if (data) renderLogs();
    return;
  }
  if (action === 'refresh-logs') {
    const btn = el;
    setLoading(btn, '刷新中…');
    try {
      state.logsData = await api('/logs?limit=150&group=' + encodeURIComponent(state.logGroup || ''));
      renderLogs();
      toast('日志已刷新', 'info');
    } catch (err) { toast(err.message, 'error'); clearLoading(btn); }
    return;
  }
  if (action === 'retry') { navigate(); return; }
}

async function loadLogs() {
  try {
    state.logsData = await api('/logs?limit=150&group=' + encodeURIComponent(state.logGroup || ''));
    return state.logsData;
  } catch (err) { toast(err.message, 'error'); return null; }
}

/* ============================== 路由 ============================== */
let navSeq = 0;

async function navigate() {
  const seq = ++navSeq;
  const raw = (location.hash || '#/dashboard').replace(/^#\/?/, '');
  const parts = raw.split('/').filter(Boolean);
  const view = ['dashboard', 'jobs', 'resumes', 'match', 'kb', 'logs'].indexOf(parts[0]) >= 0 ? parts[0] : 'dashboard';
  state.view = view;
  closeModal();
  renderLoading(view);
  try {
    if (view === 'dashboard') {
      const d = await api('/dashboard');
      if (seq !== navSeq) return;
      state.dashboard = d;
      state.jobs = d.jobs;
      renderDashboard();
    } else if (view === 'jobs') {
      const data = await api('/jobs');
      if (seq !== navSeq) return;
      state.jobs = data.jobs;
      renderJobs();
    } else if (view === 'resumes') {
      const data = await api('/resumes');
      if (seq !== navSeq) return;
      state.resumes = data.resumes;
      renderResumes();
    } else if (view === 'match') {
      const jobsData = await api('/jobs');
      if (seq !== navSeq) return;
      state.jobs = jobsData.jobs;
      let jobId = parts[1] || state.selectedJobId || (state.jobs[0] && state.jobs[0].id);
      if (!jobId) { state.ranking = null; state.detail = null; renderMatch(); return; }
      state.selectedJobId = jobId;
      const ranking = await api('/ranking?job_id=' + encodeURIComponent(jobId));
      if (seq !== navSeq) return;
      state.ranking = ranking;
      if (parts[2]) {
        const detail = await api('/evaluations/' + encodeURIComponent(parts[2]));
        if (seq !== navSeq) return;
        state.detail = detail;
        state.selectedJobId = detail.evaluation.job_id;
        if (detail.evaluation.job_id !== jobId) {
          state.ranking = await api('/ranking?job_id=' + encodeURIComponent(detail.evaluation.job_id));
          if (seq !== navSeq) return;
        }
        renderEvalDetail();
      } else {
        state.detail = null;
        renderMatch();
      }
    } else if (view === 'kb') {
      const qs = state.kbQuery ? ('?q=' + encodeURIComponent(state.kbQuery)) : '';
      const data = await api('/kb' + qs);
      if (seq !== navSeq) return;
      state.kb = data;
      renderKb();
    } else if (view === 'logs') {
      const data = await api('/logs?limit=150&group=' + encodeURIComponent(state.logGroup || ''));
      if (seq !== navSeq) return;
      state.logsData = data;
      renderLogs();
    }
  } catch (err) {
    if (seq === navSeq) renderError(err);
  }
  window.scrollTo(0, 0);
}

/* ============================== 全局事件 ============================== */
document.addEventListener('click', (e) => {
  const closeBtn = e.target.closest('[data-close-modal]');
  if (closeBtn) { closeModal(); return; }
  const actionEl = e.target.closest('[data-action]');
  if (actionEl) {
    const isRow = actionEl.matches('tr[data-action]');
    if (isRow && e.target.closest('button, a')) return;
    handleAction(actionEl.dataset.action, actionEl, e);
    return;
  }
  const gotoEl = e.target.closest('[data-goto]');
  if (gotoEl) {
    location.hash = gotoEl.dataset.goto;
    return;
  }
});

document.addEventListener('keydown', (e) => {
  if (e.key === 'Escape') closeModal();
});

window.addEventListener('hashchange', () => navigate());
window.addEventListener('DOMContentLoaded', () => {
  if (!location.hash) location.hash = '#/dashboard';
  else navigate();
});
