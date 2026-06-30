"""生成科研色板 SVG 预览图"""
import os

OUTPUT_DIR = os.path.join(os.path.dirname(__file__), "..", "assets")

PALETTES = [
    # 期刊色板
    {"group": "期刊色板", "name": "Okabe-Ito", "source": "Nature Methods · 色盲安全", "colors": ["#E69F00", "#56B4E9", "#009E73", "#F0E442", "#0072B2", "#D55E00", "#CC79A7", "#000000"]},
    {"group": "期刊色板", "name": "NPG", "source": "Nature Reviews Cancer", "colors": ["#E64B35", "#4DBBD5", "#00A087", "#3C5488", "#F39B7F", "#8491B4", "#91D1C2", "#DC0000", "#7E6148", "#B09C85"]},
    {"group": "期刊色板", "name": "Lancet", "source": "Lancet Oncology", "colors": ["#00468B", "#ED0000", "#42B540", "#0099B4", "#925E9F", "#FDAF91", "#ADB6B6", "#1B1919", "#525252"]},
    {"group": "期刊色板", "name": "JCO", "source": "J. Clinical Oncology", "colors": ["#0073C2", "#EFC000", "#868686", "#CD534C", "#7AA6DC", "#003C67", "#8F7700", "#4A6990", "#5F5697", "#AA6C3F"]},
    {"group": "期刊色板", "name": "AAAS", "source": "Science", "colors": ["#3B4992", "#EE0000", "#008B45", "#631879", "#008280", "#D4D4D4", "#BB0021", "#5F559B", "#A20056", "#808180"]},
    {"group": "期刊色板", "name": "NEJM", "source": "N. Engl. J. Med.", "colors": ["#BC3C29", "#0072B5", "#E18727", "#20854E", "#7876B1", "#6F99AD", "#FFDC91", "#EE4C97"]},
    {"group": "期刊色板", "name": "JAMA", "source": "JAMA", "colors": ["#374E55", "#DF8F44", "#00A1D5", "#B24745", "#79AF97", "#6A6599", "#80796B"]},
    # 学术标准
    {"group": "学术标准", "name": "Tol bright", "source": "SRON · 色盲安全", "colors": ["#4477AA", "#EE6677", "#228833", "#CCBB44", "#66CCEE", "#AA3377", "#BBBBBB"]},
    {"group": "学术标准", "name": "Tol vibrant", "source": "SRON · 色盲安全", "colors": ["#EE7733", "#0077BB", "#33BBEE", "#009988", "#CC3311", "#EE3377", "#BBBBBB"]},
    {"group": "学术标准", "name": "Tol muted", "source": "SRON · 色盲安全", "colors": ["#332288", "#66CCEE", "#009988", "#228833", "#CCBB44", "#999933", "#EE6677", "#882255", "#AA4499"]},
    {"group": "学术标准", "name": "Tol light", "source": "SRON · 浅色", "colors": ["#77AADD", "#EE8866", "#EEDD88", "#99DDFF", "#44BB99", "#BBCC33", "#FFAABB", "#AAAADD", "#DDDDDD"]},
    {"group": "学术标准", "name": "Tol pale", "source": "SRON · 背景/高亮", "colors": ["#BBCCEE", "#CCEEFF", "#CCDDAA", "#EEEEBB", "#CCCCCC", "#FFCCCC"]},
    {"group": "学术标准", "name": "CB Set2", "source": "ColorBrewer · 柔和粉彩", "colors": ["#66C2A5", "#FC8D62", "#8DA0CB", "#E78AC3", "#A6D854", "#FFD92F", "#E5C494", "#B3B3B3"]},
    {"group": "学术标准", "name": "CB Set1", "source": "ColorBrewer · 高对比", "colors": ["#E41A1C", "#377EB8", "#4DAF4A", "#984EA3", "#FF7F00", "#FFFF33", "#A65628", "#F781BF", "#999999"]},
    # 莫兰迪灰调
    {"group": "莫兰迪灰调", "name": "冷调莫兰迪", "source": "综述/模型图", "colors": ["#6B7A90", "#8A9A87", "#B8A99A", "#F8F6F2"]},
    {"group": "莫兰迪灰调", "name": "经典学术蓝", "source": "机制图/信号通路", "colors": ["#2E4A6E", "#3A5F8D", "#8EA3BF", "#F5F7FA", "#333333"]},
    {"group": "莫兰迪灰调", "name": "蓝灰/绿灰/紫灰", "source": "低饱和双色", "colors": ["#4A6480", "#A9B8D2", "#556F5A", "#A4B9A9", "#6A5F7D", "#B0A8C0"]},
    {"group": "莫兰迪灰调", "name": "自然柔和色", "source": "干净克制", "colors": ["#7A947E", "#738BA8", "#C8B9A7", "#444444"]},
]

# 学科预设
DISCIPLINES = [
    {"name": "交通 Transportation", "semantic": "蓝=工程, 橙=警示, 红=事故", "colors": ["#0073C2", "#EFC000", "#CD534C", "#868686"]},
    {"name": "安全 Safety", "semantic": "橙=风险, 绿=安全, 灰=参考", "colors": ["#8491B4", "#D55E00", "#009E73", "#0072B2"]},
    {"name": "AI · 人工智能", "semantic": "蓝紫族, NeurIPS 风格", "colors": ["#3C5488", "#8491B4", "#CC79A7", "#00A087"]},
    {"name": "人因 Human Factors", "semantic": "暖=人, 冷=系统", "colors": ["#DF8F44", "#B24745", "#00A1D5", "#79AF97"]},
]


def text_width(s):
    """估算文本宽度（每字符约 7px，中文字符约 12px）"""
    w = 0
    for ch in s:
        w += 12 if ord(ch) > 127 else 7
    return w


def generate_palette_svg():
    """生成所有色板的 SVG 总览图"""
    swatch_w = 50
    swatch_h = 28
    label_x = 20
    swatch_start_x = 160
    row_h = 52
    group_gap = 16

    # 计算总高度
    total_rows = len(PALETTES) + len(DISCIPLINES) + 2  # +2 for group headers
    total_h = total_rows * row_h + group_gap * 4 + 60

    svg_parts = [
        f'<svg viewBox="0 0 720 {total_h}" width="100%" xmlns="http://www.w3.org/2000/svg" role="img">',
        f'<title>科研色板总览</title>',
        f'<desc>18 套科研色板 + 4 学科预设的 HEX 色值预览</desc>',
        f'<style>',
        f'  .title{{font-family:ui-sans-serif,system-ui,sans-serif;font-size:16px;font-weight:600;fill:#2C2C2A}}',
        f'  .gname{{font-family:ui-sans-serif,system-ui,sans-serif;font-size:13px;font-weight:500;fill:#5F5E5A}}',
        f'  .pname{{font-family:ui-sans-serif,system-ui,sans-serif;font-size:12px;font-weight:500;fill:#2C2C2A}}',
        f'  .psrc{{font-family:ui-sans-serif,system-ui,sans-serif;font-size:10px;fill:#888780}}',
        f'  .hex{{font-family:ui-monospace,monospace;font-size:9px}}',
        f'</style>',
        f'<text class="title" x="20" y="28">Scientific Color Palettes — 18 套科研色板</text>',
    ]

    y = 52
    current_group = None

    # 色板
    for p in PALETTES:
        if p["group"] != current_group:
            current_group = p["group"]
            svg_parts.append(f'<text class="gname" x="20" y="{y}">{current_group}</text>')
            y += 20

        colors = p["colors"]
        n = len(colors)
        # 调整 swatch 宽度以适应
        avail_w = 720 - swatch_start_x - 20
        actual_sw = min(swatch_w, avail_w / n)

        # 色板名
        svg_parts.append(f'<text class="pname" x="{label_x}" y="{y + 12}">{p["name"]}</text>')
        svg_parts.append(f'<text class="psrc" x="{label_x}" y="{y + 26}">{p["source"]}</text>')

        # 色块
        for i, color in enumerate(colors):
            x = swatch_start_x + i * (actual_sw + 2)
            # 判断文字颜色（深色背景用白字）
            r, g, b = int(color[1:3], 16), int(color[3:5], 16), int(color[5:7], 16)
            lum = 0.299 * r + 0.587 * g + 0.114 * b
            txt_color = "#FFFFFF" if lum < 128 else "#333333"
            hex_label = color.upper()
            svg_parts.append(
                f'<rect x="{x:.0f}" y="{y}" width="{actual_sw:.0f}" height="{swatch_h}" '
                f'rx="3" fill="{color}" stroke="#E0E0E0" stroke-width="0.5"/>'
            )
            # HEX 文字（旋转或缩小）
            if actual_sw >= 40:
                svg_parts.append(
                    f'<text class="hex" x="{x + actual_sw/2:.0f}" y="{y + swatch_h/2 + 3:.0f}" '
                    f'text-anchor="middle" fill="{txt_color}">{hex_label}</text>'
                )

        y += row_h - 8

    # 分隔线
    y += 8
    svg_parts.append(f'<line x1="20" y1="{y}" x2="700" y2="{y}" stroke="#E0E0E0" stroke-width="1"/>')
    y += 20

    # 学科预设
    svg_parts.append(f'<text class="gname" x="20" y="{y}">四学科预设</text>')
    y += 22

    for d in DISCIPLINES:
        colors = d["colors"]
        n = len(colors)
        actual_sw = min(swatch_w, (720 - swatch_start_x - 20) / n)

        svg_parts.append(f'<text class="pname" x="{label_x}" y="{y + 12}">{d["name"]}</text>')
        svg_parts.append(f'<text class="psrc" x="{label_x}" y="{y + 26}">{d["semantic"]}</text>')

        for i, color in enumerate(colors):
            x = swatch_start_x + i * (actual_sw + 2)
            r, g, b = int(color[1:3], 16), int(color[3:5], 16), int(color[5:7], 16)
            lum = 0.299 * r + 0.587 * g + 0.114 * b
            txt_color = "#FFFFFF" if lum < 128 else "#333333"
            svg_parts.append(
                f'<rect x="{x:.0f}" y="{y}" width="{actual_sw:.0f}" height="{swatch_h}" '
                f'rx="3" fill="{color}" stroke="#E0E0E0" stroke-width="0.5"/>'
            )
            if actual_sw >= 40:
                svg_parts.append(
                    f'<text class="hex" x="{x + actual_sw/2:.0f}" y="{y + swatch_h/2 + 3:.0f}" '
                    f'text-anchor="middle" fill="{txt_color}">{color.upper()}</text>'
                )

        y += row_h - 8

    svg_parts.append("</svg>")

    return "\n".join(svg_parts)


if __name__ == "__main__":
    svg = generate_palette_svg()
    out_path = os.path.join(OUTPUT_DIR, "palettes-overview.svg")
    with open(out_path, "w") as f:
        f.write(svg)
    print(f"Generated: {out_path}")
    print(f"Size: {len(svg)} bytes")
