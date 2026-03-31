from __future__ import annotations

from dataclasses import dataclass

import pygame

from config import COLORS
from utils import Dir, Vec2


@dataclass
class Tank:
    rect: pygame.Rect
    color: pygame.Color
    direction: Dir
    speed: float
    hp: int
    fire_cooldown_s: float
    _fire_timer_s: float = 0.0

    def alive(self) -> bool:
        return self.hp > 0

    def can_fire(self) -> bool:
        return self._fire_timer_s <= 0.0

    def tick_cooldowns(self, dt_s: float) -> None:
        self._fire_timer_s = max(0.0, self._fire_timer_s - dt_s)

    def set_fire_cooldown(self) -> None:
        self._fire_timer_s = self.fire_cooldown_s

    def barrel_tip(self) -> Vec2:
        center = Vec2(self.rect.centerx, self.rect.centery)
        dir_v = self.direction.v
        half = Vec2(self.rect.width / 2, self.rect.height / 2)
        offset = Vec2(dir_v.x * half.x, dir_v.y * half.y)
        return center + offset

    def draw(self, surf: pygame.Surface) -> None:
        pygame.draw.rect(surf, self.color, self.rect, border_radius=6)

        start = Vec2(self.rect.center)
        end = start + self.direction.v * (max(self.rect.width, self.rect.height) * 0.6)
        pygame.draw.line(surf, COLORS.turret, start, end, width=4)

        pygame.draw.rect(surf, COLORS.outline, self.rect, width=2, border_radius=6)

