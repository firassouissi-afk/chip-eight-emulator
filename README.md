# CHIP-8 Emulator

A CHIP-8 virtual machine core with a pygame display and keyboard input.

## Features

- 4 KB memory, registers, stack, timers, keys, and 64x32 display
- Common CHIP-8 instruction set
- Pygame keyboard and display frontend
- Included original public-domain diagnostic ROM: [test_rom.ch8](assets/test_rom.ch8)

## Tech stack

Python 3.10+ and pygame-ce.

## Installation

```console
python -m pip install -r requirements.txt
```

## Usage

```console
python main.py assets/test_rom.ch8
```

Map the CHIP-8 keypad to `1-4`, `Q-R`, `A-F`, and `Z-V` as shown in the window title. The included ROM sets two registers, adds them, then loops.

## How it works

The emulator fetches two-byte opcodes from memory, decodes their fields, and updates VM state. Timers tick at 60 Hz; drawing uses XOR semantics on the monochrome framebuffer.

The included ROM is original and dedicated to the public domain; see [assets/README.md](assets/README.md).

## Project structure

```text
main.py
assets/
  test_rom.ch8
tests/
```

## Running the tests

```console
python -m pytest
```

## Possible improvements

- Add configurable CHIP-8 quirks and Super-CHIP mode
- Add audio for the sound timer

## License (MIT)

See [LICENSE](LICENSE).
