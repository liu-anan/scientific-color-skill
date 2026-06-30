# Scientific Color Skill

科研配色专家 — 一个面向科研插图配色的 AI Agent Skill，支持**色板推荐**与**图片配色诊断**双模式。

适用于 Claude Code、Codex、WorkBuddy 等支持 `SKILL.md` 的 AI 编程助手。

---

## 为什么需要这个 Skill

科研配图被审稿人退回，最常见的原因只有两个：**颜色太多** 和 **红绿冲突**。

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
cp -r scientific-color ~/.claude/skills/scientific-color
```

### Codex / 其他 Agent

```bash
# 方式一：npx skills-installer
npx skills-installer add your-username/scientific-color-skill

# 方式二：手动复制到 .agents/skills/
cp -r scientific-color .agents/skills/scientific-color
```

### WorkBuddy

```bash
cp -r scientific-color ~/.workbuddy/skills/scientific-color
```

安装后重启 AI 助手会话，Skill 自动被发现。

---

## 使用示例

### 推荐模式

```
用户：我在画一张 AI 领域的论文图，4 个方法对比，用什么颜色？

Skill 流程：
1. 识别数据类型 → 定性（方法对比）
2. 确认色数与学科 → 4 色，AI 领域
3. 匹配色板 → NPG 蓝紫族：#3C5488 #8491B4 #CC79A7 #00A087
4. 校验 → 色盲/灰度/CMYK 三步通过
5. 输出 → HEX 列表 + matplotlib 柱状图代码
```

### 诊断模式

```
用户：帮我检查这张图的颜色 /path/to/figure.png

Skill 流程：
1. 读取图片 → KMeans 聚类提取 8 个主色
2. 检测问题 → 发现 2 个高饱和色 + 1 个红绿冲突
3. 推荐替换 → Okabe-Ito 8 色
4. 输出 → 诊断报告 + 替换色板 + 代码
```

### 与 nature-figure 协同

```
用户：用 NPG 色板画一张 Nature 风格的分组柱状图

Skill 流程：
1. 本 Skill 输出色板：['#E64B35', '#4DBBD5', '#00A087', '#3C5488']
2. 传给 nature-figure：make_grouped_bar(ax, ..., colors=colors)
3. nature-figure 处理布局、字体、SVG 导出
```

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
- **依赖**：诊断模式需要 `Pillow` + `scikit-learn`（KMeans 取色）
- **兼容性**：支持 Claude Code / Codex / WorkBuddy / 任何支持 SKILL.md 的 Agent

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
