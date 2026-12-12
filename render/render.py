"""Gera os JPEGs dos posts da Sobre Rotas e Vinhos.

Para cada pasta posts/<slug>/ com post.json e sem imagens, cria 01.jpg, 02.jpg...
post.json:
{
  "kicker": "CEIA SEM ERRO",
  "theme": "vinho" | "creme" | "oceano",
  "slides": [
    {"type": "wine", "id": "sp-3000444", "catalogo": "sp", "pagina": 39, "bbox": [84,112,149,339], "label": "VINHO VERDE · PORTUGAL", "name": "...", "title": "frase do Afonso", "body": "...", "facts": "uvas · álcool"},
    {"type": "quote", "name": "Afonso", "title": "frase", "body": "...", "photo": "persona.jpg"},
    {"type": "foto", "img": "fotos/afonso-tinto-varanda.jpg" (ou "url": "https://... foto pública"), "title": "frase curta (opcional)", "body": "linha curta (opcional)", "pos": "center"},
    {"type": "cover", "title": "...", "sub": "..."},
    {"type": "item", "label": "01", "title": "...", "body": "..."},
    {"type": "cta", "title": "...", "body": "...", "btn": "LINK NA BIO", "save": "..."},
    {"type": "single", "label": "MITO OU VERDADE", "title": "...", "body": "..."},
    {"type": "reels", "title": "...", "sub": "...", "tag": "REELS · TEMA"}
  ]
}
"""
import base64, glob, html, json, os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from playwright.sync_api import sync_playwright

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
BG, GOLD, CREAM, MUTED = "#3A0D1A", "#D4AF6A", "#F6EEE2", "#E3D3C0"
HANDLE = "@sobre_rotas_e_vinhos"
_logos = [p for p in (os.path.join(ROOT, "assets", n) for n in ("logo.png", "logo.jpg", "logo.jpeg")) if os.path.exists(p)]
if not _logos:
    sys.exit("Falta o logo: suba assets/logo.png no repositório")
LOGO = "file://" + _logos[0]


def e(s):
    return html.escape(s or "", quote=False)


def logo(px):
    return f'<img src="{LOGO}" style="width:{px}px;height:{px}px;border-radius:50%;object-fit:cover;display:block">'


def top(kicker, n, tot):
    return (f'<div style="display:flex;justify-content:space-between;align-items:center;font-size:22px;'
            f'letter-spacing:0.22em;font-weight:600;color:{GOLD}"><span>{e(kicker)}</span>'
            f'<span>{n:02d}/{tot:02d}</span></div>')


def foot(small=False):
    lg = logo(96) if small else ""
    return (f'<div style="display:flex;flex-direction:column;gap:18px">'
            f'<div style="width:120px;height:2px;background:{GOLD}"></div>'
            f'<div style="display:flex;justify-content:space-between;align-items:center;font-size:24px;color:{MUTED}">'
            f'<span style="display:flex;align-items:center;gap:20px">{lg}'
            f'<span style="font-weight:600;color:{CREAM}">{HANDLE}</span></span>'
            f'<span style="display:flex;flex-direction:column;align-items:flex-end;gap:4px;text-align:right;white-space:nowrap">'
            f'<span style="font-weight:600;color:{CREAM}">Matheus D\'Agostini</span><span>Somm e Rep. Comercial</span></span></div></div>')


THEMES = {
    # fundo, destaque, titulo, texto, moldura
    "vinho": ("#3A0D1A", "#D4AF6A", "#F6EEE2", "#E3D3C0", "rgba(212,175,106,0.45)"),
    "creme": ("#F4ECDD", "#8A6A2F", "#3A0D1A", "#4A3A33", "rgba(58,13,26,0.30)"),
    "oceano": ("#0F2A33", "#E8C37E", "#F3EBDD", "#CFE0E3", "rgba(232,195,126,0.45)"),
}
FRAME = THEMES["vinho"][4]


def set_theme(name):
    global BG, GOLD, CREAM, MUTED, FRAME
    BG, GOLD, CREAM, MUTED, FRAME = THEMES.get(name or "vinho", THEMES["vinho"])


class _H1:
    def __str__(self):
        return "margin:0;font-family:'Playfair Display',serif;font-weight:700;color:" + CREAM


H1 = _H1()


def photo(path, px):
    src = "file://" + os.path.join(ROOT, "assets", path)
    return f'<img src="{src}" style="width:{px}px;height:{px}px;border-radius:50%;object-fit:cover;display:block;border:4px solid {GOLD}">'


def quote(k, n, t, s):
    return top(k, n, t) + (f'<div style="display:flex;flex-direction:column;gap:40px">'
        f'<div style="display:flex;align-items:center;gap:32px">{photo(s.get("photo", "persona.jpg"), 220)}'
        f'<div style="display:flex;flex-direction:column;gap:8px"><span style="font-family:\'Playfair Display\',serif;font-size:48px;font-weight:700;color:{CREAM}">{e(s.get("name", "Afonso"))}</span>'
        + (f'<span style="font-size:28px;color:{GOLD}">{e(s["role"])}</span>' if s.get("role") else '') + '</div></div>'
        f'<p style="margin:0;font-family:\'Playfair Display\',serif;font-style:italic;font-size:64px;line-height:1.25;color:{CREAM}">“{e(s["title"])}”</p>'
        f'<p style="margin:0;font-size:36px;line-height:1.45;color:{MUTED}">{e(s.get("body"))}</p></div>') + foot(True)


def cover(k, n, t, s):
    return top(k, n, t) + (f'<div style="display:flex;flex-direction:column;gap:40px">{logo(240)}'
        f'<h1 style="{H1};font-size:100px;line-height:1.08">{e(s["title"])}</h1>'
        f'<p style="margin:0;font-size:40px;line-height:1.4;color:{GOLD}">{e(s.get("sub"))}</p></div>') + foot()


def item(k, n, t, s):
    return top(k, n, t) + (f'<div style="display:flex;flex-direction:column;gap:32px">'
        f'<div style="font-family:\'Playfair Display\',serif;font-style:italic;font-size:120px;line-height:1;color:{GOLD}">{e(s.get("label"))}</div>'
        f'<h2 style="{H1};font-size:74px;line-height:1.12">{e(s["title"])}</h2>'
        f'<p style="margin:0;font-size:38px;line-height:1.45;color:{MUTED}">{e(s.get("body"))}</p></div>') + foot(True)


def single(k, n, t, s):
    return top(k, n, t).replace(f"<span>{n:02d}/{t:02d}</span>", "") + (
        f'<div style="display:flex;flex-direction:column;gap:36px">{logo(160)}'
        f'<div style="font-size:26px;letter-spacing:0.18em;font-weight:600;color:{GOLD}">{e(s.get("label"))}</div>'
        f'<h1 style="{H1};font-size:84px;line-height:1.1">{e(s["title"])}</h1>'
        f'<p style="margin:0;font-size:38px;line-height:1.45;color:{MUTED}">{e(s.get("body"))}</p></div>') + foot()


def cta(k, n, t, s):
    return top(k, n, t) + (f'<div style="display:flex;flex-direction:column;gap:36px">{logo(180)}'
        f'<h2 style="{H1};font-size:76px;line-height:1.1">{e(s["title"])}</h2>'
        f'<p style="margin:0;font-size:38px;line-height:1.45;color:{MUTED}">{e(s.get("body"))}</p>'
        f'<div style="display:flex;align-items:center;gap:28px;flex-wrap:wrap">'
        f'<span style="background:{GOLD};color:{BG};font-weight:600;font-size:32px;letter-spacing:0.12em;padding:24px 44px;border-radius:999px">{e(s.get("btn", "LINK NA BIO"))}</span>'
        f'<span style="font-size:30px;color:{GOLD}">{e(s.get("save"))}</span></div></div>') + foot()


def reels(k, n, t, s):
    return (f'<div style="display:flex;justify-content:space-between;align-items:center;font-size:26px;letter-spacing:0.22em;font-weight:600;color:{GOLD}">'
            f'<span>{e(s.get("tag", "REELS"))}</span><span>{e(k)}</span></div>'
            f'<div style="display:flex;flex-direction:column;gap:48px">{logo(240)}'
            f'<h1 style="{H1};font-size:124px;line-height:1.05">{e(s["title"])}</h1>'
            f'<p style="margin:0;font-size:46px;line-height:1.4;color:{GOLD}">{e(s.get("sub"))}</p></div>') + foot()


def wine(k, n, t, s):
    path = os.path.join(ROOT, "assets", s.get("img") or f"garrafas/{s['id']}.png")
    if not os.path.exists(path) and s.get("catalogo"):
        from cutout import cut
        os.makedirs(os.path.dirname(path), exist_ok=True)
        cut(os.path.join(ROOT, "assets", "catalogos", s["catalogo"] + ".pdf"), int(s["pagina"]), s["bbox"], path)
    src = "file://" + path
    return top(k, n, t) + (f'<div style="display:flex;gap:56px;align-items:center">'
        f'<div style="flex:none;width:340px;height:900px;border-radius:28px;display:flex;align-items:center;justify-content:center;'
        f'background:radial-gradient(ellipse at 50% 38%,#FFFDF8 0%,#F3EBDC 58%,#E2D4BC 100%);box-shadow:0 30px 60px rgba(0,0,0,0.35),inset 0 0 0 1px rgba(255,255,255,0.6)">'
        f'<img src="{src}" style="height:800px;max-width:280px;object-fit:contain;filter:drop-shadow(0 18px 16px rgba(60,40,20,0.35))"></div>'
        f'<div style="display:flex;flex-direction:column;gap:26px;min-width:0">'
        f'<div style="font-size:24px;letter-spacing:0.18em;font-weight:600;color:{GOLD}">{e(s.get("label"))}</div>'
        f'<h2 style="{H1};font-size:62px;line-height:1.08">{e(s["name"])}</h2>'
        f'<p style="margin:0;font-family:\'Playfair Display\',serif;font-style:italic;font-size:40px;line-height:1.3;color:{CREAM}">“{e(s["title"])}”</p>'
        f'<p style="margin:0;font-size:31px;line-height:1.45;color:{MUTED}">{e(s.get("body"))}</p>'
        f'<p style="margin:0;font-size:24px;line-height:1.4;color:{GOLD}">{e(s.get("facts"))}</p></div></div>') + foot(True)


def foto(k, n, t, s):
    # foto em tela cheia (ex.: o Afonso bebendo um vinho); img = caminho dentro de assets/ (ex.: fotos/afonso-tinto-varanda.jpg)
    if s.get("url"):  # foto pública na internet: o Actions baixa na hora de gerar
        import tempfile, urllib.request
        tmp = os.path.join(tempfile.gettempdir(), "foto_" + os.path.basename(s["url"].split("?")[0] or "x.jpg"))
        urllib.request.urlretrieve(s["url"], tmp)
        src = "file://" + tmp
    else:
        src = "file://" + os.path.join(ROOT, "assets", s["img"])
    pos = s.get("pos", "center")
    txt = ""
    if s.get("title"):
        txt += (f'<p style="margin:0;font-family:\'Playfair Display\',serif;font-style:italic;font-size:60px;line-height:1.2;'
                f'color:#FFFFFF;text-shadow:0 2px 18px rgba(0,0,0,0.45)">“{e(s["title"])}”</p>')
    if s.get("body"):
        txt += f'<p style="margin:0;font-size:32px;line-height:1.4;color:#F3EBDD;text-shadow:0 2px 12px rgba(0,0,0,0.5)">{e(s["body"])}</p>'
    return (f'<img src="{src}" style="position:fixed;inset:0;width:100%;height:100%;object-fit:cover;object-position:{pos}">'
            f'<div style="position:fixed;inset:0;background:linear-gradient(180deg,rgba(0,0,0,0.38) 0%,rgba(0,0,0,0) 22%,rgba(0,0,0,0) 48%,rgba(0,0,0,0.72) 100%)"></div>'
            f'<div style="position:fixed;inset:36px;border:1.5px solid rgba(255,255,255,0.55)"></div>'
            f'<div style="position:relative">{top(k, n, t)}</div>'
            f'<div style="position:relative;display:flex;flex-direction:column;gap:28px">{txt}'
            f'<div style="display:flex;align-items:center;gap:18px">{logo(84)}'
            f'<span style="font-size:24px;font-weight:600;color:#FFFFFF">{HANDLE}</span></div></div>')


KINDS = {"foto": foto, "wine": wine, "quote": quote, "cover": cover, "item": item, "single": single, "cta": cta, "reels": reels}


def page(inner, w, h):
    return f'''<!doctype html><html lang="pt-BR"><head><meta charset="utf-8">
<link href="https://fonts.googleapis.com/css2?family=Playfair+Display:ital,wght@0,500;0,700;1,500&family=Inter:wght@400;500;600&display=swap" rel="stylesheet">
<style>body{{margin:0}}</style></head><body>
<div style="width:{w}px;height:{h}px;box-sizing:border-box;background:{BG};color:{CREAM};font-family:Inter,sans-serif;position:relative;overflow:hidden">
<div style="position:absolute;inset:36px;border:1.5px solid {FRAME}"></div>
<div id="c" style="position:relative;height:100%;box-sizing:border-box;padding:96px 100px;display:flex;flex-direction:column;justify-content:space-between">{inner}</div></div></body></html>'''


def main():
    force = "--force" in sys.argv
    todo = []
    for pj in sorted(glob.glob(os.path.join(ROOT, "posts", "*", "post.json"))):
        d = os.path.dirname(pj)
        if glob.glob(os.path.join(d, "*.jpg")) and not force:
            continue
        todo.append((d, json.load(open(pj, encoding="utf-8"))))
    if not todo:
        print("nada novo")
        return
    with sync_playwright() as p:
        b = p.chromium.launch(executable_path=os.environ.get("CHROME") or None, args=["--allow-file-access-from-files"])
        pg = b.new_page()
        for d, post in todo:
            set_theme(post.get("theme"))
            slides = post["slides"]
            tot = len(slides)
            for i, s in enumerate(slides, 1):
                w, h = (1080, 1920) if s["type"] == "reels" else (1080, 1350)
                htm = page(KINDS[s["type"]](post.get("kicker", ""), i, tot, s), w, h)
                fp = os.path.join(d, f"_slide{i:02d}.html")
                open(fp, "w", encoding="utf-8").write(htm)
                pg.set_viewport_size({"width": w, "height": h})
                pg.goto("file://" + fp, wait_until="networkidle")
                pg.evaluate("document.fonts.ready")
                over = pg.evaluate("()=>{const c=document.getElementById('c');return c.scrollHeight>c.clientHeight}")
                pg.screenshot(path=os.path.join(d, f"{i:02d}.jpg"), type="jpeg", quality=90)
                os.remove(fp)
                print(d, i, "ESTOUROU" if over else "ok")
        b.close()


if __name__ == "__main__":
    main()
