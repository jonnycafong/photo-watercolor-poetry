# 🖌️ Photo Watercolor Poetry

**将一张照片转化为「东方画意手绘水彩插画 + 中国诗句题跋」的装裱式成品**

像一页从画册里裁下来的诗笺：画作居中装裱、留白自上而下递进，诗句以手写软笔体题于底部纯白区。

## ⚠️ 声明

**代码与技能定义（MIT）可自由使用**；文档与示例图片为 CC BY-NC 4.0，**个人学习与非商业用途免费，商用需另行授权**。

## 📖 关于本项目

这是一个 **Agent Skill**，它把任一张照片变成「东方画意水彩插画 + 底部题诗」的成品图。竖向、横向、方形照片均可处理，默认不裁剪、原比例输出。

- ✅ 照片**忠实转译**为手绘水彩（参考图保真，不做场景漂移）
- ✅ 外部留白装裱——**版式由代码确定**，比例精确可复现
- ✅ 诗句光学居中排版，共享基线模拟手写行气
- ✅ 像素级验收（墨迹包围盒扫描，拒绝目测）
- ❌ 不是滤镜、一键风格迁移或照片重画

三段流水线：**非确定性的交给图像生成，确定性的交给代码**。

```
原片 ──①preprocess──> 工作图 ──②图生图(画契)──> 全出血水彩中间稿 ──③compose(版式契约)──> 成品
       EXIF转正/压缩              提示词六段骨架+零文字污染        外部留白装裱+光学居中题诗
```

## 🖼️ 示例作品

七张实测样例，竖向 / 横向 / 方形三种比例。每张为「原片 → 水彩中间稿 → 成品」三联对照。

### 竖向（3 张）

| 原片 | 水彩中间稿 | 成品 |
|---|---|---|
| <img src="assets/examples/07_ferry_sea_view/photo.jpg" width="200"/> | <img src="assets/examples/07_ferry_sea_view/intermediate.jpg" width="200"/> | <img src="assets/examples/07_ferry_sea_view/final.jpg" width="200"/> |
| 渡轮望海 · 人间有味是清欢 | | |
| <img src="assets/examples/08_mountain_city_lights/photo.jpg" width="200"/> | <img src="assets/examples/08_mountain_city_lights/intermediate.jpg" width="200"/> | <img src="assets/examples/08_mountain_city_lights/final.jpg" width="200"/> |
| 山城灯火 · 青山依旧在 | | |
| <img src="assets/examples/09_valley_sunlight/photo.jpg" width="200"/> | <img src="assets/examples/09_valley_sunlight/intermediate.jpg" width="200"/> | <img src="assets/examples/09_valley_sunlight/final.jpg" width="200"/> |
| 幽谷沐晖 · 空山新雨后 | | |

### 横向（2 张）

| 原片 | 水彩中间稿 | 成品 |
|---|---|---|
| <img src="assets/examples/10_terraced_field/photo.jpg" width="250"/> | <img src="assets/examples/10_terraced_field/intermediate.jpg" width="250"/> | <img src="assets/examples/10_terraced_field/final.jpg" width="250"/> |
| 梯田倩影 · 稻花香里说丰年 | | |
| <img src="assets/examples/11_dusk_mountain_sea/photo.jpg" width="250"/> | <img src="assets/examples/11_dusk_mountain_sea/intermediate.jpg" width="250"/> | <img src="assets/examples/11_dusk_mountain_sea/final.jpg" width="250"/> |
| 暮山云海 · 山色有无中 | | |

### 方形（2 张）

| 原片 | 水彩中间稿 | 成品 |
|---|---|---|
| <img src="assets/examples/12_summit_companions/photo.jpg" width="200"/> | <img src="assets/examples/12_summit_companions/intermediate.jpg" width="200"/> | <img src="assets/examples/12_summit_companions/final.jpg" width="200"/> |
| 山巅同坐 · 海内存知己，天涯若比邻 | | |
| <img src="assets/examples/13_lawn_childhood/photo.jpg" width="200"/> | <img src="assets/examples/13_lawn_childhood/intermediate.jpg" width="200"/> | <img src="assets/examples/13_lawn_childhood/final.jpg" width="200"/> |
| 绿茵童趣 · 儿童散学归来早 | | |

## 📋 目录

- [使用方法](#-使用方法)
- [可自由调整的部分](#️-可自由调整的部分)
- [核心原则](#-核心原则)
- [多比例处理](#-多比例处理竖向--横向--方形)
- [内容结构](#-内容结构)
- [许可证](#-许可证)

## 🚀 使用方法

### 方式一：作为 Agent Skill 使用

1. 将整个 `photo-watercolor-poetry` 文件夹复制到你的技能目录（如 Claude Code 的 `~/.claude/skills/` 或其他兼容 Agent 的技能路径）
2. 开启新对话，上传一张希望处理的照片
3. 直接提出需求，例如：**「使用 photo-watercolor-poetry 把这张照片转成水彩插画并题诗」**
4. Skill 按三段流水线执行：预处理 → 图生图 → 合成题诗

### 方式二：手动三段流水线

依赖：Python 3.8+、Pillow（`pip install Pillow`）。

```bash
# ① 预处理（EXIF 转正 + 压缩工作图）
python3 scripts/preprocess.py 原片.jpeg -o 工作图.jpg

# ② 用 GPT Image 2 或同等水平的图像生成工具（参考图保真/指令跟随/比例可控），
#    以工作图为参考图 + 画契提示词生成全出血水彩中间稿

# ③ 合成（装裱 + 题诗）
python3 scripts/compose.py 中间稿.jpg "此心安处是吾乡" -o 成品.png
```

### 重裱旧版式中间稿

画面自带白边的旧中间稿（内嵌留白版式）：

```bash
python3 scripts/compose.py 旧中间稿.jpg "执子之手，与子偕老" -o 成品.png --crop 19,20,1600,1835
```

`--crop` 自动做白点归一化，消除纸色底在纯白画布上的矩形接缝。

## 🎛️ 可自由调整的部分

版式预设与选句规范均应视为**高质量起点**，可按自己的审美调整：

| 参数 | 说明 |
|---|---|
| **📐 版式预设** | `standard-70` 标准装裱 / `classic-50` 大留白画廊 / `frame-75` 四边均衡，三档共享「顶 < 左右 < 底」递进留白 |
| **🎨 画风技法** | 画契提供湿画法晕染、干笔飞白、传统色（靛蓝、花青、赭石…）等词库，可按题材取舍 |
| **✏️ 诗句与字体** | 5-7 字横排单句，选句宁熟勿冷；默认沐瑶软笔体，`--font` 可替换 |
| **📝 诗句纵向位置** | `--poem-y` 参数微调，默认画布高 92% |
| **🖼️ 中间稿比例** | 与原比例偏差 <2% 时选最接近档位即可 |

## 💡 核心原则

调整时建议保留两条核心原则：

1. **非确定性的交给图像生成，确定性的交给代码** — 中间稿全出血，留白与题诗全部由 compose.py 在外部画布完成，保证版式精确可复现
2. **零文字污染** — 生成图内禁止任何文字、印章、签名、水印（AI 渲染中式建筑时极易自造伪字，画契有专项对策）

## 📐 多比例处理（竖向 / 横向 / 方形）

**默认不裁剪、不变形，原比例贯穿全程**：

| 环节 | 竖向 | 横向 | 方形 |
|---|---|---|---|
| ① 预处理 | EXIF 转正 + 压缩 ≤1600px 宽 | 同左 | 同左 |
| ② 中间稿生成 | 按原比例（如 2000×3000） | 按原比例（如 2996×2000） | 1:1（如 2048×2048） |
| ③ compose 合成 | 画布自动反推（如 2857×4286） | 宽幅（如 4280×2857） | 正方（如 2926×2926） |

- **画布自动反推**：compose 按边距占比（顶 12.5% / 左右 15% / 底 17.5%）从中间稿尺寸反推画布，任何比例都得到同样的装裱观感
- **字号自动封顶**：横幅/方幅画布矮而内容宽，诗句字号内置「画布高度 7%」上限，防止诗句过大（竖幅通常不触发）

## 📁 内容结构

```
photo-watercolor-poetry/
├── SKILL.md                     # Agent 技能路由：触发词 + 三段 Workflow + Guardrails
├── README.md
├── LICENSE.md
├── references/
│   ├── watercolor-prompt.md     # 画契：推荐生图工具 + 提示词六段骨架 + 水彩技法词库 + 零文字污染对策
│   ├── inscription-guide.md     # 诗契：选句三护栏 + 已验证诗句库 + 渲染规范
│   └── layout-spec.md           # 版式契约：三种预设 + 白点归一化 + 像素级验收清单
├── scripts/
│   ├── preprocess.py            # EXIF 转正 + 压缩工作图
│   └── compose.py               # 装裱题诗合成器（版式预设 CLI）
└── assets/
    ├── fonts/                   # 沐瑶软笔手写体（授权见 FONT-LICENSE.md）
    └── examples/                # 七张实测样例（07~13，竖向3/横向2/方形2）
                                 #   各含「原片 → 中间稿 → 成品」三联对照
```

## 📄 许可证

本项目采用双许可，按文件类型划分（详见 [LICENSE.md](LICENSE.md)）：

| 内容 | 许可 |
|---|---|
| 代码与技能定义（`scripts/`、`SKILL.md`、`references/`） | MIT |
| 文档、示例图片与素材（`README.md` 图文、`assets/examples/`） | CC BY-NC 4.0 |
| 题诗字体（`assets/fonts/Muyao-Softbrush.ttf`） | 沐瑶软笔手写体，作者声明可免费商用 |

---

**如果这个项目对你有帮助，欢迎 Star ⭐ 支持！**
