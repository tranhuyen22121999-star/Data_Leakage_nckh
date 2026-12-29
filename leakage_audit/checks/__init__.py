"""Danh sách các phép kiểm tra Data Leakage theo thứ tự thực thi."""

from __future__ import annotations

from leakage_audit.checks.base import (
    AuditContext,
    BaseCheck,
    CheckResult,
    Risk,
    Status,
)
from leakage_audit.checks.duplicates import DuplicateCheck, check_duplicates
from leakage_audit.checks.group import GroupOverlapCheck, check_group_overlap
from leakage_audit.checks.illegitimate import (
    IllegitimateFeatureCheck,
    check_illegitimate_feature,
)
from leakage_audit.checks.preprocessing import PreprocessingCheck, check_preprocessing

# Thứ tự: preprocessing, duplicates, illegitimate, group.
ALL_CHECKS: list[BaseCheck] = [
    PreprocessingCheck(),
    DuplicateCheck(),
    IllegitimateFeatureCheck(),
    GroupOverlapCheck(),
]

__all__ = [
    "ALL_CHECKS",
    "AuditContext",
    "BaseCheck",
    "CheckResult",
    "Risk",
    "Status",
    "PreprocessingCheck",
    "DuplicateCheck",
    "IllegitimateFeatureCheck",
    "GroupOverlapCheck",
    "check_preprocessing",
    "check_duplicates",
    "check_illegitimate_feature",
    "check_group_overlap",
]
