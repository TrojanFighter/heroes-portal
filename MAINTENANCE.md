# 维护手册（无 Devin 依赖版）

这个仓库和网站**不依赖任何 Devin 基础设施**。Devin 套餐到期/取消后，一切照常运转。
本文是交接说明：每个部件在哪、怎么更新、怎么继续推进。

## 资产地图

| 东西 | 在哪 | 生命周期 |
| --- | --- | --- |
| 网站（线上） | https://trojanfighter.github.io/heroes-portal/ | GitHub Pages 托管，永久 |
| 网站源码 | 本仓库 `main` 分支：`build.py`（生成器）、`assets/`（插图）、`data/` | 永久 |
| 网站成品 | 本仓库 `gh-pages` 分支（**自动生成，勿手改**） | 每次重建覆盖 |
| 书稿内容 | [IndieGameLegendaryHeroes](https://github.com/TrojanFighter/IndieGameLegendaryHeroes) | 独立仓库 |
| 工作规程 | 本仓库 `skills/`（编辑车道 + 游戏官网制作） | 任何 agent 可用 |
| 验收记录 | 本仓库 `qa/` | 追加不覆盖 |

## 内容更新（常规）

网站内容是书稿仓库 main 分支的快照。流程：

1. 书稿仓库的 PR 合并进 main
2. 网站自动跟上：**GitHub Actions 每周一 10:23（北京时间）自动重建**；
   等不及就手动：仓库页 → Actions → Rebuild site → Run workflow
3. 重建 = 拉书稿 main → 跑 `build.py` → 推到 gh-pages → Pages 约 1–2 分钟生效

**不需要**本地装任何东西，全部在 GitHub 云端跑，公开仓库免费用量内。

## 编辑车道（书稿改写/新稿）

`skills/heroes-editorial-cycle.md` 是完整规程（事实锁 → 三遍改写 → 保真回读 → 候选 PR）。
在任何 agent 环境（本地 Codex、Claude Code、其他）里把这个文件给它，说"跑一期编辑车道"即可。
铁律不变：候选稿开 PR、状态 AUTHOR_REVIEW_PENDING、作者验收才合并。

## 建站修改

本地开发（可选）：

```bash
pip3 install markdown
git clone <本仓库> && cd heroes-portal
git clone https://github.com/TrojanFighter/IndieGameLegendaryHeroes ../book-src
SITE_SRC=../book-src python3 build.py   # 输出到 public/
python3 server.py                        # 本地预览
```

环境变量：`SITE_SRC`（书稿克隆路径）、`SITE_BASE`（子路径前缀，Pages 用 `/heroes-portal`）、`SITE_OUT`（输出目录）。
改完 push main 即可，下次 Actions 重建自动带上；想立即生效就手动 Run workflow。

## 新插图

生成木刻藏书票风格图（咒语：woodblock print / ex-libris，纸色 #f2ecdc + 墨 #2b2417 + 一点朱红 #9e3b2d，无文字），
转 webp 放进 `assets/`，命名 `ch-NN.webp` / `pf-<stem>.webp` / `lr-NN.webp` / `band-*.webp` —— build.py 自动拾取。

## 到期时会消失的东西（都无所谓）

- devinapps.com 预览地址：本就是备胎，Pages 才是正式站
- Devin 会话里的临时文件：有价值的东西已全部导出到本仓库
