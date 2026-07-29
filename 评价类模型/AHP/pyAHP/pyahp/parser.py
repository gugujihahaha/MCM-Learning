# -*- coding: utf-8 -*-
"""pyahp.parser

Model validation and parsing for AHP model dictionaries.
"""

from __future__ import annotations

from collections import deque
from typing import Any

import numpy as np

from pyahp.errors import (
    AHPContainsDuplicateError,
    AHPFieldEmptyError,
    AHPMethodUnsupportedError,
    AHPMissingPreferenceMatrixError,
    AHPNonSquarePreferenceMatrixError,
    AHPTypeMismatchError,
)
from pyahp.hierarchy import AHPModel
from pyahp.methods import ApproximateMethod, EigenvalueMethod, GeometricMethod

METHODS: dict[str, type] = {
    'approximate': ApproximateMethod,
    'eigenvalue': EigenvalueMethod,
    'geometric': GeometricMethod,
}


def _check_str_list(name: str, values: Any) -> None:
    """Validate that *values* is a non-empty list of unique strings."""
    if not isinstance(values, list):
        raise AHPTypeMismatchError(name, 'list', type(values).__name__)
    if not values:
        raise AHPFieldEmptyError(name)
    for v in values:
        if not isinstance(v, str):
            raise AHPTypeMismatchError(name, 'str', type(v).__name__, list_elements=True)
    if len(values) != len(set(values)):
        raise AHPContainsDuplicateError(name)


def _check_pm(name: str, pm: Any, kind: str, expected_size: int) -> None:
    """Validate that a preference matrix exists and is square with the expected size."""
    if pm is None:
        raise AHPMissingPreferenceMatrixError(kind, name)
    pm = np.array(pm)
    h, w = pm.shape
    if h != w or h != expected_size:
        raise AHPNonSquarePreferenceMatrixError(kind, name, expected_size, w, h)


def validate_model(model: dict) -> None:
    """Validate an AHP model dictionary.

    Args:
        model: The Analytic Hierarchy Process model.

    Raises:
        AHPModelError: When validation fails.
    """
    if not isinstance(model, dict):
        raise AHPTypeMismatchError('model', 'dict', type(model).__name__)
    if not model:
        raise AHPFieldEmptyError('model')

    # --- method ---
    method = model.get('method')
    if method is None:
        raise AHPFieldEmptyError('method')
    if not isinstance(method, str):
        raise AHPTypeMismatchError('method', 'str', type(method).__name__)
    if method not in METHODS:
        raise AHPMethodUnsupportedError(', '.join(METHODS), method)

    # --- criteria & alternatives ---
    _check_str_list('criteria', model.get('criteria'))
    _check_str_list('alternatives', model.get('alternatives'))

    n_alt = len(model['alternatives'])
    criteria = model['criteria']
    pm_dict = model['preferenceMatrices']
    sub_criteria_map = model.get('subCriteria', {})

    # Validate criteria-level PM
    _check_pm('criteria', pm_dict.get('criteria'), 'criteria', len(criteria))

    # BFS over the criteria/sub-criteria tree
    q: deque[str] = deque(criteria)

    while q:
        name = q.popleft()
        sub = sub_criteria_map.get(name)

        if sub:
            _check_str_list(f'subCriteria:{name}', sub)
            _check_pm(name, pm_dict.get(f'subCriteria:{name}'), 'subCriteria', len(sub))
            q.extend(sub)
        else:
            _check_pm(name, pm_dict.get(f'alternatives:{name}'), 'alternatives', n_alt)


def parse(model: dict) -> AHPModel:
    """Validate and parse an AHP model.

    Args:
        model: The Analytic Hierarchy Process model.

    Returns:
        The parsed hierarchy model ready for priority computation.
    """
    validate_model(model)
    solver_cls = METHODS[model['method']]
    return AHPModel(model, solver_cls)
