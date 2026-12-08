"""Cibles d'autoclick : une par assistant de code surveillé."""

from dataclasses import dataclass
from pathlib import Path

from src.config.constants import (
    ASSET_YES_OPENCODE_PNG, ASSET_YES_PNG, COLOR_CLAUDE, COLOR_OPENCODE,
)


@dataclass(frozen=True)
class Target:
    """Description d'une cible : image à détecter et identité visuelle."""

    key: str
    label: str
    short: str
    image_path: Path
    color: str


CLAUDE = Target("claude", "Claude Code", "CL", ASSET_YES_PNG, COLOR_CLAUDE)
OPENCODE = Target("opencode", "OpenCode", "OC", ASSET_YES_OPENCODE_PNG, COLOR_OPENCODE)

TARGETS: dict[str, Target] = {t.key: t for t in (CLAUDE, OPENCODE)}
