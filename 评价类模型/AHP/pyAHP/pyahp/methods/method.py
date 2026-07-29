# 抽象基类——定义求解器接口 + 判断矩阵校验
# -*- coding: utf-8 -*-
"""pyahp.methods.method

Abstract base class for AHP priority estimation methods.
"""

from __future__ import annotations

from abc import ABC, abstractmethod

import numpy as np

from pyahp.errors import AHPModelError


class Method(ABC):
    """Abstract base class for priority estimation methods."""

    @abstractmethod
    def estimate(self, preference_matrix: np.ndarray) -> np.ndarray:
        """Estimate priorities from a preference matrix.

        Args:
            preference_matrix: Square reciprocal matrix of shape ``(n, n)``.

        Returns:
            Priority vector of shape ``(n,)``.
        """
        ...

    @staticmethod
    def _check_matrix(matrix: np.ndarray) -> None:
        """Validate that *matrix* is a well-formed AHP preference matrix.

        Raises:
            AHPModelError: If the matrix fails any consistency check.
        """
        h, w = matrix.shape

        if h != w:
            raise AHPModelError('Preference matrix must be square')
        if h < 2:
            raise AHPModelError('Preference matrix too small or empty')

        for i in range(h):
            for j in range(w):
                if i == j:
                    if matrix[i, j] != 1:
                        raise AHPModelError('Diagonal elements must be 1')
                else:
                    if abs(1.0 - matrix[i, j] * matrix[j, i]) > 0.011:
                        raise AHPModelError(
                            f'Reciprocity check failed at ({i},{j}): '
                            f'a[{i},{j}]={matrix[i, j]}, a[{j},{i}]={matrix[j, i]}'
                        )
