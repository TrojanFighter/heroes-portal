# AGENTS.md — 英雄传说书阁 (Heroes Portal)

任何 agent 打开本仓库：**先读 [MAINTENANCE.md](MAINTENANCE.md)**，它说明资产地图、更新流程和本地构建方法。本文件是给 agent 的开工契约。

## 这个仓库是什么

《独立游戏英雄传说》([IndieGameLegendaryHeroes](https://github.com/TrojanFighter/IndieGameLegendaryHeroes)) 的在线阅读门户。
内容是书稿仓库 **main 分支的快照**——本仓库不生产书稿内容，只负责渲染和呈现。

- `main` 分支 = 源码（`build.py` 生成器、`assets/` 插图、`data/`、`skills/`、`qa/`）
- `gh-pages` 分支 = 构建成品，**GitHub Actions 自动管理，绝不手工修改**
- 线上站：https://trojanfighter.github.io/heroes-portal/ （GitHub Pages）

## 常规任务怎么做

**内容刷新**：不需要动本仓库。书稿 PR 合并后，Actions 每周一自动重建；急就手动 Run workflow。

**修改网站**（样式/结构/功能）：
1. 改 `build.py` 或 `assets/`，push main
2. 本地验证（见 MAINTENANCE.md 构建命令）——至少构建无错 + 抽查生成 HTML
3. 手动触发 Actions 立即发布，或等周一
4. 发布后 curl 抽查线上页面真实状态，HTTP 200 不够，要核对内容片段

**铁律**：
- 所有 href/src 必须带 `SITE_BASE` 前缀逻辑——Pages 挂在 `/heroes-portal/` 子路径。根绝对链接裸写 = 线上 404（2026-11 修过 router JS 数据的同类 bug）。检查：`grep -o 'href="/[^"]*"' dist/index.html` 应全部以 `/heroes-portal/` 开头
- 手机窄屏（320–390px）是验收硬指标：导航横滑、表格 `overflow-x`、无横向溢出（scrollWidth ≤ innerWidth）
- 验收方法和清单见 `skills/game-site-production.md` 与本仓库 `qa/` 的历史报告——新验收报告追加到 `qa/`，命名 `browser-qa-<date>.md`
- 图片用生成式木刻藏书票风（纸色 #f2ecdc + 墨 #2b2417 + 朱红 #9e3b2d，无文字），webp 进 `assets/`，命名 `ch-NN`/`pf-<stem>`/`lr-NN`/`band-*`，build.py 自动拾取

**书稿编辑工作**：去书稿仓库，规程在 `skills/heroes-editorial-cycle.md` + 书稿仓库自己的 AGENTS.md/EDITORIAL-GATE。候选稿开 PR 等作者验收，永不自动合并。

## 不要做的事

- 不手改 gh-pages 分支
- 不把书稿内容复制进本仓库（内容是渲染出来的）
- 不引入框架/构建链——Python + markdown 库就是全部依赖，保持如此
- 不为"好看"牺牲内容真实性：书稿原文渲染逐字，不润色
