import re
from pathlib import Path
from typing import Optional

import numpy as np
import pandas as pd
from loguru import logger


_num_re = re.compile(r"(\d+[\d\.,]*)([kKmM]?)")


def _parse_number(token: str) -> Optional[int]:
    if not isinstance(token, str):
        return None
    m = _num_re.search(token)
    if not m:
        return None
    num_str, suffix = m.groups()
    num_str = num_str.replace(",", "")
    try:
        val = float(num_str)
    except ValueError:
        return None
    mul = 1
    if suffix.lower() == "k":
        mul = 1000
    elif suffix.lower() == "m":
        mul = 1000000
    return int(val * mul)


def clean_salary(df: pd.DataFrame, salary_col: str = "salary_estimate") -> pd.DataFrame:
    """Extract min_salary and max_salary from messy salary field and drop original.

    Args:
        df: pandas DataFrame
        salary_col: column name for salary (post-normalization)

    Returns:
        pandas.DataFrame with `min_salary` and `max_salary` columns added and original dropped
    """
    df = df.copy()
    if salary_col not in df.columns:
        logger.warning("Salary column '{}' not found; skipping salary cleaning", salary_col)
        return df

    min_vals = []
    max_vals = []

    for raw in df[salary_col].fillna(""):
        raw_s = str(raw).strip()
        if not raw_s or raw_s.lower() in {"-1", "unknown", "na", "n/a"}:
            min_vals.append(pd.NA)
            max_vals.append(pd.NA)
            continue

        s = raw_s
        # Remove parentheses notes and common text; remove currency symbols but keep k/m suffixes
        s = re.sub(r"\(.*?\)", "", s)
        s = re.sub(r"[\$\u20B9\£\€]", "", s)  # strip currency symbols only
        s = s.replace("per hour", "").replace("a year", "")
        s = s.replace("to", "-")

        parts = re.split(r"\s*-\s*", s)
        nums = [_parse_number(p) for p in parts if _parse_number(p) is not None]

        if len(nums) >= 2:
            mn, mx = nums[0], nums[1]
        elif len(nums) == 1:
            mn = mx = nums[0]
        else:
            mn = mx = pd.NA

        # Validate numeric ranges
        def _valid_salary(v):
            if v is pd.NA or v is None or (isinstance(v, float) and np.isnan(v)):
                return False
            try:
                iv = int(v)
            except Exception:
                return False
            return 20000 <= iv <= 500000

        if not _valid_salary(mn):
            mn = pd.NA
        if not _valid_salary(mx):
            mx = pd.NA

        # If both present, ensure min <= max
        if mn is not pd.NA and mx is not pd.NA:
            try:
                if int(mn) > int(mx):
                    # swap or mark invalid; choose to swap to preserve data
                    mn, mx = min(int(mn), int(mx)), max(int(mn), int(mx))
            except Exception:
                mn, mx = pd.NA, pd.NA

        # Convert to int where possible
        mn = int(mn) if mn is not pd.NA else pd.NA
        mx = int(mx) if mx is not pd.NA else pd.NA

        min_vals.append(mn)
        max_vals.append(mx)

    df["min_salary"] = pd.Series(min_vals, index=df.index)
    df["max_salary"] = pd.Series(max_vals, index=df.index)

    try:
        df.drop(columns=[salary_col], inplace=True)
    except Exception:
        logger.debug("Could not drop salary column '{}'; it may not exist", salary_col)

    logger.info("Parsed salary into min_salary/max_salary and validated ranges")
    return df


if __name__ == "__main__":
    import pandas as pd

    df = pd.DataFrame({"salary_estimate": ["$105K-$167K (Glassdoor est.)", "$120,000", "Competitive"]})
    print(clean_salary(df))
