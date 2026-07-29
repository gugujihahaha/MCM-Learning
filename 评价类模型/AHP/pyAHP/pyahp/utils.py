# -*- coding: utf-8 -*-
"""pyahp.utils

Common utility functions for the pyAHP package.
"""

from __future__ import annotations

import numpy as np
import numpy.typing as npt


def normalize_priorities(
    children_pr: npt.ArrayLike,
    global_pr: npt.ArrayLike,
) -> np.ndarray:
    """Normalize child priorities by global criterion weights.

    Performs global prioritisation — weighted sum of child priority vectors
    by the parent criterion's priority vector.

    Args:
        children_pr: Priority vectors of children (alternatives or sub-criteria),
            shape ``(n_children, n_alternatives)``.
        global_pr: Global priority vector of the parent criteria,
            shape ``(n_children,)``.

    Returns:
        Normalized global priority vector, shape ``(n_alternatives,)``.
    """
    return np.dot(global_pr, children_pr)
