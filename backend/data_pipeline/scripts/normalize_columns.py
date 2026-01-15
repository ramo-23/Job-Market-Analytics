import re
from typing import Pattern

import pandas as pd
from loguru import logger


def _to_snake(name: str) -> str:
    if not isinstance(name, str):
        return name
    s = name.strip()
    s = re.sub(r"[\u2000-\u206F\u2E00-\u2E7F\ufeff]", "", s)
    s = s.lower()
    s = re.sub(r"[ \t]+", "_", s)
    s = re.sub(r"[^a-z0-9_]+", "", s)
    s = re.sub(r"__+", "_", s)
    s = s.strip("_")
    return s


def normalize_columns(df: pd.DataFrame) -> pd.DataFrame:
    """Standardize column names to snake_case, trim whitespace, remove hidden characters.

    Args:
        df: pandas DataFrame

    Returns:
        pandas.DataFrame with normalized column names and trimmed string values
    """
    df = df.copy()
    # Normalize column names
    new_cols = {col: _to_snake(col) for col in df.columns}
    df.rename(columns=new_cols, inplace=True)

    # Trim whitespace and remove hidden characters from string columns
    obj_cols = df.select_dtypes(include=["object"]).columns
    for col in obj_cols:
        df[col] = (
            df[col]
            .astype("string")
            .str.replace(r"[\u2000-\u206F\u2E00-\u2E7F\ufeff]", "", regex=True)
            .str.strip()
            .replace({"": pd.NA})
        )

    logger.info("Normalized columns: {}", list(df.columns))
    return df


if __name__ == "__main__":
    import pandas as pd

    df = pd.DataFrame({"Job Title": ["Data Scientist ", None], "Company Name": ["X 4.3", "Y"]})
    print(normalize_columns(df))
