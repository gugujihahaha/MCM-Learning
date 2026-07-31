# -*- coding: utf-8 -*-
"""
模糊综合评价 — 评价引擎模块
==========================
单级 / 二级模糊综合评价, 定性/定量隶属度矩阵构建, 结果分析与打印。
"""

import numpy as np
import matplotlib.pyplot as plt
from typing import List, Dict, Tuple, Optional

from .operators import FuzzyOperators


class FuzzyComprehensiveEvaluation:
    """
    模糊综合评价模型 (支持多级评价)

    参数
    ----
    grade_config : Dict
        等级配置, 由 MembershipFunctions.build_grade_matrix_from_boundaries() 生成,
        包含 "m", "names", "boundaries", "funcs"
    operator : str, 可选
        模糊合成算子: "weighted_average" | "max_min" | "max_product" | "bounded_sum"
    """

    def __init__(
        self,
        grade_config: Dict,
        operator: str = "weighted_average",
    ):
        self.grade_names = grade_config["names"]
        self.grade_count = grade_config["m"]
        self.grade_funcs = grade_config["funcs"]
        self.boundaries = grade_config["boundaries"]

        # 选择算子
        op_map = {
            "weighted_average": FuzzyOperators.weighted_average,
            "max_min": FuzzyOperators.max_min,
            "max_product": FuzzyOperators.max_product,
            "bounded_sum": FuzzyOperators.bounded_sum,
        }
        if operator not in op_map:
            raise ValueError(f"不支持的算子: {operator}, 可选 {list(op_map.keys())}")
        self.operator_name = operator
        self.operator = op_map[operator]

        # 存储中间结果
        self._weights: Dict[str, np.ndarray] = {}
        self._R_matrices: Dict[str, np.ndarray] = {}
        self._B_vectors: Dict[str, np.ndarray] = {}

    # ------------------------------------------------------------------
    def _compute_single_level(
        self,
        weights: np.ndarray,
        R: np.ndarray,
    ) -> np.ndarray:
        """
        单级模糊综合评价: B = A @ R

        参数
        ----
        weights : np.ndarray, shape (n,)
            因素权重向量
        R : np.ndarray, shape (n, m)
            模糊评价矩阵 (n 个因素 * m 个等级)

        返回
        ----
        B : np.ndarray, shape (m,)
            综合评价向量
        """
        s = weights.sum()
        if abs(s - 1.0) > 1e-6:
            weights = weights / s
        return self.operator(weights, R)

    # ------------------------------------------------------------------
    def membership_from_quantitative(
        self,
        indicator_values: np.ndarray,
        factor_names: Optional[List[str]] = None,
    ) -> np.ndarray:
        """
        根据定量指标值计算隶属度评价矩阵

        参数
        ----
        indicator_values : np.ndarray, shape (n,)
            每个因素的实际数值
        factor_names : List[str], 可选
            因素名称 (用于打印)

        返回
        ----
        R : np.ndarray, shape (n, m)
            模糊评价矩阵
        """
        n = len(indicator_values)
        m = self.grade_count
        R = np.zeros((n, m))

        for i in range(n):
            x = indicator_values[i]
            for j in range(m):
                R[i, j] = self.grade_funcs[j](x)
            row_sum = R[i, :].sum()
            if row_sum > 1e-10:
                R[i, :] /= row_sum

        return R

    # ------------------------------------------------------------------
    def membership_from_qualitative(
        self,
        votes_matrix: np.ndarray,
    ) -> np.ndarray:
        """
        根据定性评价 (专家投票) 构建隶属度评价矩阵

        参数
        ----
        votes_matrix : np.ndarray, shape (n, m)
            每行是一个因素, 每列是一个等级, 值为投票人数
            例如: votes_matrix[0, 2] = 5 表示对因素 0 有 5 人投等级 2

        返回
        ----
        R : np.ndarray, shape (n, m)
            归一化后的模糊评价矩阵 (每行之和 = 1)
        """
        R = np.array(votes_matrix, dtype=float)
        row_sums = R.sum(axis=1, keepdims=True)
        R = R / np.where(row_sums > 0, row_sums, 1.0)
        return R

    # ------------------------------------------------------------------
    def evaluate_single_level(
        self,
        weights: np.ndarray,
        R: np.ndarray,
        level_name: str = "level_1",
        factor_names: Optional[List[str]] = None,
        verbose: bool = True,
    ) -> Dict:
        """
        单级模糊综合评价

        参数
        ----
        weights : np.ndarray
            因素权重向量
        R : np.ndarray
            模糊评价矩阵
        level_name : str
            级别名称 (存储 key)
        factor_names : List[str]
            因素名称
        verbose : bool
            是否打印过程

        返回
        ----
        result : Dict {"B", "grade_index", "grade", "score", "conclusion"}
        """
        weights = np.array(weights, dtype=float)
        R = np.array(R, dtype=float)

        # 合成
        B = self._compute_single_level(weights, R)
        self._weights[level_name] = weights
        self._R_matrices[level_name] = R
        self._B_vectors[level_name] = B

        # 分析结果
        grade_idx, score = self._analyze_result(B)
        grade_name = self.grade_names[grade_idx]
        conclusion = self._make_conclusion(grade_name, score)

        if verbose:
            self._print_single_level(
                level_name, weights, R, B, factor_names, grade_name, score, conclusion
            )

        return {
            "B": B,
            "grade_index": grade_idx,
            "grade": grade_name,
            "score": score,
            "conclusion": conclusion,
        }

    # ------------------------------------------------------------------
    def evaluate_two_level(
        self,
        weights_level1: np.ndarray,
        weights_level2_list: List[np.ndarray],
        R_list: List[np.ndarray],
        factor_group_names: Optional[List[str]] = None,
        verbose: bool = True,
    ) -> Dict:
        """
        二级模糊综合评价

        先对每组因素进行一级评价, 再将各组评价结果组合成二级评价矩阵,
        结合组间权重进行最终评价。

        参数
        ----
        weights_level1 : np.ndarray, shape (K,)
            各组之间的权重 (一级指标权重)
        weights_level2_list : List[np.ndarray]
            每组内部各因素的权重列表, 长度 = K
        R_list : List[np.ndarray]
            各组的模糊评价矩阵列表, 长度 = K
        factor_group_names : List[str], 可选
            各组名称
        verbose : bool
            是否打印过程

        返回
        ----
        result : Dict
        """
        K = len(weights_level2_list)
        B_list = []

        if factor_group_names is None:
            factor_group_names = [f"指标组{i + 1}" for i in range(K)]

        if verbose:
            print("\n" + "=" * 70)
            print("  二级模糊综合评价")
            print("=" * 70)

        # 一级评价: 每组内部
        for k in range(K):
            if verbose:
                print(f"\n--- 一级评价: {factor_group_names[k]} ---")
            B_k = self._compute_single_level(weights_level2_list[k], R_list[k])
            B_k = np.array(B_k).flatten()
            s = B_k.sum()
            if s > 1e-10:
                B_k = B_k / s
            B_list.append(B_k)

            if verbose:
                self._print_group_result(
                    factor_group_names[k], weights_level2_list[k], R_list[k], B_k
                )

        # 二级合成
        R_level2 = np.array(B_list)
        if verbose:
            print(f"\n--- 二级合成 ---")
        result = self.evaluate_single_level(
            weights=weights_level1,
            R=R_level2,
            level_name="level_2",
            factor_names=factor_group_names,
            verbose=verbose,
        )

        self._weights["level_2_groups"] = weights_level1
        self._R_matrices["level_2_R"] = R_level2

        return result

    # ------------------------------------------------------------------
    def _analyze_result(self, B: np.ndarray) -> Tuple[int, float]:
        """
        分析综合评价向量 B

        返回
        ----
        grade_index : int  — 最大隶属度对应的等级索引
        score : float       — 加权平均分 (百分制)
        """
        B = np.array(B).flatten()
        B = B / (B.sum() + 1e-10)

        grade_index = int(np.argmax(B))

        scores_array = np.arange(1, self.grade_count + 1, dtype=float)
        score = float(np.dot(B, scores_array))

        if self.grade_count > 1:
            score_pct = (score - 1) / (self.grade_count - 1) * 100.0
        else:
            score_pct = 100.0

        return grade_index, round(score_pct, 2)

    # ------------------------------------------------------------------
    def _make_conclusion(self, grade_name: str, score: float) -> str:
        """生成结论文字"""
        return f"评价等级: {grade_name}, 综合得分: {score:.1f} 分 (百分制)"

    # ------------------------------------------------------------------
    # 打印方法
    # ------------------------------------------------------------------

    def _print_single_level(self, name, A, R, B, factor_names, grade, score, conclusion):
        """打印单级评价的完整过程"""
        n, m = R.shape
        if factor_names is None:
            factor_names = [f"因素{i + 1}" for i in range(n)]

        print(f"\n{'-' * 60}")
        print(f"  评价级别: {name}")
        print(f"{'-' * 60}")

        print(f"\n[权重向量 A]  (已归一化)")
        for i, fn in enumerate(factor_names):
            print(f"  {fn:12s} : {A[i]:.4f}")

        print(f"\n[模糊评价矩阵 R]  ({n} 因素 * {m} 等级)")
        header = "因素".ljust(14) + "".join(f"{g:>8s}" for g in self.grade_names)
        print(f"  {header}")
        for i, fn in enumerate(factor_names):
            row = fn.ljust(14) + "".join(f"{R[i, j]:8.4f}" for j in range(m))
            print(f"  {row}")

        print(f"\n[综合评价向量 B = A @ R]  (算子: {self.operator_name})")
        print("  ", end="")
        for j, g in enumerate(self.grade_names):
            bar = "#" * int(B[j] * 40)
            print(f"{g}:{B[j]:.4f}  {bar}")

        print(f"\n[评价结论]  {conclusion}")

    def _print_group_result(self, name, A, R, B):
        """打印单组一级评价结果"""
        print(f"    权重: {np.array2string(A, precision=3)}")
        print(f"    评价矩阵 ({R.shape[0]}因素*{R.shape[1]}等级):")
        for i in range(R.shape[0]):
            print(f"      因素{i + 1}: {np.array2string(R[i], precision=3)}")
        print(f"    组评价向量 B: {np.array2string(B, precision=4)}")

    # ------------------------------------------------------------------
    def summary_table(self) -> str:
        """生成结果汇总表 (适合直接粘贴到论文)"""
        lines = []
        lines.append("=" * 70)
        lines.append("  模糊综合评价结果汇总")
        lines.append("=" * 70)
        lines.append(f"  评语集: {' > '.join(self.grade_names)}")
        lines.append(f"  合成算子: {self.operator_name}")
        lines.append("-" * 70)

        for key, B in self._B_vectors.items():
            lines.append(f"\n  [{key}]")
            for j, g in enumerate(self.grade_names):
                lines.append(f"    {g}: {B[j]:.4f}  ({B[j]*100:.1f}%)")
            if key in self._weights:
                lines.append(f"    权重: {self._weights[key].round(4).tolist()}")

        return "\n".join(lines)

    # ------------------------------------------------------------------
    def plot_radar(
        self,
        B: Optional[np.ndarray] = None,
        factor_names: Optional[List[str]] = None,
        R: Optional[np.ndarray] = None,
        title: str = "模糊综合评价图",
        save_path: Optional[str] = None,
    ):
        """雷达图 — 委托到 visualization 模块 (向后兼容)"""
        from .visualization import plot_radar as _plot_radar
        if B is None and self._B_vectors:
            B = list(self._B_vectors.values())[-1]
        if B is None:
            raise ValueError("没有可用的综合评价向量")
        _plot_radar(
            B=B, grade_names=self.grade_names,
            R=R, factor_names=factor_names,
            title=title, save_path=save_path,
        )
