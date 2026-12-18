#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""يبني index.html و sitemap.xml من data/numbers.json و template.html.

python3 build.py
"""
import json
import datetime

SITE = "https://egypt-emergency-numbers.vercel.app/"
DATA = json.load(open("data/numbers.json", encoding="utf-8"))
TPL = open("template.html", encoding="utf-8").read()
TODAY = DATA["meta"]["updated"]
cats = DATA["categories"]
sources = DATA["sources"]
numbers = DATA["numbers"]
cat_by_id = {c["id"]: c for c in cats}
TOTAL = len(numbers)

QUICK_ORDER = ["general-emergency", "police", "ambulance", "fire"]


def esc(s):
    return s.replace("&", "&amp;").replace("<", "&lt;").replace(">", "&gt;")


def disp(n):
    return n.get("display") or n["num"]


def digits(s):
    return "".join(ch for ch in s if ch.isdigit())


def tel_ld(num):
    d = digits(num)
    if d.startswith("09"):
        return d
    if d.startswith("0"):
        return "+20" + d[1:]
    return "+20" + d


def card(n):
    c = cat_by_id[n["cats"][0]]
    s = sources[n["src"]]
    search = " ".join([n["ar"], n["en"], n["num"], n["desc_ar"], n["desc_en"],
                       c["ar"], c["en"], s["ar"], s["en"], n["id"].replace("-", " ")])
    numcls = "card-num long" if " " in disp(n) else "card-num"
    return "\n".join([
        '        <article class="card" id="n-%s" data-cats="%s" data-search="%s">' % (n["id"], " ".join(n["cats"]), esc(search)),
        '          <div class="card-head">',
        '            <h3 class="card-title"><span class="only-ar">%s</span><span class="only-en">%s</span></h3>' % (esc(n["ar"]), esc(n["en"])),
        '            <span class="card-cat"><span class="only-ar">%s</span><span class="only-en">%s</span></span>' % (esc(c["ar"]), esc(c["en"])),
        '          </div>',
        '          <p class="%s" dir="ltr">%s</p>' % (numcls, esc(disp(n))),
        '          <p class="card-desc"><span class="only-ar">%s</span><span class="only-en">%s</span></p>' % (esc(n["desc_ar"]), esc(n["desc_en"])),
        '          <div class="card-actions">',
        '            <a class="btn btn-call" href="tel:%s" aria-label="اتصل / Call: %s">' % (digits(n["num"]), esc(disp(n))),
        '              <svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.8" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><use href="#i-phone"/></svg><span class="only-ar">اتصل</span><span class="only-en">Call</span>',
        '            </a>',
        '            <button class="btn btn-copy" type="button" data-copy="%s" aria-label="نسخ الرقم / Copy number">' % digits(n["num"]),
        '              <svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.8" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><use href="#i-copy"/></svg><span class="copy-label only-ar">نسخ</span><span class="copy-label only-en">Copy</span>',
        '            </button>',
        '          </div>',
        '          <a class="card-src" href="%s" target="_blank" rel="noopener">' % s["url"],
        '            <svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.8" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><use href="#i-external"/></svg><span class="only-ar">المصدر: %s</span><span class="only-en">Source: %s</span>' % (esc(s["ar"]), esc(s["en"])),
        '          </a>',
        '        </article>',
    ])


# ---------- JSON-LD ----------
items = [{
    "@type": "ListItem",
    "position": i,
    "item": {
        "@type": "ContactPoint",
        "name": n["ar"],
        "alternateName": n["en"],
        "telephone": tel_ld(n["num"]),
        "contactType": cat_by_id[n["cats"][0]]["en"].lower(),
        "areaServed": {"@type": "Country", "name": "Egypt"},
        "availableLanguage": ["ar", "en"],
    },
} for i, n in enumerate(numbers, 1)]

ld = {
    "@context": "https://schema.org",
    "@graph": [
        {"@type": "WebSite", "@id": SITE + "#website", "url": SITE,
         "name": "دليل أرقام الطوارئ والخدمات الرسمية في مصر",
         "alternateName": "Egypt Emergency & Official Numbers Directory",
         "inLanguage": ["ar", "en"]},
        {"@type": "WebPage", "@id": SITE + "#webpage", "url": SITE,
         "name": "أرقام الطوارئ والخدمات الرسمية في مصر — دليل كامل",
         "description": "دليل أرقام الطوارئ والخدمات الرسمية في مصر مع مصدر رسمي لكل رقم: النجدة، الإسعاف، المطافئ، المرور، المرافق، الصحة والخدمات الحكومية.",
         "isPartOf": {"@id": SITE + "#website"},
         "inLanguage": ["ar", "en"],
         "dateModified": TODAY,
         "isAccessibleForFree": True},
        {"@type": "ItemList", "@id": SITE + "#numbers",
         "name": "أرقام الطوارئ والخدمات الرسمية في مصر",
         "numberOfItems": TOTAL,
         "itemListOrder": "https://schema.org/ItemListOrderAscending",
         "itemListElement": items},
    ],
}

# ---------- body ----------
hero = '''  <section class="hero">
    <h1><span class="only-ar">كل أرقام الطوارئ والخدمات الرسمية في مصر</span><span class="only-en">Every emergency and official number in Egypt</span></h1>
    <p><span class="only-ar">أرقام منشورة من جهات حكومية ومشغلي الاتصالات، بمصدر رسمي لكل رقم. اضغط على الرقم للاتصال مباشرة.</span><span class="only-en">Numbers published by government bodies and telecom operators, each with its official source. Tap a number to call directly.</span></p>
    <div class="hero-meta">
      <span class="pill"><svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.8" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><use href="#i-shieldCheck"/></svg><span class="only-ar">%d رقم موثّق</span><span class="only-en">%d verified numbers</span></span>
      <span class="pill"><svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.8" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><use href="#i-clock"/></svg><span class="only-ar">آخر تحديث: 18 ديسمبر 2026</span><span class="only-en">Updated 18 December 2026</span></span>
      <span class="pill ok"><svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.8" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><use href="#i-check"/></svg><span class="only-ar">بدون إعلانات أو تتبع</span><span class="only-en">No ads, no tracking</span></span>
    </div>
  </section>''' % (TOTAL, TOTAL)

search = '''  <div class="search-wrap">
    <div class="search-box">
      <span class="search-icon"><svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.8" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><use href="#i-search"/></svg></span>
      <label class="sr-only" for="q" style="position:absolute;inset-inline-start:-9999px">بحث</label>
      <input id="q" type="search" inputmode="search" autocomplete="off" spellcheck="false" placeholder="ابحث باسم الجهة أو الرقم…" aria-describedby="resultCount">
      <button class="clear-btn" id="clearBtn" type="button" aria-label="مسح البحث">×</button>
      <span class="search-hint" aria-hidden="true">/</span>
    </div>
  </div>'''

quick = [n for qid in QUICK_ORDER for n in numbers if n["id"] == qid]
qb = "\n".join('''          <a class="quick-btn" href="tel:%s" aria-label="اتصل / Call: %s">
            <span class="qb-icon"><svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.8" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><use href="#i-phone"/></svg></span>
            <span class="qb-text">
              <span class="qb-name"><span class="only-ar">%s</span><span class="only-en">%s</span></span>
              <span class="qb-num">%s</span>
            </span>
          </a>''' % (digits(n["num"]), esc(disp(n)), esc(n["ar"]), esc(n["en"]), esc(disp(n))) for n in quick)

quickblock = '''  <section class="quick" aria-labelledby="quickLabel">
    <h2 class="section-label" id="quickLabel"><span class="only-ar">اتصال سريع</span><span class="only-en">Quick call</span></h2>
    <div class="quick-grid">
%s
    </div>
  </section>''' % qb

ch = "\n".join(
    '          <button class="chip" type="button" data-cat="%s"%s><span class="only-ar">%s</span><span class="only-en">%s</span><span class="count">%d</span></button>'
    % (c["id"], ' aria-pressed="true"' if c["id"] == "all" else ' aria-pressed="false"',
       esc(c["ar"]), esc(c["en"]), sum(1 for n in numbers if c["id"] in n["cats"]))
    for c in cats)

chips = '''  <div class="chips-wrap">
    <div class="chips" role="group" aria-label="تصفية حسب الفئة">
          <button class="chip" type="button" data-cat="all" aria-pressed="true"><span class="only-ar">الكل</span><span class="only-en">All</span><span class="count">%d</span></button>
%s
    </div>
  </div>''' % (TOTAL, ch)

groups = []
for c in cats:
    members = [n for n in numbers if n["cats"][0] == c["id"]]
    if not members:
        continue
    groups.append('''      <section class="group" id="cat-%s" data-cat="%s" aria-labelledby="h-%s">
        <h2 class="group-head" id="h-%s">
          <svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.8" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><use href="#i-%s"/></svg>
          <span class="only-ar">%s</span><span class="only-en">%s</span>
          <span class="group-count" data-group-count>%d</span>
        </h2>
        <div class="grid">
%s
        </div>
      </section>''' % (c["id"], c["id"], c["id"], c["id"], c["icon"], esc(c["ar"]), esc(c["en"]),
                       len(members), "\n".join(card(n) for n in members)))

main = '''  <main id="main">
    <div class="status-line">
      <span><span class="only-ar">النتائج: <strong id="resultCount">%d</strong> رقم</span><span class="only-en"><strong id="resultCountEn">%d</strong> numbers</span></span>
      <span class="only-ar" style="font-size:12px">اضغط على «اتصل» للاتصال المباشر</span><span class="only-en" style="font-size:12px">Tap “Call” to dial</span>
    </div>

%s

    <div class="empty" id="empty" hidden>
      <svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.8" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><use href="#i-search"/></svg>
      <strong><span class="only-ar">لا يوجد رقم مطابق</span><span class="only-en">No matching number</span></strong>
      <span class="only-ar">جرّب كلمة أقصر مثل «إسعاف» أو «غاز»، أو ابحث بالرقم نفسه.</span><span class="only-en">Try a shorter word such as “ambulance” or “gas”, or search by the number itself.</span>
      <button type="button" id="emptyReset"><span class="only-ar">مسح البحث</span><span class="only-en">Clear search</span></button>
    </div>
  </main>''' % (TOTAL, TOTAL, "\n\n".join(groups))

body = "\n\n".join([hero, search, quickblock, chips, main])

used = []
for n in numbers:
    if n["src"] not in used:
        used.append(n["src"])
order = [k for k in sources if k in used] + [k for k in used if k not in sources]
src_ul = "\n".join(
    '            <li><a href="%s" target="_blank" rel="noopener"><span class="only-ar">%s</span><span class="only-en">%s</span></a></li>'
    % (sources[k]["url"], esc(sources[k]["ar"]), esc(sources[k]["en"])) for k in order)

html = (TPL.replace("{{JSONLD}}", json.dumps(ld, indent=2, ensure_ascii=False))
           .replace("{{BODY}}", body)
           .replace("{{SOURCES}}", src_ul))
open("index.html", "w", encoding="utf-8").write(html)

sitemap = '''<?xml version="1.0" encoding="UTF-8"?>
<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">
  <url>
    <loc>%s</loc>
    <lastmod>%s</lastmod>
    <changefreq>monthly</changefreq>
    <priority>1.0</priority>
  </url>
</urlset>
''' % (SITE, TODAY)
open("sitemap.xml", "w", encoding="utf-8").write(sitemap)
print("index.html: %d cards, %d categories, %d sources" % (TOTAL, len(cats), len(order)))
