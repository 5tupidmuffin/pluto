import logging
from pathlib import Path
import subprocess
import sys
if sys.platform == "win32":
    import winsound


logger = logging.getLogger(__name__)
bleep_file = Path(__file__).resolve().parent / "assets" / "blip.wav"


def play_beep():
    # NOTE: terrible way to play audio, since everytime a process spawns and exits after playing audio
    # but should be fine for something like chip8, still can be improved later
    match sys.platform:
        case "win32":
            winsound.PlaySound(bleep_file, winsound.SND_FILENAME | winsound.SND_ASYNC) # type: ignore
        case "darwin":
            subprocess.Popen(["afplay", bleep_file], stdout=subprocess.DEVNULL)
        case _ if sys.platform.startswith("linux"):
            subprocess.Popen(["aplay", bleep_file], stdout=subprocess.DEVNULL)
        case unknown_platform:
            logger.error(f"failed to recognize platform to play beep sound, platform found = {unknown_platform}")
