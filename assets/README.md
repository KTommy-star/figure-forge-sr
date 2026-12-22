# README art · the forge crew

README 与站点里的素材分成三层，全部由 `assets/src/` 下的脚本生成，没有素材图库、没有外链图片。

| 层 | 文件 | 生成脚本 | 说明 |
| --- | --- | --- | --- |
| 主视觉（L2 编辑层） | `assets/illustration/hero.webp` · `hero-dark.webp` | `build_hero.py` | AI 生成插画 + 抠图 + 字标合成，**透明底** |
| 示意图（L1/L2 编辑层） | `assets/editorial/{pipeline,labels,closing}.svg` + `-dark.svg` | `build_art.py` | 手写几何，浅 / 深成对，文字转轮廓 |
| 品牌标志 | `assets/brand/{tomphie,tomphie-mark}.png` + `-dark.png` | 仅光栅导出 | 作者品牌标志；矢量源文件与生成器不公开 |

## 主视觉

- 母版是 AI 生成的 2K 插画（2688×1536）；成品去掉背景色板：装甲主体用 rembg（isnet-anime）抠出，
  全息面板按青度软抠，锻造台按底色软抠，再叠加点阵 / 取景框 / 反应堆环 / 像素块 / 六边形装甲片等装饰，
  最后合成双行字标、左缘竖排规格条与两枚旋转标签。
- 文字只在这里合成（Russo One + Inter，SIL OFL），不由图像模型绘制；母版、抠图结果与字体都不入库。
- 两版共用同一份母版几何，只换配色，所以浅 / 深两版构图一致。

## 示意图

- 每组都是 `name.svg` + `name-dark.svg`，透明底、1200 宽画布（closing 为 1000×264），同一份几何两套 token。
- 文字全部由 fontTools 转成 `<path>`：0 个 `<text>`、0 个 `font-family`、0 个外链资源。
- 画面里的模式名、JSON 片段都取自 `SKILL.md`、`references/layout.md` 与 `examples/method.json`。

## 配色

| 语义 | 浅色 | 深色 |
| --- | --- | --- |
| 轮廓 ink | `#16233A` | `#F2E7D4` |
| 卡片 card | `#FFFDF7` | `#14202E` |
| 装甲红 | `#C9382B` | `#E55645` |
| 金 | `#C98A16` / `#E0A32E` | `#F5C451` |
| 能量青 | `#17A398` | `#4FE0D2` |
| 反应堆芯 | `#FFF0B8` | `#FFF0B8` |

## 重建

```bash
python3 assets/src/build_art.py --fonts <字体目录> --out assets/editorial
python3 assets/src/build_hero.py --light <母版> --dark <母版> --matte <抠图> --fonts <字体目录> --out assets/illustration
```

字体目录需要 `Fraunces-Display.ttf`、`Inter-VF.ttf`、`JetBrainsMono-VF.ttf`、`RussoOne-Regular.ttf`（均 SIL OFL，不入库）。
来源与许可登记见 [`docs/asset-provenance.md`](../docs/asset-provenance.md)。Tomphie 品牌标志（`assets/brand/tomphie*.png`）为作者个人品牌资产，保留所有权利，不在 MIT / CC BY 4.0 许可范围内；矢量源文件不随仓库分发。
