"""Hàm điều phối chạy toàn bộ các phép kiểm tra Data Leakage."""

from __future__ import annotations

from datetime import datetime, timezone
from typing import Any

import pandas as pd

from leakage_audit import __version__
from leakage_audit.checks import ALL_CHECKS
from leakage_audit.checks.base import AuditContext, BaseCheck, CheckResult, Status
from leakage_audit.report.models import AuditReport
from leakage_audit.utils.validation import validate_inputs


def _run_single_check(check: BaseCheck, ctx: AuditContext) -> CheckResult:
    """Chạy một phép kiểm tra, đổi mọi lỗi thành NOT_CHECKABLE kèm lý do."""
    try:
        result = check.run(ctx)
    except NotImplementedError as exc:
        reason = str(exc).strip() or "chưa được cài đặt"
        return CheckResult(
            name=check.name,
            leakage_type=check.leakage_type,
            status=Status.NOT_CHECKABLE,
            evidence=f"Phép kiểm tra ném NotImplementedError: {reason}",
        )
    except Exception as exc:  # noqa: BLE001 - cô lập lỗi để không hỏng cả lượt chạy
        return CheckResult(
            name=check.name,
            leakage_type=check.leakage_type,
            status=Status.NOT_CHECKABLE,
            evidence=f"Phép kiểm tra gặp lỗi bất ngờ: {type(exc).__name__}: {exc}",
        )

    if not isinstance(result, CheckResult):
        return CheckResult(
            name=check.name,
            leakage_type=check.leakage_type,
            status=Status.NOT_CHECKABLE,
            evidence=(
                "Phép kiểm tra trả về kiểu không hợp lệ: "
                f"{type(result).__name__}"
            ),
        )
    return result


def audit(
    train: pd.DataFrame,
    test: pd.DataFrame,
    target: str,
    group_col: str | None = None,
    metadata: dict[str, Any] | None = None,
    pipeline: Any = None,
    config: dict[str, Any] | None = None,
) -> AuditReport:
    """Chạy toàn bộ phép kiểm tra trên train/test và trả AuditReport."""
    validate_inputs(train, test, target, group_col)

    ctx = AuditContext(
        train=train,
        test=test,
        target=target,
        group_col=group_col,
        metadata=metadata,
        pipeline=pipeline,
        config=config,
    )

    results: list[CheckResult] = []
    for check in ALL_CHECKS:
        results.append(_run_single_check(check, ctx))

    inputs: dict[str, Any] = {
        "n_train": int(len(train)),
        "n_test": int(len(test)),
        "n_columns": int(len(train.columns)),
        "target": target,
        "group_col": group_col,
        "has_pipeline": pipeline is not None,
        "has_metadata": metadata is not None,
    }

    return AuditReport(
        results=results,
        inputs=inputs,
        generated_at=datetime.now(timezone.utc).isoformat(),
        tool_version=__version__,
    )
