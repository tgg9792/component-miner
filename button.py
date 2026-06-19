import pygame


class Button:
    def __init__(self, x, y, width, height, text, font, color_bg, color_hover, color_text):
        self.rect = pygame.Rect(x, y, width, height)
        self.text = text
        self.font = font
        self.color_bg = color_bg
        self.color_hover = color_hover
        self.color_text = color_text
        self.is_hovered = False

    def update(self, mouse_pos):
        self.is_hovered = self.rect.collidepoint(mouse_pos)

    def draw(self, screen):
        color = self.color_hover if self.is_hovered else self.color_bg
        pygame.draw.rect(screen, color, self.rect, border_radius=8)
        pygame.draw.rect(screen, (100, 80, 60), self.rect, 2, border_radius=8)

        text_surface = self.font.render(self.text, True, self.color_text)
        text_rect = text_surface.get_rect(center=self.rect.center)
        screen.blit(text_surface, text_rect)

    def is_clicked(self, mouse_pos, mouse_click):
        return self.rect.collidepoint(mouse_pos) and mouse_click[0]