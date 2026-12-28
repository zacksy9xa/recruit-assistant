#!/usr/bin/env node
// 把 packaging/icon.html 渲染成 1024×1024 透明 PNG，再拼出 macOS AppIcon.icns。
// 依赖 playwright-core + 本机 Chrome（与 tests 中的加载方式一致）；找不到时给出提示退出。
import { execFileSync } from 'node:child_process'
import { existsSync, mkdirSync, rmSync, writeFileSync } from 'node:fs'
import { createRequire } from 'node:module'
import { dirname, join, resolve } from 'node:path'
import { fileURLToPath, pathToFileURL } from 'node:url'

const __dirname = dirname(fileURLToPath(import.meta.url))
const require = createRequire(import.meta.url)

function loadPlaywright() {
  for (const p of ['playwright-core', 'playwright', resolve(__dirname, '../../ai-game-generator/prototype/node_modules/playwright-core')]) {
    try { return require(p) } catch { /* 继续尝试 */ }
  }
  throw new Error('未找到 playwright-core，请先在 recruit-assistant 或 ai-game-generator/prototype 下安装')
}

const chromePath = process.env.CHROME_PATH || '/Applications/Google Chrome.app/Contents/MacOS/Google Chrome'
const { chromium } = loadPlaywright()
const browser = await chromium.launch({ executablePath: chromePath, headless: true })
const page = await browser.newPage({ viewport: { width: 1024, height: 1024 }, deviceScaleFactor: 1 })
await page.goto(pathToFileURL(join(__dirname, 'icon.html')).href, { waitUntil: 'load' })
await page.evaluate(() => document.fonts && document.fonts.ready)
await page.waitForTimeout(300)
const png1024 = join(__dirname, 'icon-1024.png')
await page.screenshot({ path: png1024, omitBackground: true, clip: { x: 0, y: 0, width: 1024, height: 1024 } })
await browser.close()
console.log('渲染完成：', png1024)

// 生成 iconset：sips 缩放 + iconutil 打包
const iconset = join(__dirname, 'AppIcon.iconset')
rmSync(iconset, { recursive: true, force: true })
mkdirSync(iconset, { recursive: true })
const variants = [
  ['icon_16x16.png', 16], ['icon_16x16@2x.png', 32],
  ['icon_32x32.png', 32], ['icon_32x32@2x.png', 64],
  ['icon_128x128.png', 128], ['icon_128x128@2x.png', 256],
  ['icon_256x256.png', 256], ['icon_256x256@2x.png', 512],
  ['icon_512x512.png', 512], ['icon_512x512@2x.png', 1024],
]
for (const [name, size] of variants) {
  execFileSync('sips', ['-z', String(size), String(size), png1024, '--out', join(iconset, name)], { stdio: 'ignore' })
}
const icns = join(__dirname, 'AppIcon.icns')
execFileSync('iconutil', ['-c', 'icns', iconset, '-o', icns])
rmSync(iconset, { recursive: true, force: true })
console.log('已生成：', icns)
if (!existsSync(icns)) { console.error('icns 生成失败'); process.exit(1) }
