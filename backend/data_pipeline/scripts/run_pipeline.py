import sys
from pathlib import Path
from loguru import logger


def _ensure_scripts_in_path():
    # Ensure this scripts directory is importable when running the script
    scripts_dir = Path(__file__).resolve().parent
    if str(scripts_dir) not in sys.path:
        sys.path.insert(0, str(scripts_dir))


def run_pipeline():
    _ensure_scripts_in_path()

    # Local imports from sibling modules
    from load_raw_data import load_raw_data
    from normalize_columns import normalize_columns
    from clean_salary import clean_salary
    from clean_company import clean_company
    from clean_location import clean_location
    from clean_rating import clean_rating
    from clean_metadata import clean_metadata
    from parse_seniority import parse_seniority
    from split_competitors import split_competitors
    from deduplicate_records import deduplicate_records

    # Load
    df = load_raw_data()
    if df.empty:
        logger.error("No data loaded; aborting pipeline")
        return

    logger.info("Starting row count: {}", len(df))

    # Normalize columns and apply cleaning steps in order
    df = normalize_columns(df)
    df = clean_salary(df, salary_col="salary_estimate")
    df = clean_company(df, col="company_name")
    df = clean_location(df, loc_col="location")
    df = clean_rating(df, col="rating")
    df = clean_metadata(df)
    df = parse_seniority(df, title_col="job_title")
    df = split_competitors(df, col="competitors")
    df = deduplicate_records(df)

    # Ensure final schema exactly matches required output columns
    final_cols = [
        "job_title",
        "job_description",
        "rating",
        "company_name",
        "headquarters",
        "size",
        "founded",
        "type_of_ownership",
        "industry",
        "sector",
        "revenue",
        "competitors",
        "min_salary",
        "max_salary",
        "city",
        "state",
        "seniority_level",
    ]

    # Add missing columns as NaN and select only final columns
    for c in final_cols:
        if c not in df.columns:
            df[c] = pd.NA

    df = df[final_cols]

    # Save output
    out_dir = Path(__file__).resolve().parent.parent / "cleaned"
    out_dir.mkdir(parents=True, exist_ok=True)
    out_path = out_dir / "cleaned_jobs.csv"
    try:
        df.to_csv(out_path, index=False)
        logger.info("Saved cleaned data to {}", out_path)
    except Exception as exc:
        logger.exception("Failed to save cleaned data: {}", exc)
        return

    logger.info("Final row count: {}", len(df))
    logger.info("Final columns: {}", list(df.columns))
    print(f"Final rows: {len(df)}")
    print(f"Columns: {list(df.columns)}")


if __name__ == "__main__":
    run_pipeline()
