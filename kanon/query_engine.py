from dataclasses import dataclass
from typing import Optional

import pandas as pd
from pandas.api.types import is_numeric_dtype

from .dataset_loader import load_dataset, DatasetNotFoundError
from .config import AVAILABLE_DATASETS
from .anonymizer import enforce_k_on_query_result, KAnonymityViolation


class QuerySuppressedError(Exception):
    """Raised when a query result is suppressed due to k-anonymity."""

    pass


class QueryError(Exception):
    """Raised when there is some error in the query."""

    pass


@dataclass
class QueryResult:
    dataset_name: str
    k: int
    filter_column: Optional[str]
    filter_value: Optional[str]
    agg_function: str
    agg_column: Optional[str]
    group_size: int
    value: float


def _apply_filter(df: pd.DataFrame, column: Optional[str], value: Optional[str]) -> pd.DataFrame:
    """
    Apply simple equality filter df[column] == value if both provided.
    If column or value is None/empty, returns df as-is.
    """
    if not column or not value:
        return df

    if column not in df.columns:
        raise QueryError(f"Filter column '{column}' not found in dataset.")

    series = df[column]

    # Try to cast the value to the same type as the column
    if is_numeric_dtype(series):
        try:
            cast_value = float(value)
        except ValueError:
            raise QueryError(
                f"Column '{column}' is numeric but filter value '{value}' "
                "cannot be converted to a number."
            )
    else:
        cast_value = value

    return df[series == cast_value]


def _aggregate(df: pd.DataFrame, agg_function: str, agg_column: Optional[str]) -> float:
    """
    Compute aggregation over df according to agg_function.
    Supported functions:
      - 'count': returns number of rows
      - 'avg': average of agg_column
    """
    agg_function = (agg_function or "").lower()

    if agg_function == "count":
        return float(len(df))

    if agg_function == "avg":
        if not agg_column:
            raise QueryError("Aggregation column is required for 'avg'.")

        if agg_column not in df.columns:
            raise QueryError(f"Aggregation column '{agg_column}' not found in dataset.")

        series = df[agg_column]
        if not is_numeric_dtype(series):
            raise QueryError(
                f"Aggregation column '{agg_column}' must be numeric for 'avg'."
            )

        return float(series.mean())

    raise QueryError(f"Unsupported aggregation function: '{agg_function}'.")


def run_query(
    dataset_name: str,
    k: int,
    filter_column: Optional[str],
    filter_value: Optional[str],
    agg_function: str,
    agg_column: Optional[str],
) -> QueryResult:
    """
    Run a k-anonymity-aware query on the given dataset.

    Steps:
    1. Load dataset.
    2. Apply simple equality filter.
    3. Enforce k-anonymity on the resulting group.
    4. Compute aggregation (COUNT or AVG).
    """
    if dataset_name not in AVAILABLE_DATASETS:
        raise QueryError(f"Unknown dataset: {dataset_name}")

    try:
        df = load_dataset(dataset_name)
    except DatasetNotFoundError as e:
        raise QueryError(str(e))

    # Apply filter
    df_filtered = _apply_filter(df, filter_column, filter_value)

    # Enforce k-anonymity on filtered group
    try:
        enforce_k_on_query_result(df_filtered, k)
    except KAnonymityViolation as e:
        raise QuerySuppressedError(str(e))

    # Compute aggregation
    value = _aggregate(df_filtered, agg_function, agg_column)

    return QueryResult(
        dataset_name=dataset_name,
        k=k,
        filter_column=filter_column,
        filter_value=filter_value,
        agg_function=agg_function,
        agg_column=agg_column,
        group_size=len(df_filtered),
        value=value,
    )
