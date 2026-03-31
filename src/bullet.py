from __future__ import annotations

from dataclasses import dataclass

import pygame

from config import BULLET_SIZE, BULLET_SPEED, COLORS
from utils import Vec2

from .tank import Tank


@dataclass
class Bullet:
    rect: pygame.Rect
    vel: Vec2
    owner: str  # "player" | "enemy"
    damage: int = 1

    def update(self, dt_s: float) -> None:
        self.rect.x += int(self.vel.x * dt_s)
        self.rect.y += int(self.vel.y * dt_s)

    def draw(self, surf: pygame.Surface) -> None:
        color = COLORS.bullet_player if self.owner == "player" else COLORS.bullet_enemy
        pygame.draw.rect(surf, color, self.rect, border_radius=2)


def bullet_from_tank(tank: Tank, owner: str) -> Bullet:
    tip = tank.barrel_tip()
    dir_v = tank.direction.v
    rect = pygame.Rect(0, 0, *BULLET_SIZE)
    rect.center = (int(tip.x), int(tip.y))
    return Bullet(rect=rect, vel=dir_v * BULLET_SPEED, owner=owner, damage=1)

