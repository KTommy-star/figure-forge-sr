# 安装与布局

在技能根目录使用 Node.js 22.12+ 或 24 LTS。首次运行 `node scripts/setup.cjs`（Windows、macOS、Linux 通用；Git Bash 下 `bash scripts/setup.sh` 等价）。该命令先 `npm ci` 安装锁定依赖，再按平台下载 Real-ESRGAN NCNN Vulkan（macOS / Windows / Ubuntu）与 OxiPNG 10.2.1（各平台静态构建）并校验 SHA-256 后解包到 `.tools/`。本地 `archive/runtime/` 里已有同名压缩包时直接复用。只在依赖缺失时运行，推理和验收不联网。

没有对应构建的平台（如 Linux arm64 的 Real-ESRGAN）先 `npm ci`，再用环境变量 `REALESRGAN_BIN`、`REALESRGAN_MODELS`、`OXIPNG_BIN` 指向自己的可执行文件与 models 目录，使用绝对路径。verify 只依赖 npm 包，compress 另需 OxiPNG。自动安装已在 Apple Silicon 验证；Windows 与 Linux 的下载地址、校验值与解包逻辑按官方 release 资产编写，尚未在真机验证。显存或内存紧张时设 `FIGURE_TILE`（默认 256，范围 32–2048）缩小分块。

输入要求：compress 和 verify 接受静态 8 位 sRGB 或 8 位灰度 PNG，无 ICC、无旋转；compress 支持透明 PNG，保留非全不透明的 alpha。超分（scene / diagram）接受任意静态 PNG：8 位灰度、16 位、带 ICC 或带 EXIF 旋转的图会先归一化为 8 位 sRGB 再推理，输出 JSON 的 `normalized` 为 `true`；超分需要不透明底图。逐像素一致不保证 PNG 文本等元数据保留。

## 为新图创建布局

下面是一张 1000 × 500 底图的最小示例。用源图像素标注坐标，无需乘四。

~~~json
{
  "width": 1000, "height": 500,
  "labels": [
    {"x":500,"y":48,"size":30,"text":"Select shape","width":400,"font":3},
    {"x":30,"y":130,"size":22,"text":"Return |H|.","width":180,"left":true,"color":"#091c40"}
  ]
}
~~~

- x 默认居中，left 为 true 则左对齐。y 是基线。每行一个对象。width 是最大行宽，过长时会横向收窄，优先调整字号和换行。color 用六位十六进制。
- font 依次为 0 常规、1 粗体、2 粗斜体、3 标题。竖线切换到索引 2，再次出现切回。默认使用 Times New Roman 三款与 Georgia Bold：macOS 取 `/System/Library/Fonts/Supplemental` 等系统字体目录，Windows 取 `%WINDIR%\Fonts` 与 `%LOCALAPPDATA%\Microsoft\Windows\Fonts`（自动识别 `times.ttf`、`timesbd.ttf`、`timesbi.ttf`、`georgiab.ttf` 这类文件名），Linux 取 `/usr/share/fonts` 等目录并在缺少微软字体时退到 Liberation Serif / DejaVu Serif。自定义时设置 `FIGURE_FONT_DIR`，布局顶层 `fonts` 填四个字体名或文件路径。标签里某个字符在所选字体缺字时，会依次尝试其余三款默认字体与布局里的其他字体，全部缺失才报 `Unsupported glyph`。复杂公式请用原始公式矢量层，脚本不解析 LaTeX。
- 仅在原图下部本来就是白色标签区时设置 whiteFooter，值为开始涂白的 y 坐标。默认不涂白。
- examples/scene.json 和 examples/method.json 是合成示例，演示布局 JSON 的字段与写法。标签由 Agent 按图定位，脚本不自动 OCR 或擦除文字。
