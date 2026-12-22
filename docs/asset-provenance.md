# 素材来源登记

本仓库只有编辑层素材，没有论文原图或实验证据图。README 与站点里的每一张图都属于
「示意图 / 插画」，不代表任何实验结果。

## 1. 主视觉（AI 生成插画 + 后期合成）

| 文件 | 路径 | 类型 | 生成方式 |
| --- | --- | --- | --- |
| 浅色主视觉 | `assets/illustration/hero.webp` | 插画（L2 编辑层） | 图像生成模型文生图，2026-12-20，2K 档，母版 2688×1536 |
| 深色主视觉 | `assets/illustration/hero-dark.webp` | 插画（L2 编辑层） | 以浅色版为参考图做图生图改色，同日，同画布 |

- **设计**：全封闭头盔的红金装甲工程师 + 胸口圆形反应堆 + 放大镜与像素化示意图。
  为原创设计，**不是**任何现有影视 / 漫画角色造型的复刻；生图阶段画面内不含任何商标、字标或文字，
  仓库名与说明文字都是后期用字体合成的（见「处理」）。
- **提示词要点（浅色）**：anime key visual、cel-shaded film still；红金外骨骼、全封闭头盔与青色目镜缝、
  胸口圆形反应堆；右侧锻造台、放大镜把像素化示意图看成清晰版；奶油纸底 + 蓝图网格；
  明确要求 no text / no letters / no numbers / no logos / no watermark。
- **提示词要点（深色）**：保持同一场景、同一姿势、同一构图与线稿，只把光照与配色改为深色界面版本
  （深蓝黑底、青色网格、反应堆与目镜更亮）。
- **处理**（`assets/src/build_hero.py`，可重跑）：主视觉**没有任何自己的背景色**，成品是带 alpha 的透明图，
  直接落在 README / 站点的页面底色上。
  1. **抠图**：用 rembg（isnet-anime 模型）从浅色母版抠出装甲主体，alpha 同时复用到深色母版；
  2. **全息面板**：按「青度」软抠，保留半透明面板、去掉底板；
  3. **锻造台**：对底部条带做奶油底色软抠（边缘羽化），保留台面与火花；
  4. **装饰层**：点阵、四角取景框、主体背后的反应堆环、漂浮像素方块、六边形装甲片——只有线条与色块，没有背景填充；
  5. **文字层**：`FIGURE / FORGE-SR` 双行斜切字标（左侧能量条 + `4×` 圆章）、左缘竖排规格条、
     两枚旋转标签（`4× SR`、`RGBA ✓`），颜色按浅 / 深页面底色分别取高对比配色。
  6. 输出带 alpha 通道的 WebP（quality 92）。
  AI 生成的母版、rembg 抠图结果与字体文件都不入库，只入库处理后的成品。
- **使用边界**：只做 README / 站点首屏主视觉；不进入任何「结果 / 证据」位置。

## 2. 示意图（手写 SVG，可重建）

| 文件 | 路径 | 生成脚本 |
| --- | --- | --- |
| 流水线 | `assets/editorial/pipeline.svg` · `pipeline-dark.svg` | `assets/src/build_art.py` |
| 文字重排 | `assets/editorial/labels.svg` · `labels-dark.svg` | `assets/src/build_art.py` |
| 结尾小景 | `assets/editorial/closing.svg` · `closing-dark.svg` | `assets/src/build_art.py` |

- 全部为手写几何（`assets/src/artlib.py` + `build_art.py`），同一份几何用浅 / 深两套 token 各渲染一次。
- 文字全部由 fontTools 转成路径：SVG 内 0 个 `<text>`、0 个 `font-family`、0 个外链资源。
- 画面中的模式名与 JSON 片段取自 `SKILL.md`、`references/layout.md` 与 `examples/method.json`，
  属于仓库既有事实，不是新造数据。
- 重建命令：`python3 assets/src/build_art.py --fonts <字体目录> --out assets/editorial`（同输入同输出）。

## 3. 字体（不随仓库分发）

| 字体 | 用途 | 许可 |
| --- | --- | --- |
| Fraunces Display | SVG 里的编号与 `Aa` | SIL OFL 1.1 |
| Inter | SVG 图内标签、主视觉里的竖排条与标签 | SIL OFL 1.1 |
| JetBrains Mono | SVG 里的 JSON 片段 | SIL OFL 1.1 |
| Russo One | 主视觉字标与圆章 | SIL OFL 1.1 |

字体文件只用于生成时转轮廓，不提交进仓库；因此 SVG 不依赖任何本机字体。

## 4. 个人品牌标志（Tomphie）

| 文件 | 路径 | 说明 |
| --- | --- | --- |
| 字标（浅 / 深） | `assets/brand/tomphie.png` · `tomphie-dark.png` | 手写体 Tomphie + 三道速度线（光栅导出） |
| 图标（浅 / 深） | `assets/brand/tomphie-mark.png` · `tomphie-mark-dark.png` | 方形图标，同时作为站点 favicon（光栅导出） |

- **来源**：作者自有品牌资产；公开仓库只包含光栅 PNG 导出，**矢量源文件与生成器不公开**。
- **放置**：README 末尾、「许可」之后居中展示字标；站点页脚展示字标，favicon 用 `tomphie-mark.png`。
- **许可**：**Tomphie 品牌资产**：名称「Tomphie」、Tomphie 签名字标、图标（`assets/brand/tomphie*`）与 Tomphie 角色形象均属作者个人品牌资产，保留所有权利；不在 MIT / CC BY 4.0 许可范围内，未经作者书面许可不得用作 logo、标识或身份进行复用。

## 5. 第三方素材

无。仓库未引入第三方图片、图标集或截图；徽章由 shields.io 实时生成，不含静态素材文件。
