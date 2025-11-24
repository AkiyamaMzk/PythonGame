import pygame
import pytmx
import json
from enemy import Goblin, Skeleton,Mushroom
import settings
import math

def load_tile(path, x, y, width, height):
    tileset = pygame.image.load(path).convert_alpha()
    tile_rect = pygame.Rect(x, y, width, height)
    return tileset.subsurface(tile_rect)

def draw_rotated_rect(surface, rect, angle, color, width=2):
    temp_surf = pygame.Surface((rect.width, rect.height), pygame.SRCALPHA)
    pygame.draw.rect(temp_surf, color, pygame.Rect(0, 0, rect.width, rect.height), width)
    rotated_surf = pygame.transform.rotate(temp_surf, -angle)
    rotated_rect = rotated_surf.get_rect(center=rect.center)
    surface.blit(rotated_surf, rotated_rect.topleft)

class Stage:
    current_bgm = None

    def __init__(self, stage_id):
        self.stage_id = stage_id
        self.platforms = []
        self.platform_objects = []  # 不再从 TMX 中加载，仅用于绘制辅助
        self.stage_buttons = []
        self.menu_mode = "main" if stage_id == 0 else None
        self.tmx_data = None
        self.map_original_width = 0
        self.map_original_height = 0

        # 设置面板状态，音量
        self.settings_open = False
        self.volume = 1.0  # 初始最大音量

        # 加载自定义字体
        try:
            self.custom_font = pygame.font.Font("assets/fonts/l.ttf", 36)
            self.custom_font_small = pygame.font.Font("assets/fonts/l.ttf", 28)
        except Exception:
            self.custom_font = pygame.font.SysFont("arial", 36)
            self.custom_font_small = pygame.font.SysFont("arial", 28)

        if self.stage_id == 0:
            self.menu_background = pygame.image.load("assets/images/menu_background.png").convert()
            self.menu_background = pygame.transform.scale(self.menu_background, (1400, 808))
            if Stage.current_bgm != "menu":
                pygame.mixer.music.load("assets/audio/menu_music.mp3")
                pygame.mixer.music.play(-1)
                pygame.mixer.music.set_volume(self.volume)
                Stage.current_bgm = "menu"
        else:
            self.load_tmx_map()
            self.load_platforms_from_json()
            self.background = self.get_background_from_tmx()
            self.bg_width = self.background.get_width()
            self.bg_height = self.background.get_height()

            if Stage.current_bgm != f"stage{stage_id}":
                pygame.mixer.music.stop()
                if self.stage_id == 2:
                    pygame.mixer.music.load("assets/audio/stage2.mp3")
                else:
                    pygame.mixer.music.load("assets/audio/stage_music.mp3")
                pygame.mixer.music.play(-1)
                pygame.mixer.music.set_volume(self.volume)
                Stage.current_bgm = f"stage{stage_id}"

    def load_tmx_map(self):
        try:
            self.tmx_data = pytmx.load_pygame(f"stages/stage{self.stage_id}.tmx", pixelalpha=True)
            self.map_original_width = self.tmx_data.width * self.tmx_data.tilewidth
            self.map_original_height = self.tmx_data.height * self.tmx_data.tileheight
        except Exception as e:
            print(f"加载地图 {self.stage_id} 时出错: {e}")
            self.map_original_width = 2000
            self.map_original_height = 808

    def load_platforms_from_json(self):
        try:
            with open(f"stages/stage{self.stage_id}.json", "r", encoding="utf-8") as f:
                data = json.load(f)
                self.enemies = pygame.sprite.Group()

                for item in data:
                    if item.get("type") == "platform":
                        rect = pygame.Rect(item["x"], item["y"], item["width"], item["height"])
                        self.platforms.append(rect)

                    elif item.get("type") == "goblin":
                        self.enemies.add(Goblin(item["x"], item["y"]))

                    elif item.get("type") == "skeleton":
                        self.enemies.add(Skeleton(item["x"], item["y"]))

                    elif item.get("type") == "mushroom":
                        self.enemies.add(Mushroom(item["x"], item["y"]))

        except Exception as e:
            print(f"加载平台/敌人数据失败: {e}")
            self.platforms = [pygame.Rect(0, 400, 2000, 50)]

    def get_background_from_tmx(self):
        background = pygame.Surface(
            (self.tmx_data.width * self.tmx_data.tilewidth,
             self.tmx_data.height * self.tmx_data.tileheight)
        )
        for layer in self.tmx_data.visible_layers:
            if isinstance(layer, pytmx.TiledTileLayer):
                alpha = int(layer.opacity * 255)
                offset_x = getattr(layer, "offsetx", 0)
                offset_y = getattr(layer, "offsety", 0)
                for x, y, gid in layer:
                    tile = self.tmx_data.get_tile_image_by_gid(gid)
                    if tile:
                        if alpha < 255:
                            tile = tile.copy()
                            tile.set_alpha(alpha)
                        background.blit(
                            tile,
                            (x * self.tmx_data.tilewidth + offset_x,
                             y * self.tmx_data.tileheight + offset_y)
                        )
        return background

    def draw(self, screen, camera_x, debug_mode=False):
        if self.stage_id == 0:
            screen.blit(self.menu_background, (0, 0))
            mouse_pos = pygame.mouse.get_pos()

            # 标题
            font_size = 64
            custom_font = pygame.font.Font("assets/fonts/l.ttf", font_size)
            title_surface = custom_font.render("Silver Knight Legend", True, (255, 255, 255))
            screen.blit(title_surface, title_surface.get_rect(center=(400, 160)))

            # 绘制右上角“设置”按钮
            settings_surf = self.custom_font.render("设置", True, (255, 255, 255))
            self.settings_button_rect = settings_surf.get_rect(topright=(1400 - 20, 20))
            screen.blit(settings_surf, self.settings_button_rect)

            if self.settings_open:
                self.draw_settings_panel(screen)
            else:
                # 菜单按钮
                self.stage_buttons.clear()
                font = pygame.font.SysFont(None, 48)
                x_offset = 120
                y_start = 300
                if self.menu_mode == "main":
                    options = [("Start Game", "start"), ("Level Select", "select"), ("Quit", "quit")]
                    for i, (text, action) in enumerate(options):
                        surf = font.render(text, True, (255, 255, 255))
                        rect = surf.get_rect(topleft=(x_offset + 40, y_start + i * 120))
                        button_rect = rect.inflate(40, 20)
                        is_hover = button_rect.collidepoint(mouse_pos)
                        color = (160, 160, 160) if is_hover else (100, 100, 100)
                        pygame.draw.rect(screen, color, button_rect, border_radius=10)
                        screen.blit(surf, rect)
                        self.stage_buttons.append((button_rect, action))
                elif self.menu_mode == "select":
                    for i in range(1, 4):
                        surf = font.render(f"Stage {i}", True, (255, 255, 255))
                        rect = surf.get_rect(topleft=(x_offset + 20, y_start + (i - 1) * 80))
                        button_rect = rect.inflate(40, 20)
                        is_hover = button_rect.collidepoint(mouse_pos)
                        color = (160, 160, 160) if is_hover else (100, 100, 100)
                        pygame.draw.rect(screen, color, button_rect, border_radius=10)
                        screen.blit(surf, rect)
                        self.stage_buttons.append((button_rect, i))
                    back_surf = font.render("Back", True, (255, 255, 255))
                    back_rect = back_surf.get_rect(topleft=(x_offset + 20, 600))
                    back_button = back_rect.inflate(40, 20)
                    is_hover = back_button.collidepoint(mouse_pos)
                    color = (160, 160, 160) if is_hover else (100, 100, 100)
                    pygame.draw.rect(screen, color, back_button, border_radius=10)
                    screen.blit(back_surf, back_rect)
                    self.stage_buttons.append((back_button, "back"))

        else:
            screen_width, screen_height = screen.get_size()
            scale = screen_height / self.map_original_height if self.map_original_height > 0 else 1
            self.scale_factor = scale

            scaled_width = int(self.map_original_width * scale)
            scaled_bg = pygame.transform.smoothscale(self.background, (scaled_width, screen_height))
            scaled_camera_x = int(camera_x * scale)

            screen.blit(scaled_bg, (-scaled_camera_x, 0))

            '''
            if debug_mode:
                for rect in self.platforms:
                    scaled_rect = pygame.Rect(
                        int(rect.x * scale) - scaled_camera_x,
                        int(rect.y * scale),
                        int(rect.width * scale),
                        int(rect.height * scale)
                    )
                    pygame.draw.rect(screen, (0, 255, 0), scaled_rect, 2)
            '''

            for enemy in self.enemies:
                if hasattr(enemy, "draw_scaled"):
                    enemy.draw_scaled(screen, camera_x, scale, debug=debug_mode)
                else:
                    enemy.draw(screen, camera_x, debug=debug_mode)

    def draw_settings_panel(self, screen):
        panel_rect = pygame.Rect(1100, 100, 280, 400)
        pygame.draw.rect(screen, (30, 30, 30), panel_rect)
        pygame.draw.rect(screen, (255, 255, 255), panel_rect, 3)

        title_surf = self.custom_font.render("设置面板", True, (255, 255, 255))
        screen.blit(title_surf, (panel_rect.x + 20, panel_rect.y + 20))

        vol_text = self.custom_font_small.render("音量调节", True, (255, 255, 255))
        screen.blit(vol_text, (panel_rect.x + 20, panel_rect.y + 80))

        # 显示音量百分比
        vol_percent = int(self.volume * 100)
        vol_val_surf = self.custom_font_small.render(f"{vol_percent}%", True, (255, 255, 255))
        screen.blit(vol_val_surf, (panel_rect.x + 200, panel_rect.y + 80))

        # 音量滑条背景
        slider_bg = pygame.Rect(panel_rect.x + 20, panel_rect.y + 120, 240, 10)
        pygame.draw.rect(screen, (80, 80, 80), slider_bg)

        # 滑条滑块
        slider_pos = panel_rect.x + 20 + int(self.volume * 240)
        slider_handle = pygame.Rect(slider_pos - 5, panel_rect.y + 115, 10, 20)
        pygame.draw.rect(screen, (200, 200, 200), slider_handle)


        # 关闭按钮
        close_surf = self.custom_font_small.render("关闭设置", True, (255, 255, 255))
        self.close_button_rect = close_surf.get_rect(topleft=(panel_rect.x + 20, panel_rect.y + 350))
        screen.blit(close_surf, self.close_button_rect)

    def update(self, dt, player):
        for enemy in self.enemies:
            enemy.update(player)

    def handle_click(self, pos):
        if self.stage_id == 0:
            # 点击右上角设置按钮
            if hasattr(self, "settings_button_rect") and self.settings_button_rect.collidepoint(pos):
                self.settings_open = not self.settings_open
                return None

            # 设置面板关闭按钮
            if self.settings_open and hasattr(self, "close_button_rect") and self.close_button_rect.collidepoint(pos):
                self.settings_open = False
                return None

            # 只有设置面板关闭时才响应菜单按钮点击
            if not self.settings_open:
                for rect, action in self.stage_buttons:
                    if rect.collidepoint(pos):
                        return action
        return None

    def handle_volume_drag(self, mouse_pos, mouse_pressed):
        if not self.settings_open:
            return
        # 音量滑条区域
        slider_rect = pygame.Rect(1120, 220, 240, 10)
        if mouse_pressed[0] and slider_rect.collidepoint(mouse_pos):
            new_volume = (mouse_pos[0] - slider_rect.x) / slider_rect.width
            new_volume = max(0.0, min(1.0, new_volume))
            self.volume = new_volume
            pygame.mixer.music.set_volume(new_volume)

    def is_cleared(self, player):
        return player.rect.x > self.map_original_width + 250
