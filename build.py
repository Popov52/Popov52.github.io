#!/usr/bin/env python3
"""Builds the static pages from texts.py: python3 build.py"""
import html
import os
import re

from texts import LANGS, MAIL, T

ROOT = os.path.dirname(os.path.abspath(__file__))
SITE = "https://popov52.github.io"
REFUND = '<a href="https://reportaproblem.apple.com">reportaproblem.apple.com</a>'
# AdMob publisher line, required at the site root.
APP_ADS = "google.com, pub-8218041867754759, DIRECT, f08c47fec0942fa0\n"
FLAGS = [71, 141, 211, 421, 491, 561]
TORCHES = [132, 494]
PAGES = {"home": "", "support": "support/", "privacy": "privacy/"}


def fill(s, t):
    s = html.escape(s, quote=False)
    mail = '<a href="mailto:%s">%s</a>' % (MAIL, MAIL)
    google = '<a href="https://policies.google.com/technologies/ads">%s</a>' % t["google"]
    rc = '<a href="https://www.revenuecat.com/privacy">%s</a>' % t["rc"]
    return s.replace("{mail}", mail).replace("{refund}", REFUND).replace("{google}", google).replace("{rc}", rc)


def scene(kind, t, slug):
    logo = "logo_tr.png" if slug == "tr" else "logo_lanista.png"
    size = (176, 83) if slug == "tr" else (199, 55)
    if kind == "home":
        bits = "".join('<i class="flag" style="--x:%d;--d:%d"></i>' % (x, i) for i, x in enumerate(FLAGS))
        bits += "".join('<i class="torch" style="--x:%d;--d:%d"></i>' % (x, i) for i, x in enumerate(TORCHES))
        return ('<div class="scene arena"><div class="stage"><img src="/assets/zemin.png" alt="" width="640" height="360">%s'
                '<img class="logo" src="/assets/%s" alt="%s" width="%d" height="%d" style="width:calc(%d*100%%/640)"></div></div>') % (
            bits, logo, html.escape(t["game"]), *size, size[0])
    if kind == "support":
        return '<div class="scene camp"><div class="stage"><img src="/assets/kamp.png" alt="" width="640" height="360"></div></div>'
    return ""


def body(kind, t, slug):
    base = "/%s/" % slug
    if kind == "home":
        return ('<h1>%s</h1><p class="lead">%s</p><p>%s</p><p class="go"><a class="plate" href="%ssupport/">%s</a>'
                '<a class="plate" href="%sprivacy/">%s</a></p>') % (
            fill(t["h1"], t), fill(t["p1"], t), fill(t["p2"], t), base, t["support"], base, t["privacy"])
    if kind == "support":
        qs = "".join("<section><h2>%s</h2><p>%s</p></section>" % (fill(q, t), fill(a, t)) for q, a in t["q"])
        return '<h1>%s</h1><p class="lead">%s</p>%s' % (fill(t["s_h1"], t), fill(t["s_p"], t), qs)
    secs = "".join("<section><h2>%s</h2>%s</section>" % (fill(h, t), "".join("<p>%s</p>" % fill(p, t) for p in ps)) for h, ps in t["sec"])
    return '<h1>%s</h1><p class="date">%s</p><p>%s</p><p class="lead">%s</p>%s' % (
        t["privacy"], t["date"], fill(t["scope"], t), fill(t["lead"], t), secs)


def page(kind, slug, root=False):
    t = T[slug]
    lang = LANGS[slug][0]
    path = PAGES[kind]
    title = {"home": t["game"], "support": "%s: %s" % (t["game"], t["support"]), "privacy": "%s: %s" % (t["game"], t["privacy"])}[kind]
    desc = {"home": t["p1"], "support": t["s_h1"], "privacy": t["lead"]}[kind]
    alts = "".join('<link rel="alternate" hreflang="%s" href="%s/%s/%s">' % (LANGS[s][0], SITE, s, path) for s in LANGS)
    alts += '<link rel="alternate" hreflang="x-default" href="%s/%s">' % (SITE, "" if kind == "home" else "en/" + path)
    nav = "".join('<a href="/%s/%s"%s>%s</a>' % (slug, PAGES[k], ' aria-current="page"' if k == kind else "", html.escape(n))
                  for k, n in (("home", t["game"]), ("support", t["support"]), ("privacy", t["privacy"])))
    langs = "".join('<a href="/%s/%s" lang="%s" hreflang="%s"%s>%s</a>' % (s, path, l, l, ' aria-current="true"' if s == slug else "", n)
                    for s, (l, n) in LANGS.items())
    # The bare address opens in the visitor's language when we have it.
    jump = ""
    if root:
        jump = ('<script>(function(){var m={tr:"tr",de:"de",es:"es",pt:"pt-br",fr:"fr",it:"it",ru:"ru",zh:"zh-hans",ja:"ja",ko:"ko"};'
                'var l=m[(navigator.language||"").slice(0,2).toLowerCase()];if(l)location.replace("/"+l+"/");})();</script>')
    return """<!DOCTYPE html>
<html lang="{lang}">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width,initial-scale=1">
<title>{title}</title>
<meta name="description" content="{desc}">
<meta property="og:title" content="{title}">
<meta property="og:description" content="{desc}">
<meta property="og:image" content="{site}/assets/zemin.png">
<link rel="canonical" href="{site}/{slug}/{path}">
{alts}
<link rel="icon" href="/assets/icon.png">
<link rel="stylesheet" href="/assets/site.css">
{jump}</head>
<body class="{kind}">
<nav class="top">{nav}</nav>
{scene}
<main>
{body}
</main>
<footer><nav class="langs" aria-label="{langs_label}">{langs}</nav></footer>
</body>
</html>
""".format(lang=lang, title=html.escape(title), desc=html.escape(desc), site=SITE, slug=slug, path=path, alts=alts, jump=jump,
           kind=kind, nav=nav, scene=scene(kind, t, slug), body=body(kind, t, slug), langs=langs, langs_label=t["langs"])


def write(rel, text):
    p = os.path.join(ROOT, rel)
    os.makedirs(os.path.dirname(p), exist_ok=True)
    with open(p, "w", encoding="utf-8") as f:
        f.write(text)


def check():
    """Every language must have the same structure and no leftover placeholder."""
    ref = T["en"]
    for s, t in T.items():
        assert set(t) == set(ref), (s, set(t) ^ set(ref))
        assert len(t["q"]) == len(ref["q"]) and [len(p) for _, p in t["sec"]] == [len(p) for _, p in ref["sec"]], s
        for a, b in ((str(t["q"]) + t["s_p"], str(ref["q"]) + ref["s_p"]), (str(t["sec"]), str(ref["sec"]))):
            assert sorted(re.findall(r"\{\w+\}", a)) == sorted(re.findall(r"\{\w+\}", b)), s
    assert set(T) == set(LANGS)


if __name__ == "__main__":
    check()
    for slug in LANGS:
        for kind, path in PAGES.items():
            write("%s/%sindex.html" % (slug, path), page(kind, slug))
    write("index.html", page("home", "en", root=True))
    write("app-ads.txt", APP_ADS)
    write(".nojekyll", "")
    print("%d pages" % (len(LANGS) * len(PAGES) + 1))
