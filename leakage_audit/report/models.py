"""Mô hình báo cáo kết quả kiểm toán Data Leakage."""

from __future__ import annotations

import json
from dataclasses import dataclass, field
from pathlib import Path
from typing import Any

from leakage_audit.checks.base import CheckResult, Status, to_jsonable


@dataclass
class AuditReport:
    """Báo cáo tổng hợp một lượt kiểm toán."""

    results: list[CheckResult] = field(default_factory=list)
    inputs: dict[str, Any] = field(default_factory=dict)
    generated_at: str = ""
    tool_version: str = ""
    schema_version: str = "1.1"

    @property
    def overall_status(self) -> Status:
        """Trạng thái tổng theo thứ tự ưu tiên FAIL > WARNING > NOT_CHECKABLE > PASS."""
        statuses = {result.status for result in self.results}
        for status in (Status.FAIL, Status.WARNING, Status.NOT_CHECKABLE):
            if status in statuses:
                return status
        return Status.PASS

    @property
    def counts(self) -> dict[str, int]:
        """Đếm số kết quả theo từng trạng thái, đủ 4 khóa theo thứ tự cố định."""
        counts: dict[str, int] = {
            Status.FAIL.value: 0,
            Status.WARNING.value: 0,
            Status.NOT_CHECKABLE.value: 0,
            Status.PASS.value: 0,
        }
        for result in self.results:
            counts[result.status.value] += 1
        return counts

    def summary(self) -> str:
        """Trả bảng tóm tắt dạng văn bản cho người đọc."""
        lines: list[str] = [
            f"Báo cáo kiểm toán Data Leakage (schema {self.schema_version}, tool {self.tool_version})",
            f"Trạng thái tổng: {self.overall_status.value}",
            "",
            "Kết quả theo phép kiểm tra:",
        ]
        if not self.results:
            lines.append("- Không có phép kiểm tra nào được chạy.")
        for result in self.results:
            evidence = result.evidence or "(không có bằng chứng)"
            lines.append(f"- {result.name} [{result.status.value}] {evidence}")
        counts = self.counts
        lines.append("")
        lines.append(
            "Tổng hợp: "
            + ", ".join(f"{status}={count}" for status, count in counts.items())
        )
        return "\n".join(lines)

    def to_dict(self) -> dict[str, Any]:
        """Trả biểu diễn dict đã JSON hóa được của báo cáo."""
        return {
            "schema_version": self.schema_version,
            "tool_version": self.tool_version,
            "generated_at": self.generated_at,
            "inputs": to_jsonable(self.inputs),
            "overall_status": self.overall_status.value,
            "counts": self.counts,
            "results": [result.to_dict() for result in self.results],
        }

    def to_json(self, path: str | Path | None = None) -> str:
        """Trả chuỗi JSON của báo cáo; nếu có path thì ghi thêm ra file."""
        payload = json.dumps(self.to_dict(), ensure_ascii=False, indent=2)
        if path is not None:
            target_path = Path(path)
            target_path.parent.mkdir(parents=True, exist_ok=True)
            target_path.write_text(payload, encoding="utf-8")
        return payload

    def to_html(self, path: str | Path | None = None) -> str:
        """Xuất HTML (chưa cài đặt)."""
        raise NotImplementedError("làm ở T-015")

    def to_excel(self, path: str | Path | None = None) -> str:
        """Xuất Excel (chưa cài đặt)."""
        raise NotImplementedError("làm ở T-015")
