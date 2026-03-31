from __future__ import annotations

import pygame

from config import COLORS
from utils import GameState


def draw_hud(
    surf: pygame.Surface,
    font: pygame.font.Font,
    small: pygame.font.Font,
    state: GameState,
    score: int,
    player_hp: int,
    enemies_left: int,
) -> None:
    lines = [
        f"Score: {score}",
        f"HP: {player_hp}",
        f"Enemies: {enemies_left}",
    ]
    x, y = 14, 10
    for line in lines:
        img = font.render(line, True, COLORS.text)
        surf.blit(img, (x, y))
        y += img.get_height() + 4

    help_line = "Move: WASD/Arrows   Fire: Space   Pause: P   Restart: R"
    img2 = small.render(help_line, True, COLORS.subtext)
    surf.blit(img2, (14, surf.get_height() - img2.get_height() - 12))

    if state in (GameState.PAUSED, GameState.WIN, GameState.LOSE):
        overlay = pygame.Surface(surf.get_size(), flags=pygame.SRCALPHA)
        overlay.fill((0, 0, 0, 150))
        surf.blit(overlay, (0, 0))

        title = {
            GameState.PAUSED: "PAUSED",
            GameState.WIN: "YOU WIN",
            GameState.LOSE: "GAME OVER",
        }[state]
        t_img = pygame.font.Font(None, 84).render(title, True, COLORS.text)
        surf.blit(t_img, t_img.get_rect(center=(surf.get_width() // 2, surf.get_height() // 2 - 30)))

        sub = "Press P to continue" if state == GameState.PAUSED else "Press R to restart"
        s_img = pygame.font.Font(None, 40).render(sub, True, COLORS.subtext)
        surf.blit(s_img, s_img.get_rect(center=(surf.get_width() // 2, surf.get_height() // 2 + 25)))

