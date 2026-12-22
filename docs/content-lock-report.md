# Content-lock report

- Baseline: `readme-baseline.json`
- Candidate: `README.md`
- Verdict: **FAIL** — baseline blocks, code, links, images, inline code and numbers lost

## Summary

| Check | Missing / changed | Added |
| --- | ---: | ---: |
| Text blocks | 2 | 14 |
| Code blocks | 0 | — |
| Links | 0 | 12 |
| Images | 0 | 14 |
| Inline code tokens | 0 | — |
| Numbers | 0 | — |
| Reflowed blocks (same words) | 0 | — |

## Missing / altered blocks

- `Real-ESRGAN 采用 NCNN Vulkan macOS 20220424，场景使用 x4plus，插图使用 x4plus-anime，分块 256。OpenType.js 解析本机字体。Sharp 合成并以 PNG 九级自适应过滤编码。OxiPNG 10.2.1 使用优化级别 4。工具包校验值见安装脚本，Node 依赖锁定在 package-lock.json。`
- `在 Apple Silicon Mac 上准备 Node.js 22.12+ 和 npm。克隆后进入仓库，运行以下命令安装到通用技能目录。可将参数改成目标 Agent 的技能父目录。安装器拒绝覆盖已有同名目录。`

## Added text blocks (review)

- `[heading] 文字重排`
- `[heading] 流水线`
- `[heading] 许可`
- `[html] Designed & maintained by Tomphie · 个人网站 · GitHub`
- `[html] 项目主页 · 快速使用 · 流水线 · 文字重排 · 本机复现实例 · 依赖 · 许可`
- `[list] Tomphie 品牌标志（assets/brand/）归作者所有，不在上述许可范围内。`
- `[list] 代码与脚本：MIT。`
- `[list] 文档、README 与 assets/editorial/、assets/illustration/ 内的原创示意图与插画：CC BY 4.0（署名 figure-forge-sr · KTommy-star）。`
- `[paragraph] README 与站点里的示意图、插画属于编辑层素材，生成脚本见 assets/src/，来源登记见 docs/asset-provenance.md。`
- `[paragraph] Real-ESRGAN 采用 NCNN Vulkan 20220424 构建（macOS / Windows / Ubuntu），场景使用 x4plus，插图使用 x4plus-anime，默认分块 256（FIGURE_TILE 可调）。OpenType.js 解析本机字体。Sharp 合成并以 PNG 九级自适应过滤编码。OxiPNG 10.2.1 使用优化级别 4。工具包校验值见安装脚本，Node 依赖锁定在 package-lock.json。`
- `[paragraph] scripts/setup.cjs 会按平台（macOS、Windows、Linux）下载对应的 Real-ESRGAN 与 OxiPNG 并校验 SHA-256。超分模式接受任意静态 PNG：8 位灰度、16 位、带 ICC 或带 EXIF 旋转会先归一化为 8 位 sRGB，输出 JSON 里 normalized 为 true；compress / verify 保持 8 位 sRGB 或灰度的严格校验。`
- `[paragraph] 准备 Node.js 22.12+ 和 npm，macOS、Windows、Linux 通用。克隆后进入仓库，运行以下命令安装到通用技能目录。可将参数改成目标 Agent 的技能父目录。安装器拒绝覆盖已有同名目录。`
- `[paragraph] 文字不参与超分：先准备同尺寸去字底图，再按 布局说明 写布局 JSON，由 OpenType.js 把每个标签转成矢量轮廓后叠到 4× 结果上。坐标用源图像素标注，无需乘四；标签由 Agent 或人工按图定位，脚本不自动 OCR，也不擦除原图文字。字体按平台自动解析（Windows 的 times.ttf 等文件别名、Linux 退回 Liberation Serif / DejaVu Serif），某个字符在所选字体缺字时会自动换到其余默认字体。`
- `[table] 模式 | 用途 | 输入 scene | 场景图 4× 超分（x4plus） | 不透明 PNG，可选布局 JSON diagram | 插图、示意图 4× 超分（x4plus-anime） | 去字底图 PNG，可选布局 JSON compress | 只做无损压缩 | 静态 8 位 sRGB PNG，可含透明通道 verify | 逐像素比较两张 PNG | 参考图与待核验图，尺寸须相同`

## Added links

- `#依赖`
- `#快速使用`
- `#文字重排`
- `#本机复现实例`
- `#流水线`
- `#许可`
- `LICENSE`
- `https://creativecommons.org/licenses/by/4.0/`
- `https://github.com/KTommy-star`
- `https://ktommy-star.github.io/figure-forge-sr/`
- `https://ktommy-star.github.io/personal-website-tomphie/`
- `references/layout.md`

## Added images

- `assets/brand/tomphie-dark.png`
- `assets/brand/tomphie.png`
- `assets/editorial/closing-dark.svg`
- `assets/editorial/closing.svg`
- `assets/editorial/labels-dark.svg`
- `assets/editorial/labels.svg`
- `assets/editorial/pipeline-dark.svg`
- `assets/editorial/pipeline.svg`
- `assets/illustration/hero-dark.webp`
- `assets/illustration/hero.webp`
- `https://img.shields.io/badge/API%20key-none-0F766E?style=flat-square&labelColor=16233A`
- `https://img.shields.io/badge/license-MIT-C9382B?style=flat-square&labelColor=16233A`
- `https://img.shields.io/badge/node-22.12%2B%20%7C%2024%20LTS-17A398?style=flat-square&labelColor=16233A`
- `https://img.shields.io/badge/setup-Apple%20Silicon-C98A16?style=flat-square&labelColor=16233A`

## Added inline code

- `FIGURE_TILE`
- `assets/brand/`
- `assets/editorial/`
- `assets/illustration/`
- `assets/src/`
- `compress`
- `diagram`
- `docs/asset-provenance.md`
- `figure-forge-sr · KTommy-star`
- `normalized`
- `scene`
- `scripts/setup.cjs`
- `times.ttf`
- `true`
- `verify`

## Added numbers

- `16`
- `256`
- `4`
- `4.0`
- `8`
