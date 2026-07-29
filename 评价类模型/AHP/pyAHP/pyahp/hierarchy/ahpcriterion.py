# 层次节点类——递归构建准则/子准则/方案树
# -*- coding: utf-8 -*-
"""pyahp.hierarchy.ahpcriterion

AHP hierarchy tree node class.
"""

from __future__ import annotations

from typing import Any

import numpy as np

from pyahp.utils import normalize_priorities


class AHPCriterion:
    """A node in the AHP hierarchy tree.

    Each node holds a preference matrix and children (sub-criteria or alternatives).
    The root node (``name=None``) corresponds to the goal/criteria level.

    Args:
        name: Name of this criterion, or ``None`` for the root node.
        model: The Analytic Hierarchy Process model dictionary.
        solver_cls: Method class used for priority estimation.
    """

    def __init__(self, name: str | None, model: dict[str, Any], solver_cls: type) -> None:
        self.name = name
        self.solver = solver_cls()
        self._pm: dict[str, Any] = model['preferenceMatrices']

        if name is None:
            child_names: list[str] = model['criteria']
            self._pm_key = 'criteria'
        else:
            child_names = model.get('subCriteria', {}).get(name)
            if child_names:
                self._pm_key = f'subCriteria:{name}'
            else:
                self._pm_key = f'alternatives:{name}'

        self.children: list[AHPCriterion] = [
            AHPCriterion(n, model, solver_cls) for n in child_names
        ] if child_names else []

    def __str__(self) -> str:
        return self.name or '<root>'

    def get_priorities(self) -> np.ndarray:
        """Compute local priorities and propagate up from children.

        Returns:
            Priority vector for this node's children (alternatives or sub-criteria).
        """
        local_pr = self.solver.estimate(np.array(self._pm[self._pm_key]))

        if not self.children:
            return local_pr

        child_prs = [c.get_priorities() for c in self.children]
        return normalize_priorities(child_prs, local_pr)
