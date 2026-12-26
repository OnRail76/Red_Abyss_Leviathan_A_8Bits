"""Celdas válidas de ANTIC 4 ('.1234'): 3 y 4 no se mezclan."""
import os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import numpy as np
from PIL import Image, ImageEnhance, ImageFilter
from pal import atari_rgb
from canvas import C

def fix(c):
    """celdas con 3 y 4: gana el más numeroso (el otro pasa a 2)"""
    for cy in range(0, c.h, 8):
        for cx in range(0, c.w, 4):
            f = [(x, y) for y in range(cy, cy + 8) for x in range(cx, cx + 4)]
            n3 = sum(c.p[y][x] == '3' for x, y in f); n4 = sum(c.p[y][x] == '4' for x, y in f)
            if n3 and n4:
                lose = '3' if n4 * 1.5 >= n3 else '4'
                for x, y in f:
                    if c.p[y][x] == lose: c.p[y][x] = '2'
    return c
