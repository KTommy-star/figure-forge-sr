# Contributing to figure-forge-sr

欢迎通过 Issue 反馈问题或提出想法，不需要写代码。

## 可以反馈什么

- **Bug**：`scene` / `diagram` / `compress` / `verify` 的输出与 README、`SKILL.md` 或 `references/layout.md` 的描述不符；
  附上复现命令、输入图的规格（格式、通道、尺寸）与期望的 JSON 字段。
- **文档与示例**：README、`SKILL.md`、`references/layout.md` 或 `examples/*.json` 里不清楚、过时或写错的地方。
- **新的用法**：新的布局模板、字体或平台配置、其他推理后端上的注意事项。

## 本地自检

```bash
node scripts/setup.cjs       # macOS / Windows / Linux：npm ci + 下载并校验对应平台的 Real-ESRGAN 与 OxiPNG
node tests/check.cjs         # alpha、Unicode 路径、覆盖保护、改像素、透明图拒超分、灰度、字形回退
FIGURE_TEST_SR=1 node tests/check.cjs   # 追加真实推理用例：16 位图归一化 + 标签 + 4× 输出（需要 Vulkan GPU）
```

Git Bash 下 `bash scripts/setup.sh` 等价；没有预置构建的平台先 `npm ci`，再用环境变量 `OXIPNG_BIN`、`REALESRGAN_BIN`、`REALESRGAN_MODELS` 指向自己的二进制与模型目录。

## 修改 README 素材（可选）

README 与站点里的素材都由 `assets/src/` 下的脚本生成，不要手改导出的文件：

```bash
python3 assets/src/build_art.py --fonts <字体目录> --out assets/editorial    # 3 组浅 / 深示意图
python3 assets/src/build_hero.py --light … --dark … --matte … --fonts <字体目录> --out assets/illustration
```

字体（Fraunces / Inter / JetBrains Mono / Russo One，SIL OFL）只用于转轮廓，不随仓库分发；主视觉的母版与抠图结果也不入库。
细节见 `assets/README.md`。

## 边界

- 工具只处理本地 PNG：不擦除原图文字、不做 OCR、不解析 LaTeX；这些由宿主 Agent 的工具完成。
- 生成式超分会推断纹理，不能用于恢复科学测量值；定量图只做压缩与核验。
- 改 `scripts/` 后请同时更新 `SKILL.md` 与 `references/layout.md` 里对应的行为说明（平台、输入格式、字体解析、`FIGURE_TILE`）。
- 请只提交合成的示例与测试图，不要附带未公开的论文稿件或受限图片。
- 参与即表示你的贡献以仓库许可发布：代码 MIT，文档与原创示意图 / 插画 CC BY 4.0，Tomphie 品牌标志不在其内。
