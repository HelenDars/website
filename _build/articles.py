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

# Call to action under every article (Елена 27.12: статьи ведут на курс)
CTA = """<div class="card artCta">
<b><a href="/kurs/">Курс «Внешний директор по развитию»</a></b>
<p>Как находить, где владелец теряет деньги, и каждую неделю вести его к прибыли с помощью ИИ. Курс в записи, программировать не нужно.</p>
<a class="btn" href="/kurs/">Подробнее о курсе</a>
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
