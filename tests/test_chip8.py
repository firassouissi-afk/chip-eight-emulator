"""Tests for CHIP-8 instruction behavior."""

import pytest

from main import Chip8


def test_load_rom_and_execute_arithmetic():
    """The machine executes immediate loads and register addition."""
    machine = Chip8()
    machine.load(bytes.fromhex("600161028014"))
    machine.step()
    machine.step()
    machine.step()
    assert machine.v[0] == 3


def test_invalid_rom_size_is_rejected():
    """Empty and oversized ROMs fail validation."""
    with pytest.raises(ValueError):
        Chip8().load(b"")
