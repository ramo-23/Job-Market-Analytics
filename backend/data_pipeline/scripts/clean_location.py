from pathlib import Path
from typing import Optional

import pandas as pd
from loguru import logger

# US state name -> abbreviation mapping (lowercase keys)
_STATES = {
    "alabama": "AL",
    "alaska": "AK",
    "arizona": "AZ",
    "arkansas": "AR",
    "california": "CA",
    "colorado": "CO",
    "connecticut": "CT",
    "delaware": "DE",
    "district of columbia": "DC",
    "florida": "FL",
    "georgia": "GA",
    "hawaii": "HI",
    "idaho": "ID",
    "illinois": "IL",
    "indiana": "IN",
    "iowa": "IA",
    "kansas": "KS",
    "kentucky": "KY",
    "louisiana": "LA",
    "maine": "ME",
    "maryland": "MD",
    "massachusetts": "MA",
    "michigan": "MI",
    "minnesota": "MN",
    "mississippi": "MS",
    "missouri": "MO",
    "montana": "MT",
    "nebraska": "NE",
    "nevada": "NV",
    "new hampshire": "NH",
    "new jersey": "NJ",
    "new mexico": "NM",
    "new york": "NY",
    "north carolina": "NC",
    "north dakota": "ND",
    "ohio": "OH",
    "oklahoma": "OK",
    "oregon": "OR",
    "pennsylvania": "PA",
    "rhode island": "RI",
    "south carolina": "SC",
    "south dakota": "SD",
    "tennessee": "TN",
    "texas": "TX",
    "utah": "UT",
    "vermont": "VT",
    "virginia": "VA",
    "washington": "WA",
    "west virginia": "WV",
    "wisconsin": "WI",
    "wyoming": "WY",
}


def _standardize_state(token: Optional[str]) -> Optional[str]:
    if token is None:
        return None
    t = str(token).strip()
    if not t:
        return None
    if len(t) == 2 and t.isalpha():
        return t.upper()
    abbr = _STATES.get(t.lower())
    if abbr:
        return abbr
    return t.upper()


def clean_location(df: pd.DataFrame, loc_col: str = "location") -> pd.DataFrame:
    """Split location into `city` and `state`, standardize state abbreviations, drop original column.

    Args:
        df: pandas DataFrame
        loc_col: column name for location

    Returns:
        pandas.DataFrame with `city` and `state` columns
    """
    df = df.copy()
    if loc_col not in df.columns:
        logger.warning("Location column '{}' not found; skipping location cleaning", loc_col)
        return df

    cities = []
    states = []

    for raw in df[loc_col].fillna(""):
        s = str(raw).strip()
        if not s or s.lower() in {"-1", "unknown", "na", "n/a"}:
            cities.append(pd.NA)
            states.append(pd.NA)
            continue

        if "," in s:
            parts = [p.strip() for p in s.split(",") if p.strip()]
            city = parts[0] if parts else pd.NA
            state_token = parts[1] if len(parts) > 1 else None
        else:
            parts = s.split()
            if len(parts) >= 2 and len(parts[-1]) <= 3:
                state_token = parts[-1]
                city = " ".join(parts[:-1])
            else:
                city = s
                state_token = None

        cities.append(city if city else pd.NA)
        states.append(_standardize_state(state_token) if state_token else pd.NA)

    df["city"] = pd.Series(cities, index=df.index)
    df["state"] = pd.Series(states, index=df.index)

    try:
        df.drop(columns=[loc_col], inplace=True)
    except Exception:
        logger.debug("Could not drop location column '{}'; it may not exist", loc_col)

    logger.info("Split location into city/state")
    return df


if __name__ == "__main__":
    import pandas as pd

    df = pd.DataFrame({"location": ["Fort Belvoir, VA", "San Francisco CA", None]})
    print(clean_location(df))
