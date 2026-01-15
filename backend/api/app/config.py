"""
Application configuration for database connectivity.

This module defines a production-ready `Settings` class using Pydantic's
`BaseSettings`. It centralizes SQL Server connection configuration and
provides helpers to build ODBC and SQLAlchemy connection strings that use
Windows Authentication (Integrated / Trusted Connection).

Usage notes:
- Prefer setting values via environment variables in production. Example
  environment variables: `DB_SERVER`, `DB_DATABASE`, `DB_DRIVER`.
- A local `.env` file is supported for development but should NOT be used
  for secrets in production.
- The default `DRIVER` targets modern SQL Server ODBC drivers. Adjust to
  the driver installed on your host (e.g. "ODBC Driver 17 for SQL Server",
  "ODBC Driver 18 for SQL Server").

Only configuration is provided here (no FastAPI-specific code).
"""
from __future__ import annotations

from typing import Optional
from urllib.parse import quote_plus

try:
    from pydantic import Field
    from pydantic_settings import BaseSettings, SettingsConfigDict
    _PD_V2 = True
except Exception:
    from pydantic import BaseSettings, Field
    _PD_V2 = False


class Settings(BaseSettings):
    """Application settings for SQL Server connectivity.

    Attributes:
        SERVER: Hostname or IP of the SQL Server instance. Example: "localhost\\SQLEXPRESS" or "db.example.com".
        DATABASE: Name of the target database.
        DRIVER: ODBC driver name installed on the machine.
    """

    SERVER: str = Field(...)
    DATABASE: str = Field(...)
    DRIVER: str = Field("ODBC Driver 18 for SQL Server")

    # Optional flags
    TRUSTED_CONNECTION: bool = Field(True)
    MARS_CONNECTION: bool = Field(True)

    if _PD_V2:
        model_config = SettingsConfigDict(
            env_file=".env",
            env_file_encoding="utf-8",
            case_sensitive=False,
            env_prefix="DB_",
        )
    else:
        class Config:  # type: ignore
            env_file = ".env"
            env_file_encoding = "utf-8"
            case_sensitive = False
            env_prefix = "DB_"

    # Normalize `DRIVER` at use-time.

    def odbc_connection_string(self) -> str:
        """Return a pyodbc-style ODBC connection string using Windows Authentication.

        Example:
            DRIVER={ODBC Driver 18 for SQL Server};SERVER=...;DATABASE=...;Trusted_Connection=yes;MARS_Connection=yes
        """

        driver = self.DRIVER.strip() if isinstance(self.DRIVER, str) else self.DRIVER
        parts = [f"DRIVER={{{driver}}}", f"SERVER={self.SERVER}", f"DATABASE={self.DATABASE}"]
        if self.TRUSTED_CONNECTION:
            parts.append("Trusted_Connection=yes")
        if self.MARS_CONNECTION:
            parts.append("MARS_Connection=yes")
        return ";".join(parts)

    def sqlalchemy_database_url(self) -> str:
        """Return a SQLAlchemy URL using the `odbc_connect` parameter.

        Uses the full ODBC connection string and encodes it for use with
        `mssql+pyodbc:///?odbc_connect=<encoded>` which is robust and
        recommended for complex ODBC parameters (including spaces in driver names).
        """

        odbc_str = self.odbc_connection_string()
        encoded = quote_plus(odbc_str)
        return f"mssql+pyodbc:///?odbc_connect={encoded}"

    def sqlalchemy_simple_url(self) -> str:
        """Return a simpler SQLAlchemy URL form that may work in many environments.

        Note: this form passes `driver` as a query parameter and relies on
        the driver name being URL-safe; using `odbc_connect` is more reliable.
        Example result: `mssql+pyodbc://@server/database?driver=ODBC+Driver+18+for+SQL+Server&trusted_connection=yes`
        """

        driver_quoted = quote_plus(self.DRIVER.strip() if isinstance(self.DRIVER, str) else str(self.DRIVER))
        trusted = "yes" if self.TRUSTED_CONNECTION else "no"
        return f"mssql+pyodbc://@{self.SERVER}/{self.DATABASE}?driver={driver_quoted}&trusted_connection={trusted}"


# Module-level settings instance. Import `settings` or create a `Settings()`
# instance as needed.
settings: Optional[Settings]

try:  # pragma: no cover - environment-dependent
    settings = Settings()
except Exception:
    # If instantiation fails (missing env vars, etc.), leave `settings` as None
    # so callers can handle startup errors explicitly.
    settings = None
