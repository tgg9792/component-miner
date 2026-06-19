import pygame
from settings import SCREEN_WIDTH, SCREEN_HEIGHT


class Inventory:
    def __init__(self):
        self.items = {
            "冻结": 0,
            "钩子加快": 0,
            "炸药": 0,
            "回血药剂": 0,
        }
        self.item_order = ["冻结", "钩子加快", "炸药", "回血药剂"]

    def add_item(self, item_name, count=1):
        if item_name in self.items:
            self.items[item_name] += count

    def use_item(self, item_name):
        if item_name in self.items and self.items[item_name] > 0:
            self.items[item_name] -= 1
            return True
        return False

    def get_count(self, item_name):
        return self.items.get(item_name, 0)

    def reset(self):
        for key in self.items:
            self.items[key] = 0

    def draw(self, screen, font_small, font_medium):
        box_size = 60
        gap = 6
        margin_left = 20
        margin_bottom = 20
        start_x = margin_left
        start_y = SCREEN_HEIGHT - margin_bottom - box_size

        total_width = len(self.item_order) * (box_size + gap) - gap + 20
        bg_rect = pygame.Rect(margin_left - 10, start_y - 10, total_width, box_size + 20)
        pygame.draw.rect(screen, (200, 190, 180), bg_rect, border_radius=8)
        pygame.draw.rect(screen, (150, 140, 130), bg_rect, 2, border_radius=8)

        for i, name in enumerate(self.item_order):
            x = start_x + i * (box_size + gap)
            y = start_y
            count = self.items.get(name, 0)

            rect = pygame.Rect(x, y, box_size, box_size)
            pygame.draw.rect(screen, (230, 225, 215), rect, border_radius=6)
            pygame.draw.rect(screen, (150, 140, 130), rect, 2, border_radius=6)

            icon_map = {
                "冻结": "⏸",
                "钩子加快": "⚡",
                "炸药": "💥",
                "回血药剂": "❤️",
            }
            icon = icon_map.get(name, "?")

            icon_text = font_medium.render(icon, True, (50, 40, 30))
            icon_rect = icon_text.get_rect(center=(rect.centerx, rect.centery - 8))
            screen.blit(icon_text, icon_rect)

            name_text = font_small.render(name, True, (80, 70, 60))
            name_rect = name_text.get_rect(center=(rect.centerx, rect.y + box_size - 14))
            screen.blit(name_text, name_rect)

            if count > 0:
                count_text = font_small.render(str(count), True, (50, 40, 30))
                count_rect = count_text.get_rect(topright=(rect.right - 4, rect.top + 4))
                screen.blit(count_text, count_rect)
            else:
                count_text = font_small.render("0", True, (180, 170, 160))
                count_rect = count_text.get_rect(topright=(rect.right - 4, rect.top + 4))
                screen.blit(count_text, count_rect)