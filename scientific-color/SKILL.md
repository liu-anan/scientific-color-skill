---
name: scientific-color
description: >-
  科研配色专家：推荐科研插图色板 + 诊断已有图片配色问题。当用户提到"科研配色""科研绘图配色""图表配色""色盲安全配色""论文配图颜色""配色诊断""检查配色"时触发。支持按数据类型（定性/连续/发散）、学科（交通/安全/AI/人因）、色数（2-10色）推荐科研色板，输出 matplotlib/seaborn 可用代码；支持读取用户提供的图片路径，提取主色值并诊断配色问题（彩虹色板/红绿冲突/颜色过多/高饱和打印/灰度不可区分），给出替换方案。收录 18 套经学术验证的色板（Okabe-Ito/ggsci 期刊色板/Paul Tol/ColorBrewer/莫兰迪灰调），全部中低饱和度，适合期刊投稿。可与 nature-figure skill 协同使用——本 skill 负责选色与诊断，nature-figure 负责布局与绘图。不负责完整图表生成，专注于配色维度。
allowed-tools:
  - Read
  - Write
  - Bash
  - Glob
---

# Scientific Color — 科研配色专家

本 skill 专注于科研插图的**配色维度**：推荐色板、诊断问题、校验无障碍。不负责完整图表布局与绘图（那是 nature-figure 的职责），但可与 nature-figure 协同。

---

## 两种工作模式

### 模式 A：推荐模式（用户要选色）

当用户说"帮我选配色""推荐色板""用什么颜色好"时触发。

```
步骤 1: 识别数据类型
  ├── 定性（无序类别：处理组、方法对比）→ references/palettes.md §一
  ├── 连续（有序数值：浓度、密度、强度）→ Viridis / Cividis
  └── 发散（正负值：相关矩阵、z-score）→ RdBu / Crameri Vik

步骤 2: 确认色数与学科
  ├── 2-4 色 → 按色数索引查 palettes.md §四
  ├── 5-8 色 → 用完整色板（Okabe-Ito / Paul Tol muted）
  └── 学科预设 → 查 palettes.md §五（交通/安全/AI/人因）

步骤 3: 校验
  ├── 色盲安全 → references/accessibility.md §一
  ├── 灰度打印 → references/accessibility.md §二
  └── CMYK 打印 → references/accessibility.md §三

步骤 4: 输出
  ├── 色板 HEX 列表
  ├── matplotlib/seaborn 代码 → references/code-templates.md
  └── 校验报告（通过/警告）
```

### 模式 B：诊断模式（用户要检查已有图）

当用户说"帮我诊断配色""检查这张图的配色""这个配色有问题吗"时触发。

```
步骤 1: 读取图片 → 提取主色值
  └── references/diagnosis-rules.md §二（extract_dominant_colors）

步骤 2: 检测配色问题（5 类）
  ├── 彩虹/jet 色板 → references/anti-patterns.md §1
  ├── 红绿冲突 → references/anti-patterns.md §2
  ├── 颜色过多(>8) → references/anti-patterns.md §3
  ├── 高饱和打印风险 → references/anti-patterns.md §4
  └── 有序数据误用分类色 → references/anti-patterns.md §5

步骤 3: 匹配替换色板
  └── references/diagnosis-rules.md §五（recommend_replacement）

步骤 4: 输出诊断报告
  ├── 提取的色值表（HEX + RGB + 占比）
  ├── 问题清单（严重度 + 详情 + 修复方案）
  └── 推荐替换色板 + 代码
```

---

## 触发关键词

- 推荐：科研配色 / 科研绘图配色 / 图表配色 / 色盲安全配色 / 论文配图颜色 / 选色板 / 配色推荐
- 诊断：配色诊断 / 检查配色 / 配色问题 / 这个配色好吗 / 帮我看看这张图的颜色
- 学科：交通配色 / 安全配色 / AI配色 / 人因配色

---

## 与 nature-figure 协同

本 skill 与 nature-figure（`~/.workbuddy/skills/nature-figure/`）互补：

| 职责 | 本 skill | nature-figure |
|------|---------|--------------|
| 色板选择 | ✅ 18 套 | 6 套（Nature 系） |
| 配色诊断 | ✅ 读图检测 | ❌ |
| 色盲/打印校验 | ✅ 系统化 | ❌ |
| 图表布局/面板 | ❌ | ✅ |
| 字体/导出/SVG | ❌ | ✅ |

**协同流程**：
1. 用本 skill 选色或诊断 → 得到 HEX 色板
2. 把色板传给 nature-figure 的 `colors` 参数 → 它负责画完整图

nature-figure 的 `make_grouped_bar`、`make_trend` 等函数均接受 `colors` 参数，可直接传入本 skill 输出的色值列表。

---

## References 索引

| 文件 | 内容 | 何时加载 |
|------|------|---------|
| `references/palettes.md` | 18 套色板完整 HEX + 四学科映射 + 按色数索引 | 推荐模式步骤 1-2 |
| `references/principles.md` | 三类色板原则 + 三色族框架 + 色轮 6 pattern | 用户问配色原理时 |
| `references/anti-patterns.md` | 5 类避坑清单 + 检测代码 | 诊断模式步骤 2 |
| `references/accessibility.md` | 色盲模拟 + 灰度检验 + CMYK 校验 | 推荐模式步骤 3 / 诊断模式 |
| `references/diagnosis-rules.md` | 图片取色 + 问题检测 + 替换推荐 + 报告生成 | 诊断模式全流程 |
| `references/code-templates.md` | matplotlib + seaborn 代码模板 + nature-figure 协同 | 输出代码时 |

---

## 快速决策表

用户没说清楚时，按此表默认选择：

| 场景 | 默认色板 | 理由 |
|------|---------|------|
| 不确定数据类型 | Okabe-Ito | 色盲安全金标准，最通用 |
| 用户提到 Nature | NPG | Nature Reviews Cancer 风格 |
| 用户提到 Lancet/临床 | Lancet | Lancet Oncology 风格 |
| 用户提到 AI/机器学习 | NPG 蓝紫族 | 契合 NeurIPS 风格 |
| 用户提到交通 | JCO 蓝黄 | 工程感 + 警示 |
| 用户提到安全 | Okabe-Ito 红绿 | 方向语义（须叠加形状） |
| 用户提到人因 | JAMA 暖冷 | 人/系统对比 |
| 需要浅色/大面积填充 | Paul Tol light / ColorBrewer Set2 | 柔和不刺眼 |
| 需要莫兰迪/综述风格 | morandi_cool | 低饱和灰调 |
| 连续数据（热图） | Viridis | 感知均匀 + 色盲安全 |
| 发散数据（正负） | RdBu | 最广泛使用 |

---

## 使用示例

### 示例 1：推荐模式

**用户**："我在画一张 AI 领域的论文图，4 个方法对比，用什么颜色？"

**流程**：
1. 数据类型 = 定性（方法对比）
2. 色数 = 4，学科 = AI
3. 查 `palettes.md §5.3` → `#3C5488 #8491B4 #CC79A7 #00A087`
4. 校验：NPG 色板，部分色盲安全
5. 输出 HEX + `code-templates.md §三` 的柱状图模板

### 示例 2：诊断模式

**用户**："帮我检查这张图的颜色 /path/to/figure.png"

**流程**：
1. 读取图片，提取 8 个主色
2. 运行 `diagnosis-rules.md` 的检测代码
3. 发现：2 个高饱和色 + 1 个红绿冲突
4. 推荐替换：Okabe-Ito 8 色
5. 输出诊断报告 + 替换色板 + 代码

### 示例 3：与 nature-figure 协同

**用户**："用 NPG 色板画一张 Nature 风格的分组柱状图"

**流程**：
1. 本 skill 输出 NPG 4 色：`#E64B35 #4DBBD5 #00A087 #3C5488`
2. 传给 nature-figure：`make_grouped_bar(ax, ..., colors=['#E64B35', '#4DBBD5', '#00A087', '#3C5488'])`
3. nature-figure 处理布局、字体、SVG 导出
