"""Interpreter module for UVM variant 22."""

import sys
import xml.etree.ElementTree as etree
from typing import List, Tuple

OP_LOAD_CONST = 65
OP_READ_MEM = 232
OP_WRITE_MEM = 244
OP_ASHR = 47

SIZE_LOAD_CONST = 4
SIZE_READ_MEM = 3
SIZE_WRITE_MEM = 4
SIZE_ASHR = 3

SHIFT_B = 8
SHIFT_C = 11
SHIFT_D = 14

MASK_OP = 0xFF
MASK_REG = 0x7
MASK_CONST = 0xFFFF
MASK_OFFSET = 0xFF
MASK_MEM = 0x3FFF

NUM_REGS = 8
MEM_SIZE = 1024

ZERO_VALUE = 0
HALT_OPCODE = 0
MIN_CLI_ARGS = 3
WORD_BYTES = 4
DUMP_PADDING = 100


def init_uvm() -> Tuple[List[int], bytearray]:
    """Initialize registers and memory for UVM."""
    regs = [ZERO_VALUE] * NUM_REGS
    memory = bytearray(MEM_SIZE)
    return regs, memory


def decode_instruction(
    memory: bytearray, pc: int
) -> Tuple[int, int, List[int]]:
    """Decode instruction at pc into (opcode, length, fields)."""
    opcode = memory[pc]
    if opcode == OP_LOAD_CONST:
        val = int.from_bytes(
            memory[pc : pc + SIZE_LOAD_CONST], byteorder="little"
        )
        reg_b = (val >> SHIFT_B) & MASK_REG
        const_c = (val >> SHIFT_C) & MASK_CONST
        return opcode, SIZE_LOAD_CONST, [reg_b, const_c]
    if opcode == OP_READ_MEM:
        val = int.from_bytes(
            memory[pc : pc + SIZE_READ_MEM], byteorder="little"
        )
        reg_b = (val >> SHIFT_B) & MASK_REG
        reg_c = (val >> SHIFT_C) & MASK_REG
        offset_d = (val >> SHIFT_D) & MASK_OFFSET
        return opcode, SIZE_READ_MEM, [reg_b, reg_c, offset_d]
    if opcode == OP_WRITE_MEM:
        val = int.from_bytes(
            memory[pc : pc + SIZE_WRITE_MEM], byteorder="little"
        )
        reg_b = (val >> SHIFT_B) & MASK_REG
        mem_c = (val >> SHIFT_C) & MASK_MEM
        return opcode, SIZE_WRITE_MEM, [reg_b, mem_c]
    if opcode == OP_ASHR:
        val = int.from_bytes(
            memory[pc : pc + SIZE_ASHR], byteorder="little"
        )
        reg_b = (val >> SHIFT_B) & MASK_REG
        reg_c = (val >> SHIFT_C) & MASK_REG
        offset_d = (val >> SHIFT_D) & MASK_OFFSET
        return opcode, SIZE_ASHR, [reg_b, reg_c, offset_d]
    raise ValueError(f"Unknown opcode {opcode} at pc {pc}")


def execute_load_const(regs: List[int], fields: List[int]) -> None:
    """Execute load_const instruction."""
    reg_b = fields[0]
    const_c = fields[1]
    regs[reg_b] = const_c


def execute_read_mem(
    regs: List[int], memory: bytearray, fields: List[int]
) -> None:
    """Execute read_mem instruction."""
    reg_b = fields[0]
    reg_c = fields[1]
    offset_d = fields[2]
    addr = regs[reg_c] + offset_d
    regs[reg_b] = int.from_bytes(
        memory[addr : addr + WORD_BYTES], byteorder="little", signed=True
    )


def execute_write_mem(
    regs: List[int], memory: bytearray, fields: List[int]
) -> None:
    """Execute write_mem instruction."""
    reg_b = fields[0]
    mem_c = fields[1]
    val = regs[reg_b]
    memory[mem_c : mem_c + WORD_BYTES] = val.to_bytes(
        WORD_BYTES, byteorder="little", signed=True
    )


def execute_ashr(
    regs: List[int], memory: bytearray, fields: List[int]
) -> None:
    """Execute ashr instruction (arithmetic shift right)."""
    reg_b = fields[0]
    reg_c = fields[1]
    offset_d = fields[2]
    addr = regs[reg_b] + offset_d
    shift_val = int.from_bytes(
        memory[addr : addr + WORD_BYTES], byteorder="little", signed=True
    )
    operand = regs[reg_c]
    if shift_val < ZERO_VALUE:
        shift_val = ZERO_VALUE
    regs[reg_c] = operand >> shift_val


def execute_step(
    regs: List[int], memory: bytearray, pc: int
) -> Tuple[int, bool]:
    """Execute single UVM instruction at pc."""
    if pc >= len(memory) or memory[pc] == HALT_OPCODE:
        return pc, False
    opcode, inst_len, fields = decode_instruction(memory, pc)
    if opcode == OP_LOAD_CONST:
        execute_load_const(regs, fields)
    elif opcode == OP_READ_MEM:
        execute_read_mem(regs, memory, fields)
    elif opcode == OP_WRITE_MEM:
        execute_write_mem(regs, memory, fields)
    elif opcode == OP_ASHR:
        execute_ashr(regs, memory, fields)
    else:
        raise ValueError(f"Unhandled opcode {opcode} during execution")
    return pc + inst_len, True


def run_interpreter(memory: bytearray) -> List[int]:
    """Run full interpreter loop until program end."""
    regs, _ = init_uvm()
    pc = ZERO_VALUE
    running = True
    while running:
        pc, running = execute_step(regs, memory, pc)
    return regs


def save_memory_xml(
    memory: bytearray, output_path: str, start_addr: int, end_addr: int
) -> None:
    """Save memory range dump into XML format."""
    root = etree.Element("memory_dump")
    for addr in range(start_addr, min(end_addr, len(memory))):
        cell_elem = etree.SubElement(root, "cell")
        cell_elem.set("address", str(addr))
        cell_elem.text = f"0x{memory[addr]:02X}"
    tree = etree.ElementTree(root)
    tree.write(output_path, encoding="utf-8", xml_declaration=True)


def main() -> None:
    """Main CLI entrypoint for interpreter."""
    if len(sys.argv) < MIN_CLI_ARGS:
        print("Usage: python interpreter.py <program.bin> <memory.xml>")
        sys.exit(1)
    bin_path = sys.argv[1]
    xml_path = sys.argv[2]
    with open(bin_path, mode="rb") as file_obj:
        binary_code = file_obj.read()
    _, memory = init_uvm()
    memory[: len(binary_code)] = binary_code
    run_interpreter(memory)
    save_memory_xml(
        memory, xml_path, ZERO_VALUE, len(binary_code) + DUMP_PADDING
    )
    print(f"Executed program from {bin_path}, memory dumped to {xml_path}")


if __name__ == "__main__":
    main()