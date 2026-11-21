"""Erzeugt public/posts/<slug>/*.jpg (Anzeige), public/posts/<slug>/dl/*.jpg (zum Herunterladen)
und public/posts.json aus den fertigen Karussells.

Aufruf:  python tools/build_posts.py [Quellordner]
Standard-Quellordner: ~/Desktop/Posts (ein Unterordner pro Post, Slides als 1_xxx.jpg, 2_xxx.jpg …,
dazu Beschreibung.txt mit den Abschnitten ENGLISH / DEUTSCH / QUELLEN).

Reihenfolge und „Neu"-Markierung stehen in ORDER. Neuer Post = Zeile ergänzen und Skript neu laufen lassen.
Die Abstimmungen hängen an der Post-ID (aus dem Ordnernamen) – Ordner also nicht umbenennen.
"""
import json
import re
import shutil
import sys
from pathlib import Path

from PIL import Image

ROOT = Path(__file__).resolve().parent.parent
OUT = ROOT / 'public' / 'posts'
MANIFEST = ROOT / 'public' / 'posts.json'
SRC = Path(sys.argv[1]) if len(sys.argv) > 1 else Path.home() / 'Desktop' / 'Posts'

# (Ordnername, neu?) – oben steht, was zuerst angezeigt wird
ORDER = [
    ('Legal or not - the padel rules quiz', True),
    ('What your padel level really means', True),
    ('You cover 3 km per padel match', True),
    ('Americano or Mexicano', True),
    ('16 years at No. 1', True),
    ('Up to 3 tonnes of sand under your feet', True),
    ('Is your racket even legal', True),
    ('Your hardest shot is their easiest ball', True),
    ('Their racket tells you the next shot', True),
    ('Sweden had more padel halls than hockey rinks', True),
    ('Italy went from 20 padel courts to 10,000', True),
    ('How the padel court got its glass', True),
    ('From a wooden board to carbon', True),
    ('Stand on the wrong side on purpose', True),
    ('Every point starts here', True),
    ('Your serve is only half the job', True),
    ('Find the weaker player', True),
    ('The middle ball has an owner', True),
    ('4 words that win you points', True),
    ('40-40 Who receives', True),
    ('How padel came to Europe', True),
    ('Argentina tore down car parks for padel', True),
    ("Why you're always late at the net", True),
    ('Your volley is a punch, not a swing', True),
    ('The tiny hop before every shot', True),
    ("Why pros don't smash this ball", True),
    ("Don't run to the glass", True),
    ('Your lob is 2 metres too short', True),
    ('Every net team has 3 holes', True),
    ('Imagine a rope between you', True),
    ('Glass is in, mesh is out', True),
    ('The safest shot in padel', True),
    ('Which padel monster are you', True),
    ('What your partner says vs what they mean', True),
    ('The 5 stages of losing a padel match', True),
    ('We need a fourth', True),
    ("You know you're addicted to padel when", True),
    ('Your first padel match vs your 100th', True),
    ('Playing padel with your partner', True),
    ('Padel dictionary', True),
    ('Indoor season booking war', True),
    ('Padel partner green flags', True),
    ('How Qatar reshaped pro padel', True),
    ('Thank you 10K - Gold balloons', True),
    ('Thank you 10K - Stadium confetti', True),
    ('Thank you 10K - Balls spell 10K', True),
    ('Thank you 10K - Black and gold', True),
    ('Thank you 10K - Neon sign', True),
    ('Thank you 10K - Mountain of balls', True),
    ('Thank you 10K - Thank-you card', True),
    ('Thank you 10K - Berlin rooftop', True),
    ('Thank you 10K - Trophy', True),
    ('Thank you 10K - Racket tap', True),
    ('Tennis players lived 9.7 years longer', True),
    ('Football stars who went padel', True),
    ('4 hours 12 minutes', True),
    ('Padel in Germany', True),
    ('Padel vs pickleball', True),
    ('The padel starter pack', True),
    ('Which padel player are you', True),
    ('Your neighbours hate this sound', False),
    ('Tap the racket', False),
    ('Your court is blue', False),
    ('Bankers left golf for padel', False),
    ('A point lasts 11 seconds', False),
    ('Autumn changed your game', False),
    ('The secret language behind your back', False),
    ('Lies every padel player tells', False),
    ('Padel partner red flags', False),
    ('41 hours of padel', False),
    ('Your ball is yellow', False),
]

LARGE, SMALL = 1080, 540  # Breite in px; kleiner wird nicht hochskaliert
DOWNLOAD_QUALITY = 92     # „Alle Fotos laden": 1080 px wie bei Instagram, aber kaum Kompressionsspuren an der Schrift


def slug(text):
    return re.sub(r'[^a-z0-9]+', '-', text.lower()).strip('-')


def sections(text):
    """Zerlegt Beschreibung.txt in {'ENGLISH': …, 'DEUTSCH': …, 'QUELLEN': …}."""
    lines = text.replace('\r\n', '\n').split('\n')
    found, current = {}, None
    for i, line in enumerate(lines):
        nxt = lines[i + 1] if i + 1 < len(lines) else ''
        if line.strip() in ('ENGLISH', 'DEUTSCH', 'QUELLEN') and set(nxt.strip()) == {'-'}:
            current = line.strip()
            found[current] = []
            continue
        if current and not (set(line.strip()) == {'-'} and found[current] == []):
            found[current].append(line)
    return {k: '\n'.join(v).strip() for k, v in found.items()}


def save(img, width, path, quality):
    w, h = img.size
    if w > width:
        img = img.resize((width, round(h * width / w)), Image.LANCZOS)
    img.save(path, 'JPEG', quality=quality, optimize=True, progressive=True)
    return img.size


def main():
    if OUT.exists():
        shutil.rmtree(OUT)
    OUT.mkdir(parents=True)
    posts = []
    for folder, is_new in ORDER:
        src = SRC / folder
        files = sorted(
            (f for f in src.iterdir() if re.match(r'^\d+_.*\.jpe?g$', f.name, re.I)),
            key=lambda f: int(f.name.split('_', 1)[0]),
        )
        if not files:
            sys.exit(f'Keine Slides in {src}')
        pid = slug(folder)
        (OUT / pid / 'dl').mkdir(parents=True)
        slides = []
        for n, f in enumerate(files, 1):
            img = Image.open(f).convert('RGB')
            big = f'{n:02d}.jpg'
            small = f'{n:02d}_s.jpg'
            dl = re.sub(r'[^A-Za-z0-9_-]+', '-', f.stem) + '.jpg'   # Dateiname wie im Post-Ordner
            w, h = save(img, LARGE, OUT / pid / big, 82)
            sw, _ = save(img, SMALL, OUT / pid / small, 78)
            save(img, LARGE, OUT / pid / 'dl' / dl, DOWNLOAD_QUALITY)
            slides.append({'src': f'posts/{pid}/{big}', 'w': w, 'h': h,
                           'small': f'posts/{pid}/{small}', 'sw': sw, 'dl': f'posts/{pid}/dl/{dl}'})
        text = sections((src / 'Beschreibung.txt').read_text(encoding='utf-8'))
        sources = [s.strip() for s in text.get('QUELLEN', '').split('\n') if s.strip()]
        posts.append({
            'id': pid,
            'title': folder,
            'isNew': is_new,
            'slides': slides,
            'caption': {'en': text.get('ENGLISH', ''), 'de': text.get('DEUTSCH', '')},
            'sources': sources,
        })
        print(f'{pid}: {len(slides)} Slides')
    MANIFEST.write_text(json.dumps({'posts': posts}, ensure_ascii=False, indent=1), encoding='utf-8')
    total = sum(p.stat().st_size for p in OUT.rglob('*.jpg'))
    print(f'{len(posts)} Posts, {total / 1e6:.1f} MB -> {MANIFEST}')


if __name__ == '__main__':
    main()
