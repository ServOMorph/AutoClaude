"""Cibles d'autoclick : une par assistant de code surveillé."""

from dataclasses import dataclass
from pathlib import Path

from src.config.constants import (
    ASSET_BLOCKED_PNG, ASSET_RECOMMENDED_PNG, ASSET_SUBMIT_ACTIVE_PNG, ASSET_SUBMIT_INACTIVE_PNG,
    ASSET_YES_ALLOW_PNG, ASSET_YES_OPENCODE_PNG, ASSET_YES_PNG, COLOR_CLAUDE, COLOR_OPENCODE,
)


@dataclass(frozen=True)
class QuestionAssets:
    """Gabarits pour répondre « recommandé » à une question à choix."""

    recommended: Path
    submit_inactive: Path
    submit_active: Path


@dataclass(frozen=True)
class Target:
    """Description d'une cible : image à détecter et identité visuelle."""

    key: str
    label: str
    short: str
    image_path: Path
    color: str
    question: QuestionAssets | None = None
    blocked_path: Path | None = None
    extra_paths: tuple[Path, ...] = ()


CLAUDE = Target(
    "claude", "Claude Code", "CL", ASSET_YES_PNG, COLOR_CLAUDE,
    QuestionAssets(ASSET_RECOMMENDED_PNG, ASSET_SUBMIT_INACTIVE_PNG, ASSET_SUBMIT_ACTIVE_PNG),
    ASSET_BLOCKED_PNG,
    (ASSET_YES_ALLOW_PNG,),
)
OPENCODE = Target("opencode", "OpenCode", "OC", ASSET_YES_OPENCODE_PNG, COLOR_OPENCODE)

TARGETS: dict[str, Target] = {t.key: t for t in (CLAUDE, OPENCODE)}
