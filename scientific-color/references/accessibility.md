# 无障碍校验：色盲模拟 + 灰度检验 + CMYK 打印

约 8% 男性、0.5% 女性存在色觉缺陷。Nature、Science、PNAS 等期刊在作者指南中已要求或强烈建议色盲可访问配图。本文件提供系统化的三步校验流程。

---

## 一、色盲模拟

### 1.1 三种色觉缺陷类型

| 类型 | 俗称 | 影响人群 | 受影响色对 |
|------|------|---------|-----------|
| Protanopia（红色盲） | 红色盲 | 约 1% 男性 | 红↔绿，红→暗黄 |
| Deuteranopia（绿色盲） | 绿色盲 | 约 5% 男性 | 红↔绿（最常见） |
| Tritanopia（蓝色盲） | 蓝色盲 | 极罕见 | 蓝↔黄 |

### 1.2 Python 模拟代码

```python
import numpy as np
from matplotlib.colors import hex2color, rgb2hex

def simulate_colorblindness(hex_color, deficiency='deuteranopia'):
    """
    模拟色盲视觉下的颜色感知。

    参数
    ----
    hex_color : str  — '#RRGGBB' 格式
    deficiency : str — 'protanopia' | 'deuteranopia' | 'tritanopia'

    返回
    ----
    str — 模拟后的 HEX 色值
    """
    # 色盲模拟矩阵（Hunt-Pointer-Eastwood 模型简化版）
    matrices = {
        'protanopia': np.array([
            [0.567, 0.433, 0.000],
            [0.558, 0.442, 0.000],
            [0.000, 0.242, 0.758]
        ]),
        'deuteranopia': np.array([
            [0.625, 0.375, 0.000],
            [0.700, 0.300, 0.000],
            [0.000, 0.300, 0.700]
        ]),
        'tritanopia': np.array([
            [0.950, 0.050, 0.000],
            [0.000, 0.433, 0.567],
            [0.000, 0.475, 0.525]
        ]),
    }

    rgb = np.array(hex2color(hex_color))
    simulated = matrices[deficiency] @ rgb
    simulated = np.clip(simulated, 0, 1)
    return rgb2hex(simulated)


def check_palette_cb_safe(colors):
    """
    检查色板在三种色盲视觉下的可区分性。

    参数
    ----
    colors : list[str] — HEX 色值列表

    返回
    ----
    dict — 每种色盲类型下不可区分的色对
    """
    issues = {}
    for deficiency in ['protanopia', 'deuteranopia', 'tritanopia']:
        simulated = [simulate_colorblindness(c, deficiency) for c in colors]
        conflicts = []
        for i in range(len(simulated)):
            for j in range(i + 1, len(simulated)):
                # 计算 RGB 欧氏距离
                r1, g1, b1 = hex2color(simulated[i])
                r2, g2, b2 = hex2color(simulated[j])
                dist = np.sqrt((r1-r2)**2 + (g1-g2)**2 + (b1-b2)**2)
                if dist < 0.1:  # 阈值：距离<0.1 视为不可区分
                    conflicts.append((colors[i], colors[j], round(dist, 3)))
        issues[deficiency] = conflicts
    return issues


# 使用示例
if __name__ == '__main__':
    palette = ['#0072B2', '#009E73', '#D55E00', '#CC79A7']  # Okabe-Ito 子集
    result = check_palette_cb_safe(palette)
    for deficiency, conflicts in result.items():
        if conflicts:
            print(f"{deficiency}: 发现 {len(conflicts)} 个冲突")
            for c1, c2, dist in conflicts:
                print(f"  {c1} ↔ {c2} (距离 {dist})")
        else:
            print(f"{deficiency}: 通过")
```

### 1.3 已知色盲安全色板

以下色板经设计即色盲安全，无需额外校验：

| 色板 | 来源 |
|------|------|
| Okabe-Ito（8色） | Nature Methods |
| Paul Tol bright（7色） | SRON 技术笔记 |
| Paul Tol vibrant（7色） | SRON 技术笔记 |
| Paul Tol muted（9色） | SRON 技术笔记 |
| Viridis / Cividis | matplotlib |
| RdBu / Crameri Vik | ColorBrewer / Crameri |

---

## 二、灰度转换检验

很多读者会把图打印成黑白。提交前必须在灰度模式下查看。

### 2.1 Python 灰度检验代码

```python
import numpy as np
from matplotlib.colors import hex2color

def to_grayscale(hex_color):
    """RGB → 灰度（感知亮度公式 ITU-R BT.601）"""
    r, g, b = hex2color(hex_color)
    return 0.299 * r + 0.587 * g + 0.114 * b


def check_grayscale_distinctness(colors, threshold=0.15):
    """
    检查色板在灰度下的可区分性。

    参数
    ----
    colors : list[str]
    threshold : float — 灰度差<此值视为不可区分

    返回
    ----
    list — 不可区分的色对
    """
    grays = [(c, to_grayscale(c)) for c in colors]
    conflicts = []
    for i in range(len(grays)):
        for j in range(i + 1, len(grays)):
            diff = abs(grays[i][1] - grays[j][1])
            if diff < threshold:
                conflicts.append((grays[i][0], grays[j][0], round(diff, 3)))
    return conflicts


# 使用示例
if __name__ == '__main__':
    # Okabe-Ito 在灰度下仍可区分（设计目标之一）
    okabe_ito = ['#E69F00', '#56B4E9', '#009E73', '#F0E442',
                 '#0072B2', '#D55E00', '#CC79A7']
    print("Okabe-Ito 灰度检验:", check_grayscale_distinctness(okabe_ito))

    # 高饱和设计色在灰度下会塌陷
    design_colors = ['#4facfe', '#00f2fe', '#43e97b', '#38ef7d']
    print("设计色灰度检验:", check_grayscale_distinctness(design_colors))
    # 预期: #4facfe ↔ #00f2fe 冲突, #43e97b ↔ #38ef7d 冲突
```

### 2.2 灰度不安全时的修复

当灰度检验不通过时，叠加 **hatch（填充图案）** 冗余编码：

```python
hatches = ['/', '\\', '.', 'x', 'o', '*', 'O', '+']
for bar, hatch in zip(bars, hatches):
    bar.set_hatch(hatch)
```

或叠加 **marker（点标记）** 冗余：

```python
markers = ['o', 's', '^', 'D', 'v', 'P', 'X', '<']
for line, marker in zip(lines, markers):
    line.set_marker(marker)
```

---

## 三、CMYK 打印校验

期刊最终用 CMYK 印刷，RGB 色值转换后可能偏色。重点关注 K（黑色）值。

### 3.1 RGB → CMYK 转换

```python
def rgb_to_cmyk(hex_color):
    """RGB HEX → CMYK 百分比"""
    r, g, b = [int(hex_color[i:i+2], 16) / 255 for i in (1, 3, 5)]

    k = 1 - max(r, g, b)
    if k == 1:  # 纯黑
        return (0, 0, 0, 100)

    c = (1 - r - k) / (1 - k)
    m = (1 - g - k) / (1 - k)
    y = (1 - b - k) / (1 - k)

    return (round(c * 100), round(m * 100), round(y * 100), round(k * 100))


def check_cmyk_print(hex_color, k_threshold=85):
    """
    检查色值在 CMYK 打印下的表现。

    参数
    ----
    hex_color : str
    k_threshold : int — K 值超过此值打印可能过暗

    返回
    ----
    dict — CMYK 值和预警信息
    """
    c, m, y, k = rgb_to_cmyk(hex_color)
    warnings = []
    if k > k_threshold:
        warnings.append(f"K={k}% 超过 {k_threshold}%，打印可能过暗")
    if c > 90 and m > 90 and y > 90:
        warnings.append("CMY 三值均>90%，打印接近纯黑，丢失色彩信息")

    return {
        'hex': hex_color,
        'cmyk': (c, m, y, k),
        'warnings': warnings
    }


# 使用示例
if __name__ == '__main__':
    # Viridis 高值端黄色在 CMYK 下 K 值正常
    print(check_cmyk_print('#FDE725'))  # Viridis 末端黄

    # 深色打印风险
    print(check_cmyk_print('#003C67'))  # JCO 深蓝，K 值较高
```

### 3.2 常见 CMYK 打印问题

| 问题 | 原因色值 | 表现 | 修复 |
|------|---------|------|------|
| 青绿偏灰 | `#00f2fe` `#43e97b` | 高饱和青绿转 CMYK 后 K 值升高，发灰 | 用 `#4DBBD5` / `#00A087` 替代 |
| 黄色消失 | `#FFFF33` `#F0E442` | 纯黄在白纸上对比度不足 | 加深为 `#CCBB44` 或加边框 |
| 深色塌黑 | `#1B1919` `#003C67` | K>85% 时细节丢失 | 提亮为 `#333333` / `#00468B` |
| 荧光色失真 | `#f093fb` `#ea84dd` | 荧光色无法用 CMYK 准确还原 | 用 `#CC79A7` / `#925E9F` 替代 |

---

## 四、完整校验流程

提交前依次执行：

```
1. 色盲模拟  → check_palette_cb_safe(colors)
2. 灰度检验  → check_grayscale_distinctness(colors)
3. CMYK 校验 → check_cmyk_print(hex_color) 逐色检查
4. 饱和度检查 → check_high_saturation(colors)  （见 anti-patterns.md）
```

四步全通过即可投稿。任一步不通过，参考对应修复方案，或直接换用 Okabe-Ito / Paul Tol muted（设计即通过全部校验）。
