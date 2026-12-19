import argparse
import csv
from pathlib import Path

OP_LOAD_CONST = 57
OP_READ_MEM = 61
OP_WRITE_MEM = 75
OP_BINARY_GE = 36

SIZE_FOUR_BYTES = 4
SIZE_THREE_BYTES = 3
BYTE_ORDER = "little"

SHIFT_B = 7
SHIFT_C_LOAD = 21
SHIFT_C_READ = 12
SHIFT_C_WRITE = 16
SHIFT_D_WRITE = 21
SHIFT_C_GE = 12
SHIFT_D_GE = 17

MASK_7_BITS = 0x7F
MASK_14_BITS = 0x3FFF
MASK_5_BITS = 0x1F
MASK_16_BITS = 0xFFFF
MASK_9_BITS = 0x1FF

MEMORY_SIZE = 1024
REGISTERS_COUNT = 32
DEFAULT_VAL = 0
RANGE_SEP = ":"
RANGE_PARTS_COUNT = 2
STEP_ONE = 1

def decode_load_const(word: int) -> dict[str, int]:
    return {
        "A": OP_LOAD_CONST,
        "B": (word >> SHIFT_B) & MASK_14_BITS,
        "C": (word >> SHIFT_C_LOAD) & MASK_5_BITS,
    }

def decode_read_mem(word: int) -> dict[str, int]:
    return {
        "A": OP_READ_MEM,
        "B": (word >> SHIFT_B) & MASK_5_BITS,
        "C": (word >> SHIFT_C_READ) & MASK_16_BITS,
    }

def decode_write_mem(word: int) -> dict[str, int]:
    return {
        "A": OP_WRITE_MEM,
        "B": (word >> SHIFT_B) & MASK_9_BITS,
        "C": (word >> SHIFT_C_WRITE) & MASK_5_BITS,
        "D": (word >> SHIFT_D_WRITE) & MASK_5_BITS,
    }

def decode_binary_ge(word: int) -> dict[str, int]:
    return {
        "A": OP_BINARY_GE,
        "B": (word >> SHIFT_B) & MASK_5_BITS,
        "C": (word >> SHIFT_C_GE) & MASK_5_BITS,
        "D": (word >> SHIFT_D_GE) & MASK_5_BITS,
    }

DECODE_INFO = {
    OP_LOAD_CONST: (SIZE_FOUR_BYTES, decode_load_const),
    OP_READ_MEM: (SIZE_FOUR_BYTES, decode_read_mem),
    OP_WRITE_MEM: (SIZE_FOUR_BYTES, decode_write_mem),
    OP_BINARY_GE: (SIZE_THREE_BYTES, decode_binary_ge),
}

def decode_program(code_mem: bytes) -> list[dict[str, int]]:
    instructions: list[dict[str, int]] = []
    offset = 0
    total = len(code_mem)
    while offset < total:
        opcode = code_mem[offset] & MASK_7_BITS
        info = DECODE_INFO.get(opcode)
        if info is None:
            raise ValueError(f"Неизвестный код операции: {opcode}")
        size, decoder = info
        chunk = code_mem[offset : offset + size]
        word = int.from_bytes(chunk, byteorder=BYTE_ORDER)
        instructions.append(decoder(word))
        offset += size
    return instructions

def exec_load_const(
    instr: dict[str, int], regs: list[int], mem: list[int]
) -> None:
    regs[instr["C"]] = instr["B"]

def exec_read_mem(
    instr: dict[str, int], regs: list[int], mem: list[int]
) -> None:
    regs[instr["B"]] = mem[instr["C"]]

def exec_write_mem(
    instr: dict[str, int], regs: list[int], mem: list[int]
) -> None:
    target_addr = regs[instr["C"]] + instr["B"]
    mem[target_addr] = regs[instr["D"]]

def exec_binary_ge(
    instr: dict[str, int], regs: list[int], mem: list[int]
) -> None:
    res = int(regs[instr["B"]] >= regs[instr["D"]])
    mem[regs[instr["C"]]] = res

EXEC_HANDLERS = {
    OP_LOAD_CONST: exec_load_const,
    OP_READ_MEM: exec_read_mem,
    OP_WRITE_MEM: exec_write_mem,
    OP_BINARY_GE: exec_binary_ge,
}

def run_vm(instructions: list[dict[str, int]]) -> list[int]:
    data_mem = [DEFAULT_VAL] * MEMORY_SIZE
    registers = [DEFAULT_VAL] * REGISTERS_COUNT
    for instr in instructions:
        handler = EXEC_HANDLERS[instr["A"]]
        handler(instr, registers, data_mem)
    return data_mem

def parse_range(range_str: str) -> tuple[int, int]:
    parts = range_str.split(RANGE_SEP)
    if len(parts) != RANGE_PARTS_COUNT:
        raise ValueError(f"Некорректный диапазон: {range_str}")
    return int(parts[0]), int(parts[1])

def save_dump_csv(
    dump_path: Path, data_mem: list[int], start: int, end: int
) -> None:
    with dump_path.open(mode="w", encoding="utf-8", newline="") as file:
        writer = csv.writer(file)
        writer.writerow(["address", "value"])
        for addr in range(start, end + STEP_ONE):
            writer.writerow([addr, data_mem[addr]])

def parse_cli_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(
        description="Интерпретатор УВМ (Вариант 19)"
    )
    parser.add_argument(
        "-i",
        "--input",
        type=Path,
        required=True,
        help="Путь к бинарному файлу с программой",
    )
    parser.add_argument(
        "-o",
        "--output",
        type=Path,
        required=True,
        help="Путь к CSV-файлу дампа памяти",
    )
    parser.add_argument(
        "-r",
        "--range",
        type=str,
        required=True,
        help="Диапазон адресов памяти (например, 0:15)",
    )
    return parser.parse_args()

def main() -> None:
    args = parse_cli_args()
    code_memory = args.input.read_bytes()
    instructions = decode_program(code_memory)
    data_memory = run_vm(instructions)
    start_addr, end_addr = parse_range(args.range)
    save_dump_csv(args.output, data_memory, start_addr, end_addr)

if __name__ == "__main__":
    main()
