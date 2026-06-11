from typing import TYPE_CHECKING, Callable


if TYPE_CHECKING:
    from pluto.engine.c8engine import C8Engine


def get_opcode_handler(opcode: int) -> Callable[[int, 'C8Engine'], None] | None:
    if opcode == 0x00E0:
        return OP_00E0

    OP_CODE_TO_HANDLER_MAP = {
        0x1: OP_1NNN,
        0x6: OP_6XNN,
        0x7: OP_7XNN,
        0xA: OP_ANNN,
        0xD: OP_DXYN,
    }

    first_nibble = (opcode & 0xF000) >> 12
    handler = OP_CODE_TO_HANDLER_MAP.get(first_nibble)
    return handler


def OP_00E0(_: int, engine: 'C8Engine'):
    engine.display = [0] * (engine.D_HEIGHT * engine.D_WIDTH)


def OP_1NNN(opcode: int, engine: 'C8Engine'):
    address = opcode & 0xF000
    engine.pc = address


def OP_6XNN(opcode: int, engine: 'C8Engine'):
    x = (opcode & 0x0F00) >> 8
    nn = opcode & 0x00FF
    engine.registers[x] = nn


def OP_7XNN(opcode: int, engine: 'C8Engine'):
    x = (opcode & 0x0F00) >> 8
    nn = (opcode & 0x00FF)
    engine.registers[x] += nn


def OP_ANNN(opcode: int, engine: 'C8Engine'):
    nnn = (opcode & 0x0FFF)
    engine.idx_register = nnn


def OP_DXYN(opcode: int, engine: 'C8Engine'):
    sprite_height = opcode & 0x000F
    pos_x = engine.registers[(opcode & 0x0F00) >> 8] % engine.D_WIDTH
    pos_y = engine.registers[(opcode & 0x00F0) >> 4] % engine.D_HEIGHT
    engine.registers[engine.FLAG_REG_IDX] = 0

    for i in range(sprite_height):
        sprite_byte = engine.memory[engine.idx_register + i]
        for bit in range(8):
            if sprite_byte & (0x80 >> bit) != 0:
                x = pos_x + bit
                y = pos_y + i

                if engine.display[(y * engine.D_HEIGHT) + x]:
                    engine.registers[engine.FLAG_REG_IDX] = 1

                engine.display[(y * engine.D_HEIGHT) + x] ^= 1
