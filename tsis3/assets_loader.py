from __future__ import annotations

from dataclasses import dataclass
from pathlib import Path
from typing import Dict, Tuple

import pygame

Size = Tuple[int, int]


@dataclass(frozen=True)
class AssetDef:
    key: str
    filename: str
    size: Size
    fallback_color: Tuple[int, int, int]


_SIZES: dict[str, Size] = {
    "cars": (40, 70),
    "coin": (20, 20),
    "obstacles": (30, 30),
    "bonuses": (25, 25),
}

ASSET_DEFS: tuple[AssetDef, ...] = (
    AssetDef("player_red", "player_car_red.png", _SIZES["cars"], (220, 50, 50)),
    AssetDef("player_blue", "player_car_blue.png", _SIZES["cars"], (60, 120, 255)),
    AssetDef("player_green", "player_car_green.png", _SIZES["cars"], (60, 200, 100)),
    AssetDef("player_yellow", "player_car_yellow.png", _SIZES["cars"], (240, 210, 60)),
    AssetDef("traffic_car", "traffic_car.png", _SIZES["cars"], (150, 150, 150)),
    AssetDef("barrel", "barrel.png", _SIZES["obstacles"], (140, 90, 40)),
    AssetDef("pothole", "pothole.png", _SIZES["obstacles"], (60, 60, 60)),
    AssetDef("coin", "coin.png", _SIZES["coin"], (255, 214, 60)),
    AssetDef("nitro", "nitro.png", _SIZES["bonuses"], (70, 170, 255)),
    AssetDef("shield", "shield.png", _SIZES["bonuses"], (60, 140, 255)),
    AssetDef("repair", "repair.png", _SIZES["bonuses"], (60, 220, 100)),
    AssetDef("boost", "boost.png", _SIZES["bonuses"], (80, 230, 90)),
    AssetDef("slow", "slow.png", _SIZES["bonuses"], (220, 60, 60)),
)


def _placeholder_surface(size: Size, color: Tuple[int, int, int], label: str | None = None) -> pygame.Surface:
    surf = pygame.Surface(size, flags=pygame.SRCALPHA)
    surf.fill((0, 0, 0, 0))

    rect = surf.get_rect()
    r = min(8, rect.w // 4, rect.h // 4)
    pygame.draw.rect(surf, (*color, 220), rect, border_radius=r)
    pygame.draw.rect(surf, (0, 0, 0, 180), rect, width=1, border_radius=r)
    pygame.draw.line(surf, (255, 255, 255, 80), rect.topleft, rect.bottomright, 2)
    pygame.draw.line(surf, (255, 255, 255, 80), rect.topright, rect.bottomleft, 2)

    if label:
        try:
            if not pygame.font.get_init():
                pygame.font.init()
            font = pygame.font.Font(None, 14)
            text = font.render(label, True, (10, 10, 10))
            surf.blit(text, text.get_rect(center=rect.center))
        except Exception:
            pass

    return surf


def _load_image(path: Path) -> pygame.Surface:
    surf = pygame.image.load(str(path))
    try:
        return surf.convert_alpha()
    except pygame.error:
        try:
            return surf.convert()
        except pygame.error:
            return surf


def _load_and_scale(path: Path, size: Size) -> pygame.Surface:
    img = _load_image(path)
    if img.get_size() != size:
        img = pygame.transform.smoothscale(img, size)
    return img


def load_assets(assets_dir: str | Path = "assets") -> Dict[str, pygame.Surface]:
    base = Path(assets_dir)
    out: Dict[str, pygame.Surface] = {}

    for a in ASSET_DEFS:
        p = base / a.filename
        try:
            if p.exists():
                out[a.key] = _load_and_scale(p, a.size)
            else:
                out[a.key] = _placeholder_surface(a.size, a.fallback_color, label=a.key)
        except Exception:
            out[a.key] = _placeholder_surface(a.size, a.fallback_color, label=a.key)

    return out