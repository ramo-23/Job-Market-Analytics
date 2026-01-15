from pathlib import Path
import logging
from typing import Iterator, List, Tuple, Set, Optional

import pandas as pd
import pyodbc
import numpy as np

# ---------- Configuration ----------
SERVER = r"RAMSEY-FLEX-5\SQLEXPRESS"
DATABASE = "JobMarketAnalytics"
DRIVER = "ODBC Driver 17 for SQL Server"
TRUSTED_CONNECTION = "yes"

# CSV path relative to repository root (script lives in database/seeds/)
CSV_PATH = Path(__file__).resolve().parents[2] / "backend" / "data_pipeline" / "cleaned" / "cleaned_jobs.csv"

CHUNK_SIZE = 5000  # rows per batch
TABLE_NAME = "job_listings"
TABLE_SCHEMA = "dbo"

# Columns expected to be integer salaries (attempt conversion if present)
SALARY_COLUMNS = ["min_salary", "max_salary"]

# Required non-null columns in the target table
REQUIRED_COLUMNS = ["job_title", "company_name", "seniority_level"]

# Column -> target conversion hint (pandas dtype names)
TYPE_CONVERSIONS = {
    "rating": "float",
    "founded": "Int64",
    "min_salary": "Int64",
    "max_salary": "Int64",
}

# NVARCHAR max lengths for columns (exclude NVARCHAR(MAX) fields)
MAX_LENGTHS = {
    "job_title": 255,
    "company_name": 255,
    "headquarters": 255,
    "size": 100,
    "type_of_ownership": 100,
    "industry": 150,
    "sector": 150,
    "revenue": 150,
    "city": 100,
    "state": 10,
    "seniority_level": 50,
}

# ---------- Logging ----------
logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s %(levelname)s %(message)s",
)
logger = logging.getLogger(__name__)


def connect_db(server: str = SERVER, database: str = DATABASE, driver: str = DRIVER) -> pyodbc.Connection:
    """
    Connect to SQL Server using Windows Authentication (Trusted Connection).
    Returns a pyodbc.Connection.
    """
    conn_str = (
        f"DRIVER={{{driver}}};"
        f"SERVER={server};"
        f"DATABASE={database};"
        f"Trusted_Connection={TRUSTED_CONNECTION};"
    )
    conn = pyodbc.connect(conn_str, autocommit=False)
    return conn


def load_csv_chunks(path: Path = CSV_PATH, chunksize: int = CHUNK_SIZE) -> Iterator[pd.DataFrame]:
    """
    Yield DataFrame chunks from CSV to avoid loading entire file into memory.
    """
    if not path.exists():
        raise FileNotFoundError(f"CSV file not found at: {path}")
    for chunk in pd.read_csv(path, chunksize=chunksize, dtype=str, keep_default_na=False, na_values=["", "NA", "None"]):
        # read as strings first, we'll convert typed columns later
        yield chunk


def _get_table_columns(conn: pyodbc.Connection, table: str = TABLE_NAME, schema: str = TABLE_SCHEMA) -> Set[str]:
    """
    Retrieve column names for the target table from INFORMATION_SCHEMA.
    """
    query = """
        SELECT COLUMN_NAME
        FROM INFORMATION_SCHEMA.COLUMNS
        WHERE TABLE_SCHEMA = ? AND TABLE_NAME = ?
        ORDER BY ORDINAL_POSITION
    """
    cur = conn.cursor()
    cur.execute(query, (schema, table))
    cols = {row[0] for row in cur.fetchall()}
    return cols


def _to_python_native(val):
    """
    Convert numpy / pandas scalar types to Python native types for pyodbc.
    """
    # Map pandas/NumPy NA-like values to None for pyodbc
    try:
        if pd.isna(val):
            return None
    except Exception:
        pass
    if val is None:
        return None
    if isinstance(val, (np.integer,)):
        return int(val)
    if isinstance(val, (np.floating,)):
        return float(val)
    if isinstance(val, (np.bool_)):
        return bool(val)
    if isinstance(val, (pd.Timestamp,)):
        return val.to_pydatetime()
    return val


def _prepare_chunk(df: pd.DataFrame, table_cols: Set[str]) -> Tuple[List[str], List[Tuple]]:
    """
    - Filter dataframe columns to those that exist in the table (preserve order).
    - Perform basic type conversions (salary columns -> integers where possible).
    - Replace missing values with None for DB insertion.
    - Return (columns_list, rows_as_tuples).
    """
    # Keep only columns present in DB, preserve df column order
    cols = [c for c in df.columns if c in table_cols]
    if not cols:
        return [], []

    working = df[cols].copy()

    # Normalize empty strings to NaN for numeric conversion
    working.replace({"": pd.NA}, inplace=True)

    # Apply configured type conversions where present
    for col, target in TYPE_CONVERSIONS.items():
        if col in working.columns:
            if target == "float":
                working[col] = pd.to_numeric(working[col], errors="coerce").astype(float)
                # round rating to single decimal if present
                working[col] = working[col].round(1)
            else:
                # Use pandas nullable integer for integer-like columns
                working[col] = pd.to_numeric(working[col], errors="coerce").astype("Int64")

    # Drop rows missing required, non-nullable columns (if those columns exist)
    reqs = [c for c in REQUIRED_COLUMNS if c in working.columns]
    if reqs:
        before = len(working)
        working = working.dropna(subset=reqs, how="any")
        after = len(working)
        if after < before:
            logger.warning("Dropped %d rows missing required columns: %s", before - after, ",".join(reqs))

    # Replace pandas NA / NaN with None for DB driver
    # Use replace for pd.NA and where for other nulls
    working = working.replace({pd.NA: None})
    working = working.where(pd.notnull(working), None)

    # Truncate string columns to the target NVARCHAR lengths to avoid SQL errors
    for col, maxlen in MAX_LENGTHS.items():
        if col in working.columns:
            def _truncate(v):
                if v is None:
                    return None
                # Only operate on string-like values; leave other types untouched
                if isinstance(v, str):
                    if len(v) > maxlen:
                        return v[:maxlen]
                    return v
                return v

            working[col] = working[col].map(_truncate)

    # Convert rows to list of tuples with Python native types
    rows = []
    for row in working.itertuples(index=False, name=None):
        converted = tuple(_to_python_native(v) for v in row)
        rows.append(converted)

    return cols, rows


def insert_chunk(conn: pyodbc.Connection, df_chunk: pd.DataFrame, table: str = TABLE_NAME, schema: str = TABLE_SCHEMA) -> int:
    """
    Insert a single DataFrame chunk into the SQL Server table using parameterized queries.
    Returns number of rows successfully inserted for this chunk.
    """
    if df_chunk.empty:
        return 0

    table_cols = _get_table_columns(conn, table, schema)
    cols, rows = _prepare_chunk(df_chunk, table_cols)
    if not cols:
        logger.warning("No matching columns found between CSV chunk and target table; skipping chunk.")
        return 0
    if not rows:
        logger.info("Chunk contained no insertable rows after cleaning; skipping.")
        return 0

    col_list_sql = ", ".join(f"[{c}]" for c in cols)
    placeholders = ", ".join("?" for _ in cols)
    full_table = f"[{schema}].[{table}]"
    insert_sql = f"INSERT INTO {full_table} ({col_list_sql}) VALUES ({placeholders})"

    cur = conn.cursor()
    # Speed up executemany for pyodbc + SQL Server
    try:
        cur.fast_executemany = True
    except Exception:
        pass

    try:
        cur.executemany(insert_sql, rows)
        conn.commit()
        inserted = cur.rowcount if cur.rowcount != -1 else len(rows)
        logger.info("Inserted %d rows into %s", inserted, full_table)
        return inserted
    except Exception as exc:
        conn.rollback()
        logger.exception("Batch insert failed: %s", exc)
        # Return 0 for failed batch; user can inspect logs to diagnose
        return 0
    finally:
        try:
            cur.close()
        except Exception:
            pass


def main():
    """
    Orchestrate CSV chunked read and batch-wise insert into SQL Server.
    """
    total_inserted = 0
    logger.info("Starting CSV -> SQL ingestion. CSV: %s", CSV_PATH)

    conn: Optional[pyodbc.Connection] = None
    try:
        conn = connect_db()
        # Pre-warm table columns check (will be called per chunk too)
        _get_table_columns(conn, TABLE_NAME, TABLE_SCHEMA)

        chunk_iter = load_csv_chunks(CSV_PATH, CHUNK_SIZE)
        for idx, chunk in enumerate(chunk_iter, start=1):
            logger.info("Processing chunk %d (rows=%d)", idx, len(chunk))
            # Basic validation: strip purely-empty rows
            chunk = chunk.dropna(how="all")
            try:
                inserted = insert_chunk(conn, chunk, TABLE_NAME, TABLE_SCHEMA)
                total_inserted += inserted
            except Exception:
                logger.exception("Unhandled error inserting chunk %d", idx)
        logger.info("Ingestion complete. Total rows inserted: %d", total_inserted)
    except Exception as exc:
        logger.exception("Ingestion aborted due to error: %s", exc)
    finally:
        if conn is not None:
            try:
                conn.close()
            except Exception:
                pass


if __name__ == "__main__":
    main()