import pygame
import math
from collections import deque

def get_normalized_rect(p1, p2):
    return pygame.Rect(min(p1[0], p2[0]), min(p1[1], p2[1]), abs(p1[0] - p2[0]), abs(p1[1] - p2[1]))

def flood_fill(surface, start_pos, fill_color):
    try:
        target_color = surface.get_at(start_pos)
    except IndexError: return
    if target_color == fill_color: return
    width, height = surface.get_size()
    q = deque([start_pos])
    surface.lock()
    while q:
        x, y = q.popleft()
        if 0 <= x < width and 0 <= y < height:
            if surface.get_at((x, y)) == target_color:
                surface.set_at((x, y), fill_color)
                q.append((x - 1, y)); q.append((x + 1, y))
                q.append((x, y - 1)); q.append((x, y + 1))
    surface.unlock()

def draw_shape(surface, current_tool, start, end, draw_color, draw_thickness):
    rect = get_normalized_rect(start, end)
    if current_tool == 'line':
        pygame.draw.line(surface, draw_color, start, end, draw_thickness)
    elif current_tool == 'rect':
        pygame.draw.rect(surface, draw_color, rect, draw_thickness)
    elif current_tool == 'circle':
        rad = int(math.hypot(end[0]-start[0], end[1]-start[1]))
        if rad > 0: pygame.draw.circle(surface, draw_color, start, rad, min(draw_thickness, rad))
    elif current_tool == 'square':
        side = max(abs(end[0]-start[0]), abs(end[1]-start[1]))
        s_rect = pygame.Rect(start[0], start[1], side if end[0]>start[0] else -side, side if end[1]>start[1] else -side)
        s_rect.normalize()
        pygame.draw.rect(surface, draw_color, s_rect, draw_thickness)
    elif current_tool == 'right_tri':
        pygame.draw.polygon(surface, draw_color, [start, (start[0], end[1]), end], draw_thickness)
    elif current_tool == 'eq_tri':
        pts = [(start[0] + (end[0]-start[0])//2, start[1]), (start[0], end[1]), (end[0], end[1])]
        pygame.draw.polygon(surface, draw_color, pts, draw_thickness)
    elif current_tool == 'rhombus':
        mid_x, mid_y = (start[0]+end[0])//2, (start[1]+end[1])//2
        pts = [(mid_x, start[1]), (end[0], mid_y), (mid_x, end[1]), (start[0], mid_y)]
        pygame.draw.polygon(surface, draw_color, pts, draw_thickness)