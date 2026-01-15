from pathlib import Path
from typing import Optional

import pandas as pd
from loguru import logger


def load_raw_data(path: Optional[Path] = None) -> pd.DataFrame:
    """Load raw CSV into a pandas DataFrame.

    Args:
        path: Optional Path to the CSV file. If None, defaults to ../raw/Uncleaned_DS_jobs.csv

    Returns:
        pandas.DataFrame: loaded DataFrame (empty DataFrame on failure)
    """
    default = Path(__file__).resolve().parent.parent / "raw" / "Uncleaned_DS_jobs.csv"
    csv_path = Path(path) if path else default

    try:
        df = pd.read_csv(csv_path)
        # Drop 'index' column if present (explicit requirement)
        if "index" in df.columns:
            df = df.drop(columns=["index"])
        logger.info("Loaded raw data from {} ({} rows)", csv_path, len(df))
        return df
    except FileNotFoundError:
        logger.error("Raw data file not found: {}", csv_path)
        return pd.DataFrame()
    except Exception as exc:
        logger.exception("Failed to load raw data: {}", exc)
        return pd.DataFrame()


if __name__ == "__main__":
    df = load_raw_data()
    print(df.shape)
