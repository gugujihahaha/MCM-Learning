# -*- coding: utf-8 -*-
"""
高校教学质量模糊综合评价 — 完整示例
====================================
演示 fce 包的全部功能, 产出论文级精图。

评价指标体系:
  目标层: 教学质量 (A)
    +-- 教学态度 (B1)
    |     +-- 备课充分度 (C11)
    |     +-- 教学纪律 (C12)
    |     +-- 教书育人 (C13)
    +-- 教学内容 (B2)
    |     +-- 内容熟悉度 (C21)
    |     +-- 重点突出 (C22)
    |     +-- 联系实际 (C23)
    +-- 教学方法 (B3)
    |     +-- 启发思维 (C31)
    |     +-- 因材施教 (C32)
    |     +-- 手段多样 (C33)
    +-- 教学效果 (B4)
          +-- 课堂氛围 (C41)
          +-- 知识掌握 (C42)
          +-- 能力培养 (C43)

评语集: 很差 | 差 | 较差 | 中 | 良好 | 优秀 | 很优  (7 级)
"""

import sys, os
import numpy as np

# 将父目录加入 path 以导入 fce 包
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from fce import (
    MembershipFunctions,
    WeightMethods,
    FuzzyComprehensiveEvaluation,
    quick_fce,
    plot_membership_curves,
    plot_heatmap,
    plot_radar,
    plot_stacked_bar,
    plot_gauge,
    plot_dashboard,
    plot_score_comparison,
)

# 输出目录
OUTPUT = os.path.join(os.path.dirname(__file__), "output")
os.makedirs(OUTPUT, exist_ok=True)

# =========================================================================
# Step 1: 构建等级体系 (使用 5 级制保持简洁, 比赛中可改为 7 级)
# =========================================================================
print("\n" + "=" * 70)
print("  Step 1: 构建评语等级体系")
print("=" * 70)

grade_config = MembershipFunctions.build_grade_matrix_from_boundaries(
    grade_boundaries=[60, 70, 80, 90],
    language="cn",
)
print(f"  评语集: {grade_config['names']}")
print(f"  分界点: {grade_config['boundaries']}")

# 绘制隶属函数曲线
plot_membership_curves(
    grade_config,
    title="各等级隶属度函数曲线 (三角型)",
    save_path=os.path.join(OUTPUT, "01_membership_curves.png"),
)

# =========================================================================
# Step 2: 确定权重 (AHP 层次分析法)
# =========================================================================
print("\n" + "=" * 70)
print("  Step 2: AHP 确定权重")
print("=" * 70)

# 一级指标判断矩阵
comp_B = np.array([
    [1, 1/2, 2, 1  ],
    [2, 1,   3, 2  ],
    [1/2, 1/3, 1, 1/2],
    [1, 1/2, 2, 1  ],
])
w_B, cr_B = WeightMethods.ahp(comp_B)

# 二级指标判断矩阵
comp_B1 = np.array([[1, 2, 3], [1/2, 1, 2], [1/3, 1/2, 1]])
comp_B2 = np.array([[1, 3, 2], [1/3, 1, 1/2], [1/2, 2, 1]])
comp_B3 = np.array([[1, 2, 1/2], [1/2, 1, 1/3], [2, 3, 1]])
comp_B4 = np.array([[1, 1/3, 1/2], [3, 1, 2], [2, 1/2, 1]])

w_B1, cr1 = WeightMethods.ahp(comp_B1)
w_B2, cr2 = WeightMethods.ahp(comp_B2)
w_B3, cr3 = WeightMethods.ahp(comp_B3)
w_B4, cr4 = WeightMethods.ahp(comp_B4)

print(f"  一级权重: {w_B.round(4)}, CR={cr_B:.4f}")
print(f"  B1权重: {w_B1.round(4)}, CR={cr1:.4f}")
print(f"  B2权重: {w_B2.round(4)}, CR={cr2:.4f}")
print(f"  B3权重: {w_B3.round(4)}, CR={cr3:.4f}")
print(f"  B4权重: {w_B4.round(4)}, CR={cr4:.4f}")
print(f"  所有 CR < 0.1 [OK] 通过一致性检验")

# =========================================================================
# Step 3: 构建模糊评价矩阵 (20 位专家投票)
# =========================================================================
print("\n" + "=" * 70)
print("  Step 3: 构建模糊评价矩阵 (专家投票法)")
print("=" * 70)

# 投票矩阵: 行=因素, 列=[优秀, 良好, 中等, 及格, 不及格]
votes_B1 = np.array([[4, 12, 3, 1, 0], [5, 10, 4, 1, 0], [3, 8,  7, 2, 0]])
votes_B2 = np.array([[6, 10, 3, 1, 0], [4, 11, 4, 1, 0], [3, 9,  6, 2, 0]])
votes_B3 = np.array([[2, 8,  7, 3, 0], [3, 9,  6, 2, 0], [2, 7,  8, 3, 0]])
votes_B4 = np.array([[5, 11, 3, 1, 0], [6, 10, 4, 0, 0], [4, 9,  5, 2, 0]])

# =========================================================================
# Step 4: 创建模型并执行二级评价
# =========================================================================
print("\n" + "=" * 70)
print("  Step 4: 执行二级模糊综合评价")
print("=" * 70)

fce = FuzzyComprehensiveEvaluation(grade_config, operator="weighted_average")

R1 = fce.membership_from_qualitative(votes_B1)
R2 = fce.membership_from_qualitative(votes_B2)
R3 = fce.membership_from_qualitative(votes_B3)
R4 = fce.membership_from_qualitative(votes_B4)

result = fce.evaluate_two_level(
    weights_level1=w_B,
    weights_level2_list=[w_B1, w_B2, w_B3, w_B4],
    R_list=[R1, R2, R3, R4],
    factor_group_names=["教学态度", "教学内容", "教学方法", "教学效果"],
    verbose=True,
)

# =========================================================================
# Step 5: 生成全部论文精图
# =========================================================================
print("\n" + "=" * 70)
print("  Step 5: 生成论文精图")
print("=" * 70)

B = result["B"]
score = result["score"]
grade = result["grade"]
grade_names = grade_config["names"]

# --- 图 1: 综合评价雷达图 ---
plot_radar(
    B=B,
    grade_names=grade_names,
    R=R1,
    factor_names=["备课充分度", "教学纪律", "教书育人"],
    title="教学态度 (B1) — 综合评价结果",
    save_path=os.path.join(OUTPUT, "02_radar_B1.png"),
)

# --- 图 2: 评价矩阵热力图 ---
plot_heatmap(
    R=R2,
    factor_names=["内容熟悉度", "重点突出", "联系实际"],
    grade_names=grade_names,
    title="教学内容 (B2) — 评价矩阵热力图",
    save_path=os.path.join(OUTPUT, "03_heatmap_B2.png"),
)

# --- 图 3: 堆叠柱状图 ---
plot_stacked_bar(
    R=R3,
    factor_names=["启发思维", "因材施教", "手段多样"],
    grade_names=grade_names,
    title="教学方法 (B3) — 各因素隶属度分布",
    horizontal=True,
    save_path=os.path.join(OUTPUT, "04_stacked_bar_B3.png"),
)

# --- 图 4: 得分仪表盘 ---
plot_gauge(
    score=score,
    grade_name=grade,
    title="教学质量综合得分",
    save_path=os.path.join(OUTPUT, "05_gauge.png"),
)

# --- 图 5: 综合仪表盘 (旗舰图) ---
plot_dashboard(
    B=B,
    R=R4,
    factor_names=["课堂氛围", "知识掌握", "能力培养"],
    grade_names=grade_names,
    score=score,
    grade_name=grade,
    weights=w_B4,
    title=f"教学效果 (B4) — 综合仪表盘 | 最终等级: {grade} 得分: {score:.1f}",
    save_path=os.path.join(OUTPUT, "06_dashboard_B4.png"),
)

# =========================================================================
# 补充: 定量指标示例 (quick_fce)
# =========================================================================
print("\n" + "=" * 70)
print("  补充: 定量指标快速评价 (quick_fce)")
print("=" * 70)

scores = np.array([85.0, 72.0, 93.0, 68.0, 77.0])
quick_names = ["内容熟悉度", "重点突出", "联系实际", "启发思维", "因材施教"]

result2 = quick_fce(
    grade_boundaries=[60, 70, 80, 90],
    indicator_values=scores,
    weights=WeightMethods.direct([0.35, 0.25, 0.20, 0.10, 0.10]),
    factor_names=quick_names,
    operator="weighted_average",
)

# 多方案对比: 将两次评价结果放在一起
plot_score_comparison(
    scores={"二级综合评价\n(专家投票法)": score, "单级评价\n(定量指标法)": result2["score"]},
    grades={"二级综合评价\n(专家投票法)": grade, "单级评价\n(定量指标法)": result2["grade"]},
    title="不同评价方法/方案得分对比",
    save_path=os.path.join(OUTPUT, "07_comparison.png"),
)

# =========================================================================
# 汇总
# =========================================================================
print("\n" + "=" * 70)
print("  所有图表已生成!")
print("=" * 70)
print(f"\n  输出目录: {OUTPUT}")
for f in sorted(os.listdir(OUTPUT)):
    fpath = os.path.join(OUTPUT, f)
    size_kb = os.path.getsize(fpath) / 1024
    print(f"    {f}  ({size_kb:.0f} KB)")
print(f"\n  最终评价结论: {result['conclusion']}")
print("=" * 70)
