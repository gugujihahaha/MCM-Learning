# -*- coding: utf-8 -*-
"""
模糊综合评价 — 隶属度函数模块
==============================
提供多种隶属度函数及根据等级分界点自动构建等级体系的功能。

核心数学逻辑 (三角型):
  设分界点为 b0 < b1 < ... < b_{n-1} (共 n 个), 产生 m = n+1 个等级。
  令 d = b1 - b0 为第一个区间宽度 (用于外扩边界)。

  等级 1 (最差):  降半梯形, 在 [b0-d, b0] 从 1 单调降到 0
  等级 k (2 ≤ k ≤ n):  三角形, 峰值在 b_{k-2},
                       左零点在 b_{k-3} (首项补 b0-d),
                       右零点在 b_{k-1}
  等级 m (最好):  升半梯形, 在 [b_{n-2}, b_{n-1}] 从 0 单调升到 1

  保证: 对任意 x, 恰好两个相邻隶属函数非零, 且其和为 1。
"""

import numpy as np
from typing import List, Dict, Callable


class MembershipFunctions:
    """隶属度函数库"""

    # ---- 基础隶属函数 ----
    @staticmethod
    def trapezoidal(x: float, a: float, b: float, c: float, d: float) -> float:
        """梯形: 0 -> 上升[a,b] -> 平台[b,c] -> 下降[c,d] -> 0"""
        if a <= x < b:
            return (x - a) / (b - a) if b != a else 0.0
        elif b <= x <= c:
            return 1.0
        elif c < x <= d:
            return (d - x) / (d - c) if d != c else 0.0
        else:
            return 0.0

    @staticmethod
    def triangular(x: float, a: float, b: float, c: float) -> float:
        """三角形: 0 -> 上升[a,b] -> 峰值@b -> 下降[b,c] -> 0"""
        if a <= x < b:
            return (x - a) / (b - a) if b != a else 0.0
        elif x == b:
            return 1.0
        elif b < x <= c:
            return (c - x) / (c - b) if c != b else 0.0
        else:
            return 0.0

    @staticmethod
    def gaussian(x: float, center: float, sigma: float) -> float:
        """高斯型: exp(-(x-c)^2 / (2*sigma^2))"""
        return np.exp(-((x - center) ** 2) / (2 * sigma**2 + 1e-10))

    @staticmethod
    def half_trapezoidal_rising(x: float, a: float, b: float) -> float:
        """升半梯形: x≤a 为 0, x≥b 为 1, 中间线性递增"""
        if x <= a:
            return 0.0
        elif x >= b:
            return 1.0
        else:
            return (x - a) / (b - a)

    @staticmethod
    def half_trapezoidal_falling(x: float, a: float, b: float) -> float:
        """降半梯形: x≤a 为 1, x≥b 为 0, 中间线性递减"""
        if x <= a:
            return 1.0
        elif x >= b:
            return 0.0
        else:
            return (b - x) / (b - a)

    # ---- 自动构建等级隶属函数 ----
    @classmethod
    def auto_build_grade_funcs(
        cls,
        grade_boundaries: List[float],
        func_type: str = "triangular",
    ) -> List[Callable[[float], float]]:
        """
        根据等级分界点自动构建各等级的隶属度函数。

        参数
        ----
        grade_boundaries : List[float]
            递增的等级分界点, 长度 n。
            例如 [60, 70, 80, 90] 产生 5 个等级。
        func_type : str
            "triangular" | "trapezoidal" | "gaussian"

        返回
        ----
        List[Callable[[float], float]] — 长度 = len(grade_boundaries) + 1
        """
        b = list(grade_boundaries)
        n = len(b)

        # 第一个区间宽度, 用于外扩
        if n >= 2:
            d = b[1] - b[0]
        else:
            d = abs(b[0]) / 2.0 if b[0] != 0 else 1.0

        if func_type == "triangular":
            funcs = []

            # 等级 1 (最差): 降半梯形, [b0-d -> b0]
            left_1 = b[0] - d
            right_1 = b[0]
            funcs.append(lambda x, a=left_1, c=right_1:
                         cls.half_trapezoidal_falling(x, a, c))

            # 中间等级 2..n: 三角形, 峰值在 b[k-1]
            for k in range(1, n):
                L = b[k - 2] if k >= 2 else (b[0] - d)
                P = b[k - 1]
                R = b[k]
                funcs.append(lambda x, L=L, P=P, R=R:
                             cls.triangular(x, L, P, R))

            # 等级 m (最好): 升半梯形, [b_{n-2} -> b_{n-1}]
            left_m = b[n - 2] if n >= 2 else (b[0] - d)
            right_m = b[n - 1]
            funcs.append(lambda x, a=left_m, c=right_m:
                         cls.half_trapezoidal_rising(x, a, c))

            return funcs

        elif func_type == "trapezoidal":
            funcs = []
            funcs.append(lambda x, a=b[0]-d, c=b[0]:
                         cls.half_trapezoidal_falling(x, a, c))
            for k in range(1, n):
                L = b[k - 2] if k >= 2 else (b[0] - d)
                R = b[k]
                # 梯形平台区: 峰值点前后各 0.25d
                pl = b[k - 1] - d * 0.2
                pr = b[k - 1] + d * 0.2
                funcs.append(lambda x, a=L, b=pl, c=pr, dd=R:
                             cls.trapezoidal(x, a, b, c, dd))
            funcs.append(lambda x, a=b[n-2] if n>=2 else b[0]-d, c=b[n-1]:
                         cls.half_trapezoidal_rising(x, a, c))
            return funcs

        else:  # gaussian
            sigma = d / 3.0
            # 中心点序列: b0-d, b0, b1, ..., b_{n-1}, b_{n-1}+d
            centers = [b[0] - d] + list(b) + [b[n-1] + d]
            return [lambda x, c=c, s=sigma: cls.gaussian(x, c, s)
                    for c in centers]

    # ---- 一键构建完整等级配置 ----
    @classmethod
    def build_grade_matrix_from_boundaries(
        cls,
        grade_boundaries: List[float],
        language: str = "cn",
    ) -> Dict:
        """
        通用等级构建器: 给定分界点, 输出完整的等级配置。

        这是比赛中**最常用**的方式。

        示例
        ----
        >>> gc = build_grade_matrix_from_boundaries([60, 70, 80, 90])
        >>> gc["names"]   # ['不及格', '及格', '中等', '良好', '优秀']
        >>> gc["m"]       # 5
        >>> gc["funcs"]   # 5 个隶属函数

        返回
        ----
        Dict: {"m": 等级数, "names": 名称列表, "boundaries": 分界点, "funcs": 隶属函数列表}
        """
        n = len(grade_boundaries)
        m = n + 1

        # ---- 等级名称映射 ----
        # 按等级数量匹配最合适的名称表
        names_cn_map = {
            2: ["差", "优"],
            3: ["差", "中", "优"],
            4: ["差", "中", "良", "优"],
            5: ["不及格", "及格", "中等", "良好", "优秀"],
            6: ["很差", "差", "中", "良", "优", "很优"],
            7: ["极差", "很差", "差", "中", "良", "优", "极优"],
        }
        names_en_map = {
            2: ["Poor", "Excellent"],
            3: ["Poor", "Fair", "Excellent"],
            4: ["Poor", "Fair", "Good", "Excellent"],
            5: ["Fail", "Pass", "Medium", "Good", "Excellent"],
            6: ["Very Poor", "Poor", "Fair", "Good", "Excellent", "Outstanding"],
            7: ["Worst", "Very Poor", "Poor", "Fair", "Good", "Excellent", "Outstanding"],
        }

        if language == "cn":
            grade_names = names_cn_map.get(m, [f"等级{i+1}" for i in range(m)])
        else:
            grade_names = names_en_map.get(m, [f"Level{i+1}" for i in range(m)])

        funcs = cls.auto_build_grade_funcs(grade_boundaries, "triangular")

        return {
            "m": m,
            "names": grade_names,
            "boundaries": list(grade_boundaries),
            "funcs": funcs,
        }
