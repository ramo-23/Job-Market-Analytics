import pandas as pd
from loguru import logger


def deduplicate_records(df: pd.DataFrame) -> pd.DataFrame:
    """Remove exact duplicate rows using all columns.

    Logs how many duplicates were removed and returns the deduplicated DataFrame.
    """
    df = df.copy()
    before = len(df)

    # Create a hashable representation for each cell so drop_duplicates can work
    def _make_hashable(x):
        try:
            if isinstance(x, list):
                return tuple(x)
            if isinstance(x, set):
                return tuple(sorted(x))
            if isinstance(x, dict):
                return tuple(sorted(x.items()))
            return x
        except Exception:
            return x

    df_for_dedup = df.copy()
    # Only apply to object dtype columns to avoid coercing numeric types
    for col in df_for_dedup.select_dtypes(include=["object"]).columns:
        df_for_dedup[col] = df_for_dedup[col].apply(_make_hashable)

    keep_mask = ~df_for_dedup.duplicated(keep="first")
    deduped = df.loc[keep_mask].copy()
    removed = before - len(deduped)
    if removed:
        logger.info("Removed {} exact duplicate rows", int(removed))
    else:
        logger.info("No duplicate rows found")
    return deduped


if __name__ == "__main__":
    import pandas as pd

    df = pd.DataFrame({"a": [1, 1, 2], "b": ["x", "x", "y"]})
    print(deduplicate_records(df))
