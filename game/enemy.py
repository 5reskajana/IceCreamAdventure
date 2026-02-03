from collections import deque

import pygame

CELL_SIZE = 48


def find_path(grid, start, goal):
    """Return path as a list of (dr, dc) moves from start to goal, or [] if blocked."""
    rows, cols = grid.rows, grid.cols
    visited = {start}
    queue = deque([(start, [])])

    while queue:
        (r, c), path = queue.popleft()
        if (r, c) == goal:
            return path

        for dr, dc in [(0, 1), (0, -1), (1, 0), (-1, 0)]:
            nr, nc = r + dr, c + dc
            if (
                    0 <= nr < rows
                    and 0 <= nc < cols
                    and not grid.is_cell_blocked(nr, nc)
                    and (nr, nc) not in visited
            ):
                visited.add((nr, nc))
                queue.append(((nr, nc), path + [(dr, dc)]))

    return []


class Enemy:
    def __init__(self, row, col, image_paths, grid, speed=0.5, smart_mode=False):
        self.grid = grid
        self.row = row
        self.col = col
        self.speed = speed
        self.facing = "down"
        self.target_row = row
        self.target_col = col
        self.smart_mode = smart_mode

        self.images = {
            d: pygame.image.load(p).convert_alpha() for d, p in image_paths.items()
        }
        size = (CELL_SIZE, CELL_SIZE)
        for d in self.images:
            self.images[d] = pygame.transform.smoothscale(self.images[d], size)

        self.image = self.images[self.facing]
        self.rect = self.grid.cell_rect(self.row, self.col)

        self.x, self.y = self.rect.topleft

    def can_move(self, row, col):
        if not (0 <= row < self.grid.rows and 0 <= col < self.grid.cols):
            return False
        return not self.grid.is_cell_blocked(row, col)

    def wander_step(self):
        directions = {
            "up": [(-1, 0, "up"), (0, -1, "left"), (0, 1, "right"), (1, 0, "down")],
            "down": [(1, 0, "down"), (0, 1, "right"), (0, -1, "left"), (-1, 0, "up")],
            "left": [(0, -1, "left"), (1, 0, "down"), (-1, 0, "up"), (0, 1, "right")],
            "right": [(0, 1, "right"), (-1, 0, "up"), (1, 0, "down"), (0, -1, "left")]
        }
        candidate_moves = directions[self.facing]

        for dr, dc, new_dir in candidate_moves:
            nr, nc = self.row + dr, self.col + dc
            if self.can_move(nr, nc):
                self.target_row, self.target_col = nr, nc
                self.facing = new_dir
                self.image = self.images[self.facing]
                return True
        return False

    def update(self, players=None, banana_count=None):
        chasing = (
                (players is not None and banana_count is not None and banana_count >= 6)
                or self.smart_mode
        )

        if abs(self.x - self.grid.cell_to_topleft(self.target_row, self.target_col)[0]) < self.speed and \
                abs(self.y - self.grid.cell_to_topleft(self.target_row, self.target_col)[1]) < self.speed:

            self.row = self.target_row
            self.col = self.target_col
            moved = False

            if chasing:
                alive_players = [p for p in players if p.is_alive]
                if alive_players:
                    closest = min(
                        alive_players,
                        key=lambda p: (self.row - self.grid.pixel_to_cell(*p.rect.center)[0]) ** 2 +
                                      (self.col - self.grid.pixel_to_cell(*p.rect.center)[1]) ** 2
                    )
                    target_cell = self.grid.pixel_to_cell(*closest.rect.center)

                    path = find_path(self.grid, (self.row, self.col), target_cell)
                    if path:
                        dr, dc = path[0]
                        nr, nc = self.row + dr, self.col + dc
                        if self.can_move(nr, nc):
                            self.target_row, self.target_col = nr, nc
                            if dr == -1:
                                self.facing = "up"
                            elif dr == 1:
                                self.facing = "down"
                            elif dc == -1:
                                self.facing = "left"
                            elif dc == 1:
                                self.facing = "right"
                            self.image = self.images[self.facing]
                            moved = True

            if not moved:
                self.wander_step()

        target_x, target_y = self.grid.cell_to_topleft(self.target_row, self.target_col)
        if self.x < target_x:
            self.x += self.speed
        elif self.x > target_x:
            self.x -= self.speed
        if self.y < target_y:
            self.y += self.speed
        elif self.y > target_y:
            self.y -= self.speed

        self.rect.topleft = (self.x, self.y)

    def draw(self, surface):
        surface.blit(self.image, self.rect.topleft)

    def handle_collision(self, other_enemy):
        if self.rect.colliderect(other_enemy.rect):
            if id(self) < id(other_enemy):
                if not self.wander_step():
                    self.reverse_direction()
            else:
                if not other_enemy.wander_step():
                    other_enemy.reverse_direction()

    def reverse_direction(self):
        opposite = {"up": "down", "down": "up", "left": "right", "right": "left"}
        self.facing = opposite.get(self.facing, self.facing)
        self.image = self.images[self.facing]

        dr, dc = 0, 0
        if self.facing == "up":
            dr = -1
        elif self.facing == "down":
            dr = 1
        elif self.facing == "left":
            dc = -1
        elif self.facing == "right":
            dc = 1

        nr, nc = self.row + dr, self.col + dc
        if self.can_move(nr, nc):
            self.target_row, self.target_col = nr, nc

        self.x, self.y = self.grid.cell_to_topleft(self.row, self.col)
