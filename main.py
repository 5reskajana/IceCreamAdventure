import sys

import pygame

from game.enemy import Enemy
from game.grid import Grid, FadeOutAnimation
from game.player import Player

pygame.init()
pygame.mixer.init()
pygame.mixer.music.load("assets/retro.wav")
pygame.mixer.music.play(-1)
pygame.mixer.music.set_volume(0.7)

SCREEN_WIDTH, SCREEN_HEIGHT = 775, 624
screen = pygame.display.set_mode((SCREEN_WIDTH, SCREEN_HEIGHT))
pygame.display.set_caption("Ice Cream Adventure")
clock = pygame.time.Clock()

bg = pygame.image.load("assets/background.png").convert()
bg = pygame.transform.scale(bg, (SCREEN_WIDTH, SCREEN_HEIGHT))

button_img = pygame.image.load("assets/clicked_button.png").convert_alpha()
button_img = pygame.transform.scale(button_img, (228, 80))
clicked_button_img = pygame.image.load("assets/button.png").convert_alpha()
clicked_button_img = pygame.transform.scale(clicked_button_img, (228, 80))

font = pygame.font.SysFont(None, 48)
retro_font = pygame.font.Font("assets/PixelIntv-OPxd.ttf", 28)
title_font = pygame.font.Font("assets/PressStart2P-Regular.ttf", 32)

banana_img = pygame.image.load("assets/banana.png").convert_alpha()
cherry_img = pygame.image.load("assets/cherry.png").convert_alpha()
watermelon_img = pygame.image.load("assets/watermelon.png").convert_alpha()


def init_collectibles(level_no):
    if level_no == 1:
        return {
            "banana": {"collected": 0, "total": 12, "image": banana_img},
            "cherry": {"collected": 0, "total": 28, "image": cherry_img},
            "watermelon": {"collected": 0, "total": 0, "image": watermelon_img},
        }
    elif level_no == 2:
        return {
            "banana": {"collected": 0, "total": 6, "image": banana_img},
            "cherry": {"collected": 0, "total": 0, "image": cherry_img},
            "watermelon": {"collected": 0, "total": 4, "image": watermelon_img},
        }


def draw_active_collectible(screen, font, collectibles, active_collectible):
    info = collectibles[active_collectible]
    x, y = 50, 8
    text_surf = font.render(f"{info['collected']}/{info['total']}", False, (255, 255, 0))
    screen.blit(info["image"], (x, y))
    screen.blit(text_surf, (x + info["image"].get_width() + 5, y + info["image"].get_height() // 4))


def start_screen(screen, retro_font):
    menu_running = True
    options = ["One Player", "Two Players"]
    selected = 0

    while menu_running:
        screen.blit(bg, (0, 0))

        title = title_font.render("Ice Cream Adventure", False, (0, 0, 139))
        title_rect = title.get_rect(center=(SCREEN_WIDTH // 2, 150))
        screen.blit(title, title_rect)

        for i, option in enumerate(options):
            button = clicked_button_img if i == selected else button_img
            button_rect = button.get_rect(center=(SCREEN_WIDTH // 2, 300 + i * 100))
            screen.blit(button, button_rect)
            text = retro_font.render(option, True, (0, 0, 0))
            text_rect = text.get_rect(center=button_rect.center)
            screen.blit(text, text_rect)

        pygame.display.flip()

        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                pygame.quit()
                sys.exit()
            elif event.type == pygame.KEYDOWN:
                if event.key == pygame.K_UP:
                    selected = (selected - 1) % len(options)
                elif event.key == pygame.K_DOWN:
                    selected = (selected + 1) % len(options)
                elif event.key == pygame.K_RETURN:
                    return 1 if selected == 0 else 2


def game_over_screen(screen, font, collectibles, win=False):
    pygame.mixer.music.stop()
    pygame.mixer.music.load("assets/ThisGameIsOver.wav")
    pygame.mixer.music.play()
    pygame.mixer.music.set_volume(0.7)
    final_total = sum(info["total"] for info in collectibles.values())
    final_collected = sum(info["collected"] for info in collectibles.values())

    menu_running = True
    while menu_running:
        screen.fill((0, 0, 0))
        title_text = "YOU WIN!" if win else "GAME OVER"
        title_color = (0, 255, 0) if win else (255, 0, 0)
        title = font.render(title_text, True, title_color)
        title_rect = title.get_rect(center=(SCREEN_WIDTH // 2, 200))
        screen.blit(title, title_rect)

        score_text = font.render(f"Final Score: {final_collected}/{final_total}", True, (255, 255, 0))
        score_rect = score_text.get_rect(center=(SCREEN_WIDTH // 2, 280))
        screen.blit(score_text, score_rect)

        restart_text = font.render("Press ENTER to Restart", True, (200, 200, 200))
        quit_text = font.render("Press ESC to Quit", True, (200, 200, 200))
        screen.blit(restart_text, restart_text.get_rect(center=(SCREEN_WIDTH // 2, 380)))
        screen.blit(quit_text, quit_text.get_rect(center=(SCREEN_WIDTH // 2, 430)))

        pygame.display.flip()

        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                pygame.quit()
                sys.exit()
            elif event.type == pygame.KEYDOWN:
                if event.key == pygame.K_RETURN:
                    return True
                elif event.key == pygame.K_ESCAPE:
                    pygame.quit()
                    sys.exit()


def make_grid():
    return Grid(
        SCREEN_WIDTH, SCREEN_HEIGHT,
        cube_image_path="assets/ice1.png",
        melted_cube_image_path="assets/melted_ice.png",
        banana_image_path="assets/banana.png",
        frozen_banana_image_path="assets/frozen_banana.png",
        cherry_image_path="assets/frozen_cherry.png",
        unfrozen_cherry_image_path="assets/cherry.png",
        watermelon_image_path="assets/watermelon.png"
    )


def make_enemies(grid):
    enemy_paths = {
        "up": "assets/polar_bear/polar_bear_with_spoon_back.png",
        "down": "assets/polar_bear/polar_bear_with_spoon_front.png",
        "left": "assets/polar_bear/polar_bear_with_spoon_left.png",
        "right": "assets/polar_bear/polar_bear_with_spoon_right.png"
    }
    e1 = Enemy(1, 1, enemy_paths, grid, speed=1)
    e2 = Enemy(9, 12, enemy_paths, grid, speed=1)
    e2.facing = "up"
    e2.update()
    return [e1, e2]


IMAGE_PATHS_P1 = {
    "up": "assets/chocolate/chocolate_back_3.png",
    "down": "assets/chocolate/chocolate_front_3.png",
    "left": "assets/chocolate/chocolate_left_2.png",
    "right": "assets/chocolate/chocolate_right_2.png",
}
IMAGE_PATHS_P2 = {
    "up": "assets/vanilla/vanilla_back_3.png",
    "down": "assets/vanilla/vanilla_front_3.png",
    "left": "assets/vanilla/vanilla_left_2.png",
    "right": "assets/vanilla/vanilla_right_2.png",
}


def make_players(mode, grid):
    p1 = Player(
        340, 450,
        IMAGE_PATHS_P1,
        SCREEN_WIDTH, SCREEN_HEIGHT,
        speed=2.5,
        grid=grid,
        dead_image_path="assets/chocolate/dead_chocolate.png"
    )
    players = [p1]
    if mode == 2:
        p2 = Player(
            390, 450,
            IMAGE_PATHS_P2,
            SCREEN_WIDTH, SCREEN_HEIGHT,
            speed=2.5,
            grid=grid,
            controls={"up": pygame.K_w, "down": pygame.K_s,
                      "left": pygame.K_a, "right": pygame.K_d,
                      "cube": pygame.K_f},
            dead_image_path="assets/vanilla/dead_vanilla.png"
        )
        players.append(p2)
    return players


def reset_players_for_new_level(players, grid):
    spawn_points = [(340, 450), (390, 450)]
    for i, p in enumerate(players):
        p.is_alive = True
        p.death_timer_start = 0
        p.current_image = p.images["down"]
        x, y = spawn_points[min(i, len(spawn_points) - 1)]
        p.pos_x = float(x)
        p.pos_y = float(y)
        p.rect.topleft = (x, y)
        p.facing = "down"
        p.grid = grid
    return players


def level_transition(screen, font, level_num):
    start = pygame.time.get_ticks()
    while pygame.time.get_ticks() - start < 2000:
        screen.blit(bg, (0, 0))
        big_retro_font = pygame.font.Font("assets/PixelIntv-OPxd.ttf", 72)
        text = big_retro_font.render(f"LEVEL {level_num}", False, (255, 255, 0))
        rect = text.get_rect(center=(SCREEN_WIDTH // 2, SCREEN_HEIGHT // 2))
        screen.blit(text, rect)
        pygame.display.flip()
        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                pygame.quit()
                sys.exit()


def level_cleared(level_no, active_collectible, collectibles):
    """Check if current level is finished."""
    if level_no == 1:
        if active_collectible == "banana":
            return False
        elif active_collectible == "cherry":
            return collectibles["cherry"]["collected"] >= collectibles["cherry"]["total"]
    elif level_no == 2:
        if active_collectible == "banana":
            return False
        elif active_collectible == "watermelon":
            return collectibles["watermelon"]["collected"] >= collectibles["watermelon"]["total"]
    return False


def run_level(level_no, players, score, collectibles):
    grid = make_grid()
    enemies = make_enemies(grid)
    for p in players:
        p.grid = grid

    if level_no == 1:
        grid.setup_starting_pattern()
        cherries_active = False
        active_collectible = "banana"
    elif level_no == 2:
        grid.setup_level_2_pattern()
        watermelons_active = False
        watermelons_collected = 0
        watermelon_pairs = [[(1, 1), (9, 12)], [(1, 12), (9, 1)]]
        current_pair_index = 0
        watermelon_timer_start = None
        watermelon_fading_until = None
        WATERMELON_TIME_LIMIT = 10000
        WATERMELON_FADE_MS = 1000
        active_collectible = "banana"

    running = True
    while running:
        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                return players, score, False, True
            elif event.type == pygame.KEYDOWN:
                for p in players:
                    if p.is_alive and event.key == p.controls.get("cube", None):
                        grid.place_cube_in_front(p.rect, p.facing)

        for p in players:
            if not p.is_alive:
                continue

            for e in enemies:
                if p.rect.colliderect(e.rect):
                    e.reverse_direction()
                    p.die()

            grid.block_player_ellipse(p)
            p.handle_input(players)

            if level_no == 1:
                if not cherries_active:
                    if grid.collect_banana(p.rect):
                        collectibles["banana"]["collected"] += 1
                        score += 1
                    if collectibles["banana"]["collected"] >= collectibles["banana"]["total"]:
                        cherries_active = True
                        active_collectible = "cherry"
                        collectibles["cherry"]["collected"] = 0
                        grid.place_cherries()
                        for e in enemies:
                            e.smart_mode = True
                else:
                    if grid.collect_cherry(p.rect):
                        collectibles["cherry"]["collected"] += 1
                        score += 1

            elif level_no == 2:
                if not watermelons_active:
                    if grid.collect_banana(p.rect):
                        collectibles["banana"]["collected"] += 1
                        score += 1
                    if collectibles["banana"]["collected"] >= collectibles["banana"]["total"]:
                        watermelons_active = True
                        active_collectible = "watermelon"
                        collectibles["watermelon"]["collected"] = 0
                        current_pair_index = 0
                        grid.place_watermelons(watermelon_pairs[current_pair_index])
                        watermelon_timer_start = pygame.time.get_ticks()
                else:
                    if grid.collect_watermelon(p.rect):
                        collectibles["watermelon"]["collected"] += 1
                        score += 1
                        watermelons_collected += 1

                    if watermelon_timer_start is not None and watermelon_fading_until is None:
                        elapsed = pygame.time.get_ticks() - watermelon_timer_start
                        if elapsed >= WATERMELON_TIME_LIMIT or len(grid.watermelons) == 0:
                            for (wx, wy) in list(grid.watermelons):
                                x, y = grid.cell_to_topleft(wx, wy)
                                grid.animations.append(
                                    FadeOutAnimation(grid.watermelon_img, (x, y), duration=WATERMELON_FADE_MS))
                            grid.watermelons.clear()
                            watermelon_fading_until = pygame.time.get_ticks() + WATERMELON_FADE_MS

                    if watermelon_fading_until is not None:
                        if pygame.time.get_ticks() >= watermelon_fading_until:
                            current_pair_index = (current_pair_index + 1) % len(watermelon_pairs)
                            grid.place_watermelons(watermelon_pairs[current_pair_index])
                            watermelon_timer_start = pygame.time.get_ticks()
                            watermelon_fading_until = None

        if level_cleared(level_no, active_collectible, collectibles):
            pygame.time.delay(1000)
            return players, score, True, False

        for e in enemies:
            e.update(players, grid.banana_count)

        for i in range(len(enemies)):
            for j in range(i + 1, len(enemies)):
                if enemies[i].rect.colliderect(enemies[j].rect):
                    enemies[i].handle_collision(enemies[j])

        for i in range(len(enemies)):
            for j in range(i + 1, len(enemies)):
                if enemies[i].rect.colliderect(enemies[j].rect):
                    enemies[i].handle_collision(enemies[j])

        grid.update()

        alive_players = [p for p in players if p.is_alive]
        if not alive_players:
            death_times = [p.death_timer_start for p in players if p.death_timer_start > 0]
            if death_times and pygame.time.get_ticks() - min(death_times) > 3000:
                return players, score, False, False

        screen.blit(bg, (0, 0))
        grid.draw(screen, show_grid=False)
        for e in enemies:
            e.draw(screen)
        for p in players:
            p.draw(screen)

        lvl_surf = retro_font.render(f"Level {level_no}", False, (255, 255, 0))
        screen.blit(lvl_surf, (SCREEN_WIDTH - 190, 17))

        draw_active_collectible(screen, retro_font, collectibles, active_collectible)

        pygame.display.flip()
        clock.tick(60)


def main():
    pygame.mixer.music.stop()
    pygame.mixer.music.load("assets/retro.wav")
    pygame.mixer.music.play(-1)
    pygame.mixer.music.set_volume(0.7)
    mode = start_screen(screen, retro_font)

    collectibles = init_collectibles(1)
    grid_l1 = make_grid()
    players = make_players(mode, grid_l1)
    players, score, cleared, user_quit = run_level(1, players, score=0, collectibles=collectibles)
    if user_quit:
        pygame.quit()
        sys.exit()
    if not cleared:
        if not game_over_screen(screen, retro_font, collectibles):
            pygame.quit()
            sys.exit()
        else:
            main()
            return

    level_transition(screen, retro_font, 2)
    collectibles = init_collectibles(2)
    fresh_grid_l2 = make_grid()
    players = reset_players_for_new_level(players, fresh_grid_l2)
    players, score, cleared2, user_quit2 = run_level(2, players, score, collectibles)
    if user_quit2:
        pygame.quit()
        sys.exit()
    if cleared2:
        restart = game_over_screen(screen, retro_font, collectibles, win=True)
    else:
        restart = game_over_screen(screen, retro_font, collectibles, win=False)
    if restart:
        main()
    else:
        pygame.quit()
        sys.exit()


if __name__ == "__main__":
    main()
