import os


class Settings:
    # Central Postgres in production, e.g.:
    # postgresql://bluser:blpass@db-host:5432/blchecker
    # Falls back to a local SQLite file for quick local testing.
    DATABASE_URL: str = os.getenv("DATABASE_URL", "sqlite:///./blchecker.db")

    # Server-side only. Never send this to the desktop client.
    ANTHROPIC_API_KEY: str = os.getenv("ANTHROPIC_API_KEY", "")

    # Verify the current model string against docs.claude.com before
    # deploying — model names are updated periodically.
    ANTHROPIC_MODEL: str = os.getenv("ANTHROPIC_MODEL", "claude-sonnet-5")

    JWT_SECRET: str = os.getenv("JWT_SECRET", "change-me-in-production")
    JWT_ALGORITHM: str = "HS256"
    JWT_EXPIRE_MINUTES: int = int(os.getenv("JWT_EXPIRE_MINUTES", "480"))

    # Comma-separated list of origins allowed to call this API
    # (your desktop client's dev/prod origins).
    CORS_ORIGINS: list[str] = os.getenv("CORS_ORIGINS", "*").split(",")


settings = Settings()
