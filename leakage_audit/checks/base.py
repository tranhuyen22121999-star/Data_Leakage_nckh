"""Schema kết quả và lớp cơ sở cho các phép kiểm tra Data Leakage."""

from __future__ import annotations

from abc import ABC, abstractmethod
from dataclasses import dataclass, field
from datetime import date, datetime
from enum import Enum
from typing import Any

import numpy as np
import pandas as pd


class Status(str, Enum):
    """Bốn trạng thái kết quả của một phép kiểm tra."""

    PASS = "PASS"
    WARNING = "WARNING"
    FAIL = "FAIL"
    NOT_CHECKABLE = "NOT_CHECKABLE"


class Risk(str, Enum):
    """Mức rủi ro suy ra từ trạng thái kiểm tra."""

    LOW = "low"
    MEDIUM = "medium"
    HIGH = "high"
    UNKNOWN = "unknown"


# Mức rủi ro mặc định theo từng trạng thái.
DEFAULT_RISK_BY_STATUS: dict[Status, Risk] = {
    Status.PASS: Risk.LOW,
    Status.WARNING: Risk.MEDIUM,
    Status.FAIL: Risk.HIGH,
    Status.NOT_CHECKABLE: Risk.UNKNOWN,
}


def to_jsonable(value: Any) -> Any:
    """Chuyển đệ quy giá trị (kể cả kiểu NumPy) sang kiểu JSON hóa được."""
    if isinstance(value, Enum):
        return value.value
    if isinstance(value, np.generic):
        return value.item()
    if isinstance(value, np.ndarray):
        return [to_jsonable(item) for item in value.tolist()]
    if isinstance(value, dict):
        return {str(key): to_jsonable(item) for key, item in value.items()}
    if isinstance(value, (list, tuple, set, frozenset)):
        return [to_jsonable(item) for item in value]
    if isinstance(value, (datetime, date)):
        return value.isoformat()
    if isinstance(value, np.dtype):
        return str(value)
    return value


@dataclass
class CheckResult:
    """Kết quả của một phép kiểm tra Data Leakage."""

    name: str
    leakage_type: str
    status: Status
    evidence: str = ""
    risk: Risk | str = ""
    recommendation: str = ""
    details: dict[str, Any] = field(default_factory=dict)
    missing_inputs: list[str] = field(default_factory=list)

    def __post_init__(self) -> None:
        """Chuẩn hóa status/risk và điền mức rủi ro mặc định."""
        if not isinstance(self.status, Status):
            self.status = Status(str(self.status).upper())
        if not self.risk:
            self.risk = DEFAULT_RISK_BY_STATUS[self.status]
        elif not isinstance(self.risk, Risk):
            self.risk = Risk(str(self.risk).lower())
        if self.evidence is None:
            self.evidence = ""
        if self.recommendation is None:
            self.recommendation = ""
        if self.details is None:
            self.details = {}
        if self.missing_inputs is None:
            self.missing_inputs = []
        else:
            self.missing_inputs = list(self.missing_inputs)

    def to_dict(self) -> dict[str, Any]:
        """Trả biểu diễn dict đã JSON hóa được của kết quả."""
        return {
            "name": self.name,
            "leakage_type": self.leakage_type,
            "status": self.status.value,
            "risk": self.risk.value,
            "evidence": self.evidence,
            "recommendation": self.recommendation,
            "details": to_jsonable(self.details),
            "missing_inputs": list(self.missing_inputs),
        }


@dataclass
class AuditContext:
    """Ngữ cảnh đầu vào cho một lượt kiểm toán."""

    train: pd.DataFrame
    test: pd.DataFrame
    target: str
    group_col: str | None = None
    metadata: dict[str, Any] | None = None
    pipeline: Any = None
    config: dict[str, Any] | None = None


class BaseCheck(ABC):
    """Lớp cơ sở cho mọi phép kiểm tra Data Leakage."""

    name: str = ""
    leakage_type: str = ""

    @abstractmethod
    def run(self, ctx: AuditContext) -> CheckResult:
        """Chạy phép kiểm tra trên ngữ cảnh và trả về CheckResult."""

    def not_checkable(
        self,
        evidence: str,
        missing_inputs: list[str] | None = None,
        recommendation: str = "",
    ) -> CheckResult:
        """Tiện ích tạo CheckResult NOT_CHECKABLE kèm lý do."""
        return CheckResult(
            name=self.name,
            leakage_type=self.leakage_type,
            status=Status.NOT_CHECKABLE,
            evidence=evidence,
            recommendation=recommendation,
            missing_inputs=list(missing_inputs or []),
        )
