import json
import numpy as np
from pyahp import parse

# 准则名称
criteria = ["价格", "质量", "售后"]

# 方案名称
alternatives = ["A", "B", "C"]

# 子准则（没有就写 {}）
subCriteria = {}
# subCriteria = {"价格": ["单价", "运费"]}   # 有子准则就把这行取消注释，改上面那行为 {}

# 方法：eigenvalue / geometric / approximate
method = "eigenvalue"

# ============================================
#  判断矩阵（1-9 标度）
# ============================================

# 准则间比较矩阵 (n_criteria × n_criteria)
pm_criteria = [
    [1,     5,     7    ],
    [1/5,   1,     3    ],
    [1/7,   1/3,   1    ],
]

# 每个准则下方案的比较矩阵 (n_alternatives × n_alternatives)
# 每个准则都要有一个，名字必须和上面 criteria 里的对应
pm_alternatives = {
    "价格": [
        [1,   3,   5  ],
        [1/3, 1,   3  ],
        [1/5, 1/3, 1  ],
    ],
    "质量": [
        [1,   1,   3  ],
        [1,   1,   3  ],
        [1/3, 1/3, 1  ],
    ],
    "售后": [
        [1,   1/2, 3  ],
        [2,   1,   4  ],
        [1/3, 1/4, 1  ],
    ],
}

# ============================================
#  组装 JSON → 求解 → 一致性检验
# ============================================

preferenceMatrices = {"criteria": pm_criteria}

# 组装方案比较矩阵
for c in criteria:
    preferenceMatrices[f"alternatives:{c}"] = pm_alternatives[c]

# 如果有子准则，这里也要补 subCriteria 矩阵和 alternatives:子准则名 矩阵
# 你看 examples/simple_with_subcriteria.json 照着补就行

model = {
    "name": "模型",
    "method": method,
    "criteria": criteria,
    "subCriteria": subCriteria,
    "alternatives": alternatives,
    "preferenceMatrices": preferenceMatrices,
}

# 求解
ahp_model = parse(model)
priorities = ahp_model.get_priorities()

print("=" * 40)
print("结果：")
for alt, p in zip(alternatives, priorities):
    print(f"  {alt}: {p:.4f}")

# 一致性检验
print("=" * 40)
print("一致性检验：")

def check_cr(matrix):
    n = matrix.shape[0]
    lam = max(np.real(np.linalg.eig(matrix)[0]))
    CI = (lam - n) / (n - 1)
    RI = {1:0, 2:0, 3:0.58, 4:0.90, 5:1.12, 6:1.24, 7:1.32, 8:1.41, 9:1.45, 10:1.49}
    return lam, CI, CI / RI.get(n, 1.49) if n > 2 else 0

for key, pm_list in preferenceMatrices.items():
    lam, ci, cr = check_cr(np.array(pm_list))
    ok = "✓ 通过" if cr < 0.1 else "✗ 不通过，需要调整"
    print(f"  {key}: λ={lam:.4f}  CI={ci:.4f}  CR={cr:.4f}  {ok}")
