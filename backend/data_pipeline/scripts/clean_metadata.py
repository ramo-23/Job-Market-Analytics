import pandas as pd
from loguru import logger


def clean_metadata(df: pd.DataFrame) -> pd.DataFrame:
    """Clean Size, Revenue, Industry, Sector, Type of ownership columns.

    - Replaces -1, Unknown, empty with NaN
    - Normalizes text casing

    Args:
        df: pandas DataFrame

    Returns:
        pandas.DataFrame with cleaned metadata fields
    """
    df = df.copy()
    candidates = [
        "headquarters",
        "size",
        "founded",
        "type_of_ownership",
        "industry",
        "sector",
        "revenue",
    ]

    for col in candidates:
        if col not in df.columns:
            continue
        # Replace common sentinel values with NaN
        df[col] = df[col].replace({"-1": pd.NA, -1: pd.NA, "Unknown": pd.NA, "unknown": pd.NA, "": pd.NA})
        # Normalize textual fields but preserve valid values
        if col in {"headquarters", "size", "type_of_ownership", "industry", "sector", "revenue"}:
            if df[col].dtype == "object" or pd.api.types.is_string_dtype(df[col]):
                df[col] = df[col].astype("string").str.strip().replace({"": pd.NA})
        # Founded should be integer if possible
        if col == "founded" and col in df.columns:
            df[col] = pd.to_numeric(df[col], errors="coerce").astype("Float64")

    logger.info("Cleaned metadata columns present: {}", [c for c in candidates if c in df.columns])
    return df


if __name__ == "__main__":
    import pandas as pd

    df = pd.DataFrame({"size": ["1000+ employees", "-1", None], "revenue": ["$1B+", "Unknown", "500M"]})
    print(clean_metadata(df))
