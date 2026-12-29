"""Kiểm tra tính hợp lệ của đầu vào cho lượt kiểm toán."""

from __future__ import annotations

import pandas as pd


def validate_inputs(
    train: pd.DataFrame,
    test: pd.DataFrame,
    target: str,
    group_col: str | None = None,
) -> None:
    """Kiểm tra train/test là DataFrame cùng cột và có đủ cột target/group_col."""
    if not isinstance(train, pd.DataFrame):
        raise TypeError("train phải là pandas.DataFrame")
    if not isinstance(test, pd.DataFrame):
        raise TypeError("test phải là pandas.DataFrame")

    train_columns = set(train.columns)
    test_columns = set(test.columns)
    if train_columns != test_columns:
        only_train = sorted(str(col) for col in train_columns - test_columns)
        only_test = sorted(str(col) for col in test_columns - train_columns)
        raise ValueError(
            "train và test phải có cùng tập cột "
            f"(chỉ có ở train: {only_train}; chỉ có ở test: {only_test})"
        )

    if target not in train_columns:
        raise ValueError(f"Thiếu cột target '{target}' trong train/test")

    if group_col is not None and group_col not in train_columns:
        raise ValueError(f"Thiếu cột group_col '{group_col}' trong train/test")
