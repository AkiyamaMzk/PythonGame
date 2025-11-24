import pygame
import sys
from player import Player
from stage import Stage
import settings

pygame.init()
WIDTH, HEIGHT = 1400, 808
screen = pygame.display.set_mode((WIDTH, HEIGHT))
clock = pygame.time.Clock()

# 初始化玩家和初始关卡
player = Player(50, 50)
player.set_hitbox(offset_x=25, offset_y=25, width=60, height=102)

current_stage_id = 0
stage = Stage(current_stage_id)
camera_x = 0

def fade_out(screen, duration=1000):
    fade = pygame.Surface((screen.get_width(), screen.get_height()))
    fade.fill((0, 0, 0))
    alpha = 0
    clock = pygame.time.Clock()
    start_time = pygame.time.get_ticks()

    while alpha < 255:
        now = pygame.time.get_ticks()
        elapsed = now - start_time
        alpha = min(255, int((elapsed / duration) * 255))

        fade.set_alpha(alpha)
        screen.blit(fade, (0, 0))
        pygame.display.flip()
        clock.tick(60)


def play_credits(screen, clock):
    try:
        font = pygame.font.Font("assets/fonts/l.ttf", 40)
    except:
        font = pygame.font.SysFont("Arial", 40)

    credits = [
        "制作团队：shikun666",
        "演员:",
        "银骑士(Silver Knight)：史坤",
        "哥布林：哥布坤",
        "骷髅：尸坤",
        "蘑菇人：食坤",
        "",
        "Thank You For Playing"
    ]

    # 播放一次，不循环
    #pygame.mixer.music.load("assets/audio/end_bgm.mp3")
    #pygame.mixer.music.play(0)  # 只播放一次，不循环

    y = screen.get_height()
    speed = 1
    running = True
    stopped = False
    stop_y = (screen.get_height() - len(credits) * 50) // 2

    while running:
        screen.fill((0, 0, 0))
        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                pygame.mixer.music.stop()
                pygame.quit()
                sys.exit()
            elif event.type in (pygame.KEYDOWN, pygame.MOUSEBUTTONDOWN):
                pygame.mixer.music.stop()
                running = False

        if not stopped:
            y -= speed
            if y <= stop_y:
                y = stop_y
                stopped = True

        for i, line in enumerate(credits):
            text_surface = font.render(line, True, (255, 255, 255))
            text_rect = text_surface.get_rect()
            text_rect.centerx = screen.get_width() // 2
            text_rect.y = y + i * 50
            screen.blit(text_surface, text_rect)

        if stopped and not pygame.mixer.music.get_busy():
            running = False

        pygame.display.flip()
        clock.tick(60)

    pygame.mixer.music.stop()




while True:
    for event in pygame.event.get():
        if event.type == pygame.QUIT:
            pygame.quit()
            sys.exit()

        elif event.type == pygame.KEYDOWN:
            if current_stage_id > 0 and event.key == settings.KEY_ATTACK:
                player.attack()

            keys = pygame.key.get_pressed()
            if (keys[pygame.K_LCTRL] or keys[pygame.K_RCTRL]) and event.key == pygame.K_d:
                player.debug_mode = not player.debug_mode
                print(f"Debug mode {'enabled' if player.debug_mode else 'disabled'}")

        elif event.type == pygame.MOUSEBUTTONDOWN and current_stage_id == 0:
            result = stage.handle_click(event.pos)
            if result == "start":
                fade_out(screen, duration=1000)
                current_stage_id = 1
                stage = Stage(current_stage_id)
                player.rect.x = 50
                player.rect.y = 400

            elif result == "select":
                stage.menu_mode = "select"

            elif result == "quit":
                pygame.quit()
                sys.exit()

            elif result == "back":
                stage.menu_mode = "main"

            elif isinstance(result, int):
                current_stage_id = result
                stage = Stage(current_stage_id)
                player.rect.x = 50
                player.rect.y = 400

    # 播放鸣谢界面时不加载地图，避免报错
    if current_stage_id == -1:
        fade_out(screen, duration=1000)  # 先淡出
        play_credits(screen, clock)
        current_stage_id = 0
        stage = Stage(current_stage_id)
        player.rect.x = 50
        player.rect.y = 400
        continue

    keys = pygame.key.get_pressed()

    if current_stage_id > 0:
        player.update(keys, stage.platforms)
        stage.update(1/60, player)

        for enemy in stage.enemies:
            player.check_attack_hit(enemy)

        target_camera_x = player.rect.x - WIDTH // 3
        max_camera_x = max(0, stage.map_original_width - WIDTH)
        camera_x = max(0, min(target_camera_x, max_camera_x))

    else:
        camera_x = 0

    # 通关检测，切换到鸣谢状态
    if current_stage_id > 0 and stage.is_cleared(player):
        if current_stage_id == 1:
            current_stage_id = 2  # stage1结束切换到stage2
            stage = Stage(current_stage_id)
            player.rect.x = 0
            player.rect.y = 435
        elif current_stage_id == 2:
            current_stage_id = -1  # stage2结束播放谢幕表

    screen.fill((255, 255, 255))

    stage.draw(screen, camera_x, debug_mode=player.debug_mode)

    if current_stage_id > 0:
        player.draw(screen, camera_x)
        player.draw_health(screen)

        if player.debug_mode:
            pygame.draw.rect(screen, (0, 255, 0), player.get_hitbox().move(-camera_x, 0), 2)
            if player.attack_rect:
                pygame.draw.rect(screen, (255, 0, 0), player.attack_rect.move(-camera_x, 0), 2)

    # 新增：处理设置面板音量滑块拖动
    mouse_pos = pygame.mouse.get_pos()
    mouse_pressed = pygame.mouse.get_pressed()
    stage.handle_volume_drag(mouse_pos, mouse_pressed)

    pygame.display.flip()
    clock.tick(60)
