import logging
import sys
import time

from pluto.engine.c8engine import C8Engine
from pluto.ui import UI

logging.basicConfig(level=logging.DEBUG)
logger = logging.getLogger(__name__)


def get_rom_data(rom_path: str) -> bytes:
    with open(rom_path, "rb") as rom:
        content = rom.read()
    return content


def run(engine: C8Engine):
    clock_speed = 60
    cycle_time = 1.0 / clock_speed

    while True:
        start_time = time.time()

        engine.cpu_cycle()
        engine.print_display()

        elapsed = time.time() - start_time
        sleep_time = cycle_time - elapsed
        if sleep_time > 0:
            time.sleep(sleep_time)


if __name__ == "__main__":
    args = sys.argv
    if len(args) != 2:
        logger.error("Usage: pluto [rom path]")
        exit(64)
    rom_data = get_rom_data(args[1])
    engine = C8Engine.load_rom(rom_data)
    ui = UI(engine)
    ui.start()
