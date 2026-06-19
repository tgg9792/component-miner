import pygame
import random
from settings import SCREEN_WIDTH, SCREEN_HEIGHT, POEM_QUESTIONS


# 第二关石头位置（5个排成一行）
POEM_STONE_POSITIONS = [
    (140, 450),
    (290, 450),
    (440, 450),
    (590, 450),
    (740, 450),
]


class PoemStone:
    def __init__(self, x, y, char, is_correct, size=50):
        self.rect = pygame.Rect(x, y, size, size)
        self.size = size
        self.char = char
        self.is_correct = is_correct
        self.is_hooked = False
        self.is_eliminated = False  # 选错后消失
        self.color = (190, 190, 190)
        self.hooked_color = (220, 220, 100)

    def draw(self, screen, font_medium):
        if self.is_eliminated:
            return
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

    def eliminate(self):
        self.is_eliminated = True


class PoemManager:
    def __init__(self, font_medium, font_small, screen):
        self.font_medium = font_medium
        self.font_small = font_small
        self.screen = screen

        self.current_question_index = 0
        self.total_questions = len(POEM_QUESTIONS)
        self.correct_count = 0
        self.stones = []
        self.question_active = True
        self.showing_culture = False
        self.selected_stone = None

        self.load_question(0)

    def load_question(self, index):
        """加载指定索引的诗句"""
        if index >= self.total_questions:
            return

        self.current_question_index = index
        self.question = POEM_QUESTIONS[index]
        self.stones = []
        self.question_active = True
        self.showing_culture = False
        self.selected_stone = None

        # 生成候选字：1个正确 + 4个干扰项
        candidates = [self.question["answer"]] + self.question["distractors"]
        random.shuffle(candidates)

        # 填入固定位置
        for i, pos in enumerate(POEM_STONE_POSITIONS):
            if i < len(candidates):
                char = candidates[i]
                is_correct = (char == self.question["answer"])
                x, y = pos
                self.stones.append(PoemStone(x, y, char, is_correct, 50))

    def get_hook_text(self):
        """获取当前诗句的钩子显示文本"""
        return self.question["hook_text"]

    def get_culture_text(self):
        """获取当前诗句的文化解读"""
        return self.question["culture"]

    def get_stones(self):
        return [s for s in self.stones if not s.is_eliminated]

    def get_hooked_stone(self):
        for stone in self.stones:
            if stone.is_hooked:
                return stone
        return None

    def draw(self, screen):
        for stone in self.stones:
            if not stone.is_eliminated:
                stone.draw(screen, self.font_medium)

    def remove_hooked_stone(self):
        for i, stone in enumerate(self.stones):
            if stone.is_hooked:
                del self.stones[i]
                return stone
        return None

    def handle_stone_result(self, stone):
        """处理勾回来的石头，返回结果"""
        if not self.question_active:
            return None

        self.selected_stone = stone

        if stone.is_correct:
            # 正确！
            self.correct_count += 1
            self.question_active = False
            self.showing_culture = True
            return "correct"
        else:
            # 错误：石头消失，扣血
            stone.eliminate()
            return "wrong"

    def is_completed(self):
        """是否所有诗句都答对了"""
        return self.correct_count >= self.total_questions

    def next_question(self):
        """进入下一题"""
        next_idx = self.current_question_index + 1
        if next_idx < self.total_questions:
            self.load_question(next_idx)
            return True
        return False

    def reset(self):
        self.current_question_index = 0
        self.correct_count = 0
        self.load_question(0)