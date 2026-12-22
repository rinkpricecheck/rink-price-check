"""Plain HTML pages search engines can read, rebuilt with every price refresh.

/gear/<model>/          one new model sold at two or more stores, with each store's price
/<category>/            every compared model in a category, e.g. /skates/
/<category>/<brand>/    the same for one brand, and /<category>/<brand>-<line>/ for one model line
plus sitemap.xml, robots.txt, 404.html, og.png and pages.json (keeps each model's address stable)."""
import collections, datetime, html, json, logging, os, re
from urllib.parse import urlencode
from zoneinfo import ZoneInfo

log = logging.getLogger("pages")
SITE = "https://rinkpricecheck.com"
OLD_DAYS = 14        # same rule as the main page: prices older than this are left out
MIN_MODELS = 3       # a brand or model line gets its own page from this many compared models
CATS = ["Skates", "Sticks", "Gloves", "Helmets", "Pants", "Shoulder pads", "Elbow pads", "Shin guards", "Goalie", "Bags",
        "Accessories"]
NOUN = {"Skates": "hockey skates", "Sticks": "hockey sticks", "Gloves": "hockey gloves", "Helmets": "hockey helmets",
        "Pants": "hockey pants", "Shoulder pads": "hockey shoulder pads", "Elbow pads": "hockey elbow pads",
        "Shin guards": "hockey shin guards", "Goalie": "goalie gear", "Bags": "hockey bags", "Accessories": "hockey accessories"}
STOP = {"ice", "hockey", "composite", "grip", "leg", "the", "and", "with"}
KEEP_CAPS = {"HZRDUS", "EFLEX", "ABDO"}
e = lambda s: html.escape(str(s), quote=True)


def norm(n):
    """Same matching as the main page: a model is the same whatever order a store writes its words in."""
    s = re.sub(r"\([^)]*\)", " ", n.lower()) + (" goalie" if "goalie" in n.lower() else "")
    s = re.sub(r"\bhzrdus (\d)x4?\b", r"hzrdus \1x", s)
    w = [x for x in re.sub(r"[^a-z0-9]+", " ", s).split() if x not in STOP]
    return " ".join(sorted({x[:-1] if len(x) > 3 and x.endswith("s") and not x.endswith("ss") else x for x in w}))


def slugify(s):
    return re.sub(r"-+", "-", re.sub(r"[^a-z0-9]+", "-", s.lower().replace("&", " and ").replace("'", ""))).strip("-")[:90].strip("-")


def money(n):
    return "$" + f"{n:,.2f}"


def day_text(dt):
    return f"{dt:%B} {dt.day}, {dt.year}"


def title_name(items, brand):
    names = [re.sub(r"\s+", " ", re.sub(r"\s*\([^)]*\)", " ", d["name"])).strip(" -") for d in items]
    c = collections.Counter(names)
    n = min(c, key=lambda x: (x.isupper(), -c[x], len(x), x))
    # "BAUER VAPOR" -> "Bauer Vapor", but model names that are written in capitals stay that way
    n = re.sub(r"(?<![A-Za-z0-9])[A-Z]{4,}(?![A-Za-z0-9])", lambda m: m[0] if m[0] in KEEP_CAPS else m[0].capitalize(), n)
    return n if not brand or brand.lower().replace("'", "") in n.lower().replace("'", "") else f"{brand} {n}"


def build_models(items, asof, now, slugs):
    fresh = {s for s, t in asof.items() if (now - datetime.datetime.fromisoformat(t.replace("Z", "+00:00"))).days <= OLD_DAYS}
    groups = collections.defaultdict(list)
    for d in items:
        if d["cond"] == "New" and d["price"] > 0 and d["store"] in fresh and d["url"].startswith("https://"):
            groups[norm(d["name"])].append(d)
    used, models = set(slugs.values()), []
    for key, g in sorted(groups.items()):
        per = {}
        for d in sorted(g, key=lambda d: (d["price"], d["store"], d["url"])):
            per.setdefault(d["store"], []).append(d)
        offers = [v[0] for v in per.values()]
        # a model that had a page keeps it while at least one store still lists it
        if len(offers) < 2 and key not in slugs or offers[-1]["price"] > 5 * offers[0]["price"]:
            continue
        top = lambda f: collections.Counter(d.get(f) or "" for d in g).most_common(1)[0][0]
        brand = top("brand")
        name = title_name(g, brand)
        if key not in slugs:
            s = base = slugify(name) or "model"
            i = 2
            while s in used:
                s = f"{base}-{i}"; i += 1
            slugs[key] = s; used.add(s)
        models.append(dict(key=key, slug=slugs[key], name=name, brand=brand, cat=top("cat"), line=top("line"), sub=top("sub"),
                           level=top("level"), year=top("year"), offers=offers, more={s: len(v) - 1 for s, v in per.items()},
                           ids={d["id"]: d["store"] for d in g}, lo=offers[0]["price"], hi=offers[-1]["price"]))
    keep = {m["key"] for m in models}
    for k in list(slugs):
        if k not in keep:
            del slugs[k]
    return models


# ---------------------------------------------------------------- html
def shell(path, title, desc, body, crumbs=(), ld=None):
    trail = [("Rink Price Check", "/")] + list(crumbs)
    lds = [ld] if ld else []
    if crumbs:
        lds.append({"@context": "https://schema.org", "@type": "BreadcrumbList", "itemListElement": [
            {"@type": "ListItem", "position": i + 1, "name": n, "item": SITE + u} for i, (n, u) in enumerate(trail)]})
    ldtxt = "".join('<script type="application/ld+json">' + json.dumps(x, ensure_ascii=False).replace("<", "\\u003c") + "</script>\n"
                    for x in lds)
    nav = "".join(f'<a href="/{slugify(c)}/">{e(c)}</a>' for c in CATS)
    bc = ""
    if crumbs:
        bc = '<nav class="crumbs" aria-label="Breadcrumb">' + " / ".join(
            f'<a href="{u}">{e(n)}</a>' if i < len(trail) - 1 else f'<span aria-current="page">{e(n)}</span>'
            for i, (n, u) in enumerate(trail)) + "</nav>"
    return f"""<!doctype html>
<html lang="en">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width,initial-scale=1">
<title>{e(title)}</title>
<meta name="description" content="{e(desc)}">
<link rel="canonical" href="{SITE}{path}">
<meta property="og:type" content="website">
<meta property="og:site_name" content="Rink Price Check">
<meta property="og:title" content="{e(title)}">
<meta property="og:description" content="{e(desc)}">
<meta property="og:url" content="{SITE}{path}">
<meta property="og:image" content="{SITE}/og.png">
<meta name="twitter:card" content="summary_large_image">
<link rel="icon" href="/favicon.svg" type="image/svg+xml">
<link rel="stylesheet" href="https://fonts.googleapis.com/css2?family=Saira+Condensed:wght@600;800&amp;family=IBM+Plex+Sans:wght@400;600&amp;family=IBM+Plex+Mono:wght@600&amp;display=swap">
<link rel="stylesheet" href="/pages.css">
{ldtxt}</head>
<body>
<header><a class="logo" href="/">Rink <span>Price</span> Check</a><a class="all" href="/">Search all gear</a></header>
<nav class="cats" aria-label="Gear categories">{nav}</nav>
<main>
{bc}
{body}
</main>
<footer>
<p>Prices come from each store's pages and can change at any time. The price and stock on the store's own site are the ones that count. Rink Price Check is independent. Some store links may earn us a commission at no cost to you (<a href="/about.html#disclosure">affiliate disclosure</a>).</p>
<p><a href="/">All deals</a> <a href="/about.html">About</a> <a href="/privacy.html">Privacy</a></p>
</footer>
</body>
</html>
"""


def rail(offers, lo, hi):
    if hi - lo < 1:
        return ""
    dots = "".join(f'<i class="{"lo" if o["price"] <= lo else ""}" style="left:{(o["price"] - lo) / (hi - lo) * 100:.1f}%"></i>' for o in offers)
    return f'<div class="rail" aria-hidden="true">{dots}</div><div class="ends" aria-hidden="true"><span>{money(lo)}</span><span>{money(hi)}</span></div>'


def rows(models):
    out = []
    for m in sorted(models, key=lambda m: (-len(m["offers"]), m["lo"] - m["hi"], m["name"])):
        gap = m["hi"] - m["lo"]
        n = len(m["offers"])
        out.append(f'<li><a href="/gear/{m["slug"]}/">{e(m["name"])}</a><span class="at">{n} store{"s" if n > 1 else ""}, lowest at {e(m["offers"][0]["store"])}</span>'
                   f'<b>{money(m["lo"])}</b><span class="gap">{f"{money(gap)} gap" if gap >= 1 else "same price" if n > 1 else ""}</span></li>')
    return '<ul class="models">' + "".join(out) + "</ul>"


def app(**kw):
    return "/?" + e(urlencode({k: v for k, v in kw.items() if v}))


def model_page(m, models, hist, asof, now, lines):
    n, offers = len(m["offers"]), m["offers"]
    path = f'/gear/{m["slug"]}/'
    best = offers[0]
    today = day_text(now.astimezone(ZoneInfo("America/New_York")))
    if n > 1:
        spread = f'{money(m["lo"])} to {money(m["hi"])}' if m["hi"] - m["lo"] >= 1 else f'{money(m["lo"])}'
        title = f'{m["name"]}: from {money(m["lo"])} at {n} stores'
        desc = f'Compare {m["name"]} prices at {n} hockey stores. Lowest today is {money(m["lo"])} at {best["store"]}. Checked {today}.'
        lead = f'<p class="lead"><b>{money(m["lo"])}</b> at {e(best["store"])} is the lowest of {n} stores' + \
               (f', {money(m["hi"] - m["lo"])} less than the highest.' if m["hi"] - m["lo"] >= 1 else ". They all charge about the same.") + "</p>"
    else:
        title = f'{m["name"]}: {money(m["lo"])} at {best["store"]}'
        desc = f'{m["name"]} is {money(m["lo"])} at {best["store"]}. Checked {today}.'
        lead = f'<p class="lead"><b>{money(m["lo"])}</b> at {e(best["store"])}, the only store we check that lists it right now.</p>'
    trs = []
    for o in offers:
        bits = []
        if o.get("size") and m["cat"] != "Sticks" and len(o["size"]) <= 90:
            bits.append("Sizes: " + o["size"])
        if m["more"].get(o["store"]):
            k = m["more"][o["store"]]
            bits.append(f'{k} more listing{"s" if k > 1 else ""} there')
        at = datetime.datetime.fromisoformat(asof[o["store"]].replace("Z", "+00:00"))
        if (now - at).total_seconds() > 36 * 3600:
            bits.append("price from " + day_text(at.astimezone(ZoneInfo("America/New_York"))))
        was = f'<s>{money(o["was"])}</s>' if o.get("was") and o["was"] > o["price"] else ""
        trs.append(f'<tr><th scope="row">{e(o["store"])}<small>{e(o["name"])}{" · " + e(" · ".join(bits)) if bits else ""}</small></th>'
                   f'<td class="p">{money(o["price"])}{was}</td><td><a class="go" href="{e(o["url"])}" target="_blank" rel="nofollow noopener">View<span class="sr"> at {e(o["store"])}</span></a></td></tr>')
    seen = [(p, d, m["ids"][i]) for i in m["ids"] for d, p in hist.get(i, [])]
    note = ""
    if seen:
        p, d, st = min(seen)
        if p <= m["lo"] - 1:
            note = f'<p>The lowest price we have recorded is {money(p)} at {e(st)} on {day_text(datetime.date(1970, 1, 1) + datetime.timedelta(days=d))}.</p>'
    facts = [("Brand", m["brand"]), ("Model line", m["line"]), ("Size class", m["level"]),
             ("Model year", re.sub(r"^(\d+)~$", r"about \1", m["year"]))]
    facts = "".join(f"<div><dt>{k}</dt><dd>{e(v)}</dd></div>" for k, v in facts if v)
    rel = [x for x in models if x is not m and x["cat"] == m["cat"] and x["brand"] == m["brand"] and
           (x["sub"] == m["sub"] or m["cat"] != "Goalie")]
    rel.sort(key=lambda x: (x["line"] != m["line"], x["level"] != m["level"], -len(x["offers"]), x["name"]))
    q = " ".join(w for w in re.sub(r"[^a-z0-9.]+", " ", m["name"].lower()).split() if w not in STOP)
    c = slugify(m["cat"])
    crumbs = [(m["cat"], f"/{c}/")]
    bs = f'{c}/{slugify(m["brand"])}' if m["brand"] else ""
    if bs in lines:
        crumbs.append((m["brand"], f"/{bs}/"))
    crumbs.append((m["name"], path))
    ld = {"@context": "https://schema.org", "@type": "Product", "name": m["name"], "category": NOUN[m["cat"]],
          "offers": {"@type": "AggregateOffer", "priceCurrency": "USD", "lowPrice": f'{m["lo"]:.2f}', "highPrice": f'{m["hi"]:.2f}',
                     "offerCount": n}}
    if m["brand"]:
        ld["brand"] = {"@type": "Brand", "name": m["brand"]}
    body = f"""<h1>{e(m["name"])}</h1>
{lead}
{rail(offers, m["lo"], m["hi"])}
<table><caption class="sr">Price at each store</caption><tbody>{"".join(trs)}</tbody></table>
<p class="small">New gear only. Prices checked {today}.</p>
{note}
<dl>{facts}</dl>
<p><a class="more" href="{app(q=q)}">See every listing, including used and pro stock</a></p>
{f'<h2>Similar {e(m["brand"])} {e(NOUN[m["cat"]])}</h2>' + rows(rel[:8]) if rel else ""}"""
    return path, shell(path, title, desc, body, crumbs, ld)


def list_page(path, what, models, total, params, subs, crumbs, now):
    today = day_text(now.astimezone(ZoneInfo("America/New_York")))
    stores = {o["store"] for m in models for o in m["offers"]}
    gap = max(models, key=lambda m: m["hi"] - m["lo"])
    cap = what[:1].upper() + what[1:]
    title = f"{cap}: compare prices at {len(stores)} stores"
    desc = f"New {what}: {len(models)} models with the price at each of {len(stores)} hockey stores, so you can see who is cheapest. Updated {today}."
    body = f"""<h1>{e(cap)}</h1>
<p class="lead">{len(models)} new models compared across {len(stores)} stores. Checked {today}.</p>
{f'<p>Widest gap right now: <a href="/gear/{gap["slug"]}/">{e(gap["name"])}</a>, {money(gap["lo"])} at {e(gap["offers"][0]["store"])} and {money(gap["hi"])} at {e(gap["offers"][-1]["store"])}.</p>' if gap["hi"] - gap["lo"] >= 1 else ""}
{'<nav class="subs" aria-label="Narrow by brand or line">' + "".join(f'<a href="/{u}/">{e(n)}</a>' for n, u in subs) + "</nav>" if subs else ""}
<p><a class="more" href="{app(**params)}">Filter all {total:,} new listings by size and price</a></p>
<h2>Prices by model</h2>
{rows(models)}"""
    return shell(path, title, desc, body, crumbs)


def share_image(path):
    """The picture shown when someone shares a link: the name and the price rail."""
    from PIL import Image, ImageDraw, ImageFont
    im = Image.new("RGB", (1200, 630), "#122130")
    d = ImageDraw.Draw(im)
    x, big = 80, ImageFont.load_default(112)
    for t, c in (("RINK ", "#e6eef5"), ("PRICE ", "#ff5a6e"), ("CHECK", "#e6eef5")):
        d.text((x, 120), t, font=big, fill=c, stroke_width=3, stroke_fill=c)
        x += d.textlength(t, font=big) + 6
    d.text((82, 285), "Same hockey gear, different price.", font=ImageFont.load_default(56), fill="#e6eef5")
    y = 470
    d.line((90, y, 1090, y), fill="#93a4b4", width=6)
    d.rectangle((1100, y - 52, 1112, y + 52), fill="#ff5a6e")
    for cx in (420, 640, 930):
        d.ellipse((cx - 17, y - 17, cx + 17, y + 17), fill="#122130", outline="#e6eef5", width=6)
    d.ellipse((72, y - 32, 136, y + 32), fill="#5fd394")
    im.save(path)


def build(out, items, asof, stamp, hist, slugs):
    """Write every page into out. slugs: the previous run's {model key: address}."""
    now = datetime.datetime.fromisoformat(stamp.replace("Z", "+00:00"))
    slugs = dict(slugs or {})
    models = build_models(items, asof, now, slugs)
    if not models:
        log.warning("no comparable models, pages skipped"); return
    total = collections.Counter()
    for d in items:
        if d["cond"] == "New":
            for k in ((d["cat"],), (d["cat"], d["brand"]), (d["cat"], d["brand"], d.get("line"))):
                total[k] += 1
    lists = {}   # address -> (heading, models, count, filter, crumbs)
    for c in CATS:
        cm = [m for m in models if m["cat"] == c]
        if not cm:
            continue
        cs = slugify(c)
        lists[cs] = (NOUN[c], cm, total[(c,)], dict(cat=c, cond="New"), [(c, f"/{cs}/")], [])
        for b, bn in collections.Counter(m["brand"] for m in cm if m["brand"]).most_common():
            if bn < MIN_MODELS:
                continue
            bm = [m for m in cm if m["brand"] == b]; bs = f"{cs}/{slugify(b)}"
            lists[bs] = (f"{b} {NOUN[c]}", bm, total[(c, b)], dict(cat=c, cond="New", brand=b), [(c, f"/{cs}/"), (b, f"/{bs}/")], [])
            lists[cs][5].append((b, bs))
            for l, ln in collections.Counter(m["line"] for m in bm if m["line"]).most_common():
                if ln < MIN_MODELS or ln == bn:
                    continue
                ls = f"{bs}-{slugify(l)}"
                lists[ls] = (f"{b} {l} {NOUN[c]}", [m for m in bm if m["line"] == l], total[(c, b, l)],
                             dict(cat=c, cond="New", brand=b, line=l), [(c, f"/{cs}/"), (b, f"/{bs}/"), (l, f"/{ls}/")], [])
                lists[bs][5].append((l, ls))
    urls = ["/", "/about.html"]

    def put(path, text):
        p = os.path.join(out, path.strip("/"), "index.html")
        os.makedirs(os.path.dirname(p), exist_ok=True)
        open(p, "w", encoding="utf-8").write(text); urls.append(path)
    for u, (what, ms, n, params, crumbs, subs) in lists.items():
        put(f"/{u}/", list_page(f"/{u}/", what, ms, n, params, subs, crumbs, now))
    for m in models:
        put(*model_page(m, models, hist, asof, now, lists))
    # categories with nothing to compare today still answer, so the menu never leads to a missing page
    for c in CATS:
        if slugify(c) not in lists:
            put(f"/{slugify(c)}/", shell(f"/{slugify(c)}/", f"{c} | Rink Price Check", f"New {NOUN[c]} from US hockey stores.",
                f'<h1>{e(c)}</h1><p><a class="more" href="{app(cat=c)}">See all {e(NOUN[c])}</a></p>', [(c, f"/{slugify(c)}/")]))
    w = lambda n, t: open(os.path.join(out, n), "w", encoding="utf-8").write(t)
    w("sitemap.xml", '<?xml version="1.0" encoding="UTF-8"?>\n<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">\n' +
      "".join(f"<url><loc>{SITE}{u}</loc>{'' if u.endswith('.html') else f'<lastmod>{stamp[:10]}</lastmod>'}</url>\n" for u in urls) + "</urlset>\n")
    w("robots.txt", f"User-agent: *\nAllow: /\n\nSitemap: {SITE}/sitemap.xml\n")
    nf = shell("/404.html", "Page not found | Rink Price Check", "That page isn't here any more.",
               '<h1>That page is gone</h1><p class="lead">The gear on it may have sold out everywhere we check.</p>'
               '<p><a class="more" href="/">Search all gear</a></p>')
    w("404.html", re.sub(r'<link rel="canonical"[^>]*>', '<meta name="robots" content="noindex">', nf))
    w("pages.json", json.dumps(slugs, separators=(",", ":"), sort_keys=True))
    try:
        share_image(os.path.join(out, "og.png"))
    except Exception as ex:
        log.warning("share image not drawn: %s", ex)
    log.info("wrote %d model pages and %d category, brand and line pages", len(models), len(lists))
