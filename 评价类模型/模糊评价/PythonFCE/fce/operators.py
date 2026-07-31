# -*- coding: utf-8 -*-
"""
模糊综合评价 — 模糊合成算子模块
==============================
提供多种模糊合成算子, 将权重向量 A 与评价矩阵 R 合成为综合评价向量 B。
"""

import numpy as np


class FuzzyOperators:
    """模糊合成算子 — 将权重向量 A 与评价矩阵 R 合成为综合评价向量 B"""

    @staticmethod
    def weighted_average(A: np.ndarray, R: np.ndarray) -> np.ndarray:
        """
        M(*,+) 加权平均型 (最常用)
        公式: b_j = sum(a_i * r_ij)
        特点: 综合所有因素, 信息利用率最高, 比赛中推荐首选
        """
        return A @ R

    @staticmethod
    def max_min(A: np.ndarray, R: np.ndarray) -> np.ndarray:
        """
        M(min,max) 主因素决定型
        公式: b_j = max_i{ min(a_i, r_ij) }
        特点: 由最关键因素决定结果, 适用于单项突出的评价
        """
        m = R.shape[1]
        B = np.zeros(m)
        for j in range(m):
            B[j] = np.max(np.minimum(A, R[:, j]))
        return B

    @staticmethod
    def max_product(A: np.ndarray, R: np.ndarray) -> np.ndarray:
        """
        M(*,max) 乘积取大型
        公式: b_j = max_i{ a_i * r_ij }
        特点: 突出了主要因素, 又兼顾了其他因素
        """
        m = R.shape[1]
        B = np.zeros(m)
        for j in range(m):
            B[j] = np.max(A * R[:, j])
        return B

    @staticmethod
    def bounded_sum(A: np.ndarray, R: np.ndarray) -> np.ndarray:
        """
        M(min,(+)) 取小上界和型
        公式: b_j = min{1, sum min(a_i, r_ij)}
        """
        m = R.shape[1]
        B = np.zeros(m)
        for j in range(m):
            B[j] = min(1.0, np.sum(np.minimum(A, R[:, j])))
        return B
