from __future__ import annotations

from dataclasses import dataclass, field

import pygame


@dataclass(frozen=True)
class Colors:
    bg: pygame.Color = field(default_factory=lambda: pygame.Color(20, 22, 28))
    wall: pygame.Color = field(default_factory=lambda: pygame.Color(95, 100, 115))
    player: pygame.Color = field(default_factory=lambda: pygame.Color(70, 170, 255))
    enemy: pygame.Color = field(default_factory=lambda: pygame.Color(255, 110, 100))
    bullet_player: pygame.Color = field(default_factory=lambda: pygame.Color(210, 230, 255))
    bullet_enemy: pygame.Color = field(default_factory=lambda: pygame.Color(255, 220, 140))
    text: pygame.Color = field(default_factory=lambda: pygame.Color(235, 238, 245))
    subtext: pygame.Color = field(default_factory=lambda: pygame.Color(170, 175, 190))
    arena_border: pygame.Color = field(default_factory=lambda: pygame.Color(45, 48, 60))
    outline: pygame.Color = field(default_factory=lambda: pygame.Color(10, 10, 12))
    turret: pygame.Color = field(default_factory=lambda: pygame.Color(15, 16, 20))


COLORS = Colors()

WINDOW_SIZE = (1000, 720)
FPS = 60
ARENA_INFLATE = (-20, -20)

TANK_SIZE = (34, 34)
PLAYER_SPEED = 220.0
ENEMY_SPEED = 160.0
PLAYER_HP = 3
ENEMY_HP = 1

PLAYER_FIRE_COOLDOWN_S = 0.25
ENEMY_FIRE_COOLDOWN_S = 1.10

BULLET_SIZE = (8, 8)
BULLET_SPEED = 520.0

ENEMY_COUNT = 6
SCORE_PER_KILL = 100

