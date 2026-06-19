import pygame
import sys
import time
from settings import SCREEN_WIDTH, SCREEN_HEIGHT, COLORS, FPS, LEVEL_1_RADICALS
from hook import Hook
from button import Button
from shop import Shop
from stone import StoneManager
from inventory import Inventory
from character_status import CharacterStatus
from poem import PoemManager


class Game:
    def __init__(self):
        pygame.init()
        self.screen = pygame.display.set_mode((SCREEN_WIDTH, SCREEN_HEIGHT))
        pygame.display.set_caption("偏旁矿工 · 识字闯关")
        self.clock = pygame.time.Clock()
        self.running = True

        font_paths = [
            "C:/Windows/Fonts/msyh.ttc",
            "C:/Windows/Fonts/simsun.ttc",
            "/System/Library/Fonts/PingFang.ttc",
            "/System/Library/Fonts/STHeiti Light.ttc",
            None
        ]

        font_loaded = None
        for path in font_paths:
            if path is not None:
                try:
                    test_font = pygame.font.Font(path, 36)
                    font_loaded = path
                    break
                except:
                    continue

        if font_loaded:
            self.font_title = pygame.font.Font(font_loaded, 72)
            self.font_large = pygame.font.Font(font_loaded, 52)
            self.font_medium = pygame.font.Font(font_loaded, 36)
            self.font_small = pygame.font.Font(font_loaded, 28)
        else:
            self.font_title = pygame.font.Font(None, 72)
            self.font_large = pygame.font.Font(None, 52)
            self.font_medium = pygame.font.Font(None, 36)
            self.font_small = pygame.font.Font(None, 28)

        self.current_state = "menu"
        self.paused = False
        self.game_over = False
        self.win = False
        self.selected_level = 1

        self.hook = None
        self.stone_manager = None
        self.inventory = Inventory()
        self.character_status = CharacterStatus()
        self.gold = 9999
        self.time_left = 60

        self.frozen = False
        self.freeze_end_time = 0
        self.freeze_duration = 5
        self.frozen_start_time = 0

        self.sped_up = False
        self.speed_up_end_time = 0
        self.speed_up_duration = 10

        self.bg_color = COLORS["bg"]
        self.time_color = COLORS["text"]
        self.item_active = False

        self.aiming = False
        self.aim_radius = 80
        self.bomb_used_this_level = 0
        self.max_bomb_per_level = 1

        self.radical_index = 0

        self.level2_active = False
        self.poem_manager = None
        self.poem_culture_popup = False
        self.poem_culture_text = ""

        self.init_menu_buttons()
        self.init_level_select_ui()
        self.shop = Shop(self.screen, self.font_large, self.font_medium, self.font_small, self.inventory)

    def init_menu_buttons(self):
        btn_width = 220
        btn_height = 60
        center_x = SCREEN_WIDTH // 2 - btn_width // 2

        self.start_btn = Button(
            center_x, 340, btn_width, btn_height,
            "开始游戏", self.font_medium,
            (180, 150, 120), (220, 190, 160), (50, 40, 30)
        )

        self.shop_btn = Button(
            center_x, 420, btn_width, btn_height,
            "商店", self.font_medium,
            (180, 150, 120), (220, 190, 160), (50, 40, 30)
        )

        self.help_btn = Button(
            SCREEN_WIDTH - 130, 25, 100, 40,
            "操作说明", self.font_small,
            (160, 140, 120), (200, 180, 160), (50, 40, 30)
        )

    def init_level_select_ui(self):
        box_width = 200
        box_height = 200
        gap = 80
        total_width = box_width * 2 + gap
        start_x = SCREEN_WIDTH // 2 - total_width // 2
        y = 220

        self.level_boxes = []

        self.level_boxes.append({
            "rect": pygame.Rect(start_x, y, box_width, box_height),
            "label": "第一关",
            "level": 1,
            "color": (200, 180, 160),
            "hover_color": (230, 210, 190)
        })

        self.level_boxes.append({
            "rect": pygame.Rect(start_x + box_width + gap, y, box_width, box_height),
            "label": "第二关",
            "level": 2,
            "color": (200, 180, 160),
            "hover_color": (230, 210, 190)
        })

        self.level_back_btn = Button(
            30, 25, 80, 40,
            "返回", self.font_small,
            (160, 140, 120), (200, 180, 160), (50, 40, 30)
        )

        self.level_shop_btn = Button(
            SCREEN_WIDTH - 130, 25, 100, 40,
            "商店", self.font_small,
            (160, 140, 120), (200, 180, 160), (50, 40, 30)
        )

    def get_available_radicals(self):
        radicals = set()
        for stone in self.stone_manager.get_stones():
            if not stone.is_hooked:
                radicals.add(stone.radical)
        return list(radicals)

    def rotate_radical(self):
        available = self.get_available_radicals()
        if not available:
            return

        current = self.hook.get_radical()

        if len(available) <= 1:
            if current not in available:
                self.hook.set_radical(available[0])
            return

        if current in available:
            current_idx = available.index(current)
            next_idx = (current_idx + 1) % len(available)
            self.hook.set_radical(available[next_idx])
        else:
            self.hook.set_radical(available[0])

    def use_item(self, item_name):
        if self.item_active:
            return False

        if not self.inventory.use_item(item_name):
            return False

        if item_name == "冻结":
            self.frozen = True
            self.frozen_start_time = time.time()
            self.freeze_end_time = time.time() + self.freeze_duration
            self.item_active = True
            self.bg_color = (100, 150, 220)
            self.time_color = (180, 215, 250)
            return True

        if item_name == "钩子加快":
            self.sped_up = True
            self.speed_up_end_time = time.time() + self.speed_up_duration
            self.item_active = True
            if self.hook:
                self.hook.set_speed_multiplier(2.0)
            return True

        if item_name == "炸药":
            if self.bomb_used_this_level >= self.max_bomb_per_level:
                self.inventory.add_item("炸药")
                return False
            self.bomb_used_this_level += 1
            self.aiming = True
            self.item_active = True
            pygame.mouse.set_visible(False)
            return True

        if item_name == "回血药剂":
            if self.character_status.get_hp() >= self.character_status.get_max_hp():
                self.inventory.add_item("回血药剂")
                return False
            self.character_status.heal(1)
            self.item_active = True
            self.item_active = False
            return True

        return False

    def cancel_aiming(self):
        self.aiming = False
        self.item_active = False
        pygame.mouse.set_visible(True)
        self.inventory.add_item("炸药")

    def detonate(self):
        if not self.aiming:
            return

        mouse_x, mouse_y = pygame.mouse.get_pos()

        stones_to_remove = []
        for stone in self.stone_manager.get_stones():
            if stone.is_hooked:
                continue
            stone_center = stone.rect.center
            dx = stone_center[0] - mouse_x
            dy = stone_center[1] - mouse_y
            distance = (dx ** 2 + dy ** 2) ** 0.5
            if distance <= self.aim_radius:
                stones_to_remove.append(stone)

        for stone in stones_to_remove:
            self.stone_manager.stones.remove(stone)
            self.gold += 50

        self.aiming = False
        self.item_active = False
        pygame.mouse.set_visible(True)

        if len(self.stone_manager.get_stones()) > 0:
            self.rotate_radical()

    def reset_game(self):
        if self.hook:
            self.hook.reset()
        self.stone_manager = StoneManager(self.font_medium)
        self.character_status.reset()
        self.time_left = 60
        self.paused = False
        self.game_over = False
        self.win = False

        self.frozen = False
        self.freeze_end_time = 0
        self.frozen_start_time = 0
        self.sped_up = False
        self.speed_up_end_time = 0
        self.item_active = False
        self.bg_color = COLORS["bg"]
        self.time_color = COLORS["text"]
        self.aiming = False
        self.bomb_used_this_level = 0
        self.level2_active = False
        self.poem_culture_popup = False
        pygame.mouse.set_visible(True)

        self.radical_index = 0
        self.hook.set_radical(LEVEL_1_RADICALS[self.radical_index])

    def start_level(self, level):
        self.selected_level = level
        self.current_state = "game"
        self.paused = False
        self.game_over = False
        self.win = False

        self.frozen = False
        self.freeze_end_time = 0
        self.frozen_start_time = 0
        self.sped_up = False
        self.speed_up_end_time = 0
        self.item_active = False
        self.bg_color = COLORS["bg"]
        self.time_color = COLORS["text"]
        self.gold = 0
        self.aiming = False
        self.bomb_used_this_level = 0
        self.poem_culture_popup = False
        pygame.mouse.set_visible(True)

        if level == 1:
            self.level2_active = False
            self.hook = Hook(SCREEN_WIDTH // 2, 150, length=120)
            self.stone_manager = StoneManager(self.font_medium)
            self.character_status.reset()
            self.time_left = 60
            self.radical_index = 0
            self.hook.set_radical(LEVEL_1_RADICALS[self.radical_index])

        elif level == 2:
            self.level2_active = True
            self.hook = Hook(SCREEN_WIDTH // 2, 150, length=120)
            self.character_status.reset()
            self.time_left = 999
            self.poem_manager = PoemManager(self.font_medium, self.font_small, self.screen)

    def draw_menu(self):
        self.screen.fill(COLORS["bg"])

        title = self.font_title.render("偏旁矿工", True, COLORS["text"])
        self.screen.blit(title, (SCREEN_WIDTH // 2 - title.get_width() // 2, 130))

        subtitle = self.font_small.render("识字闯关 · 寓教于乐", True, (120, 100, 80))
        self.screen.blit(subtitle, (SCREEN_WIDTH // 2 - subtitle.get_width() // 2, 210))

        self.start_btn.update(pygame.mouse.get_pos())
        self.start_btn.draw(self.screen)

        self.shop_btn.update(pygame.mouse.get_pos())
        self.shop_btn.draw(self.screen)

        self.help_btn.update(pygame.mouse.get_pos())
        self.help_btn.draw(self.screen)

    def draw_help(self):
        overlay = pygame.Surface((SCREEN_WIDTH, SCREEN_HEIGHT))
        overlay.set_alpha(200)
        overlay.fill((0, 0, 0))
        self.screen.blit(overlay, (0, 0))

        box_width = 400
        box_height = 320
        box_x = SCREEN_WIDTH // 2 - box_width // 2
        box_y = SCREEN_HEIGHT // 2 - box_height // 2

        pygame.draw.rect(self.screen, (245, 235, 210), (box_x, box_y, box_width, box_height), border_radius=12)
        pygame.draw.rect(self.screen, (100, 80, 60), (box_x, box_y, box_width, box_height), 2, border_radius=12)

        title = self.font_medium.render("操作说明", True, COLORS["text"])
        self.screen.blit(title, (box_x + box_width // 2 - title.get_width() // 2, box_y + 15))

        tips = [
            "SPACE     - 放出钩子",
            "ESC       - 暂停 / 继续",
            "R         - 重开游戏（仅暂停时有效）",
            "1 / 2 / 3 / 4  - 使用对应道具",
        ]

        for i, tip in enumerate(tips):
            line = self.font_small.render(tip, True, COLORS["text"])
            self.screen.blit(line, (box_x + 30, box_y + 70 + i * 40))

        close_btn = Button(
            box_x + box_width - 80, box_y + 10, 60, 30,
            "关闭", self.font_small,
            (200, 180, 160), (230, 210, 190), (50, 40, 30)
        )
        close_btn.update(pygame.mouse.get_pos())
        close_btn.draw(self.screen)

        return close_btn

    def draw_level_select(self):
        self.screen.fill(COLORS["bg"])

        title = self.font_large.render("选择关卡", True, COLORS["text"])
        self.screen.blit(title, (SCREEN_WIDTH // 2 - title.get_width() // 2, 120))

        mouse_pos = pygame.mouse.get_pos()

        for box in self.level_boxes:
            is_hovered = box["rect"].collidepoint(mouse_pos)
            color = box["hover_color"] if is_hovered else box["color"]

            pygame.draw.rect(self.screen, color, box["rect"], border_radius=16)
            pygame.draw.rect(self.screen, (100, 80, 60), box["rect"], 3, border_radius=16)

            label = self.font_medium.render(box["label"], True, COLORS["text"])
            label_rect = label.get_rect(center=(box["rect"].centerx, box["rect"].centery))
            self.screen.blit(label, label_rect)

        self.level_back_btn.update(mouse_pos)
        self.level_back_btn.draw(self.screen)

        self.level_shop_btn.update(mouse_pos)
        self.level_shop_btn.draw(self.screen)

    def draw_culture_popup(self):
        overlay = pygame.Surface((SCREEN_WIDTH, SCREEN_HEIGHT))
        overlay.set_alpha(200)
        overlay.fill((0, 0, 0))
        self.screen.blit(overlay, (0, 0))

        popup_width = 600
        popup_height = 350
        popup_x = SCREEN_WIDTH // 2 - popup_width // 2
        popup_y = SCREEN_HEIGHT // 2 - popup_height // 2

        pygame.draw.rect(self.screen, (245, 235, 210), (popup_x, popup_y, popup_width, popup_height), border_radius=12)
        pygame.draw.rect(self.screen, (100, 80, 60), (popup_x, popup_y, popup_width, popup_height), 2, border_radius=12)

        title = self.font_large.render("文化解读", True, (50, 40, 30))
        title_rect = title.get_rect(center=(SCREEN_WIDTH // 2, popup_y + 45))
        self.screen.blit(title, title_rect)

        lines = self.poem_culture_text.split('\n')
        y_offset = popup_y + 90
        for line in lines:
            text = self.font_small.render(line, True, (50, 40, 30))
            text_rect = text.get_rect(center=(SCREEN_WIDTH // 2, y_offset))
            self.screen.blit(text, text_rect)
            y_offset += 35

        tip = self.font_small.render("按任意键继续", True, (120, 100, 80))
        tip_rect = tip.get_rect(center=(SCREEN_WIDTH // 2, popup_y + popup_height - 30))
        self.screen.blit(tip, tip_rect)

    def draw_poem_game(self):
        current_time_val = time.time()

        if self.sped_up and current_time_val >= self.speed_up_end_time:
            self.sped_up = False
            self.item_active = False
            if self.hook:
                self.hook.reset_speed()

        if not self.paused and not self.game_over:
            if self.poem_manager.is_completed():
                self.game_over = True
                self.win = True

            if not self.game_over and not self.poem_manager.showing_culture:
                result = self.hook.update(stone_manager=self.poem_manager)

                if result is not None:
                    stone = result
                    handle_result = self.poem_manager.handle_stone_result(stone)
                    if handle_result == "correct":
                        self.poem_culture_popup = True
                        self.poem_culture_text = self.poem_manager.get_culture_text()
                        self.hook.carrying_stone = None
                    elif handle_result == "wrong":
                        if not self.frozen:
                            if self.character_status.take_damage():
                                self.game_over = True
                                self.win = False
                        self.hook.carrying_stone = None

                elif self.hook.has_just_finished():
                    if not self.frozen and not self.game_over:
                        if self.character_status.take_damage():
                            self.game_over = True
                            self.win = False

        self.screen.fill(self.bg_color)

        self.poem_manager.draw(self.screen)

        hook_text = self.poem_manager.get_hook_text() if self.poem_manager else ""
        self.hook.draw(self.screen, COLORS["text"], self.font_medium, hook_text=hook_text)

        progress_text = self.font_medium.render(
            f"诗词进度: {self.poem_manager.correct_count} / {self.poem_manager.total_questions}",
            True, COLORS["text"]
        )
        self.screen.blit(progress_text, (SCREEN_WIDTH // 2 - progress_text.get_width() // 2, 20))

        self.character_status.draw(self.screen, self.font_small, frozen=self.frozen)

        box_size = 60
        gap = 6
        margin_left = 20
        margin_bottom = 20
        start_x = margin_left
        start_y = SCREEN_HEIGHT - margin_bottom - box_size
        total_width = 4 * (box_size + gap) - gap + 20

        cover_rect = pygame.Rect(margin_left - 10, start_y - 10, total_width, box_size + 20)
        pygame.draw.rect(self.screen, self.bg_color, cover_rect)
        pygame.draw.rect(self.screen, (150, 140, 130), cover_rect, 2, border_radius=8)

        tip_text = self.font_small.render("诗词之道，无捷径可走", True, (120, 100, 80))
        tip_rect = tip_text.get_rect(center=(cover_rect.centerx, cover_rect.centery))
        self.screen.blit(tip_text, tip_rect)

        if self.poem_culture_popup:
            self.draw_culture_popup()

        if self.paused:
            self.draw_pause_overlay()

        if self.game_over:
            self.draw_game_over_overlay()

    def draw_pause_overlay(self):
        overlay = pygame.Surface((SCREEN_WIDTH, SCREEN_HEIGHT))
        overlay.set_alpha(180)
        overlay.fill((0, 0, 0))
        self.screen.blit(overlay, (0, 0))

        pause_text = self.font_large.render("已暂停", True, (255, 255, 255))
        self.screen.blit(pause_text, (SCREEN_WIDTH // 2 - pause_text.get_width() // 2, SCREEN_HEIGHT // 2 - 60))

        resume_tip = self.font_medium.render("按 ESC 继续", True, (255, 255, 255))
        self.screen.blit(resume_tip, (SCREEN_WIDTH // 2 - resume_tip.get_width() // 2, SCREEN_HEIGHT // 2 + 10))

        restart_tip = self.font_small.render("按 R 重新开始", True, (255, 255, 255))
        self.screen.blit(restart_tip, (SCREEN_WIDTH // 2 - restart_tip.get_width() // 2, SCREEN_HEIGHT // 2 + 60))

    def draw_game_over_overlay(self):
        overlay = pygame.Surface((SCREEN_WIDTH, SCREEN_HEIGHT))
        overlay.set_alpha(180)
        overlay.fill((0, 0, 0))
        self.screen.blit(overlay, (0, 0))

        if self.level2_active:
            correct = self.poem_manager.correct_count
            endings = {
                0: ("诗盲", "你真的上过语文课吗？"),
                1: ("初窥门径", "诗山有路勤为径，学海无涯苦作舟。"),
                2: ("略知皮毛", "读书破万卷，下笔如有神。你才翻了第一页。"),
                3: ("胸有成竹", "熟读唐诗三百首，不会作诗也会吟。"),
                4: ("学富五车", "腹有诗书气自华，再迈一步便是高峰。"),
                5: ("诗圣再世", "长风破浪会有时，直挂云帆济沧海！"),
            }
            title, desc = endings.get(correct, endings[0])

            over_text = self.font_large.render(title, True, (255, 215, 0))
            self.screen.blit(over_text, (SCREEN_WIDTH // 2 - over_text.get_width() // 2, SCREEN_HEIGHT // 2 - 120))

            desc_text = self.font_medium.render(desc, True, (255, 255, 255))
            self.screen.blit(desc_text, (SCREEN_WIDTH // 2 - desc_text.get_width() // 2, SCREEN_HEIGHT // 2 - 50))

            score_text = self.font_medium.render(f"答对 {correct} / {self.poem_manager.total_questions} 题", True, (255, 255, 255))
            self.screen.blit(score_text, (SCREEN_WIDTH // 2 - score_text.get_width() // 2, SCREEN_HEIGHT // 2 + 20))

        elif self.win:
            over_text = self.font_large.render("通关成功!", True, (255, 255, 255))
            self.screen.blit(over_text, (SCREEN_WIDTH // 2 - over_text.get_width() // 2, SCREEN_HEIGHT // 2 - 60))
            score_final = self.font_medium.render(f"金币: {self.gold}", True, (255, 255, 255))
            self.screen.blit(score_final, (SCREEN_WIDTH // 2 - score_final.get_width() // 2, SCREEN_HEIGHT // 2))

        else:
            if self.character_status.get_hp() <= 0:
                over_text = self.font_large.render("血量耗尽!", True, (255, 50, 50))
            else:
                over_text = self.font_large.render("时间到!", True, (255, 255, 255))
            self.screen.blit(over_text, (SCREEN_WIDTH // 2 - over_text.get_width() // 2, SCREEN_HEIGHT // 2 - 60))

            if not self.level2_active:
                score_final = self.font_medium.render(f"金币: {self.gold}", True, (255, 255, 255))
                self.screen.blit(score_final, (SCREEN_WIDTH // 2 - score_final.get_width() // 2, SCREEN_HEIGHT // 2))

        any_key_tip = self.font_small.render("按任意键返回关卡选择", True, (255, 255, 255))
        self.screen.blit(any_key_tip, (SCREEN_WIDTH // 2 - any_key_tip.get_width() // 2, SCREEN_HEIGHT // 2 + 80))

    def draw_level1_game(self):
        current_time_val = time.time()

        if self.frozen and current_time_val >= self.freeze_end_time:
            self.frozen = False
            self.item_active = False
            self.bg_color = COLORS["bg"]
            self.time_color = COLORS["text"]

        if self.sped_up and current_time_val >= self.speed_up_end_time:
            self.sped_up = False
            self.item_active = False
            if self.hook:
                self.hook.reset_speed()

        if not self.paused and not self.game_over and not self.aiming:
            if len(self.stone_manager.get_stones()) == 0:
                self.game_over = True
                self.win = True

            if not self.game_over:
                result = self.hook.update(
                    stone_manager=self.stone_manager
                )

                if result is not None:
                    stone = result
                    if stone.radical == self.hook.get_radical():
                        self.gold += 100
                        if len(self.stone_manager.get_stones()) > 0:
                            self.rotate_radical()
                    else:
                        if not self.frozen:
                            if self.character_status.take_damage():
                                self.game_over = True
                                self.win = False
                        if len(self.stone_manager.get_stones()) > 0:
                            self.rotate_radical()
                elif self.hook.has_just_finished():
                    if not self.frozen and not self.game_over:
                        if self.character_status.take_damage():
                            self.game_over = True
                            self.win = False
                    if len(self.stone_manager.get_stones()) > 0:
                        self.rotate_radical()

                if not self.frozen:
                    self.time_left -= 1 / FPS
                    if self.time_left <= 0:
                        self.time_left = 0
                        self.game_over = True
                        self.win = False

        self.screen.fill(self.bg_color)

        self.stone_manager.draw(self.screen)
        self.hook.draw(self.screen, COLORS["text"], self.font_medium)

        gold_text = self.font_medium.render(f"金币: {self.gold}", True, COLORS["text"])
        self.screen.blit(gold_text, (20, 20))

        time_text = self.font_medium.render(f"时间: {int(self.time_left)}s", True, self.time_color)
        self.screen.blit(time_text, (SCREEN_WIDTH - 150, 20))

        level_text = self.font_small.render(f"第 {self.selected_level} 关", True, (120, 100, 80))
        self.screen.blit(level_text, (SCREEN_WIDTH // 2 - 40, 20))

        stone_count = len(self.stone_manager.get_stones())
        count_text = self.font_small.render(f"剩余: {stone_count}/15", True, (120, 100, 80))
        self.screen.blit(count_text, (20, 60))

        self.character_status.draw(self.screen, self.font_small, frozen=self.frozen)
        self.inventory.draw(self.screen, self.font_small, self.font_medium)

        if self.aiming:
            overlay = pygame.Surface((SCREEN_WIDTH, SCREEN_HEIGHT))
            overlay.set_alpha(160)
            overlay.fill((0, 0, 0))
            self.screen.blit(overlay, (0, 0))

            mouse_x, mouse_y = pygame.mouse.get_pos()

            pygame.draw.circle(
                self.screen,
                (255, 100, 100),
                (mouse_x, mouse_y),
                self.aim_radius,
                3
            )
            pygame.draw.circle(
                self.screen,
                (255, 200, 200),
                (mouse_x, mouse_y),
                self.aim_radius - 10,
                1
            )
            pygame.draw.line(
                self.screen,
                (255, 100, 100),
                (mouse_x - 15, mouse_y),
                (mouse_x + 15, mouse_y),
                2
            )
            pygame.draw.line(
                self.screen,
                (255, 100, 100),
                (mouse_x, mouse_y - 15),
                (mouse_x, mouse_y + 15),
                2
            )

            tip_text = self.font_medium.render("左键引爆 | 右键取消", True, (255, 255, 255))
            self.screen.blit(tip_text, (SCREEN_WIDTH // 2 - tip_text.get_width() // 2, SCREEN_HEIGHT - 80))

        if self.paused:
            self.draw_pause_overlay()

        if self.game_over:
            self.draw_game_over_overlay()

    def draw_game(self):
        if self.level2_active:
            self.draw_poem_game()
        else:
            self.draw_level1_game()

    def run(self):
        show_help = False
        help_close_btn = None
        shop_error = None
        shop_error_timer = 0

        while self.running:
            mouse_pos = pygame.mouse.get_pos()
            mouse_click = pygame.mouse.get_pressed()

            for event in pygame.event.get():
                if event.type == pygame.QUIT:
                    self.running = False

                if event.type == pygame.KEYDOWN:
                    if self.current_state == "game":
                        if self.level2_active and self.poem_culture_popup:
                            self.poem_culture_popup = False
                            has_next = self.poem_manager.next_question()
                            if not has_next:
                                self.game_over = True
                                self.win = True
                                self.poem_culture_popup = False
                            continue

                        if self.game_over:
                            self.current_state = "level_select"
                            continue

                        if self.aiming:
                            continue

                        if event.key == pygame.K_ESCAPE:
                            if not self.game_over:
                                self.paused = not self.paused
                        if event.key == pygame.K_r:
                            if self.paused and not self.game_over:
                                if self.level2_active:
                                    self.start_level(2)
                                else:
                                    self.reset_game()
                        if event.key == pygame.K_SPACE and not self.paused and not self.game_over:
                            if self.hook and self.hook.carrying_stone is None:
                                self.hook.start_extend()

                        if not self.paused and not self.game_over and not self.level2_active:
                            key_map = {
                                pygame.K_1: "冻结",
                                pygame.K_2: "钩子加快",
                                pygame.K_3: "炸药",
                                pygame.K_4: "回血药剂",
                            }
                            if event.key in key_map:
                                item_name = key_map[event.key]
                                if self.use_item(item_name):
                                    print(f"使用道具: {item_name}")

                if event.type == pygame.MOUSEBUTTONDOWN:
                    if self.current_state == "game" and self.aiming:
                        if event.button == 1:
                            self.detonate()
                        elif event.button == 3:
                            self.cancel_aiming()

            if shop_error_timer > 0:
                shop_error_timer -= 1

            if self.current_state == "menu":
                self.draw_menu()

                if self.start_btn.is_clicked(mouse_pos, mouse_click):
                    self.current_state = "level_select"

                if self.shop_btn.is_clicked(mouse_pos, mouse_click):
                    self.current_state = "shop"
                    shop_error = None
                    shop_error_timer = 0

                if self.help_btn.is_clicked(mouse_pos, mouse_click):
                    show_help = not show_help

                if show_help:
                    help_close_btn = self.draw_help()
                    if help_close_btn and help_close_btn.is_clicked(mouse_pos, mouse_click):
                        show_help = False

            elif self.current_state == "level_select":
                self.draw_level_select()

                for box in self.level_boxes:
                    if box["rect"].collidepoint(mouse_pos) and mouse_click[0]:
                        if box["level"] == 1:
                            self.start_level(1)
                        elif box["level"] == 2:
                            self.start_level(2)

                if self.level_back_btn.is_clicked(mouse_pos, mouse_click):
                    self.current_state = "menu"

                if self.level_shop_btn.is_clicked(mouse_pos, mouse_click):
                    self.current_state = "shop"
                    shop_error = None
                    shop_error_timer = 0

            elif self.current_state == "shop":
                self.shop.draw(self.gold, shop_error, shop_error_timer)
                result, price = self.shop.handle_click(mouse_pos, mouse_click, self.gold)

                if result == "back":
                    self.current_state = "level_select"
                elif result == "buy":
                    self.gold -= price
                    shop_error = None
                    shop_error_timer = 0
                elif result == "insufficient":
                    shop_error = "金币不足！"
                    shop_error_timer = 90

            elif self.current_state == "game":
                self.draw_game()

            pygame.display.flip()
            self.clock.tick(FPS)

        pygame.quit()
        sys.exit()


if __name__ == "__main__":
    game = Game()
    game.run()