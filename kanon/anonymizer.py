import pandas as pd
from typing import List


class KAnonymityViolation(Exception):
    pass


def check_dataset_k_anonymity(
    df: pd.DataFrame, quasi_identifiers: List[str], k: int
) -> bool:
    """
    Check if the entire dataset satisfies k-anonymity with respect to
    the given quasi-identifier columns.

    :return: True if dataset is k-anonymous, False otherwise.
    """
    if k < 1:
        raise ValueError("k must be >= 1")

    if not quasi_identifiers:
        # No QIs provided; nothing to check
        return True

    for col in quasi_identifiers:
        if col not in df.columns:
            raise ValueError(
                f"Quasi-identifier column '{col}' not found in dataset."
            )

    # Group by QIs and check minimum group size
    groups = df.groupby(quasi_identifiers)
    min_group_size = groups.size().min()
    return min_group_size >= k


def enforce_k_on_query_result(df_filtered: pd.DataFrame, k: int):
    """
    Enforce k-anonymity: if the filtered DataFrame has fewer than k rows,
    raise a KAnonymityViolation to indicate the query result must be suppressed.
    """
    if len(df_filtered) < k:
        raise KAnonymityViolation(
            f"Result size {len(df_filtered)} is less than k={k}. "
            "Query result must be suppressed."
        )
