# -*- coding: utf-8 -*-
"""
模糊综合评价 — 工具函数模块
==========================
便捷函数和辅助工具。
"""

import numpy as np
from typing import List, Dict, Optional

from .membership import MembershipFunctions
from .evaluation import FuzzyComprehensiveEvaluation


def quick_fce(
    grade_boundaries: List[float],
    indicator_values: np.ndarray,
    weights: np.ndarray,
    factor_names: Optional[List[str]] = None,
    operator: str = "weighted_average",
    verbose: bool = True,
) -> Dict:
    """
    快捷模糊综合评价: 一行代码完成完整评价

    参数
    ----
    grade_boundaries : List[float]
        等级分界点, 如 [60, 70, 80, 90] -> 5 个等级
    indicator_values : np.ndarray, shape (n,)
        各因素的实际数值
    weights : np.ndarray, shape (n,)
        各因素的权重
    factor_names : List[str]
        因素名称
    operator : str
        模糊算子
    verbose : bool
        是否打印过程

    返回
    ----
    result : Dict

    示例
    ----
    >>> result = quick_fce(
    ...     grade_boundaries=[60, 70, 80, 90],
    ...     indicator_values=np.array([85, 72, 93, 68, 77]),
    ...     weights=np.array([0.3, 0.2, 0.25, 0.15, 0.1]),
    ...     factor_names=["指标1", "指标2", "指标3", "指标4", "指标5"],
    ... )
    """
    gc = MembershipFunctions.build_grade_matrix_from_boundaries(grade_boundaries)
    fce = FuzzyComprehensiveEvaluation(gc, operator=operator)
    R = fce.membership_from_quantitative(indicator_values, factor_names)
    return fce.evaluate_single_level(weights, R, factor_names=factor_names, verbose=verbose)


def get_default_grade_names(n: int, language: str = "cn") -> List[str]:
    """根据等级数量获取默认的等级名称列表"""
    names_cn_pool = [
        "差", "较差", "中", "良", "优",
        "很优", "极优", "极差", "很差", "中等",
    ]
    if language == "en":
        names = ["Bad", "Poor", "Fair", "Good", "Excellent",
                 "Outstanding", "Best", "Worst", "Very Bad", "Medium"]
    else:
        names = names_cn_pool

    if n <= len(names):
        return names[:n]
    return [f"Level{i + 1}" for i in range(n)]


def grade_score_to_percent(score: float, grade_count: int) -> float:
    """将等级序号 (1~grade_count) 转换为百分制分数"""
    if grade_count > 1:
        return (score - 1) / (grade_count - 1) * 100.0
    return 100.0
