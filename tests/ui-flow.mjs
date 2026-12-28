// 交互流程测试：通过真实界面完成 新建岗位 → 智能匹配 → 人工改分 → 复核意见 → 检索 → 日志 → 添加/删除简历
import { createRequire } from 'node:module';
import path from 'node:path';
import fs from 'node:fs';
import { fileURLToPath } from 'node:url';

const __dirname = path.dirname(fileURLToPath(import.meta.url));
const require = createRequire(import.meta.url);
function loadPlaywright() {
  try { return require('playwright-core'); } catch (e) {
    const fallback = path.join(__dirname, '../../ai-game-generator/prototype/node_modules/playwright-core');
    if (fs.existsSync(fallback)) return require(fallback);
    throw new Error('缺少 playwright-core：请先 npm i -D playwright-core 或设置 NODE_PATH');
  }
}
const { chromium } = loadPlaywright();

const BASE = process.env.BASE_URL || 'http://localhost:8765';
const SHOTS = path.join(__dirname, '../report-assets/ui');
fs.mkdirSync(SHOTS, { recursive: true });

const errors = [];
const steps = [];
const browser = await chromium.launch({
  executablePath: process.env.CHROME_PATH || '/Applications/Google Chrome.app/Contents/MacOS/Google Chrome',
  headless: true
});
const ctx = await browser.newContext({ viewport: { width: 1440, height: 960 }, deviceScaleFactor: 1 });
const page = await ctx.newPage();
page.setDefaultTimeout(12000);
page.on('pageerror', (e) => errors.push('pageerror: ' + e.message));
page.on('console', (m) => { if (m.type() === 'error') errors.push('console: ' + m.text()); });
page.on('response', (r) => { if (r.status() >= 400) errors.push('http ' + r.status() + ' ' + r.url()); });

async function go(hash) {
  await page.goto(BASE + '/#' + hash, { waitUntil: 'domcontentloaded' });
  await page.waitForTimeout(600);
}
async function clearToasts() {
  await page.evaluate(() => { const t = document.getElementById('toast-root'); if (t) t.innerHTML = ''; });
}
async function step(name, fn) {
  console.log('[flow] ' + name);
  try {
    await fn();
    steps.push({ name, ok: true });
  } catch (e) {
    steps.push({ name, ok: false, error: e.message });
    errors.push('STEP ' + name + ': ' + e.message);
    try { await page.screenshot({ path: path.join(SHOTS, 'flow-fail.png') }); } catch (_) {}
  }
}

const JD = '招聘：资深后端工程师（上海）\n工作地点：上海\n任职要求：\n1. 硕士及以上学历，4年以上工作经验；\n2. 精通 Go、Docker、Kubernetes，熟悉 MySQL；\n3. 有 Kafka、微服务架构经验者优先。';
let jobId = '';

await step('新建岗位（界面操作）', async () => {
  await go('/jobs');
  await page.locator('[data-action="new-job"]').first().click();
  await page.waitForSelector('#jd-text');
  await page.fill('#jd-text', JD);
  await page.locator('[data-action="extract-profile"]').click();
  await page.waitForFunction(() => document.querySelector('#jd-title') && document.querySelector('#jd-title').value.includes('资深后端工程师'), null, { timeout: 8000 });
  const title = await page.inputValue('#jd-title');
  const tags = await page.locator('#must-tags .tag-chip').allTextContents();
  if (!tags.some((t) => t.includes('Kubernetes'))) throw new Error('标签未包含 Kubernetes: ' + tags.join(','));
  await page.locator('#btn-save-job').click();
  await page.waitForFunction(() => document.querySelectorAll('.job-card').length === 4, null, { timeout: 8000 });
  const cards = await page.locator('.job-card h3').allTextContents();
  if (!cards.some((t) => t.includes('资深后端工程师'))) throw new Error('岗位卡片未出现: ' + cards.join(','));
  const ids = await page.locator('.job-card [data-action="edit-job"]').evaluateAll((els) => els.map((e) => e.dataset.id));
  jobId = ids[ids.length - 1];
  await clearToasts();
  await page.screenshot({ path: path.join(SHOTS, '13-jobs-with-new.png'), fullPage: true });
  console.log('  created jobId=' + jobId + ' title=' + title);
});

await step('智能匹配（界面点击运行）', async () => {
  await go('/match/' + jobId);
  await page.waitForSelector('#btn-run-match');
  await page.locator('#btn-run-match').click();
  await page.waitForSelector('.rank-row', { timeout: 15000 });
  await page.waitForFunction(() => document.querySelectorAll('.rank-row').length === 20, null, { timeout: 8000 });
  const toastText = await page.locator('.toast').last().textContent().catch(() => '');
  if (!toastText.includes('完成')) throw new Error('未出现完成提示: ' + toastText);
  await clearToasts();
  await page.screenshot({ path: path.join(SHOTS, '14-match-new-job.png'), fullPage: true });
  console.log('  toast=' + toastText.trim());
});

await step('评价详情 + 人工改分（界面操作）', async () => {
  await page.locator('.rank-row').first().click();
  await page.waitForSelector('.eval-hero');
  await page.waitForSelector('.criterion-card');
  const before = await page.locator('.ring-value').first().textContent();
  await page.locator('[data-action="edit-score"]').nth(1).click();
  await page.waitForSelector('#score-editor-1:not([hidden])');
  await page.fill('#score-input-1', '60');
  await page.fill('#reason-input-1', '加分技能缺少项目佐证，人工下调');
  await page.fill('#operator-input-1', '张老师');
  await page.locator('#score-editor-1 [data-action="save-score"]').click();
  await page.waitForSelector('.manual-flag', { timeout: 8000 });
  await page.waitForFunction(() => document.querySelector('.eval-meta-strip') !== null, null, { timeout: 8000 });
  const editText = await page.locator('.edit-timeline').textContent();
  if (!editText.includes('加分技能缺少项目佐证')) throw new Error('修改记录未显示理由');
  if (!editText.includes('张老师')) throw new Error('修改记录未显示操作人');
  if (!editText.includes('100') || !editText.includes('60')) throw new Error('修改记录未显示分值变化');
  const after = await page.locator('.ring-value').first().textContent();
  if (before === after) throw new Error('总分未变化: ' + before);
  const manualBadge = await page.locator('.eval-name-line .badge.manual').count();
  if (!manualBadge) throw new Error('缺少人工复核标记');
  console.log('  ' + before + ' -> ' + after + ' 记录=' + editText.replace(/\s+/g, ' ').slice(0, 70));

  // 保存复核意见
  await page.fill('#review-note', '建议进入二面，重点核实加分技能的实际项目经验。');
  await page.locator('[data-action="save-note"]').click();
  await page.waitForFunction(() => { const h = document.getElementById('note-saved-hint'); return h && h.textContent.includes('已保存'); }, null, { timeout: 8000 });
  await clearToasts();
  await page.evaluate(() => window.scrollTo(0, 0));
  await page.waitForTimeout(300);
  await page.screenshot({ path: path.join(SHOTS, '15-eval-after-manual.png'), fullPage: true });

  // 导出链接存在
  const href = await page.locator('a.btn.primary').first().getAttribute('href');
  if (!href || !href.includes('/export')) throw new Error('导出链接异常: ' + href);
});

await step('知识库检索新岗位评分标准', async () => {
  await go('/kb');
  await page.waitForSelector('#kb-query');
  await page.fill('#kb-query', '资深后端工程师 评分标准');
  await page.locator('[data-action="kb-search"]').click();
  await page.waitForFunction(() => { const el = document.querySelector('.kb-summary'); return !!el && el.textContent.includes('命中') && document.querySelectorAll('.kb-card').length > 0; }, null, { timeout: 8000 });
  const titles = await page.locator('.kb-card h4').allTextContents();
  if (!titles.some((t) => t.includes('资深后端工程师'))) throw new Error('未检索到新岗位评分标准: ' + titles.join(' | '));
  await clearToasts();
  await page.screenshot({ path: path.join(SHOTS, '16-kb-new-job.png'), fullPage: true });
});

await step('运行日志按人工复核筛选', async () => {
  await go('/logs');
  await page.waitForSelector('.log-row');
  await page.locator('[data-action="log-group"][data-group="human"]').click();
  await page.waitForFunction(() => { const rows = document.querySelectorAll('.log-row'); return rows.length >= 2 && document.querySelector('.log-list').textContent.includes('修改评分'); }, null, { timeout: 8000 });
  const rows = await page.locator('.log-row').allTextContents();
  if (!rows.some((r) => r.includes('填写复核意见'))) throw new Error('缺少复核意见日志');
  if (!rows.some((r) => r.includes('修改评分'))) throw new Error('缺少修改评分日志');
  await clearToasts();
  await page.screenshot({ path: path.join(SHOTS, '17-logs-human.png'), fullPage: true });
});

await step('添加示例简历（界面操作）', async () => {
  await go('/resumes');
  await page.waitForSelector('#resume-tbody tr');
  await page.locator('[data-action="add-resume"]').first().click();
  await page.waitForSelector('#resume-text');
  await page.locator('[data-action="fill-sample"]').click();
  const sample = await page.inputValue('#resume-text');
  if (!sample.includes('林晓舟')) throw new Error('示例简历未填入');
  await page.locator('#btn-save-resume').click();
  await page.waitForFunction(() => document.querySelectorAll('#resume-tbody tr').length === 21, null, { timeout: 8000 });
  const firstRow = await page.locator('#resume-tbody tr').first().textContent();
  if (!firstRow.includes('林晓舟')) throw new Error('新简历未出现在列表首位: ' + firstRow.slice(0, 80));
  await clearToasts();
  await page.screenshot({ path: path.join(SHOTS, '18-resumes-added.png'), fullPage: true });
});

await step('删除测试简历（界面确认）', async () => {
  const row = page.locator('#resume-tbody tr').first();
  const rid = await row.getAttribute('data-id');
  await row.locator('[data-action="del-resume"]').click();
  await page.waitForSelector('#confirm-yes');
  await page.locator('#confirm-yes').click();
  await page.waitForFunction(() => document.querySelectorAll('#resume-tbody tr').length === 20, null, { timeout: 8000 });
  console.log('  deleted resume ' + rid);
});

await step('删除测试岗位（界面确认）', async () => {
  await go('/jobs');
  await page.waitForSelector('.job-card');
  await page.locator('.job-card [data-action="del-job"][data-id="' + jobId + '"]').click();
  await page.waitForSelector('#confirm-yes');
  await page.locator('#confirm-yes').click();
  await page.waitForFunction(() => document.querySelectorAll('.job-card').length === 3, null, { timeout: 8000 });
});

await browser.close();
console.log(JSON.stringify({ steps, errors }, null, 2));
if (errors.length || steps.some((s) => !s.ok)) process.exit(1);
