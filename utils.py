from __future__ import annotations

from enum import Enum
from typing import Iterable

import pygame


Vec2 = pygame.math.Vector2


class Dir(Enum):
    UP = (0, -1)
    DOWN = (0, 1)
    LEFT = (-1, 0)
    RIGHT = (1, 0)

    @property
    def v(self) -> Vec2:
        x, y = self.value
        return Vec2(x, y)


class GameState(Enum):
    PLAYING = "playing"
    PAUSED = "paused"
    WIN = "win"
    LOSE = "lose"


def clamp_rect_to_arena(r: pygame.Rect, arena: pygame.Rect) -> None:
    if r.left < arena.left:
        r.left = arena.left
    if r.right > arena.right:
        r.right = arena.right
    if r.top < arena.top:
        r.top = arena.top
    if r.bottom > arena.bottom:
        r.bottom = arena.bottom


def move_with_walls(
    rect: pygame.Rect,
    delta: Vec2,
    walls: Iterable["WallLike"],
    arena: pygame.Rect,
) -> None:
    rect.x += int(delta.x)
    clamp_rect_to_arena(rect, arena)
    for w in walls:
        if rect.colliderect(w.rect):
            if delta.x > 0:
                rect.right = w.rect.left
            elif delta.x < 0:
                rect.left = w.rect.right

    rect.y += int(delta.y)
    clamp_rect_to_arena(rect, arena)
    for w in walls:
        if rect.colliderect(w.rect):
            if delta.y > 0:
                rect.bottom = w.rect.top
            elif delta.y < 0:
                rect.top = w.rect.bottom


def rect_collides_any(rect: pygame.Rect, walls: Iterable["WallLike"]) -> bool:
    return any(rect.colliderect(w.rect) for w in walls)


class WallLike:
    rect: pygame.Rect

