import os
import pandas as pd
from .config import AVAILABLE_DATASETS


class DatasetNotFoundError(Exception):
    pass


def load_dataset(dataset_name: str) -> pd.DataFrame:
    """
    Load a dataset by name from AVAILABLE_DATASETS.

    :param dataset_name: 'hospital' or 'students' (or other defined in config)
    :return: pandas DataFrame
    """
    if dataset_name not in AVAILABLE_DATASETS:
        raise DatasetNotFoundError(f"Unknown dataset: {dataset_name}")

    dataset_info = AVAILABLE_DATASETS[dataset_name]
    path = dataset_info["path"]

    if not os.path.exists(path):
        raise DatasetNotFoundError(
            f"Dataset file not found at {path}. "
            f"Make sure your CSV is placed in the data/ folder."
        )

    df = pd.read_csv(path)
    return df
