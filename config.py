import os
import sys
from pathlib import Path


SCREEN_WIDTH = 280
SCREEN_HEIGHT = 512
WINDOW_TITLE = "Flappy Bird"
FPS = 60
MAX_DELTA_TIME = 1 / 30

FONT_SIZE = 18
SMALL_FONT_SIZE = 12

BIRD_X = 62
BIRD_START_Y = 0.43
BIRD_FRAME_SECONDS = 0.12
BIRD_HITBOX_INSET_X = 10
BIRD_HITBOX_INSET_Y = 8
GRAVITY = 1450.0
FLAP_VELOCITY = -430.0
MAX_FALL_SPEED = 650.0
MAX_BIRD_ANGLE = 25.0
MENU_BOB_SPEED = 2.8
MENU_BOB_AMOUNT = 9.0

PIPE_BASE_SPEED = 155.0
PIPE_SPEED_PER_POINT = 1.8
PIPE_MAX_SPEED = 285.0
PIPE_BASE_GAP = 172.0
PIPE_MIN_GAP = 122.0
GAP_REDUCTION_PER_POINT = 0.85
PIPE_GAP_STEP_RATIO = 0.38
PIPE_MAX_GAP_STEP = 55.0
PIPE_TOP_MARGIN = 45.0
PIPE_BOTTOM_MARGIN = 112.0
PIPE_SPAWN_OFFSET = 20.0
PIPE_SPAWN_SECONDS = 1.45
FIRST_PIPE_DELAY = 0.75

FLOOR_SPEED = 92.0
DAY_NIGHT_SCORE_STEP = 25
GAME_OVER_REVEAL_SECONDS = 0.55
SCORE_COUNTUP_SECONDS = 0.8
NOTICE_SECONDS = 4.0
AUDIO_CHANNELS = 8

MEDALS = (
    (10, "BRONZE", (183, 113, 62)),
    (20, "SILVER", (194, 205, 217)),
    (30, "GOLD", (247, 193, 65)),
    (40, "PLATINUM", (116, 218, 205)),
)

SAVE_FILE = "save.json"
LOG_FILE = "flappybird.log"
LOG_MAX_BYTES = 512 * 1024
LOG_BACKUP_COUNT = 2


def get_asset_dir():
    if getattr(sys, "frozen", False):
        bundle_dir = getattr(sys, "_MEIPASS", None)
        if bundle_dir:
            return Path(bundle_dir)
        return Path(sys.executable).resolve().parent
    return Path(__file__).resolve().parent


def get_data_dir():
    override = os.environ.get("FLAPPY_BIRD_DATA_DIR")
    if override:
        return Path(override).expanduser()
    if os.name == "nt":
        base = Path(os.environ.get("APPDATA", Path.home() / "AppData" / "Roaming"))
    else:
        base = Path(os.environ.get("XDG_DATA_HOME", Path.home() / ".local" / "share"))
    return base / "FlappyBird"


ASSET_DIR = get_asset_dir()
