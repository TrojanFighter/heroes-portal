# 公开选读构建与验收

此分支的构建入口为 build_release.py。旧文档中的整库同步、定时发布和 SITE_SRC 操作均停用。旧 build.py 只供历史对照。不要给本站配置书稿仓库令牌。

## 本地预览

使用 Python 3.12 和 markdown-it-py 4.2.0。审核包放在仓库外，另从审核人处取得同一份包的 SHA-256。摘要只验证传输一致性，不证明作者同意发布。

~~~sh
python -m pip install markdown-it-py==4.2.0
python -B -m unittest -v test_release
python -B build_release.py ../approved.zip --sha256 <审核时记录的摘要> --out public
~~~

默认 SITE_BASE 为 /heroes-portal。本地根路径预览可将 SITE_BASE 设为空字符串。输出目录必须不存在，每次使用全新目录。不得把新文件叠加到旧站上。源包内只接受 pages/ 下独立 Markdown 文件，首行为一级标题，文内链接用同包文件名（如 next.md）或 HTTPS 网址。暂不支持图片、片段跳转和原始 HTML。首页沿用站内 hero.webp。

## 发布前

手动工作流仅跑构建器测试，不发布。确认授权、逐页审读、检查外链和 320–390px 窄屏布局后再安排部署。部署需以完整新产物替换旧站，验收旧页面不再可达。旧 Git 提交、分支和其他托管副本的处置需单独审查。

## 分类及筛选

公开选稿可在一级标题的紧接下一行写入一行元数据。该行也受私库文件摘要约束，标题、摘要和标签均须在授权范围内。

~~~text
@portal {"kind":"人物","topics":["业余开发","找人试玩"],"summary":"展示于书阁目录的短介绍"}
~~~

kind 可用人物、案例、书籍。旧稿无此行时归书籍。多选处境需全部符合。关键词查标题、摘要、类别与标签。人物与案例用同包 Markdown 链接互引。未加载脚本时仍能逐篇阅读。

运行 python -B -m unittest test_release 验证后，先建 public 目录，再运行 python -B preview_demo.py 在全新的 public/preview 下生成离线样稿，目录已存在时用 --out 另指定。浏览器回归运行 python -B qa/browser_check.py --out public/<新目录>。演示文件不作发布输入。正式构建另选不存在的目录作为 --out，绝不能把含旧站清单和演示文件的 public 目录整体发布。
