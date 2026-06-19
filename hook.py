import math
import pygame
from settings import SCREEN_WIDTH, SCREEN_HEIGHT


class Hook:
    def __init__(self, x, y, length=100):
        self.anchor_x = x
        self.anchor_y = y
        self.length = length
        self.current_length = length
        self.min_length = 80

        self.angle = 0
        self.angle_speed = 0.02
        self.max_angle = 1.57
        self.direction = 1

        self.is_extending = False
        self.is_retracting = False
        self.extend_speed = 6
        self.retract_speed = 8

        self.carrying_stone = None
        self.just_finished = False
        self.judged_this_cast = False

        self.base_angle_speed = 0.02
        self.base_extend_speed = 6
        self.base_retract_speed = 8

        self.speed_multiplier = 1.0

    def set_radical(self, radical):
        self.current_radical = radical

    def get_radical(self):
        return self.current_radical

    def start_extend(self):
        if not self.is_extending and not self.is_retracting and self.carrying_stone is None:
            self.is_extending = True
            self.judged_this_cast = False
            self.just_finished = False

    def set_speed_multiplier(self, multiplier):
        self.speed_multiplier = multiplier
        self.angle_speed = self.base_angle_speed * multiplier
        self.extend_speed = self.base_extend_speed * multiplier
        self.retract_speed = self.base_retract_speed * multiplier

    def reset_speed(self):
        self.speed_multiplier = 1.0
        self.angle_speed = self.base_angle_speed
        self.extend_speed = self.base_extend_speed
        self.retract_speed = self.base_retract_speed

    def update(self, stone_manager=None):
        if self.is_extending:
            self.current_length += self.extend_speed

            tip_x, tip_y = self.get_tip_position()

            if tip_y >= SCREEN_HEIGHT - 10:
                self.is_extending = False
                self.is_retracting = True
                return

            if tip_x <= 5:
                self.is_extending = False
                self.is_retracting = True
                return

            if tip_x >= SCREEN_WIDTH - 5:
                self.is_extending = False
                self.is_retracting = True
                return

            if stone_manager:
                for stone in stone_manager.get_stones():
                    if stone.is_hooked:
                        continue
                    if self.check_collision(tip_x, tip_y, stone):
                        stone.set_hooked(True)
                        self.carrying_stone = stone
                        self.is_extending = False
                        self.is_retracting = True
                        return

        elif self.is_retracting:
            self.current_length -= self.retract_speed

            if self.carrying_stone:
                tip_x, tip_y = self.get_tip_position()
                self.carrying_stone.rect.centerx = int(tip_x)
                self.carrying_stone.rect.centery = int(tip_y)

            if self.current_length <= self.min_length:
                self.current_length = self.min_length
                self.is_retracting = False

                if not self.judged_this_cast:
                    self.judged_this_cast = True
                    self.just_finished = True
                    if self.carrying_stone:
                        stone = self.carrying_stone
                        self.carrying_stone = None
                        return stone
                    else:
                        return None
                else:
                    return None

        else:
            self.just_finished = False
            self.angle += self.angle_speed * self.direction
            if self.angle >= self.max_angle:
                self.direction = -1
            elif self.angle <= -self.max_angle:
                self.direction = 1

        return None

    def check_collision(self, tip_x, tip_y, stone):
        return stone.get_rect().collidepoint(tip_x, tip_y)

    def get_tip_position(self):
        tip_x = self.anchor_x + self.current_length * math.sin(self.angle)
        tip_y = self.anchor_y + self.current_length * math.cos(self.angle)
        return tip_x, tip_y

    def draw(self, screen, color, font_medium, hook_text=None):
        if self.carrying_stone:
            self.carrying_stone.draw(screen, font_medium)

        tip_x, tip_y = self.get_tip_position()
        pygame.draw.line(
            screen, color,
            (self.anchor_x, self.anchor_y),
            (int(tip_x), int(tip_y)),
            3
        )
        pygame.draw.circle(
            screen, color,
            (int(tip_x), int(tip_y)),
            8
        )

        # 显示钩子文本（偏旁或诗句）
        if hook_text:
            text_surface = font_medium.render(hook_text, True, (200, 50, 50))
            text_rect = text_surface.get_rect(center=(self.anchor_x, self.anchor_y - 40))
            # 背景框自适应宽度
            bg_rect = pygame.Rect(
                text_rect.x - 10,
                text_rect.y - 5,
                text_rect.width + 20,
                text_rect.height + 10
            )
            pygame.draw.rect(screen, (245, 235, 210), bg_rect, border_radius=4)
            pygame.draw.rect(screen, (200, 50, 50), bg_rect, 2, border_radius=4)
            screen.blit(text_surface, text_rect)

    def is_moving(self):
        return self.is_extending or self.is_retracting

    def has_just_finished(self):
        return self.just_finished

    def reset(self):
        self.current_length = self.min_length
        self.angle = 0
        self.direction = 1
        self.is_extending = False
        self.is_retracting = False
        self.carrying_stone = None
        self.just_finished = False
        self.judged_this_cast = False
        self.reset_speed()