# 变更报告 · figure-forge-sr 装帧与素材

日期：2026-12-20　模式：**REFIT（保留原文）+ 编辑层素材新建**
基线：`docs/readme-baseline.json`（改造前 README 的内容指纹）

## 1. 保留了什么（内容锁）

`python3 scripts/readme_inventory.py README.md --compare docs/readme-baseline.json` →
**PASS：missing 0 / reflowed 0**。原文的 4 个标题、3 个代码块、6 个链接、7 个数字全部原样保留，
没有删句、合并、润色或改命令。

## 2. P0（呈现，不改字）

- README 顶部改为「主视觉 → H1 → 一句话 → 徽章 → 目录」的首屏结构。
- 原文段落、引用块、代码块与链接顺序保持不变。

## 3. P1（增量，逐条说明）

| 增量 | 说明 |
| --- | --- |
| 主视觉 `<picture>` | `assets/illustration/hero.webp` / `hero-dark.webp`，AI 生成插画，浅深成对 |
| 4 个徽章 | License MIT、Node 22.12+ / 24 LTS、setup Apple Silicon、API key none，全部为仓库既有事实 |
| 目录锚点 | 6 个页内跳转链接 + 1 个「项目主页」外链，指向已部署的站点 |
| 新增 `## 流水线` | 流水线示意图 + 4 行模式表，内容取自 `SKILL.md` 与 `scripts/figure.cjs` |
| 新增 `## 文字重排` | 文字重排示意图 + 3 句说明，内容取自 `references/layout.md` |
| 新增 `## 许可` | 指向新增的 `LICENSE`（MIT） |
| 结尾小景 | `assets/editorial/closing.svg` / `-dark.svg` |
| `site/index.html` | 单文件项目主页，与 README 共用同一套素材与文案 |
| `docs/*` | 素材来源、插画 brief、内容锁报告、本文件 |
| `assets/src/*` | 示意图生成脚本（可重建，同输入同输出） |

## 4. P2（已确认 / 本次未改）

- `LICENSE` 的版权署名保持 GitHub 账号 **KTommy-star**（已确认）。
- 未新增 `CONTRIBUTING.md` / `CITATION.cff` / Issue 模板：按技能仓库处理，不套论文仓库那套。
- 仓库已改为**公开**，并已启用 GitHub Pages（Actions 工作流 `.github/workflows/pages.yml`），
  线上地址 <https://ktommy-star.github.io/figure-forge-sr/>。

## 5. 验收结果

| 检查 | 结果 |
| --- | --- |
| 内容锁 | PASS（missing 0 / altered 0，新增 7 个文本块均已在上表说明） |
| README 评分 | 69.0 → **84.0**（`check_readme.py --type skill`，0 FAIL） |
| SVG 检查 | 6 个文件 0 error（0 `<text>`、0 `font-family`、0 外链、浅深成对） |
| 仓库体检 | `repo_audit.py` 0 FAIL |
| 文案 lint | `copy_lint.py` 0 error / 0 warn |
| 断链检查 | 外部链接全部可达 |
| 本机功能验证 | `bash scripts/setup.sh` + `node tests/check.cjs` → `PASS: alpha, Unicode paths, overwrite refusal, changed pixel, transparent SR refusal` |
| 渲染 | 站点浅 / 深各截一张，主视觉与示意图均正确切换；SVG 在 `#ffffff` 与 `#0d1117` 底上均清晰 |
| 线上站点 | 首页与 8 个资源（主视觉、示意图、SKILL.md、references）全部 200；4 个深色 `<source>` 生效 |
| 线上仓库页 | 6 个目录锚点全部可跳转；主视觉与 3 组示意图均加载 |

## 6. 未解决 / 后续

- README 评分仍提示 `QUICKSTART_POS` / `INSTALL`：检查脚本按英文关键词识别安装段，
  本仓库的「快速使用」是中文标题，属误报，未改标题。
- 主视觉为 AI 生成插画，不是任何现有角色造型的复刻；若你有已授权的官方素材，可替换后同步更新
  `docs/asset-provenance.md`。

## 7. 第二轮：主视觉融入页面 + 首屏居中（2026-12-20）

| 改动 | 说明 |
| --- | --- |
| 主视觉加字标 | `assets/src/build_hero.py` 在左上角空白处合成 `figure-forge-sr`（Inter 700 + 青色竖条），文字后期合成，不由生图模型绘制 |
| 主视觉渐隐边缘 | 四边 smoothstep 渐隐到透明（左 12% / 右 8% / 上 7% / 下 15%），去掉生硬的矩形边界 |
| README 首屏居中 | 标题、一句话、徽章、目录包进 `<div align="center">`；正文段落保持左对齐 |
| 站点同步 | 页头居中，去掉主视觉的边框与圆角（图片本身已渐隐） |

原文仍未改动：内容锁 `missing 0 / altered 0`，评分 84.0，SVG 检查 0 error。
线上核验：GitHub 渲染后的 README 中 `<div align="center">` 包含 H1、一句话与徽章；
站点浅 / 深两版主视觉均与页面背景无缝衔接。

## 8. 第三轮：透明主视觉、丰满构图与多方向字体（2026-12-20）

| 改动 | 说明 |
| --- | --- |
| 去掉自带底色 | 主视觉改为**带 alpha 的透明图**：rembg 抠出装甲主体，全息面板与锻造台分别软抠，页面底色直接透出来，浅 / 深两版都能无缝衔接 |
| 画面更丰满 | 新增点阵、四角取景框、主体背后的反应堆环、漂浮像素方块、六边形装甲片，并把锻造台与火花补回画面 |
| 字体重做 | 字标换成 Russo One 双行斜切（`FIGURE` / `FORGE-SR`）+ 左侧能量条 + `4×` 圆章；左缘竖排规格条；两枚旋转标签（`4× SR`、`RGBA ✓`）；文字颜色按浅 / 深底色分别取高对比配色 |
| 去掉中文标语 | 画面内不再放中文说明，文字信息全部留给 README 正文 |

主视觉由 `assets/src/build_hero.py` 生成（母版、抠图与字体不入库）；README 原文未改动，内容锁仍为
`missing 0 / altered 0`，评分 84.0，SVG 检查 0 error。

## 9. 第四轮：Tomphie 个人品牌标志（2026-12-20）

| 改动 | 说明 |
| --- | --- |
| 标志重上色 | 沿用作者矢量源文件的全部几何，只把笔画改成绯红→金渐变、速度线改青色、`o` 环心加反应堆核心；深色版加辉光 |
| 资产 | `assets/brand/tomphie.png` · `tomphie-dark.png` · `tomphie-mark.png` · `tomphie-mark-dark.png`（光栅导出，无公开源文件） |
| 放置 | README 末尾「许可」之后居中展示字标；站点页脚展示字标；站点 favicon 用图标版 |

原文未改动：内容锁 `missing 0 / altered 0`，评分 84.0，SVG 检查 0 error。

## 10. 第五轮：对齐参考仓库的完整度（2026-12-20）

对照同作者的 `figure-type-match`（4 组插画 + 完整配套文件）后补齐的项，风格仍沿用红金装甲 / 反应堆 / 弹道那一套：

| 改动 | 说明 |
| --- | --- |
| 徽章统一 | 4 个徽章加统一的深墨 `labelColor=16233A`，右侧颜色取动漫主色板 |
| 双许可 | 「许可」改为：代码 MIT · 文档与原创示意图 / 插画 CC BY 4.0 · Tomphie 品牌标志归作者所有 |
| 署名行 | Tomphie 字标下加 `Designed & maintained by Tomphie · 个人网站 · GitHub` |
| 配套文件 | 新增 `CITATION.cff`、`CONTRIBUTING.md`、`.github/ISSUE_TEMPLATE/{bug_report,suggestion}.md`、`assets/README.md` |
| 站点 | 首屏加 4 个数据卡（4× / 256 / RGBA / 0）与 3 张能力卡片（带手绘 SVG 图标），页脚加 Tomphie 署名链接 |

原文未改动：内容锁 `missing 0 / altered 0`，评分 84.0，SVG 检查 0 error。

## 11. 第六轮：技能本体升级 —— mac & win 通用 + 不同图都能处理（2026-12-20）

| 改动 | 说明 |
| --- | --- |
| 跨平台安装 | 新增 `scripts/setup.cjs`（Node 实现）：按平台选 Real-ESRGAN（macOS / Windows / Ubuntu）与 OxiPNG 10.2.1（darwin-arm64、darwin-x64、win32-x64、linux-x64、linux-arm64），下载并校验 SHA-256，用 tar / unzip 解包；`setup.sh` 变成一行壳 |
| 字体跨平台 | `labels.cjs` 重写字体解析：Windows `%WINDIR%\Fonts` + 8.3 文件名别名（`times.ttf` / `timesbd.ttf` / `timesbi.ttf` / `georgiab.ttf`）、macOS Supplemental、Linux `/usr/share/fonts` 并在缺少微软字体时退回 Liberation Serif / DejaVu Serif；找不到时列出搜索过的目录 |
| 字形回退 | 单字符缺字时按「请求字体 → 其余默认字体 → 布局里的其他字体」回退（此前直接抛 `Unsupported glyph`，与文档写的「缺字时换字体」不符） |
| 超分输入归一化 | `scene` / `diagram` 接受任意静态 PNG：8 位灰度、16 位、带 ICC、带 EXIF 旋转先归一化为 8 位 sRGB 再推理，JSON 增加 `normalized`；`compress` / `verify` 保持 8 位 sRGB 或灰度（新增支持 8 位灰度） |
| 显存兜底 | `FIGURE_TILE` 环境变量（32–2048，默认 256） |
| 自测 | `tests/check.cjs` 增加灰度压缩 / 校验、字形回退、非法字符报错；`FIGURE_TEST_SR=1` 时加跑 16 位图 + 标签的真实推理用例 |

**P2（已批准，随 mac & win 升级同步改的两处原文）**：README「快速使用」把「在 Apple Silicon Mac 上」改为「macOS、Windows、Linux 通用」；
「依赖」把「NCNN Vulkan macOS 20220424 … 分块 256」改为「20220424 构建（macOS / Windows / Ubuntu），默认分块 256（`FIGURE_TILE` 可调）」。
内容锁因此显示 2 条既有文本块更新，其余原文未动。

验证：`node scripts/setup.cjs` 从零安装成功（npm ci + 下载 + 校验 + 解包约 16 s）；`node tests/check.cjs` PASS；
`FIGURE_TEST_SR=1 node tests/check.cjs` PASS（16 位输入 `normalized: true`、256×256、标签绘制、`rgbaEqual: true`）。

未验证：Windows / Linux 真机运行——两平台的下载地址、SHA-256（均已下载核对）与解包逻辑按官方 release 资产编写，在本机（macOS arm64）无法执行。
