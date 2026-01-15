import numpy as np
import pandas as pd
from loguru import logger


def clean_rating(df: pd.DataFrame, col: str = "rating") -> pd.DataFrame:
    """Convert -1 to NaN, cast rating to float, validate range 0-5.

    Args:
        df: pandas DataFrame
        col: column name for rating

    Returns:
        pandas.DataFrame with cleaned `rating`
    """
    df = df.copy()
    if col not in df.columns:
        logger.warning("Rating column '{}' not found; skipping rating cleaning", col)
        return df

    # Replace -1 and sentinel strings with NaN, but preserve other valid values
    df[col] = df[col].replace({-1: pd.NA, "-1": pd.NA, "": pd.NA})

    # Convert to numeric floats
    df[col] = pd.to_numeric(df[col], errors="coerce").astype("float")

    # Invalidate out-of-range values (0-5)
    invalid = df[col].notna() & ~df[col].between(0.0, 5.0)
    if invalid.any():
        logger.warning("Found {} rating values outside 0-5; setting to NaN", int(invalid.sum()))
        df.loc[invalid, col] = pd.NA

    logger.info("Cleaned rating column '{}'", col)
    return df


if __name__ == "__main__":
    import pandas as pd

    df = pd.DataFrame({"rating": [-1, 4.3, 6, "-1", None]})
    print(clean_rating(df))
