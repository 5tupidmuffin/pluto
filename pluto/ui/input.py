import logging
import tkinter as tk

from pluto.config import KEY_MAPPING

"""
1	2	3	C
4	5	6	D
7	8	9	E
A	0	B	F
      |
    maps to
      |
1	2	3	4
Q	W	E	R
A	S	D	F
Z	X	C	V

"""

logger = logging.getLogger(__name__)


def __update_keypad_map(key_event: tk.Event, keypad_map: list[int]):
    # TODO: holding a key generates rapid press and release events
    # so constantly flipping value at that index
    # need to handle that more elegantly
    is_pressed = key_event.type == tk.EventType.KeyPress
    if (keypad_idx := KEY_MAPPING.get(key_event.keysym.upper(), None)) is not None:
        logger.debug(f"valid keyevent = '{key_event.keysym.upper()}' translates to '{keypad_idx:X}' is_pressed = {is_pressed}")
        keypad_map[keypad_idx] = 1 if is_pressed else 0


def process_inputs(tk_root: tk.Tk, keypad_map: list[int]):
    tk_root.bind("<KeyPress>", lambda key_event: __update_keypad_map(key_event, keypad_map))
    tk_root.bind("<KeyRelease>", lambda key_event: __update_keypad_map(key_event, keypad_map))
