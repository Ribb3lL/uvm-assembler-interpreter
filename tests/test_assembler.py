"""Tests for assembler module Stage 1 & Stage 2."""

from src.assembler import (
    OP_ASHR,
    OP_LOAD_CONST,
    OP_READ_MEM,
    OP_WRITE_MEM,
    encode_instruction,
    get_opcode,
    parse_csv_to_ir,
)

SPEC_INSTRUCTIONS_COUNT = 4


def test_get_opcode() -> None:
    """Test correct opcode mapping."""
    assert get_opcode("load_const") == OP_LOAD_CONST
    assert get_opcode("read_mem") == OP_READ_MEM
    assert get_opcode("write_mem") == OP_WRITE_MEM
    assert get_opcode("ashr") == OP_ASHR


def test_parse_csv_to_ir() -> None:
    """Test parsing spec tests CSV into intermediate representation."""
    ir_list = parse_csv_to_ir("examples/spec_tests.csv")
    assert len(ir_list) == SPEC_INSTRUCTIONS_COUNT
    assert ir_list[0]["mnemonic"] == "load_const"
    assert ir_list[0]["opcode"] == OP_LOAD_CONST
    assert ir_list[0]["args"] == [3, 394]

    assert ir_list[1]["mnemonic"] == "read_mem"
    assert ir_list[1]["opcode"] == OP_READ_MEM
    assert ir_list[1]["args"] == [6, 4, 70]


def test_encode_instructions_spec() -> None:
    """Test exact binary encoding for spec test instructions."""
    ir_list = parse_csv_to_ir("examples/spec_tests.csv")

    encoded_0 = encode_instruction(ir_list[0])
    assert encoded_0 == b"\x41\x53\x0C\x00"

    encoded_1 = encode_instruction(ir_list[1])
    assert encoded_1 == b"\xE8\xA6\x11"

    encoded_2 = encode_instruction(ir_list[2])
    assert encoded_2 == b"\xF4\x60\x1E\x00"

    encoded_3 = encode_instruction(ir_list[3])
    assert encoded_3 == b"\x2F\xA2\x0C"