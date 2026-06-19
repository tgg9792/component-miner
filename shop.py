import pygame
import time
from button import Button
from settings import SCREEN_WIDTH, SCREEN_HEIGHT


class Shop:
    def __init__(self, screen, font_large, font_medium, font_small, inventory):
        self.screen = screen
        self.font_large = font_large
        self.font_medium = font_medium
        self.font_small = font_small
        self.inventory = inventory

        self.back_btn = Button(
            30, 25, 80, 40,
            "返回", self.font_small,
            (160, 140, 120), (200, 180, 160), (50, 40, 30)
        )

        self.items = [
            {"name": "冻结", "price": 100, "icon": "⏸"},
            {"name": "钩子加快", "price": 80, "icon": "⚡"},
            {"name": "炸药", "price": 120, "icon": "💥"},
            {"name": "回血药剂", "price": 80, "icon": "❤️"},
        ]

        self.init_shop_items()

        self.last_purchase_time = 0
        self.purchase_cooldown = 0.3

    def init_shop_items(self):
        box_width = 140
        box_height = 160
        gap = 30
        total_width = box_width * 4 + gap * 3
        start_x = SCREEN_WIDTH // 2 - total_width // 2
        y = 200

        self.shop_boxes = []

        for i, item in enumerate(self.items):
            x = start_x + i * (box_width + gap)
            self.shop_boxes.append({
                "rect": pygame.Rect(x, y, box_width, box_height),
                "name": item["name"],
                "price": item["price"],
                "icon": item["icon"],
                "color": (200, 180, 160),
                "hover_color": (230, 210, 190)
            })

    def draw(self, gold, error_message=None, error_timer=0):
        self.screen.fill((245, 235, 210))

        title = self.font_large.render("商店", True, (50, 40, 30))
        self.screen.blit(title, (SCREEN_WIDTH // 2 - title.get_width() // 2, 50))

        gold_text = self.font_medium.render(f"金币: {gold}", True, (180, 80, 40))
        self.screen.blit(gold_text, (SCREEN_WIDTH // 2 - gold_text.get_width() // 2, 110))

        subtitle = self.font_small.render("点击购买道具", True, (120, 100, 80))
        self.screen.blit(subtitle, (SCREEN_WIDTH // 2 - subtitle.get_width() // 2, 150))

        if error_message and error_timer > 0:
            error_text = self.font_medium.render(error_message, True, (220, 50, 50))
            self.screen.blit(error_text, (SCREEN_WIDTH // 2 - error_text.get_width() // 2, 185))

        mouse_pos = pygame.mouse.get_pos()

        current_time = time.time()
        on_cooldown = (current_time - self.last_purchase_time) < self.purchase_cooldown

        for box in self.shop_boxes:
            is_hovered = box["rect"].collidepoint(mouse_pos)
            color = box["hover_color"] if is_hovered else box["color"]

            if gold < box["price"]:
                color = (180, 170, 160)

            pygame.draw.rect(self.screen, color, box["rect"], border_radius=12)
            pygame.draw.rect(self.screen, (100, 80, 60), box["rect"], 2, border_radius=12)

            icon_text = self.font_large.render(box["icon"], True, (50, 40, 30))
            icon_rect = icon_text.get_rect(center=(box["rect"].centerx, box["rect"].y + 35))
            self.screen.blit(icon_text, icon_rect)

            name_text = self.font_medium.render(box["name"], True, (50, 40, 30))
            name_rect = name_text.get_rect(center=(box["rect"].centerx, box["rect"].y + 85))
            self.screen.blit(name_text, name_rect)

            price_color = (180, 80, 40) if gold >= box["price"] else (220, 50, 50)
            price_text = self.font_small.render(f"💰 {box['price']}", True, price_color)
            price_rect = price_text.get_rect(center=(box["rect"].centerx, box["rect"].y + 120))
            self.screen.blit(price_text, price_rect)

            count = self.inventory.get_count(box["name"])
            count_text = self.font_small.render(f"拥有: {count}", True, (80, 80, 80))
            count_rect = count_text.get_rect(center=(box["rect"].centerx, box["rect"].y + 145))
            self.screen.blit(count_text, count_rect)

            if on_cooldown:
                overlay = pygame.Surface((box["rect"].width, box["rect"].height))
                overlay.set_alpha(60)
                overlay.fill((150, 150, 150))
                self.screen.blit(overlay, box["rect"])

        self.back_btn.update(mouse_pos)
        self.back_btn.draw(self.screen)

    def handle_click(self, mouse_pos, mouse_click, gold):
        if self.back_btn.is_clicked(mouse_pos, mouse_click):
            return "back", None

        current_time = time.time()
        if (current_time - self.last_purchase_time) < self.purchase_cooldown:
            return None, None

        for box in self.shop_boxes:
            if box["rect"].collidepoint(mouse_pos) and mouse_click[0]:
                if gold < box["price"]:
                    return "insufficient", box["price"]
                self.inventory.add_item(box["name"])
                self.last_purchase_time = current_time
                print(f"购买: {box['name']}, 当前拥有: {self.inventory.get_count(box['name'])}")
                return "buy", box["price"]

        return None, None