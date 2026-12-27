"""Articles: _build/articles/<slug>.md (front matter + simple Markdown) -> /stati/<slug>/ and /stati/.

Supported Markdown: # / ## / ### headings, paragraphs, **bold**, *italic*, [text](url),
- bullet lists, 1. numbered lists, --- rule. Lines like *[...]* are editor notes and are dropped.
"""
import glob
import html
import os
import re

esc = html.escape
HERE = os.path.dirname(os.path.abspath(__file__))

# Call to action under every article (Елена 27.12: статьи ведут на курс; пока /kurs/ не опубликован — в WhatsApp)
CTA = """<div class="card artCta">
<b>Курс «Внешний директор по развитию»</b>
<p>Как находить, где владелец теряет деньги, и каждую неделю вести его к прибыли с помощью ИИ. Курс в записи, программировать не нужно.</p>
<a class="btn" href="https://wa.me/77022681777?text=%D0%97%D0%B4%D1%80%D0%B0%D0%B2%D1%81%D1%82%D0%B2%D1%83%D0%B9%D1%82%D0%B5%2C%20%D0%95%D0%BB%D0%B5%D0%BD%D0%B0%21%20%D0%A5%D0%BE%D1%87%D1%83%20%D1%83%D0%B7%D0%BD%D0%B0%D1%82%D1%8C%20%D0%BE%20%D0%BA%D1%83%D1%80%D1%81%D0%B5%20%C2%AB%D0%92%D0%BD%D0%B5%D1%88%D0%BD%D0%B8%D0%B9%20%D0%B4%D0%B8%D1%80%D0%B5%D0%BA%D1%82%D0%BE%D1%80%20%D0%BF%D0%BE%20%D1%80%D0%B0%D0%B7%D0%B2%D0%B8%D1%82%D0%B8%D1%8E%C2%BB" target="_blank" rel="noopener">Узнать о курсе в WhatsApp</a>
</div>"""


def parse(path):
    raw = open(path, encoding="utf-8").read()
    meta, body = {}, raw
    m = re.match(r"^---\n(.*?)\n---\n", raw, re.S)
    if m:
        body = raw[m.end():]
        key = None
        for line in m.group(1).splitlines():
            if re.match(r"^\s+-\s+", line) and key:
                meta.setdefault(key, []).append(line.split("-", 1)[1].strip())
            elif ":" in line:
                key, val = line.split(":", 1)
                key, val = key.strip(), val.strip().strip('"')
                meta[key] = val if val else []
    return meta, body


def inline(t):
    t = esc(t, quote=False)
    t = re.sub(r"\[([^\]]+)\]\((https?://[^)\s]+|/[^)\s]*)\)", lambda m: f'<a href="{m.group(2)}"' + (' rel="noopener" target="_blank"' if m.group(2).startswith("http") else "") + f">{m.group(1)}</a>", t)
    t = re.sub(r"(?<![\"=/])(https?://[^\s<]+)", r'<a href="\1" rel="noopener" target="_blank">\1</a>', t)
    t = re.sub(r"\*\*(.+?)\*\*", r"<b>\1</b>", t)
    t = re.sub(r"(?<!\*)\*(?!\s)(.+?)(?<!\s)\*(?!\*)", r"<i>\1</i>", t)
    return t


def md(body):
    out, lst, para = [], None, []

    def flush():
        nonlocal lst, para
        if para:
            out.append("<p>" + inline(" ".join(para)) + "</p>")
            para = []
        if lst:
            out.append(f"</{lst}>")
            lst = None

    for line in body.splitlines():
        s = line.strip()
        if not s:
            flush()
            continue
        if re.match(r"^\*\[.*\]\*$", s):  # editor note
            flush()
            continue
        if s == "---":
            flush()
            out.append("<hr>")
            continue
        h = re.match(r"^(#{1,3})\s+(.*)", s)
        if h:
            flush()
            lvl = len(h.group(1))
            if lvl > 1:  # the page renders its own h1
                out.append(f"<h{lvl}>{inline(h.group(2))}</h{lvl}>")
            continue
        b = re.match(r"^[-*]\s+(.*)", s)
        n = re.match(r"^\d+\.\s+(.*)", s)
        if b or n:
            if para:
                out.append("<p>" + inline(" ".join(para)) + "</p>")
                para = []
            tag = "ul" if b else "ol"
            if lst != tag:
                if lst:
                    out.append(f"</{lst}>")
                out.append(f"<{tag}>")
                lst = tag
            out.append("<li>" + inline((b or n).group(1)) + "</li>")
            continue
        if lst:
            out.append(f"</{lst}>")
            lst = None
        para.append(s)
    flush()
    return "\n".join(out)


def load():
    arts = []
    for f in sorted(glob.glob(os.path.join(HERE, "articles", "*.md"))):
        meta, body = parse(f)
        meta.setdefault("slug", os.path.splitext(os.path.basename(f))[0])
        meta["html"] = md(body)
        # drop the trailing author signature line, the page shows the author itself
        meta["html"] = re.sub(r"<p><i>Елена Дарс</i></p>\n?", "", meta["html"])
        arts.append(meta)
    return arts
