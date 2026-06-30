# Scientific Color Skill

> 科研配色专家 — 一个面向科研插图配色的 AI Agent Skill，支持**色板推荐**与**图片配色诊断**双模式。

适用于 Claude Code、Codex、WorkBuddy 等支持 `SKILL.md` 的 AI 编程助手。

[![License: MIT](https://img.shields.io/badge/License-MIT-yellow.svg)](https://opensource.org/licenses/MIT)
[![Skill Format](https://img.shields.io/badge/Format-SKILL.md-blue.svg)](https://codebuddy.cn/docs/workbuddy/Overview)
[![Palettes](https://img.shields.io/badge/Palettes-18-green.svg)](#18-套科研色板)
[![Colorblind Safe](https://img.shields.io/badge/Colorblind-Safe-orange.svg)](#三步无障碍校验)

---

## 目录

- [为什么需要这个 Skill](#为什么需要这个-skill)
- [核心特性](#核心特性)
- [安装](#安装)
- [快速开始](#快速开始)
- [Prompt 示例集](#prompt-示例集)
  - [推荐模式 Prompt](#推荐模式-prompt)
  - [诊断模式 Prompt](#诊断模式-prompt)
  - [无障碍校验 Prompt](#无障碍校验prompt)
  - [学科专用 Prompt](#学科专用-prompt)
  - [与 nature-figure 协同 Prompt](#与-nature-figure-协同-prompt)
  - [高级用法 Prompt](#高级用法-prompt)
- [18 套科研色板](#18-套科研色板)
- [四学科预设](#四学科预设)
- [五类配色问题诊断](#五类配色问题诊断)
- [三步无障碍校验](#三步无障碍校验)
- [文件结构](#文件结构)
- [与其他 Skill 的对比](#与其他-skill-的对比)
- [色板来源依据](#色板来源依据)
- [技术细节](#技术细节)
- [FAQ](#faq)
- [License](#license)
- [致谢](#致谢)

---

## 为什么需要这个 Skill

科研配图被审稿人退回，最常见的原因只有两个：**颜色太多** 和 **红绿冲突**。

约 8% 的男性存在某种色觉缺陷。Nature、Science、PNAS 等高影响力期刊在作者指南中已经要求或强烈建议提交色盲可访问的配图。然而，大多数研究者在配色时仍然：

- 凭直觉选色，用大红大绿高饱和色
- 用 matplotlib 默认的 jet 色板（已被证明不适合科研）
- 超过 8 种颜色还不拆分面板
- 从不检查灰度打印效果

现有绘图 Skill（如 [nature-figure](https://github.com/Yuan1z0825/nature-skills)）擅长布局、字体、面板组织，但在配色维度存在三个空白：

1. **色板太少** — nature-figure 内置 6 套（全 Nature 风格），本 Skill 收录 **18 套**（跨 7 大期刊 + 学术标准 + 莫兰迪灰调）
2. **无诊断能力** — 现有 Skill 只生成图，不会检查已有图的配色问题
3. **无系统校验** — 色盲模拟、灰度打印、CMYK 校验散落在各处，未集成成流程

本 Skill 专攻配色维度，与绘图 Skill 互补协同。

---

## 核心特性

### 双模式工作流

| 模式 | 触发词 | 做什么 |
|------|--------|--------|
| **推荐模式** | "帮我选配色" "推荐色板" | 按数据类型 × 学科 × 色数推荐色板，输出 HEX + matplotlib 代码 |
| **诊断模式** | "帮我诊断配色" "检查这张图" | 读取图片 → 提取主色 → 检测 5 类问题 → 给替换方案 |

### 18 套科研色板

全部中低饱和度，适合期刊投稿。**设计网站高饱和色一律不收录。**

| 分类 | 色板 | 来源 |
|------|------|------|
| 期刊色板 (7) | Okabe-Ito · NPG · Lancet · JCO · AAAS · NEJM · JAMA | ggsci R 包 |
| 学术标准 (7) | Paul Tol bright/vibrant/muted/light/pale · ColorBrewer Set2/Set1 | SRON 技术笔记 / ColorBrewer 2.0 |
| 莫兰迪灰调 (5) | 冷调莫兰迪 · 经典学术蓝 · 蓝灰/绿灰/紫灰双色 · 自然柔和色 | 科研绘图美学实践 |

### 四学科预设

| 学科 | 双色 | 三色 | 语义 |
|------|------|------|------|
| 交通 | `#0073C2` + `#EFC000` | `#0073C2 #EFC000 #CD534C` | 蓝=工程，橙=警示 |
| 安全 | `#D55E00` + `#009E73` | `#8491B4 #D55E00 #009E73` | 红=风险，绿=安全 |
| AI | `#3C5488` + `#8491B4` | `#3C5488 #8491B4 #CC79A7` | 蓝紫族，NeurIPS 风格 |
| 人因 | `#DF8F44` + `#00A1D5` | `#DF8F44 #B24745 #00A1D5` | 暖=人，冷=系统 |

### 五类配色问题诊断

1. **彩虹/jet 色板** — 非感知均匀，色盲不可读
2. **红绿冲突** — 8% 男性色觉缺陷，审稿人最常指出
3. **颜色过多 (>8)** — 超过色盲安全上限
4. **高饱和打印风险** — CMYK 转换后偏色
5. **有序数据误用分类色** — 数值次序丢失

### 三步无障碍校验

- **色盲模拟** — Protanopia / Deuteranopia / Tritanopia 三型
- **灰度检验** — 黑白打印可区分性
- **CMYK 校验** — K 值 >85% 预警

---

## 安装

### Claude Code

```bash
mkdir -p ~/.claude/skills
git clone https://github.com/your-username/scientific-color-skill.git /tmp/scientific-color-skill
cp -r /tmp/scientific-color-skill/scientific-color ~/.claude/skills/scientific-color
```

### Codex / 其他 Agent

```bash
# 方式一：npx skills-installer
npx skills-installer add your-username/scientific-color-skill

# 方式二：手动复制到 .agents/skills/
git clone https://github.com/your-username/scientific-color-skill.git /tmp/scientific-color-skill
cp -r /tmp/scientific-color-skill/scientific-color .agents/skills/scientific-color
```

### WorkBuddy

```bash
git clone https://github.com/your-username/scientific-color-skill.git /tmp/scientific-color-skill
cp -r /tmp/scientific-color-skill/scientific-color ~/.workbuddy/skills/scientific-color
```

安装后重启 AI 助手会话，Skill 自动被发现。

---

## 快速开始

安装后，在 AI 助手对话中直接说：

**选色**：
> 我在画一张论文图，3 个方法对比，帮我选个配色

**诊断**：
> 帮我检查这张图的配色 /path/to/figure.png

**学科专用**：
> 我做交通领域的研究，4 条线对比，用什么颜色？

Skill 会自动触发，按数据类型 × 学科 × 色数推荐色板，或读取图片诊断问题。

---

## Prompt 示例集

以下是经过验证的 Prompt 模板，直接复制使用即可。

### 推荐模式 Prompt

#### Prompt 1：基础选色

```
我在画一张论文图，需要配色。

- 图表类型：分组柱状图
- 数据系列：3 个方法对比（Ours, Baseline A, Baseline B）
- 投稿目标：SCI 二区
- 工具：matplotlib

帮我推荐一个色盲安全的配色方案，输出 HEX 和代码。
```

**预期输出**：Okabe-Ito 前 3 色 + matplotlib 柱状图代码

#### Prompt 2：按期刊风格选色

```
我要投 Nature Communications，画一张多面板图：
- panel a: 折线图，4 条线（不同温度梯度 20°C/40°C/60°C/80°C）
- panel b: 热图（z-score deviation）
- panel c: 散点图（颜色映射到第 3 变量）

需要统一风格，给我每个 panel 的配色方案。热图用连续色板，折线和散点用定性色板。
```

**预期输出**：
- panel a → NPG 4 色 `#E64B35 #4DBBD5 #00A087 #3C5488`
- panel b → RdBu 发散色板
- panel c → Viridis 连续映射

#### Prompt 3：按色数精确选色

```
我需要精确的 4 色方案：
- 4 个实验组：Control, Drug A, Drug B, Drug A+B
- Control 用中性灰，其他 3 组用可区分的彩色
- 需要色盲安全
- 需要灰度打印也能区分

给我 HEX 和每个颜色的语义说明。
```

**预期输出**：
- Control → `#8491B4`（中性灰蓝）
- Drug A → `#0072B2`（蓝）
- Drug B → `#D55E00`（橙）
- Drug A+B → `#009E73`（绿）
- 附灰度检验结果

#### Prompt 4：连续数据选色

```
我有一个相关系数矩阵（-1 到 +1），需要画热图。

- 数据范围：-1.0 到 +1.0
- 中点：0
- 需要色盲安全
- 投稿 IEEE Transactions

推荐 diverging 色板，给我 matplotlib 代码。
```

**预期输出**：RdBu 或 Crameri Vik + 热图代码

#### Prompt 5：莫兰迪风格选色

```
我在画一张综述示意图（schematic），不是数据图。
需要莫兰迪灰调风格，低饱和度，高级感。

- 4 个组件：细胞膜、细胞质、细胞核、线粒体
- 背景要浅，线条要深
- 给我一个 5 色方案（含背景色）
```

**预期输出**：冷调莫兰迪或经典学术蓝 `#2E4A6E #3A5F8D #8EA3BF #F5F7FA #333333`

---

### 诊断模式 Prompt

#### Prompt 6：诊断单张图片

```
帮我诊断这张图的配色：/path/to/figure.png

检查：
1. 是否有彩虹/jet 色板
2. 是否有红绿冲突
3. 颜色是否过多
4. 是否有高饱和打印风险
5. 灰度打印能否区分

给我诊断报告和替换建议。
```

**预期输出**：诊断报告（色值表 + 问题清单 + 替换色板）

#### Prompt 7：诊断并直接修复

```
帮我诊断 /path/to/heatmap.png 的配色，如果发现问题，直接给我修复后的代码。

当前问题可能是热图用了 jet 色板。
```

**预期输出**：诊断报告 + Viridis 替换代码

#### Prompt 8：批量诊断

```
我有 5 张图需要检查配色：
- /path/to/fig1.png
- /path/to/fig2.png
- /path/to/fig3.png
- /path/to/fig4.png
- /path/to/fig5.png

逐张诊断，最后给一个汇总表：哪张图有什么问题、建议替换什么色板。
```

**预期输出**：5 份诊断报告 + 汇总表

#### Prompt 9：诊断特定问题

```
我这张图 /path/to/figure.png 被审稿人说"颜色太多，色盲读者无法区分"。

帮我：
1. 提取当前用了哪些颜色
2. 检查色盲安全性
3. 推荐一个色盲安全的替代方案
4. 给我修改后的代码
```

**预期输出**：色值提取 + 色盲模拟结果 + Okabe-Ito 替换方案 + 代码

---

### 无障碍校验Prompt

#### Prompt 10：色盲模拟

```
我用了这组颜色画图：#E64B35 #4DBBD5 #00A087 #3C5488 #F39B7F

帮我模拟三种色盲（红色盲、绿色盲、蓝色盲）下的视觉效果，
告诉我哪些色对会混淆，怎么修复。
```

**预期输出**：三型色盲模拟结果 + 冲突色对 + 修复建议

#### Prompt 11：灰度打印检验

```
我用的配色是：#FF0000 #00FF00 #0000FF #FFFF00

这个图会被打印成黑白讲义，帮我检查灰度下能否区分。
如果不能区分，给我加 hatch 的代码。
```

**预期输出**：灰度检验报告（预期红绿会冲突）+ hatch 修复代码

#### Prompt 12：CMYK 打印校验

```
我要投稿印刷版期刊，用的颜色是：
#00f2fe #43e97b #f093fb #fee140 #667eea

帮我检查这些颜色在 CMYK 打印下会不会偏色，K 值是否过高。
如果有问题，给我科研色板的替代色值。
```

**预期输出**：CMYK 校验报告（预期全部高饱和不通过）+ 科研替代色

---

### 学科专用 Prompt

#### Prompt 13：交通领域

```
我做交通工程研究，要画一张图：
- 4 条折线：早高峰、晚高峰、平峰、夜间流量
- x 轴：时间（0-24h）
- y 轴：车流量
- 投稿 Transportation Research Part C

帮我推荐交通领域的配色。
```

**预期输出**：交通预设 `#0073C2 #EFC000 #CD534C #868686` + 折线图代码

#### Prompt 14：安全领域

```
我做安全科学研究，要画事故严重程度的热图：
- 数据范围：0（无伤害）到 5（致命）
- 需要红色表示高风险，绿色表示低风险
- 但必须色盲安全

帮我选 diverging 色板。
```

**预期输出**：安全预设 + Okabe-Ito 红绿（附形状冗余编码建议）

#### Prompt 15：AI / 机器学习

```
我写了一篇 NeurIPS 论文，要画 ablation study：
- 6 个柱子：Full model, w/o attention, w/o pretrain, w/o data aug, w/o dropout, Baseline
- Full model 用强调色，其他用同色族深浅区分
- 需要 Nature/NeurIPS 风格

帮我选色。
```

**预期输出**：NPG 蓝紫族 + ablation alpha 编码方案

#### Prompt 16：人因工程

```
我做人因工程研究，要画一张图对比：
- 人的反应时间（暖色）
- 系统响应时间（冷色）
- 3 个条件：Baseline, Training, Expert

帮我选配色，体现人 vs 系统的对比。
```

**预期输出**：JAMA 暖冷对比 `#DF8F44 #B24745 #00A1D5` + 折线图代码

---

### 与 nature-figure 协同 Prompt

#### Prompt 17：选色 + 绘图

```
我要画一张 Nature 风格的分组柱状图：

1. 先用 scientific-color skill 帮我选 NPG 4 色配色
2. 然后用 nature-figure skill 画图，用上面选的色板

数据：
- categories: ['Method A', 'Method B', 'Method C']
- series: [[85, 78, 92], [72, 88, 80]]
- labels: ['Ours', 'Baseline']
```

**预期输出**：NPG 4 色 + nature-figure 的 `make_grouped_bar(colors=...)` 代码

#### Prompt 18：诊断后重画

```
1. 先诊断 /path/to/old_figure.png 的配色
2. 根据诊断结果，用推荐的替换色板重新画一张
3. 用 nature-figure 风格

旧图问题是用了 10 种颜色，审稿人要求减少。
```

**预期输出**：诊断报告 + Okabe-Ito 替换 + nature-figure 重绘代码

---

### 高级用法 Prompt

#### Prompt 19：色轮 Pattern 搭配

```
我需要 4 色方案，想要"双重互补"的色轮搭配（两组互补色对）。
适合 4 个平等的方法对比。

帮我从科研色板中找到符合这个 pattern 的组合。
```

**预期输出**：双重互补 pattern 解释 + NPG 4 色

#### Prompt 20：三色族框架

```
我的图有以下元素：
- 1 个提出方法（hero）
- 3 个基线方法（需要同色族深浅区分）
- 1 个中性参考线
- 1 个强调标注

帮我用"中性族 + 信号族 + 强调族"三色族框架配色。
```

**预期输出**：
- 信号族（提出方法）→ `#3C5488` 深蓝
- 基线族（3 个基线）→ `#8491B4 #B8C4D8 #D8E0EC` 蓝族深浅
- 中性族 → `#CCCCCC`
- 强调族 → `#E64B35` 红

#### Prompt 21：浅色/大面积填充

```
我要画一个堆叠面积图，6 个类别。
需要柔和的粉彩色，大面积填充不刺眼。

推荐 ColorBrewer Set2，给我代码。
```

**预期输出**：ColorBrewer Set2 8 色（取前 6）+ 堆叠面积图代码

#### Prompt 22：连续色板对比

```
帮我对比 Viridis、Cividis、Plasma 三个连续色板：
1. 各自的特点
2. 色盲安全性
3. 灰度打印表现
4. 适用场景

我画的是基因表达热图，哪个最合适？
```

**预期输出**：三色板对比表 + 基因表达推荐 Viridis

#### Prompt 23：投稿前全面自检

```
我的图准备投稿了，配色是：
#3C5488 #8491B4 #CC79A7 #00A087 #E64B35

帮我做投稿前全面自检：
1. 色盲模拟（三型）
2. 灰度检验
3. CMYK 校验
4. 饱和度检查
5. 色数检查

给我一个通过/不通过的汇总表。
```

**预期输出**：五项校验汇总表

---

## 18 套科研色板

### 期刊色板（7 套）

来自 ggsci R 包源码，每套对应真实期刊风格。

| 色板 | 来源 | 色数 | 色盲安全 | 代表色值 |
|------|------|------|---------|---------|
| Okabe-Ito | Nature Methods | 8 | ✅ | `#E69F00 #56B4E9 #009E73 #0072B2 #D55E00 #CC79A7` |
| NPG | Nature Reviews Cancer | 10 | 部分 | `#E64B35 #4DBBD5 #00A087 #3C5488 #8491B4` |
| Lancet | Lancet Oncology | 9 | 部分 | `#00468B #ED0000 #42B540 #0099B4 #925E9F #ADB6B6` |
| JCO | J. Clinical Oncology | 10 | 部分 | `#0073C2 #EFC000 #868686 #CD534C #003C67` |
| AAAS | Science | 10 | 部分 | `#3B4992 #EE0000 #008B45 #631879 #008280` |
| NEJM | N. Engl. J. Med. | 8 | 部分 | `#BC3C29 #0072B5 #E18727 #20854E #7876B1` |
| JAMA | JAMA | 7 | 部分 | `#374E55 #DF8F44 #00A1D5 #B24745 #79AF97` |

### 学术标准色板（7 套）

| 色板 | 来源 | 色数 | 色盲安全 |
|------|------|------|---------|
| Paul Tol bright | SRON 技术笔记 | 7 | ✅ |
| Paul Tol vibrant | SRON 技术笔记 | 7 | ✅ |
| Paul Tol muted | SRON 技术笔记 | 9 | ✅ |
| Paul Tol light | SRON 技术笔记 | 9 | 合理 |
| Paul Tol pale | SRON 技术笔记 | 6 | 弱 |
| ColorBrewer Set2 | ColorBrewer 2.0 | 8 | 否 |
| ColorBrewer Set1 | ColorBrewer 2.0 | 9 | 否 |

### 莫兰迪灰调方案（5 组）

| 方案 | 色值 | 适用 |
|------|------|------|
| 冷调莫兰迪 | `#6B7A90 #8A9A87 #B8A99A #F8F6F2` | 综述/模型图 |
| 经典学术蓝 | `#2E4A6E #3A5F8D #8EA3BF #F5F7FA #333333` | 机制图 |
| 蓝灰双色 | `#4A6480 #A9B8D2` | 低饱和对比 |
| 绿灰双色 | `#556F5A #A4B9A9` | 低饱和对比 |
| 紫灰双色 | `#6A5F7D #B0A8C0` | 低饱和对比 |
| 自然柔和色 | `#7A947E #738BA8 #C8B9A7 #444444` | 干净克制 |

---

## 四学科预设

基于学科色彩语义惯例，从上述色板中组合的推荐方案。

### 交通 Transportation

| 色数 | 色值 | 语义 |
|------|------|------|
| 双色 | `#0073C2` + `#EFC000` | 蓝=基础设施，橙=警示流量 |
| 三色 | `#0073C2 #EFC000 #CD534C` | + 红=事故冲突 |
| 四色 | `#0073C2 #EFC000 #CD534C #868686` | + 灰=中性参考 |

### 安全 Safety

| 色数 | 色值 | 语义 |
|------|------|------|
| 双色 | `#D55E00` + `#009E73` | 橙=风险，绿=安全 |
| 三色 | `#8491B4 #D55E00 #009E73` | + 灰=中性参考 |
| 四色 | `#8491B4 #D55E00 #009E73 #0072B2` | + 蓝=系统 |

**注意**：安全领域的红绿必须叠加形状/线型冗余编码，不可仅靠色区分。

### AI · 人工智能

| 色数 | 色值 | 语义 |
|------|------|------|
| 双色 | `#3C5488` + `#8491B4` | 深蓝+浅蓝灰，NeurIPS 风格 |
| 三色 | `#3C5488 #8491B4 #CC79A7` | + 紫红强调 |
| 四色 | `#3C5488 #8491B4 #CC79A7 #00A087` | + 绿对比 |

### 人因 Human Factors

| 色数 | 色值 | 语义 |
|------|------|------|
| 双色 | `#DF8F44` + `#00A1D5` | 暖橙=人，冷蓝=系统 |
| 三色 | `#DF8F44 #B24745 #00A1D5` | + 红棕=认知负荷 |
| 四色 | `#DF8F44 #B24745 #00A1D5 #79AF97` | + 绿=正常状态 |

---

## 五类配色问题诊断

| 问题 | 检测方法 | 修复方案 |
|------|---------|---------|
| **彩虹/jet 色板** | 检查 cmap 是否为 jet/rainbow/hsv | 替换为 Viridis 或 Cividis |
| **红绿冲突** | 色盲模拟 + RGB 距离计算 | 替换为 Okabe-Ito 或叠加形状冗余 |
| **颜色过多 (>8)** | 统计色数 | 拆分面板或增加形状/线型编码 |
| **高饱和打印风险** | HSV 饱和度 >85% 检测 | 替换为科研色板中低饱和色 |
| **有序数据误用分类色** | 检查数据是否有自然排序 | 改用连续/发散色板 |

---

## 三步无障碍校验

### 1. 色盲模拟

模拟三种色觉缺陷下的颜色感知：

| 类型 | 俗称 | 影响人群 |
|------|------|---------|
| Protanopia | 红色盲 | 约 1% 男性 |
| Deuteranopia | 绿色盲 | 约 5% 男性 |
| Tritanopia | 蓝色盲 | 极罕见 |

### 2. 灰度检验

检查色板在黑白打印下的可区分性。灰度差 <0.15 的色对会被标记为冲突。

### 3. CMYK 校验

检查 RGB 色值转 CMYK 后的表现。K 值 >85% 预警（打印过暗），CMY 三值均 >90% 预警（接近纯黑）。

---

## 文件结构

```
scientific-color/
├── SKILL.md                       # 主入口：frontmatter + 双模式工作流
└── references/
    ├── palettes.md                # 18 套色板完整 HEX + 四学科映射 + 按色数索引
    ├── principles.md              # 三类色板原则 + 三色族框架 + 色轮 6 pattern
    ├── anti-patterns.md           # 5 类避坑清单 + 检测代码 + 修复方案
    ├── accessibility.md           # 色盲模拟 + 灰度检验 + CMYK 校验
    ├── diagnosis-rules.md         # 图片取色 → 问题检测 → 替换推荐 → 报告生成
    └── code-templates.md          # matplotlib + seaborn 代码模板
```

---

## 与其他 Skill 的对比

| 维度 | scientific-color | nature-figure | scientific-visualization |
|------|-----------------|---------------|------------------------|
| **定位** | 配色专家 | Nature 风格图表生成 | 通用出版级图表 |
| **色板数** | 18 套 | 6 套 | 依赖 matplotlib 默认 |
| **多期刊** | 7 期刊 | 仅 Nature | 无 |
| **多学科** | 4 学科预设 | 无 | 无 |
| **诊断模式** | ✅ 读图检测 | ❌ | ❌ |
| **色盲校验** | ✅ 系统化三步 | 仅限制红绿 | colorblind 主题 |
| **CMYK 校验** | ✅ | ❌ | ❌ |
| **图表布局** | ❌ | ✅ | ✅ |
| **字体/导出** | ❌ | ✅ SVG/PDF | ✅ |

本 Skill 不负责完整图表生成，专注于配色维度。与 nature-figure 互补——本 Skill 选色/诊断，nature-figure 布局/绘图。

---

## 色板来源依据

本 Skill 中的每个色板都经过同行评议或学术验证，不是设计师的审美偏好：

| 色板 | 发表来源 |
|------|---------|
| Okabe-Ito | Okabe & Ito, 2002；Nature Methods 推荐 |
| Paul Tol 系列 | Tol, 2021, SRON Technical Note SRON/EPS/TN/09-002 |
| Viridis / Cividis | van der Walt & Smith, 2015; Nuñez et al., 2018 (PLOS ONE) |
| Crameri Vik | Crameri, 2018, Geosci. Model Dev. |
| ggsci 期刊色板 | ggsci R 包，社区维护的期刊风格色板集合 |
| ColorBrewer | Brewer, 2002, colorbrewer2.org |

---

## 技术细节

- **色值验证**：141 个 HEX 全部通过格式校验
- **代码验证**：29 个 Python 代码块全部通过 `ast.parse` 语法检查
- **总行数**：2,069 行（SKILL.md + 6 个 references）
- **依赖**：诊断模式需要 `Pillow` + `scikit-learn`（KMeans 取色）
- **兼容性**：支持 Claude Code / Codex / WorkBuddy / 任何支持 SKILL.md 的 Agent

---

## FAQ

### Q: 这个 Skill 会帮我画图吗？

不会。本 Skill 专注于配色维度（选色 + 诊断 + 校验），不负责图表布局、字体、导出。如果需要画完整图，请配合 nature-figure 或 scientific-visualization 使用。

### Q: 诊断模式支持哪些图片格式？

支持 PNG、JPG、JPEG、BMP、TIFF 等常见格式。内部使用 Pillow 读取，sklearn KMeans 提取主色。

### Q: 色板可以自定义扩展吗？

可以。编辑 `references/palettes.md`，按现有格式添加新色板即可。Skill 会自动识别新增内容。

### Q: 为什么不收录设计网站的配色？

设计网站（如 amfe.space、biemoyu.com）的色值普遍高饱和（90%+），屏幕效果好但 CMYK 打印严重偏色，且非期刊来源，审稿人不认。本 Skill 只收录经学术验证的中低饱和色板。

### Q: 与 nature-figure 冲突吗？

不冲突，互补。nature-figure 的 `make_grouped_bar`、`make_trend` 等函数均接受 `colors` 参数，可直接传入本 Skill 输出的色值列表。

---

## License

MIT

---

## 致谢

本 Skill 的色板来源于以下开源项目和学术工作：

- [ggsci](https://github.com/nanxstats/ggsci) — R 包期刊色板
- [Paul Tol's Colour Schemes](https://sronpersonalpages.nl/~pault/) — SRON 技术笔记
- [ColorBrewer 2.0](https://colorbrewer2.org/) — 地图配色系统
- [nature-figure](https://github.com/Yuan1z0825/nature-skills) — Skill 结构参考
- [figures4papers](https://github.com/ChenLiu-1996/figures4papers) — Nature Machine Intelligence 生产脚本
- [Vizcept](https://vizcept.com/) — 科研配色生成器，色板选择逻辑参考
