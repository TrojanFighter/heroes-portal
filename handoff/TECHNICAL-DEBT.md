> 历史交接。书稿已转私有，旧整库同步已主动停用。涉及同步、凭据和发布的旧建议作废，请先读[现行维护手册](../MAINTENANCE.md)。

# 技术债与隐患交接

每条含：现象 / 复现 / 涉及文件 / 建议修法。标记 Codex 发现【C】或 Devin 自知【D】。

## 会随 PR #354 合并变成实锤错误的（最优先）

### T1 首页与英文落地页数量硬编码【C 发现，已核实】
- 现象："63 个编号 Case"、"十四篇人物传记"、"7 篇章节"、"15 个可证伪命题"写死在文案里。#354 合并后真实数字是 130/122，首页立即过时。
- 复现：`grep -n '63\|十四\|七篇' build.py`
- 文件：build.py 行 475/504/505/513/522/778
- 修法：构建时从实际收集到的文件计数（`len(cases)`/`len(profs)`/`len(chaps)` 在 build 里已经有），把数字改成模板变量。这是 30 分钟的活，#354 合并前必做。

### T2 页脚指向已死的 Devin 会话【C】
- 现象：每页页脚链接 `https://app.devin.ai/sessions/fe81bbb5c74d43ffb7d98d011a5e301b`（`SESSION_URL` 常量），Devin 套餐到期后是死链。
- 文件：build.py 行 11、294
- 修法：删掉会话链接或改指 MAINTENANCE.md/本仓库。一行改动。

### T3 GEN_DATE 冻结在 2026-11-14【C】
- 现象：页脚"内容快照日期"永远是 11-14，即使每周自动重建。
- 文件：build.py 行 12
- 修法：改成构建时 `datetime.date.today().isoformat()`，或更准确——取书稿仓库 main 的 HEAD commit 日期（`git -C $SITE_SRC log -1 --format=%cs`）。后者语义更真。

## 可靠性隐患

### T4 Actions 定时任务会被 GitHub 自动暂停【D——我知道但一直没说】
- 现象：**GitHub 规则：仓库默认分支 60 天无活动，scheduled workflow 自动禁用**。heroes-portal 的 main 更新很少，而重建提交都落在 gh-pages 分支——是否算"仓库活动"我未验证过。最坏情况：几周后台自动重建悄悄停摆，没人发现。
- 修法（三选一或组合）：(a) 让 workflow 每周同时在 main 提交一个空触笔 commit（如更新 data/github.json，顺手解决 T5）；(b) 接受手动触发为主，文档明说；(c) 改成书稿仓库 push 事件触发（repository_dispatch 或把 workflow 放书稿仓库）。(a) 最省事。
- 验证方法：60 天后看 Actions 页是否有 "This scheduled workflow is disabled" 横幅。

### T5 data/github.json 无自动刷新【C】
- 现象：首页"近一个月活跃仓库/动态"永远是 2026-11-14 的快照。当时是手动 `gh api` 生成的，**没有脚本、没有自动化**。
- 修法：workflow 里加一步 `gh api users/TrojanFighter/events` 等调用重写 data/github.json 再构建（公开数据，GITHUB_TOKEN 即可）。需要先看 build.py 怎么用这份数据的字段，别改坏结构。和 T4(a) 合并做最自然。

### T6 workflow 无冒烟检查，可能发布空站【D——一直没做】
- 现象：workflow 就是"构建→强推"。如果书稿仓库目录结构变了（比如 cases/ 改名），build.py 会成功跑完但产出近乎空站，直接推上线。
- 文件：.github/workflows/rebuild.yml
- 修法：推送前加一行检查，如 `test $(find dist -name '*.html' | wc -l) -gt 400`（阈值随语料增长调整），不达标则 fail 不推。10 分钟的活，优先级高。

### T7 force-push gh-pages 抹去历史【D】
- gh-pages 每次强推，无历史可回滚。成品本来就是可再生的，风险低；但如果 Actions 出故障期间手动推过修复，下次自动重建会覆盖。知道即可，不一定要改。

## 兼容性

### T8 Windows 路径【C】
- 现状：build.py 已改为脚本相对路径 + SITE_SRC/SITE_OUT 环境变量，Windows 本地构建**应该**可行但从未实测（开发全程在 Linux）。`resolve_link` 里有 `.replace("\\","/")` 处理过反斜杠，是唯一的 Windows 兼容痕迹。
- 修法：在 Windows 跑一次 `SITE_SRC=..\book-src python build.py`，大概率能跑；若挂多半是路径拼接，不会是结构性问题。

### T9 案例地图解析依赖 cases/README.md 表格格式【D】
- 现象：atlas 页是从书稿 cases/README.md 的 Markdown 表格正则解析出来的。表格列名/顺序变了会静默产出空表或错位。
- 文件：build.py atlas 段（约行 553+）
- 修法：解析失败时至少 warn 一声；更彻底是改读 metadata/cases.json（#354 提到 v44，结构化数据源比 Markdown 表格稳）。

## 已知但决定不修的

- **pf- 题图缺省**：122 人物时代大部分人物没有 pf-*.webp——现有代码 `os.path.exists` 优雅降级（无图卡片照样渲染），不是 bug 是设计。见 DESIGN-INTENT §8 的分层设想。
- **英文覆盖薄**：机制已通，内容等译稿，不是技术债。
- **server.py 仅供本地预览**：生产是 Pages，别给它加功能。

## 验证习惯（给继任者的元规则）

这个站历史上所有真 bug（窄屏溢出、表格裁列、路由 404）都是**上线后才抓到的**——构建成功 ≠ 线上正确。改完必须：curl 线上页面核对内容片段 + 窄视口实测。`qa/browser-qa-2026-11-17.md` 是范式。
