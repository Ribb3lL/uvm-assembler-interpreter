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


def main() -> None:
    """Main CLI entrypoint for assembler."""
    if len(sys.argv) < 3:
        print("Usage: python assembler.py <input.csv> <output.bin> [--test]")
        sys.exit(1)
    input_path = sys.argv[1]
    is_test_mode = "--test" in sys.argv
    ir_data = parse_csv_to_ir(input_path)
    if is_test_mode:
        for inst in ir_data:
            print(inst)


if __name__ == "__main__":
    main()
