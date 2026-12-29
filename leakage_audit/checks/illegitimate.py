"""Khung phép kiểm tra Illegitimate Feature / Target Leakage (chưa cài đặt)."""

from __future__ import annotations

from leakage_audit.checks.base import AuditContext, BaseCheck, CheckResult


class IllegitimateFeatureCheck(BaseCheck):
    """Phép kiểm tra đặc trưng hậu nghiệm hoặc chứa thông tin nhãn."""

    name = "check_illegitimate_feature"
    leakage_type = "target_feature"

    def run(self, ctx: AuditContext) -> CheckResult:
        """Trả NOT_CHECKABLE vì phép kiểm tra chưa được cài đặt."""
        return self.not_checkable(evidence="Phép kiểm tra chưa được cài đặt")


def check_illegitimate_feature(ctx: AuditContext) -> CheckResult:
    """Hàm tiện ích chạy IllegitimateFeatureCheck trên ngữ cảnh."""
    return IllegitimateFeatureCheck().run(ctx)
