import re
from typing import Optional

import pandas as pd
from loguru import logger


def clean_company(df: pd.DataFrame, col: str = "company_name") -> pd.DataFrame:
    """Remove trailing rating numbers from company name, trim and normalize casing.

    Args:
        df: pandas DataFrame
        col: column name for company

    Returns:
        pandas.DataFrame with cleaned company names
    """
    df = df.copy()
    if col not in df.columns:
        logger.warning("Company column '{}' not found; skipping company cleaning", col)
        return df

    def _clean(val: Optional[str]) -> Optional[str]:
        if pd.isna(val):
            return pd.NA
        s = str(val).strip()
        if not s:
            return pd.NA
        # remove trailing rating like ' 3.8' or ' 4' only if it appears to be a rating
        m = re.search(r"\s(\d(?:\.\d+)?)$", s)
        if m:
            # verify it's within rating bounds (0-5)
            try:
                rv = float(m.group(1))
                if 0.0 <= rv <= 5.0:
                    s = re.sub(r"\s+\d+(?:\.\d+)?$", "", s)
            except Exception:
                pass
        s = s.strip()
        if not s:
            return pd.NA
        # Preserve original casing but normalize extra whitespace
        return s

    df[col] = df[col].apply(_clean)
    logger.info("Cleaned company names in column '{}'", col)
    return df


if __name__ == "__main__":
    import pandas as pd

    df = pd.DataFrame({"company_name": ["Google 4.3", "Acme Corp ", None]})
    print(clean_company(df))
