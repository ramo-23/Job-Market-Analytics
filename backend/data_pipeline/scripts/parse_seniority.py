from typing import Optional

import re
import pandas as pd
from loguru import logger


_LEVELS = ["Director", "Manager", "Lead", "Senior", "Mid", "Junior", "Intern"]

# Map trailing roman numerals or series designators to seniority where applicable
_ROMAN_MAP = {
    "i": "Junior",
    "ii": "Mid",
    "iii": "Senior",
    "iv": "Senior",
    "v": "Senior",
}

# Common synonyms or tokens mapping to canonical seniority
_SYNONYMS = {
    "intermediate": "Mid",
    "associate": "Junior",
    "assistant": "Junior",
    "principal": "Senior",
    "lead": "Lead",
}


def parse_seniority(df: pd.DataFrame, title_col: str = "job_title") -> pd.DataFrame:
    """Extract seniority level from `job_title` into `seniority_level` column.

    Supported levels: Intern, Junior, Mid, Senior, Lead, Manager, Director
    If no match is found, sets `seniority_level` to 'Not Specified'.
    """
    df = df.copy()
    if title_col not in df.columns:
        logger.warning("Title column '{}' not found; skipping seniority parsing", title_col)
        return df

    def _find_level(title: Optional[str]) -> str:
        if pd.isna(title) or not str(title).strip():
            return "Not Specified"
        s = str(title).strip()
        sl = s.lower()
        # Normalize punctuation to spaces and tokenize
        sl_clean = re.sub(r"[^a-z0-9\s]", " ", sl)
        tokens = [t for t in sl_clean.split() if t]

        # Detect common abbreviations for Senior/Junior (e.g., 'sr', 'sr.', 'jr') using tokens
        if any(t in {"sr", "senior"} for t in tokens):
            return "Senior"
        if any(t in {"jr", "junior"} for t in tokens):
            return "Junior"

        # Detect explicit synonyms like 'intermediate' -> Mid
        for key, mapped in _SYNONYMS.items():
            if key in tokens:
                return mapped

        # Detect trailing series designators like 'i', 'ii', 'iii' which often map to levels
        if tokens:
            last = tokens[-1]
            mapped = _ROMAN_MAP.get(last)
            if mapped:
                return mapped

        # Fallback to keyword search in order of precedence
        for level in _LEVELS:
            if level.lower() in sl:
                return level

        return "Not Specified"

    df["seniority_level"] = df[title_col].apply(_find_level)
    logger.info("Parsed seniority_level from '{}'", title_col)
    return df


if __name__ == "__main__":
    import pandas as pd

    df = pd.DataFrame({"job_title": ["Senior Data Scientist", "Intern - Data", "Lead Engineer"]})
    print(parse_seniority(df))
