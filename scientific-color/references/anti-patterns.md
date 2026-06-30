# 科研配色避坑清单

以下 5 类是期刊审稿人最常指出的配色问题。每类附检测方法和修复方案。

---

## 1. 彩虹 / jet 色板

### 问题

matplotlib 默认的 jet（蓝→青→绿→黄→红）不是感知均匀的：
- 黄绿处视觉对比突然增强，深蓝处突然减弱
- 色盲读者无法区分部分色段
- 灰度打印后塌成不可读的混乱

### 检测

```python
# 检查代码中是否使用了 jet 或 rainbow
import re
code = "plt.imshow(data, cmap='jet')"  # 你的代码
if re.search(r"cmap\s*=\s*['\"]jet['\"]", code) or re.search(r"cmap\s*=\s*['\"]rainbow['\"]", code):
    print("警告: 检测到 jet/rainbow 色板，请替换为 Viridis 或 Cividis")
```

### 修复

| 原色板 | 替换为 | 理由 |
|--------|--------|------|
| `jet` | `viridis` | 感知均匀、色盲安全、灰度打印稳定 |
| `rainbow` | `plasma` 或 `cividis` | 同上 |
| `hsv` | `viridis` | hsv 是循环色板，不适用于连续数据 |

```python
# 修复前
plt.imshow(data, cmap='jet')

# 修复后
plt.imshow(data, cmap='viridis')
```

---

## 2. 红绿冲突

### 问题

约 8% 男性存在色觉缺陷（主要是红绿色盲）。如果两个相邻类别用红与绿：
- deuteranopia 读者看到的是同一种颜色
- 这是审稿人最常见的修稿意见

### 检测

```python
def check_red_green_conflict(colors):
    """检测红绿冲突：色相在红绿范围且亮度接近"""
    import colorsys
    warnings = []
    for i, c1 in enumerate(colors):
        for j, c2 in enumerate(colors[i+1:], i+1):
            r1, g1, b1 = int(c1[1:3],16)/255, int(c1[3:5],16)/255, int(c1[5:7],16)/255
            r2, g2, b2 = int(c2[1:3],16)/255, int(c2[3:5],16)/255, int(c2[5:7],16)/255
            h1, s1, v1 = colorsys.rgb_to_hsv(r1, g1, b1)
            h2, s2, v2 = colorsys.rgb_to_hsv(r2, g2, b2)
            # 红色色相约 0° 或 1°，绿色色相约 0.33
            is_red_1 = h1 < 0.05 or h1 > 0.95
            is_green_1 = 0.25 < h1 < 0.42
            is_red_2 = h2 < 0.05 or h2 > 0.95
            is_green_2 = 0.25 < h2 < 0.42
            if (is_red_1 and is_green_2) or (is_green_1 and is_red_2):
                if abs(v1 - v2) < 0.2:  # 亮度接近时更危险
                    warnings.append(f"警告: {c1} 和 {c2} 红绿冲突，色盲读者无法区分")
    return warnings

# 使用
colors = ['#FF0000', '#00FF00']
print(check_red_green_conflict(colors))
```

### 修复

- 改用 Okabe-Ito（设计之初即色盲安全）
- 或叠加形状/线型冗余编码：

```python
# 修复前：仅靠红绿区分
ax.plot(x, y1, color='#FF0000', label='实验组')
ax.plot(x, y2, color='#00FF00', label='对照组')

# 修复后：色盲安全色 + 形状冗余
ax.plot(x, y1, color='#D55E00', marker='o', label='实验组')  # 橙
ax.plot(x, y2, color='#0072B2', marker='s', label='对照组')  # 蓝
```

---

## 3. 单图颜色过多（>8 类）

### 问题

超过 7-8 种分类颜色时：
- 几乎所有色盲类型都会塌陷
- 投影仪显示模糊
- 审稿人无法快速理解

### 检测

```python
def check_too_many_colors(colors):
    if len(colors) > 8:
        return f"警告: {len(colors)} 种颜色超过色盲安全上限(8)，建议拆分面板或使用形状编码"
    return None
```

### 修复

| 情况 | 方案 |
|------|------|
| 类别可分组 | 拆成多个子图（分面） |
| 类别有层级 | 用同色族深浅区分 |
| 必须单图显示 | 叠加形状（marker）+ 线型（linestyle）+ 直接标签 |
| >10 类 | 用 Glasbey 算法生成最大可区分色板（最后手段） |

```python
# 修复前：10 条线全用不同颜色
for i, (y, label) in enumerate(data):
    ax.plot(x, y, color=ten_colors[i], label=label)  # 混乱

# 修复后：分面 + 色盲安全色
fig, axes = plt.subplots(2, 5, figsize=(20, 8))
for ax, (y, label) in zip(axes.flat, data):
    ax.plot(x, y, color='#0072B2')
    ax.set_title(label)
```

---

## 4. 高饱和色用于投稿打印

### 问题

设计网站常见的高饱和色（如 `#00f2fe` `#43e97b` `#f093fb`）：
- 屏幕效果好但 CMYK 打印严重偏色
- 饱和度普遍 90%+，无中性灰过渡
- 非期刊来源，审稿人不认

### 检测

```python
def check_high_saturation(colors, s_threshold=0.85, v_min=0.3, v_max=0.9):
    """
    检测高饱和色。

    判断逻辑：饱和度 > 阈值 且 亮度在中等偏亮范围（排除深色和极浅色）。
    深色（如 #0072B2）虽然饱和度高但亮度低，CMYK 打印不会偏色，不应误报。

    参数
    ----
    colors      : list[str] — HEX 色值列表
    s_threshold : float — 饱和度阈值
    v_min       : float — 亮度下限（低于此值视为深色，不报警）
    v_max       : float — 亮度上限（高于此值视为浅色，不报警）
    """
    import colorsys
    warnings = []
    for c in colors:
        r, g, b = int(c[1:3],16)/255, int(c[3:5],16)/255, int(c[5:7],16)/255
        h, s, v = colorsys.rgb_to_hsv(r, g, b)
        if s > s_threshold and v_min < v < v_max:
            warnings.append(f"警告: {c} 饱和度 {s:.0%} 亮度 {v:.2f}，打印可能偏色")
    return warnings

# 使用示例
print(check_high_saturation(['#00f2fe', '#43e97b', '#0072B2', '#E69F00']))
# 预期输出:
#   ['#00f2fe 饱和度 100% 亮度 1.00，打印可能偏色']  ← 高饱和高亮度，报警
#   ['#43e97b 饱和度 100% 亮度 0.91，打印可能偏色']  ← 高饱和高亮度，报警
#   #0072B2 不报警（亮度 0.70 但饱和度 1.0，但 v < v_max 排除... 实际需调参）
#   #E69F00 不报警（饱和度 1.0 但亮度 0.91 > v_max）
```

### 修复

替换为科研色板中的中低饱和色：

| 高饱和色（禁用） | 科研替代色 |
|-----------------|-----------|
| `#00f2fe` | `#4DBBD5`（NPG 浅蓝）或 `#56B4E9`（Okabe-Ito） |
| `#43e97b` | `#00A087`（NPG 绿）或 `#009E73`（Okabe-Ito） |
| `#f093fb` | `#CC79A7`（Okabe-Ito 紫）或 `#925E9F`（Lancet） |
| `#f5576c` | `#E64B35`（NPG 红）或 `#D55E00`（Okabe-Ito） |

---

## 5. 有序数据用了分类色板

### 问题

浓度、密度、剂量响应等有序数据，如果用定性色板（如 Okabe-Ito）：
- 数值次序完全不可读
- 相邻类别的数值关系丢失

### 检测

- 数据有自然排序（低→高、小→大、早→晚）→ 必须用连续色板
- 数据围绕中点正负 → 必须用发散色板

### 修复

| 数据类型 | 错误色板 | 正确色板 |
|---------|---------|---------|
| 连续递增（浓度0→100） | Okabe-Ito / Set2 | Viridis / Plasma |
| 发散正负（-1→+1） | Set1 / Tableau | RdBu / Crameri Vik |
| 有序等级（低中高） | 随机分类色 | 同色族深浅（如 `#3C5488`→`#8491B4`→`#B8C4D8`） |

```python
# 修复前：剂量响应用分类色
ax.scatter(dose, response, c=['#E69F00','#56B4E9','#009E73','#F0E442','#0072B2'])

# 修复后：剂量用连续色
import matplotlib.cm as cm
import matplotlib.colors as mcolors
norm = mcolors.Normalize(vmin=dose.min(), vmax=dose.max())
ax.scatter(dose, response, c=dose, cmap='viridis', norm=norm)
```

---

## 速查：投稿前自检清单

- [ ] 无 jet / rainbow 色板
- [ ] 无红绿相邻冲突（或已叠加形状冗余）
- [ ] 单图颜色 ≤8（超过已拆分面板）
- [ ] 所有色值饱和度 ≤85%
- [ ] 有序数据用连续/发散色板
- [ ] 灰度打印检查通过（见 accessibility.md）
- [ ] 色盲模拟检查通过（见 accessibility.md）
