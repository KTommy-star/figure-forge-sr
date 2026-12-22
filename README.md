<p align="center">
  <picture>
    <source media="(prefers-color-scheme: dark)" srcset="assets/illustration/hero-dark.webp">
    <img src="assets/illustration/hero.webp" alt="编辑插画：左上角是 figure-forge-sr 字标，红金装甲工程师在锻造台上用放大镜把像素化的科研示意图看成清晰版本（AI 生成插画，非实验数据）" width="100%">
  </picture>
</p>

<div align="center">

# figure-forge-sr

给科研插图做 4× 超分辨率，在最终分辨率重绘文字，再压缩 PNG 并核对每个 RGBA 像素。适用于本地 Agent 与命令行。图像处理无需 API 密钥。

<p>
  <img alt="License: MIT" src="https://img.shields.io/badge/license-MIT-C9382B?style=flat-square&amp;labelColor=16233A">
  <img alt="Node.js 22.12+ 或 24 LTS" src="https://img.shields.io/badge/node-22.12%2B%20%7C%2024%20LTS-17A398?style=flat-square&amp;labelColor=16233A">
  <img alt="自动安装只在 Apple Silicon 上验证" src="https://img.shields.io/badge/setup-Apple%20Silicon-C98A16?style=flat-square&amp;labelColor=16233A">
  <img alt="图像处理无需 API 密钥" src="https://img.shields.io/badge/API%20key-none-0F766E?style=flat-square&amp;labelColor=16233A">
</p>

<p>
  <a href="https://ktommy-star.github.io/figure-forge-sr/">项目主页</a> ·
  <a href="#快速使用">快速使用</a> ·
  <a href="#流水线">流水线</a> ·
  <a href="#文字重排">文字重排</a> ·
  <a href="#本机复现实例">本机复现实例</a> ·
  <a href="#依赖">依赖</a> ·
  <a href="#许可">许可</a>
</p>

</div>

## 快速使用

准备 Node.js 22.12+ 和 npm，macOS、Windows、Linux 通用。克隆后进入仓库，运行以下命令安装到通用技能目录。可将参数改成目标 Agent 的技能父目录。安装器拒绝覆盖已有同名目录。

~~~sh
bash scripts/install.sh "$HOME/.agents/skills"
~~~

支持 SKILL.md 的 Agent 可从技能目录发现它。Codex 可使用 $figure-forge-sr。其他 Agent 可直接阅读 [SKILL.md](SKILL.md)，在技能根目录调用 CLI，无需解析对话或依赖特定插件。

> 用 figure-forge-sr 把方法图做四倍超分，优先用同目录去字底图和原始文字层，检查最小的变量和箭头后给我 PNG。

在源仓库独立运行时先执行 bash scripts/setup.sh，再按需选择命令。

~~~sh
node scripts/figure.cjs scene room.png room-4x.png
node scripts/figure.cjs diagram clean.png method-4x.png labels.json
node scripts/figure.cjs compress figure.png smaller.png
node scripts/figure.cjs verify figure.png smaller.png
node tests/check.cjs
~~~

成功返回 JSON 和退出码 0。错误返回非零状态。超分的 beforeCompression 指合成后、压缩前的字节数。rgbaEqual 只承诺压缩前后像素相同。生成式重建会推断纹理，不能用于恢复科学测量值。标签布局需要从源图提取并人工或由 Agent 校对。[模板、输入限制、其他系统配置](references/layout.md)

## 流水线

<p align="center">
  <picture>
    <source media="(prefers-color-scheme: dark)" srcset="assets/editorial/pipeline-dark.svg">
    <img src="assets/editorial/pipeline.svg" alt="编辑示意图：输入 PNG → 4× 超分 → 矢量文字重排 → 无损压缩与逐像素核验（示意，非实验数据）" width="100%">
  </picture>
</p>

| 模式 | 用途 | 输入 |
| --- | --- | --- |
| `scene` | 场景图 4× 超分（x4plus） | 不透明 PNG，可选布局 JSON |
| `diagram` | 插图、示意图 4× 超分（x4plus-anime） | 去字底图 PNG，可选布局 JSON |
| `compress` | 只做无损压缩 | 静态 8 位 sRGB PNG，可含透明通道 |
| `verify` | 逐像素比较两张 PNG | 参考图与待核验图，尺寸须相同 |

`scripts/setup.cjs` 会按平台（macOS、Windows、Linux）下载对应的 Real-ESRGAN 与 OxiPNG 并校验 SHA-256。超分模式接受任意静态 PNG：8 位灰度、16 位、带 ICC 或带 EXIF 旋转会先归一化为 8 位 sRGB，输出 JSON 里 `normalized` 为 `true`；`compress` / `verify` 保持 8 位 sRGB 或灰度的严格校验。

## 文字重排

<p align="center">
  <picture>
    <source media="(prefers-color-scheme: dark)" srcset="assets/editorial/labels-dark.svg">
    <img src="assets/editorial/labels.svg" alt="编辑示意图：去字底图加 layout.json 文字层，在最终分辨率合成（示意，非实验数据）" width="100%">
  </picture>
</p>

文字不参与超分：先准备同尺寸去字底图，再按 [布局说明](references/layout.md) 写布局 JSON，由 OpenType.js 把每个标签转成矢量轮廓后叠到 4× 结果上。坐标用源图像素标注，无需乘四；标签由 Agent 或人工按图定位，脚本不自动 OCR，也不擦除原图文字。字体按平台自动解析（Windows 的 `times.ttf` 等文件别名、Linux 退回 Liberation Serif / DejaVu Serif），某个字符在所选字体缺字时会自动换到其余默认字体。

## 本机复现实例

桌面归档包含原图与去字底图 archive/figures、原始排版脚本和局部对比 archive/work、程序和模型 archive/runtime。归档仅保存在本机。旧脚本保留历史路径，复现请使用下方命令并选择全新输出文件名。

~~~sh
node scripts/figure.cjs scene archive/figures/01-scene-concept_去字底图.png scene-check.png examples/scene.json
node scripts/figure.cjs diagram archive/figures/02-method-draft_去字底图.png method-check.png examples/method.json
node scripts/figure.cjs verify archive/figures/01-scene-SR4x-lossless.png scene-check.png
node scripts/figure.cjs verify archive/figures/02-method-SR4x-lossless.png method-check.png
~~~

原案例在 Apple M5 上两次对照均为 RGBA 完全一致。跨平台字体或推理后端可能产生差异。仓库只提供案例排版模板，未上传原图、PPTX、系统字体或模型权重。

## 依赖

[Real-ESRGAN](https://github.com/xinntao/Real-ESRGAN/releases/tag/v0.2.5.0) 采用 NCNN Vulkan 20220424 构建（macOS / Windows / Ubuntu），场景使用 x4plus，插图使用 x4plus-anime，默认分块 256（`FIGURE_TILE` 可调）。[OpenType.js](https://github.com/opentypejs/opentype.js) 解析本机字体。[Sharp](https://github.com/lovell/sharp) 合成并以 PNG 九级自适应过滤编码。[OxiPNG](https://github.com/oxipng/oxipng) 10.2.1 使用优化级别 4。工具包校验值见安装脚本，Node 依赖锁定在 package-lock.json。

<p align="center">
  <picture>
    <source media="(prefers-color-scheme: dark)" srcset="assets/editorial/closing-dark.svg">
    <img src="assets/editorial/closing.svg" alt="编辑插画：通过逐像素核验的 PNG 与聚拢成装甲的纳米单元（示意，非实验数据）" width="100%">
  </picture>
</p>

## 许可

- 代码与脚本：[MIT](LICENSE)。
- 文档、README 与 `assets/editorial/`、`assets/illustration/` 内的原创示意图与插画：[CC BY 4.0](https://creativecommons.org/licenses/by/4.0/)（署名 `figure-forge-sr · KTommy-star`）。
- Tomphie 品牌标志（`assets/brand/`）归作者所有，不在上述许可范围内。
- 第三方依赖与运行时工具的许可见 [THIRD_PARTY_NOTICES.md](THIRD_PARTY_NOTICES.md)，完整范围说明见 [NOTICE.md](NOTICE.md)。

README 与站点里的示意图、插画属于编辑层素材，生成脚本见 `assets/src/`，来源登记见 `docs/asset-provenance.md`。

<p align="center">
  <picture>
    <source media="(prefers-color-scheme: dark)" srcset="assets/brand/tomphie-dark.png">
    <img src="assets/brand/tomphie.png" alt="Tomphie 字标：手写体 Tomphie 加三道速度线" width="200">
  </picture><br><sub>Designed &amp; maintained by <b>Tomphie</b> · <a href="https://ktommy-star.github.io/personal-website-tomphie/">个人网站</a> · <a href="https://github.com/KTommy-star">GitHub</a></sub>
</p>
