# 特征向量法
# -*- coding: utf-8 -*-
"""pyahp.methods.eigenvalue

Eigenvalue-based priority estimation method (Saaty's method).
"""

from __future__ import annotations

import numpy as np

from pyahp.methods import Method


class EigenvalueMethod(Method):
    """Eigenvalue-based priority estimation.

    Computes the principal (maximum-magnitude) eigenvector of the preference
    matrix and normalizes it to sum to 1.
    """

    def estimate(self, preference_matrix: np.ndarray) -> np.ndarray:
        self._check_matrix(preference_matrix)
        eigenvalues, eigenvectors = np.linalg.eig(preference_matrix)
        principal_idx = np.argmax(np.real(eigenvalues))
        principal_vector = np.real(eigenvectors[:, principal_idx])
        return principal_vector / np.sum(principal_vector)
