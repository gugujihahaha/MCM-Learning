# 模糊综合评价模型 (Fuzzy Comprehensive Evaluation)

适用于数学建模竞赛的模糊综合评价 Python 实现，**替换数据即可直接使用**。

## 快速开始

```python
from fce import *

# 1. 构建评语等级 (分界点 [60,70,80,90] → 5 个等级)
gc = MembershipFunctions.build_grade_matrix_from_boundaries([60, 70, 80, 90])

# 2. 确定权重 (AHP)
comp = np.array([[1, 3, 5], [1/3, 1, 2], [1/5, 1/2, 1]])
w, cr = WeightMethods.ahp(comp)

# 3. 评价
fce = FuzzyComprehensiveEvaluation(gc)
R = fce.membership_from_qualitative(votes_matrix)   # 定性: 专家投票
# R = fce.membership_from_quantitative(scores)      # 定量: 实际分数
result = fce.evaluate_single_level(w, R, factor_names=["指标1", "指标2", "指标3"])

# 4. 出图
plot_dashboard(result["B"], R, factor_names, gc["names"],
               result["score"], result["grade"], weights=w,
               save_path="dashboard.png")
```

或者**一行搞定**：

```python
result = quick_fce(
    grade_boundaries=[60, 70, 80, 90],
    indicator_values=np.array([85, 72, 93, 68, 77]),
    weights=np.array([0.3, 0.2, 0.25, 0.15, 0.1]),
    factor_names=["内容", "重点", "联系", "启发", "因材"],
)
```

## 安装

```bash
pip install numpy matplotlib seaborn scipy
```

## 包结构

```
fce/
├── __init__.py         # 全局样式、中文字体检测、统一导出
├── membership.py       # 隶属度函数 (梯形/三角/高斯/半梯形)
├── weights.py          # 权重方法 (AHP层次分析/熵权法/直接指定)
├── operators.py        # 模糊合成算子 (加权平均/主因素决定/乘积取大/上界和)
├── evaluation.py       # 评价引擎 (单级/二级评价、定性/定量隶属度矩阵)
├── visualization.py    # 论文精图 (7 种图表)
└── utils.py            # 便捷函数 (quick_fce 等)
```

## API 参考

### 隶属度函数 → `MembershipFunctions`

| 方法 | 说明 |
|------|------|
| `trapezoidal(x, a, b, c, d)` | 梯形隶属度 |
| `triangular(x, a, b, c)` | 三角形隶属度 |
| `gaussian(x, center, sigma)` | 高斯型隶属度 |
| `half_trapezoidal_rising(x, a, b)` | 偏大型 (升半梯形) |
| `half_trapezoidal_falling(x, a, b)` | 偏小型 (降半梯形) |
| `auto_build_grade_funcs(boundaries, type)` | 按分界点自动生成各等级的隶属函数 |
| `build_grade_matrix_from_boundaries(boundaries, lang)` | **最常用** — 一键构建完整等级配置 |

```python
gc = MembershipFunctions.build_grade_matrix_from_boundaries(
    grade_boundaries=[60, 70, 80, 90],  # 4 个分界点 → 5 个等级
    language="cn",                        # "cn" 或 "en"
)
# 返回: {"m": 5, "names": [...], "boundaries": [...], "funcs": [...]}
```

### 权重方法 → `WeightMethods`

| 方法 | 说明 | 返回值 |
|------|------|--------|
| `ahp(comparison_matrix)` | AHP 层次分析法 | `(weights, CR)` |
| `entropy(data_matrix)` | 熵权法 | `weights` |
| `direct([w1, w2, ...])` | 直接指定 (自动归一化) | `weights` |
| `equal(n)` | 等权重 | `weights` |

**AHP 1-9 标度：**

| 标度 | 含义 |
|------|------|
| 1 | 同等重要 |
| 3 | 稍微重要 |
| 5 | 明显重要 |
| 7 | 强烈重要 |
| 9 | 极端重要 |
| 2,4,6,8 | 中间值 |
| 倒数 | 反向比较 |

`CR < 0.1` 表示通过一致性检验。

### 模糊算子 → `FuzzyOperators`

| 算子 | 公式 | 特点 |
|------|------|------|
| `weighted_average` | M(*,+) | **推荐首选**，综合所有因素 |
| `max_min` | M(min,max) | 主因素决定型 |
| `max_product` | M(*,max) | 乘积取大型 |
| `bounded_sum` | M(min,(+)) | 取小上界和型 |

### 评价引擎 → `FuzzyComprehensiveEvaluation`

```python
fce = FuzzyComprehensiveEvaluation(grade_config, operator="weighted_average")

# 构建评价矩阵 R
R = fce.membership_from_qualitative(votes_matrix)    # 专家投票法
R = fce.membership_from_quantitative(scores)          # 定量指标法

# 单级评价
result = fce.evaluate_single_level(weights, R, factor_names=names)
# → {"B": np.ndarray, "grade": str, "score": float, "conclusion": str}

# 二级评价
result = fce.evaluate_two_level(w_level1, [w_B1, w_B2, ...], [R1, R2, ...],
                                factor_group_names=["组1", "组2", ...])

# 结果汇总
print(fce.summary_table())
```

### 可视化 → 7 种论文精图

| 函数 | 说明 | 适合场景 |
|------|------|----------|
| `plot_membership_curves(gc)` | 隶属函数曲线 | 论文中说明评语集定义 |
| `plot_heatmap(R, factors, grades)` | R 矩阵热力图 | 直观展示因素-等级关系 |
| `plot_radar(B, grades, R, factors)` | B 向量雷达图 | 展示综合评价在各等级的分布 |
| `plot_stacked_bar(R, factors, grades)` | 隶属度堆叠柱状图 | 各因素等级分布对比 |
| `plot_gauge(score, grade_name)` | 半圆得分仪表盘 | 生动展示最终得分 |
| `plot_dashboard(B, R, ...)` | **2×2 综合仪表盘** | 论文旗舰图，一图展示全貌 |
| `plot_score_comparison(scores, grades)` | 多方案对比柱状图 | 比较不同方案/方法 |

所有函数支持 `save_path="xxx.png"` 参数，DPI=300。

## 完整示例

运行 `examples/teaching_quality.py` 查看高校教学质量二级模糊综合评价的完整演示：

```bash
python examples/teaching_quality.py
```

生成的图片在 `examples/output/` 目录下。

## 配色与样式

- **配色方案**: Paul Tol 学术色板 (高对比度，黑白印刷后仍可区分)
- **语义渐变**: 红 → 橙 → 黄 → 浅绿 → 深绿 (对应 差 → 优)
- **中文字体**: 运行时自动检测 SimHei → Microsoft YaHei → Noto Sans CJK → ... 回退
- **图表风格**: seaborn whitegrid，DPI=300，隐藏顶部/右侧边框

## 比赛使用流程

```
1. 确定因素集 U 和评语集 V
2. 确定分界点 → MembershipFunctions.build_grade_matrix_from_boundaries()
3. 确定权重    → WeightMethods.ahp() / entropy() / direct()
4. 构建 R 矩阵 → fce.membership_from_qualitative() / membership_from_quantitative()
5. 执行评价    → fce.evaluate_single_level() / evaluate_two_level()
6. 输出结果    → fce.summary_table()
7. 绘制图表    → plot_dashboard() / plot_heatmap() / ...
```

## 依赖

- Python >= 3.9
- numpy >= 1.24
- matplotlib >= 3.7
- seaborn >= 0.12
- scipy >= 1.10 (可选，仅熵权法)

## 参考资料

- 《数学模型》(姜启源)
- 《模糊数学方法及其应用》(谢季坚)
- Paul Tol's Colour Schemes: https://personal.sron.nl/~pault/
