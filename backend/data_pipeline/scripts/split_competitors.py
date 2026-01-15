from typing import List, Optional

import re
import pandas as pd
from loguru import logger


def split_competitors(df: pd.DataFrame, col: str = "competitors") -> pd.DataFrame:
    """Split competitors column into a list of competitor names (comma-separated), trimming whitespace.

    Rules:
    - Use comma as the separator
    - Convert empty/missing to pd.NA
    - Preserve valid values
    """
    df = df.copy()
    if col not in df.columns:
        logger.warning("Competitors column '{}' not found; skipping split", col)
        return df

    def _split(val: Optional[str]) -> Optional[List[str]]:
        if pd.isna(val) or not str(val).strip() or str(val).strip().lower() in {"-1", "unknown"}:
            return pd.NA
        s = str(val)
        parts = [p.strip() for p in re.split(r",", s) if p.strip()]
        return parts if parts else pd.NA

    df[col] = df[col].apply(_split)
    logger.info("Split competitors into lists in column '{}'", col)
    return df


if __name__ == "__main__":
    import pandas as pd

    df = pd.DataFrame({"competitors": ["Company A, Company B", None, "-1"]})
    print(split_competitors(df))
