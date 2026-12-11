"""A small CHIP-8 virtual machine and pygame frontend."""

from __future__ import annotations

import argparse
import random
from pathlib import Path

FONT = bytes.fromhex(
    "F0909090F02060202070F010F080F0F010F010F090F0"
    "9090F0101010F080F0F080F090F0F01020404040F0"
    "9090F090F0F090F010204040"
)


class Chip8:
    """CHIP-8 CPU, memory, timers, keys, and framebuffer."""

    def __init__(self, rng: random.Random | None = None) -> None:
        self.memory = bytearray(4096)
        self.memory[0x50 : 0x50 + len(FONT)] = FONT
        self.v = [0] * 16
        self.i = 0
        self.pc = 0x200
        self.stack: list[int] = []
        self.delay = self.sound = 0
        self.keys = [False] * 16
        self.display = [[0] * 64 for _ in range(32)]
        self.rng = rng or random.Random()

    def load(self, rom: bytes) -> None:
        """Load a ROM into memory at 0x200."""
        if not rom or len(rom) > 4096 - 0x200:
            raise ValueError("ROM must contain 1..3584 bytes.")
        self.memory[0x200 : 0x200 + len(rom)] = rom

    def step(self) -> None:
        """Fetch, decode, and execute one instruction."""
        opcode = self.memory[self.pc] << 8 | self.memory[self.pc + 1]
        self.pc = (self.pc + 2) & 0xFFF
        x, y = (opcode >> 8) & 15, (opcode >> 4) & 15
        n, kk, address = opcode & 15, opcode & 255, opcode & 0xFFF
        group = opcode >> 12
        if opcode == 0x00E0:
            self.display = [[0] * 64 for _ in range(32)]
        elif opcode == 0x00EE:
            self.pc = self.stack.pop()
        elif group == 1:
            self.pc = address
        elif group == 2:
            self.stack.append(self.pc)
            self.pc = address
        elif group == 3 and self.v[x] == kk or group == 4 and self.v[x] != kk:
            self.pc += 2
        elif group == 5 and n == 0 and self.v[x] == self.v[y]:
            self.pc += 2
        elif group == 6:
            self.v[x] = kk
        elif group == 7:
            self.v[x] = (self.v[x] + kk) & 255
        elif group == 8:
            self._arithmetic(x, y, n)
        elif group == 9 and n == 0 and self.v[x] != self.v[y]:
            self.pc += 2
        elif group == 10:
            self.i = address
        elif group == 11:
            self.pc = (address + self.v[0]) & 0xFFF
        elif group == 12:
            self.v[x] = self.rng.randrange(256) & kk
        elif group == 13:
            self._draw(x, y, n)
        elif group == 14 and kk == 0x9E and self.keys[self.v[x] & 15]:
            self.pc += 2
        elif group == 14 and kk == 0xA1 and not self.keys[self.v[x] & 15]:
            self.pc += 2
        elif group == 15:
            self._misc(x, kk)

    def _arithmetic(self, x: int, y: int, operation: int) -> None:
        """Execute 8xy arithmetic and bitwise instructions."""
        a, b = self.v[x], self.v[y]
        self.v[15] = 0
        if operation == 0:
            self.v[x] = b
        elif operation == 1:
            self.v[x] = a | b
        elif operation == 2:
            self.v[x] = a & b
        elif operation == 3:
            self.v[x] = a ^ b
        elif operation == 4:
            self.v[15] = int(a + b > 255)
            self.v[x] = (a + b) & 255
        elif operation == 5:
            self.v[15] = int(a >= b)
            self.v[x] = (a - b) & 255
        elif operation == 6:
            self.v[15] = a & 1
            self.v[x] = a >> 1
        elif operation == 7:
            self.v[15] = int(b >= a)
            self.v[x] = (b - a) & 255
        elif operation == 14:
            self.v[15] = (a >> 7) & 1
            self.v[x] = (a << 1) & 255

    def _draw(self, x: int, y: int, height: int) -> None:
        """Draw an N-byte sprite at (Vx,Vy), setting VF on collision."""
        self.v[15] = 0
        for row in range(height):
            sprite = self.memory[self.i + row]
            for bit in range(8):
                px, py = (self.v[x] + bit) % 64, (self.v[y] + row) % 32
                if sprite & (0x80 >> bit):
                    if self.display[py][px]:
                        self.v[15] = 1
                    self.display[py][px] ^= 1

    def _misc(self, x: int, kk: int) -> None:
        """Execute common Fx instructions."""
        if kk == 0x07:
            self.v[x] = self.delay
        elif kk == 0x15:
            self.delay = self.v[x]
        elif kk == 0x18:
            self.sound = self.v[x]
        elif kk == 0x1E:
            self.i = (self.i + self.v[x]) & 0xFFF
        elif kk == 0x29:
            self.i = 0x50 + (self.v[x] & 15) * 5
        elif kk == 0x33:
            self.memory[self.i : self.i + 3] = bytes(
                (self.v[x] // 100, self.v[x] // 10 % 10, self.v[x] % 10)
            )
        elif kk == 0x55:
            self.memory[self.i : self.i + x + 1] = bytes(self.v[: x + 1])
        elif kk == 0x65:
            self.v[: x + 1] = self.memory[self.i : self.i + x + 1]


def main() -> None:
    """Run a ROM with a pygame display."""
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("rom", type=Path)
    args = parser.parse_args()
    import pygame

    machine = Chip8()
    machine.load(args.rom.read_bytes())
    pygame.init()
    screen = pygame.display.set_mode((640, 320))
    pygame.display.set_caption("CHIP-8 | keypad 1-4 Q-R A-F Z-V")
    clock = pygame.time.Clock()
    key_map = {
        pygame.K_1: 1, pygame.K_2: 2, pygame.K_3: 3, pygame.K_4: 12,
        pygame.K_q: 4, pygame.K_w: 5, pygame.K_e: 6, pygame.K_r: 13,
        pygame.K_a: 7, pygame.K_s: 8, pygame.K_d: 9, pygame.K_f: 14,
        pygame.K_z: 10, pygame.K_x: 0, pygame.K_c: 11, pygame.K_v: 15,
    }
    running = True
    while running:
        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                running = False
            if event.type in (pygame.KEYDOWN, pygame.KEYUP) and event.key in key_map:
                machine.keys[key_map[event.key]] = event.type == pygame.KEYDOWN
        for _ in range(10):
            machine.step()
        machine.delay = max(0, machine.delay - 1)
        machine.sound = max(0, machine.sound - 1)
        screen.fill((0, 0, 0))
        for row, values in enumerate(machine.display):
            for column, value in enumerate(values):
                if value:
                    pygame.draw.rect(screen, (80, 240, 150), (column * 10, row * 10, 10, 10))
        pygame.display.flip()
        clock.tick(60)
    pygame.quit()


if __name__ == "__main__":
    main()
