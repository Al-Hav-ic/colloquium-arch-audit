"""Render reproducible terminal screenshots for the colloquium report.

The script runs the real artisan commands, stores their UTF-8 output in
docs/audit/*.txt, and draws terminal-style PNG images with the local project
path in the prompt. No third-party terminal emulator is required.
"""

from __future__ import annotations

import os
import re
import subprocess
from pathlib import Path

from PIL import Image, ImageDraw, ImageFont

BASE = Path(r"D:\PhPLabs\colloquium")
AUDIT = BASE / "docs" / "audit"
PHP = Path(r"D:\PhPLabs\_tools\php\php.exe")
FONT_PATH = Path(r"C:\Windows\Fonts\CascadiaMono.ttf")

BG = "#0C0C0C"
TITLE_BG = "#202020"
TITLE_FG = "#CCCCCC"
PROMPT_FG = "#4FC1FF"
COMMAND_FG = "#FFFFFF"
OUTPUT_FG = "#D4D4D4"
MUTED_FG = "#808080"
OK_FG = "#6A9955"
ERR_FG = "#F44747"
ACCENT = "#3B78FF"

SCALE = 2
FONT_SIZE = 12 * SCALE
LINE_HEIGHT = 16 * SCALE
PAD_X = 12 * SCALE
PAD_Y = 9 * SCALE
TITLE_H = 30 * SCALE

ANSI_RE = re.compile(r"\x1b\[[0-9;]*[A-Za-z]")
ARROW_RE = re.compile(r"[\u21c2\u21b3]")


def run_artisan(args: list[str], columns: int = 120) -> str:
    env = os.environ.copy()
    env["COLUMNS"] = str(columns)
    proc = subprocess.run(
        [str(PHP), "artisan", *args],
        cwd=BASE,
        capture_output=True,
        env=env,
        check=False,
    )
    text = proc.stdout.decode("utf-8", errors="replace")
    text = ANSI_RE.sub("", text).replace("\r\n", "\n").replace("\r", "\n")
    return text.strip("\n")


def save_text(name: str, text: str) -> Path:
    path = AUDIT / name
    path.write_text(text + "\n", encoding="utf-8", newline="\n")
    return path


def split_at_route_boundaries(lines: list[str], parts: int) -> list[list[str]]:
    """Split route:list output into balanced chunks at route-start lines."""
    route_start = re.compile(r"^\s{2}[A-Z]{3,7}(?:\|[A-Z]+)?\s{2,}")
    starts = [i for i, line in enumerate(lines) if route_start.match(line)]
    cuts = [0]
    for part in range(1, parts):
        wanted = round(len(lines) * part / parts)
        candidates = [i for i in starts if i > cuts[-1] + 10]
        if not candidates:
            break
        cuts.append(min(candidates, key=lambda i: abs(i - wanted)))
    cuts.append(len(lines))

    chunks: list[list[str]] = []
    for start, end in zip(cuts, cuts[1:]):
        chunk = [line for line in lines[start:end] if line.strip() != ""]
        if chunk:
            chunks.append(chunk)
    return chunks


def load_font(size: int, bold: bool = False) -> ImageFont.FreeTypeFont:
    path = FONT_PATH if not bold else Path(r"C:\Windows\Fonts\CascadiaMono.ttf")
    return ImageFont.truetype(str(path), size)


def text_width(draw: ImageDraw.ImageDraw, text: str, font: ImageFont.FreeTypeFont) -> int:
    return int(draw.textlength(text, font=font))


def render_terminal(
    lines: list[str],
    out_name: str,
    title: str,
    command: str | None = None,
    continuation: bool = False,
) -> Path:
    body_lines: list[tuple[str, str]] = []
    if continuation:
        body_lines.append(("... (продовження виводу)", MUTED_FG))
    for line in lines:
        # Cascadia Mono has no U+21C2 glyph; use a supported down arrow that
        # keeps the visual meaning of Laravel's middleware tree.
        line = line.replace("\u21c2", "\u2193").replace("\u21b3", "\u2193")
        color = OUTPUT_FG
        stripped = line.strip()
        if ARROW_RE.match(stripped) or stripped.startswith("\u2193"):
            color = MUTED_FG
        if stripped.startswith("INFO") and "success" in stripped.lower():
            color = OK_FG
        if stripped.startswith("PASS"):
            color = OK_FG
        if stripped.startswith("FAIL"):
            color = ERR_FG
        body_lines.append((line, color))

    font = load_font(FONT_SIZE)
    bold = load_font(FONT_SIZE, bold=True)
    dummy = Image.new("RGB", (1, 1))
    measure = ImageDraw.Draw(dummy)

    all_text = [text for text, _ in body_lines]
    if command:
        all_text.append(command)
    max_width = max(text_width(measure, text, font) for text in all_text)
    width = max(880 * SCALE, max_width + PAD_X * 2)
    rows = len(body_lines) + (1 if command else 0)
    height = TITLE_H + PAD_Y * 2 + rows * LINE_HEIGHT

    image = Image.new("RGB", (width, height), BG)
    draw = ImageDraw.Draw(image)

    # Title bar.
    draw.rectangle([0, 0, width, TITLE_H], fill=TITLE_BG)
    for index, color in enumerate(("#FF5F57", "#FEBC2E", "#28C840")):
        cx = 11 * SCALE + index * 14 * SCALE
        cy = TITLE_H // 2
        radius = 4 * SCALE
        draw.ellipse([cx - radius, cy - radius, cx + radius, cy + radius], fill=color)

    title_font = load_font(10 * SCALE)
    title_w = text_width(draw, title, title_font)
    draw.text(((width - title_w) / 2, (TITLE_H - 10 * SCALE) / 2 - 2 * SCALE), title, fill=TITLE_FG, font=title_font)

    y = TITLE_H + PAD_Y
    if command:
        prompt = "PS D:\\PhPLabs\\colloquium> "
        draw.text((PAD_X, y), prompt, fill=PROMPT_FG, font=font)
        prompt_w = text_width(draw, prompt, font)
        draw.text((PAD_X + prompt_w, y), command, fill=COMMAND_FG, font=bold)
        y += LINE_HEIGHT

    for text, color in body_lines:
        draw.text((PAD_X, y), text, fill=color, font=font)
        y += LINE_HEIGHT

    # Thin accent line under the title bar.
    draw.rectangle([0, TITLE_H, width, TITLE_H + SCALE], fill=ACCENT)

    out_path = AUDIT / out_name
    image.save(out_path, "PNG", optimize=True)
    return out_path


def main() -> None:
    AUDIT.mkdir(parents=True, exist_ok=True)

    route_list = run_artisan(["route:list", "--except-vendor", "-v"], columns=120)
    save_text("route-list.txt", route_list)

    route_cache = run_artisan(["route:cache"])
    save_text("route-cache.txt", route_cache)
    route_clear = run_artisan(["route:clear"])
    save_text("route-clear.txt", route_clear)

    tests = run_artisan(
        ["test", "--filter=ProductWebAndApiConsistencyTest|PersistenceProtectionTest"]
    )
    save_text("tests.txt", tests)

    lines = route_list.splitlines()
    chunks = split_at_route_boundaries(lines, 4)
    total = len(chunks)
    for index, chunk in enumerate(chunks, start=1):
        render_terminal(
            chunk,
            f"route-list-{index}.png",
            f"Windows PowerShell — route:list (частина {index}/{total})",
            command="php artisan route:list --except-vendor -v" if index == 1 else None,
            continuation=index > 1,
        )

    render_terminal(
        route_cache.splitlines(),
        "route-cache.png",
        "Windows PowerShell — D:\\PhPLabs\\colloquium",
        command="php artisan route:cache",
    )
    render_terminal(
        route_clear.splitlines(),
        "route-clear.png",
        "Windows PowerShell — D:\\PhPLabs\\colloquium",
        command="php artisan route:clear",
    )
    render_terminal(
        tests.splitlines(),
        "tests.png",
        "Windows PowerShell — тестування Web + API",
        command='php artisan test --filter="ProductWebAndApiConsistencyTest|PersistenceProtectionTest"',
    )

    print("Generated:")
    for path in sorted(AUDIT.glob("*.png")):
        print(f"  {path.name}: {path.stat().st_size} bytes")


if __name__ == "__main__":
    main()
