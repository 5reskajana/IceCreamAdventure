import pygame


class Player:
    def __init__(self, x, y, image_paths, screen_width, screen_height,
                 speed=2.5, grid=None, controls=None, dead_image_path=None):

        self.images = {dir: pygame.image.load(path).convert_alpha()
                       for dir, path in image_paths.items()}
        self.current_image = self.images['down']
        self.rect = self.current_image.get_rect(topleft=(x, y))
        self.speed = float(speed)

        self.pos_x = float(x)
        self.pos_y = float(y)
        self.facing = "down"

        self.screen_width = screen_width
        self.screen_height = screen_height

        self.center_x = screen_width // 2
        self.center_y = screen_height // 2 - 5
        self.ellipse_radius_x = 120
        self.ellipse_radius_y = 98

        self.grid = grid

        self.is_alive = True
        if dead_image_path:
            dead_img = pygame.image.load(dead_image_path).convert_alpha()
            self.dead_image = pygame.transform.smoothscale(dead_img, (self.rect.width, self.rect.height))
        else:
            self.dead_image = self.current_image
        self.death_timer_start = 0

        self.controls = controls or {
            "up": pygame.K_UP,
            "down": pygame.K_DOWN,
            "left": pygame.K_LEFT,
            "right": pygame.K_RIGHT,
            "cube": pygame.K_SPACE
        }

    def set_grid(self, grid):
        self.grid = grid

    def handle_input(self, players):
        if not self.is_alive:
            return

        keys = pygame.key.get_pressed()
        dx, dy = 0, 0
        direction = None

        if keys[self.controls["left"]]:
            dx = -1
            direction = "left"
        elif keys[self.controls["right"]]:
            dx = 1
            direction = "right"
        elif keys[self.controls["up"]]:
            dy = -1
            direction = "up"
        elif keys[self.controls["down"]]:
            dy = 1
            direction = "down"

        if direction is None:
            return

        new_x = self.pos_x + dx * self.speed
        new_y = self.pos_y + dy * self.speed

        new_x = max(48, min(new_x, self.screen_width - self.rect.width - 48))
        new_y = max(48, min(new_y, self.screen_height - self.rect.height - 48))

        future_rect = self.rect.copy()
        future_rect.topleft = (int(new_x), int(new_y))

        if self.grid:
            self.grid.block_player_ellipse(self)

        if dx > 0:
            check_points = [future_rect.midright, future_rect.topright, future_rect.bottomright]
        elif dx < 0:
            check_points = [future_rect.midleft, future_rect.topleft, future_rect.bottomleft]
        elif dy > 0:
            check_points = [future_rect.midbottom, future_rect.bottomleft, future_rect.bottomright]
        else:
            check_points = [future_rect.midtop, future_rect.topleft, future_rect.topright]

        can_move = True
        if self.grid:
            for px, py in check_points:
                cell = self.grid.pixel_to_cell(px, py)
                if cell and self.grid.is_cell_blocked(*cell):
                    can_move = False
                    break

        if can_move:
            for other in players:
                if other is not self and other.is_alive:
                    if future_rect.colliderect(other.rect):
                        can_move = False
                        break

        if can_move:
            self.pos_x, self.pos_y = new_x, new_y
            self.rect.topleft = (int(self.pos_x), int(self.pos_y))

        if direction:
            self.facing = direction
            self.current_image = self.images[direction]

    def draw(self, surface):
        surface.blit(self.current_image, self.rect.topleft)

    def draw_ellipse(self, surface, color=(0, 0, 255), width=2):
        rect = pygame.Rect(
            self.center_x - self.ellipse_radius_x,
            self.center_y - self.ellipse_radius_y,
            self.ellipse_radius_x * 2,
            self.ellipse_radius_y * 2
        )
        pygame.draw.ellipse(surface, color, rect, width)

    def die(self):
        self.is_alive = False
        self.current_image = self.dead_image
        self.death_timer_start = pygame.time.get_ticks()
