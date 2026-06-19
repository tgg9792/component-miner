import pygame
from settings import SCREEN_WIDTH, SCREEN_HEIGHT


class CharacterStatus:
    def __init__(self):
        self.max_hp = 5
        self.current_hp = 5
        self.miss_count = 0

        self.avatar_radius = 30
        self.hp_bar_width = 120
        self.hp_bar_height = 16

    def reset(self):
        self.current_hp = 5
        self.miss_count = 0

    def take_damage(self):
        self.miss_count += 1
        self.current_hp = max(0, self.max_hp - self.miss_count)
        return self.current_hp <= 0

    def heal(self, amount=1):
        self.current_hp = min(self.max_hp, self.current_hp + amount)

    def get_hp(self):
        return self.current_hp

    def get_max_hp(self):
        return self.max_hp

    def draw(self, screen, font_small, frozen=False):
        margin_left = 20
        margin_bottom = 20

        avatar_x = margin_left
        avatar_y = SCREEN_HEIGHT - margin_bottom - 50 - 70

        pygame.draw.circle(screen, (200, 190, 180), (avatar_x + self.avatar_radius, avatar_y + self.avatar_radius), self.avatar_radius)
        pygame.draw.circle(screen, (100, 100, 100), (avatar_x + self.avatar_radius, avatar_y + self.avatar_radius), self.avatar_radius, 2)

        font = pygame.font.Font(None, 30)
        placeholder = font.render("?", True, (100, 100, 100))
        placeholder_rect = placeholder.get_rect(center=(avatar_x + self.avatar_radius, avatar_y + self.avatar_radius))
        screen.blit(placeholder, placeholder_rect)

        bar_x = avatar_x + self.avatar_radius * 2 + 15
        bar_y = avatar_y + self.avatar_radius - self.hp_bar_height // 2

        bg_rect = pygame.Rect(bar_x, bar_y, self.hp_bar_width, self.hp_bar_height)
        pygame.draw.rect(screen, (80, 80, 80), bg_rect, border_radius=4)

        if self.current_hp > 0:
            fill_width = int((self.current_hp / self.max_hp) * self.hp_bar_width)

            if frozen:
                color = (180, 215, 250)
            else:
                if self.current_hp <= 2:
                    color = (220, 50, 50)
                else:
                    color = (80, 200, 80)

            fill_rect = pygame.Rect(bar_x + 2, bar_y + 2, fill_width - 4, self.hp_bar_height - 4)
            pygame.draw.rect(screen, color, fill_rect, border_radius=3)

        pygame.draw.rect(screen, (100, 100, 100), bg_rect, 2, border_radius=4)

        hp_text = font_small.render(f"{self.current_hp}/{self.max_hp}", True, (255, 255, 255))
        hp_rect = hp_text.get_rect(center=(bar_x + self.hp_bar_width // 2, bar_y + self.hp_bar_height // 2))
        screen.blit(hp_text, hp_rect)