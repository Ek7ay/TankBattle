from __future__ import annotations

import math
import random

import pygame

from config import (
    ARENA_INFLATE,
    ENEMY_COUNT,
    ENEMY_FIRE_COOLDOWN_S,
    ENEMY_HP,
    ENEMY_SPEED,
    FPS,
    PLAYER_FIRE_COOLDOWN_S,
    PLAYER_HP,
    PLAYER_SPEED,
    SCORE_PER_KILL,
    TANK_SIZE,
    WINDOW_SIZE,
    COLORS,
)
from utils import Dir, GameState, Vec2, move_with_walls, rect_collides_any

from .bullet import Bullet, bullet_from_tank
from .map import Wall, build_level
from .tank import Tank
from .ui import draw_hud


class Game:
    def __init__(self) -> None:
        self.screen: pygame.Surface | None = None
        self.clock: pygame.time.Clock | None = None
        self.font: pygame.font.Font | None = None
        self.small: pygame.font.Font | None = None

        self.arena: pygame.Rect | None = None
        self.walls: list[Wall] = []

        self.player: Tank | None = None
        self.enemies: list[Tank] = []
        self.bullets: list[Bullet] = []
        self.score: int = 0
        self.state: GameState = GameState.PLAYING

        self.enemy_turn_timer: dict[int, float] = {}
        self.rng = random.Random()

    # ---------- init / reset ----------
    def init_pygame(self) -> None:
        pygame.init()
        pygame.display.set_caption("Tank Battle (Python)")
        self.screen = pygame.display.set_mode(WINDOW_SIZE)
        self.clock = pygame.time.Clock()
        self.font = pygame.font.Font(None, 36)
        self.small = pygame.font.Font(None, 26)

        self.arena = self.screen.get_rect().inflate(*ARENA_INFLATE)
        self.walls = build_level(self.arena)

    def new_game(self) -> None:
        assert self.arena is not None
        self.player = self.spawn_player(self.arena, self.walls)
        self.enemies = self.spawn_enemies(self.arena, self.walls, count=ENEMY_COUNT)
        self.bullets = []
        self.score = 0
        self.state = GameState.PLAYING
        self.enemy_turn_timer.clear()

    # ---------- spawns ----------
    def spawn_player(self, arena: pygame.Rect, walls: list[Wall]) -> Tank:
        rect = pygame.Rect(0, 0, *TANK_SIZE)
        rect.center = (arena.left + 90, arena.centery)
        while rect_collides_any(rect, walls):
            rect.x += 10
        return Tank(
            rect=rect,
            color=COLORS.player,
            direction=Dir.RIGHT,
            speed=PLAYER_SPEED,
            hp=PLAYER_HP,
            fire_cooldown_s=PLAYER_FIRE_COOLDOWN_S,
        )

    def spawn_enemies(self, arena: pygame.Rect, walls: list[Wall], count: int) -> list[Tank]:
        enemies: list[Tank] = []
        spawn_points = [
            (arena.right - 90, arena.top + 90),
            (arena.right - 90, arena.bottom - 90),
            (arena.centerx + 140, arena.centery),
            (arena.centerx + 220, arena.centery - 140),
            (arena.centerx + 220, arena.centery + 140),
        ]
        random.shuffle(spawn_points)

        for i in range(count):
            x, y = spawn_points[i % len(spawn_points)]
            rect = pygame.Rect(0, 0, *TANK_SIZE)
            rect.center = (x, y)

            angle = 0.0
            radius = 0.0
            tries = 0
            while rect_collides_any(rect, walls) and tries < 60:
                angle += 0.7
                radius += 2.5
                rect.centerx = int(x + math.cos(angle) * radius)
                rect.centery = int(y + math.sin(angle) * radius)
                tries += 1

            enemies.append(
                Tank(
                    rect=rect,
                    color=COLORS.enemy,
                    direction=random.choice(list(Dir)),
                    speed=ENEMY_SPEED,
                    hp=ENEMY_HP,
                    fire_cooldown_s=ENEMY_FIRE_COOLDOWN_S,
                )
            )

        return enemies

    # ---------- input ----------
    def handle_event(self, event: pygame.event.Event) -> bool:
        if event.type == pygame.QUIT:
            return False

        if event.type == pygame.KEYDOWN:
            assert self.player is not None
            if event.key == pygame.K_p:
                if self.state == GameState.PLAYING:
                    self.state = GameState.PAUSED
                elif self.state == GameState.PAUSED:
                    self.state = GameState.PLAYING
            elif event.key == pygame.K_r:
                # Restart is allowed from any state for smoother UX.
                self.new_game()
            elif event.key == pygame.K_SPACE:
                if self.state == GameState.PLAYING and self.player.alive() and self.player.can_fire():
                    self.bullets.append(bullet_from_tank(self.player, owner="player"))
                    self.player.set_fire_cooldown()

        return True

    # ---------- update ----------
    def update(self, dt_s: float) -> None:
        if self.state != GameState.PLAYING:
            return

        assert self.arena is not None
        assert self.player is not None

        keys = pygame.key.get_pressed()
        self.update_player(dt_s, keys)
        self.update_enemies(dt_s)
        self.update_bullets(dt_s)
        self.resolve_end_state()

    def update_player(self, dt_s: float, keys: pygame.key.ScancodeWrapper) -> None:
        assert self.arena is not None
        assert self.player is not None

        move_dir = Vec2(0, 0)
        if keys[pygame.K_w] or keys[pygame.K_UP]:
            move_dir.y -= 1
            self.player.direction = Dir.UP
        elif keys[pygame.K_s] or keys[pygame.K_DOWN]:
            move_dir.y += 1
            self.player.direction = Dir.DOWN
        if keys[pygame.K_a] or keys[pygame.K_LEFT]:
            move_dir.x -= 1
            self.player.direction = Dir.LEFT
        elif keys[pygame.K_d] or keys[pygame.K_RIGHT]:
            move_dir.x += 1
            self.player.direction = Dir.RIGHT

        if move_dir.length_squared() > 0:
            move_dir = move_dir.normalize()

        move_with_walls(self.player.rect, move_dir * self.player.speed * dt_s, self.walls, self.arena)
        self.player.tick_cooldowns(dt_s)

    def update_enemies(self, dt_s: float) -> None:
        assert self.arena is not None

        for e in self.enemies:
            e.tick_cooldowns(dt_s)
            if not e.alive():
                continue

            key_id = id(e)
            t = self.enemy_turn_timer.get(key_id, 0.0) - dt_s
            if t <= 0:
                self.enemy_turn_timer[key_id] = self.rng.uniform(0.6, 1.4)
                e.direction = self.rng.choice(list(Dir))
            else:
                self.enemy_turn_timer[key_id] = t

            delta = e.direction.v * (e.speed * dt_s)
            before = e.rect.copy()
            move_with_walls(e.rect, delta, self.walls, self.arena)
            if e.rect.topleft == before.topleft:
                e.direction = self.rng.choice(list(Dir))
                self.enemy_turn_timer[key_id] = self.rng.uniform(0.2, 0.6)

            if e.can_fire():
                if self.rng.random() < dt_s * 0.9:
                    self.bullets.append(bullet_from_tank(e, owner="enemy"))
                    e.set_fire_cooldown()

    def update_bullets(self, dt_s: float) -> None:
        assert self.arena is not None
        assert self.player is not None

        for b in self.bullets:
            b.update(dt_s)

        self.bullets = [b for b in self.bullets if self.arena.colliderect(b.rect)]

        alive_bullets: list[Bullet] = []
        for b in self.bullets:
            if any(b.rect.colliderect(w.rect) for w in self.walls):
                continue
            alive_bullets.append(b)
        self.bullets = alive_bullets

        for b in list(self.bullets):
            if b.owner == "player":
                hit_enemy = next((e for e in self.enemies if e.alive() and b.rect.colliderect(e.rect)), None)
                if hit_enemy is not None:
                    hit_enemy.hp -= b.damage
                    if hit_enemy.hp <= 0:
                        self.score += SCORE_PER_KILL
                    self.bullets.remove(b)
            else:
                if self.player.alive() and b.rect.colliderect(self.player.rect):
                    self.player.hp -= b.damage
                    self.bullets.remove(b)

    def resolve_end_state(self) -> None:
        assert self.player is not None
        enemies_left = sum(1 for e in self.enemies if e.alive())
        if not self.player.alive():
            self.state = GameState.LOSE
        elif enemies_left == 0:
            self.state = GameState.WIN

    # ---------- draw ----------
    def draw(self) -> None:
        assert self.screen is not None
        assert self.arena is not None
        assert self.font is not None
        assert self.small is not None
        assert self.player is not None

        self.screen.fill(COLORS.bg)
        pygame.draw.rect(self.screen, COLORS.arena_border, self.arena, width=2, border_radius=10)

        for w in self.walls:
            w.draw(self.screen)

        for e in self.enemies:
            if e.alive():
                e.draw(self.screen)

        if self.player.alive():
            self.player.draw(self.screen)

        for b in self.bullets:
            b.draw(self.screen)

        enemies_left = sum(1 for e in self.enemies if e.alive())
        draw_hud(
            self.screen,
            self.font,
            self.small,
            self.state,
            self.score,
            max(0, self.player.hp),
            enemies_left,
        )

        pygame.display.flip()

    # ---------- loop ----------
    def run(self) -> None:
        self.init_pygame()
        self.new_game()
        assert self.clock is not None

        running = True
        try:
            while running:
                dt_s = self.clock.tick(FPS) / 1000.0
                for event in pygame.event.get():
                    if not self.handle_event(event):
                        running = False
                        break

                self.update(dt_s)
                self.draw()
        finally:
            pygame.quit()

