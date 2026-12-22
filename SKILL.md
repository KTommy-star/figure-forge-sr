---
name: figure-forge-sr
description: 对已有科研示意图、方法图、插画或场景 PNG 做本地 Real-ESRGAN 4× 超分辨率、矢量文字重排、PNG 无损压缩与逐像素验证。Use for blurry figure labels, neural upscaling, lossless PNG optimization or RGBA comparisons. For measurements and quantitative images use compression or verification only.
---

# figure-forge-sr

从本文件所在目录执行命令。输入输出用绝对路径并加引号。脚本只读取本地文件。首次安装见 [环境与模板](references/layout.md)：macOS、Windows、Linux 都会自动选对应平台的二进制。不需要特定 Agent API。

## 按用户目的选择模式

- 只要缩小文件或要求每个像素保持一致，用 compress。比较两张已有 PNG 用 verify。
- 需要增加细节时，先检查原图、尺寸和素材来源。场景选 scene，插图、示意图选 diagram。对真实医学图像、实验热图、散点和定量图只做无损压缩，需提高分辨率时从原数据重绘。混合图只增强可独立提取的示意素材。
- 文字密集时优先找原尺寸去字底图和可编辑文字层。根据原图、PPTX 或 SVG 校对每个标签，按 [布局说明](references/layout.md) 新建 JSON。没有干净底图时优先从源文件隐藏文字导出。若只有扁平 PNG 且不能准确分层，保留原字做整图超分并说明局限，逐字核查。不要把新字叠到原字上。已有模板仅适配对应案例。
- 选择不存在的输出路径，保留原件。只运行所需的一条命令。两个超分模式已自动压缩和验证。

~~~sh
node scripts/figure.cjs scene "$INPUT" "$OUTPUT"
node scripts/figure.cjs diagram "$CLEAN" "$OUTPUT" "$LAYOUT"
node scripts/figure.cjs compress "$INPUT" "$OUTPUT"
node scripts/figure.cjs verify "$REFERENCE" "$OUTPUT"
~~~

## 平台与输入

- 自动安装：`node scripts/setup.cjs`（macOS / Windows / Linux 均可，Git Bash 下 `bash scripts/setup.sh` 等价）。脚本按平台下载 Real-ESRGAN NCNN Vulkan 与 OxiPNG 10.2.1 并校验 SHA-256；显存紧张时设 `FIGURE_TILE=128` 或 `64` 重跑。
- 超分输入：任意静态 PNG 都接受。8 位灰度、16 位、带 ICC 或带 EXIF 旋转的图会先归一化为 8 位 sRGB 再推理，JSON 里 `normalized` 为 `true`；透明图仍需先另存不透明底图或走 compress。
- compress / verify：只接受 8 位 sRGB 或 8 位灰度 PNG，保证压缩前后解码像素逐一相等。
- 标签缺字：按「请求的字形 → 其余三款默认字体 → 布局里的其他字体」顺序回退，例如 Times 里没有的箭头或希腊字母会换到有该字形的字体；全部缺失才报 `Unsupported glyph`。

## 验收

检查退出码和 stdout JSON。超分应为原宽高各四倍。rgbaEqual 比较的是压缩前后的解码像素，超分重建本身会改变像素。遇到错误先排查格式、模型、字体和路径，不用普通插值冒充神经网络超分。

核查全图及相同区域的原尺寸局部，优先检查最小文字、负号、上下标、箭头方向、几何边界和分块接缝。若标签错位则修改布局再生成到新文件。发现实验内容或关键符号失真时不要交付为已验收。返回最终路径、尺寸、压缩前后字节数、核验范围与未解决的问题。
