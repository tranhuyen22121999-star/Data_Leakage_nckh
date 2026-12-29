"""Khung phép kiểm tra Group Leakage (chưa cài đặt)."""

from __future__ import annotations

from leakage_audit.checks.base import AuditContext, BaseCheck, CheckResult


class GroupOverlapCheck(BaseCheck):
    """Phép kiểm tra trùng nhóm (group) giữa train và test."""

    name = "check_group_overlap"
    leakage_type = "group"

    def run(self, ctx: AuditContext) -> CheckResult:
        """Trả NOT_CHECKABLE; nêu thiếu group_col nếu ngữ cảnh không có."""
        missing_inputs = ["group_col"] if ctx.group_col is None else []
        return self.not_checkable(
            evidence="Phép kiểm tra chưa được cài đặt",
            missing_inputs=missing_inputs,
        )


def check_group_overlap(ctx: AuditContext) -> CheckResult:
    """Hàm tiện ích chạy GroupOverlapCheck trên ngữ cảnh."""
    return GroupOverlapCheck().run(ctx)
