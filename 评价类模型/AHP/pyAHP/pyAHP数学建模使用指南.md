# pyAHP 数学建模快速使用指南

## 项目文件说明

```
pyAHP/
├── pyahp/                          # 核心代码
│   ├── __init__.py                 # 导出 parse()、validate_model() 等公共 API
│   ├── __main__.py                 # 命令行入口：python -m pyahp -f xxx.json
│   ├── parser.py                   # JSON 模型验证 + 解析
│   ├── utils.py                    # 加权归一化工具函数
│   ├── errors.py                   # 6 种自定义异常（字段缺失/类型错误/矩阵问题等）
│   ├── hierarchy/
│   │   ├── ahpcriterion.py         # 核心：递归树节点，逐层求解并加权合成
│   │   └── ahpmodel.py             # 根节点，增加结果舍入功能
│   └── methods/
│       ├── method.py               # 抽象基类（定义 estimate 接口 + 互反性校验）
│       ├── approximate.py          # 近似法：行和归一化
│       ├── eigenvalue.py           # 特征向量法：求主特征向量（推荐）
│       └── geometric.py            # 几何平均法：行几何均值归一化
├── examples/                       # 示例 JSON 模型
│   ├── wikipedia_leader_selection.json  # 四准则三方案
│   ├── television.json                  # 五准则四方案
│   └── simple_with_subcriteria.json     # 带子准则示例
├── tests/                          # 单元测试
├── setup.py / pyproject.toml       # 项目配置
└── README.md                       # 官方文档
```

## 比赛求解流程（五步）

### 第 1 步：构建层次结构

确定目标 → 确定准则（可含子准则）→ 列出备选方案 → 画层次结构图

### 第 2 步：构造判断矩阵

按 Saaty 1-9 标度进行两两比较，构造判断矩阵：
- 准则层：准则之间比较
- 方案层：每个准则下方案之间比较

### 第 3 步：编写 JSON 文件

```json
{
  "name": "模型名称",
  "method": "eigenvalue",
  "criteria": ["准则1", "准则2", "准则3"],
  "subCriteria": {},
  "alternatives": ["方案A", "方案B", "方案C"],
  "preferenceMatrices": {
    "criteria": [
      [1, 3, 5],
      [0.333, 1, 3],
      [0.2, 0.333, 1]
    ],
    "alternatives:准则1": [[1, 3, 5], [0.333, 1, 3], [0.2, 0.333, 1]],
    "alternatives:准则2": [[1, 1, 3], [1, 1, 3], [0.333, 0.333, 1]],
    "alternatives:准则3": [[1, 0.5, 3], [2, 1, 4], [0.333, 0.25, 1]]
  }
}
```

如果有子准则，在 `subCriteria` 中声明，并补充 `subCriteria:<准则名>` 和 `alternatives:<子准则名>` 矩阵。

### 第 4 步：用代码求解

```python
import json
from pyahp import parse

# 读取模型
with open('model.json', encoding='utf-8') as f:
    model = json.load(f)

# 解析并求解
ahp_model = parse(model)
priorities = ahp_model.get_priorities()

# 输出结果
for alt, pr in zip(model['alternatives'], priorities):
    print(f'{alt}: {pr:.4f}')
```

或者命令行直接运行：
```bash
python -m pyahp -f model.json
```

### 第 5 步：补充一致性检验（论文必需）

```python
import numpy as np

def calc_cr(matrix):
    """计算一致性比率 CR"""
    n = matrix.shape[0]
    eigenvalues = np.linalg.eig(matrix)[0]
    lambda_max = np.max(np.real(eigenvalues))
    CI = (lambda_max - n) / (n - 1)
    RI = {1:0, 2:0, 3:0.58, 4:0.90, 5:1.12, 6:1.24, 7:1.32, 8:1.41, 9:1.45, 10:1.49}
    CR = CI / RI.get(n, 1.49) if RI.get(n, 1.49) != 0 else 0
    return lambda_max, CI, CR

# 对每个判断矩阵做一致性检验，论文中 CR 必须全部 < 0.1
pm = np.array(model['preferenceMatrices']['criteria'])
lam, ci, cr = calc_cr(pm)
print(f'λ_max={lam:.4f}, CI={ci:.4f}, CR={cr:.4f} {"✓" if cr < 0.1 else "✗ 需调整"}')
```

## 三种方法选择

| method 值 | 算法 | 说明 |
|---|---|---|
| `eigenvalue` | 特征向量法 | **比赛首选**，Saaty 经典方法 |
| `geometric` | 几何平均法 | 精度接近特征向量法 |
| `approximate` | 近似法 | 最简单，精度较低 |

## 常见错误速查

| 错误 | 原因 |
|---|---|
| `Field 'method' should not be empty` | JSON 没写 method 字段 |
| `Expected method to be one of [...]` | method 拼写错误 |
| `Field 'criteria' contains duplicates` | 准则名重复 |
| `Missing 'criteria' preference matrix` | 缺少准则间比较矩阵 |
| `Expecting ... 4x4, got 3x4` | 矩阵维度 ≠ 元素个数 |
| `Diagonal elements must be 1` | 对角线上有非 1 的值 |
| `Reciprocity check failed at (i,j)` | 不满足互反性 a[i][j]×a[j][i]≠1 |
