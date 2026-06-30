# matplotlib + seaborn 代码模板

本文件提供可直接复制运行的代码模板，涵盖色板应用、各图表类型、以及与 nature-figure 的协同。

---

## 一、通用色板应用函数

```python
import matplotlib.pyplot as plt
import matplotlib.colors as mcolors
from matplotlib.colors import ListedColormap
import numpy as np


# ── 科研色板快捷定义 ──────────────────────────────────────────

PALETTES = {
    # 期刊色板
    'okabe_ito': ['#E69F00', '#56B4E9', '#009E73', '#F0E442',
                  '#0072B2', '#D55E00', '#CC79A7', '#000000'],
    'npg':       ['#E64B35', '#4DBBD5', '#00A087', '#3C5488',
                  '#F39B7F', '#8491B4', '#91D1C2', '#DC0000',
                  '#7E6148', '#B09C85'],
    'lancet':    ['#00468B', '#ED0000', '#42B540', '#0099B4',
                  '#925E9F', '#FDAF91', '#ADB6B6', '#1B1919', '#525252'],
    'jco':       ['#0073C2', '#EFC000', '#868686', '#CD534C',
                  '#7AA6DC', '#003C67', '#8F7700', '#4A6990',
                  '#5F5697', '#AA6C3F'],
    'aaas':      ['#3B4992', '#EE0000', '#008B45', '#631879',
                  '#008280', '#D4D4D4', '#BB0021', '#5F559B',
                  '#A20056', '#808180'],
    'nejm':      ['#BC3C29', '#0072B5', '#E18727', '#20854E',
                  '#7876B1', '#6F99AD', '#FFDC91', '#EE4C97'],
    'jama':      ['#374E55', '#DF8F44', '#00A1D5', '#B24745',
                  '#79AF97', '#6A6599', '#80796B'],
    # Paul Tol
    'tol_bright':  ['#4477AA', '#EE6677', '#228833', '#CCBB44',
                    '#66CCEE', '#AA3377', '#BBBBBB'],
    'tol_vibrant': ['#EE7733', '#0077BB', '#33BBEE', '#009988',
                    '#CC3311', '#EE3377', '#BBBBBB'],
    'tol_muted':   ['#332288', '#66CCEE', '#009988', '#228833',
                    '#CCBB44', '#999933', '#EE6677', '#882255', '#AA4499'],
    'tol_light':   ['#77AADD', '#EE8866', '#EEDD88', '#99DDFF',
                    '#44BB99', '#BBCC33', '#FFAABB', '#AAAADD', '#DDDDDD'],
    'tol_pale':    ['#BBCCEE', '#CCEEFF', '#CCDDAA', '#EEEEBB',
                    '#CCCCCC', '#FFCCCC'],
    # ColorBrewer
    'cb_set2': ['#66C2A5', '#FC8D62', '#8DA0CB', '#E78AC3',
                '#A6D854', '#FFD92F', '#E5C494', '#B3B3B3'],
    'cb_set1': ['#E41A1C', '#377EB8', '#4DAF4A', '#984EA3',
                '#FF7F00', '#FFFF33', '#A65628', '#F781BF', '#999999'],
    # 莫兰迪灰调
    'morandi_cool':   ['#6B7A90', '#8A9A87', '#B8A99A', '#F8F6F2'],
    'academic_blue':  ['#2E4A6E', '#3A5F8D', '#8EA3BF', '#F5F7FA', '#333333'],
    'duo_blue_gray':  ['#4A6480', '#A9B8D2'],
    'duo_green_gray': ['#556F5A', '#A4B9A9'],
    'duo_purple_gray': ['#6A5F7D', '#B0A8C0'],
    'nature_soft':    ['#7A947E', '#738BA8', '#C8B9A7', '#444444'],
}


def apply_palette(palette_name, n_colors=None):
    """
    获取色板的前 N 个颜色。

    参数
    ----
    palette_name : str — PALETTES 中的键名
    n_colors     : int | None — 取前 N 色，None 取全部

    返回
    ----
    list[str] — HEX 色值列表
    """
    colors = PALETTES[palette_name]
    if n_colors:
        colors = colors[:n_colors]
    return colors


def make_cmap(colors, name='custom'):
    """将 HEX 列表转为 matplotlib ListedColormap（用于热图等）"""
    return ListedColormap(colors, name=name)


def set_seaborn_palette(palette_name, n_colors=None):
    """设置 seaborn 全局色板"""
    import seaborn as sns
    colors = apply_palette(palette_name, n_colors)
    sns.set_palette(sns.color_palette(colors))
    return colors
```

---

## 二、matplotlib 基础样式

```python
def apply_publication_style(font_size=10, axes_linewidth=1.2):
    """应用科研出版物基础样式（不强制 Nature 字体）"""
    plt.rcParams.update({
        'font.family': 'sans-serif',
        'font.sans-serif': ['Arial', 'DejaVu Sans', 'Liberation Sans'],
        'font.size': font_size,
        'axes.linewidth': axes_linewidth,
        'axes.spines.top': False,
        'axes.spines.right': False,
        'legend.frameon': False,
        'svg.fonttype': 'none',  # SVG 文字保持可编辑
        'figure.dpi': 100,
        'savefig.dpi': 300,
    })
```

---

## 三、各图表类型模板

### 3.1 分组柱状图

```python
def plot_grouped_bar(categories, series, labels,
                     palette='okabe_ito', ylabel='Value',
                     figsize=(6, 4), annotate=False):
    """
    分组柱状图。

    参数
    ----
    categories : list[str]  — x 轴类别名
    series     : list[array] — 每组数据
    labels     : list[str]  — 图例标签
    palette    : str — PALETTES 键名
    """
    apply_publication_style()
    colors = apply_palette(palette, n_colors=len(series))

    fig, ax = plt.subplots(figsize=figsize)
    x = np.arange(len(categories))
    width = 0.8 / len(series)

    for i, (vals, label, color) in enumerate(zip(series, labels, colors)):
        offset = (i - (len(series) - 1) / 2) * width
        bars = ax.bar(x + offset, vals, width, label=label,
                      color=color, edgecolor='#333333', linewidth=0.8)
        if annotate:
            for bar, val in zip(bars, vals):
                ax.text(bar.get_x() + bar.get_width() / 2,
                        bar.get_height() + 0.01,
                        f'{val:.2f}', ha='center', va='bottom',
                        fontsize=8)

    ax.set_xticks(x)
    ax.set_xticklabels(categories)
    ax.set_ylabel(ylabel)
    ax.legend(loc='best', frameon=False)
    fig.tight_layout()
    return fig, ax


# 使用示例
if __name__ == '__main__':
    cats = ['Method A', 'Method B', 'Method C']
    series = [[85, 78, 92], [72, 88, 80]]
    labels = ['Ours', 'Baseline']
    fig, ax = plot_grouped_bar(cats, series, labels, palette='npg')
    fig.savefig('./figures/grouped_bar.png', dpi=300, bbox_inches='tight')
    plt.close(fig)
```

### 3.2 多系列折线图

```python
def plot_trend(x, y_series, labels,
               palette='tol_muted', xlabel=None, ylabel=None,
               figsize=(6, 4), lw=2, marker='o', markersize=6):
    """
    多系列折线图。
    """
    apply_publication_style()
    colors = apply_palette(palette, n_colors=len(y_series))

    fig, ax = plt.subplots(figsize=figsize)
    for y, label, color in zip(y_series, labels, colors):
        y = np.asarray(y)
        if y.ndim == 2:
            mean, std = y.mean(0), y.std(0)
            ax.plot(x, mean, color=color, lw=lw, marker=marker,
                    markersize=markersize, label=label)
            ax.fill_between(x, mean - std, mean + std,
                            color=color, alpha=0.15)
        else:
            ax.plot(x, y, color=color, lw=lw, marker=marker,
                    markersize=markersize, label=label)

    if xlabel:
        ax.set_xlabel(xlabel)
    if ylabel:
        ax.set_ylabel(ylabel)
    ax.legend(loc='best', frameon=False)
    fig.tight_layout()
    return fig, ax
```

### 3.3 热图（连续 / 发散）

```python
def plot_heatmap(matrix, x_labels=None, y_labels=None,
                 cmap='viridis', diverging=False, center=0,
                 figsize=(6, 5), annotate=False, fmt='.2f'):
    """
    热图。

    参数
    ----
    diverging : bool — True 用发散色板(RdBu_r), False 用连续色板
    center    : float — 发散色板的中点
    """
    apply_publication_style()
    if diverging:
        cmap = 'RdBu_r'

    fig, ax = plt.subplots(figsize=figsize)
    if diverging:
        vmax = max(abs(np.min(matrix)), abs(np.max(matrix)))
        im = ax.imshow(matrix, cmap=cmap, vmin=-vmax, vmax=vmax, aspect='auto')
    else:
        im = ax.imshow(matrix, cmap=cmap, aspect='auto')

    cbar = fig.colorbar(im, ax=ax, shrink=0.8)
    cbar.ax.tick_params(labelsize=8)

    if x_labels:
        ax.set_xticks(range(len(x_labels)))
        ax.set_xticklabels(x_labels, rotation=30, ha='right')
    if y_labels:
        ax.set_yticks(range(len(y_labels)))
        ax.set_yticklabels(y_labels)

    if annotate:
        for i in range(matrix.shape[0]):
            for j in range(matrix.shape[1]):
                val = matrix[i, j]
                # 根据背景亮度选择文字颜色
                norm_val = (val - matrix.min()) / (matrix.max() - matrix.min() + 1e-9)
                text_color = 'white' if norm_val < 0.5 else 'black'
                ax.text(j, i, format(val, fmt), ha='center', va='center',
                        fontsize=7, color=text_color)

    ax.set_frame_on(False)
    fig.tight_layout()
    return fig, ax
```

### 3.4 散点图（含颜色映射）

```python
def plot_scatter(x, y, c=None, palette='viridis',
                 xlabel=None, ylabel=None, figsize=(6, 5)):
    """
    散点图。c 为数值时用连续色映射，c 为分类时用定性色板。
    """
    apply_publication_style()
    fig, ax = plt.subplots(figsize=figsize)

    if c is not None and np.issubdtype(np.array(c).dtype, np.number):
        # 数值 → 连续色
        sc = ax.scatter(x, y, c=c, cmap=palette, edgecolors='white',
                        linewidth=0.5, alpha=0.8)
        cbar = fig.colorbar(sc, ax=ax, shrink=0.8)
    else:
        # 无 c 参数 → 单色散点
        if c is None:
            color = apply_palette('npg', n_colors=1)[0]
            ax.scatter(x, y, c=color, edgecolors='white',
                       linewidth=0.5, alpha=0.8)
        else:
            # 分类 c → 每类用定性色板的不同色
            categories = list(dict.fromkeys(c))  # 保序去重
            colors = apply_palette(palette if palette in PALETTES else 'npg',
                                   n_colors=len(categories))
            cat_to_color = {cat: col for cat, col in zip(categories, colors)}
            point_colors = [cat_to_color[val] for val in c]
            ax.scatter(x, y, c=point_colors, edgecolors='white',
                       linewidth=0.5, alpha=0.8)

    if xlabel:
        ax.set_xlabel(xlabel)
    if ylabel:
        ax.set_ylabel(ylabel)
    fig.tight_layout()
    return fig, ax
```

---

## 四、seaborn 模板

### 4.1 设置 seaborn 色板

```python
import seaborn as sns

# 全局设置
set_seaborn_palette('npg', n_colors=4)
# 等价于: sns.set_palette(sns.color_palette(['#E64B35', '#4DBBD5', '#00A087', '#3C5488']))

# 或在绘图时指定
sns.boxplot(data=df, x='group', y='value',
            palette=apply_palette('jama', n_colors=3))
```

### 4.2 seaborn + 科研色板组合

```python
def plot_violin_seaborn(df, x, y, palette='lancet', figsize=(6, 5)):
    """小提琴图 + 散点"""
    apply_publication_style()
    colors = apply_palette(palette, n_colors=df[x].nunique())

    fig, ax = plt.subplots(figsize=figsize)
    sns.violinplot(data=df, x=x, y=y, palette=colors,
                   inner=None, alpha=0.6, ax=ax)
    sns.stripplot(data=df, x=x, y=y, color='#333333',
                  size=3, alpha=0.5, ax=ax)
    ax.set_xlabel('')
    fig.tight_layout()
    return fig, ax
```

---

## 五、与 nature-figure 协同

如果已安装 nature-figure skill，可把我们的色板传给它使用。nature-figure 的绘图函数（`make_grouped_bar`、`make_trend` 等）均接受 `colors` 参数，可直接传入本 skill 输出的 HEX 列表。

**使用步骤**：

1. 用本 skill 选色，获得 HEX 列表
2. 将色值列表传给 nature-figure 函数的 `colors` 参数

```python
# 步骤 1：用本 skill 的色板定义（从 code-templates.md §一 复制 PALETTES 和 apply_palette）
colors = apply_palette('npg', n_colors=4)
# colors = ['#E64B35', '#4DBBD5', '#00A087', '#3C5488']

# 步骤 2：传给 nature-figure 的绘图函数
# 注意：需先从 nature-figure 的 references/api.md 中提取并加载以下函数
#   apply_publication_style()
#   make_grouped_bar()
#   finalize_figure()
# 加载方式：手动从 api.md 复制 Python 代码块到当前脚本，或用 exec 运行提取后的 .py 文件

# apply_publication_style(font_size=16, axes_linewidth=2.5)
#
# fig, ax = plt.subplots(figsize=(10, 6))
# make_grouped_bar(
#     ax,
#     categories=['Method A', 'Method B', 'Method C'],
#     series=[vals1, vals2, vals3, vals4],
#     labels=['Method1', 'Method2', 'Method3', 'Method4'],
#     colors=colors  # ← 我们的色板传入这里
# )
# finalize_figure(fig, './figures/nature_style_with_custom_palette')
```
    categories=['A', 'B', 'C'],
    series=[vals1, vals2, vals3, vals4],
    labels=['Method1', 'Method2', 'Method3', 'Method4'],
    colors=colors  # ← 我们的色板传入这里
)
# finalize_figure(fig, './figures/nature_style_with_custom_palette')
```

---

## 六、完整可运行示例

```python
"""完整示例：用 NPG 色板画分组柱状图"""
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
import numpy as np
import os

# 复制本文件中的 apply_publication_style 和 PALETTES 定义
# ...

if __name__ == '__main__':
    os.makedirs('./figures', exist_ok=True)

    apply_publication_style(font_size=12)

    categories = ['Baseline', 'Method A', 'Method B', 'Ours']
    accuracy = [72.3, 78.5, 81.2, 89.7]
    f1_score = [68.1, 75.3, 79.8, 87.4]

    colors = apply_palette('npg', n_colors=4)

    fig, ax = plt.subplots(figsize=(7, 4.5))
    x = np.arange(len(categories))
    width = 0.35

    ax.bar(x - width/2, accuracy, width, label='Accuracy',
           color=colors[0], edgecolor='#333', linewidth=0.8)
    ax.bar(x + width/2, f1_score, width, label='F1 Score',
           color=colors[2], edgecolor='#333', linewidth=0.8)

    ax.set_xticks(x)
    ax.set_xticklabels(categories)
    ax.set_ylabel('Score (%)')
    ax.set_ylim(60, 95)
    ax.legend(frameon=False)

    fig.tight_layout()
    fig.savefig('./figures/example_npg_bar.png', dpi=300, bbox_inches='tight')
    plt.close(fig)
    print("已保存到 ./figures/example_npg_bar.png")
```
