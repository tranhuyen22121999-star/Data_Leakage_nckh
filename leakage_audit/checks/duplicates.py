"""Khung phép kiểm tra Duplicate Leakage (chưa cài đặt)."""

from __future__ import annotations

from leakage_audit.checks.base import AuditContext, BaseCheck, CheckResult


class DuplicateCheck(BaseCheck):
    """Phép kiểm tra bản ghi trùng lặp giữa train và test."""

    name = "check_duplicates"
    leakage_type = "duplicate"

    def run(self, ctx: AuditContext) -> CheckResult:
        """Trả NOT_CHECKABLE vì phép kiểm tra chưa được cài đặt."""
        return self.not_checkable(evidence="Phép kiểm tra chưa được cài đặt")


def check_duplicates(ctx: AuditContext) -> CheckResult:
    """Hàm tiện ích chạy DuplicateCheck trên ngữ cảnh."""
    return DuplicateCheck().run(ctx)
