"""Tests for assembler module Stage 1."""

from src.assembler import parse_csv_to_ir, get_opcode


def test_get_opcode() -> None:
    """Test correct opcode mapping."""
    assert get_opcode("load_const") == 65
    assert get_opcode("read_mem") == 232
    assert get_opcode("write_mem") == 244
    assert get_opcode("ashr") == 47


def test_parse_csv_to_ir() -> None:
    """Test parsing spec tests CSV into intermediate representation."""
    ir_list = parse_csv_to_ir("examples/spec_tests.csv")
    assert len(ir_list) == 4
    assert ir_list[0]["mnemonic"] == "load_const"
    assert ir_list[0]["opcode"] == 65
    assert ir_list[0]["args"] == [3, 394]

    assert ir_list[1]["mnemonic"] == "read_mem"
    assert ir_list[1]["opcode"] == 232
    assert ir_list[1]["args"] == [6, 4, 70]
