import pygame

def load_frames_from_sheet(path, frame_width, frame_height, frame_count):
    sheet = pygame.image.load(path).convert_alpha()
    frames = []
    for i in range(frame_count):
        frame = sheet.subsurface(pygame.Rect(i * frame_width, 0, frame_width, frame_height))
        frames.append(frame)
    return frames

class Goblin(pygame.sprite.Sprite):
    def __init__(self, x, y):
        super().__init__()
        self.animations = {
            "idle": load_frames_from_sheet("assets/images/enemy/Goblin/Idle.png", 150, 150, 4),
            "run": load_frames_from_sheet("assets/images/enemy/Goblin/Run.png", 150, 150, 8),
            "attack": load_frames_from_sheet("assets/images/enemy/Goblin/Attack.png", 150, 150, 8),
            "death": load_frames_from_sheet("assets/images/enemy/Goblin/Death.png", 150, 150, 4)
        }

        self.state = "run"
        self.frame_index = 0
        self.animation_timer = 0
        self.animation_speed = 0.15
        self.image = self.animations[self.state][self.frame_index]
        self.rect = self.image.get_rect(topleft=(x, y))

        self.direction = 1  # 1 向右，-1 向左
        self.start_x = x
        self.move_range = 150
        self.speed = 1.2

        self.attack_cooldown = 0
        self.attack_range = 70  # 攻击距离阈值（水平距离）

        self.alive = True
        self.health = 3
        self.attack_damage = 1

        # 攻击判定框大小和偏移（相对 self.rect）
        self.attack_box_offset = pygame.Vector2(-128, 86)
        self.attack_box_size = pygame.Vector2(64, 64)

        # 新增：受击判定框大小和偏移（相对 self.rect），可以根据需要调整
        self.hurtbox_offset = pygame.Vector2(90, 86)  # 左上角相对偏移
        self.hurtbox_size = pygame.Vector2(48, 64)    # 宽高

    def get_hurtbox(self):
        """返回受击判定框的pygame.Rect"""
        return pygame.Rect(
            self.rect.x + self.hurtbox_offset.x,
            self.rect.y + self.hurtbox_offset.y,
            self.hurtbox_size.x,
            self.hurtbox_size.y,
        )

    def take_damage(self, amount):
        if not self.alive:
            return
        self.health -= amount
        if self.health <= 0:
            self.alive = False
            self.state = "death"
            self.frame_index = 0
            self.animation_timer = 0

    def get_attack_rect(self):
        # 仅攻击状态且当前动画帧为2（第3帧）时返回攻击判定框，否则返回None
        if self.state == "attack" and self.frame_index in [6, 7]:
            if self.direction > 0:
                attack_rect = pygame.Rect(
                    self.rect.right + self.attack_box_offset.x,
                    self.rect.top + self.attack_box_offset.y,
                    self.attack_box_size.x,
                    self.attack_box_size.y
                )
            else:
                attack_rect = pygame.Rect(
                    self.rect.left - self.attack_box_offset.x - self.attack_box_size.x,
                    self.rect.top + self.attack_box_offset.y,
                    self.attack_box_size.x,
                    self.attack_box_size.y
                )
            return attack_rect
        else:
            return None

    def update(self, player):
        if not self.alive:
            # 死亡动画播放完毕后停止更新
            if self.frame_index < len(self.animations["death"]) - 1:
                self.animation_timer += self.animation_speed
                if self.animation_timer >= 1:
                    self.animation_timer = 0
                    self.frame_index += 1
                    self.image = self.animations["death"][self.frame_index]
            return

        dist_x = player.rect.centerx - self.rect.centerx
        dist_abs = abs(dist_x)

        if self.state == "attack":
            self.animation_timer += self.animation_speed
            if self.animation_timer >= 1:
                self.animation_timer = 0
                self.frame_index += 1
                if self.frame_index >= len(self.animations["attack"]):
                    self.state = "run"
                    self.frame_index = 0
                else:
                    self.image = self.animations["attack"][self.frame_index]

            attack_rect = self.get_attack_rect()
            if attack_rect and self.frame_index in [6, 7] and self.attack_cooldown == 0:
                if attack_rect.colliderect(player.rect):
                    player.hurt(self.attack_damage)
                self.attack_cooldown = 20

        else:
            if dist_abs < self.attack_range and self.attack_cooldown == 0:
                self.state = "attack"
                self.frame_index = 0
                self.animation_timer = 0
            else:
                self.state = "run"
                self.rect.x += self.direction * self.speed
                if abs(self.rect.x - self.start_x) > self.move_range:
                    self.direction *= -1

                self.direction = 1 if dist_x > 0 else -1

                self.animation_timer += self.animation_speed
                if self.animation_timer >= 1:
                    self.animation_timer = 0
                    self.frame_index = (self.frame_index + 1) % len(self.animations["run"])
                    self.image = self.animations["run"][self.frame_index]

        if self.attack_cooldown > 0:
            self.attack_cooldown -= 1

    def draw(self, screen, camera_x, scale=1.5, debug=False):
        flipped = pygame.transform.flip(self.image, self.direction < 0, False)
        scaled_image = pygame.transform.scale(flipped,
                                              (int(self.image.get_width() * scale),
                                               int(self.image.get_height() * scale)))
        screen.blit(scaled_image, (self.rect.x - camera_x, self.rect.y))

        if debug:
            # 画敌人矩形边框
            # pygame.draw.rect(screen, (255, 0, 0), self.rect.move(-camera_x, 0), 2)

            # 画攻击判定框，先判断是否为 None
            attack_rect = self.get_attack_rect()
            if attack_rect is not None:
                pygame.draw.rect(screen, (255, 0, 0), attack_rect.move(-camera_x, 0), 2)

            # 画受击判定框
            hurtbox = self.get_hurtbox()
            pygame.draw.rect(screen, (0, 255, 0), hurtbox.move(-camera_x, 0), 2)


class Skeleton(Goblin):
    def __init__(self, x, y):
        super().__init__(x, y)

        self.animations = {
            "idle": load_frames_from_sheet("assets/images/enemy/Skeleton/Idle.png", 150, 150, 4),
            "run": load_frames_from_sheet("assets/images/enemy/Skeleton/Walk.png", 150, 150, 4),  # 注意这里改成 Walk 和 4 帧
            "attack": load_frames_from_sheet("assets/images/enemy/Skeleton/Attack.png", 150, 150, 8),
            "death": load_frames_from_sheet("assets/images/enemy/Skeleton/Death.png", 150, 150, 4)
        }

        self.image = self.animations[self.state][self.frame_index]
        self.rect = self.image.get_rect(topleft=(x, y))


class Mushroom(Goblin):
    def __init__(self, x, y):
        super().__init__(x, y)

        self.animations = {
            "idle": load_frames_from_sheet("assets/images/enemy/Mushroom/Idle.png", 150, 150, 4),
            "run": load_frames_from_sheet("assets/images/enemy/Mushroom/Run.png", 150, 150, 8),  # 注意这里改成 Walk 和 4 帧
            "attack": load_frames_from_sheet("assets/images/enemy/Mushroom/Attack.png", 150, 150, 8),
            "death": load_frames_from_sheet("assets/images/enemy/Mushroom/Death.png", 150, 150, 4)
        }

        self.image = self.animations[self.state][self.frame_index]
        self.rect = self.image.get_rect(topleft=(x, y))