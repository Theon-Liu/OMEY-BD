/**
 * 刷新钉钉 alidocs cookie
 *
 * 用 Playwright 打开 alidocs.dingtalk.com，等待登录完成后导出 cookies.json。
 * read_doc.py 依赖此 cookie 文件进行 API 认证。
 *
 * 用法:
 *   node refresh_cookie.js [--headless]
 *
 * 流程:
 *   1. 加载已有 cookies（如果存在）
 *   2. 打开 alidocs 首页
 *   3. 如果未登录，等待用户扫码登录
 *   4. 登录成功后导出 cookies 到 cookies.json
 */
const { chromium } = require('playwright');
const fs = require('fs');
const path = require('path');

const SCRIPT_DIR = __dirname;
const COOKIE_FILE = path.join(SCRIPT_DIR, 'cookies.json');
const TARGET_URL = 'https://alidocs.dingtalk.com';
const HEADLESS = process.argv.includes('--headless');

(async () => {
  console.log('启动浏览器...');
  const browser = await chromium.launch({ headless: HEADLESS });
  const ctx = await browser.newContext({
    viewport: { width: 1400, height: 900 }
  });

  // 加载已有 cookies
  if (fs.existsSync(COOKIE_FILE)) {
    const cookies = JSON.parse(fs.readFileSync(COOKIE_FILE, 'utf8'));
    await ctx.addCookies(cookies);
    console.log(`已加载 ${cookies.length} 个 cookie`);
  }

  const page = await ctx.newPage();
  await page.goto(TARGET_URL, {
    waitUntil: 'domcontentloaded',
    timeout: 30000
  });

  // 检查是否需要登录
  const url = page.url();
  if (url.includes('login')) {
    console.log('需要登录，请在浏览器中扫码...');
    console.log('等待登录完成 (最长 120 秒)...');
    await page.waitForURL('**/alidocs.dingtalk.com/**', {
      timeout: 120000
    });
    console.log('登录成功!');
  } else {
    console.log('已登录，刷新 cookie...');
  }

  // 等待页面完全加载
  await page.waitForTimeout(3000);

  // 导出 cookies
  const cookies = await ctx.cookies();
  fs.writeFileSync(COOKIE_FILE, JSON.stringify(cookies, null, 2));
  console.log(`已保存 ${cookies.length} 个 cookie 到 ${COOKIE_FILE}`);

  await browser.close();
  console.log('完成');
})().catch(e => {
  console.error('错误: ' + e.message);
  process.exit(1);
});
