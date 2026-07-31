# -*- coding: utf-8 -*-
"""
模糊综合评价 — 权重确定方法模块
==============================
AHP 层次分析法、熵权法、直接指定法。
"""

import numpy as np
from typing import Tuple, List


class WeightMethods:
    """权重确定方法 — 层次分析法(AHP)、熵权法、直接指定"""

    @staticmethod
    def ahp(comparison_matrix: np.ndarray) -> Tuple[np.ndarray, float]:
        """
        AHP (层次分析法) 求权重 — 特征向量法

        参数
        ----
        comparison_matrix : np.ndarray, shape (n, n)
            两两比较判断矩阵, 使用 1-9 标度:
              1 — 同等重要
              3 — 稍微重要
              5 — 明显重要
              7 — 强烈重要
              9 — 极端重要
              2,4,6,8 — 中间值
              倒数 — 反向比较

        返回
        ----
        weights : np.ndarray, shape (n,)
            归一化权重向量
        consistency_ratio : float
            一致性比率 CR, 若 CR < 0.1 则通过一致性检验

        示例
        ----
        >>> comp = np.array([
        ...     [1, 3, 5],
        ...     [1/3, 1, 2],
        ...     [1/5, 1/2, 1],
        ... ])
        >>> w, cr = WeightMethods.ahp(comp)
        """
        n = comparison_matrix.shape[0]

        # 随机一致性指标 RI (n=1~15)
        RI = {
            1: 0.00, 2: 0.00, 3: 0.58, 4: 0.90, 5: 1.12,
            6: 1.24, 7: 1.32, 8: 1.41, 9: 1.45, 10: 1.49,
            11: 1.51, 12: 1.54, 13: 1.56, 14: 1.58, 15: 1.59,
        }

        # 计算特征值和特征向量
        eigenvalues, eigenvectors = np.linalg.eig(comparison_matrix)
        max_eigenvalue = np.max(np.real(eigenvalues))

        # 提取最大特征值对应的特征向量
        max_index = np.argmax(np.real(eigenvalues))
        principal_vector = np.real(eigenvectors[:, max_index])

        # 归一化得到权重
        weights = principal_vector / np.sum(principal_vector)
        weights = np.abs(weights)

        # 一致性检验
        CI = (max_eigenvalue - n) / (n - 1) if n > 1 else 0.0
        CR = CI / RI.get(n, 1.49) if RI.get(n, 1.49) != 0 else 0.0

        return weights, CR

    # ------------------------------------------------------------------
    @staticmethod
    def entropy(data_matrix: np.ndarray) -> np.ndarray:
        """
        熵权法 — 根据数据的信息熵确定权重

        信息熵越小, 数据差异越大, 权重越大 (说明该指标提供更多信息)

        参数
        ----
        data_matrix : np.ndarray, shape (n_samples, n_indicators)
            原始数据矩阵, 每行是一个样本, 每列是一个指标

        返回
        ----
        weights : np.ndarray, shape (n_indicators,)
            熵权法求得的权重
        """
        X = np.array(data_matrix, dtype=float)

        # 数据标准化 (min-max)
        X_min = X.min(axis=0)
        X_max = X.max(axis=0)
        X_std = (X - X_min) / (X_max - X_min + 1e-10)
        X_std = X_std + 0.0001

        # 计算比重矩阵
        P = X_std / X_std.sum(axis=0, keepdims=True)

        # 计算各指标信息熵
        n = X.shape[0]
        k = 1.0 / np.log(n + 1e-10)
        e = -k * np.sum(P * np.log(P + 1e-10), axis=0)

        # 计算熵权
        d = 1.0 - e
        weights = d / d.sum()

        return weights

    # ------------------------------------------------------------------
    @staticmethod
    def direct(weights_list: List[float]) -> np.ndarray:
        """直接指定权重, 自动归一化"""
        arr = np.array(weights_list, dtype=float)
        return arr / arr.sum()

    # ------------------------------------------------------------------
    @staticmethod
    def equal(n: int) -> np.ndarray:
        """等权重"""
        return np.ones(n) / n
