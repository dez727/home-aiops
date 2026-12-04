"""Typed settings, loaded from environment variables and .env.

Lesson 1 concept: every knob lives here, validated at startup. Nothing reads
os.environ directly anywhere else, so the same code runs on the home server
and in Azure with only the environment changing.
"""

from functools import lru_cache

from pydantic import Field
from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    model_config = SettingsConfigDict(env_prefix="AIOPS_", env_file=".env", extra="ignore")

    # Model and cost controls
    model: str = "haiku"
    max_budget_usd: float = Field(0.05, gt=0, le=1.0)
    max_turns: int = Field(6, ge=1, le=30)

    # Deterministic thresholds
    disk_paths: list[str] = ["/"]
    disk_warn_pct: float = Field(80, ge=0, le=100)
    disk_crit_pct: float = Field(90, ge=0, le=100)
    mem_warn_pct: float = Field(90, ge=0, le=100)


@lru_cache
def get_settings() -> Settings:
    return Settings()
