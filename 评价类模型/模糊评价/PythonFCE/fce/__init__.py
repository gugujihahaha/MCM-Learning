# -*- coding: utf-8 -*-
import sys, os, warnings
warnings.filterwarnings("ignore")

if sys.platform == "win32":
    try:
        sys.stdout.reconfigure(encoding="utf-8", errors="replace")
        sys.stderr.reconfigure(encoding="utf-8", errors="replace")
    except Exception:
        pass

import matplotlib
import matplotlib.font_manager as fm
import matplotlib.pyplot as plt

# 重建字体缓存 (解决 Windows 下中文不显示)
import glob as _glob
_cache_dir = matplotlib.get_cachedir()
for _f in _glob.glob(os.path.join(_cache_dir, "fontlist*.json")):
    try: os.remove(_f)
    except Exception: pass
fm._load_fontmanager(try_read_cache=False)

# 扫描并添加常见中文字体路径
_CHINESE_FONT_PATHS = [
    "C:/Windows/Fonts/simhei.ttf",
    "C:/Windows/Fonts/msyh.ttc",
    "C:/Windows/Fonts/msyhbd.ttc",
    "C:/Windows/Fonts/simsun.ttc",
    "C:/Windows/Fonts/simkai.ttf",
]
for _fp in _CHINESE_FONT_PATHS:
    if os.path.exists(_fp):
        try: fm.fontManager.addfont(_fp)
        except Exception: pass

_chinese_font = None
for _f in fm.fontManager.ttflist:
    if any(k in _f.name.lower() for k in ["simhei", "yahei", "noto sans cjk", "wenquanyi", "simsun"]):
        _chinese_font = _f.name
        break

if _chinese_font is None:
    _chinese_font = "DejaVu Sans"

plt.rcParams["font.sans-serif"] = [_chinese_font, "DejaVu Sans"]
plt.rcParams["font.family"] = "sans-serif"
plt.rcParams["axes.unicode_minus"] = False
plt.rcParams.update({
    "figure.dpi": 300, "savefig.dpi": 300, "savefig.bbox": "tight",
    "axes.spines.top": False, "axes.spines.right": False,
    "axes.labelsize": 11, "axes.titlesize": 13,
    "xtick.labelsize": 9, "ytick.labelsize": 9,
    "legend.fontsize": 9, "figure.titlesize": 15, "figure.titleweight": "bold",
})
print(f"[FCE] Chinese font: {_chinese_font}")

try:
    import seaborn as sns
    sns.set_theme(style="whitegrid", context="paper", font_scale=1.0,
                  rc={"font.sans-serif": [_chinese_font, "DejaVu Sans"],
                      "font.family": "sans-serif",
                      "axes.unicode_minus": False})
except ImportError:
    pass

from .membership import MembershipFunctions
from .weights import WeightMethods
from .operators import FuzzyOperators
from .evaluation import FuzzyComprehensiveEvaluation
from .utils import quick_fce, get_default_grade_names, grade_score_to_percent
from .visualization import (
    plot_membership_curves,
    plot_heatmap,
    plot_radar,
    plot_stacked_bar,
    plot_gauge,
    plot_dashboard,
    plot_score_comparison,
    plot_factor_waterfall,
    COLORS,
    GRADE_PALETTES,
)

__all__ = [
    "MembershipFunctions", "WeightMethods", "FuzzyOperators",
    "FuzzyComprehensiveEvaluation",
    "quick_fce", "get_default_grade_names", "grade_score_to_percent",
    "plot_membership_curves", "plot_heatmap", "plot_radar",
    "plot_stacked_bar", "plot_gauge", "plot_dashboard",
    "plot_score_comparison", "plot_factor_waterfall",
    "COLORS", "GRADE_PALETTES",
]
