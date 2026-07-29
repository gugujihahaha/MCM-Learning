#模型根节点——继承自 AHPCriterion，加了舍入功能
# -*- coding: utf-8 -*-
"""pyahp.hierarchy.ahpmodel

Root node of the AHP hierarchy model.
"""

from __future__ import annotations

from typing import Any

import numpy as np

from pyahp.hierarchy.ahpcriterion import AHPCriterion


class AHPModel(AHPCriterion):
    """Root of the AHP hierarchy tree.

    A thin wrapper around :class:`AHPCriterion` that adds optional rounding
    to the final priority output.

    Args:
        model: The Analytic Hierarchy Process model dictionary.
        solver_cls: Method class used for priority estimation.
    """

    def __init__(self, model: dict[str, Any], solver_cls: type) -> None:
        super().__init__(name=None, model=model, solver_cls=solver_cls)

    def get_priorities(self, round_results: bool = True, decimals: int = 3) -> np.ndarray:
        """Compute global priorities with optional rounding.

        Args:
            round_results: Whether to round the result.
            decimals: Number of decimal places when rounding.

        Returns:
            Global priority vector of the alternatives.
        """
        priorities = super().get_priorities()
        if round_results:
            return np.around(priorities, decimals=decimals)
        return priorities
