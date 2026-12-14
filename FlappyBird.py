import json
import logging
import math
import os
import random
import sys
import tempfile
from logging.handlers import RotatingFileHandler
from pathlib import Path

import pygame

import config


LOGGER = logging.getLogger("flappy_bird")
WHITE = (255, 255, 255)
GOLD = (255, 213, 74)


def configure_logging(data_dir):
    data_dir.mkdir(parents=True, exist_ok=True)
    if any(getattr(handler, "baseFilename", None) == str(data_dir / config.LOG_FILE)
           for handler in LOGGER.handlers):
        return
    handler = RotatingFileHandler(
        data_dir / config.LOG_FILE,
        maxBytes=config.LOG_MAX_BYTES,
        backupCount=config.LOG_BACKUP_COUNT,
        encoding="utf-8",
    )
    handler.setFormatter(logging.Formatter(
        "%(asctime)s %(levelname)s %(name)s: %(message)s"
    ))
    LOGGER.setLevel(logging.INFO)
    LOGGER.addHandler(handler)


def load_asset(asset_root, relative_path):
    path = asset_root / relative_path
    if not path.is_file():
        raise FileNotFoundError(
            "Required game asset is missing: "
            f"{path}. Restore the assets folder or reinstall the game."
        )
    return path


class Bird:
    def __init__(self, frames, position):
        self.frames = frames
        self.frame_index = 0
        self.animation_timer = 0.0
        self.x, self.y = position
        self.velocity = 0.0
        self.angle = 0.0

    @property
    def image(self):
        return self.frames[self.frame_index]

    @property
    def rect(self):
        return self.image.get_rect(center=(round(self.x), round(self.y)))

    @property
    def hitbox(self):
        return self.rect.inflate(-config.BIRD_HITBOX_INSET_X, -config.BIRD_HITBOX_INSET_Y)

    def flap(self):
        self.velocity = config.FLAP_VELOCITY

    def update_animation(self, delta_time):
        self.animation_timer += delta_time
        while self.animation_timer >= config.BIRD_FRAME_SECONDS:
            self.animation_timer -= config.BIRD_FRAME_SECONDS
            self.frame_index = (self.frame_index + 1) % len(self.frames)

    def update(self, delta_time, floor_y, falling=False):
        self.update_animation(delta_time)
        self.velocity = min(
            self.velocity + config.GRAVITY * delta_time,
            config.MAX_FALL_SPEED,
        )
        self.y += self.velocity * delta_time
        if falling and self.y >= floor_y - self.rect.height / 2:
            self.y = floor_y - self.rect.height / 2
            self.velocity = 0.0
        self.angle = max(-config.MAX_BIRD_ANGLE, min(30.0, -self.velocity * 0.08))

    def draw(self, surface):
        rotated = pygame.transform.rotate(self.image, self.angle)
        surface.blit(rotated, rotated.get_rect(center=(round(self.x), round(self.y))))


class Pipe:
    def __init__(self, image, x, gap_center, gap_size):
        self.image = image
        self.x = float(x)
        self.gap_center = gap_center
        self.gap_size = gap_size
        self.scored = False

    @property
    def top_rect(self):
        return self.image.get_rect(
            midbottom=(round(self.x + self.image.get_width() / 2),
                       round(self.gap_center - self.gap_size / 2))
        )

    @property
    def bottom_rect(self):
        return self.image.get_rect(
            midtop=(round(self.x + self.image.get_width() / 2),
                    round(self.gap_center + self.gap_size / 2))
        )

    def update(self, delta_time, speed):
        self.x -= speed * delta_time

    def collides_with(self, hitbox):
        return hitbox.colliderect(self.top_rect) or hitbox.colliderect(self.bottom_rect)

    def draw(self, surface, flipped_image):
        surface.blit(flipped_image, self.top_rect)
        surface.blit(self.image, self.bottom_rect)


class Floor:
    def __init__(self, image):
        self.image = image
        self.y = config.SCREEN_HEIGHT - image.get_height() // 2
        self.x = 0.0

    def update(self, delta_time, speed):
        self.x -= speed * delta_time
        if self.x <= -self.image.get_width():
            self.x += self.image.get_width()

    def draw(self, surface):
        x = round(self.x)
        while x < config.SCREEN_WIDTH:
            surface.blit(self.image, (x, self.y))
            x += self.image.get_width()


class Game:
    MENU = "menu"
    READY = "ready"
    PLAYING = "playing"
    PAUSED = "paused"
    GAME_OVER = "game_over"

    def __init__(self, data_dir=None, asset_root=None):
        self.data_dir = Path(data_dir).expanduser().resolve() if data_dir else config.get_data_dir()
        self.asset_root = Path(asset_root) if asset_root else config.ASSET_DIR
        self.data_dir.mkdir(parents=True, exist_ok=True)
        configure_logging(self.data_dir)

        pygame.display.init()
        pygame.font.init()
        self.screen = pygame.display.set_mode(
            (config.SCREEN_WIDTH, config.SCREEN_HEIGHT)
        )
        pygame.display.set_caption(config.WINDOW_TITLE)
        self.clock = pygame.time.Clock()
        self.running = True
        self.state = self.MENU
        self.elapsed = 0.0
        self.score = 0
        self.high_score = 0
        self.muted = False
        self.new_record = False
        self.game_over_timer = 0.0
        self.notice = ""
        self.notice_timer = 0.0
        self.night_alpha = 0.0
        self.pipe_timer = 0.0
        self.pipes = []
        self.paused_from_state = self.PLAYING
        self.sound_available = False

        self._load_assets()
        self._load_saved_data()
        self._load_sounds()
        self.buttons = self._make_buttons()
        self.bird = self._new_bird()
        self.floor = Floor(self.floor_image)
        LOGGER.info("Game initialized")

    def _load_assets(self):
        root = self.asset_root
        image_dir = Path("assets/images/sprites")
        self.background = pygame.image.load(
            load_asset(root, image_dir / "Background.png")
        ).convert()
        self.floor_image = pygame.image.load(
            load_asset(root, image_dir / "Floor.png")
        ).convert_alpha()
        self.pipe_image = pygame.image.load(
            load_asset(root, image_dir / "Pipe.png")
        ).convert_alpha()
        self.flipped_pipe_image = pygame.transform.flip(
            self.pipe_image, False, True
        )
        self.bird_frames = [
            pygame.image.load(load_asset(root, image_dir / name)).convert_alpha()
            for name in ("Bird_down.png", "Bird_mid.png", "Bird_up.png")
        ]
        self.font_path = load_asset(root, Path("assets/font/04B_19.ttf"))
        self.font = pygame.font.Font(str(self.font_path), config.FONT_SIZE)
        self.small_font = pygame.font.Font(str(self.font_path), config.SMALL_FONT_SIZE)

        self.sound_paths = {
            "flap": load_asset(root, Path("assets/sounds/sound_effects/Flap.ogg")),
            "hit": load_asset(root, Path("assets/sounds/sound_effects/Hit.ogg")),
            "point": load_asset(root, Path("assets/sounds/sound_effects/Point.ogg")),
        }

    def _load_saved_data(self):
        save_path = self.data_dir / config.SAVE_FILE
        if not save_path.exists():
            return
        try:
            saved = json.loads(save_path.read_text(encoding="utf-8"))
            if not isinstance(saved, dict):
                raise ValueError("save data must be a JSON object")
            high_score = saved.get("high_score", 0)
            if isinstance(high_score, bool) or not isinstance(high_score, int) or high_score < 0:
                raise ValueError("high_score must be a non-negative integer")
            muted = saved.get("muted", False)
            if not isinstance(muted, bool):
                raise ValueError("muted must be a boolean")
            self.high_score = high_score
            self.muted = muted
        except (OSError, ValueError, json.JSONDecodeError) as error:
            LOGGER.warning("Ignoring invalid save file %s: %s", save_path, error)
            self.notice = "Save file was damaged; starting with a fresh record."
            self.notice_timer = config.NOTICE_SECONDS

    def _save_data(self):
        save_path = self.data_dir / config.SAVE_FILE
        temporary_path = None
        try:
            self.data_dir.mkdir(parents=True, exist_ok=True)
            with tempfile.NamedTemporaryFile(
                mode="w",
                encoding="utf-8",
                dir=str(self.data_dir),
                prefix=f"{config.SAVE_FILE}.",
                suffix=".tmp",
                delete=False,
            ) as save_file:
                temporary_path = Path(save_file.name)
                json.dump(
                    {"high_score": self.high_score, "muted": self.muted},
                    save_file,
                    indent=2,
                )
                save_file.flush()
                os.fsync(save_file.fileno())
            os.replace(str(temporary_path), str(save_path))
        except OSError:
            LOGGER.exception("Unable to save game data to %s", save_path)
            self.notice = "Could not save your settings."
            self.notice_timer = config.NOTICE_SECONDS
        finally:
            if temporary_path is not None and temporary_path.exists():
                try:
                    temporary_path.unlink()
                except OSError:
                    LOGGER.warning("Could not remove temporary save %s", temporary_path)

    def _load_sounds(self):
        try:
            pygame.mixer.init()
        except pygame.error as error:
            LOGGER.warning("Audio is unavailable; continuing without sound: %s", error)
            return
        try:
            self.sounds = {
                name: pygame.mixer.Sound(str(path))
                for name, path in self.sound_paths.items()
            }
        except pygame.error as error:
            LOGGER.warning("Could not load sound effects; continuing silently: %s", error)
            pygame.mixer.quit()
            self.sounds = {}
            return
        self.sound_available = True
        pygame.mixer.set_num_channels(config.AUDIO_CHANNELS)

    def _new_bird(self):
        return Bird(
            self.bird_frames,
            (config.BIRD_X, config.SCREEN_HEIGHT * config.BIRD_START_Y),
        )

    def _make_buttons(self):
        center = config.SCREEN_WIDTH // 2
        return {
            "play": pygame.Rect(center - 75, 314, 150, 44),
            "quit": pygame.Rect(center - 75, 370, 150, 44),
            "resume": pygame.Rect(center - 75, 250, 150, 44),
            "menu": pygame.Rect(center - 75, 306, 150, 44),
            "restart": pygame.Rect(center - 75, 340, 150, 44),
            "game_over_menu": pygame.Rect(center - 75, 392, 150, 44),
        }

    def _draw_text(self, text, font, color, center):
        image = font.render(str(text), True, color)
        self.screen.blit(image, image.get_rect(center=center))

    def _draw_button(self, label, rect):
        color = (55, 119, 56)
        pygame.draw.rect(self.screen, (36, 57, 48), rect.move(0, 3), border_radius=8)
        pygame.draw.rect(self.screen, color, rect, border_radius=8)
        pygame.draw.rect(self.screen, (188, 225, 141), rect, 2, border_radius=8)
        self._draw_text(label, self.font, WHITE, rect.center)

    def _draw_background(self):
        self.screen.blit(self.background, (0, 0))
        if self.night_alpha > 0.5:
            tint = pygame.Surface((config.SCREEN_WIDTH, config.SCREEN_HEIGHT), pygame.SRCALPHA)
            tint.fill((19, 29, 86, round(self.night_alpha)))
            self.screen.blit(tint, (0, 0))

    def _draw_best_score(self):
        self._draw_text(
            f"BEST {self.high_score}",
            self.small_font,
            WHITE,
            (config.SCREEN_WIDTH // 2, 282),
        )

    def _draw_score(self):
        self._draw_text(
            self.score,
            self.font,
            WHITE,
            (config.SCREEN_WIDTH // 2, 52),
        )

    def _draw_medal(self):
        medal = None
        for threshold, name, color in config.MEDALS:
            if self.score >= threshold:
                medal = (name, color)
        if medal is not None:
            name, color = medal
            center = (config.SCREEN_WIDTH // 2, 254)
            pygame.draw.circle(self.screen, (82, 71, 54), center, 26)
            pygame.draw.circle(self.screen, color, center, 22)
            pygame.draw.circle(self.screen, (255, 255, 255), center, 22, 2)
            self._draw_text(name[0], self.font, WHITE, center)
            self._draw_text(name, self.small_font, WHITE, (center[0], center[1] + 37))

    def _handle_click(self, position):
        if self.state == self.MENU:
            if self.buttons["play"].collidepoint(position):
                self._start_ready()
            elif self.buttons["quit"].collidepoint(position):
                self.running = False
        elif self.state == self.PAUSED:
            if self.buttons["resume"].collidepoint(position):
                self._resume()
            elif self.buttons["menu"].collidepoint(position):
                self._go_to_menu()
        elif self.state == self.GAME_OVER and self.game_over_timer >= config.GAME_OVER_REVEAL_SECONDS:
            if self.buttons["restart"].collidepoint(position):
                self._start_ready()
            elif self.buttons["game_over_menu"].collidepoint(position):
                self._go_to_menu()
        elif self.state in (self.READY, self.PLAYING):
            self._flap_or_start()

    def _flap_or_start(self):
        if self.state == self.READY:
            self.state = self.PLAYING
            self.pipe_timer = config.FIRST_PIPE_DELAY
            self.bird.flap()
            self._play_sound("flap")
        elif self.state == self.PLAYING:
            self.bird.flap()
            self._play_sound("flap")

    def _play_sound(self, name):
        if self.sound_available and not self.muted:
            self.sounds[name].play()

    def _toggle_mute(self):
        self.muted = not self.muted
        self._save_data()
        LOGGER.info("Sound %s", "muted" if self.muted else "enabled")

    def _start_ready(self):
        self.state = self.READY
        self.score = 0
        self.new_record = False
        self.game_over_timer = 0.0
        self.pipe_timer = 0.0
        self.pipes.clear()
        self.bird = self._new_bird()

    def _go_to_menu(self):
        self.state = self.MENU
        self.score = 0
        self.new_record = False
        self.pipes.clear()
        self.bird = self._new_bird()

    def _pause(self, automatic=False):
        if self.state in (self.PLAYING, self.READY):
            self.paused_from_state = self.state
            self.state = self.PAUSED
            LOGGER.info("Game paused%s", " after focus loss" if automatic else "")

    def _resume(self):
        self.state = self.paused_from_state
        LOGGER.info("Game resumed")

    def _handle_event(self, event):
        if event.type == pygame.QUIT:
            self.running = False
        elif event.type == pygame.WINDOWFOCUSLOST:
            self._pause(automatic=True)
        elif event.type == pygame.ACTIVEEVENT and event.gain == 0 and event.state & 2:
            self._pause(automatic=True)
        elif event.type == pygame.MOUSEBUTTONDOWN and event.button == 1:
            self._handle_click(event.pos)
        elif event.type == pygame.KEYDOWN:
            if event.key == pygame.K_m:
                self._toggle_mute()
            elif event.key in (pygame.K_p, pygame.K_ESCAPE):
                if self.state in (self.PLAYING, self.READY):
                    self._pause()
                elif self.state == self.PAUSED:
                    self._resume()
            elif event.key in (pygame.K_SPACE, pygame.K_UP):
                if self.state in (self.READY, self.PLAYING):
                    self._flap_or_start()
                elif self.state == self.GAME_OVER and self.game_over_timer >= config.GAME_OVER_REVEAL_SECONDS:
                    self._start_ready()
            elif event.key == pygame.K_RETURN:
                if self.state == self.MENU:
                    self._start_ready()
                elif self.state == self.PAUSED:
                    self._resume()
                elif self.state == self.GAME_OVER:
                    self._start_ready()

    def _current_speed(self):
        return min(
            config.PIPE_BASE_SPEED + self.score * config.PIPE_SPEED_PER_POINT,
            config.PIPE_MAX_SPEED,
        )

    def _current_gap(self):
        return max(
            config.PIPE_MIN_GAP,
            config.PIPE_BASE_GAP - self.score * config.GAP_REDUCTION_PER_POINT,
        )

    def _next_gap_center(self):
        gap = self._current_gap()
        half_gap = gap / 2
        floor_y = self.floor.y
        low = config.PIPE_TOP_MARGIN + half_gap
        high = floor_y - config.PIPE_BOTTOM_MARGIN - half_gap
        if self.pipes:
            previous = self.pipes[-1].gap_center
            max_step = min(config.PIPE_MAX_GAP_STEP, gap * config.PIPE_GAP_STEP_RATIO)
            low = max(low, previous - max_step)
            high = min(high, previous + max_step)
        if low > high:
            return (config.PIPE_TOP_MARGIN + floor_y - config.PIPE_BOTTOM_MARGIN) / 2
        return random.uniform(low, high)

    def _spawn_pipe(self):
        self.pipes.append(
            Pipe(
                self.pipe_image,
                config.SCREEN_WIDTH + config.PIPE_SPAWN_OFFSET,
                self._next_gap_center(),
                self._current_gap(),
            )
        )

    def _update_playing(self, delta_time):
        self.bird.update(delta_time, self.floor.y)
        speed = self._current_speed()
        self.pipe_timer -= delta_time
        if self.pipe_timer <= 0:
            self._spawn_pipe()
            self.pipe_timer += config.PIPE_SPAWN_SECONDS

        for pipe in self.pipes:
            pipe.update(delta_time, speed)
            if not pipe.scored and pipe.x + self.pipe_image.get_width() < self.bird.x:
                pipe.scored = True
                self.score += 1
                self._play_sound("point")
                if self.score > self.high_score:
                    self.high_score = self.score
                    self.new_record = True
                    self._save_data()

        self.pipes = [
            pipe for pipe in self.pipes
            if pipe.x + self.pipe_image.get_width() > 0
        ]
        if self.bird.hitbox.top <= 0 or self.bird.hitbox.bottom >= self.floor.y:
            self._end_game()
        elif any(pipe.collides_with(self.bird.hitbox) for pipe in self.pipes):
            self._end_game()

    def _end_game(self):
        if self.state != self.GAME_OVER:
            self.state = self.GAME_OVER
            self.game_over_timer = 0.0
            self.bird.velocity = max(self.bird.velocity, 0.0)
            self._play_sound("hit")
            LOGGER.info("Game over at score %d", self.score)
            if self.score > self.high_score:
                self.high_score = self.score
                self.new_record = True
                self._save_data()

    def _update(self, delta_time):
        self.elapsed += delta_time
        self.notice_timer = max(0.0, self.notice_timer - delta_time)
        night_target = 145.0 if (self.score // config.DAY_NIGHT_SCORE_STEP) % 2 else 0.0
        self.night_alpha += (night_target - self.night_alpha) * min(1.0, delta_time * 2.5)

        if self.state == self.MENU:
            self.bird.update_animation(delta_time)
            self.bird.y = config.SCREEN_HEIGHT * config.BIRD_START_Y + math.sin(
                self.elapsed * config.MENU_BOB_SPEED
            ) * config.MENU_BOB_AMOUNT
            self.floor.update(delta_time, config.FLOOR_SPEED)
        elif self.state == self.READY:
            self.bird.update_animation(delta_time)
            self.floor.update(delta_time, config.FLOOR_SPEED)
        elif self.state == self.PLAYING:
            self._update_playing(delta_time)
            self.floor.update(delta_time, config.FLOOR_SPEED)
        elif self.state == self.GAME_OVER:
            self.game_over_timer += delta_time
            if self.bird.y + self.bird.rect.height / 2 < self.floor.y:
                self.bird.update(delta_time, self.floor.y, falling=True)
            else:
                self.bird.y = self.floor.y - self.bird.rect.height / 2
            self.floor.update(delta_time, config.FLOOR_SPEED)

    def _draw_gameplay(self):
        for pipe in self.pipes:
            pipe.draw(self.screen, self.flipped_pipe_image)
        self.bird.draw(self.screen)
        if self.state in (self.PLAYING, self.READY):
            self._draw_score()
        if self.state == self.READY:
            self._draw_text(
                "PRESS SPACE",
                self.font,
                WHITE,
                (config.SCREEN_WIDTH // 2, 115),
            )
            self._draw_text(
                "OR CLICK TO FLAP",
                self.small_font,
                WHITE,
                (config.SCREEN_WIDTH // 2, 143),
            )

    def _draw_menu(self):
        self._draw_text("FLAPPY BIRD", self.font, WHITE, (140, 105))
        self.bird.y = config.SCREEN_HEIGHT * config.BIRD_START_Y + math.sin(
            self.elapsed * config.MENU_BOB_SPEED
        ) * config.MENU_BOB_AMOUNT
        self.bird.draw(self.screen)
        self._draw_best_score()
        self._draw_button("PLAY", self.buttons["play"])
        self._draw_button("QUIT", self.buttons["quit"])

    def _draw_paused(self):
        overlay = pygame.Surface((config.SCREEN_WIDTH, config.SCREEN_HEIGHT), pygame.SRCALPHA)
        overlay.fill((0, 0, 0, 155))
        self.screen.blit(overlay, (0, 0))
        self._draw_text("PAUSED", self.font, WHITE, (140, 190))
        self._draw_button("RESUME", self.buttons["resume"])
        self._draw_button("MENU", self.buttons["menu"])
        self._draw_text("P / ESC TO RESUME", self.small_font, WHITE, (140, 370))

    def _draw_game_over(self):
        if self.game_over_timer < config.GAME_OVER_REVEAL_SECONDS:
            return
        panel = pygame.Rect(24, 108, config.SCREEN_WIDTH - 48, 338)
        pygame.draw.rect(self.screen, (36, 47, 57), panel, border_radius=12)
        pygame.draw.rect(self.screen, (222, 196, 114), panel, 2, border_radius=12)
        self._draw_text("GAME OVER", self.font, WHITE, (140, 135))
        countup_progress = (
            self.game_over_timer - config.GAME_OVER_REVEAL_SECONDS
        ) / config.SCORE_COUNTUP_SECONDS
        display_score = min(self.score, int(self.score * min(1.0, countup_progress)))
        self._draw_text(f"SCORE {display_score}", self.font, WHITE, (140, 176))
        self._draw_text(
            f"BEST {self.high_score}",
            self.small_font,
            WHITE,
            (140, 205),
        )
        self._draw_medal()
        if self.new_record:
            self._draw_text("NEW!", self.small_font, GOLD, (216, 176))
        self._draw_text("SPACE TO RESTART", self.small_font, WHITE, (140, 321))
        self._draw_button("RESTART", self.buttons["restart"])
        self._draw_button("MENU", self.buttons["game_over_menu"])

    def _draw_status(self):
        if self.muted:
            self._draw_text("MUTED", self.small_font, WHITE, (244, 18))
        if self.notice_timer > 0:
            box = pygame.Rect(10, config.SCREEN_HEIGHT - 47, 260, 34)
            pygame.draw.rect(self.screen, (70, 39, 30), box, border_radius=5)
            self._draw_text(
                self.notice,
                self.small_font,
                WHITE,
                box.center,
            )

    def _draw(self):
        self._draw_background()
        if self.state == self.MENU:
            self._draw_menu()
        elif self.state in (self.READY, self.PLAYING):
            self._draw_gameplay()
        elif self.state == self.PAUSED:
            self._draw_gameplay()
            self._draw_paused()
        elif self.state == self.GAME_OVER:
            self._draw_gameplay()
            self._draw_game_over()
        self.floor.draw(self.screen)
        self._draw_status()
        pygame.display.flip()

    def run(self):
        try:
            while self.running:
                delta_time = min(self.clock.tick(config.FPS) / 1000.0, config.MAX_DELTA_TIME)
                for event in pygame.event.get():
                    self._handle_event(event)
                if self.state != self.PAUSED:
                    self._update(delta_time)
                self._draw()
        except Exception:
            LOGGER.exception("Unexpected game error")
            raise
        finally:
            self.close()

    def close(self):
        if pygame.mixer.get_init():
            pygame.mixer.quit()
        pygame.quit()
        log_path = str((self.data_dir / config.LOG_FILE).resolve())
        for handler in LOGGER.handlers[:]:
            if getattr(handler, "baseFilename", None) == log_path:
                LOGGER.removeHandler(handler)
                handler.close()


def main():
    data_dir = config.get_data_dir()
    try:
        game = Game(data_dir=data_dir)
        game.run()
    except (FileNotFoundError, pygame.error, OSError) as error:
        LOGGER.exception("Unable to start Flappy Bird")
        print(f"Flappy Bird could not start: {error}", file=sys.stderr)
        return 1
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
