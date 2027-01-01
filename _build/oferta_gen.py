#!/usr/bin/env python3
"""Build kurs/oferta/index.html from nordis offer md (RU + KK)."""
import re, html, sys, os
N = "/tmp/claude-0/s/879522991941/scratchpad/nordis2/docs/маркетинг/стратегия_2027/"
OUT = "/home/user/website/kurs/oferta/index.html"

def extract(path, start):
    lines = open(path, encoding="utf-8").read().split("\n")
    i = next(k for k, l in enumerate(lines) if l.strip() == start)
    j = next(k for k in range(i + 1, len(lines)) if lines[k].strip() == "---")
    return lines[i:j]

def inline(t):
    t = html.escape(t, quote=False)
    t = re.sub(r"\*\*(.+?)\*\*", r"<strong>\1</strong>", t)
    t = re.sub(r"(?<![\w*])\*(?!\s)(.+?)(?<!\s)\*(?![\w*])", r"<em>\1</em>", t)
    t = re.sub(r"\[([^\]]+)\]", r'<mark class="todo">[\1]</mark>', t)
    t = re.sub(r"_{4,}", r'<mark class="todo">____</mark>', t)
    t = re.sub(r"(?<![\w/.])(gov\.kz/[\w/.-]+|e-tutynushy\.kz|t\.me/helendars_kurs_bot)", r'<a href="https://\1" rel="noopener" target="_blank">\1</a>', t)
    t = t.replace("info@helendars.kz", '<a href="mailto:info@helendars.kz">info@helendars.kz</a>')
    return t

def render(lines, pfx):
    out, ids = [], {"8": "vozvrat", "10": "pd"}
    title = inline(lines[0].strip("* "))
    out.append(f"<h1>{title}</h1>")
    para = []
    def flush():
        if para:
            out.append("<p>" + "<br>".join(para) + "</p>"); para.clear()
    for l in lines[1:]:
        s = l.strip()
        if not s:
            flush(); continue
        m = re.match(r"^\*\*(\d+)\.\s*(.+?)\*\*(.*)$", s)
        if m:
            flush()
            sid = ids.get(m.group(1))
            idattr = f' id="{pfx}{sid}"' if sid else f' id="{pfx}p{m.group(1)}"'
            extra = f' <span class="law">{inline(m.group(3).strip())}</span>' if m.group(3).strip() else ""
            out.append(f"<h2{idattr}>{m.group(1)}. {inline(m.group(2))}{extra}</h2>")
            continue
        if s.startswith(">"):
            flush(); out.append(f'<blockquote>{inline(s.lstrip("> ").strip())}</blockquote>'); continue
        para.append(inline(s))
    flush()
    return "\n".join(out)

ru = extract(N + "оферта_курсы.md", "**ПУБЛИЧНАЯ ОФЕРТА**")
kk = extract(N + "оферта_курсы_kk.md", "**ЖАРИЯ ОФЕРТА**")
todo = sum(len(re.findall(r"\[[^\]]+\]|_{4,}", "\n".join(x))) for x in (ru, kk))
page = f"""<!DOCTYPE html>
<html lang="ru">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width,initial-scale=1">
<title>Публичная оферта на онлайн-курсы — ТОО «Helen Dars»</title>
<meta name="description" content="Публичная оферта ТОО «Helen Dars» на онлайн-курсы: условия оплаты, доступа и возврата. Русская и казахская редакции.">
<link rel="canonical" href="https://helendars.kz/kurs/oferta/">
<meta name="theme-color" content="#0b1022">
<link rel="icon" href="/favicon.ico" sizes="any">
<style>
body{{margin:0;background:#f6f7fb;color:#151a2d;font-family:Inter,system-ui,-apple-system,"Segoe UI",Roboto,Arial,sans-serif;line-height:1.6;font-size:16px}}
.top{{background:#0b1022;color:#fff;padding:14px 20px;display:flex;gap:14px;align-items:center;justify-content:space-between;flex-wrap:wrap}}
.top a{{color:#fff;text-decoration:none}}
.lang a{{display:inline-block;padding:6px 12px;border:1px solid rgba(255,255,255,.35);border-radius:10px;margin-left:6px;font-size:14px}}
main{{max-width:780px;margin:0 auto;padding:24px 18px 60px}}
article{{background:#fff;border:1px solid #e3e5ec;border-radius:16px;padding:22px 20px;margin-bottom:26px}}
h1{{font-size:26px;line-height:1.2;margin:0 0 6px}}
h1+p{{color:#5a6075;margin-top:0}}
h2{{font-size:19px;margin:26px 0 8px;scroll-margin-top:16px}}
.law{{display:block;font-size:13px;font-weight:400;color:#5a6075}}
p{{margin:0 0 12px;overflow-wrap:anywhere}}
blockquote{{margin:0 0 14px;padding:12px 14px;background:#f6f7fb;border-left:3px solid #ffd23f;border-radius:8px}}
a{{color:#1f4fd1}}
mark.todo{{background:#ffe9a8}}
.back{{display:inline-block;margin-top:6px}}
</style>
</head>
<body>
<div class="top"><a href="/kurs/">← К странице курса</a><span class="lang"><a href="#ru" lang="ru">Русский</a><a href="#kk" lang="kk">Қазақша</a></span></div>
<main>
<article id="ru" lang="ru">
{render(ru, "")}
</article>
<article id="kk" lang="kk">
{render(kk, "kk-")}
</article>
<a class="back" href="/kurs/">← Вернуться на страницу курса</a>
</main>
</body>
</html>
"""
os.makedirs(os.path.dirname(OUT), exist_ok=True)
open(OUT, "w", encoding="utf-8").write(page)
print("written", OUT, "placeholders:", todo)
