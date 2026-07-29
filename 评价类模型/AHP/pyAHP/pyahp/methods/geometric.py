# 几何平均法（行几何均值归一化）
# -*- coding: utf-8 -*-
"""pyahp.methods.geometric

Geometric-mean priority estimation method.
"""

from __future__ import annotations

import numpy as np

from pyahp.methods import Method


class GeometricMethod(Method):
    """Geometric-mean priority estimation.

    Computes the geometric mean of each row and normalizes the result.
    """

    def estimate(self, preference_matrix: np.ndarray) -> np.ndarray:
        self._check_matrix(preference_matrix)
        n = preference_matrix.shape[0]
        vec = np.prod(preference_matrix, axis=1) ** (1.0 / n)
        return vec / np.sum(vec)
