"""Assembler module for UVM variant 22."""

import csv
import sys
from typing import Any, Dict, List

OP_LOAD_CONST = 65
OP_READ_MEM = 232
OP_WRITE_MEM = 244
OP_ASHR = 47

MNEM_LOAD_CONST = "load_const"
MNEM_READ_MEM = "read_mem"
MNEM_WRITE_MEM = "write_mem"
MNEM_ASHR = "ashr"

SIZE_LOAD_CONST = 4
SIZE_READ_MEM = 3
SIZE_WRITE_MEM = 4
SIZE_ASHR = 3

SHIFT_REG_B = 8
SHIFT_REG_C = 11
SHIFT_OFFSET_D = 14

MIN_CLI_ARGS = 3


def get_opcode(mnemonic: str) -> int:
    """Return opcode integer for given mnemonic string."""
    if mnemonic == MNEM_LOAD_CONST:
        return OP_LOAD_CONST
    if mnemonic == MNEM_READ_MEM:
        return OP_READ_MEM
    if mnemonic == MNEM_WRITE_MEM:
        return OP_WRITE_MEM
    if mnemonic == MNEM_ASHR:
        return OP_ASHR
    raise ValueError(f"Unknown mnemonic: {mnemonic}")


def parse_instruction_row(row: List[str]) -> Dict[str, Any]:
    """Parse a single CSV row into intermediate representation dict."""
    if not row or not row[0]:
        return {}
    mnemonic = row[0].strip()
    opcode = get_opcode(mnemonic)
    args = [int(x.strip()) for x in row[1:] if x.strip() != ""]
    return {
        "mnemonic": mnemonic,
        "opcode": opcode,
        "args": args,
    }


def parse_csv_to_ir(file_path: str) -> List[Dict[str, Any]]:
    """Parse CSV assembly file into list of intermediate instructions."""
    instructions = []
    with open(file_path, mode="r", encoding="utf-8") as file_obj:
        reader = csv.reader(file_obj)
        for row in reader:
            parsed = parse_instruction_row(row)
            if parsed:
                instructions.append(parsed)
    return instructions


def encode_load_const(args: List[int]) -> bytes:
    """Encode load_const instruction into 4 bytes little-endian."""
    opcode = OP_LOAD_CONST
    reg_b = args[0]
    const_c = args[1]
    value = opcode | (reg_b << SHIFT_REG_B) | (const_c << SHIFT_REG_C)
    return value.to_bytes(SIZE_LOAD_CONST, byteorder="little", signed=False)


def encode_read_mem(args: List[int]) -> bytes:
    """Encode read_mem instruction into 3 bytes little-endian."""
    opcode = OP_READ_MEM
    reg_b = args[0]
    reg_c = args[1]
    offset_d = args[2]
    value = (
        opcode
        | (reg_b << SHIFT_REG_B)
        | (reg_c << SHIFT_REG_C)
        | (offset_d << SHIFT_OFFSET_D)
    )
    return value.to_bytes(SIZE_READ_MEM, byteorder="little", signed=False)


def encode_write_mem(args: List[int]) -> bytes:
    """Encode write_mem instruction into 4 bytes little-endian."""
    opcode = OP_WRITE_MEM
    reg_b = args[0]
    mem_c = args[1]
    value = opcode | (reg_b << SHIFT_REG_B) | (mem_c << SHIFT_REG_C)
    return value.to_bytes(SIZE_WRITE_MEM, byteorder="little", signed=False)


def encode_ashr(args: List[int]) -> bytes:
    """Encode ashr instruction into 3 bytes little-endian."""
    opcode = OP_ASHR
    reg_b = args[0]
    reg_c = args[1]
    offset_d = args[2]
    value = (
        opcode
        | (reg_b << SHIFT_REG_B)
        | (reg_c << SHIFT_REG_C)
        | (offset_d << SHIFT_OFFSET_D)
    )
    return value.to_bytes(SIZE_ASHR, byteorder="little", signed=False)


def encode_instruction(inst: Dict[str, Any]) -> bytes:
    """Encode a single intermediate instruction dict into binary bytes."""
    mnemonic = inst["mnemonic"]
    args = inst["args"]
    if mnemonic == MNEM_LOAD_CONST:
        return encode_load_const(args)
    if mnemonic == MNEM_READ_MEM:
        return encode_read_mem(args)
    if mnemonic == MNEM_WRITE_MEM:
        return encode_write_mem(args)
    if mnemonic == MNEM_ASHR:
        return encode_ashr(args)
    raise ValueError(f"Unsupported mnemonic for encoding: {mnemonic}")


def assemble_program(ir_list: List[Dict[str, Any]]) -> bytes:
    """Assemble list of IR instructions into full binary program."""
    binary_data = bytearray()
    for inst in ir_list:
        binary_data.extend(encode_instruction(inst))
    return bytes(binary_data)


def main() -> None:
    """Main CLI entrypoint for assembler."""
    if len(sys.argv) < MIN_CLI_ARGS:
        print("Usage: python assembler.py <input.csv> <output.bin> [--test]")
        sys.exit(1)
    input_path = sys.argv[1]
    output_path = sys.argv[2]
    is_test_mode = "--test" in sys.argv
    ir_data = parse_csv_to_ir(input_path)
    binary_code = assemble_program(ir_data)
    with open(output_path, mode="wb") as file_obj:
        file_obj.write(binary_code)
    print(f"Assembled {len(ir_data)} instructions into {output_path}")
    if is_test_mode:
        for inst in ir_data:
            encoded = encode_instruction(inst)
            hex_str = ", ".join([f"0x{b:02X}" for b in encoded])
            print(f"{inst['mnemonic']}: {hex_str}")


if __name__ == "__main__":
    main()