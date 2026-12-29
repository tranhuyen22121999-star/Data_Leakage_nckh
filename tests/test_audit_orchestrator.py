"""Kiểm thử orchestrator audit() và schema kết quả."""

from __future__ import annotations

import importlib
import json
from pathlib import Path
from typing import Any

import numpy as np
import pandas as pd
import pytest

import leakage_audit
from leakage_audit import AuditReport, CheckResult, Risk, Status, audit
from leakage_audit.checks import ALL_CHECKS
from leakage_audit.checks.base import AuditContext, BaseCheck

FIXTURES_DIR = Path(__file__).parent / "fixtures"
EXPECTED_CHECK_NAMES = [
    "check_preprocessing",
    "check_duplicates",
    "check_illegitimate_feature",
    "check_group_overlap",
]
EXPECTED_RESULT_KEYS = [
    "name",
    "leakage_type",
    "status",
    "risk",
    "evidence",
    "recommendation",
    "details",
    "missing_inputs",
]
EXPECTED_REPORT_KEYS = [
    "schema_version",
    "tool_version",
    "generated_at",
    "inputs",
    "overall_status",
    "counts",
    "results",
]
EXPECTED_COUNT_KEYS = ["FAIL", "WARNING", "NOT_CHECKABLE", "PASS"]

audit_module = importlib.import_module("leakage_audit.audit")


@pytest.fixture
def sample_data() -> tuple[pd.DataFrame, pd.DataFrame]:
    train = pd.read_csv(FIXTURES_DIR / "sample_train.csv")
    test = pd.read_csv(FIXTURES_DIR / "sample_test.csv")
    return train, test


@pytest.fixture
def sample_metadata() -> dict[str, Any]:
    with open(FIXTURES_DIR / "sample_metadata.json", encoding="utf-8") as handle:
        return json.load(handle)


def test_package_exports_version() -> None:
    assert leakage_audit.__version__ == "0.1.0"
    assert callable(audit)


def test_all_checks_order() -> None:
    assert [check.name for check in ALL_CHECKS] == EXPECTED_CHECK_NAMES


def test_audit_returns_four_results_in_order(
    sample_data: tuple[pd.DataFrame, pd.DataFrame],
) -> None:
    train, test = sample_data
    report = audit(train, test, target="y", group_col="student_id")

    assert isinstance(report, AuditReport)
    assert len(report.results) == 4
    assert all(isinstance(result, CheckResult) for result in report.results)
    assert [result.name for result in report.results] == EXPECTED_CHECK_NAMES
    assert report.schema_version == "1.1"
    assert report.tool_version == leakage_audit.__version__
    assert report.generated_at


def test_audit_inputs_summary(
    sample_data: tuple[pd.DataFrame, pd.DataFrame],
    sample_metadata: dict[str, Any],
) -> None:
    train, test = sample_data
    report = audit(
        train,
        test,
        target="y",
        group_col="student_id",
        metadata=sample_metadata,
        pipeline=object(),
    )

    assert report.inputs == {
        "n_train": len(train),
        "n_test": len(test),
        "n_columns": len(train.columns),
        "target": "y",
        "group_col": "student_id",
        "has_pipeline": True,
        "has_metadata": True,
    }


def test_no_check_passes_when_unimplemented(
    sample_data: tuple[pd.DataFrame, pd.DataFrame],
    sample_metadata: dict[str, Any],
) -> None:
    train, test = sample_data
    report = audit(
        train,
        test,
        target="y",
        group_col="student_id",
        metadata=sample_metadata,
        pipeline=object(),
        config={"provisional": True},
    )

    assert all(result.status == Status.NOT_CHECKABLE for result in report.results)
    assert all(
        result.evidence == "Phép kiểm tra chưa được cài đặt"
        for result in report.results
    )
    assert all(result.risk == Risk.UNKNOWN for result in report.results)
    assert report.overall_status == Status.NOT_CHECKABLE


def test_fixture_audit_all_not_checkable(
    sample_data: tuple[pd.DataFrame, pd.DataFrame],
) -> None:
    train, test = sample_data
    report = audit(train, test, target="y")

    assert [result.status for result in report.results] == [
        Status.NOT_CHECKABLE
    ] * 4
    assert report.overall_status == Status.NOT_CHECKABLE


def test_missing_inputs_when_pipeline_and_group_absent(
    sample_data: tuple[pd.DataFrame, pd.DataFrame],
) -> None:
    train, test = sample_data
    report = audit(train, test, target="y")
    by_name = {result.name: result for result in report.results}

    assert by_name["check_preprocessing"].missing_inputs == ["pipeline"]
    assert by_name["check_group_overlap"].missing_inputs == ["group_col"]
    assert by_name["check_duplicates"].missing_inputs == []
    assert by_name["check_illegitimate_feature"].missing_inputs == []


def test_missing_inputs_empty_when_inputs_provided(
    sample_data: tuple[pd.DataFrame, pd.DataFrame],
) -> None:
    train, test = sample_data
    report = audit(
        train,
        test,
        target="y",
        group_col="student_id",
        pipeline=object(),
    )
    by_name = {result.name: result for result in report.results}

    assert by_name["check_preprocessing"].missing_inputs == []
    assert by_name["check_group_overlap"].missing_inputs == []
    assert all(r.status == Status.NOT_CHECKABLE for r in report.results)


def test_check_functions_return_not_checkable(
    sample_data: tuple[pd.DataFrame, pd.DataFrame],
) -> None:
    from leakage_audit.checks import (
        check_duplicates,
        check_group_overlap,
        check_illegitimate_feature,
        check_preprocessing,
    )

    train, test = sample_data
    ctx = AuditContext(train=train, test=test, target="y")

    results = [
        check_preprocessing(ctx),
        check_duplicates(ctx),
        check_illegitimate_feature(ctx),
        check_group_overlap(ctx),
    ]
    assert [result.name for result in results] == EXPECTED_CHECK_NAMES
    assert all(result.status == Status.NOT_CHECKABLE for result in results)
    assert results[0].missing_inputs == ["pipeline"]
    assert results[3].missing_inputs == ["group_col"]


@pytest.mark.parametrize(
    ("statuses", "expected"),
    [
        ([], Status.PASS),
        ([Status.PASS], Status.PASS),
        ([Status.PASS, Status.NOT_CHECKABLE], Status.NOT_CHECKABLE),
        ([Status.NOT_CHECKABLE, Status.PASS], Status.NOT_CHECKABLE),
        ([Status.PASS, Status.NOT_CHECKABLE, Status.WARNING], Status.WARNING),
        (
            [Status.WARNING, Status.NOT_CHECKABLE, Status.FAIL, Status.PASS],
            Status.FAIL,
        ),
        ([Status.FAIL, Status.WARNING], Status.FAIL),
    ],
)
def test_overall_status_priority(
    statuses: list[Status],
    expected: Status,
) -> None:
    results = [
        CheckResult(name=f"check_{index}", leakage_type="demo", status=status)
        for index, status in enumerate(statuses)
    ]
    report = AuditReport(results=results, inputs={})

    assert report.overall_status == expected


def test_counts_keys_order_and_values() -> None:
    report = AuditReport(
        results=[
            CheckResult(name="a", leakage_type="t", status=Status.PASS),
            CheckResult(name="b", leakage_type="t", status=Status.FAIL),
            CheckResult(name="c", leakage_type="t", status=Status.FAIL),
            CheckResult(name="d", leakage_type="t", status=Status.NOT_CHECKABLE),
        ],
        inputs={},
    )

    counts = report.counts
    assert list(counts.keys()) == EXPECTED_COUNT_KEYS
    assert counts == {"FAIL": 2, "WARNING": 0, "NOT_CHECKABLE": 1, "PASS": 1}

    empty_counts = AuditReport(results=[], inputs={}).counts
    assert list(empty_counts.keys()) == EXPECTED_COUNT_KEYS
    assert sum(empty_counts.values()) == 0


def test_to_dict_exact_keys(
    sample_data: tuple[pd.DataFrame, pd.DataFrame],
) -> None:
    train, test = sample_data
    report = audit(train, test, target="y", group_col="student_id")
    data = report.to_dict()

    assert list(data.keys()) == EXPECTED_REPORT_KEYS
    assert data["schema_version"] == "1.1"
    assert data["tool_version"] == "0.1.0"
    assert data["overall_status"] == "NOT_CHECKABLE"
    assert list(data["counts"].keys()) == EXPECTED_COUNT_KEYS
    assert list(data["inputs"].keys()) == [
        "n_train",
        "n_test",
        "n_columns",
        "target",
        "group_col",
        "has_pipeline",
        "has_metadata",
    ]
    assert len(data["results"]) == 4
    for result_dict in data["results"]:
        assert list(result_dict.keys()) == EXPECTED_RESULT_KEYS


def test_to_json_parseable_and_writes_file(
    sample_data: tuple[pd.DataFrame, pd.DataFrame],
    tmp_path: Path,
) -> None:
    train, test = sample_data
    report = audit(train, test, target="y", group_col="student_id")

    text = report.to_json()
    parsed = json.loads(text)
    assert parsed == report.to_dict()

    out_path = tmp_path / "subdir" / "audit_report.json"
    returned = report.to_json(out_path)
    assert out_path.exists()
    assert json.loads(out_path.read_text(encoding="utf-8")) == parsed
    assert returned == text


def test_details_with_numpy_types_is_jsonable() -> None:
    result = CheckResult(
        name="check_demo",
        leakage_type="demo",
        status=Status.WARNING,
        details={
            "n": np.int64(7),
            "rate": np.float32(0.25),
            "flag": np.bool_(True),
            "values": np.array([1, 2, 3]),
            "nested": {"mean": np.float64(1.5), "items": [np.int64(1)]},
            "str_arr": np.array(["a", "b"]),
        },
    )

    payload = result.to_dict()
    json.dumps(payload)  # không được ném lỗi

    assert payload["details"]["n"] == 7
    assert isinstance(payload["details"]["n"], int)
    assert payload["details"]["rate"] == pytest.approx(0.25)
    assert isinstance(payload["details"]["rate"], float)
    assert payload["details"]["flag"] is True
    assert payload["details"]["values"] == [1, 2, 3]
    assert payload["details"]["nested"]["mean"] == pytest.approx(1.5)
    assert payload["details"]["str_arr"] == ["a", "b"]
    # details gốc không bị thay đổi kiểu
    assert isinstance(result.details["n"], np.int64)


def test_check_result_status_and_risk_defaults() -> None:
    passed = CheckResult(name="a", leakage_type="t", status="PASS")
    assert passed.status == Status.PASS
    assert passed.risk == Risk.LOW

    warned = CheckResult(name="b", leakage_type="t", status=Status.WARNING)
    assert warned.risk == Risk.MEDIUM

    failed = CheckResult(name="c", leakage_type="t", status="FAIL")
    assert failed.risk == Risk.HIGH

    unknown = CheckResult(name="d", leakage_type="t", status="NOT_CHECKABLE")
    assert unknown.risk == Risk.UNKNOWN

    custom = CheckResult(
        name="e",
        leakage_type="t",
        status=Status.PASS,
        risk="high",
    )
    assert custom.risk == Risk.HIGH

    data = failed.to_dict()
    assert data["status"] == "FAIL"
    assert data["risk"] == "high"
    assert data["details"] == {}
    assert data["missing_inputs"] == []


def test_validation_type_errors(
    sample_data: tuple[pd.DataFrame, pd.DataFrame],
) -> None:
    train, test = sample_data

    with pytest.raises(TypeError):
        audit(train.to_dict(), test, target="y")
    with pytest.raises(TypeError):
        audit(train, "not a dataframe", target="y")
    with pytest.raises(TypeError):
        audit(None, test, target="y")


def test_validation_value_errors(
    sample_data: tuple[pd.DataFrame, pd.DataFrame],
) -> None:
    train, test = sample_data

    with pytest.raises(ValueError):
        audit(train, test.drop(columns=["x2"]), target="y")

    extra = test.copy()
    extra["x3"] = 1.0
    with pytest.raises(ValueError):
        audit(train, extra, target="y")

    with pytest.raises(ValueError):
        audit(train, test, target="khong_ton_tai")

    with pytest.raises(ValueError):
        audit(train, test, target="y", group_col="khong_ton_tai")


def test_report_excludes_raw_row_values(
    sample_data: tuple[pd.DataFrame, pd.DataFrame],
) -> None:
    train, test = sample_data
    report = audit(
        train,
        test,
        target="y",
        group_col="student_id",
        pipeline=object(),
    )
    text = report.to_json()

    raw_tokens: list[str] = []
    for frame in (train, test):
        for value in frame.to_numpy().ravel():
            if isinstance(value, str):
                raw_tokens.append(value)

    assert "S001" in raw_tokens
    for token in raw_tokens:
        assert token not in text


def test_report_excludes_sentinel_cell_values() -> None:
    sentinel_col = "SENTINEL_COLUMN_NAME"
    sentinel_cells = [
        "RAW_CELL_ALPHA_918273",
        "RAW_CELL_BETA_645342",
        "RAW_CELL_GAMMA_112233",
    ]
    train = pd.DataFrame(
        {"student_id": ["T-1", "T-2"], sentinel_col: sentinel_cells[:2], "y": [0, 1]}
    )
    test = pd.DataFrame(
        {"student_id": ["E-1"], sentinel_col: [sentinel_cells[2]], "y": [0]}
    )

    report = audit(train, test, target="y", group_col="student_id")
    text = report.to_json()
    summary = report.summary()

    for token in [*sentinel_cells, "T-1", "T-2", "E-1"]:
        assert token not in text
        assert token not in summary


def test_unexpected_check_error_is_isolated(
    sample_data: tuple[pd.DataFrame, pd.DataFrame],
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    class BoomCheck(BaseCheck):
        name = "check_boom"
        leakage_type = "demo"

        def run(self, ctx: AuditContext) -> CheckResult:
            raise RuntimeError("bỗng nhiên lỗi")

    class NotImplementedCheck(BaseCheck):
        name = "check_todo"
        leakage_type = "demo"

        def run(self, ctx: AuditContext) -> CheckResult:
            raise NotImplementedError("chưa làm")

    class PassCheck(BaseCheck):
        name = "check_pass"
        leakage_type = "demo"

        def run(self, ctx: AuditContext) -> CheckResult:
            return CheckResult(
                name=self.name,
                leakage_type=self.leakage_type,
                status=Status.PASS,
                evidence="ổn",
            )

    monkeypatch.setattr(
        audit_module,
        "ALL_CHECKS",
        [BoomCheck(), NotImplementedCheck(), PassCheck()],
    )
    train, test = sample_data
    report = audit(train, test, target="y")

    assert [result.name for result in report.results] == [
        "check_boom",
        "check_todo",
        "check_pass",
    ]
    boom, todo, passed = report.results
    assert boom.status == Status.NOT_CHECKABLE
    assert "RuntimeError" in boom.evidence
    assert "bỗng nhiên lỗi" in boom.evidence
    assert todo.status == Status.NOT_CHECKABLE
    assert "NotImplementedError" in todo.evidence
    assert passed.status == Status.PASS
    # FAIL > WARNING > NOT_CHECKABLE > PASS
    assert report.overall_status == Status.NOT_CHECKABLE


def test_check_returning_invalid_type_is_isolated(
    sample_data: tuple[pd.DataFrame, pd.DataFrame],
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    class BadReturnCheck(BaseCheck):
        name = "check_bad"
        leakage_type = "demo"

        def run(self, ctx: AuditContext) -> CheckResult:
            return "khong phai CheckResult"  # type: ignore[return-value]

    monkeypatch.setattr(audit_module, "ALL_CHECKS", [BadReturnCheck()])
    train, test = sample_data
    report = audit(train, test, target="y")

    assert len(report.results) == 1
    assert report.results[0].status == Status.NOT_CHECKABLE
    assert "kiểu không hợp lệ" in report.results[0].evidence


def test_summary_contains_key_information(
    sample_data: tuple[pd.DataFrame, pd.DataFrame],
) -> None:
    train, test = sample_data
    report = audit(train, test, target="y", group_col="student_id")
    text = report.summary()

    assert "NOT_CHECKABLE" in text
    assert "check_preprocessing" in text
    assert "NOT_CHECKABLE=4" in text


def test_export_stubs_not_implemented(
    sample_data: tuple[pd.DataFrame, pd.DataFrame],
) -> None:
    train, test = sample_data
    report = audit(train, test, target="y")

    with pytest.raises(NotImplementedError, match="làm ở T-015"):
        report.to_html()
    with pytest.raises(NotImplementedError, match="làm ở T-015"):
        report.to_excel()


def test_config_files_are_valid_json_and_provisional() -> None:
    config_dir = Path(leakage_audit.__file__).parent / "config"

    thresholds = json.loads(
        (config_dir / "default_thresholds.json").read_text(encoding="utf-8")
    )
    assert thresholds["provisional"] is True
    for check_name in ("preprocessing", "duplicates", "illegitimate", "group"):
        assert check_name in thresholds
        assert thresholds[check_name]["provisional"] is True
        for key, value in thresholds[check_name].items():
            if key != "provisional":
                assert value is None

    schema = json.loads(
        (config_dir / "metadata.schema.json").read_text(encoding="utf-8")
    )
    assert schema["type"] == "object"
    for key in ("prediction_time", "target", "group_col", "features"):
        assert key in schema["properties"]
    feature_schema = schema["properties"]["features"]["additionalProperties"]
    assert "available_at_prediction" in feature_schema["required"]
    assert set(feature_schema["properties"]["role"]["enum"]) == {
        "feature",
        "target",
        "id",
        "group",
    }


def test_sample_metadata_matches_schema_requirements(
    sample_metadata: dict[str, Any],
) -> None:
    for key in ("prediction_time", "target", "group_col", "features"):
        assert key in sample_metadata
    assert isinstance(sample_metadata["prediction_time"], str)
    assert isinstance(sample_metadata["target"], str)
    assert sample_metadata["group_col"] is None or isinstance(
        sample_metadata["group_col"], str
    )
    assert isinstance(sample_metadata["features"], dict)
    for feature in sample_metadata["features"].values():
        assert isinstance(feature["available_at_prediction"], bool)
        if "role" in feature:
            assert feature["role"] in {"feature", "target", "id", "group"}
        if "description" in feature:
            assert isinstance(feature["description"], str)
