# 近似法（算术平均法）
# -*- coding: utf-8 -*-
"""pyahp.methods.approximate

Approximate (row-sum normalisation) priority estimation method.
"""

from __future__ import annotations

import numpy as np

from pyahp.methods import Method


class ApproximateMethod(Method):
    """Approximate priority estimation via row-sum normalisation."""

    def estimate(self, preference_matrix: np.ndarray) -> np.ndarray:
        self._check_matrix(preference_matrix)
        row_sums = np.sum(preference_matrix, axis=1)
        return row_sums / np.sum(row_sums)
