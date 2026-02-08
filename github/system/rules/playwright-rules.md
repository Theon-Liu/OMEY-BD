# Playwright 使用规则

## 核心原则：单实例复用

- **禁止重复打开浏览器**：整个任务过程中只启动一个浏览器实例，通过 cookie 保持登录状态复用
- **`npx playwright open` 不可控**：该命令启动的浏览器无法通过代码操作（无法截图、点击、提取文本），仅适合让用户手动浏览。需要自动化操作时必须用脚本 `chromium.launch()`
- **登录状态保存**：首次登录后立即用 `ctx.cookies()` 保存 cookie 到文件，后续操作用 `ctx.addCookies()` 恢复，避免重复登录
- **`launchPersistentContext` 在 Windows 上不稳定**：容易因 profile 目录锁文件导致 `Target page, context or browser has been closed` 错误。优先使用普通 `launch()` + cookie 文件方案

## 操作流程

1. **首次**：`chromium.launch()` → 打开目标页 → 等待用户登录 → 保存 cookie → 关闭
2. **后续**：`chromium.launch()` → 加载 cookie → 操作页面 → 截图/提取文本 → 关闭
3. **cookie 失效时**：重新执行步骤 1

## 常见坑

| 问题 | 原因 | 解决 |
|------|------|------|
| 浏览器启动后立即关闭 (exit code 21) | `launchPersistentContext` profile 目录锁冲突 | 删除 profile 目录，改用普通 `launch()` |
| `readline ERR_USE_AFTER_CLOSE` | Bash 工具非交互模式不支持 stdin | 用 `waitForTimeout` 或 `waitForSelector` 代替 |
| SPA 页面 hash 路由不加载 | `goto()` 对 hash 路由可能不触发路由切换 | 先导航到主页，再通过点击元素进入目标页 |
| 每次都要重新登录 | 新浏览器实例无 cookie | 保存/加载 cookie 文件 |
