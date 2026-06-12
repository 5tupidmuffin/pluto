import logging

from pluto.engine.font import FONT_SET
from pluto.engine.opcodes import get_opcode_handler


logger = logging.getLogger(__name__)


class C8Engine:
    D_WIDTH = 64
    D_HEIGHT = 32

    FLAG_REG_IDX = 0xF

    __ROM_START_ADDR = 0x200

    def __init__(self):
        self.registers = [0] * 16
        self.idx_register = 0
        self.memory = bytearray(4096)
        self.pc = C8Engine.__ROM_START_ADDR  # program counter
        self.stack = []
        self.sp = 0  # stack pointer
        self.delay_timer = 0
        self.sound_timer = 0
        self.display = [0] * (C8Engine.D_WIDTH * C8Engine.D_HEIGHT)
        self.key_inputs = [0] * 16

    @staticmethod
    def load_rom(rom_data: bytes):
        engine = C8Engine()
        engine.memory[0:len(FONT_SET)] = FONT_SET
        engine.memory[C8Engine.__ROM_START_ADDR:C8Engine.__ROM_START_ADDR + len(rom_data)] = rom_data
        return engine

    def print_display(self):
        logger.debug(f"display = {len(self.display)}")
        basic_display = "\n"

        for i in range(C8Engine.D_HEIGHT):
            basic_display += "|"

            for j in range(C8Engine.D_WIDTH):
                index = (i * C8Engine.D_WIDTH) + j
                basic_display += "#" if self.display[index] else " "

            basic_display += "|\n"

        logger.debug(basic_display)

    def process_keyboard_input(self, key: str):
        pass

    def fetch_opcode(self) -> int:
        logger.debug(f"pc = {self.pc}")
        first_bit = self.memory[self.pc]
        second_bit = self.memory[self.pc + 1]
        self.pc += 2
        return (first_bit << 8) | second_bit

    def cpu_cycle(self):
        opcode = self.fetch_opcode()
        logger.debug(f"processing opcode = {hex(opcode)}")
        opcode_handler = get_opcode_handler(opcode)
        if opcode_handler is None:
            raise ValueError(f"no handler found for opcode = {hex(opcode)}")
        logger.debug(f"opcode handler = {opcode_handler}")
        opcode_handler(opcode, self)

    def timer_cycle(self):
        if self.delay_timer > 0:
            self.delay_timer -= 1
        if self.sound_timer > 0:
            self.sound_timer -= 1
