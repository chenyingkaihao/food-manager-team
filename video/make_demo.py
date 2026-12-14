"""
生成 Food Manager 团队项目演示视频（技术演示段）。

流程：PIL 渲染 1080p 画面 -> Windows SAPI(Zira, en-US) 生成英文旁白 wav
     -> ffmpeg 把「静帧 + 音轨」编码成 mp4 -> concat 拼接成片。

用法：
    python video/make_demo.py

输出：
    video/final/food-manager-demo.mp4
    video/build/*.png   各段画面
    video/build/*.wav   各段旁白
"""

from __future__ import annotations

import shutil
import subprocess
import sys
import wave
from pathlib import Path

from PIL import Image, ImageDraw, ImageFont

ROOT = Path(__file__).resolve().parent.parent
BUILD = ROOT / "video" / "build"
FINAL = ROOT / "video" / "final"
ASSETS = ROOT / "video" / "assets"

FFMPEG = Path(r"D:\dshtest\_tools\bin\ffmpeg.exe")
MONO = Path(r"C:\Windows\Fonts\consola.ttf")
MONO_BOLD = Path(r"C:\Windows\Fonts\consolab.ttf")

W, H = 1920, 1080
BG = (13, 17, 23)
FG = (201, 209, 217)
GREEN = (126, 231, 135)
BLUE = (88, 166, 255)
YELLOW = (210, 168, 255)
GREY = (139, 148, 158)


def say(text: str, out_wav: Path, rate: int = 0, voice: str = "Microsoft Zira Desktop") -> None:
    """用 Windows SAPI 合成英文旁白。rate=-2..2 调语速。

    旁白文本先落成 UTF-8 临时文件，再让 PowerShell 读回来 —— 这样引号、
    逗号、中文标点都不会破坏 PowerShell 的参数转义。
    """
    txt = out_wav.with_suffix(".txt")
    txt.write_text(text, encoding="utf-8")
    ps = f"""
Add-Type -AssemblyName System.Speech
$s = New-Object System.Speech.Synthesis.SpeechSynthesizer
$s.SelectVoice('{voice}')
$s.Rate = {rate}
$s.Volume = 100
$s.SetOutputToWaveFile('{out_wav}')
$text = [System.IO.File]::ReadAllText('{txt}', [System.Text.Encoding]::UTF8)
$s.Speak($text)
$s.Dispose()
"""
    subprocess.run(["powershell", "-NoProfile", "-Command", ps], check=True,
                   stdout=subprocess.DEVNULL, stderr=subprocess.PIPE)


def wav_seconds(path: Path) -> float:
    with wave.open(str(path), "rb") as f:
        return f.getnframes() / float(f.getframerate())


def canvas() -> tuple[Image.Image, ImageDraw.ImageDraw]:
    img = Image.new("RGB", (W, H), BG)
    return img, ImageDraw.Draw(img)


def font(size: int, bold: bool = False) -> ImageFont.FreeTypeFont:
    f = MONO_BOLD if bold and MONO_BOLD.exists() else MONO
    return ImageFont.truetype(str(f), size)


def draw_terminal_frame(lines: list[str], label: str) -> Image.Image:
    """把一串终端文本渲染成「深色终端窗口」样式的 1080p 画面。"""
    img, d = canvas()
    # 窗口外框
    d.rounded_rectangle([60, 50, W - 60, H - 50], radius=18, fill=(22, 27, 34), outline=(48, 54, 61), width=2)
    # 标题栏
    d.rounded_rectangle([60, 50, W - 60, 110], radius=18, fill=(33, 38, 45))
    d.rectangle([60, 90, W - 60, 110], fill=(33, 38, 45))
    for i, c in enumerate([(255, 95, 86), (255, 189, 46), (39, 201, 63)]):
        d.ellipse([100 + i * 34, 70, 120 + i * 34, 90], fill=c)
    d.text((W / 2 - 260, 68), label, font=font(26), fill=GREY)

    # 正文
    f = font(25)
    y = 140
    for line in lines:
        color = FG
        s = line
        if s.strip().startswith("==="):
            color = GREY
        elif s.strip().startswith("[") and "]" in s:
            color = BLUE
        elif "Select:" in s:
            color = GREEN
        elif "√" in s or " dishes" in s:
            color = GREEN
        elif "found" in s.lower() or "Found" in s:
            color = YELLOW
        elif s.strip().startswith("âˆš"):
            color = GREEN
        d.text((110, y), s.expandtabs(4), font=f, fill=color)
        y += 37
    # 底部水印
    d.text((110, H - 95), "Dragon Group  ·  Food Manager  ·  Programming Fundamentals 1  ·  2026",
           font=font(22), fill=(90, 98, 108))
    return img


def draw_slide(title: str, bullets: list[tuple[str, str]], subtitle: str = "") -> Image.Image:
    """通用幻灯片画面：标题 + 若干（左侧标签, 右侧说明）行。"""
    img, d = canvas()
    d.rectangle([0, 0, W, 8], fill=BLUE)
    d.text((110, 120), title, font=font(64, bold=True), fill=(240, 246, 252))
    d.line([110, 210, 300, 210], fill=BLUE, width=4)
    if subtitle:
        d.text((110, 240), subtitle, font=font(30), fill=GREY)
    y = 330
    for label, text in bullets:
        d.text((130, y), label, font=font(34, bold=True), fill=BLUE)
        d.text((520, y), text, font=font(34), fill=(220, 228, 236))
        y += 92
    d.text((110, H - 95), "Dragon Group  ·  Food Manager  ·  Programming Fundamentals 1  ·  2026",
           font=font(24), fill=(90, 98, 108))
    return img


def draw_member(name: str, role: str, detail: str, pct: str) -> Image.Image:
    img, d = canvas()
    d.rectangle([0, 0, W, 8], fill=GREEN)
    d.text((110, 150), name, font=font(88, bold=True), fill=(240, 246, 252))
    d.text((110, 290), role, font=font(42), fill=GREEN)
    d.text((110, 380), detail, font=font(32), fill=(200, 210, 220))
    d.text((110, 470), f"Contribution: {pct}", font=font(34), fill=YELLOW)
    d.text((110, H - 95), "Dragon Group  ·  Food Manager  ·  Programming Fundamentals 1  ·  2026",
           font=font(24), fill=(90, 98, 108))
    return img


def fit(image: Image.Image, seconds: float, audio: Path | None, out: Path) -> None:
    """静帧 + 音轨 -> mp4。无音轨时补等长静音，保证每段都有音轨。"""
    cmd = [str(FFMPEG), "-y", "-loop", "1", "-i", str(image)]
    if audio is not None:
        cmd += ["-i", str(audio)]
    else:
        cmd += ["-f", "lavfi", "-i", "anullsrc=r=44100:cl=stereo"]
    cmd += [
        "-t", f"{seconds:.2f}", "-r", "30",
        "-c:v", "libx264", "-preset", "medium", "-crf", "20",
        "-pix_fmt", "yuv420p", "-vf", "scale=1920:1080",
        "-c:a", "aac", "-b:a", "160k", "-ar", "44100", "-ac", "2",
        "-shortest", str(out),
    ]
    subprocess.run(cmd, check=True, stdout=subprocess.DEVNULL, stderr=subprocess.PIPE)


def main() -> None:
    if not FFMPEG.exists():
        sys.exit(f"ffmpeg not found: {FFMPEG}")
    BUILD.mkdir(parents=True, exist_ok=True)
    FINAL.mkdir(parents=True, exist_ok=True)
    for old in BUILD.glob("*.mp4"):
        old.unlink()

    parts: list[Path] = []

    def segment(idx: int, image: Image.Image, narration: str, pad: float = 0.9, rate: int = 0) -> None:
        png = BUILD / f"{idx:02d}.png"
        wav = BUILD / f"{idx:02d}.wav"
        mp4 = BUILD / f"{idx:02d}.mp4"
        image.save(png)
        say(narration, wav, rate=rate)
        seconds = wav_seconds(wav) + pad
        fit(png, seconds, wav, mp4)
        parts.append(mp4)
        print(f"  segment {idx:02d}: {seconds:5.1f}s  {narration[:60]}")

    # 01 片头
    title = Image.open(ASSETS / "title.png").convert("RGB").resize((W, H))
    png = BUILD / "00.png"
    title.save(png)
    wav = BUILD / "00.wav"
    say(
        "Dragon Group presents Food Manager: a command line dish management system "
        "written in pure Python, as our team project for Programming Fundamentals One.",
        wav,
    )
    fit(png, wav_seconds(wav) + 1.0, wav, BUILD / "00.mp4")
    parts.append(BUILD / "00.mp4")

    # 02 架构
    segment(
        2,
        draw_slide(
            "Architecture",
            [
                ("main.py", "entry point: parses arguments, wires the layers together"),
                ("ui.py", "menu 0-11, input validation, table rendering"),
                ("service.py", "pure functions: add / edit / delete / search / filter / sort"),
                ("storage.py", "atomic JSON writes, CSV export"),
                ("models.py", "Dish dataclass with field validation"),
                ("tests/", "104 unit tests, standard library unittest only"),
            ],
            "Four layers, no third-party dependencies.",
        ),
        "The project is split into five modules. Main dot pie only assembles the pieces. "
        "The interface, the business rules and the storage each live in their own file, "
        "so every module can be tested on its own.",
        pad=1.4,
    )

    # 03 View all
    view_lines = [
        "  data file: data/dishes.json  (11 dishes)",
        "",
        "  ====================================================",
        "           Food Manager  v1.5",
        "  ====================================================",
        "  Select: 1",
        "  ID   Dish                 Category     Price     Spicy    Rating  Stock",
        "  ------------------------------------------------------------------------",
        "  1    Mapo Tofu            Sichuan         ¥28.00 Medium       4.8 √",
        "  2    Kung Pao Chicken     Sichuan         ¥32.00 Medium       4.6 √",
        "  3    Twice-Cooked Pork    Sichuan         ¥36.00 Medium       4.7 √",
        "  4    White Cut Chicken    Cantonese       ¥48.00 -            4.5 √",
        "  5    Har Gow              Cantonese       ¥22.00 -            4.9 √",
        "  6    Chilli Fish Head     Hunan           ¥68.00 Hot          4.6 √",
        "  7    Beef with Chilli     Hunan           ¥58.00 Hot          4.4 ×",
        "  8    Sweet & Sour Pork    Northeastern    ¥38.00 -            4.3 √",
        "  9    Salmon Sashimi       Japanese        ¥88.00 -            4.7 √",
        "  10   Tiramisu             Western         ¥26.00 -            4.8 √",
        "  11   Sour Plum Drink      Drinks           ¥8.00 -            4.2 √",
        "  11 dishes",
    ]
    segment(
        3,
        draw_terminal_frame(view_lines, "cmd  —  python main.py"),
        "Option one lists every dish in a colour coded table: identifier, name, category, price, "
        "spiciness, rating and stock. A dish that is sold out is flagged and pushed to the bottom.",
        pad=1.6,
    )

    # 04 Search
    search_lines = [
        "  Select: 5",
        "  --- Search (name / description / category / tags) ---",
        "  Keyword (space separated): tofu",
        "  Found 1 dish(es):",
        "  ID   Dish                 Category     Price     Spicy    Rating  Stock",
        "  ------------------------------------------------------------------------",
        "  1    Mapo Tofu            Sichuan         ¥28.00 Medium       4.8 √",
        "  1 dishes",
        "",
        "  Select: 6",
        "  --- Filter (Enter means no limit) ---",
        "  Categories: 1.Sichuan / 2.Cantonese / 3.Hunan / 4.Northeastern",
        "              5.Japanese / 6.Western / 7.Snacks / 8.Drinks / 9.Other",
        "  Category (number or name, Enter for default): 1",
        "  Min price:  Enter   Max price:  Enter",
        "  Found 3 dish(es) in Sichuan",
    ]
    segment(
        4,
        draw_terminal_frame(search_lines, "cmd  —  python main.py"),
        "Search and filter are pure functions in service dot pie. Search matches name, description, "
        "category and tags, and ignores upper and lower case. Filter supports category, price range "
        "and sold out dishes at the same time.",
        pad=1.6,
    )

    # 05 Statistics
    stats_lines = [
        "  Select: 8",
        "  --- Statistics ---",
        "  Total dishes: 11 (10 available)",
        "  Average price: ¥41.09",
        "  Average rating: 4.59",
        "",
        "  By category:",
        "    Sichuan      ███ 3",
        "    Cantonese    ██ 2",
        "    Hunan        ██ 2",
        "    Drinks       █ 1",
        "    Japanese     █ 1",
        "    Northeastern █ 1",
        "    Western      █ 1",
        "",
        "  Top rated:",
        "    4.9  Har Gow",
        "    4.8  Tiramisu",
        "    4.8  Mapo Tofu",
    ]
    segment(
        5,
        draw_terminal_frame(stats_lines, "cmd  —  python main.py"),
        "The statistics screen counts dishes per category, averages price and rating, and shows "
        "the three highest rated dishes.",
        pad=1.4,
    )

    # 06 Tests
    test_lines = [
        "  C:\\food-manager>python -m unittest discover -s tests -t .",
        "",
        "  ...............................................................",
        "  ......................................................",
        "  ----------------------------------------------------------------------",
        "  Ran 104 tests in 0.06s",
        "",
        "  OK",
        "",
        "  tests/test_models.py      28 tests",
        "  tests/test_storage.py     22 tests",
        "  tests/test_service.py     32 tests",
        "  tests/test_ui_flows.py    22 tests",
    ]
    segment(
        6,
        draw_terminal_frame(test_lines, "cmd  —  unit tests"),
        "One hundred and four unit tests cover the data model, atomic file storage, the business "
        "rules and the interface flows. The whole suite finishes in six hundredths of a second.",
        pad=1.4,
    )

    # 07-10 成员
    members = [
        ("Chen Yingkaihao", "Team leader  ·  UI, main and integration  ·  35%",
         "Menu, input validation, command line arguments, merges and final acceptance"),
        ("Cao Xiangtai", "Core development  ·  models, storage, service  ·  35%",
         "Dish model with validation, atomic JSON writes, search, filter, sort, statistics"),
        ("Xue Dingming", "Business logic and testing  ·  service tests  ·  25%",
         "Search and filter edge cases, test cases for the service layer"),
        ("Wu Haoyang", "Documentation and demo  ·  README, sample data  ·  5%",
         "README, sample dishes, manual acceptance checklist"),
    ]
    for idx, (name, role, detail) in enumerate(members, start=7):
        pct = role.split("·")[-1].strip()
        role_clean = "·".join(role.split("·")[:-1]).strip(" ·")
        segment(
            idx,
            draw_member(name, role_clean, detail, pct),
            f"{name}. {detail}.",
            pad=1.2,
        )

    # 11 引用
    ref = Image.open(ASSETS / "references.png").convert("RGB").resize((W, H))
    png = BUILD / "99.png"
    ref.save(png)
    wav = BUILD / "99.wav"
    say(
        "References: the official Python tutorial, the unittest framework documentation, "
        "the json and csv standard library modules, P E P eight, and the course grading rubric "
        "for the team project. Thank you for watching.",
        wav,
    )
    fit(png, wav_seconds(wav) + 1.2, wav, BUILD / "99.mp4")
    parts.append(BUILD / "99.mp4")

    # 拼接
    listfile = BUILD / "concat.txt"
    listfile.write_text("\n".join(f"file '{p.as_posix()}'" for p in parts), encoding="utf-8")
    out = FINAL / "food-manager-demo.mp4"
    subprocess.run(
        [str(FFMPEG), "-y", "-f", "concat", "-safe", "0", "-i", str(listfile),
         "-c", "copy", str(out)],
        check=True, stdout=subprocess.DEVNULL, stderr=subprocess.PIPE,
    )
    size_mb = out.stat().st_size / 1024 / 1024
    total = sum(wav_seconds(p.with_suffix(".wav")) + 1.2 for p in parts)
    print(f"\nOK  {out}  ({size_mb:.1f} MB, about {total/60:.1f} min)")


if __name__ == "__main__":
    main()
