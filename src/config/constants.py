"""TODO: description du module."""

from pathlib import Path

VERSION = "2.7.0"
APP_NAME = "AutoClaude"

# Paths
ROOT_DIR = Path(__file__).parent.parent.parent
ASSETS_DIR = ROOT_DIR / "assets"
ASSET_YES_PNG = ASSETS_DIR / "yes.png"
ASSET_YES_ALLOW_PNG = ASSETS_DIR / "yes_allow.png"
ASSET_YES_OPENCODE_PNG = ASSETS_DIR / "yes_opencode.png"
ASSET_RECOMMENDED_PNG = ASSETS_DIR / "recommande.png"
ASSET_SUBMIT_INACTIVE_PNG = ASSETS_DIR / "submit_answers_inactive.png"
ASSET_SUBMIT_ACTIVE_PNG = ASSETS_DIR / "submit_answers.png"
ASSET_LOGO_PNG =ASSETS_DIR / "Icone AutoClaude.png"
ASSET_BLOCKED_PNG = ASSETS_DIR / "blocked_auto_mode.png"
ASSET_LOGO_ICO = ASSETS_DIR / "Icone AutoClaude.ico"

# URLs
URL_WEBSITE = "https://serenia-tech.fr"
URL_GITHUB = "https://github.com/ServOMorph/AutoClaude"

# UI — palette
COLOR_BG = "#0F1117"
COLOR_BG_SECONDARY = "#191C24"
COLOR_SURFACE_HOVER = "#242834"
COLOR_PRIMARY = "#A5C9CA"
COLOR_SUCCESS = "#48BB78"
COLOR_WARNING = "#E0A458"
COLOR_DANGER = "#E5484D"
COLOR_TEXT = "#ECEEF2"
COLOR_TEXT_MUTED = "#8A91A0"
COLOR_BORDER = "#2A2F3B"
COLOR_CLAUDE = "#DB7759"
COLOR_OPENCODE = "#6E8BF5"

# Window
WINDOW_WIDTH = 480
WINDOW_HEIGHT = 700

# Defaults
DEFAULT_INTERVAL = 0.5

# Tuning détection/clic (modifiable sans toucher au code source)
DEBUG_COMPTEUR = False
COOLDOWN_DURATION = 3.0
CONFIDENCE_THRESHOLD = 0.90
RECOMMENDED_THRESHOLD = 0.83
BLOCKED_THRESHOLD = 0.80
SUBMIT_THRESHOLD = 0.83
PRE_CLICK_DELAY = 1.0

# Overlay flottant
OVERLAY_WIDTH = 96
OVERLAY_HEIGHT = 28
OVERLAY_MARGIN = 20
OVERLAY_GAP = 6
OVERLAY_ALPHA = 0.9
OVERLAY_TRANSPARENT_KEY = "#010203"  # couleur rendue invisible (coins de la pastille)

# Model Badge overlay
MODEL_BADGE_WIDTH = 80
MODEL_BADGE_HEIGHT = 26
MODEL_BADGE_COLOR = "#5A189A"       # Violet foncé
MODEL_BADGE_TEXT_COLOR = "#ffffff"
MODEL_BADGE_ALPHA = 0.65
