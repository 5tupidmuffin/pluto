import random
from typing import TYPE_CHECKING, Callable


if TYPE_CHECKING:
    from pluto.engine.c8engine import C8Engine


def eighth_handler(opcode: int, engine: 'C8Engine'):
    last_nibble = opcode & 0x000F
    OPCODE_TO_HANDLER_MAP = {
        0x0: OP_8XY0,
        0x1: OP_8XY1,
        0x2: OP_8XY2,
        0x3: OP_8XY3,
        0x4: OP_8XY4,
        0x5: OP_8XY5,
        0x6: OP_8XY6,
        0x7: OP_8XY7,
        0xE: OP_8XYE,
    }
    handler = OPCODE_TO_HANDLER_MAP.get(last_nibble)
    if not handler:
        raise ValueError(f"handler not found for opcode = {hex(opcode)}")
    return handler(opcode, engine)


def fourteenth_handler(opcode: int, engine: 'C8Engine'):
    last_2_nibbles = opcode & 0x00FF
    match last_2_nibbles:
        case 0x9E:
            return OP_EX9E(opcode, engine)
        case 0xA1:
            return OP_EXA1(opcode, engine)
        case _:
            raise ValueError(f"handler not found for opcode = {hex(opcode)}")


def fifteenth_handler(opcode: int, engine: 'C8Engine'):
    last_2_nibbles = opcode & 0x00FF
    match last_2_nibbles:
        case 0x07:
            return OP_FX07(opcode, engine)
        case 0x15:
            return OP_FX15(opcode, engine)
        case 0x18:
            return OP_FX18(opcode, engine)
        case 0x1E:
            return OP_FX1E(opcode, engine)
        case 0x0A:
            return OP_FX0A(opcode, engine)
        case 0x29:
            return OP_FX29(opcode, engine)
        case 0x33:
            return OP_FX33(opcode, engine)
        case 0x55:
            return OP_FX55(opcode, engine)
        case 0x65:
            return OP_FX65(opcode, engine)


def get_opcode_handler(opcode: int) -> Callable[[int, 'C8Engine'], None] | None:
    if opcode == 0x00E0:
        return OP_00E0
    elif opcode == 0x00EE:
        return OP_00EE

    OP_CODE_TO_HANDLER_MAP = {
        0x1: OP_1NNN,
        0x2: OP_2NNN,
        0x3: OP_3XNN,
        0x4: OP_4XNN,
        0x5: OP_5XY0,
        0x6: OP_6XNN,
        0x7: OP_7XNN,
        0x8: eighth_handler,
        0x9: OP_9XY0,
        0xA: OP_ANNN,
        0xC: OP_CXNN,
        0xD: OP_DXYN,
        0xE: fourteenth_handler,
        0xF: fifteenth_handler,
    }

    first_nibble = (opcode & 0xF000) >> 12
    handler = OP_CODE_TO_HANDLER_MAP.get(first_nibble)
    return handler


def OP_00E0(_: int, engine: 'C8Engine'):
    engine.display = [0] * (engine.D_HEIGHT * engine.D_WIDTH)


def OP_00EE(_: int, engine: 'C8Engine'):
    val = engine.stack.pop()
    engine.pc = val


def OP_1NNN(opcode: int, engine: 'C8Engine'):
    address = opcode & 0x0FFF
    engine.pc = address


def OP_2NNN(opcode: int, engine: 'C8Engine'):
    engine.stack.append(engine.pc)
    engine.pc = opcode & 0x0FFF


def OP_3XNN(opcode: int, engine: 'C8Engine'):
    x = (opcode & 0x0F00) >> 8
    nn = opcode & 0x00FF
    if engine.registers[x] == nn:
        engine.pc += 2


def OP_4XNN(opcode: int, engine: 'C8Engine'):
    x = (opcode & 0x0F00) >> 8
    nn = opcode & 0x00FF
    if engine.registers[x] != nn:
        engine.pc += 2


def OP_5XY0(opcode: int, engine: 'C8Engine'):
    x = (opcode & 0x0F00) >> 8
    y = (opcode & 0x00F0) >> 4
    if engine.registers[x] == engine.registers[y]:
        engine.pc += 2


def OP_6XNN(opcode: int, engine: 'C8Engine'):
    x = (opcode & 0x0F00) >> 8
    nn = opcode & 0x00FF
    engine.registers[x] = nn


def OP_7XNN(opcode: int, engine: 'C8Engine'):
    x = (opcode & 0x0F00) >> 8
    nn = (opcode & 0x00FF)
    val = (engine.registers[x] + nn) % 256
    engine.registers[x] = val


def OP_9XY0(opcode: int, engine: 'C8Engine'):
    x = (opcode & 0x0F00) >> 8
    y = (opcode & 0x00F0) >> 4
    if engine.registers[x] != engine.registers[y]:
        engine.pc += 2


def OP_8XY0(opcode: int, engine: 'C8Engine'):
    x = (opcode & 0x0F00) >> 8
    y = (opcode & 0x00F0) >> 4
    engine.registers[x] = engine.registers[y]


def OP_8XY1(opcode: int, engine: 'C8Engine'):
    x = (opcode & 0x0F00) >> 8
    y = (opcode & 0x00F0) >> 4
    engine.registers[x] |= engine.registers[y]


def OP_8XY2(opcode: int, engine: 'C8Engine'):
    x = (opcode & 0x0F00) >> 8
    y = (opcode & 0x00F0) >> 4
    engine.registers[x] &= engine.registers[y]


def OP_8XY3(opcode: int, engine: 'C8Engine'):
    x = (opcode & 0x0F00) >> 8
    y = (opcode & 0x00F0) >> 4
    engine.registers[x] ^= engine.registers[y]


def OP_8XY4(opcode: int, engine: 'C8Engine'):
    x = (opcode & 0x0F00) >> 8
    y = (opcode & 0x00F0) >> 4
    val = engine.registers[x] + engine.registers[y]
    engine.registers[x] = val % 256
    engine.registers[engine.FLAG_REG_IDX] = 1 if val > 255 else 0


def OP_8XY5(opcode: int, engine: 'C8Engine'):
    x = (opcode & 0x0F00) >> 8
    y = (opcode & 0x00F0) >> 4
    val = engine.registers[x] - engine.registers[y]
    engine.registers[x] = val % 256
    engine.registers[engine.FLAG_REG_IDX] = 0 if val < 0 else 1


def OP_8XY6(opcode: int, engine: 'C8Engine'):
    x = (opcode & 0x0F00) >> 8
    y = (opcode & 0x00F0) >> 4
    engine.registers[x] = engine.registers[y]
    right_most_bit = engine.registers[x] & 0x01
    engine.registers[x] >>= 1
    engine.registers[engine.FLAG_REG_IDX] = right_most_bit


def OP_8XYE(opcode: int, engine: 'C8Engine'):
    x = (opcode & 0x0F00) >> 8
    y = (opcode & 0x00F0) >> 4
    engine.registers[x] = engine.registers[y]
    left_most_bit = engine.registers[x] & 0x80
    engine.registers[x] = (engine.registers[x] << 1) % 256
    engine.registers[engine.FLAG_REG_IDX] = 1 if (left_most_bit & 0x80) else 0


def OP_8XY7(opcode: int, engine: 'C8Engine'):
    x = (opcode & 0x0F00) >> 8
    y = (opcode & 0x00F0) >> 4
    val = engine.registers[y] - engine.registers[x]
    engine.registers[x] = val % 256
    engine.registers[engine.FLAG_REG_IDX] = 0 if val < 0 else 1


def OP_ANNN(opcode: int, engine: 'C8Engine'):
    nnn = (opcode & 0x0FFF)
    engine.idx_register = nnn


def OP_CXNN(opcode: int, engine: 'C8Engine'):
    random_int = random.randint(0, 255)
    nn = (opcode & 0x00FF)
    x = (opcode & 0x0F00) >> 8
    engine.registers[x] = random_int & nn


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

                if x >= engine.D_WIDTH or y >= engine.D_HEIGHT:
                    continue

                if engine.display[(y * engine.D_HEIGHT) + x]:
                    engine.registers[engine.FLAG_REG_IDX] = 1

                engine.display[(y * engine.D_WIDTH) + x] ^= 1


def OP_EX9E(opcode: int, engine: 'C8Engine'):
    x = (opcode & 0x0F00) >> 8
    if engine.key_inputs[engine.registers[x]] == 1:
        engine.pc += 2


def OP_EXA1(opcode: int, engine: 'C8Engine'):
    x = (opcode & 0x0F00) >> 8
    if engine.key_inputs[engine.registers[x]] != 1:
        engine.pc += 2


def OP_FX07(opcode: int, engine: 'C8Engine'):
    x = (opcode & 0x0F00) >> 8
    engine.registers[x] = engine.delay_timer


def OP_FX15(opcode: int, engine: 'C8Engine'):
    x = (opcode & 0x0F00) >> 8
    engine.delay_timer = engine.registers[x]


def OP_FX18(opcode: int, engine: 'C8Engine'):
    x = (opcode & 0x0F00) >> 8
    engine.sound_timer = engine.registers[x]


def OP_FX1E(opcode: int, engine: 'C8Engine'):
    x = (opcode & 0x0F00) >> 8
    engine.idx_register += engine.registers[x]


def OP_FX0A(opcode: int, engine: 'C8Engine'):
    # BUG: doenst pass the keypad test, results in "NOT RELEASED"
    if not any(engine.key_inputs):
        engine.pc -= 2
        return
    for idx, key in enumerate(engine.key_inputs):
        if key:
            x = (opcode & 0x0F00) >> 8
            engine.registers[x] = idx
            break


def OP_FX29(opcode: int, engine: 'C8Engine'):
    x = (opcode & 0x0F00) >> 8
    num = engine.registers[x]
    engine.idx_register = num * 5


def OP_FX55(opcode: int, engine: 'C8Engine'):
    x = ((opcode & 0x0F00) >> 8) + 1
    for i in range(x):
        engine.memory[engine.idx_register + i] = engine.registers[i]


def OP_FX65(opcode: int, engine: 'C8Engine'):
    x = ((opcode & 0x0F00) >> 8) + 1
    for i in range(x):
        engine.registers[i] = engine.memory[engine.idx_register + i]


def OP_FX33(opcode: int, engine: 'C8Engine'):
    x = (opcode & 0x0F00) >> 8
    num = engine.registers[x]
    engine.memory[engine.idx_register + 2] = num % 10
    num //= 10
    engine.memory[engine.idx_register + 1] = num % 10
    num //= 10
    engine.memory[engine.idx_register] = num % 10
