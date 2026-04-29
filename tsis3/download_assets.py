"""
Download and prepare CC0 game assets from the internet.

This script fetches permissive-licensed (CC0 / public domain) art packs from
OpenGameArt and writes the required files into ./assets with the exact names
expected by the game.

Run:
  python download_assets.py
"""

from __future__ import annotations

import io
import sys
import zipfile
from dataclasses import dataclass
from pathlib import Path
from typing import Iterable, Optional
from urllib.request import urlopen

from PIL import Image, ImageOps


ASSETS_DIR = Path(__file__).parent / "assets"


@dataclass(frozen=True)
class RemoteFile:
    url: str
    kind: str  # "zip" | "png"


REMOTES: dict[str, RemoteFile] = {
    # Kenney - Racing Pack (CC0) via OpenGameArt mirror
    "racing_pack": RemoteFile("https://opengameart.org/sites/default/files/racing-pack.zip", "zip"),
    # Kenney - Game Icons (CC0)
    "kenney_icons": RemoteFile("https://opengameart.org/sites/default/files/Kenney_gameIcons.zip", "zip"),
    # CC0 shield icons collection
    "cc0_shields": RemoteFile("https://opengameart.org/sites/default/files/shield-ocal.zip", "zip"),
    # CC0 currency icons collection
    "cc0_currency": RemoteFile("https://opengameart.org/sites/default/files/currency-ocal_20201221.zip", "zip"),
    # CC0 lightning PNG (used for nitro)
    "lightning": RemoteFile("https://opengameart.org/sites/default/files/l1.png", "png"),
}


def _download_bytes(url: str) -> bytes:
    with urlopen(url) as r:  # noqa: S310 (trusted fixed URLs)
        return r.read()


def _read_zip(remote: RemoteFile) -> zipfile.ZipFile:
    data = _download_bytes(remote.url)
    return zipfile.ZipFile(io.BytesIO(data))


def _read_png(remote: RemoteFile) -> Image.Image:
    data = _download_bytes(remote.url)
    return Image.open(io.BytesIO(data)).convert("RGBA")


def _zip_read_image(z: zipfile.ZipFile, member: str) -> Image.Image:
    with z.open(member) as f:
        return Image.open(f).convert("RGBA")


def _ensure_dir(p: Path) -> None:
    p.mkdir(parents=True, exist_ok=True)


def _save_png(img: Image.Image, path: Path) -> None:
    _ensure_dir(path.parent)
    img.save(path, "PNG")


def _tint_rgba(img: Image.Image, rgb: tuple[int, int, int]) -> Image.Image:
    """
    Colorize an icon-like image.
    Keeps original alpha while mapping luminance -> target color.
    """
    alpha = img.getchannel("A")
    gray = ImageOps.grayscale(img)
    tinted = ImageOps.colorize(gray, black=(0, 0, 0), white=rgb).convert("RGBA")
    tinted.putalpha(alpha)
    return tinted


def _pick_first_existing(z: zipfile.ZipFile, candidates: Iterable[str]) -> str:
    names = set(z.namelist())
    for c in candidates:
        if c in names:
            return c
    raise FileNotFoundError(f"None of the candidates were found in zip: {candidates}")


def main() -> int:
    ASSETS_DIR.mkdir(parents=True, exist_ok=True)

    print("Downloading packs...")
    racing = _read_zip(REMOTES["racing_pack"])
    icons = _read_zip(REMOTES["kenney_icons"])
    shields = _read_zip(REMOTES["cc0_shields"])
    currency = _read_zip(REMOTES["cc0_currency"])
    lightning = _read_png(REMOTES["lightning"])

    # Cars (Kenney Racing Pack)
    car_map: dict[str, str] = {
        "player_car_red.png": "PNG/Cars/car_red_1.png",
        "player_car_blue.png": "PNG/Cars/car_blue_1.png",
        "player_car_green.png": "PNG/Cars/car_green_1.png",
        "player_car_yellow.png": "PNG/Cars/car_yellow_1.png",
        "traffic_car.png": "PNG/Cars/car_black_1.png",
    }
    for out_name, member in car_map.items():
        img = _zip_read_image(racing, member)
        _save_png(img, ASSETS_DIR / out_name)

    # Obstacles (Kenney Racing Pack)
    barrel_member = _pick_first_existing(
        racing,
        [
            "PNG/Objects/barrel_red.png",
            "PNG/Objects/barrel_blue.png",
        ],
    )
    pothole_member = _pick_first_existing(
        racing,
        [
            # No pothole in pack; oil spill works well as a pothole-like hazard.
            "PNG/Objects/oil.png",
        ],
    )
    _save_png(_zip_read_image(racing, barrel_member), ASSETS_DIR / "barrel.png")
    _save_png(_zip_read_image(racing, pothole_member), ASSETS_DIR / "pothole.png")

    # Coin (CC0 currency icons)
    coin_member = _pick_first_existing(currency, ["32x32/coin_01_gold.png", "32x32/coin_02_gold.png"])
    _save_png(_zip_read_image(currency, coin_member), ASSETS_DIR / "coin.png")

    # Nitro (CC0 lightning image, tinted blue)
    _save_png(_tint_rgba(lightning, (70, 170, 255)), ASSETS_DIR / "nitro.png")

    # Shield (CC0 shield icons)
    shield_member = _pick_first_existing(shields, ["32x32/kite_shield_01.png", "32x32/viking_shield.png"])
    _save_png(_zip_read_image(shields, shield_member), ASSETS_DIR / "shield.png")

    # Repair/Boost/Slow (Kenney Game Icons, tinted)
    plus_member = _pick_first_existing(icons, ["PNG/Black/2x/plus.png", "PNG/Black/1x/plus.png"])
    arrow_member = _pick_first_existing(icons, ["PNG/Black/2x/arrowUp.png", "PNG/Black/2x/arrowRight.png"])
    slow_member = _pick_first_existing(icons, ["PNG/Black/2x/pause.png", "PNG/Black/2x/stop.png"])

    repair = _tint_rgba(_zip_read_image(icons, plus_member), (60, 220, 100))
    boost = _tint_rgba(_zip_read_image(icons, arrow_member), (80, 230, 90))
    slow = _tint_rgba(_zip_read_image(icons, slow_member), (220, 60, 60))

    _save_png(repair, ASSETS_DIR / "repair.png")
    _save_png(boost, ASSETS_DIR / "boost.png")
    _save_png(slow, ASSETS_DIR / "slow.png")

    # Extra: provide a distinct "boost" effect icon (green arrow) and "slow" (red pause).
    # If you later swap art, keep filenames stable.

    print("Done. Wrote files:")
    for p in sorted(ASSETS_DIR.glob("*.png")):
        print(" -", p.name)

    return 0


if __name__ == "__main__":
    raise SystemExit(main())

