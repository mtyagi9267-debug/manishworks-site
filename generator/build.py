#!/usr/bin/env python3
"""Static site generator for manishworks.com. Output: dist/ (upload contents to public_html)."""
import json, os, shutil, html, datetime
from content_core import *
from content_services import S, BLURB

OUT = os.path.join(os.path.dirname(__file__), "dist")
SRC = os.path.join(os.path.dirname(__file__), "src")
TODAY = datetime.date.today().isoformat()
GA4 = "G-4NGWZ4EXD8"
BY = {s["slug"]: s for s in S}
e = html.escape

LOGO = ('<svg viewBox="0 0 40 40" aria-hidden="true" focusable="false"><rect width="40" height="40" rx="3" fill="#1F4D3A"/>'
        '<path d="M8.5 30V11.5l7.25 11 7.25-11V30" fill="none" stroke="#F5F3EE" stroke-width="2.6" stroke-linejoin="miter" stroke-linecap="square"/>'
        '<path d="M23 11.5h9.5M27.75 11.5V30" fill="none" stroke="#F5F3EE" stroke-width="2.6" stroke-linecap="square"/></svg>')
WA_ICON = '<svg viewBox="0 0 24 24" aria-hidden="true"><path fill="currentColor" d="M12 2a10 10 0 0 0-8.6 15.1L2 22l5-1.3A10 10 0 1 0 12 2Zm0 18.2a8.2 8.2 0 0 1-4.2-1.2l-.3-.2-3 .8.8-2.9-.2-.3A8.2 8.2 0 1 1 12 20.2Zm4.5-6.1c-.2-.1-1.5-.7-1.7-.8s-.4-.1-.6.1-.7.8-.8 1-.3.2-.5.1a6.7 6.7 0 0 1-3.3-2.9c-.3-.4.2-.4.7-1.4a.5.5 0 0 0 0-.4l-.8-1.8c-.2-.5-.4-.4-.6-.4h-.5a1 1 0 0 0-.7.3 3 3 0 0 0-.9 2.2 5.1 5.1 0 0 0 1.1 2.7 11.7 11.7 0 0 0 4.5 4c1.7.7 2.3.8 3.2.6a2.7 2.7 0 0 0 1.8-1.2 2.2 2.2 0 0 0 .1-1.2c0-.1-.2-.2-.5-.3Z"/></svg>'

def wa(text): return WA + "?text=" + text.replace(" ", "%20").replace("'", "%27")

# ---------- schema ----------
PERSON = {"@type": "Person", "@id": SITE + "/#manish", "name": NAME,
          "jobTitle": "Digital Growth & Ecommerce Consultant",
          "description": "Ecommerce, SEO and performance marketing consultant based in Noida, India, with 6+ years of hands-on work on marketplaces, online stores and paid media.",
          "url": SITE + "/about/", "image": SITE + "/manish-portrait.jpg", "email": EMAIL, "telephone": PHONE_TEL,
          "sameAs": [LINKEDIN],
          "address": {"@type": "PostalAddress", "addressLocality": "Noida", "addressRegion": "Uttar Pradesh", "addressCountry": "IN"},
          "worksFor": {"@id": SITE + "/#business"},
          "alumniOf": [{"@type": "CollegeOrUniversity", "name": "Chaudhary Charan Singh University"}],
          "hasCredential": [{"@type": "EducationalOccupationalCredential", "name": n, "credentialCategory": "certification", "recognizedBy": {"@type": "Organization", "name": i}} for n, i, d, m in CERTS],
          "knowsAbout": ["Ecommerce management", "Amazon Seller Central", "Flipkart", "Meesho", "eBay", "Etsy", "Shopify", "WooCommerce", "WordPress",
                         "Search engine optimisation", "Technical SEO", "Google Ads", "Performance Max", "Meta Ads", "GA4", "Google Search Console",
                         "Conversion rate optimisation", "Marketplace advertising", "Growth marketing"]}
BUSINESS = {"@type": "ProfessionalService", "@id": SITE + "/#business", "name": "Manish Tyagi — Ecommerce & Digital Growth Consultant",
            "alternateName": "Manishworks", "url": SITE + "/", "logo": SITE + "/assets/logo.svg", "image": SITE + "/og-image.jpg",
            "email": EMAIL, "telephone": PHONE_TEL, "priceRange": "₹₹", "founder": {"@id": SITE + "/#manish"},
            "address": {"@type": "PostalAddress", "addressLocality": "Noida", "addressRegion": "Uttar Pradesh", "postalCode": "201301", "addressCountry": "IN"},
            "areaServed": [{"@type": "City", "name": "Noida"}, {"@type": "City", "name": "Greater Noida"}, {"@type": "AdministrativeArea", "name": "Delhi NCR"},
                           {"@type": "Country", "name": "India"}, {"@type": "Country", "name": "United Arab Emirates"}, {"@type": "Country", "name": "United States"}],
            "sameAs": [LINKEDIN]}
WEBSITE = {"@type": "WebSite", "@id": SITE + "/#website", "url": SITE + "/", "name": "Manish Tyagi", "publisher": {"@id": SITE + "/#manish"}, "inLanguage": "en-IN"}

def crumbs_schema(trail):
    return {"@type": "BreadcrumbList", "itemListElement": [{"@type": "ListItem", "position": i + 1, "name": n, "item": SITE + u} for i, (n, u) in enumerate(trail)]}

def faq_schema(faqs):
    return {"@type": "FAQPage", "mainEntity": [{"@type": "Question", "name": q, "acceptedAnswer": {"@type": "Answer", "text": a}} for q, a in faqs]}

def ld(graph):
    return '<script type="application/ld+json">' + json.dumps({"@context": "https://schema.org", "@graph": graph}, ensure_ascii=False, separators=(",", ":")) + "</script>"

# ---------- chrome ----------
def mega():
    cols = []
    for key, label in CATS:
        items = "".join(f'<li><a href="/{s["slug"]}/">{e(s["nav"])}</a></li>' for s in S if s["cat"] == key)
        cols.append(f'<div><h3><a href="/services/#{key}">{e(label)}</a></h3><ul>{items}</ul></div>')
    return "".join(cols)

def sheet():
    out = []
    for key, label in CATS:
        items = "".join(f'<li><a href="/{s["slug"]}/">{e(s["nav"])}</a></li>' for s in S if s["cat"] == key)
        out.append(f'<details><summary>{e(label)}</summary><ul>{items}</ul></details>')
    return "".join(out)

def header(active):
    def cur(k): return ' aria-current="page"' if active == k else ""
    return f'''<a class="skip" href="#main">Skip to content</a>
<header class="hd"><div class="wrap hd-in">
<a href="/" class="brand" aria-label="Manish Tyagi, home">{LOGO}<span>Manish Tyagi</span></a>
<nav class="nav" aria-label="Primary">
<div class="dd"><button type="button" aria-expanded="false" aria-controls="mega">Services</button><div class="mega" id="mega"><div class="mega-in">{mega()}</div></div></div>
<a href="/work/"{cur("work")}>Work</a><a href="/about/"{cur("about")}>About</a><a href="/blog/">Insights</a>
<a href="/contact/" class="btn btn-ink btn-sm" style="margin-left:.5rem">Start a project</a>
</nav>
<button type="button" class="menu-btn" id="menuBtn" aria-expanded="false" aria-controls="sheet">Menu</button>
</div></header>
<div class="sheet" id="sheet" hidden>{sheet()}<a href="/work/">Work</a><a href="/about/">About</a><a href="/blog/">Insights</a><a href="/contact/" class="btn btn-ink">Start a project</a></div>'''

def footer():
    cols = []
    for key, label in CATS[:4]:
        items = "".join(f'<li><a href="/{s["slug"]}/">{e(s["nav"])}</a></li>' for s in S if s["cat"] == key)
        cols.append(f'<div><h3>{e(label)}</h3><ul>{items}</ul></div>')
    more = "".join(f'<li><a href="/{s["slug"]}/">{e(s["nav"])}</a></li>' for s in S if s["cat"] == "more")
    return f'''<footer class="ft"><div class="wrap">
<div class="ft-cta"><h2>Let’s grow your store, search and sales.</h2><div class="cta-row"><a class="btn btn-ink" href="/contact/">Start a project</a><a class="btn btn-line" href="{wa("Hi Manish, I would like to discuss a project.")}">{WA_ICON}WhatsApp</a></div></div>
<div class="ft-top"><div><a href="/" class="brand">{LOGO}<span>Manish Tyagi</span></a>
<p>Ecommerce, SEO, paid media and websites for brands in Noida, Delhi NCR, across India and abroad. One consultant, doing the work himself.</p>
<p><a href="{WA}">WhatsApp {PHONE_DISPLAY}</a><br><a href="mailto:{EMAIL}">{EMAIL}</a><br><a href="{LINKEDIN}" rel="me">LinkedIn</a></p>
<h3 style="margin-top:1.6rem">Growth & brand</h3><ul>{more}</ul></div>
<div class="ft-cols">{"".join(cols)}</div></div>
<div class="ft-bot"><span>© {datetime.date.today().year} Manish Tyagi · Noida, Uttar Pradesh, India</span><span><a href="/about/">About</a> · <a href="/work/">Work</a> · <a href="/services/">All services</a> · <a href="/contact/">Contact</a> · <a href="/sitemap.xml">Sitemap</a></span></div>
</div></footer>
<div class="mcta"><a class="btn btn-ink" href="{wa("Hi Manish, I'd like to discuss a project.")}">{WA_ICON}WhatsApp</a><a class="btn btn-line" href="/contact/">Enquire</a></div>'''

def page(path, title, desc, body, graph, active="", robots="index,follow,max-image-preview:large", load=False):
    canon = SITE + path
    return f'''<!DOCTYPE html>
<html lang="en-IN">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>{e(title)}</title>
<meta name="description" content="{e(desc)}">
<meta name="robots" content="{robots}">
<link rel="canonical" href="{canon}">
<meta name="author" content="Manish Tyagi">
<meta property="og:type" content="website"><meta property="og:site_name" content="Manish Tyagi">
<meta property="og:title" content="{e(title)}"><meta property="og:description" content="{e(desc)}">
<meta property="og:url" content="{canon}"><meta property="og:image" content="{SITE}/og-image.jpg"><meta property="og:locale" content="en_IN">
<meta name="twitter:card" content="summary_large_image">
<meta name="theme-color" content="#0A0C10">
<link rel="icon" href="/assets/favicon.svg" type="image/svg+xml"><link rel="alternate icon" href="/favicon.png" type="image/png">
<link rel="preconnect" href="https://fonts.googleapis.com"><link rel="preconnect" href="https://fonts.gstatic.com" crossorigin>
<link rel="stylesheet" href="https://fonts.googleapis.com/css2?family=Archivo:wdth,wght@62..125,400..900&family=Inter:wght@400;500;600;700&display=swap">
<link rel="stylesheet" href="/assets/mw.css?v={TODAY}">
<script async src="https://www.googletagmanager.com/gtag/js?id={GA4}"></script>
<script>window.dataLayer=window.dataLayer||[];function gtag(){{dataLayer.push(arguments);}}gtag('js',new Date());gtag('config','{GA4}');</script>
{ld(graph)}
</head>
<body>
{header(active)}
<main id="main">
{body}
</main>
{footer()}
<script src="/assets/mw.js?v={TODAY}" defer></script>
</body>
</html>'''

# ---------- blocks ----------
PLAT_BY = {n: (c, s) for n, c, s in PLATFORMS}
def plat(n, small=True):
    c, s = PLAT_BY[n]
    sm = f"<small>{e(s)}</small>" if small else ""
    return f'<span class="plat"><i aria-hidden="true">{e(c)}</i>{e(n)}{sm}</span>'
def marquee():
    items = "".join(plat(n) for n, _, _ in PLATFORMS)
    return f'<div class="marquee" aria-label="Platforms I work on"><div class="marquee-track">{items}<span aria-hidden="true" style="display:contents">{items}</span></div></div>'
def certs_html():
    return '<div class="certs">' + "".join(f'<article class="cert"><div class="seal" aria-hidden="true">{e(m)}</div><h3>{e(n)}</h3><p>{e(i)}</p><small>{e(d)}</small></article>' for n, i, d, m in CERTS) + '</div>'

def crumbs_html(trail):
    items = "".join((f'<li><a href="{u}">{e(n)}</a></li>' if i < len(trail) - 1 else f'<li aria-current="page">{e(n)}</li>') for i, (n, u) in enumerate(trail))
    return f'<nav class="crumbs" aria-label="Breadcrumb"><ol>{items}</ol></nav>'

SERVICE_OPTS = [("", "Choose a service")] + [(s["nav"], s["nav"]) for s in S] + [("Not sure yet", "Not sure yet")]

def enquiry_form(service_name="", heading="Tell me about the project.", intro="Share a little about your business and what you need. I reply within one working day, usually the same day on WhatsApp.", ink=True):
    opts = "".join(f'<option value="{e(v)}"{" selected" if v == service_name else ""}>{e(l)}</option>' for v, l in SERVICE_OPTS)
    cls = "sec ink" if ink else "sec"
    return f'''<section class="{cls}" id="contact" aria-labelledby="contact-h"><div class="wrap contact-grid">
<div>
<h2 class="h2" id="contact-h">{e(heading)}</h2>
<p class="lede" style="margin:1rem 0 2rem;color:inherit;opacity:.85">{e(intro)}</p>
<p id="sent" hidden tabindex="-1" style="border:1px solid currentColor;padding:1rem;max-width:none">Thanks, your enquiry has been sent. I'll reply within one working day. For anything urgent, message me on WhatsApp.</p>
<form class="form enquiry" data-form="enquiry" method="post" action="/contact/send.php" novalidate>
<div class="field"><label for="f-name">Your name</label><input id="f-name" name="name" autocomplete="name" required></div>
<div class="field"><label for="f-company">Company or website</label><input id="f-company" name="company" autocomplete="organization"></div>
<div class="field"><label for="f-email">Email</label><input id="f-email" name="email" type="email" autocomplete="email"></div>
<div class="field"><label for="f-phone">Phone or WhatsApp</label><input id="f-phone" name="phone" type="tel" autocomplete="tel"></div>
<div class="field"><label for="f-service">Service</label><select id="f-service" name="service">{opts}</select></div>
<div class="field"><label for="f-budget">Monthly budget or project size</label><select id="f-budget" name="budget"><option value="">Prefer not to say</option><option>Under ₹25,000</option><option>₹25,000–₹50,000</option><option>₹50,000–₹1,00,000</option><option>Above ₹1,00,000</option></select></div>
<div class="field full"><label for="f-msg">What do you need help with?</label><textarea id="f-msg" name="message" required></textarea></div>
<div class="hp" aria-hidden="true"><label for="f-web">Leave this empty</label><input id="f-web" name="website" tabindex="-1" autocomplete="off"></div>
<input type="hidden" name="source" value=""><input type="hidden" name="ts" value="">
<div class="full cta-row"><button class="btn {"btn-line" if not ink else "btn-ink"}" type="submit" style="{"background:var(--paper);color:var(--ink);border-color:var(--paper)" if ink else ""}">Send enquiry</button>
<p class="form-note form-error" role="alert"></p></div>
<p class="form-note full">Your details are used only to reply to this enquiry.</p>
</form></div>
<div class="direct">
<a href="{wa("Hi Manish, I'd like to discuss " + (service_name or "a project") + ".")}"><small>WhatsApp, fastest</small><strong>{PHONE_DISPLAY}</strong></a>
<a href="{wa("Hi Manish, I'd like to book a 20-minute call about " + (service_name or "my business") + ".")}"><small>Book a call</small><strong>20-minute consultation</strong></a>
<a href="mailto:{EMAIL}"><small>Email</small><strong>{EMAIL}</strong></a>
<a href="{LINKEDIN}"><small>LinkedIn</small><strong>in/mtyagi9267</strong></a>
<div><small>Based in</small><strong>Noida, Delhi NCR</strong></div>
</div></div></section>'''

def case_html(k):
    c = CASES[k]
    did = "".join(f"<li>{e(x)}</li>" for x in c["did"])
    return f'''<li class="case"><div class="meta"><b>{e(c["who"])}</b><span>{e(c["where"])}</span><span>· {e(c["when"])}</span></div>
<div><h3>{e(c["title"])}</h3><p>{e(c["body"])}</p></div><ul aria-label="Scope">{did}</ul></li>'''

def index_list(slugs):
    return '<ul class="index">' + "".join(f'<li><a href="/{x}/"><strong>{e(BY[x]["nav"])}</strong><span>{e(BLURB[x])}</span><i aria-hidden="true">›</i></a></li>' for x in slugs) + "</ul>"

KEEP = ("eBay","Amazon","Flipkart","Meesho","Etsy","Shopify","WordPress","Google","Meta","SEO")
def soft(n):
    return n if n.split()[0] in KEEP else n[0].lower() + n[1:]

# ---------- service page ----------
def service_page(s):
    path = f'/{s["slug"]}/'
    trail = [("Home", "/"), ("Services", "/services/"), (s["nav"], path)]
    who = "".join(f'<div><h3>{e(t)}</h3><p>{e(d)}</p></div>' for t, d in s["who"])
    scope = "".join(f'<div><h3>{e(h)}</h3><ul>{"".join(f"<li>{e(i)}</li>" for i in items)}</ul></div>' for h, items in s["scope"])
    steps = "".join(f'<li><h3>{e(t)}</h3><p>{e(d)}</p></li>' for t, d in PROCESS[s["cat"]])
    notes = "".join(f"<p>{e(p)}</p>" for p in s["notes"])
    faqs = "".join(f'<details><summary>{e(q)}</summary><p>{e(a)}</p></details>' for q, a in s["faqs"])
    table = ""
    if s.get("table"):
        hd, rows = s["table"]
        table = ('<div class="tbl-wrap" style="margin-top:2.5rem"><table class="tbl"><thead><tr>' + "".join(f"<th scope=\"col\">{e(h)}</th>" for h in hd) + "</tr></thead><tbody>"
                 + "".join("<tr>" + "".join(f"<td>{e(c)}</td>" for c in r) + "</tr>" for r in rows) + "</tbody></table></div>")
    price = f'<p style="margin:1.4rem 0 0;color:var(--amber);font-weight:600">{e(s["price"])} · fixed quote, no tax on top</p>' if s.get("price") else ""
    case = f'''<section class="sec" aria-labelledby="work-h"><div class="wrap split"><div class="side"><h2 class="h2" id="work-h">Related work</h2><p>Client names are shared privately once we're talking.</p><p><a href="/work/">See all work</a></p></div>
<ul class="cases">{case_html(s["case"])}</ul></div></section>''' if s.get("case") else ""
    body = f'''<section class="page-hero"><div class="grid-bg"></div><div class="wrap">
{crumbs_html(trail)}
<p class="kicker">{e(dict(CATS)[s["cat"]])}</p>
<h1 class="h1">{e(s["h1"])}</h1>
<p class="lede">{e(s["lede"])}</p>
<div class="cta-row"><a class="btn btn-ink" href="#contact">Request a proposal</a><a class="btn btn-line" href="{wa("Hi Manish, I'd like to discuss " + s["nav"] + ".")}">{WA_ICON}WhatsApp me</a></div>
{price}
<div class="plats">{"".join(plat(n, False) for n in CAT_PLATS[s["cat"]])}</div>
</div></section>
<section class="sec" aria-labelledby="who-h"><div class="wrap"><h2 class="h2" id="who-h" style="margin-bottom:2rem">Who this is for</h2><div class="who">{who}</div></div></section>
<section class="sec tint" aria-labelledby="scope-h"><div class="wrap split"><div class="side"><h2 class="h2" id="scope-h">What's included</h2><p>Scoped to your business in a fixed quote. Most engagements cover all four areas.</p></div>
<div><div class="scope">{scope}</div>{table}</div></div></section>
<section class="sec" aria-labelledby="how-h"><div class="wrap split"><div class="side"><h2 class="h2" id="how-h">How I approach it</h2></div><div class="prose">{notes}</div></div></section>
<section class="sec ink" aria-labelledby="steps-h"><div class="wrap"><h2 class="h2" id="steps-h" style="margin-bottom:2.2rem">How the work runs</h2><ol class="steps">{steps}</ol></div></section>
{case}
<section class="sec" aria-labelledby="faq-h"><div class="wrap split"><div class="side"><h2 class="h2" id="faq-h">Questions</h2><p>Something else? <a href="{wa("Hi Manish, I have a question about " + s["nav"] + ".")}">Ask on WhatsApp</a>.</p></div><div class="faq">{faqs}</div></div></section>
<section class="sec tint" aria-labelledby="rel-h"><div class="wrap split"><div class="side"><h2 class="h2" id="rel-h">Related services</h2></div>{index_list(s["related"])}</div></section>
{enquiry_form(s["nav"], "Let's talk about " + soft(s["nav"]) + ".")}'''
    graph = [WEBSITE, PERSON, BUSINESS,
             {"@type": "Service", "@id": SITE + path + "#service", "name": s["nav"], "serviceType": s["primary"],
              "description": s["desc"], "url": SITE + path, "provider": {"@id": SITE + "/#business"},
              "areaServed": BUSINESS["areaServed"], "audience": {"@type": "BusinessAudience", "audienceType": "Businesses and ecommerce sellers"}},
             {"@type": "WebPage", "@id": SITE + path, "url": SITE + path, "name": s["title"], "isPartOf": {"@id": SITE + "/#website"},
              "about": {"@id": SITE + path + "#service"}, "author": {"@id": SITE + "/#manish"}, "dateModified": TODAY, "inLanguage": "en-IN"},
             crumbs_schema(trail), faq_schema(s["faqs"])]
    return page(path, s["title"], s["desc"], body, graph)

# ---------- home ----------
LEDGER = [("Amazon India & Amazon.com", "Flat files, listings, account health, Sponsored Products"),
          ("Flipkart & Meesho", "Bulk catalogues, listing content, pricing, ads"),
          ("eBay & Etsy", "Export listings, store setup, SEO for buyers abroad"),
          ("Shopify & WooCommerce", "Store builds, speed, product feeds, tracking"),
          ("Google & Meta", "Search, Shopping, Performance Max, paid social"),
          ("Search", "Technical SEO, content, links, local SEO")]

PRACTICES = [
    ("ecom", "Ecommerce & marketplaces", "Catalogues, listings, account health and marketplace ads, run day to day on Amazon, Flipkart, Meesho, eBay and Etsy, plus your own store.",
     ["Amazon", "Flipkart", "Meesho", "eBay", "Etsy", "Flat files", "Sponsored ads"],
     ["marketplace-management", "amazon-account-management", "ebay-account-management", "ecommerce-consultant-noida"]),
    ("seo", "SEO & organic growth", "Technical fixes, page-level optimisation and links, measured in Search Console against where you started. Strategy and implementation from one person.",
     ["Technical SEO", "Core Web Vitals", "Schema", "Local SEO", "Link building"],
     ["seo-expert-noida", "technical-seo", "ecommerce-seo", "local-seo"]),
    ("paid", "Performance marketing", "Google, Meta and marketplace ads built on tracking you can trust, with budget moved toward what makes money after costs.",
     ["Google Ads", "Shopping", "Performance Max", "Meta Ads", "GA4", "Tag Manager"],
     ["google-ads", "meta-ads", "performance-marketing", "conversion-tracking-ga4"]),
    ("web", "Websites & conversion", "Fast, SEO-ready WordPress, Shopify and hand-coded sites, and the landing pages and fixes that turn visitors into enquiries.",
     ["WordPress", "Elementor", "Shopify", "WooCommerce", "HTML/CSS/PHP", "CRO"],
     ["website-development-noida", "shopify-developer", "wordpress-developer-noida", "conversion-rate-optimization"]),
]

def home():
    ledger = "".join(f'<div class="ledger-row"><b>{e(a)}</b><span>{e(b)}</span></div>' for a, b in LEDGER)
    prac = ""
    for key, title, text, chips, links in PRACTICES:
        prac += f'''<div class="practice" id="{key}"><div><h3 class="h2">{e(title)}</h3><p class="muted">{e(text)}</p>
<ul class="chips">{"".join(f"<li>{e(c)}</li>" for c in chips)}</ul></div>{index_list(links)}</div>'''
    tools = "".join(f'<div><h3>{e(a)}</h3><p>{e(b)}</p></div>' for a, b in TOOLS)
    notes = "".join(f'<article><h3>{e(a)}</h3><p>{e(b)}</p></article>' for a, b in FIELD_NOTES)
    cases = "".join(case_html(k) for k in ["hair", "export", "uae", "packaging"])
    console = "".join(f'<div class="op" data-tasks="{e(ts)}"><div class="op-ic">{e(ic)}</div><div class="op-t"><b>{e(nm)}</b><span>{e(ts.split("|")[0])}</span><div class="op-bar"><i></i></div></div><span class="pill">Done</span></div>' for ic, nm, ts in CONSOLE)
    body = f'''<section class="hero"><div class="grid-bg"></div><div class="wrap hero-grid">
<div>
<p class="kicker">Available for new projects · Noida, India</p>
<h1 class="display"><span class="line"><span>Ecommerce &amp;</span></span><span class="line"><span>growth consultant</span></span><span class="line"><span>who runs the</span></span><span class="line"><span><em>work himself.</em></span></span></h1>
<p class="lede"><strong>Manish Tyagi</strong> runs marketplace accounts, online stores, SEO and paid media for brands in Noida, across India and abroad. Six years hands-on, and no account manager between you and the person doing it.</p>
<div class="cta-row"><a class="btn btn-ink" href="/contact/">Start a project</a><a class="btn btn-line" href="{wa("Hi Manish, I would like a free review of my store or website.")}">{WA_ICON}Free review on WhatsApp</a></div>
<div class="hero-meta"><span>6+ years hands-on</span><span>India, UAE and US clients</span><span>Google and Flipkart certified</span></div>
</div>
<div class="console" aria-label="Examples of the work I run each week"><div class="console-top"><b>Live operations</b><span>This week</span></div>{console}</div>
</div></section>
{marquee()}

<section class="sec" aria-labelledby="intro-h"><div class="wrap split">
<div class="side"><figure class="portrait" style="margin:0;max-width:340px"><img src="/manish-portrait.jpg" alt="Manish Tyagi, ecommerce and digital growth consultant in Noida" width="680" height="850" loading="lazy" decoding="async"><figcaption>Manish Tyagi, Noida</figcaption></figure></div>
<div class="prose"><h2 class="h2" id="intro-h" style="margin-bottom:1.4rem">A growth partner who has sat on the seller's side of the screen.</h2>
<p class="pull">I started in ecommerce operations, uploading flat files and fixing suppressed listings, before moving into SEO, paid media and building websites.</p>
<p>That order matters. When I plan a Google Ads campaign for an online store, I already know what the product feed looks like and which SKUs have stock. When I rewrite a service page for SEO, I'm also thinking about the form at the bottom and whether anyone will fill it in.</p>
<p>Today I work with ecommerce brands, exporters and service businesses as a freelance consultant: setting strategy where it's needed and doing the hands-on work myself. <a href="/about/">More about me</a>.</p></div>
</div></section>

<section class="sec" aria-labelledby="prac-h" id="services"><div class="wrap">
<h2 class="h2" id="prac-h" style="margin-bottom:var(--s5);max-width:22ch">Four practices, run as one plan.</h2>
{prac}
<p style="margin-top:2rem"><a class="btn btn-line" href="/services/">All {len(S)} services</a></p>
</div></section>

<section class="sec ink" aria-labelledby="work-h"><div class="wrap">
<div class="split" style="margin-bottom:2.5rem"><div><h2 class="h2" id="work-h">Selected work</h2></div><p class="muted" style="margin:0">Real, current engagements. Client names are kept private and shared once we're talking, so competitors can't copy the playbook.</p></div>
<ul class="cases">{cases}</ul>
<p style="margin-top:2rem"><a class="btn btn-line" style="color:var(--paper);border-color:var(--paper)" href="/work/">See all work</a></p>
</div></section>

<section class="sec" aria-labelledby="facts-h"><div class="wrap">
<h2 class="h2" id="facts-h" style="margin-bottom:2rem">The short version.</h2>
<div class="facts"><div><strong class="num" data-count="6" data-suffix="+">6+</strong><span>years in ecommerce operations, SEO and paid media</span></div><div><strong data-count="9">9</strong><span>platforms run hands-on, from Seller Central to Shopify</span></div><div><strong data-count="3">3</strong><span>countries: clients in India, the UAE and the US</span></div><div><strong data-count="4">4</strong><span>active certifications from Google, Flipkart and HubSpot</span></div></div>
</div></section>

<section class="sec tint" aria-labelledby="cert-h"><div class="wrap">
<div class="split" style="margin-bottom:2.5rem"><h2 class="h2" id="cert-h">Certified by the platforms I work on.</h2><p class="muted" style="margin:0">Current certifications from Google, Flipkart and HubSpot. Credentials are listed on <a href="{LINKEDIN}">LinkedIn</a>.</p></div>
{certs_html()}</div></section>

<section class="sec" aria-labelledby="tools-h"><div class="wrap split">
<div class="side"><h2 class="h2" id="tools-h">Tools and platforms</h2><p>What I use every week, not a logo wall.</p></div>
<div class="tools">{tools}</div></div></section>

<section class="sec" aria-labelledby="appr-h"><div class="wrap split">
<div class="side"><h2 class="h2" id="appr-h">How I work</h2></div>
<div class="prose">
<h3>Fix the leaks before buying more traffic.</h3><p>Suppressed listings, broken tracking, pages Google can't index. These cost more than any campaign can make up, and they're usually cheaper to fix.</p>
<h3>One plan across channels.</h3><p>SEO, ads, marketplaces and the website are planned together, so each one supports the others instead of competing for the same budget.</p>
<h3>You own everything.</h3><p>Accounts, stores, domains, analytics and ad accounts stay in your name. Ad spend is paid directly by you and never marked up.</p>
<h3>Plain reporting.</h3><p>A monthly summary of what changed, what it moved and what's next, written for the business owner rather than a marketing team.</p>
</div></div></section>

<section class="sec tint" aria-labelledby="notes-h"><div class="wrap">
<div class="split" style="margin-bottom:2.5rem"><h2 class="h2" id="notes-h">Field notes</h2><p class="muted" style="margin:0">Short lessons from the work. Longer articles are on the <a href="/blog/">insights blog</a>.</p></div>
<div class="notes">{notes}</div></div></section>

{enquiry_form("", "Send your store or website. I'll tell you what I'd fix first.")}'''
    graph = [WEBSITE, PERSON, BUSINESS,
             {"@type": "WebPage", "@id": SITE + "/", "url": SITE + "/", "name": "Manish Tyagi — Ecommerce & Digital Growth Consultant in Noida",
              "isPartOf": {"@id": SITE + "/#website"}, "about": {"@id": SITE + "/#manish"}, "dateModified": TODAY, "inLanguage": "en-IN"},
             {"@type": "OfferCatalog", "@id": SITE + "/#services", "name": "Services", "itemListElement": [
                 {"@type": "Offer", "itemOffered": {"@type": "Service", "name": s["nav"], "url": f'{SITE}/{s["slug"]}/'}} for s in S]}]
    return page("/", "Ecommerce Consultant & SEO Expert in Noida | Manish Tyagi — Digital Growth Consultant",
                "Manish Tyagi is an ecommerce consultant, SEO specialist and performance marketer in Noida. Amazon, Flipkart, Meesho, eBay and Shopify management, SEO, Google and Meta ads, and websites.",
                body, graph, load=True)

# ---------- about ----------
def about():
    trail = [("Home", "/"), ("About Manish Tyagi", "/about/")]
    body = f'''<section class="page-hero"><div class="grid-bg"></div><div class="wrap">{crumbs_html(trail)}
<div class="hero-grid" style="align-items:start">
<div><h1 class="h1">Manish Tyagi, ecommerce and digital growth consultant in Noida</h1>
<p class="lede" style="margin-bottom:1.6rem">I help brands sell more online by running the parts that decide it: marketplace catalogues and ads, online stores, SEO, paid media and the websites that convert the traffic.</p>
<p>I'm based in Noida, Uttar Pradesh, and work with businesses across Delhi NCR, India, the UAE and the United States. I've spent six years in ecommerce and growth marketing, starting in marketplace operations and moving into SEO, performance marketing and web development.</p>
<div class="cta-row" style="margin-top:2rem"><a class="btn btn-ink" href="/contact/">Work with me</a><a class="btn btn-line" href="{LINKEDIN}">LinkedIn profile</a></div></div>
<figure class="portrait" style="margin:0"><img src="/manish-portrait.jpg" alt="Portrait of Manish Tyagi" width="680" height="850" fetchpriority="high"><figcaption>Manish Tyagi · Noida, India</figcaption></figure>
</div></div></section>
{marquee()}
<section class="sec" aria-labelledby="what-h"><div class="wrap split"><div class="side"><h2 class="h2" id="what-h">What I do</h2></div>
<div class="prose">
<p>I work as a freelance consultant with ecommerce brands, exporters and service businesses. Most clients come to me with one of three problems: marketplace accounts that aren't selling as they should, a website that doesn't rank or convert, or ad spend that nobody can tie to revenue.</p>
<p>My specialisations are:</p>
<ul><li><a href="/marketplace-management/">Marketplace management</a> on <a href="/amazon-account-management/">Amazon</a>, <a href="/flipkart-account-management/">Flipkart</a>, <a href="/meesho-account-management/">Meesho</a>, <a href="/ebay-account-management/">eBay</a> and <a href="/etsy-store-management/">Etsy</a></li>
<li><a href="/seo-expert-noida/">SEO</a>, especially <a href="/technical-seo/">technical SEO</a> and <a href="/ecommerce-seo/">ecommerce SEO</a></li>
<li><a href="/performance-marketing/">Performance marketing</a> on <a href="/google-ads/">Google Ads</a> and <a href="/meta-ads/">Meta</a>, with <a href="/conversion-tracking-ga4/">GA4 and conversion tracking</a></li>
<li><a href="/website-development-noida/">Website development</a> on <a href="/shopify-developer/">Shopify</a>, <a href="/wordpress-developer-noida/">WordPress</a> and hand-coded HTML</li></ul>
<p>Alongside client work I run <a href="https://www.reddit.com/r/EcomSellersIndia/">r/EcomSellersIndia</a>, a community for Indian marketplace sellers.</p>
</div></div></section>

<section class="sec tint" aria-labelledby="exp-h"><div class="wrap split"><div class="side"><h2 class="h2" id="exp-h">Experience</h2><p>Six years of hands-on work, built up one layer at a time.</p></div>
<ol class="timeline">
<li><time>2020–2022</time><div><h3>Marketplace operations</h3><p>Day-to-day work inside Amazon and Flipkart seller accounts: listings, catalogue uploads and order management.</p></div></li>
<li><time>2022–2024</time><div><h3>Ecommerce specialist</h3><p>Catalogue management at scale, flat files, listing optimisation and marketplace advertising.</p></div></li>
<li><time>2024–2025</time><div><h3>Ecommerce management</h3><p>Running marketplace operations and growth for brand accounts across several channels.</p></div></li>
<li><time>2025–now</time><div><h3>Growth marketing and web</h3><p>SEO, Google and Meta ads, websites and client acquisition for businesses in India, the UAE and the US.</p></div></li>
<li><time>Ongoing</time><div><h3>Freelance consultant</h3><p>Ecommerce, SEO, paid media and website projects for brands in India and abroad. <a href="/work/">See selected work</a>.</p></div></li>
</ol></div></section>

<section class="sec" aria-labelledby="ed-h"><div class="wrap split"><div class="side"><h2 class="h2" id="ed-h">Education and certifications</h2></div>
<div class="scope"><div><h3>Education</h3><ul><li>MSc Chemistry, Chaudhary Charan Singh University (2020–2022)</li><li>BSc Physics, Chemistry and Mathematics (2016–2019)</li></ul></div>
<div><h3>Certifications</h3><ul>{"".join(f"<li>{e(n)} ({e(i)})</li>" for n, i, d, m in CERTS)}</ul></div>
<div><h3>Industries</h3><ul><li>Ecommerce and D2C</li><li>Healthcare and aesthetics</li><li>Education</li><li>Retail</li><li>Professional services and B2B</li></ul></div>
<div><h3>Markets</h3><ul><li>Noida, Greater Noida and Delhi NCR</li><li>Across India</li><li>United Arab Emirates</li><li>United States (export and local clients)</li></ul></div></div>
</div></section>

<section class="sec tint" aria-labelledby="ac-h"><div class="wrap"><h2 class="h2" id="ac-h" style="margin-bottom:2rem">Certifications</h2>{certs_html()}</div></section>
<section class="sec ink" aria-labelledby="hw-h"><div class="wrap split"><div class="side"><h2 class="h2" id="hw-h">Why work with one person</h2></div>
<div class="prose"><p>You speak to the person doing the work. There's no account manager relaying messages and no junior team learning on your account.</p>
<p>I keep the setup honest: accounts stay in your name, ad spend goes directly to the platform, quotes are fixed and in writing, and reporting says what didn't work as clearly as what did.</p></div></div></section>
{enquiry_form("", "Want to work together?", ink=False)}'''
    graph = [WEBSITE, PERSON, BUSINESS,
             {"@type": "ProfilePage", "@id": SITE + "/about/", "url": SITE + "/about/", "name": "About Manish Tyagi", "mainEntity": {"@id": SITE + "/#manish"},
              "isPartOf": {"@id": SITE + "/#website"}, "dateModified": TODAY, "inLanguage": "en-IN"}, crumbs_schema(trail)]
    return page("/about/", "About Manish Tyagi | Ecommerce, SEO & Digital Growth Consultant in Noida",
                "Who is Manish Tyagi? An ecommerce, SEO and performance marketing consultant in Noida with 6+ years of hands-on work on marketplaces, online stores and paid media.",
                body, graph, active="about")

# ---------- services hub ----------
def services_hub():
    trail = [("Home", "/"), ("Services", "/services/")]
    blocks = ""
    for key, label in CATS:
        items = [s["slug"] for s in S if s["cat"] == key]
        blocks += f'<section class="sec" id="{key}" aria-labelledby="h-{key}"><div class="wrap split"><div class="side"><h2 class="h2" id="h-{key}">{e(label)}</h2><p>{len(items)} services</p></div>{index_list(items)}</div></section>'
    body = f'''<section class="page-hero"><div class="grid-bg"></div><div class="wrap">{crumbs_html(trail)}
<h1 class="h1">Ecommerce, SEO, performance marketing and website services</h1>
<p class="lede">Every service below has its own page with scope, process and FAQs. Most clients combine two or three; I'll recommend what's worth doing first after a free review.</p></div></section>
{blocks}{enquiry_form("", "Not sure which service you need?", "Describe the problem in a sentence or two. I'll tell you honestly which service fits, or whether you need one at all.")}'''
    graph = [WEBSITE, PERSON, BUSINESS, crumbs_schema(trail),
             {"@type": "CollectionPage", "@id": SITE + "/services/", "url": SITE + "/services/", "name": "Services", "isPartOf": {"@id": SITE + "/#website"},
              "hasPart": [{"@id": f'{SITE}/{s["slug"]}/#service'} for s in S]}]
    return page("/services/", "Services | Ecommerce, SEO, Google & Meta Ads, Shopify & WordPress — Manish Tyagi",
                "All services from Manish Tyagi in Noida: marketplace management, ecommerce consulting, SEO, Google and Meta ads, Shopify and WordPress development, and CRO.",
                body, graph)

# ---------- work ----------
def work():
    trail = [("Home", "/"), ("Work", "/work/")]
    cases = "".join(case_html(k) for k in CASES)
    body = f'''<section class="page-hero"><div class="grid-bg"></div><div class="wrap">{crumbs_html(trail)}
<h1 class="h1">Selected ecommerce, SEO and growth work</h1>
<p class="lede">Current and recent engagements, described by what the work involved. Client names, store links and results are shared privately once we're talking, so competitors can't copy them.</p></div></section>
<section class="sec" style="border-top:0;padding-top:0"><div class="wrap"><ul class="cases">{cases}</ul></div></section>
<section class="sec tint"><div class="wrap split"><div class="side"><h2 class="h2">Why no logos or numbers?</h2></div>
<div class="prose"><p>Most of my clients compete in crowded marketplaces. Publishing their store names and results would hand their competitors a map. I'd rather keep that trust and walk you through relevant work, with real figures, on a call.</p>
<p><a href="{wa("Hi Manish, I'd like to see examples of work similar to my business.")}">Ask for examples relevant to your business</a>.</p></div></div></section>
{enquiry_form("", "Want results like these for your business?")}'''
    graph = [WEBSITE, PERSON, BUSINESS, crumbs_schema(trail),
             {"@type": "CollectionPage", "@id": SITE + "/work/", "url": SITE + "/work/", "name": "Selected work", "author": {"@id": SITE + "/#manish"}, "isPartOf": {"@id": SITE + "/#website"}}]
    return page("/work/", "Work & Case Studies | Ecommerce, Marketplace & SEO Projects — Manish Tyagi",
                "Selected ecommerce, marketplace, SEO, paid media and website projects by Manish Tyagi for brands in India, the UAE and the US.", body, graph, active="work")

# ---------- contact ----------
def contact():
    trail = [("Home", "/"), ("Contact", "/contact/")]
    body = f'''<section class="page-hero"><div class="grid-bg"></div><div class="wrap">{crumbs_html(trail)}
<h1 class="h1">Contact Manish Tyagi</h1>
<p class="lede">The fastest way to reach me is WhatsApp. For project enquiries, the form below gets your details straight to my inbox. I reply within one working day.</p></div></section>
{enquiry_form("", "Start a project", "Tell me what you sell or what your business does, where you sell it, and what's not working. A store link or website helps.", ink=False)}
<section class="sec tint"><div class="wrap split"><div class="side"><h2 class="h2">What happens next</h2></div>
<ol class="steps" style="grid-template-columns:repeat(3,minmax(0,1fr))"><li><h3>Free review</h3><p>I look at your store, accounts or website and reply with the first things I'd fix.</p></li><li><h3>Short call</h3><p>Twenty minutes on WhatsApp or video to agree goals and scope.</p></li><li><h3>Fixed quote</h3><p>A written quote with scope and timeline. No tax on top, no lock-in.</p></li></ol></div></section>'''
    graph = [WEBSITE, PERSON, BUSINESS, crumbs_schema(trail),
             {"@type": "ContactPage", "@id": SITE + "/contact/", "url": SITE + "/contact/", "name": "Contact Manish Tyagi", "about": {"@id": SITE + "/#business"}, "isPartOf": {"@id": SITE + "/#website"}}]
    return page("/contact/", "Contact Manish Tyagi | Ecommerce & SEO Consultant in Noida",
                "Contact Manish Tyagi, ecommerce and SEO consultant in Noida. WhatsApp +91 96279 40781, email contact@manishworks.com, or send a project enquiry.", body, graph)

def notfound():
    body = f'''<section class="page-hero"><div class="grid-bg"></div><div class="wrap"><h1 class="h1">This page isn't here.</h1>
<p class="lede">The link may be old or mistyped. Try the services list, or go back to the homepage.</p>
<div class="cta-row" style="margin-top:2rem"><a class="btn btn-ink" href="/services/">Browse services</a><a class="btn btn-line" href="/">Homepage</a></div></div></section>'''
    return page("/404.html", "Page not found — Manish Tyagi", "This page could not be found.", body, [WEBSITE], robots="noindex,follow")

# ---------- write ----------
def write(rel, content):
    p = os.path.join(OUT, rel); os.makedirs(os.path.dirname(p), exist_ok=True)
    with open(p, "w", encoding="utf-8") as f: f.write(content)

def build():
    if os.path.exists(OUT): shutil.rmtree(OUT)
    shutil.copytree(SRC, OUT)
    write("assets/logo.svg", LOGO.replace('aria-hidden="true" focusable="false"', 'xmlns="http://www.w3.org/2000/svg" role="img" aria-label="Manish Tyagi"'))
    write("assets/favicon.svg", LOGO.replace('aria-hidden="true" focusable="false"', 'xmlns="http://www.w3.org/2000/svg"'))
    write("index.html", home()); write("about/index.html", about()); write("services/index.html", services_hub())
    write("work/index.html", work()); write("contact/index.html", contact()); write("404.html", notfound())
    for s in S: write(f'{s["slug"]}/index.html', service_page(s))
    urls = [("/", "1.0"), ("/about/", "0.8"), ("/services/", "0.8"), ("/work/", "0.7"), ("/contact/", "0.6")] + [(f'/{s["slug"]}/', "0.9") for s in S]
    write("sitemap.xml", '<?xml version="1.0" encoding="UTF-8"?>\n<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">\n' +
          "".join(f"  <url><loc>{SITE}{u}</loc><lastmod>{TODAY}</lastmod><priority>{p}</priority></url>\n" for u, p in urls) + "</urlset>\n")
    write("robots.txt", "User-agent: *\nAllow: /\n\nDisallow: /contact/send.php\nDisallow: /blog/wp-admin/\nDisallow: /blog/wp-includes/\nDisallow: /blog/?s=\nDisallow: /blog/search/\nAllow: /blog/wp-admin/admin-ajax.php\n\nSitemap: https://manishworks.com/sitemap.xml\nSitemap: https://manishworks.com/blog/wp-sitemap.xml\n")
    print("pages:", 6 + len(S))

if __name__ == "__main__":
    build()
