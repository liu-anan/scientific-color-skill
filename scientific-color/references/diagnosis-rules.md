# 图片配色诊断规则

本文件定义"诊断模式"的完整流程：读取已有图片 → 提取主色 → 检测问题 → 给出替换方案。

这是本 skill 与其他绘图 skill（如 nature-figure）的核心差异——其他 skill 只生成图，不诊断图。

---

## 一、诊断流程总览

```
用户提供图片路径
      │
      ▼
步骤 1: 读取图片 → 提取主色值（聚类取 Top N）
      │
      ▼
步骤 2: 分析色值特征（饱和度 / 色相分布 / 亮度分布）
      │
      ▼
步骤 3: 对照 anti-patterns 检测问题
      ├── 彩虹/jet 色板?
      ├── 红绿冲突?
      ├── 颜色过多(>8)?
      ├── 高饱和打印风险?
      └── 有序数据误用分类色?
      │
      ▼
步骤 4: 匹配替换色板（按数据类型 × 学科 × 色数）
      │
      ▼
步骤 5: 输出诊断报告 + 替换方案 + 代码
```

---

## 二、步骤 1：提取图片主色

### 2.1 Python 取色代码

```python
from PIL import Image
from sklearn.cluster import KMeans
import numpy as np
from collections import Counter


def extract_dominant_colors(image_path, n_colors=8, resize_to=200):
    """
    从图片提取主色。

    参数
    ----
    image_path : str  — 图片路径
    n_colors   : int  — 提取色数
    resize_to  : int  — 缩放尺寸（加速聚类，不影响色值提取）

    返回
    ----
    list[dict] — [{hex, rgb, ratio}, ...] 按占比降序
    """
    img = Image.open(image_path).convert('RGB')
    img = img.resize((resize_to, resize_to))
    pixels = np.array(img).reshape(-1, 3)

    # 过滤接近纯白/纯黑的像素（背景干扰）
    mask = ~((pixels > 240).all(axis=1) | (pixels < 15).all(axis=1))
    pixels = pixels[mask]

    if len(pixels) < n_colors:
        n_colors = len(pixels)

    kmeans = KMeans(n_clusters=n_colors, random_state=42, n_init=10)
    kmeans.fit(pixels)

    # 按聚类大小排序
    counts = Counter(kmeans.labels_)
    total = sum(counts.values())

    colors = []
    for label, count in counts.most_common():
        rgb = kmeans.cluster_centers_[label].astype(int)
        hex_val = '#{:02X}{:02X}{:02X}'.format(*rgb)
        colors.append({
            'hex': hex_val,
            'rgb': tuple(rgb),
            'ratio': round(count / total, 3)
        })

    return colors


# 使用示例
if __name__ == '__main__':
    colors = extract_dominant_colors('/path/to/figure.png', n_colors=8)
    for c in colors:
        print(f"{c['hex']}  RGB{c['rgb']}  占比 {c['ratio']:.1%}")
```

### 2.2 输出示例

```
#E64B35  RGB(230, 75, 53)   占比 28.5%
#4DBBD5  RGB(77, 187, 213)  占比 22.3%
#00A087  RGB(0, 160, 135)   占比 18.1%
#3C5488  RGB(60, 84, 136)   占比 15.2%
#8491B4  RGB(132, 145, 180) 占比 10.8%
#FFFFFF  RGB(255,255,255)   占比 5.1%  (背景)
```

---

## 三、步骤 2：分析色值特征

对提取的色值做以下统计：

```python
import colorsys
from matplotlib.colors import hex2color


def analyze_color_features(colors):
    """
    分析色板的统计特征。

    返回
    ----
    dict — 饱和度/色相/亮度统计
    """
    hsv_list = []
    for c in colors:
        r, g, b = hex2color(c['hex'])
        h, s, v = colorsys.rgb_to_hsv(r, g, b)
        hsv_list.append({'hex': c['hex'], 'h': h, 's': s, 'v': v, 'ratio': c['ratio']})

    saturations = [c['s'] for c in hsv_list]
    hues = [c['h'] for c in hsv_list]
    values = [c['v'] for c in hsv_list]

    return {
        'colors': hsv_list,
        'avg_saturation': round(np.mean(saturations), 3),
        'max_saturation': round(max(saturations), 3),
        'hue_spread': round(max(hues) - min(hueses), 3),
        'avg_value': round(np.mean(values), 3),
        'n_colors': len(hsv_list),
    }
```

---

## 四、步骤 3：检测配色问题

按 `anti-patterns.md` 中的 5 类问题逐项检测：

```python
def diagnose_colors(colors):
    """
    对照 anti-patterns 检测配色问题。

    参数
    ----
    colors : list[dict] — extract_dominant_colors 的输出

    返回
    ----
    list[dict] — 检测到的问题列表
    """
    hex_list = [c['hex'] for c in colors]
    issues = []

    # 3.1 检测高饱和色
    for c in colors:
        r, g, b = hex2color(c['hex'])
        h, s, v = colorsys.rgb_to_hsv(r, g, b)
        if s > 0.85 and v > 0.5 and c['ratio'] > 0.05:
            issues.append({
                'type': 'high_saturation',
                'severity': 'warning',
                'color': c['hex'],
                'detail': f"饱和度 {s:.0%}，打印可能偏色",
                'fix': f"替换为科研色板中低饱和色"
            })

    # 3.2 检测红绿冲突
    from references.accessibility import check_palette_cb_safe
    cb_result = check_palette_cb_safe(hex_list)
    for deficiency, conflicts in cb_result.items():
        for c1, c2, dist in conflicts:
            issues.append({
                'type': 'red_green_conflict',
                'severity': 'error',
                'colors': (c1, c2),
                'detail': f"{deficiency} 下无法区分 (距离 {dist})",
                'fix': "替换为 Okabe-Ito 或叠加形状冗余编码"
            })

    # 3.3 检测颜色过多
    if len(hex_list) > 8:
        issues.append({
            'type': 'too_many_colors',
            'severity': 'warning',
            'detail': f"{len(hex_list)} 种颜色超过色盲安全上限",
            'fix': "拆分面板或使用形状/线型冗余编码"
        })

    # 3.4 检测彩虹色板特征
    # 彩虹色板的特征：色相均匀分布在整个色轮（h 范围接近 1.0）
    hsv_list = []
    for c in colors:
        r, g, b = hex2color(c['hex'])
        h, s, v = colorsys.rgb_to_hsv(r, g, b)
        hsv_list.append(h)
    if len(hsv_list) >= 5:
        hue_range = max(hsv_list) - min(hsv_list)
        if hue_range > 0.8:
            issues.append({
                'type': 'rainbow_palette',
                'severity': 'error',
                'detail': f"色相范围 {hue_range:.2f}，疑似彩虹色板",
                'fix': "如果是连续数据，替换为 Viridis；如果是分类数据，用 Okabe-Ito"
            })

    # 3.5 灰度检验
    grays = []
    for c in colors:
        r, g, b = hex2color(c['hex'])
        grays.append((c['hex'], 0.299*r + 0.587*g + 0.114*b))
    for i in range(len(grays)):
        for j in range(i+1, len(grays)):
            diff = abs(grays[i][1] - grays[j][1])
            if diff < 0.15:
                issues.append({
                    'type': 'grayscale_collision',
                    'severity': 'warning',
                    'colors': (grays[i][0], grays[j][0]),
                    'detail': f"灰度差仅 {diff:.3f}，黑白打印无法区分",
                    'fix': "叠加 hatch 或 marker 冗余编码"
                })

    return issues
```

---

## 五、步骤 4：匹配替换色板

根据检测结果，从 `palettes.md` 中匹配最优替换方案：

```python
def recommend_replacement(colors, issues, data_type='qualitative', discipline=None):
    """
    根据问题类型推荐替换色板。

    参数
    ----
    colors    : list[dict]
    issues    : list[dict] — diagnose_colors 的输出
    data_type : str — 'qualitative' | 'sequential' | 'diverging'
    discipline: str | None — 'transport' | 'safety' | 'ai' | 'human_factors'

    返回
    ----
    dict — 推荐色板信息
    """
    n_colors = len(colors)

    # 学科优先映射
    discipline_palettes = {
        'transport': {
            2: ['#0073C2', '#EFC000'],
            3: ['#0073C2', '#EFC000', '#CD534C'],
            4: ['#0073C2', '#EFC000', '#CD534C', '#868686'],
        },
        'safety': {
            2: ['#D55E00', '#009E73'],
            3: ['#8491B4', '#D55E00', '#009E73'],
            4: ['#8491B4', '#D55E00', '#009E73', '#0072B2'],
        },
        'ai': {
            2: ['#3C5488', '#8491B4'],
            3: ['#3C5488', '#8491B4', '#CC79A7'],
            4: ['#3C5488', '#8491B4', '#CC79A7', '#00A087'],
        },
        'human_factors': {
            2: ['#DF8F44', '#00A1D5'],
            3: ['#DF8F44', '#B24745', '#00A1D5'],
            4: ['#DF8F44', '#B24745', '#00A1D5', '#79AF97'],
        },
    }

    # 有严重问题（error）→ 必须替换
    has_error = any(i['severity'] == 'error' for i in issues)

    if has_error or True:  # 有任何问题都推荐替换
        # 学科映射优先
        if discipline and discipline in discipline_palettes:
            pal = discipline_palettes[discipline]
            if n_colors in pal:
                return {
                    'palette_name': f'{discipline} 预设',
                    'colors': pal[n_colors],
                    'reason': f'学科映射 + 色盲安全'
                }

        # 通用推荐
        if data_type == 'sequential':
            return {
                'palette_name': 'Viridis',
                'colors': ['#440154', '#3B528B', '#21908C', '#5DC863', '#FDE725'],
                'reason': '连续数据 + 感知均匀 + 色盲安全'
            }
        elif data_type == 'diverging':
            return {
                'palette_name': 'RdBu',
                'colors': ['#CA0020', '#F4A582', '#F7F7F7', '#92C5DE', '#0571B0'],
                'reason': '发散数据 + 色盲安全'
            }
        else:  # qualitative
            if n_colors <= 8:
                return {
                    'palette_name': 'Okabe-Ito',
                    'colors': ['#E69F00', '#56B4E9', '#009E73', '#F0E442',
                               '#0072B2', '#D55E00', '#CC79A7', '#000000'][:n_colors],
                    'reason': '定性数据 + 色盲安全金标准'
                }

    return None
```

---

## 六、步骤 5：输出诊断报告

```python
def generate_report(image_path, colors, issues, replacement):
    """生成诊断报告文本"""
    report = []
    report.append(f"# 配色诊断报告")
    report.append(f"\n**图片**: `{image_path}`")
    report.append(f"**提取色数**: {len(colors)}")
    report.append(f"\n## 提取的色值\n")
    report.append("| HEX | RGB | 占比 |")
    report.append("|-----|-----|------|")
    for c in colors:
        r, g, b = c['rgb']
        report.append(f"| {c['hex']} | ({r},{g},{b}) | {c['ratio']:.1%} |")

    report.append(f"\n## 检测到的问题\n")
    if not issues:
        report.append("未检测到配色问题，通过全部校验。")
    else:
        errors = [i for i in issues if i['severity'] == 'error']
        warnings = [i for i in issues if i['severity'] == 'warning']
        report.append(f"- 严重问题(error): {len(errors)} 个")
        report.append(f"- 警告(warning): {len(warnings)} 个\n")
        for i, issue in enumerate(issues, 1):
            report.append(f"### 问题 {i}: {issue['type']}")
            report.append(f"- **严重度**: {issue['severity']}")
            if 'color' in issue:
                report.append(f"- **色值**: {issue['color']}")
            if 'colors' in issue:
                report.append(f"- **色值对**: {issue['colors']}")
            report.append(f"- **详情**: {issue['detail']}")
            report.append(f"- **修复**: {issue['fix']}\n")

    if replacement:
        report.append(f"## 推荐替换色板\n")
        report.append(f"**色板名**: {replacement['palette_name']}")
        report.append(f"**选择理由**: {replacement['reason']}")
        report.append(f"**色值**: `{' '.join(replacement['colors'])}`")

    return '\n'.join(report)
```

---

## 七、诊断模式调用示例

用户说："帮我诊断这张图的配色 /path/to/figure.png"

```python
# 完整诊断流程
image_path = '/path/to/figure.png'

# 1. 提取色值
colors = extract_dominant_colors(image_path, n_colors=8)

# 2. 检测问题
issues = diagnose_colors(colors)

# 3. 推荐替换（假设用户是 AI 领域、定性数据）
replacement = recommend_replacement(colors, issues, data_type='qualitative', discipline='ai')

# 4. 生成报告
report = generate_report(image_path, colors, issues, replacement)
print(report)
```

诊断完成后，如需重新绘图，可将 `replacement['colors']` 传给 nature-figure 的 `colors` 参数，或直接使用 `code-templates.md` 中的模板。
