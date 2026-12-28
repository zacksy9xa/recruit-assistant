// 界面冒烟测试与截图：检查各视图能否正常渲染、关键交互是否可用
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
const logs = [];

const browser = await chromium.launch({
  executablePath: process.env.CHROME_PATH || '/Applications/Google Chrome.app/Contents/MacOS/Google Chrome',
  headless: true
});
const ctx = await browser.newContext({ viewport: { width: 1440, height: 960 }, deviceScaleFactor: 1 });
const page = await ctx.newPage();
page.setDefaultTimeout(9000);
page.on('pageerror', (e) => errors.push('pageerror: ' + e.message));
page.on('console', (m) => { if (m.type() === 'error') errors.push('console: ' + m.text()); });
page.on('response', (r) => { if (r.status() >= 400) errors.push('http ' + r.status() + ' ' + r.url()); });

async function shot(name, fullPage = true) {
  await page.waitForTimeout(350);
  await page.evaluate(() => { const t = document.getElementById('toast-root'); if (t) t.innerHTML = ''; });
  await page.screenshot({ path: path.join(SHOTS, name), fullPage });
}

async function go(hash) {
  await page.goto(BASE + '/#' + hash, { waitUntil: 'domcontentloaded' });
  await page.waitForTimeout(500);
}

const steps = [];
async function step(name, fn) {
  console.log('[step] ' + name);
  try {
    await fn();
    steps.push({ name, ok: true });
  } catch (e) {
    steps.push({ name, ok: false, error: e.message });
    errors.push('STEP ' + name + ': ' + e.message);
  }
}

await step('dashboard', async () => {
  await go('/dashboard');
  await page.waitForSelector('.hero');
  const kpis = await page.locator('.kpi-card').count();
  if (kpis !== 4) throw new Error('kpi count=' + kpis);
  await shot('01-dashboard.png');
});

await step('jobs', async () => {
  await go('/jobs');
  await page.waitForSelector('.job-card');
  const n = await page.locator('.job-card').count();
  if (n !== 3) throw new Error('job cards=' + n);
  await shot('02-jobs.png');
});

await step('job modal open + extract', async () => {
  await page.locator('[data-action="new-job"]').first().click();
  await page.waitForSelector('.modal-panel');
  await page.fill('#jd-text', '招聘：资深后端工程师（上海）\n工作地点：上海\n任职要求：\n1. 硕士及以上学历，4年以上工作经验；\n2. 精通 Go、Docker、Kubernetes，熟悉 MySQL；\n3. 有 Kafka、微服务架构经验者优先。');
  await page.locator('[data-action="extract-profile"]').click();
  await page.waitForFunction(() => document.querySelector('#jd-title').value.length > 0, null, { timeout: 8000 });
  const title = await page.inputValue('#jd-title');
  const must = await page.locator('#must-tags .tag-chip').allTextContents();
  if (!title.includes('资深后端工程师')) throw new Error('title=' + title);
  logs.push('extracted title=' + title + ' must=' + must.join(','));
  await shot('03-job-modal.png', false);
  await page.locator('[data-close-modal]').last().click();
});

await step('resumes', async () => {
  await go('/resumes');
  await page.waitForSelector('#resume-tbody tr');
  const n = await page.locator('#resume-tbody tr').count();
  if (n !== 20) throw new Error('resume rows=' + n);
  await shot('04-resumes.png');
});

await step('resume view modal', async () => {
  await page.locator('#resume-tbody tr').first().click();
  await page.waitForSelector('.modal-panel');
  await shot('05-resume-modal.png', false);
  await page.locator('[data-close-modal]').last().click();
});

await step('resume add modal', async () => {
  await page.locator('[data-action="add-resume"]').first().click();
  await page.waitForSelector('.modal-panel');
  await page.locator('[data-action="fill-sample"]').click();
  await shot('06-resume-add.png', false);
  await page.locator('[data-close-modal]').last().click();
});

await step('match ranking', async () => {
  await go('/match/jd-backend');
  await page.waitForSelector('.rank-row');
  const n = await page.locator('.rank-row').count();
  if (n !== 20) throw new Error('rank rows=' + n);
  await shot('07-match.png');
});

await step('evaluation detail', async () => {
  await page.locator('.rank-row').first().click();
  await page.waitForSelector('.eval-hero');
  await page.waitForSelector('.criterion-card');
  const crit = await page.locator('.criterion-card').count();
  if (crit !== 4) throw new Error('criteria=' + crit);
  await shot('08-eval-detail-top.png', false);
  await page.evaluate(() => window.scrollTo(0, 0));
  await shot('08-eval-detail.png');
});

await step('score edit inline open', async () => {
  await page.locator('[data-action="edit-score"]').nth(1).click();
  await page.waitForSelector('#score-editor-1:not([hidden])');
  await shot('09-score-editor.png', false);
});

await step('kb view + search', async () => {
  await go('/kb');
  await page.waitForSelector('.kb-card');
  await page.fill('#kb-query', '学历门槛 评分标准');
  await page.locator('[data-action="kb-search"]').click();
  await page.waitForFunction(() => { const el = document.querySelector('.kb-summary'); return !!el && el.textContent.includes('命中'); }, null, { timeout: 8000 });
  await shot('10-kb-search.png');
});

await step('logs', async () => {
  await go('/logs');
  await page.waitForSelector('.log-row');
  await shot('11-logs.png');
});

await step('mobile dashboard', async () => {
  await page.setViewportSize({ width: 390, height: 844 });
  await go('/dashboard');
  await page.waitForSelector('.hero');
  await shot('12-mobile-dashboard.png');
  await page.setViewportSize({ width: 1440, height: 960 });
});

await browser.close();

console.log(JSON.stringify({ steps, errors, logs, shots: fs.readdirSync(SHOTS).sort() }, null, 2));
if (errors.length || steps.some((s) => !s.ok)) process.exit(1);
