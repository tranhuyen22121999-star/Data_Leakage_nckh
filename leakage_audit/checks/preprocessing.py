"""Khung phép kiểm tra Preprocessing Leakage (chưa cài đặt)."""

from __future__ import annotations

from leakage_audit.checks.base import AuditContext, BaseCheck, CheckResult


class PreprocessingCheck(BaseCheck):
    """Phép kiểm tra rò rỉ do tiền xử lý trên toàn bộ dữ liệu."""

    name = "check_preprocessing"
    leakage_type = "preprocessing"

    def run(self, ctx: AuditContext) -> CheckResult:
        """Trả NOT_CHECKABLE; nêu thiếu pipeline nếu ngữ cảnh không có."""
        missing_inputs = ["pipeline"] if ctx.pipeline is None else []
        return self.not_checkable(
            evidence="Phép kiểm tra chưa được cài đặt",
            missing_inputs=missing_inputs,
        )


def check_preprocessing(ctx: AuditContext) -> CheckResult:
    """Hàm tiện ích chạy PreprocessingCheck trên ngữ cảnh."""
    return PreprocessingCheck().run(ctx)
