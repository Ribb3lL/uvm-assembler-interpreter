"""Tests for interpreter module Stage 3, Stage 4 & Stage 5."""

import xml.etree.ElementTree as etree
from src.assembler import assemble_program, parse_csv_to_ir
from src.interpreter import init_uvm, run_interpreter, save_memory_xml

HEX_BASE = 16
EXPECTED_COPY_VAL = 123
EXPECTED_ASHR_VAL = 8
EXPECTED_VEC_BYTE_0 = 0
EXPECTED_VEC_BYTE_1 = 2


def test_interpreter_copy_array(tmp_path) -> None:
    """Test running copy_array program and verifying memory dump."""
    ir_list = parse_csv_to_ir("examples/copy_array.csv")
    binary_code = assemble_program(ir_list)

    _, memory = init_uvm()
    memory[: len(binary_code)] = binary_code
    run_interpreter(memory)

    xml_file = tmp_path / "memory_dump.xml"
    save_memory_xml(memory, str(xml_file), 200, 210)

    tree = etree.parse(xml_file)
    root = tree.getroot()
    cells = {int(c.get("address")): c.text for c in root.findall("cell")}

    assert int(cells[200], HEX_BASE) == EXPECTED_COPY_VAL
    assert int(cells[204], HEX_BASE) == EXPECTED_COPY_VAL


def test_interpreter_ashr(tmp_path) -> None:
    """Test running ashr program and verifying arithmetic shift right."""
    ir_list = parse_csv_to_ir("examples/test_ashr.csv")
    binary_code = assemble_program(ir_list)

    _, memory = init_uvm()
    memory[: len(binary_code)] = binary_code
    run_interpreter(memory)

    xml_file = tmp_path / "memory_ashr.xml"
    save_memory_xml(memory, str(xml_file), 108, 112)

    tree = etree.parse(xml_file)
    root = tree.getroot()
    cells = {int(c.get("address")): c.text for c in root.findall("cell")}

    assert int(cells[108], HEX_BASE) == EXPECTED_ASHR_VAL


def test_interpreter_vector_ashr(tmp_path) -> None:
    """Test running vector_ashr program."""
    ir_list = parse_csv_to_ir("examples/vector_ashr.csv")
    binary_code = assemble_program(ir_list)

    _, memory = init_uvm()
    memory[: len(binary_code)] = binary_code
    run_interpreter(memory)

    xml_file = tmp_path / "memory_vector.xml"
    save_memory_xml(memory, str(xml_file), 400, 432)

    tree = etree.parse(xml_file)
    root = tree.getroot()
    cells = {int(c.get("address")): c.text for c in root.findall("cell")}

    assert int(cells[400], HEX_BASE) == EXPECTED_VEC_BYTE_0
    assert int(cells[401], HEX_BASE) == EXPECTED_VEC_BYTE_1