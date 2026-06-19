import pygame
import random
from settings import SCREEN_WIDTH, SCREEN_HEIGHT, RADICAL_GROUPS, LEVEL_1_RADICALS

# 15个固定位置（看起来随机，实际固定，互不遮挡）
FIXED_POSITIONS = [
    (135, 285),
    (315, 255),
    (510, 310),
    (695, 270),
    (865, 335),
    (175, 405),
    (380, 370),
    (560, 425),
    (745, 385),
    (50, 450),
    (250, 500),
    (445, 475),
    (620, 520),
    (800, 490),
    (860, 540),
]


class Stone:
    def __init__(self, x, y, char, radical, size=50):
        self.rect = pygame.Rect(x, y, size, size)
        self.size = size
        self.char = char
        self.radical = radical
        self.is_hooked = False
        self.color = (190, 190, 190)
        self.hooked_color = (220, 220, 100)

    def draw(self, screen, font_medium):
        color = self.hooked_color if self.is_hooked else self.color
        pygame.draw.rect(screen, color, self.rect, border_radius=6)
        pygame.draw.rect(screen, (100, 100, 100), self.rect, 2, border_radius=6)

        char_text = font_medium.render(self.char, True, (50, 40, 30))
        char_rect = char_text.get_rect(center=self.rect.center)
        screen.blit(char_text, char_rect)

    def get_rect(self):
        return self.rect

    def set_hooked(self, hooked):
        self.is_hooked = hooked


class StoneManager:
    def __init__(self, font_medium):
        self.font_medium = font_medium
        self.stones = []
        self.spawn_stones()

    def spawn_stones(self):
        self.stones = []

        # 从第一关的偏旁中生成石头数据
        available_chars = []
        for radical in LEVEL_1_RADICALS:
            for char in RADICAL_GROUPS.get(radical, []):
                available_chars.append({"char": char, "radical": radical})

        # 随机选15个（如果不够就重复）
        selected = []
        while len(selected) < 15:
            random.shuffle(available_chars)
            for item in available_chars:
                if len(selected) >= 15:
                    break
                selected.append(item)

        # 打乱顺序，让字和位置的对应关系随机
        random.shuffle(selected)

        # 填入固定位置
        for i, pos in enumerate(FIXED_POSITIONS):
            if i < len(selected):
                data = selected[i]
            else:
                data = selected[0]
            x, y = pos
            self.stones.append(Stone(x, y, data["char"], data["radical"], 50))

    def get_stones(self):
        return self.stones

    def get_hooked_stone(self):
        for stone in self.stones:
            if stone.is_hooked:
                return stone
        return None

    def draw(self, screen):
        for stone in self.stones:
            if not stone.is_hooked:
                stone.draw(screen, self.font_medium)

    def remove_hooked_stone(self):
        for i, stone in enumerate(self.stones):
            if stone.is_hooked:
                del self.stones[i]
                return stone
        return None

    def reset(self):
        self.spawn_stones()