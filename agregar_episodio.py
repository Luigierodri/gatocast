# -*- coding: utf-8 -*-
"""Agrega un episodio al feed del GATO-CAST a partir del metadata.json de un largo del Profesor Gato.
Uso: python agregar_episodio.py <carpeta_del_largo> <slug> [pubDate_ISO_UTC]
  - extrae el mp3 del render final (si no existe ep/<slug>.mp3)
  - mete el <item> en feed.xml (no duplica si el guid ya está)
No hace commit ni push."""
import json, re, subprocess, sys, glob
from datetime import datetime, timezone
from email.utils import format_datetime
from pathlib import Path
from xml.sax.saxutils import escape

AQUI = Path(__file__).parent
FFDIR = glob.glob(r"C:\Users\luigi\AppData\Local\Microsoft\WinGet\Packages\Gyan.FFmpeg_*\*\bin")[0]


def main(carpeta, slug, cuando=None):
    carpeta = Path(carpeta)
    L = json.loads((carpeta / "metadata.json").read_text(encoding="utf-8"))["largo"]
    mp3 = AQUI / "ep" / f"{slug}.mp3"
    if not mp3.exists():
        subprocess.run([f"{FFDIR}\\ffmpeg.exe", "-y", "-loglevel", "error", "-i", str(carpeta / L["archivo"]), "-vn", "-c:a", "libmp3lame",
                        "-q:a", "2", "-metadata", f"title={L['titulo']}", "-metadata", "artist=Profesor Gato", "-metadata", "album=GATO-CAST", str(mp3)], check=True)
    dur = float(subprocess.run([f"{FFDIR}\\ffprobe.exe", "-v", "error", "-show_entries", "format=duration", "-of", "csv=p=0", str(mp3)],
                               capture_output=True, text=True, check=True).stdout.strip())
    feed = (AQUI / "feed.xml").read_text(encoding="utf-8")
    guid = f"gatocast-{slug}.mp3"
    if guid in feed:
        print("ya estaba:", guid); return
    titulo = re.sub(r"\s+", " ", L["titulo"]).strip()
    desc = L["descripcion"].split("\n\n")[0].strip() + "\n\nVersión en video (YouTube): " + L.get("url", "https://www.youtube.com/@ProfesorGato")
    fecha = datetime.fromisoformat(cuando.replace("Z", "+00:00")) if cuando else datetime.now(timezone.utc)
    h, m, s = int(dur // 3600), int(dur % 3600 // 60), int(dur % 60)
    item = f"""    <item>
      <title>{escape(titulo)}</title>
      <description>{escape(desc)}</description>
      <itunes:summary>{escape(desc)}</itunes:summary>
      <enclosure url="https://luigierodri.github.io/gatocast/ep/{slug}.mp3" length="{mp3.stat().st_size}" type="audio/mpeg"/>
      <guid isPermaLink="false">{guid}</guid>
      <pubDate>{format_datetime(fecha, usegmt=True)}</pubDate>
      <itunes:duration>{h}:{m:02d}:{s:02d}</itunes:duration>
      <itunes:explicit>false</itunes:explicit>
    </item>
"""
    feed = feed.replace("  </channel>", item + "  </channel>", 1)
    (AQUI / "feed.xml").write_text(feed, encoding="utf-8")
    print("episodio agregado:", titulo, f"{h}:{m:02d}:{s:02d}")


if __name__ == "__main__":
    main(*sys.argv[1:])
