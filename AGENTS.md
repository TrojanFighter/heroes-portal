# AGENTS.md — 英雄传说书阁

接手先读 [MAINTENANCE.md](MAINTENANCE.md) 和 [RELEASE.md](RELEASE.md)。

**作者决定**　书稿库私有，书阁公开。这里提供人物、案例、处境匹配及获准试读的书籍内容。书稿库合并不触发发布。旧的每周同步由作者决定停用，禁止恢复、手动触发或向本站添加私库凭据。

使用 build_release.py 读取单独批准的公开包。旧 build.py、整库快照和历史交接中的同步办法仅供查阅。虚构样稿仅供本地验收。不得把 public/ 整体发布。接手先核实分支、工作区与线上版本，获授权后才能推送或部署。部署后核对实际内容和旧网址，不能只看 HTTP 状态码。

**铁律**：
- 所有 href/src 必须带 `SITE_BASE` 前缀逻辑——Pages 挂在 `/heroes-portal/` 子路径。根绝对链接裸写 = 线上 404（2026-11 修过 router JS 数据的同类 bug）。检查：`grep -o 'href="/[^"]*"' dist/index.html` 应全部以 `/heroes-portal/` 开头
- 手机窄屏（320–390px）是验收硬指标：导航横滑、表格 `overflow-x`、无横向溢出（scrollWidth ≤ innerWidth）
- 验收方法和清单见 `skills/game-site-production.md` 与本仓库 `qa/` 的历史报告——新验收报告追加到 `qa/`，命名 `browser-qa-<date>.md`
- 图片用生成式木刻藏书票风（纸色 #f2ecdc + 墨 #2b2417 + 朱红 #9e3b2d，无文字），webp 进 `assets/`，命名 `ch-NN`/`pf-<stem>`/`lr-NN`/`band-*`，新版只使用明确列入构建的素材

**书稿编辑工作**：去书稿仓库，规程在 `skills/heroes-editorial-cycle.md` + 书稿仓库自己的 AGENTS.md/EDITORIAL-GATE。按书稿库交接信箱分工。推送与发布均须另获授权。

## 不要做的事

- 不手改 gh-pages 分支
- 不把书稿内容复制进本仓库（内容是渲染出来的）
- 不引入框架/构建链——Python + markdown-it-py就是全部依赖，保持如此
- 不为"好看"牺牲内容真实性：书稿原文渲染逐字，不润色
