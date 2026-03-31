from __future__ import annotations

from dataclasses import dataclass

import pygame

from config import COLORS


@dataclass
class Wall:
    rect: pygame.Rect

    def draw(self, surf: pygame.Surface) -> None:
        pygame.draw.rect(surf, COLORS.wall, self.rect, border_radius=4)


def build_level(arena: pygame.Rect) -> list[Wall]:
    walls: list[Wall] = []
    cell = 40
    margin = 60

    def add_block(cx: int, cy: int, w: int, h: int) -> None:
        r = pygame.Rect(arena.left + margin + cx * cell, arena.top + margin + cy * cell, w * cell, h * cell)
        walls.append(Wall(r))

    add_block(6, 3, 2, 1)
    add_block(9, 3, 2, 1)
    add_block(6, 6, 2, 1)
    add_block(9, 6, 2, 1)
    add_block(8, 4, 1, 2)

    add_block(2, 2, 1, 2)
    add_block(2, 6, 1, 2)
    add_block(14, 2, 1, 2)
    add_block(14, 6, 1, 2)

    walls = [w for w in walls if arena.contains(w.rect)]
    return walls

