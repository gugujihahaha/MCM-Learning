# 层次分析法 (AHP) 求解器

层次分析法（Analytic Hierarchy Process，AHP）是一种结构化的复杂决策分析技术，由 Thomas L. Saaty 于 20 世纪 70 年代提出。它将定性分析与定量计算相结合，通过构建递阶层次结构和两两比较判断矩阵，帮助决策者从多个备选方案中选择最优方案。

`pyAHP` 提供灵活的接口来构建 AHP 模型，并使用多种方法求解优先级向量。

## 安装

```bash
pip install pyahp
```

或者从源码安装：

```bash
git clone https://github.com/pyAHP/pyAHP.git
cd pyAHP
pip install -e .
```

**依赖项**：仅需 `numpy>=1.14.0`，Python 3.8+。

## 快速开始

### 作为 Python 模块使用

```python
import json
from pyahp import parse

with open('model.json', encoding='utf-8') as f:
    model = json.load(f)

ahp_model = parse(model)
priorities = ahp_model.get_priorities()          # 默认保留 3 位小数
print(priorities)
```

也可以直接获取未舍入的原始结果：

```python
priorities = ahp_model.get_priorities(round_results=False)
```

### 命令行使用

```bash
python -m pyahp -f examples/wikipedia_leader_selection.json
```

输出示例：

```
[+] Wikipedia Leader Selection
	Method: eigenvalue
	Results:
		Tom: 0.3580
		Dick: 0.4930
		Harry: 0.1490
```

支持同时求解多个模型：

```bash
python -m pyahp -f model1.json model2.json
```

## 模型结构 (JSON Schema)

模型以 JSON 格式定义，需遵循以下结构。验证失败时会抛出对应的异常。

### 完整示例

```json
{
  "name": "示例模型",
  "method": "approximate",
  "criteria": ["critA", "critB", "critC"],
  "subCriteria": {
    "critA": ["subCritA", "subCritB"]
  },
  "alternatives": ["altA", "altB", "altC"],
  "preferenceMatrices": {
    "criteria": [
      [1, 1, 1],
      [1, 1, 1],
      [1, 1, 1]
    ],
    "subCriteria:critA": [
      [1, 1],
      [1, 1]
    ],
    "alternatives:subCritA": [
      [1, 1, 1],
      [1, 1, 1],
      [1, 1, 1]
    ],
    "alternatives:subCritB": [
      [1, 1, 1],
      [1, 1, 1],
      [1, 1, 1]
    ],
    "alternatives:critB": [
      [1, 1, 1],
      [1, 1, 1],
      [1, 1, 1]
    ],
    "alternatives:critC": [
      [1, 1, 1],
      [1, 1, 1],
      [1, 1, 1]
    ]
  }
}
```

### 字段说明

| 字段 | 类型 | 说明 |
|---|---|---|
| **`name`** | `string` | 模型名称，命令行模式下显示用，可选 |
| **`method`** | `string` | 优先级计算方法，必填。可选值见下方支持的方法 |
| **`criteria`** | `array` | 顶层准则名称列表，所有名称必须唯一，必填 |
| **`subCriteria`** | `object` | 子准则定义，以准则名为键、子准则名数组为值，可选 |
| **`alternatives`** | `array` | 备选方案名称列表，所有名称必须唯一，必填 |
| **`preferenceMatrices`** | `object` | 判断矩阵字典，必填。键的命名规则见下方 |

### 判断矩阵命名规则

| 键格式 | 说明 |
|---|---|
| `criteria` | 顶层准则之间的两两比较矩阵 |
| `subCriteria:<准则名>` | 某准则下各子准则的比较矩阵 |
| `alternatives:<准则名>` | 某准则（或子准则）下各备选方案的比较矩阵 |

> **注意**：矩阵必须是方阵，维度与对应层级元素个数一致。对角线上元素必须为 1，且满足互反性（`a[i,j] × a[j,i] ≈ 1`）。

在上述示例中，`critA` 有两个子准则，因此需要提供 `subCriteria:critA`（子准则间比较），以及 `alternatives:subCritA` 和 `alternatives:subCritB`（各子准则下备选方案的比较）。没有子准则的 `critB`、`critC` 则直接提供 `alternatives:critB` 和 `alternatives:critC`。

## 支持的方法

| 方法 | 标识符 | 说明 |
|---|---|---|
| 近似法 (Approximate) | `approximate` | 行和归一化法，计算简单 |
| 几何平均法 (Geometric) | `geometric` | 按行求几何均值后归一化 |
| 特征向量法 (Eigenvalue) | `eigenvalue` | Saaty 经典方法，求主特征向量 |

## API 参考

### `parse(model: dict) -> AHPModel`

验证并解析 AHP 模型字典，返回可求解的模型对象。

### `validate_model(model: dict) -> None`

仅验证模型字典的结构合法性，不构建模型。验证失败时抛出异常。

### `AHPModel.get_priorities(round_results=True, decimals=3) -> np.ndarray`

计算并返回备选方案的全局优先级向量。

### 导出的类

```python
from pyahp import (
    parse, validate_model, METHODS,
    AHPModel, AHPCriterion,
    ApproximateMethod, EigenvalueMethod, GeometricMethod,
)
```

- `METHODS` — 方法名字符串到方法类的映射字典
- `AHPModel` / `AHPCriterion` — 层次结构节点类
- `ApproximateMethod` / `EigenvalueMethod` / `GeometricMethod` — 可自定义扩展的求解方法类

## 异常类型

所有异常继承自 `AHPModelError`：

| 异常 | 触发条件 |
|---|---|
| `AHPFieldEmptyError` | 必填字段缺失或为空 |
| `AHPTypeMismatchError` | 字段类型不匹配 |
| `AHPMethodUnsupportedError` | 指定了不支持的方法 |
| `AHPContainsDuplicateError` | 准则或方案列表中有重复 |
| `AHPNonSquarePreferenceMatrixError` | 判断矩阵不是方阵或维度错误 |
| `AHPMissingPreferenceMatrixError` | 缺少必需的判断矩阵 |

## 自定义求解方法

可以通过继承 `Method` 基类来实现自定义优先级估计方法：

```python
import numpy as np
from pyahp.methods import Method

class MyMethod(Method):
    def estimate(self, preference_matrix: np.ndarray) -> np.ndarray:
        self._check_matrix(preference_matrix)
        # 在此实现你的算法
        return priorities
```

## 许可证

MIT License

## 参考

- [Saaty, T. L. — How to make a decision: The analytic hierarchy process (1990)](https://www.sciencedirect.com/science/article/abs/pii/037722179090057I)
- [Wikipedia — Analytic Hierarchy Process](https://en.wikipedia.org/wiki/Analytic_hierarchy_process)
