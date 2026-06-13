import logging
import tkinter as tk

from pluto import config
from pluto.engine.c8engine import C8Engine
from pluto.ui.input import process_inputs
from pluto.ui.sound import play_beep


logger = logging.getLogger(__name__)


class UI:
    def __init__(self, engine: C8Engine):
        self._engine = engine
        self.__create_root_and_canvas()
        process_inputs(self._root, self._engine.key_inputs)

    def __create_root_and_canvas(self):
        root = tk.Tk()
        root.title("pluto")
        root.resizable(False, False)
        canvas = tk.Canvas(
            root,
            width = C8Engine.D_WIDTH * config.SCREEN_SCALE,
            height = C8Engine.D_HEIGHT * config.SCREEN_SCALE,
            borderwidth=0,
            highlightthickness=0,
            bg=config.BACKGROUND_COLOR,
        )
        canvas.pack()
        self._root = root

        def cpu_cb():
            self._engine.cpu_cycle()
            self._root.after(int(1000 / config.CPU_CYCLES_PER_SECOND), cpu_cb)
        self._root.after(int(1000 / config.CPU_CYCLES_PER_SECOND), cpu_cb)

        def timer_cb():
            if self._engine.sound_timer > 0:
                play_beep()
            self._engine.timer_cycle()
            self._root.after(int(1000 / config.TIMER_CYCLES_PER_SECOND), timer_cb)
        self._root.after(int(1000 / config.TIMER_CYCLES_PER_SECOND), timer_cb)

        self._canvas = canvas

    def draw(self):
        self._canvas.delete("all")
        for y in range(C8Engine.D_HEIGHT):
            for x in range(C8Engine.D_WIDTH):
                if self._engine.display[(y * C8Engine.D_WIDTH) + x] == 1:
                    self._canvas.create_rectangle(
                        x*config.SCREEN_SCALE, y*config.SCREEN_SCALE,
                        (x+1)*config.SCREEN_SCALE, (y+1)*config.SCREEN_SCALE,
                        fill=config.FOREGROUND_COLOR, outline=""
                    )
        self._root.update()
        self._root.after(int(config.FPS), self.draw)

    def start(self):
        try:
            self.draw()
            self._root.mainloop()
        except KeyboardInterrupt:
            logger.info("byebye....")
            self._root.destroy()
