import pygame
import settings

class Player:
    def __init__(self, x, y):
        self.state = 'idle'  # 设置默认初始状态
        self.facing = 1  # 1 表示面向右，-1 表示面向左

        self.scale = 1.6
        self.frame_width_original = 72
        self.frame_height_original = 80
        self.frame_width_scaled = int(self.frame_width_original * self.scale)
        self.frame_height_scaled = int(self.frame_height_original * self.scale)

        self.rect = pygame.Rect(x, y, self.frame_width_scaled, self.frame_height_scaled)

        # 各动作的贴图缩放比例（仅用于显示）
        self.idle_scale = 1.6
        self.walk_scale = 1.6
        self.attack1_scale = 1.6
        self.attack2_scale = 1.6
        self.attack3_scale = 1.6

        # 受击判定框偏移和尺寸，初始为角色本体尺寸
        self.hitbox_offset = pygame.Vector2(0, 0)
        self.hitbox_size = pygame.Vector2(self.frame_width_scaled, self.frame_height_scaled)

        self.running = False

        self.velocity_y = 0
        self.on_ground = False
        self.speed = 5
        self.jump_power = -9
        self.gravity = 0.6
        self.facing_right = True
        self.base_speed = 3  # 正常行走速度
        self.run_speed = 6  # 跑步速度（建议略高于 base_speed）

        # 加载不同动作的帧动画
        self.idle_frames = self.load_frames("assets/images/Idle.png", 4, custom_scale=self.idle_scale)
        self.walk_frames = self.load_frames("assets/images/Walk.png", 8, custom_scale=self.walk_scale)
        self.jump_scale = 1.6
        self.jump_frames = self.load_frames("assets/images/Jump.png", 6, custom_scale=self.jump_scale)
        self.jump_frame_delay = 8  # 动画帧切换间隔（可调）
        self.run_attack_scale = 1.6
        self.run_attack_frames = self.load_frames("assets/images/Run+Attack.png", 6, custom_scale=self.run_attack_scale)
        self.run_attack_frame_delay = 6  # 动画速度，可调

        self.hurt_scale = 1.6  # 受伤动画缩放比例（可自定义）
        self.hurt_frames = self.load_frames("assets/images/Hurt.png", 2, custom_scale=self.hurt_scale)
        self.hurt_frame_delay = 10  # 受伤动画帧切换间隔（可根据需要调整）

        attack_frame_widths = [72, 72, 72, 72, 142]
        attack2_frame_widths = [86, 86, 172, 86]
        attack3_frame_widths = [120, 120, 120, 120]
        self.attack_frames = [
            self.load_frames_varied_width("assets/images/Attack1.png", attack_frame_widths,
                                          custom_scale=self.attack1_scale),
            self.load_frames_varied_width("assets/images/Attack2.png", attack2_frame_widths,
                                          custom_scale=self.attack2_scale),
            self.load_frames_varied_width("assets/images/Attack3.png", attack3_frame_widths,
                                          custom_scale=self.attack3_scale)
        ]

        self.current_frames = self.idle_frames
        self.frame_index = 0
        self.frame_timer = 0
        #self.frame_delay = 22
        self.idle_frame_delay = 22  #动画播放速度
        self.walk_frame_delay = 10
        self.run_frame_delay = 8

        self.attack_frame_delay = 8

        self.attack_cooldown = 0
        self.attack_delay = 20
        self.attack_delay_counter = self.attack_delay
        self.attacking = False
        self.attack_rect = None
        self.attack_phase = 0
        self.attack_phases_count = 2
        self.attack_buffered = False

        self.debug_mode = False

        self.attack_hitboxes = {
            0: (int(self.frame_width_scaled * 0.7), int(self.frame_height_scaled * 0),
                int(self.frame_width_scaled * 1.2), int(self.frame_height_scaled * 1)),
            1: (int(self.frame_width_scaled * 0.9), int(self.frame_height_scaled * 0),
                int(self.frame_width_scaled * 1.2), int(self.frame_height_scaled * 1.0)),
            2: (int(self.frame_width_scaled * 0.9), int(self.frame_height_scaled * 0.5),
                int(self.frame_width_scaled * 0.8), int(self.frame_height_scaled * 0.3)),
        }
        self.run_attack_hitboxes = {
            0: (int(self.frame_width_scaled * 0.8), int(self.frame_height_scaled * 0),
                int(self.frame_width_scaled * 0.4), int(self.frame_height_scaled * 1)),
           # 1: (int(self.frame_width_scaled * 0.85), int(self.frame_height_scaled * 0),
            #    int(self.frame_width_scaled * 1.4), int(self.frame_height_scaled * 1.0)),
            # 依次定义每帧判定框
        }
        self.run_attack_hitbox_active_frames = {
            0: [3, 4],  # 比如第3,4帧判定框生效
        }

        self.hurtbox_shapes = {
            0: (int(self.frame_width_scaled * 0.25),int(self.frame_height_scaled * 0.2),
                int(self.frame_width_scaled*0.5) , int(self.frame_height_scaled*0.8)),
            1: (int(self.frame_width_scaled * 0.45), int(self.frame_height_scaled * 0.2),
                int(self.frame_width_scaled * 0.5), int(self.frame_height_scaled * 0.8)),
            2: (int(self.frame_width_scaled * 0.5), int(self.frame_height_scaled * 0.22),
                int(self.frame_width_scaled * 0.5), int(self.frame_height_scaled * 0.78)),
        }

        self.attack_hitbox_active_frames = {
            0: [4],  # 第1个攻击动作，在第4帧判定框生效
            1: [2, 3],  # 第2个攻击动作，在第3和第4帧生效
        #    2: [3],  # 第3个攻击动作，在第2帧生效
        }

        self.last_state = 'idle'

        self.run_scale = 1.6  # 跑步动画缩放比例
        self.run_frames = self.load_frames("assets/images/Run.png", 7, custom_scale=self.run_scale)
        self.run_frame_delay = 4
        self.airborne_speed = 0  # 空中惯性速度

        self.stop_run_after_attack = False

        self.sliding = False  # 是否处于滑行状态
        self.slide_timer = 0  # 滑行计时器
        self.slide_duration = 15  # 滑行持续时间（帧数，可调整）
        self.slide_speed = 4  # 滑行速度（向前移动速度）

        self.hurt_duration = 10  # 受伤持续帧数，大约0.5秒（60FPS）
        self.hurt_timer = 0
        self.hurt_knockback = 5  # 击退速度（方向由facing控制）
        self.velocity_x = -self.hurt_knockback * (1 if self.facing_right else -1) #

        #self.velocity_x = 0  # 水平速度

        # 血量相关
        self.max_health = 3
        self.health = 3

        # 角色头像图标，用于血量显示
        self.head_icon = pygame.image.load("assets/images/Head.png").convert_alpha()
        self.head_icon = pygame.transform.scale(self.head_icon, (72, 72))



    def set_hitbox(self, offset_x, offset_y, width, height):
        if not self.facing_right:
            offset_x = self.frame_width_scaled - offset_x - width
        self.hitbox_offset = pygame.Vector2(offset_x, offset_y)
        self.hitbox_size = pygame.Vector2(width, height)

    def get_hitbox(self):
        return pygame.Rect(
            self.rect.x + self.hitbox_offset.x,
            self.rect.y + self.hitbox_offset.y,
            self.hitbox_size.x,
            self.hitbox_size.y
        )

    def load_frames(self, path, count, custom_scale=None):
        sheet = pygame.image.load(path).convert_alpha()
        frame_width = sheet.get_width() // count
        frame_height = sheet.get_height()
        frames = []
        for i in range(count):
            frame = sheet.subsurface(pygame.Rect(i * frame_width, 0, frame_width, frame_height))
            scale = custom_scale if custom_scale else self.scale
            scaled_w = int(frame_width * scale)
            scaled_h = int(frame_height * scale)
            frame = pygame.transform.scale(frame, (scaled_w, scaled_h))
            frames.append(frame)
        return frames

    def load_frames_varied_width(self, path, widths, custom_scale=None):
        sheet = pygame.image.load(path).convert_alpha()
        frame_height = sheet.get_height()
        frames = []
        x = 0
        for w in widths:
            if x + w > sheet.get_width():
                break
            frame = sheet.subsurface(pygame.Rect(x, 0, w, frame_height))
            scale = custom_scale if custom_scale else self.scale
            scaled_w = int(w * scale)
            scaled_h = int(frame_height * scale)
            frame = pygame.transform.scale(frame, (scaled_w, scaled_h))
            frames.append(frame)
            x += w
        return frames

    def update(self, keys, platforms):
        #print(self.on_ground,self.running,self.attacking)


        """更新角色状态、位置与判定框"""
        # 新增：受伤状态优先判断（示例，需要你在合适时机触发受伤状态）
        if self.state == 'hurt':
            if self.hurt_timer > 0:
                self.hurt_timer -= 1

                # 受伤动画播放
                self.current_frames = self.hurt_frames
                self.frame_timer += 1
                if self.frame_timer >= self.hurt_frame_delay:
                    self.frame_timer = 0
                    self.frame_index = (self.frame_index + 1) % len(self.hurt_frames)

                # 受伤滑动
                self.rect.x += self.velocity_x
            else:
                self.state = 'idle'
                self.velocity_x = 0
                self.current_frames = self.get_frames_by_state('idle')
                self.frame_index = 0
            return

            # 现有状态切换逻辑...
        # 处理跳跃（仅在跑步状态下允许跳跃）
        elif not self.attacking:
            self.running = keys[settings.KEY_RUN]

        # 跳跃处理（仅允许在跑步状态起跳，并重置跳跃动画）
        if keys[settings.KEY_JUMP] and self.on_ground and not self.attacking and self.running:
            #print(1)
            self.velocity_y = -9  # 起跳速度
            self.on_ground = False
            self.state = 'jump'
            self.current_frames = self.get_frames_by_state('jump')
            self.frame_index = 0
            self.frame_timer = 0
            self.last_state = 'jump'


        # 处理跑步攻击期间移动
        if self.attacking and self.state == 'run_attack':
            # 仍向前滑动（非用户输入控制），模拟冲刺攻击的惯性
            self.rect.x += self.run_speed if self.facing_right else -self.run_speed
            self.airborne_speed = self.run_speed if self.facing_right else -self.run_speed

        else:
            # 普通移动速度判定
            move_speed = self.run_speed if self.running else self.base_speed

        # 移动控制（仅在非攻击或非跑步攻击时允许）
        # 禁止任何攻击期间的主动移动
        if not self.attacking:
            if self.on_ground:
                if keys[settings.KEY_LEFT]:
                    self.rect.x -= move_speed
                    self.facing_right = False
                    self.airborne_speed = -move_speed
                elif keys[settings.KEY_RIGHT]:
                    self.rect.x += move_speed
                    self.facing_right = True
                    self.airborne_speed = move_speed
                else:
                    self.airborne_speed = 0
            else:
                # 空中移动：仅使用跳跃前速度，不响应新按键
                self.rect.x += self.airborne_speed
        else:
            # 攻击中仅允许冲刺惯性滑动（已在前方处理）
            self.airborne_speed = 0

        # 状态判断
        if self.attacking:
            if self.running and self.on_ground:
                self.state = 'run_attack'
            else:
                self.state = 'attack'
        elif not self.on_ground:
            self.state = 'jump'
        elif keys[settings.KEY_LEFT] or keys[settings.KEY_RIGHT]:
            self.state = 'run' if self.running else 'walk'
        else:
            self.state = 'idle'

        # 重力应用
        self.velocity_y += self.gravity
        self.rect.y += self.velocity_y

        # 碰撞检测
        self.on_ground = False
        for platform in platforms:
            if self.rect.colliderect(platform):
                if self.velocity_y >= 0 and abs(self.rect.bottom - platform.top) <= 10:
                    self.rect.bottom = platform.top
                    self.velocity_y = 0
                    self.on_ground = True
                    break
                elif self.velocity_y < 0 and self.rect.top >= platform.bottom:
                    self.rect.top = platform.bottom
                    self.velocity_y = 0

        # 攻击判定框激活
        if self.attacking:
            if self.state == 'run_attack':
                active_frames = self.run_attack_hitbox_active_frames.get(0, [])
                if self.frame_index in active_frames:
                    ox, oy, w, h = self.run_attack_hitboxes.get(0, (0, 0, 0, 0))
                    attack_x = self.rect.x + ox if self.facing_right else self.rect.x + (
                            self.frame_width_scaled - ox - w)
                    self.attack_rect = pygame.Rect(attack_x, self.rect.y + oy, w, h)
                else:
                    self.attack_rect = None
            else:
                active_frames = self.attack_hitbox_active_frames.get(self.attack_phase, [])
                if self.frame_index in active_frames:
                    ox, oy, w, h = self.attack_hitboxes[self.attack_phase]
                    attack_x = self.rect.x + ox if self.facing_right else self.rect.x + (
                            self.frame_width_scaled - ox - w)
                    self.attack_rect = pygame.Rect(attack_x, self.rect.y + oy, w, h)
                else:
                    self.attack_rect = None
        else:
            self.attack_rect = None

        # 受击判定框设置
        if self.attacking:
            ox, oy, w, h = self.hurtbox_shapes.get(self.attack_phase,
                                                   (0, 0, self.frame_width_scaled, self.frame_height_scaled))
            self.set_hitbox(ox, oy, w, h)
        else:
            self.set_hitbox(
                int(self.frame_width_scaled * 0.2),
                int(self.frame_height_scaled * 0.2),
                int(self.frame_width_scaled * 0.5),
                int(self.frame_height_scaled * 0.8)
            )

        # 跳跃状态优先处理，避免被覆盖
        if not self.on_ground and self.state != 'jump':
            self.state = 'jump'
            self.current_frames = self.get_frames_by_state('jump')
            self.frame_index = 0
            self.frame_timer = 0
            self.last_state = 'jump'

        # 状态切换更新帧组（排除跳跃）
        elif self.state != self.last_state:
            self.current_frames = self.get_frames_by_state(self.state)
            if self.frame_index >= len(self.current_frames):
                self.frame_index = 0
            self.frame_timer = 0
            self.last_state = self.state

        # 动画帧计时
        self.frame_timer += 1
        if self.state == 'idle':
            delay = self.idle_frame_delay * 2
        elif self.state == 'attack':
            delay = self.attack_frame_delay
        elif self.state == 'run_attack':
            delay = self.run_attack_frame_delay
        elif self.state == 'run':
            delay = self.run_frame_delay
        elif self.state == 'jump':
            delay = self.jump_frame_delay
        else:
            delay = self.walk_frame_delay

        if self.frame_timer >= delay:
            self.frame_timer = 0
            self.frame_index += 1


            if self.frame_index >= len(self.current_frames):
                if self.state == 'hurt':
                    # 受伤动画播放完毕，恢复idle状态
                    self.state = 'idle'
                    self.current_frames = self.get_frames_by_state('idle')
                    self.frame_index = 0

                elif self.state == 'attack':
                    if self.attack_buffered and self.attack_phase < self.attack_phases_count - 1:
                        self.attack_phase += 1
                        self.attack_buffered = False
                        self.attacking = True
                        self.current_frames = self.get_frames_by_state('attack')
                        self.frame_index = 0
                    else:
                        self.attacking = False
                        if self.attack_phase == self.attack_phases_count - 1:
                            self.attack_cooldown = self.attack_delay
                        self.attack_phase = 0
                        self.state = 'idle'
                        self.current_frames = self.get_frames_by_state('idle')
                        self.frame_index = 0
                elif self.state == 'run_attack':
                    # 跑步攻击动画播放完毕后，结束攻击状态并切换到idle
                    self.attacking = False
                    self.attack_cooldown = self.attack_delay
                    self.sliding = True
                    self.slide_timer = self.slide_duration
                    self.state = 'slide'  # 新增状态
                    self.current_frames = self.get_frames_by_state('slide')
                    self.frame_index = 0
                else:
                    self.frame_index = 0

        # 攻击冷却计时
        if self.attack_cooldown > 0:
            self.attack_cooldown -= 1

    def get_frames_by_state(self, state):
        if state == 'idle':
            return self.idle_frames
        elif state == 'walk':
            return self.walk_frames
        elif state == 'run':
            return self.run_frames
        elif state == 'jump':
            return self.jump_frames
        elif state == 'attack':
            return self.attack_frames[self.attack_phase]
        elif state == 'run_attack':
            return self.run_attack_frames
        return self.idle_frames


    def attack(self):
        if not self.on_ground:
            return

        if self.attacking:
            self.attack_buffered = True
        elif self.attack_cooldown == 0:
            self.attacking = True
            self.attack_buffered = False
            self.frame_index = 0
            self.state = 'attack'

            if self.attack_phase == 0:
                self.current_frames = self.attack_frames
            '''
            elif self.attack_phase == 1:
                self.current_frames = self.attack2_frames
            elif self.attack_phase == 2:
                self.current_frames = self.attack3_frames
            '''
    def get_attack_rect(self):
        return self.attack_rect

    def hurt(self, damage=1):
        if self.state != 'hurt' and self.health > 0:
            self.health -= damage
            if self.health < 0:
                self.health = 0

            self.state = 'hurt'
            self.frame_index = 0
            self.frame_timer = 0
            self.hurt_timer = self.hurt_duration
            self.attacking = False
            # 击退方向
            self.velocity_x = -self.hurt_knockback * (1 if self.facing_right else -1)



    def draw(self, screen, camera_x, scale_x=1.0, scale_y=1.0, y_offset=0):
        if not self.current_frames or self.frame_index >= len(self.current_frames):
            return

        frame = self.current_frames[self.frame_index]
        frame_width = int(frame.get_width() * scale_x)
        frame_height = int(frame.get_height() * scale_y)

        # 判断是否需要翻转
        if self.facing_right:
            draw_x = round((self.rect.x - camera_x) * scale_x)
            flipped = False
        else:
            # 关键修复：保证翻转后右对齐角色宽度范围，避免跳动
            draw_x = round((self.rect.x - camera_x + self.frame_width_scaled - frame.get_width()) * scale_x)
            flipped = True

        draw_y = round((self.rect.bottom - frame_height - y_offset) * scale_y)

        # 缩放并翻转贴图
        scaled_frame = pygame.transform.scale(frame, (frame_width, frame_height))
        if flipped:
            scaled_frame = pygame.transform.flip(scaled_frame, True, False)

        # 绘制贴图
        screen.blit(scaled_frame, (draw_x, draw_y))

        # 调试绘制判定框
        if self.debug_mode:
            # 受击框
            hitbox = self.get_hitbox()
            debug_rect = pygame.Rect(
                round((hitbox.x - camera_x) * scale_x),
                round((hitbox.y - y_offset) * scale_y),
                round(hitbox.width * scale_x),
                round(hitbox.height * scale_y)
            )
            pygame.draw.rect(screen, (0, 0, 255), debug_rect, 2)

            # 攻击框
            if self.attack_rect:
                attack_draw_x = int((self.attack_rect.x - camera_x) * scale_x)
                attack_draw_y = int((self.attack_rect.y - y_offset) * scale_y)
                attack_draw_w = int(self.attack_rect.width * scale_x)
                attack_draw_h = int(self.attack_rect.height * scale_y)
                pygame.draw.rect(screen, (0, 0, 0), (attack_draw_x, attack_draw_y, attack_draw_w, attack_draw_h), 2)
                screen.blit(scaled_frame, (draw_x, draw_y))



    def draw_health(self, screen):
        spacing = 60  # 图标间距
        x_start = 20
        y_start = 20
        for i in range(self.health):
            x = x_start + i * spacing
            y = y_start
            screen.blit(self.head_icon, (x, y))


    def check_attack_hit(self, enemies):
        """
        enemies: 敌人列表或单个敌人
        """
        if not self.attacking or self.attack_rect is None:
            return  # 没在攻击或者攻击判定框不存在，不检测

        # 如果是单个敌人，把它放入列表方便统一处理
        if not isinstance(enemies, (list, tuple)):
            enemies = [enemies]

        for enemy in enemies:
            if enemy.alive and self.attack_rect.colliderect(enemy.get_hurtbox()):
                enemy.take_damage(1)  # 传入希望的伤害值