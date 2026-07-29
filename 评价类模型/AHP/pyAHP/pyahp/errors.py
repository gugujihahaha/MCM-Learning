# -*- coding: utf-8 -*-
"""pyahp.errors

Custom exception classes for the pyAHP package.
"""

from __future__ import annotations


class AHPModelError(Exception):
    """Base exception for pyAHP model errors."""
    pass


class AHPMethodUnsupportedError(AHPModelError):
    """Raised when the model specifies an unsupported priority estimation method."""

    def __init__(self, supported: str, actual: str) -> None:
        self.supported = supported
        self.actual = actual

    def __str__(self) -> str:
        return f'Expected method to be one of [{self.supported}], got {self.actual!r}'


class AHPFieldEmptyError(AHPModelError):
    """Raised when a required field is missing or empty."""

    def __init__(self, field: str) -> None:
        self.field = field

    def __str__(self) -> str:
        return f'Field {self.field!r} should not be empty'


class AHPTypeMismatchError(AHPModelError):
    """Raised when a field has an unexpected type."""

    def __init__(self, field: str, expected: str, actual: str, list_elements: bool = False) -> None:
        self.field = field
        self.expected = expected
        self.actual = actual
        self.list_elements = list_elements

    def __str__(self) -> str:
        if self.list_elements:
            return f'Expected {self.field!r} list to have <{self.expected}> elements, got <{self.actual}>'
        return f'Expected {self.field!r} to be of type <{self.expected}>, got <{self.actual}>'


class AHPContainsDuplicateError(AHPModelError):
    """Raised when a list field contains duplicate entries."""

    def __init__(self, field: str) -> None:
        self.field = field

    def __str__(self) -> str:
        return f'Field {self.field!r} contains duplicates'


class AHPNonSquarePreferenceMatrixError(AHPModelError):
    """Raised when a preference matrix is not square or has wrong dimensions."""

    def __init__(self, kind: str, name: str, expected: int, actual_w: int, actual_h: int) -> None:
        self.kind = kind
        self.name = name
        self.expected = expected
        self.actual_w = actual_w
        self.actual_h = actual_h

    def __str__(self) -> str:
        return (
            f'Expecting {self.kind}:{self.name} preference matrix '
            f'to be {self.expected}x{self.expected}, '
            f'got {self.actual_w}x{self.actual_h}'
        )


class AHPMissingPreferenceMatrixError(AHPModelError):
    """Raised when a required preference matrix is missing."""

    def __init__(self, kind: str, name: str) -> None:
        self.kind = kind
        self.name = name

    def __str__(self) -> str:
        return f'Missing {self.kind!r} preference matrix for {self.name!r}'
