#!/usr/bin/env python3
"""Generates the inner pages of helendars.kz, sitemap.xml and the shared form/footer
snippets that are inserted into index.html.

Run from the repository root:  python3 _build/build.py
Folders starting with "_" are not published by GitHub Pages (Jekyll), so this
script and its data stay out of the site.

To add a case: append a dict to CASES in _build/content.py (copy an existing one),
put its photo into /img/ as WebP, run the script, check the page, commit.
"""
import datetime
import html
import json
import os
import re
import sys

sys.path.insert(0, os.path.dirname(__file__))
from content import CASES, SERVICES, FAQ  # noqa: E402
import articles  # noqa: E402

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
SITE = "https://helendars.kz"
WA = "77022681777"
TODAY = datetime.date.today().isoformat()
esc = html.escape


def wa_href(text):
    from urllib.parse import quote
    return f"https://api.whatsapp.com/send?phone={WA}&text={quote(text)}"


WA_DEFAULT = wa_href(
    "Здравствуйте, Елена.\n\nХочу получить предварительную оценку инвестиционного проекта.\n\n"
    "Отрасль проекта:\nСумма инвестиций:\nЦель финансирования:\nСтадия проекта:\n"
    "Есть ли земельный участок/производство:"
)

NAV = [
    ("/finansirovanie-frp/", "ФРП"),
    ("/finansirovanie-damu/", "Даму"),
    ("/finansirovanie-spk/", "СПК"),
    ("/biznes-plan-finmodel-teo/", "Бизнес-план и ТЭО"),
    ("/keisy/", "Кейсы"),
    ("/#faq", "Вопросы"),
]


def topbar(cta_href):
    links = "\n".join(f'<a href="{h}">{t}</a>' for h, t in NAV)
    return f"""<div class="topbar">
<div class="wrap">
<div class="toprow">
<a class="brand" href="/">
<div aria-hidden="true" class="logo"></div>
<span>Helen Dars</span>
</a>
<nav aria-label="Навигация">
{links}
</nav>
<div class="actions">
<a class="btn secondary" href="{WA_DEFAULT}" rel="noopener" target="_blank">WhatsApp</a>
<a class="btn" href="{cta_href}">Оценить проект</a>
<button aria-label="Открыть меню" aria-expanded="false" class="burger" id="burger"></button>
</div>
</div>
<div class="mobileNav" id="mobileNav">
{links}
<div class="mnavCta">
<a class="btn secondary" href="{WA_DEFAULT}" rel="noopener" target="_blank">WhatsApp</a>
<a class="btn" href="{cta_href}">Оценить проект</a>
</div>
</div>
</div>
</div>"""


def form_html(page_name):
    return f"""<form class="leadForm" data-page="{esc(page_name)}">
<label>Отрасль проекта
<input type="text" name="industry" data-label="Отрасль проекта" placeholder="например, переработка, жильё, энергетика" required>
</label>
<label>Сумма инвестиций
<select name="amount" data-label="Сумма инвестиций" required>
<option value="">Выберите</option>
<option>100–500 млн тг</option>
<option>500 млн – 3 млрд тг</option>
<option>3–20 млрд тг</option>
<option>более 20 млрд тг</option>
<option>пока не знаю</option>
</select>
</label>
<label>Стадия проекта
<select name="stage" data-label="Стадия проекта" required>
<option value="">Выберите</option>
<option>идея, расчётов пока нет</option>
<option>есть участок или производство</option>
<option>есть расчёты или бизнес-план</option>
<option>действующий бизнес, расширение</option>
<option>был отказ, нужна повторная подача</option>
</select>
</label>
<label>Цель финансирования
<select name="goal" data-label="Цель финансирования" required>
<option value="">Выберите</option>
<option>кредит банка</option>
<option>ФРП</option>
<option>Даму (субсидирование ставки, гарантия)</option>
<option>СПК</option>
<option>частный инвестор</option>
<option>пока не знаю, нужен совет</option>
</select>
</label>
<label>Есть ли земельный участок / производство
<select name="land" data-label="Есть ли земельный участок/производство">
<option value="">Выберите</option>
<option>да</option>
<option>нет</option>
<option>в процессе оформления</option>
</select>
</label>
<label>Откуда узнали обо мне?
<select name="source" data-label="Откуда узнали">
<option value="">Выберите</option>
<option>ChatGPT / ИИ-ассистент</option>
<option>Поиск Google или Яндекс</option>
<option>Рекомендация</option>
<option>Соцсети</option>
<option>Другое</option>
</select>
</label>
<label class="full">Коротко о проекте (необязательно)
<textarea name="about" data-label="О проекте" placeholder="2–3 строки: что строите или запускаете, где, что уже есть"></textarea>
</label>
<button class="btn ctaWide full" type="submit">Отправить заявку в WhatsApp</button>
<p class="formNote full">Заявка откроется в WhatsApp с уже заполненным текстом, останется нажать «Отправить». Сайт не хранит ваши данные. Звонки принимаю в WhatsApp.</p>
</form>"""


def contact_section(page_name, sec_id="zayavka"):
    return f"""<section class="section" id="{sec_id}">
<div class="wrap">
<h2 class="h2">Получите предварительную оценку проекта</h2>
<p class="hint">Заполните короткую заявку — я отвечу, какой инструмент финансирования подходит, какие слабые места есть в проекте и какие документы потребуются. Звонки и сообщения — в WhatsApp.</p>
<div class="card contactBox" style="margin-top:16px">
{form_html(page_name)}
<div class="ctaWide" style="margin-top:18px">
<a class="btn secondary" href="{WA_DEFAULT}" target="_blank" rel="noopener">WhatsApp: +7 702 268 17 77</a>
<a class="btn secondary" href="https://t.me/Helen_Dars" rel="noopener" target="_blank">Telegram: @Helen_Dars</a>
<a class="btn secondary" href="mailto:info@helendars.kz">info@helendars.kz</a>
</div>
<div style="margin-top:10px; color:var(--muted2); font-size:12px">* Работаю с инвестиционными проектами от 100 млн тенге. В публичной части сайта размещена только NDA-safe информация.</div>
</div>
</div>
</section>"""


def footer():
    courses = [(f"/{d}/", t) for d, t in (("kurs", "Курс «Внешний директор по развитию»"), ("ii-integrator", "Курс «ИИ-интегратор»")) if os.path.exists(os.path.join(ROOT, d, "index.html"))]
    links = [(f"/{s['slug']}/", s["nav"]) for s in SERVICES] + [("/keisy/", "Кейсы")] + courses + ([("/stati/", "Статьи")] if articles.load() else []) + [("/#faq", "Вопросы и ответы"), ("/#contact", "Контакты")]
    fl = "\n".join(f'<a href="{h}">{t}</a>' for h, t in links)
    return f"""<footer>
<div class="wrap">
<nav class="footLinks" aria-label="Разделы сайта">
{fl}
</nav>
<div class="foot">
<div>© <span id="year"></span> Helen Dars • helendars.kz</div>
<div>Подготовка инвестиционных проектов • Привлечение финансирования • Сопровождение переговоров</div>
</div>
</div>
</footer>"""


def crumbs(items):
    """items: list of (url, name); last one is the current page"""
    parts = []
    for i, (u, n) in enumerate(items):
        parts.append(esc(n) if i == len(items) - 1 else f'<a href="{u}">{esc(n)}</a>')
    return '<div class="crumbs">' + " / ".join(parts) + "</div>"


def breadcrumb_ld(items):
    return {
        "@type": "BreadcrumbList",
        "itemListElement": [
            {"@type": "ListItem", "position": i + 1, "name": n, "item": SITE + u}
            for i, (u, n) in enumerate(items)
        ],
    }


def page(path, title, desc, body, ld, og_image="/og-helendars.png"):
    url = SITE + path
    graph = {"@context": "https://schema.org", "@graph": ld}
    doc = f"""<!DOCTYPE html>
<html lang="ru">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width,initial-scale=1">
<title>{esc(title)}</title>
<meta name="description" content="{esc(desc)}">
<meta name="theme-color" content="#0b1220">
<meta name="robots" content="index, follow">
<link rel="canonical" href="{url}">
<meta property="og:type" content="website">
<meta property="og:site_name" content="Елена Дарс">
<meta property="og:locale" content="ru_RU">
<meta property="og:title" content="{esc(title)}">
<meta property="og:description" content="{esc(desc)}">
<meta property="og:url" content="{url}">
<meta property="og:image" content="{SITE}{og_image}">
<meta name="twitter:card" content="summary_large_image">
<link rel="icon" href="/favicon.ico" sizes="any">
<link rel="icon" href="/favicon-512.png" type="image/png">
<link rel="apple-touch-icon" href="/apple-touch-icon.png">
<link rel="stylesheet" href="/css/site.css">
<link rel="stylesheet" href="/css/pages.css">
<script type="application/ld+json">
{json.dumps(graph, ensure_ascii=False, indent=1)}
</script>
</head>
<body>
{body}
<script src="/js/site.js" defer></script>
</body>
</html>
"""
    out = os.path.join(ROOT, path.strip("/"), "index.html")
    os.makedirs(os.path.dirname(out), exist_ok=True)
    with open(out, "w", encoding="utf-8") as f:
        f.write(doc)
    return path


PERSON = {"@id": SITE + "/#person"}


def case_card(c, heading="h3"):
    return f"""<a class="linkCard" href="/keisy/{c['slug']}/">
<b>{esc(c['title'])}</b>
<span>{esc(c['short'])}</span>
</a>"""


def build_service(s):
    path = f"/{s['slug']}/"
    trail = [("/", "Главная"), (path, s["nav"])]
    rel = [c for c in CASES if s["key"] in c["tracks"]]
    sections = "\n".join(
        f'<section class="pageSection"><div class="wrap prose">{blk}</div></section>' for blk in s["blocks"]
    )
    cases_html = ""
    if rel:
        cases_html = f"""<section class="pageSection"><div class="wrap">
<h2 class="h2">Кейсы по этому направлению</h2>
<div class="linkGrid">{''.join(case_card(c) for c in rel)}</div>
</div></section>"""
    others = [o for o in SERVICES if o is not s]
    others_html = f"""<section class="pageSection"><div class="wrap">
<h2 class="h2">Другие направления</h2>
<div class="linkGrid">{''.join(f'<a class="linkCard" href="/{o["slug"]}/"><b>{esc(o["nav"])}</b><span>{esc(o["card"])}</span></a>' for o in others)}
<a class="linkCard" href="/keisy/"><b>Все кейсы</b><span>Тип проекта, бюджет, состав работ и результат.</span></a></div>
</div></section>"""
    faq_html = ""
    faq_ld = []
    if s.get("faq"):
        faq_html = '<section class="pageSection" id="faq"><div class="wrap"><h2 class="h2">Вопрос — ответ</h2><div class="faqList">' + "".join(
            f"<details><summary>{esc(q)}</summary><p>{esc(a)}</p></details>" for q, a in s["faq"]
        ) + "</div></div></section>"
        faq_ld = [{
            "@type": "FAQPage",
            "mainEntity": [{"@type": "Question", "name": q, "acceptedAnswer": {"@type": "Answer", "text": a}} for q, a in s["faq"]],
        }]
    body = f"""{topbar('#zayavka')}
<main>
<section class="pageHero"><div class="wrap">
{crumbs(trail)}
<h1>{esc(s['h1'])}</h1>
<p class="lead">{esc(s['lead'])}</p>
<div class="ctaRow"><a class="btn" href="#zayavka">Оценить проект</a><a class="btn secondary" href="{WA_DEFAULT}" target="_blank" rel="noopener">Написать в WhatsApp</a></div>
</div></section>
{sections}
{cases_html}
{faq_html}
{others_html}
{contact_section(s['nav'])}
</main>
{footer()}"""
    ld = [
        {
            "@type": "Service",
            "@id": SITE + path + "#service",
            "name": s["h1"],
            "serviceType": s["service_type"],
            "description": s["desc"],
            "provider": PERSON,
            "areaServed": {"@type": "Country", "name": "Казахстан"},
            "url": SITE + path,
        },
        breadcrumb_ld(trail),
    ] + faq_ld
    return page(path, s["title"], s["desc"], body, ld)


def build_case(c):
    path = f"/keisy/{c['slug']}/"
    trail = [("/", "Главная"), ("/keisy/", "Кейсы"), (path, c["title"])]
    works = "".join(f"<li>{esc(w)}</li>" for w in c["works"])
    svc = [s for s in SERVICES if s["key"] in c["tracks"]]
    svc_links = "".join(
        f'<li><a class="caseMore" href="/{s["slug"]}/">{esc(s["nav"])} — как я готовлю проекты</a></li>' for s in svc
    )
    others = [o for o in CASES if o is not c and set(o["tracks"]) & set(c["tracks"])][:3]
    if len(others) < 3:
        others += [o for o in CASES if o is not c and o not in others][: 3 - len(others)]
    body = f"""{topbar('#zayavka')}
<main>
<section class="pageHero"><div class="wrap">
{crumbs(trail)}
<h1>{esc(c['h1'])}</h1>
<p class="lead">{esc(c['lead'])}</p>
<div class="factRow">{''.join(f'<div class="card"><b>{esc(v)}</b><span>{esc(l)}</span></div>' for v, l in c['facts'])}</div>
<div class="caseHeroImg"><img src="/img/{c['img']}" width="{c['w']}" height="{c['h']}" alt="{esc(c['alt'])}" decoding="async"></div>
</div></section>
<section class="pageSection"><div class="wrap prose">
<h2>Что было сделано</h2>
<ul>{works}</ul>
<p><b>{esc(c['result_label'])}:</b> {esc(c['result'])}</p>
<p class="muted" style="font-size:14px">Публично показываю только тип проекта, бюджет, состав работ и результат — без конфиденциальных условий сделки и внутренних данных заявителя.</p>
{('<h3>Направление</h3><ul>' + svc_links + '</ul>') if svc_links else ''}
</div></section>
<section class="pageSection"><div class="wrap">
<h2 class="h2">Похожие кейсы</h2>
<div class="linkGrid">{''.join(case_card(o) for o in others)}<a class="linkCard" href="/keisy/"><b>Все кейсы</b><span>{len(CASES)} проектов с бюджетом и результатом.</span></a></div>
</div></section>
{contact_section('Кейс: ' + c['title'])}
</main>
{footer()}"""
    ld = [
        {
            "@type": "Article",
            "headline": c["h1"],
            "description": c["desc"],
            "image": SITE + "/img/" + c["img"],
            "author": PERSON,
            "publisher": PERSON,
            "inLanguage": "ru",
            "mainEntityOfPage": SITE + path,
        },
        breadcrumb_ld(trail),
    ]
    return page(path, c["title_tag"], c["desc"], body, ld, og_image="/img/" + c["img"])


def build_cases_index():
    path = "/keisy/"
    trail = [("/", "Главная"), (path, "Кейсы")]
    cards = "".join(
        f"""<article class="caseCard">
<div class="caseMedia"><img src="/img/{c['img']}" width="{c['w']}" height="{c['h']}" loading="lazy" decoding="async" alt="{esc(c['alt'])}"></div>
<div class="caseBody">
<h2 style="font-size:20px;margin:0 0 10px">{esc(c['title'])}</h2>
<p class="muted">{esc(c['short'])}</p>
<a class="caseMore" href="/keisy/{c['slug']}/">Подробнее о кейсе →</a>
</div>
<div class="caseFoot">{esc(c['tags'])}</div>
</article>"""
        for c in CASES
    )
    body = f"""{topbar('#zayavka')}
<main>
<section class="pageHero"><div class="wrap">
{crumbs(trail)}
<h1>Кейсы: проекты, подготовленные к финансированию</h1>
<p class="lead">Тип проекта, бюджет, состав работ и результат. Жильё, энергетика, переработка отходов, промышленность, гостиничный бизнес — проекты от 110 млн до 120 млрд тенге для банков, ФРП, Даму, СПК и частных инвесторов.</p>
</div></section>
<section class="pageSection" id="cases"><div class="wrap"><div class="casesGrid">{cards}</div></div></section>
{contact_section('Кейсы')}
</main>
{footer()}"""
    ld = [
        {
            "@type": "CollectionPage",
            "name": "Кейсы Елены Дарс",
            "url": SITE + path,
            "about": PERSON,
            "hasPart": [{"@type": "Article", "headline": c["h1"], "url": f"{SITE}/keisy/{c['slug']}/"} for c in CASES],
        },
        breadcrumb_ld(trail),
    ]
    return page(path, "Кейсы — подготовка инвестиционных проектов к финансированию | Елена Дарс",
                "Кейсы Елены Дарс: жилой массив 120 млрд тг через СПК, ГЭС 20 млрд тг, 8 мусоросортировочных комплексов по ФРП под 3% годовых, BESS $87 млн и другие проекты.",
                body, ld)


def write_sitemap(paths):
    urls = ["/"] + paths
    items = "\n".join(
        f"  <url>\n    <loc>{SITE}{u}</loc>\n    <lastmod>{TODAY}</lastmod>\n  </url>" for u in urls
    )
    with open(os.path.join(ROOT, "sitemap.xml"), "w", encoding="utf-8") as f:
        f.write(f'<?xml version="1.0" encoding="UTF-8"?>\n<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">\n{items}\n</urlset>\n')


def update_index():
    """Refresh the generated blocks inside index.html between <!--gen:NAME--> markers."""
    p = os.path.join(ROOT, "index.html")
    h = open(p, encoding="utf-8").read()
    blocks = {
        "form": form_html("Главная"),
        "footer": footer(),
        "directions": "".join(
            f'<a class="linkCard" href="/{s["slug"]}/"><b>{esc(s["nav"])}</b><span>{esc(s["card"])}</span></a>' for s in SERVICES
        ),
        "faq": "".join(f"<details><summary>{esc(q)}</summary><p>{esc(a)}</p></details>" for q, a in FAQ),
        "faq-ld": '<script type="application/ld+json">\n' + json.dumps({
            "@context": "https://schema.org", "@type": "FAQPage",
            "mainEntity": [{"@type": "Question", "name": q, "acceptedAnswer": {"@type": "Answer", "text": a}} for q, a in FAQ],
        }, ensure_ascii=False, indent=1) + "\n</script>",
    }
    for name, val in blocks.items():
        pat = re.compile(rf"(<!--gen:{name}-->).*?(<!--/gen:{name}-->)", re.S)
        if not pat.search(h):
            sys.exit(f"marker gen:{name} not found in index.html")
        h = pat.sub(lambda m: m.group(1) + "\n" + val + "\n" + m.group(2), h)
    for c in CASES:  # "more" link under each case card on the home page
        pat = re.compile(rf'(<h3>{re.escape(c["home_h3"])}</h3>.*?</ul>)(\s*<a class="caseMore"[^>]*>[^<]*</a>)?', re.S)
        h, n = pat.subn(lambda m: m.group(1) + f'\n<a class="caseMore" href="/keisy/{c["slug"]}/">Подробнее о кейсе →</a>', h, count=1)
        if not n:
            sys.exit("case not found on home: " + c["home_h3"])
    open(p, "w", encoding="utf-8").write(h)


def fill_image_sizes():
    from PIL import Image
    for c in CASES:
        with Image.open(os.path.join(ROOT, "img", c["img"])) as im:
            c["w"], c["h"] = im.size


def build_article(a):
    path = f"/stati/{a['slug']}/"
    trail = [("/", "Главная"), ("/stati/", "Статьи"), (path, a["title"])]
    body = f"""{topbar('/#contact')}
<main>
<section class="pageHero"><div class="wrap">
{crumbs(trail)}
<h1>{esc(a['title'])}</h1>
<p class="artBy">Елена Дарс</p>
</div></section>
<section class="pageSection"><div class="wrap prose artBody">
{a['html']}
{articles.CTA}
</div></section>
</main>
{footer()}"""
    ld = [
        {
            "@type": "Article",
            "headline": a["title"],
            "description": a.get("description", ""),
            "author": PERSON,
            "publisher": PERSON,
            "inLanguage": "ru",
            "mainEntityOfPage": SITE + path,
            "keywords": ", ".join(a.get("keywords", [])),
        },
        breadcrumb_ld(trail),
    ]
    return page(path, a["title"] + " | Елена Дарс", a.get("description", ""), body, ld)


def build_articles_index(arts):
    path = "/stati/"
    trail = [("/", "Главная"), (path, "Статьи")]
    cards = "".join(
        f'<a class="linkCard" href="/stati/{a["slug"]}/"><b>{esc(a["title"])}</b><span>{esc(a.get("description", ""))}</span></a>'
        for a in arts
    )
    body = f"""{topbar('/#contact')}
<main>
<section class="pageHero"><div class="wrap">
{crumbs(trail)}
<h1>Статьи</h1>
<p class="lead">Про деньги бизнеса, профессии и ИИ — простыми словами, на реальных примерах.</p>
</div></section>
<section class="pageSection"><div class="wrap"><div class="linkGrid artGrid">{cards}</div></div></section>
</main>
{footer()}"""
    ld = [{"@type": "CollectionPage", "name": "Статьи Елены Дарс", "url": SITE + path, "about": PERSON}, breadcrumb_ld(trail)]
    return page(path, "Статьи Елены Дарс — деньги бизнеса, профессии и ИИ", "Статьи Елены Дарс про деньги бизнеса, профессии и ИИ.", body, ld)


def main():
    fill_image_sizes()
    paths = [build_service(s) for s in SERVICES]
    paths.append(build_cases_index())
    paths += [build_case(c) for c in CASES]
    arts = articles.load()
    if arts:
        paths.append(build_articles_index(arts))
        paths += [build_article(a) for a in arts]
    for course in ("kurs", "ii-integrator"):
        if os.path.exists(os.path.join(ROOT, course, "index.html")):
            paths.append(f"/{course}/")
    write_sitemap(paths)
    update_index()
    print("pages:", len(paths) + 1)


if __name__ == "__main__":
    main()
