import pygame

CELL_SIZE = 48
COLS = 14
ROWS = 11
OFFSET = 0


class PickupAnimation:
    def __init__(self, image, pos, duration=500):
        self.image = image
        self.x, self.y = pos
        self.start_time = pygame.time.get_ticks()
        self.duration = duration
        self.done = False
        self.y_offset = 0
        self.alpha = 255

    def update(self):
        elapsed = pygame.time.get_ticks() - self.start_time
        if elapsed >= self.duration:
            self.done = True
            return
        t = elapsed / self.duration
        self.y_offset = -40 * t * (1 - t)
        self.alpha = 255 * (1 - t)

    def draw(self, surface):
        if self.done:
            return
        img = self.image.copy()
        img.set_alpha(int(self.alpha))
        rect = img.get_rect(center=(self.x, self.y + self.y_offset))
        surface.blit(img, rect)


class FadeOutAnimation:

    def __init__(self, image, pos, duration=1000):
        self.base_image = image.copy()
        self.pos = pos
        self.start_time = pygame.time.get_ticks()
        self.duration = duration
        self.alpha = 255
        self.done = False

    def update(self):
        elapsed = pygame.time.get_ticks() - self.start_time
        progress = elapsed / self.duration
        if progress >= 1:
            self.alpha = 0
            self.done = True
        else:
            self.alpha = 255 - int(255 * progress)

    def draw(self, surface):
        if self.done:
            return
        img = self.base_image.copy()
        img.set_alpha(int(self.alpha))
        surface.blit(img, self.pos)


class Grid:
    def __init__(self, screen_width: int, screen_height: int,
                 cube_image_path: str, melted_cube_image_path: str,
                 banana_image_path: str, frozen_banana_image_path: str,
                 cherry_image_path: str, unfrozen_cherry_image_path: str,
                 watermelon_image_path: str):
        self.cell = CELL_SIZE
        self.cols = COLS
        self.rows = ROWS
        self.offset = OFFSET

        inner_w = screen_width - 2 * self.offset
        inner_h = screen_height - 2 * self.offset
        self.outer_rect = pygame.Rect(self.offset, self.offset, inner_w, inner_h)

        grid_w = self.cols * self.cell
        grid_h = self.rows * self.cell
        self.start_x = self.outer_rect.left + (inner_w - grid_w) // 2
        self.start_y = self.outer_rect.top + (inner_h - grid_h) // 2
        self.end_x = self.start_x + grid_w
        self.end_y = self.start_y + grid_h

        self.cubes = {}
        self.bananas = set()
        self.frozen_bananas = set()
        self.cherries = set()
        self.frozen_cherries = set()
        self.blocked = set()
        self.watermelons = set()
        self.banana_count = 0
        self.cherry_count = 0

        self.animations = []

        size = int(round(self.cell))
        img1 = pygame.image.load(cube_image_path).convert_alpha()
        img2 = pygame.image.load(melted_cube_image_path).convert_alpha()
        img3 = pygame.image.load(banana_image_path).convert_alpha()
        img4 = pygame.image.load(frozen_banana_image_path).convert_alpha()
        img5 = pygame.image.load(cherry_image_path).convert_alpha()
        img6 = pygame.image.load(unfrozen_cherry_image_path).convert_alpha()
        img7 = pygame.image.load(watermelon_image_path).convert_alpha()
        self.watermelon_img = pygame.transform.smoothscale(img7, (size, size))
        self.cube_img = pygame.transform.smoothscale(img1, (size, size))
        self.melted_img = pygame.transform.smoothscale(img2, (size, size))
        self.banana_img = pygame.transform.smoothscale(img3, (size, size))
        self.frozen_banana_img = pygame.transform.smoothscale(img4, (size, size))
        self.frozen_cherry_img = pygame.transform.smoothscale(img5, (size, size))
        self.unfrozen_cherry_img = pygame.transform.smoothscale(img6, (size, size))

    def cell_to_topleft(self, row: int, col: int):
        x = self.start_x + col * self.cell
        y = self.start_y + row * self.cell
        return int(x), int(y)

    def pixel_to_cell(self, x: float, y: float):
        if not (self.start_x <= x < self.end_x and self.start_y <= y < self.end_y):
            return None
        col = int((x - self.start_x) // self.cell)
        row = int((y - self.start_y) // self.cell)
        if 0 <= col < self.cols and 0 <= row < self.rows:
            return row, col
        return None

    def cell_rect(self, row: int, col: int) -> pygame.Rect:
        x, y = self.cell_to_topleft(row, col)
        return pygame.Rect(x, y, self.cell, self.cell)

    def is_cell_blocked(self, row: int, col: int) -> bool:
        return ((row, col) in self.cubes
                or (row, col) in self.frozen_bananas
                or (row, col) in self.frozen_cherries
                or (row, col) in self.blocked)

    def block_player_ellipse(self, player):
        cx, cy = player.center_x, player.center_y
        rx, ry = player.ellipse_radius_x, player.ellipse_radius_y

        self.blocked.clear()
        for r in range(self.rows):
            for c in range(self.cols):
                x = self.start_x + c * self.cell + self.cell / 2
                y = self.start_y + r * self.cell + self.cell / 2
                dx = (x - cx) / rx
                dy = (y - cy) / ry
                if dx * dx + dy * dy < 1.0:
                    self.blocked.add((r, c))

    def place_cube_in_front(self, player_rect: pygame.Rect, facing: str):
        px, py = player_rect.center
        if facing == "up":
            py -= self.cell
        elif facing == "down":
            py += self.cell
        elif facing == "left":
            px -= self.cell
        elif facing == "right":
            px += self.cell

        pos = self.pixel_to_cell(px, py)
        if pos is None:
            return None
        r, c = pos

        if (r, c) in self.blocked:
            return None

        if (r, c) in self.frozen_bananas:
            self.frozen_bananas.remove((r, c))
            self.bananas.add((r, c))
            self.cubes.pop((r, c), None)
            return self.cell_rect(r, c)
        if (r, c) in self.bananas:
            self.bananas.remove((r, c))
            self.frozen_bananas.add((r, c))
            self.cubes.pop((r, c), None)
            return self.cell_rect(r, c)

        if (r, c) in self.frozen_cherries:
            self.frozen_cherries.remove((r, c))
            self.cherries.add((r, c))
            self.cubes.pop((r, c), None)
            return self.cell_rect(r, c)
        if (r, c) in self.cherries:
            self.cherries.remove((r, c))
            self.frozen_cherries.add((r, c))
            self.cubes.pop((r, c), None)
            return self.cell_rect(r, c)

        if (r, c) in self.cubes:
            if self.cubes[(r, c)] == "normal":
                self.cubes[(r, c)] = "melted"
            else:
                del self.cubes[(r, c)]
            return self.cell_rect(r, c)

        self.cubes[(r, c)] = "normal"
        return self.cell_rect(r, c)

    def collect_banana(self, player_rect: pygame.Rect):
        pos = self.pixel_to_cell(*player_rect.center)
        if pos and pos in self.bananas and pos not in self.cubes:
            self.bananas.remove(pos)
            self.cubes.pop(pos, None)
            self.frozen_bananas.discard(pos)
            self.banana_count += 1
            x, y = self.cell_to_topleft(*pos)
            self.animations.append(PickupAnimation(self.banana_img,
                                                   (x + self.cell // 2, y + self.cell // 2)))
            return True
        return False

    def collect_cherry(self, player_rect: pygame.Rect):
        pos = self.pixel_to_cell(*player_rect.center)
        if pos and pos in self.cherries and pos not in self.cubes:
            self.cherries.remove(pos)
            self.cubes.pop(pos, None)
            self.frozen_cherries.discard(pos)
            self.cherry_count += 1
            x, y = self.cell_to_topleft(*pos)
            self.animations.append(PickupAnimation(self.unfrozen_cherry_img,
                                                   (x + self.cell // 2, y + self.cell // 2)))
            return True
        return False

    def place_watermelons(self, coords):
        self.watermelons = set(coords)
        for pos in coords:
            self.cubes.pop(pos, None)

    def collect_watermelon(self, player_rect):
        pos = self.pixel_to_cell(*player_rect.center)
        if pos and pos in self.watermelons and pos not in self.cubes:
            self.watermelons.remove(pos)
            x, y = self.cell_to_topleft(*pos)
            self.animations.append(PickupAnimation(self.watermelon_img,
                                                   (x + self.cell // 2, y + self.cell // 2)))
            return True
        return False

    def clear_watermelons(self):
        self.watermelons.clear()

    def setup_starting_pattern(self):
        self.cubes.clear()
        self.bananas.clear()
        self.frozen_bananas.clear()
        self.cherries.clear()
        self.frozen_cherries.clear()
        self.banana_count = 0
        self.cherry_count = 0

        for r in range(self.rows):
            for c in range(self.cols):
                if r == 0 or r == self.rows - 1 or c == 0 or c == self.cols - 1:
                    self.cubes[(r, c)] = "normal"

        self.frozen_bananas.update({
            (2, 2), (4, 2), (6, 2), (8, 2),
            (2, 4), (2, 6), (2, 7), (2, 9),
            (2, 11), (4, 11), (6, 11), (8, 11)
        })

    def setup_level_2_pattern(self):
        self.cubes.clear()
        self.bananas.clear()
        self.frozen_bananas.clear()
        self.cherries.clear()
        self.frozen_cherries.clear()
        self.banana_count = 0
        self.cherry_count = 0

        for r in range(self.rows):
            for c in range(self.cols):
                if r == 0 or r == self.rows - 1 or c == 0 or c == self.cols - 1:
                    self.cubes[(r, c)] = "normal"

        ice_cube_positions = [
            (1, 2), (1, 4), (1, 6), (1, 7), (1, 9), (1, 11),
            (2, 2), (2, 4), (2, 6), (2, 7), (2, 9), (2, 11),
            (3, 2), (3, 3), (3, 4), (3, 5), (3, 8), (3, 9), (3, 10), (3, 11),
            (4, 2), (4, 3), (4, 4), (4, 9), (4, 10), (4, 11),
            (5, 2), (5, 4), (5, 9), (5, 11),
            (6, 2), (6, 3), (6, 4), (6, 9), (6, 10), (6, 11),
            (7, 2), (7, 3), (7, 4), (7, 5), (7, 6), (7, 7), (7, 8), (7, 9), (7, 10), (7, 11),
            (8, 2), (8, 4), (8, 9), (8, 11),
            (9, 2), (9, 4), (9, 9), (9, 11)
        ]

        clear_center_area = {(r, c) for r in range(4, 7) for c in range(5, 9)}
        for pos in ice_cube_positions:
            if pos not in clear_center_area:
                self.cubes[pos] = "normal"

        banana_positions = [(1, 1), (1, 12), (5, 3), (5, 10), (9, 1), (9, 12)]
        for pos in banana_positions:
            self.bananas.add(pos)

    def place_cherries(self):
        self.cherries.clear()
        self.frozen_cherries.clear()
        for r in range(1, self.rows - 1):
            for c in range(1, self.cols - 1):
                if c in (6, 7):
                    continue
                should_place_cherry = False
                if c < 6:
                    if (r + c) % 2 == 0 and c % 2 != 0:
                        should_place_cherry = True
                else:
                    if (r + c) % 2 != 0 and c % 2 == 0:
                        should_place_cherry = True
                if should_place_cherry:
                    pos = (r, c)
                    self.cubes.pop(pos, None)
                    if pos not in self.blocked and pos not in self.frozen_bananas and pos not in self.bananas:
                        self.frozen_cherries.add(pos)

    def update(self):
        for anim in self.animations:
            anim.update()
        self.animations = [a for a in self.animations if not getattr(a, "done", False)]

    def draw(self, surface: pygame.Surface, show_grid=False):
        for (r, c) in self.frozen_bananas:
            rect = self.cell_rect(r, c)
            surface.blit(self.frozen_banana_img, rect.topleft)
        for (r, c) in self.bananas:
            if (r, c) not in self.cubes:
                rect = self.cell_rect(r, c)
                surface.blit(self.banana_img, rect.topleft)
        for (r, c) in self.frozen_cherries:
            rect = self.cell_rect(r, c)
            surface.blit(self.frozen_cherry_img, rect.topleft)
        for (r, c) in self.cherries:
            if (r, c) not in self.cubes:
                rect = self.cell_rect(r, c)
                surface.blit(self.unfrozen_cherry_img, rect.topleft)
        for (r, c) in self.watermelons:
            rect = self.cell_rect(r, c)
            surface.blit(self.watermelon_img, rect.topleft)
        for (r, c), state in self.cubes.items():
            rect = self.cell_rect(r, c)
            if state == "normal":
                surface.blit(self.cube_img, rect.topleft)
            elif state == "melted":
                surface.blit(self.melted_img, rect.topleft)

        for anim in self.animations:
            anim.draw(surface)

        if show_grid:
            for r in range(self.rows):
                for c in range(self.cols):
                    rect = self.cell_rect(r, c)
                    pygame.draw.rect(surface, (0, 0, 0), rect, 1)
                    if (r, c) in self.blocked:
                        pygame.draw.rect(surface, (0, 0, 255), rect, 2)
