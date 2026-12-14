"""
自動產生 playlists.json

用法：把音樂照「一個資料夾 = 一個歌單」放進 music/，然後執行
    python3 make_playlists.py      （Mac）
    python make_playlists.py       （Windows）

    music/
      放鬆/
        cover.jpg          ← 歌單封面（可省略）
        周杰倫 - 晴天.mp3   ← 檔名「演出者 - 歌名」會自動拆開
        雨聲.mp3
      開車/
        ...

已經寫在 playlists.json 裡的歌單說明（description）會保留。
"""
import json
from pathlib import Path
from urllib.parse import quote

ROOT = Path(__file__).parent
MUSIC = ROOT / "music"
OUT = ROOT / "playlists.json"
AUDIO = {".mp3", ".m4a", ".aac", ".ogg", ".opus", ".wav", ".flac"}
COVERS = ["cover.jpg", "cover.jpeg", "cover.png", "cover.webp"]

old = {}
if OUT.exists():
    try:
        old = {p["name"]: p for p in json.loads(OUT.read_text("utf-8")).get("playlists", [])}
    except Exception:
        pass

def url(p: Path) -> str:
    return "/".join(quote(part) for part in p.relative_to(ROOT).parts)

playlists = []
for folder in sorted(d for d in MUSIC.iterdir() if d.is_dir()):
    tracks = []
    for f in sorted(folder.iterdir()):
        if f.suffix.lower() not in AUDIO:
            continue
        stem = f.stem
        artist, title = (stem.split(" - ", 1) if " - " in stem else ("", stem))
        tracks.append({"title": title.strip(), "artist": artist.strip(), "src": url(f)})
    cover = next((url(folder / c) for c in COVERS if (folder / c).exists()), "")
    pl = {"name": folder.name, "description": old.get(folder.name, {}).get("description", ""),
          "cover": cover, "tracks": tracks}
    playlists.append(pl)
    print(f"  {folder.name}: {len(tracks)} 首")

OUT.write_text(json.dumps({"playlists": playlists}, ensure_ascii=False, indent=2), "utf-8")
print(f"完成，已寫入 {OUT.name}（{len(playlists)} 個歌單）")
