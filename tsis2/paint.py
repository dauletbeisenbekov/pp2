import pygame
import datetime
import os
import sys
from tools import flood_fill, draw_shape

pygame.init()
WIDTH, HEIGHT = 1100, 800
screen = pygame.display.set_mode((WIDTH, HEIGHT))
pygame.display.set_caption("Paint with uvKits")

canvas = pygame.Surface((WIDTH, HEIGHT))
canvas.fill((255, 255, 255))
clock = pygame.time.Clock()

base_path = os.path.dirname(__file__)
font_path = os.path.join(base_path, "assets", "uvKits.ttf")

if os.path.exists(font_path):
    ui_font = pygame.font.Font(font_path, 16)
    draw_font = pygame.font.Font(font_path, 26)
else:
    ui_font = pygame.font.SysFont("Arial", 18)
    draw_font = pygame.font.SysFont("Arial", 28)

drawing = False
start_pos = last_pos = (0, 0)
tool, color, thickness = 'pencil', (0, 0, 0), 2
typing, text_input, text_pos = False, "", (0, 0)

SIDEBAR_WIDTH = 130
TOOLS = [
    ('Pencil', 'pencil'), ('Line', 'line'), ('Rect', 'rect'), 
    ('Circle', 'circle'), ('Square', 'square'), ('R-Tri', 'right_tri'), 
    ('E-Tri', 'eq_tri'), ('Rhombus', 'rhombus'), ('Eraser', 'eraser'), 
    ('Fill', 'fill'), ('Text', 'text')
]
COLORS = [(0,0,0), (255,255,255), (255,0,0), (0,255,0), (0,0,255), (255,255,0), (255,165,0), (128,0,128)]
SIZES = [(2, '1'), (5, '2'), (10, '3')]

def draw_ui():
    pygame.draw.rect(screen, (220, 220, 220), (0, 0, SIDEBAR_WIDTH, HEIGHT))
    pygame.draw.line(screen, (100, 100, 100), (SIDEBAR_WIDTH, 0), (SIDEBAR_WIDTH, HEIGHT), 2)
    for i, (name, t_id) in enumerate(TOOLS):
        btn_rect = pygame.Rect(10, 50 + i*35, 110, 30)
        bg = (160, 160, 160) if tool == t_id else (190, 190, 190)
        pygame.draw.rect(screen, bg, btn_rect, border_radius=4)
        txt = ui_font.render(name, True, (0, 0, 0))
        screen.blit(txt, (btn_rect.centerx - txt.get_width()//2, btn_rect.centery - txt.get_height()//2))
    for i, c in enumerate(COLORS):
        r_idx, c_idx = divmod(i, 2)
        c_rect = pygame.Rect(25 + c_idx*45, 450 + r_idx*45, 35, 35)
        pygame.draw.rect(screen, c, c_rect, border_radius=3)
        if color == c: pygame.draw.rect(screen, (0, 120, 255), c_rect, 3, border_radius=3)
    for i, (s, label) in enumerate(SIZES):
        s_rect = pygame.Rect(15 + i*35, 650, 30, 30)
        bg = (160, 160, 160) if thickness == s else (190, 190, 190)
        pygame.draw.rect(screen, bg, s_rect, border_radius=4)
        txt = ui_font.render(label, True, (0, 0, 0))
        screen.blit(txt, (s_rect.centerx - txt.get_width()//2, s_rect.centery - txt.get_height()//2))

running = True
while running:
    m_pos = pygame.mouse.get_pos()
    for event in pygame.event.get():
        if event.type == pygame.QUIT: running = False
        elif event.type == pygame.KEYDOWN:
            if typing:
                if event.key == pygame.K_RETURN:
                    canvas.blit(draw_font.render(text_input, True, color), text_pos)
                    typing = False
                elif event.key == pygame.K_ESCAPE: typing = False
                elif event.key == pygame.K_BACKSPACE: text_input = text_input[:-1]
                else: text_input += event.unicode
            else:
                if event.key == pygame.K_s and (pygame.key.get_mods() & pygame.KMOD_CTRL):
                    pygame.image.save(canvas, f"save_{datetime.datetime.now().strftime('%H%M%S')}.png")
                if event.key == pygame.K_1: thickness = 2
                elif event.key == pygame.K_2: thickness = 5
                elif event.key == pygame.K_3: thickness = 10
        elif event.type == pygame.MOUSEBUTTONDOWN:
            if event.button == 1:
                if m_pos[0] < SIDEBAR_WIDTH:
                    for i, (_, t_id) in enumerate(TOOLS):
                        if pygame.Rect(10, 50 + i*35, 110, 30).collidepoint(m_pos): tool = t_id
                    for i, c in enumerate(COLORS):
                        r, ci = divmod(i, 2)
                        if pygame.Rect(25 + ci*45, 450 + r*45, 35, 35).collidepoint(m_pos): color = c
                    for i, (s, _) in enumerate(SIZES):
                        if pygame.Rect(15 + i*35, 650, 30, 30).collidepoint(m_pos): thickness = s
                else:
                    if tool == 'text': typing, text_pos, text_input = True, event.pos, ""
                    elif tool == 'fill': flood_fill(canvas, event.pos, color)
                    else: drawing, start_pos, last_pos = True, event.pos, event.pos
        elif event.type == pygame.MOUSEMOTION and drawing:
            if tool in ['pencil', 'eraser']:
                dc = (255, 255, 255) if tool == 'eraser' else color
                pygame.draw.line(canvas, dc, last_pos, event.pos, thickness)
                last_pos = event.pos
        elif event.type == pygame.MOUSEBUTTONUP and event.button == 1 and drawing:
            drawing = False
            if tool not in ['pencil', 'eraser', 'fill', 'text']:
                draw_shape(canvas, tool, start_pos, event.pos, color, thickness)

    screen.fill((255, 255, 255))
    screen.blit(canvas, (0, 0))
    if drawing and tool not in ['pencil', 'eraser', 'fill', 'text']:
        draw_shape(screen, tool, start_pos, m_pos, color, thickness)
    if typing: screen.blit(draw_font.render(text_input + "|", True, color), text_pos)
    draw_ui()
    pygame.display.flip()
    clock.tick(60)
pygame.quit()