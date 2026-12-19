#!/usr/bin/env python3
"""Write the static Ferralith site pages from one shared template.

The output is plain HTML committed to the repository. GitHub Pages serves it
as-is. Run:  python3 _site-src/build.py
"""
import os

import art

ROOT = os.path.normpath(os.path.join(os.path.dirname(os.path.abspath(__file__)), ".."))
BASE = "https://ferralith.com"
OG_IMAGE = BASE + "/assets/brand/png/ferralith-og-1200x630.png"
SLIPCURVE_APP = "https://gostrogis.github.io/SLIPCURVE/slipcurve-shell.html"
CNC_DEMO = "/learning/cnc-demo/"
SHAPE_DEMO = "/learning/shape-canvas-demo/"
CNC_SHOWCASE = [
    ("mill", "Mill demonstration", "Mill: facing, pockets, recesses, slots and drilling"),
    ("lathe", "Lathe demonstration", "Lathe: profiles, tapers, radii, domes and grooves"),
]
HOLLOW_MARCH = "https://gostrogis.github.io/HOLLOW-MARCH/"
HOLLOW_MARCH_PLAY = HOLLOW_MARCH + "fight/title/"
EMAIL = "hello@ferralith.com"
PHONE = "778-814-4087"
PHONE_TEL = "+17788144087"

NAV = [
    ("/about/", "About"),
    ("/services/", "Services"),
    ("/consulting/", "Consulting"),
    ("/learning/", "Learning"),
    ("/interactive/", "Interactive"),
    ("/contact/", "Contact"),
]

HEAD = """<!doctype html>
<html lang="en-CA">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>{title}</title>
<meta name="description" content="{desc}">
<link rel="canonical" href="{url}">
<meta property="og:type" content="website">
<meta property="og:site_name" content="Ferralith Group Inc.">
<meta property="og:title" content="{title}">
<meta property="og:description" content="{desc}">
<meta property="og:url" content="{url}">
<meta property="og:image" content="{og}">
<meta property="og:image:width" content="1200">
<meta property="og:image:height" content="630">
<meta property="og:image:alt" content="Ferralith Group logo">
<meta property="og:locale" content="en_CA">
<meta name="twitter:card" content="summary_large_image">
<meta name="twitter:title" content="{title}">
<meta name="twitter:description" content="{desc}">
<meta name="twitter:image" content="{og}">
<meta name="theme-color" content="#15110e">
<link rel="icon" href="/assets/brand/favicon.ico" sizes="16x16 32x32 48x48">
<link rel="icon" href="/assets/brand/favicon.svg" type="image/svg+xml">
<link rel="apple-touch-icon" href="/assets/brand/png/ferralith-app-icon-180.png">
<link rel="manifest" href="/site.webmanifest">
<link rel="preload" href="/assets/fonts/space-grotesk.woff2" as="font" type="font/woff2" crossorigin>
<link rel="preload" href="/assets/fonts/inter.woff2" as="font" type="font/woff2" crossorigin>
<link rel="stylesheet" href="/assets/site.css?v={cssv}">
</head>
<body>
<a class="skip" href="#main">Skip to content</a>
<header class="site-head"><div class="wrap head-row">
<a class="logo" href="/" aria-label="Ferralith Group home"><img src="/assets/brand/ferralith-wordmark-dark.svg" alt="Ferralith" width="{logo_w}" height="40"></a>
<nav aria-label="Main">{nav}</nav>
</div></header>
<main id="main">
"""

FOOT = """</main>
<footer class="site-foot"><div class="wrap foot-grid">
<div><img src="/assets/brand/ferralith-group-dark.svg" alt="Ferralith Group" width="{foot_w}" height="44"></div>
<div><p class="foot-h">Company</p><a href="/about/">About</a><a href="/services/">Services</a><a href="/contact/">Contact</a></div>
<div><p class="foot-h">Divisions</p><a href="/consulting/">Ferralith Consulting</a><a href="/learning/">Ferralith Learning</a><a href="/interactive/">Ferralith Interactive</a></div>
<div><p class="foot-h">Contact</p><a href="mailto:{email}">{email}</a><a href="tel:{tel}">{phone}</a></div>
</div><div class="wrap foot-legal">&copy; Ferralith Group Inc.</div></footer>
</body>
</html>
"""


def svg_width(name, h):
    with open(os.path.join(ROOT, "assets", "brand", name)) as fh:
        s = fh.read()
    vb = s.split('viewBox="', 1)[1].split('"', 1)[0].split()
    return round(float(vb[2]) * h / float(vb[3]))


CAROUSEL_JS = """<script>
document.querySelectorAll('.carousel').forEach(function (c) {
  var t = c.querySelector('.track');
  var slides = Array.prototype.slice.call(t.querySelectorAll('.slide'));
  var n = slides.length, at = 0, startX = null, swiped = false;
  var cap = document.createElement('p');
  cap.className = 'ring-cap';
  cap.setAttribute('aria-live', 'polite');
  c.appendChild(cap);
  c.classList.add('ring');
  function place() {
    slides.forEach(function (s, k) {
      var d = k - at;
      if (d > n / 2) d -= n;
      if (d < -n / 2) d += n;
      var a = Math.abs(d);
      var sc = a === 0 ? 1 : a === 1 ? 0.74 : 0.56;
      s.style.transform = 'translateX(' + (d * 52) + '%) translateZ(' + (-a * 220) + 'px) rotateY(' + (-d * 24) + 'deg) scale(' + sc + ')';
      s.style.opacity = a === 0 ? 1 : a === 1 ? 0.7 : a === 2 ? 0.32 : 0;
      s.style.zIndex = 10 - a;
      s.style.filter = a === 0 ? 'none' : 'brightness(' + (a === 1 ? 0.6 : 0.4) + ')';
      s.style.pointerEvents = a <= 1 ? 'auto' : 'none';
      s.setAttribute('aria-hidden', a === 0 ? 'false' : 'true');
      s.dataset.d = d;
    });
    cap.textContent = slides[at].querySelector('figcaption').textContent;
    t.scrollLeft = 0;
  }
  function go(step) { at = (at + step + n) % n; place(); }
  c.querySelector('.prev').addEventListener('click', function () { go(-1); });
  c.querySelector('.next').addEventListener('click', function () { go(1); });
  slides.forEach(function (s) {
    s.addEventListener('click', function () { if (swiped) { swiped = false; return; } var d = +s.dataset.d; if (d) go(d); });
  });
  t.addEventListener('keydown', function (e) {
    if (e.key === 'ArrowLeft') { e.preventDefault(); go(-1); }
    if (e.key === 'ArrowRight') { e.preventDefault(); go(1); }
  });
  t.addEventListener('pointerdown', function (e) { startX = e.clientX; swiped = false; });
  t.addEventListener('pointerup', function (e) {
    if (startX === null) return;
    var dx = e.clientX - startX;
    startX = null;
    if (Math.abs(dx) > 40) { swiped = true; go(dx < 0 ? 1 : -1); }
  });
  place();
});
</script>
"""


CSS_VERSION = __import__("hashlib").sha256(open(os.path.join(ROOT, "assets", "site.css"), "rb").read()).hexdigest()[:10]


def page(path, title, desc, body):
    url = BASE + path
    nav = "".join('<a href="%s"%s>%s</a>' % (href, ' aria-current="page"' if href == path or (href, path) == ("/consulting/", "/slipcurve/") else "", label)
                  for href, label in NAV)
    html = HEAD.format(title=title, desc=desc, url=url, og=OG_IMAGE, nav=nav, cssv=CSS_VERSION,
                       logo_w=svg_width("ferralith-wordmark-dark.svg", 40)) + body + FOOT.format(
        email=EMAIL, tel=PHONE_TEL, phone=PHONE, foot_w=svg_width("ferralith-group-dark.svg", 44))
    out = os.path.join(ROOT, path.strip("/"), "index.html") if path != "/" else os.path.join(ROOT, "index.html")
    os.makedirs(os.path.dirname(out), exist_ok=True)
    with open(out, "w") as fh:
        fh.write(html)
    return path


def card(title, text, href=None, tag=None, pic=""):
    t = '<p class="tag">%s</p>' % tag if tag else ""
    h = '<h3><a href="%s">%s</a></h3>' % (href, title) if href else "<h3>%s</h3>" % title
    cls = "card div-card" if pic else "card"
    return '<div class="%s">%s%s%s<p>%s</p></div>' % (cls, pic, t, h, text)


def hero(kicker, h1, lead):
    return ('<div class="wrap hero"><p class="kicker">%s</p><h1>%s</h1><p class="lead">%s</p>'
            '<div class="rule"></div></div>\n') % (kicker, h1, lead)


def section(heading, inner, sid=None):
    i = ' id="%s"' % sid if sid else ""
    return '<section%s><div class="wrap"><h2>%s</h2>%s</div></section>\n' % (i, heading, inner)


SERVICES = [
    ("Construction Management", "construction-management",
     "Planning, coordination, and delivery of construction work, from first estimate to final walkthrough.",
     "We plan and coordinate construction work across its full life: estimates and budgets, procurement, "
     "trade coordination, site documentation, change management, and closeout."),
    ("Project Management", "project-management",
     "Scope, schedule, budget, and risk, held together across trades, consultants, and owners.",
     "We set up and run the controls a project needs: a defined scope, a working schedule with a clear "
     "critical path, cost tracking against budget, a risk register, and regular reporting to owners."),
    ("Data Analytics", "data-analytics",
     "Turning operational and spatial data into decisions that can be defended.",
     "We gather, clean, and analyse operational and project data, then present it as reports and "
     "dashboards that show what changed, why it matters, and what to do next."),
    ("GIS", "gis",
     "Mapping, land analysis, and spatial systems for development, infrastructure, and risk.",
     "We build maps and spatial analyses for land development, infrastructure, and risk: site and "
     "parcel analysis, constraint mapping, spatial data management, and print-ready map layouts."),
    ("Software Development", "software-development",
     "Tools for estimating, scheduling, mapping, and the work in between.",
     "We build software for construction and land work. SlipCurve, the workspace behind our consulting and "
     "construction management, is our own, and we also build focused tools for clients where off-the-shelf "
     "software does not fit."),
    ("Game Development", "game-development",
     "Original worlds built with the same rigour as the real ones we map.",
     "Ferralith Interactive develops original games for PC, mobile, and console, along with "
     "educational games that support our learning titles."),
]

BOOKS = [
    ("Trades Numeracy", "Textbook",
     "Workplace mathematics for the trades: whole numbers, fractions, decimals, percent and ratio, "
     "units, formulas, perimeter, area, volume, right triangles, and trigonometry."),
    ("Trades Numeracy", "Exercise Book",
     "Practice for every chapter of the textbook, with fillable pages for working on screen or in print."),
    ("Trades Numeracy", "Answer Key",
     "Worked answers for the Trades Numeracy Exercise Book."),
    ("Nine Skills", "Learner Textbook",
     "A learner textbook covering nine skills for learning, work, and community: reading, writing, numeracy, "
     "digital, problem solving, communication, collaboration, adaptability, and creativity and innovation."),
    ("Nine Skills", "Practitioner Guide",
     "A guide for instructors teaching the nine skills, with lesson plans, observation tools, and answer guidance."),
]


def build():
    pages = []
    os.makedirs(os.path.join(ROOT, "assets", "art"), exist_ok=True)
    with open(os.path.join(ROOT, "assets", "art", "contours.svg"), "w") as fh:
        fh.write(art.contour_field())

    # Home
    svc = "".join(card(n, s, "/services/#" + a) for n, a, s, _ in SERVICES)
    div = "".join([
        card("Ferralith Consulting", "GIS and land-development consulting, construction management, and project delivery, "
             'run on <a href="/slipcurve/">SlipCurve</a>, our software for construction and land work.',
             "/consulting/", "Consulting", art.division_art("consulting")),
        card("Ferralith Learning", "Textbooks, exercise books, and learning tools for trades numeracy and workplace skills.",
             "/learning/", "Learning", art.division_art("learning")),
        card("Ferralith Interactive", "Games for PC, mobile, and console, including Hollow March, a dark-fantasy action RPG, and Hollow March Tactics.",
             "/interactive/", "Interactive", art.division_art("interactive")),
    ])
    body = ('<div class="wrap hero home"><div class="hero-text"><h1>Iron in the ground.<br><em>Work built on it.</em></h1>'
            '<p class="lead">Ferralith Group Inc. works where land, construction, and data meet: managing projects, '
            'mapping territory, building software, and making games from the same ground truth.</p>'
            '<div class="rule"></div><p class="actions"><a class="btn" href="/services/">Our services</a>'
            '<a class="btn ghost" href="/contact/">Contact us</a></p></div>'
            '<div class="hero-visual">' + art.hero_scene() + '</div></div>\n')
    body += section("Services", '<div class="grid">%s</div>' % svc, "services")
    body += section("Divisions", '<div class="divisions">%s</div>' % div, "divisions")
    body += section("Contact", '<p class="big">Have a project in mind? Write to us at '
                    '<a href="mailto:%s">%s</a>.</p>' % (EMAIL, EMAIL), "contact")
    pages.append(page("/", "Ferralith Group Inc. | Construction, GIS, Data, Software, Games",
                      "Ferralith Group Inc. provides construction management, project management, data analytics, "
                      "GIS, software development, and game development.", body))

    # About
    body = hero("About", "One company, built on <em>ground truth.</em>",
                "Ferralith Group Inc. is a Canadian company working across construction, land, data, software, "
                "and games.")
    body += section("What we do", (
        "<div class=\"prose\"><p>Construction and land work run on information: drawings, schedules, budgets, "
        "maps, and site records. Ferralith brings that work together. We manage projects, analyse land and "
        "data, and build the software that holds it.</p>"
        "<p>The same discipline carries into our learning titles and our games. Each one is built carefully and "
        "tested against real use.</p></div>"))
    body += section("Our divisions", '<div class="divisions">%s</div>' % "".join([
        card("Ferralith Consulting", 'Construction, project, GIS, and data consulting, with <a href="/slipcurve/">SlipCurve</a>, '
             "our software for construction and land work.", "/consulting/", "Consulting"),
        card("Ferralith Learning", "Books and learning tools for trades numeracy and workplace skills.", "/learning/", "Learning"),
        card("Ferralith Interactive", "Original and educational games.", "/interactive/", "Interactive"),
    ]))
    body += section("Where we are", '<p class="big">Ferralith Group Inc. is based in British Columbia, Canada, '
                    'and works with clients by email and online.</p>')
    pages.append(page("/about/", "About | Ferralith Group Inc.",
                      "About Ferralith Group Inc., a Canadian company working across construction, land, data, "
                      "software, and games.", body))

    # Services
    body = hero("Services", "Six disciplines. <em>One standard.</em>",
                "From the first estimate to the final map, we cover the work that construction and land "
                "projects depend on.")
    items = "".join('<article class="svc" id="%s"><h3>%s</h3><p class="sum">%s</p><p>%s</p></article>' % (a, n, s, d)
                    for n, a, s, d in SERVICES)
    body += section("What we offer", '<div class="svc-list">%s</div>' % items)
    body += section("Start a project", '<p class="big">Tell us about your project at '
                    '<a href="mailto:%s">%s</a>.</p>' % (EMAIL, EMAIL))
    pages.append(page("/services/", "Services | Ferralith Group Inc.",
                      "Construction management, project management, data analytics, GIS, software development, "
                      "and game development from Ferralith Group Inc.", body))

    # SlipCurve
    mods = [
        ("Drawings", "Open, mark up, and edit PDF and CAD drawings in one editor. Takeoff tools read a drawing "
         "set's schedules and symbol legend, find symbols on the plans, and trace runs along the line work. "
         "Every takeoff line waits for a person to accept it."),
        ("Project", "Plan and schedule work in a task grid and Gantt chart that edit the same plan. Link "
         "predecessors, drag bars to change dates, and see the critical path recalculate. Set calendars, "
         "constraints, deadlines, and baselines, and track progress against them."),
        ("Schedule interchange", "Import Microsoft Project XML and Primavera P6 XML and XER files, and export "
         "Project XML, XER, and MPP. The import screen lists anything a conversion leaves out."),
        ("Estimating", "Build estimates step by step, turn them into proposals, and track bids by close date. "
         "Keep contacts, a price book, supplier prices, and invoices in the same place. Tax lines come from "
         "your own settings."),
        ("GIS", "Create maps, catalogs, and scenes. Add spatial data, style layers, edit features, analyse "
         "imagery, and export map layouts."),
        ("Database", "Design tables, edit records in a datasheet, link records, and run grouped and joined queries."),
        ("Office tools", "Write, Sheets, Layout, and Slides for project documents, pricing, and presentations, "
         "plus Photo, Photo Library, and Video for site media."),
        ("Studio", "An optional assistant that runs on your own hardware. It searches your project's registers "
         "and documents and proposes edits for you to review."),
    ]
    items = "".join('<div class="card"><h3>%s</h3><p>%s</p></div>' % m for m in mods)
    body = hero("Ferralith Consulting", "SlipCurve: construction and land work in <em>one workspace.</em>",
                "SlipCurve brings scheduling, drawings, estimating, and GIS together, so every tool works from "
                "the same project.")
    body += ('<div class="wrap"><p class="actions"><a class="btn" href="%s">Open SlipCurve</a>'
             '<a class="btn ghost" href="/contact/">Ask about SlipCurve</a></p>'
             '<p class="note">SlipCurve runs in your web browser.</p></div>\n') % SLIPCURVE_APP
    body += section("What's inside", '<div class="grid">%s</div>' % items)
    body += section("Questions", '<p class="big">For a walkthrough or to discuss your workflow, write to '
                    '<a href="mailto:%s">%s</a>.</p>' % (EMAIL, EMAIL))
    pages.append(page("/slipcurve/", "SlipCurve | Ferralith Group Inc.",
                      "SlipCurve: scheduling, drawings, CAD markup, estimating, and GIS in one workspace for "
                      "construction and land work.", body))

    # Consulting
    offers = [
        ("GIS and land development", "Site and parcel analysis, constraint mapping, and spatial data for "
         "development and infrastructure decisions."),
        ("Construction management", "Estimating, procurement, trade coordination, documentation, and closeout."),
        ("Project delivery", "Scope, schedule, cost, and risk controls, with clear reporting to owners."),
        ("Data and reporting", "Analysis of project and operational data, delivered as reports and dashboards."),
        ("SlipCurve", 'Our own software for construction and land work: scheduling, drawings, estimating, and GIS in '
         'one workspace. <a href="/slipcurve/">See SlipCurve</a>.'),
    ]
    body = hero("Ferralith Consulting", "Advice grounded in <em>the work itself.</em>",
                "Ferralith Consulting provides GIS and land-development consulting, construction management, "
                "and project delivery.")
    body += section("What we offer", '<div class="grid">%s</div>' % "".join(card(t, d) for t, d in offers))
    body += section("Start a project", '<p class="big">Tell us about your project at '
                    '<a href="mailto:%s">%s</a>.</p>' % (EMAIL, EMAIL))
    pages.append(page("/consulting/", "Ferralith Consulting | Ferralith Group Inc.",
                      "GIS and land-development consulting, construction management, and project delivery from "
                      "Ferralith Consulting.", body))

    # Learning
    rows = "".join('<tr><td data-l="Title"><img class="cover" src="/assets/covers/%s.jpg" width="120" height="192" '
                   'alt="Cover of %s: %s" loading="lazy"><strong>%s</strong><br><span class="muted">%s</span></td>'
                   '<td data-l="About">%s</td><td data-l="Formats">Paperback, ebook</td>'
                   '<td data-l="Status"><span class="status">In preparation</span></td></tr>'
                   % (("%s-%s" % (s, k)).lower().replace(" ", "-"), s, k, s, k, a)
                   for s, k, a in BOOKS)
    apps = "".join([
        card("CNC workshop", "A 3D mill and lathe simulator with machining projects, a program builder, and CAD imports.",
             tag="App"),
        card("Shape Canvas", "Draw, measure, unfold, and export shapes.", tag="App"),
        card("Numeracy Hub", "Trades numeracy practice, calculators, and exams.", tag="App"),
    ])
    sims = "".join(
        '<figure class="sim"><iframe src="%sindex.html?embed=1&amp;playlist=%s" title="%s" loading="lazy" '
        'tabindex="-1"></iframe><figcaption>%s</figcaption></figure>' % (CNC_DEMO, machine, title, cap)
        for machine, title, cap in CNC_SHOWCASE)
    cnc = ('<p class="big">The CNC workshop runs real NC programs on a 3D mill and lathe. These demonstrations play '
           'its machining projects one after another, each from the first cut to the finished part.</p>'
           '<div class="sims">%s</div>' % sims)
    body = hero("Ferralith Learning", "Books and tools for <em>the trades.</em>",
                "Ferralith Learning publishes textbooks, exercise books, and learning tools for trades numeracy "
                "and workplace skills.")
    body += section("Books", (
        '<div class="table-wrap"><table class="cat"><thead><tr><th>Title</th><th>About</th><th>Formats</th>'
        '<th>Status</th></tr></thead><tbody>%s</tbody></table></div>') % rows)
    body += section("CNC workshop", cnc, "cnc")
    shapes = ('<p class="big">Shape Canvas draws a shape with its sizes, works out every other size, and shows each '
              'calculation step by step, down to the keys on the calculator. This demonstration plays through the shapes '
              'one after another.</p><div class="sims sims-one"><figure class="sim sim-wide"><iframe src="%sindex.html" '
              'title="Shape Canvas demonstration" loading="lazy" tabindex="-1"></iframe><figcaption>Flat shapes, solids '
              'and their flat patterns, with the law of sines and cosines wherever a shape holds a triangle.</figcaption>'
              '</figure></div>' % SHAPE_DEMO)
    steps = "".join(card(t, x, tag=str(n + 1)) for n, (t, x) in enumerate([
        ("Place a shape", "Pick a flat shape or a solid. It is drawn to scale with each size labelled on it."),
        ("Change a size", "Type a new value and every size worked out from it updates at once."),
        ("Read the formulas", "Each answer shows its formula, the numbers put in, and the result, one step at a time."),
        ("Turn and unfold", "Turn a solid in 3D to see it from any side, or unfold it to the flat pattern it is cut from."),
        ("Check with triangles", "Where a shape holds a triangle, the law of sines and cosines finds the same sizes "
                                 "another way."),
        ("Press the keys", "The keys for each calculation play on a working calculator: the Ferralith S&#8209;30, "
                           "S&#8209;32, S&#8209;50, N&#8209;99, R&#8209;15 RPN, G&#8209;2 CAS or P&#8209;1 CAS."),
    ]))
    shapes += '<h3 class="steps-h">How it works</h3><div class="grid grid-3">%s</div>' % steps
    body += section("Shape Canvas", shapes, "shape-canvas")
    body += section("Apps", '<div class="grid">%s</div><p class="note">Apps are in development.</p>' % apps)
    body += section("Orders and enquiries", '<p class="big">For release dates, classroom sets, or institutional '
                    'orders, write to <a href="mailto:%s">%s</a>.</p>' % (EMAIL, EMAIL))
    pages.append(page("/learning/", "Ferralith Learning | Ferralith Group Inc.",
                      "Ferralith Learning catalogue: Trades Numeracy textbook, exercise book, and answer key, "
                      "Nine Skills books, and learning apps.", body))

    # Interactive
    def carousel(label, prefix, shots):
        slides = "".join('<figure class="slide"><img src="/assets/interactive/%s.jpg" width="%d" height="%d" '
                         'loading="lazy" alt="%s: %s"><figcaption>%s</figcaption></figure>'
                         % (n, w, h, prefix, c.split(". ")[0].rstrip("."), c) for n, w, h, c in shots)
        return ('<div class="carousel" aria-roledescription="carousel" aria-label="%s">'
                '<div class="track" tabindex="0">%s</div>'
                '<button class="nav prev" type="button" aria-label="Previous picture">&#8249;</button>'
                '<button class="nav next" type="button" aria-label="Next picture">&#8250;</button></div>') % (label, slides)
    march_shots = [
        ("hollow-march-title", 960, 540, "The title screen."),
        ("hollow-march-rest-point", 960, 540, "A rest point at a brazier in Dunmire."),
        ("hollow-march-foes", 960, 540, "Named foes meet you on the floor."),
        ("hollow-march-combat", 960, 540, "Combat on a Dunmire floor."),
        ("hollow-march-weather", 1200, 450, "One fight through rain, snow and falling embers."),
        ("hollow-march-pack", 960, 540, "Your pack and stash before you descend."),
        ("hollow-march-floor", 960, 540, "Each floor is mapped as you explore it."),
    ]
    tactics_shots = [
        ("hmt-heel-of-the-loaf", 960, 540, "The Heel of the Loaf. Get whoever holds the heel to the far door."),
        ("hmt-weight-of-one-old-woman", 960, 540, "The Weight of One Old Woman. The scale tips toward the plate with more people on it."),
        ("hmt-season-with-a-cold-furnace", 800, 450, "A Season With a Cold Furnace. Hold two of the three dampers until the tenth stroke."),
        ("hmt-oldest-passenger-first", 800, 450, "Oldest Passenger First. The basket moves for whoever has more people walking with it."),
        ("hmt-street-that-burns", 800, 450, "The Street That Burns. Get three people out before the street burns down behind them."),
        ("hmt-flaw-in-the-ninth", 800, 450, "The Flaw in the Ninth. Break three of the four moulds while the metal is still soft."),
        ("hmt-rope-under-the-washhouse", 800, 450, "The Rope Under the Washhouse. The low floor floods, and wading costs time and breath."),
        ("hmt-dry-land", 800, 450, "Dry Land. Take four of the six by the hand and bring them out by the west doors."),
        ("hmt-parish-comes-to-supper", 800, 450, "The Parish Comes to Supper. Keep the supper on the table until the eighth stroke."),
        ("hmt-both-crossings", 800, 450, "Both Crossings. The ferry moves for whichever side has more people on it."),
        ("hmt-blue-candles", 800, 450, "Blue Candles. Light seven of the nine candles before the funeral boat passes."),
        ("hmt-characters", 960, 540, "Two of the cast as character models."),
    ]
    body = hero("Ferralith Interactive", "Original worlds, <em>built to be explored.</em>",
                "Ferralith Interactive develops games for PC, mobile, and console.")
    body += section("Hollow March", (
        '<p class="tag">Dark-fantasy action RPG</p>'
        '<div class="showcase"><video autoplay muted loop playsinline preload="metadata" width="1280" height="720" '
        'poster="/assets/interactive/hollow-march-gameplay.jpg" aria-label="Hollow March gameplay">'
        '<source src="/assets/interactive/hollow-march-gameplay.mp4" type="video/mp4"></video></div>'
        '<p class="caption">Gameplay from Hollow March.</p>'
        '<p class="big" style="margin-top:28px">Start a character in the Sill Yard and go down into Dunmire with a '
        'starting kit of three wound tinctures and a tin lantern. Rest at the braziers between fights, and fight '
        'on through rain, snow and falling embers.</p>'
        '<p class="actions"><a class="btn" href="%s">Play in your browser</a></p>'
        '%s')
        % (HOLLOW_MARCH_PLAY, carousel("Hollow March pictures", "Hollow March", march_shots)))
    body += section("Hollow March Tactics", (
        '<p class="tag">Turn-based tactics</p>'
        '<p class="big">A turn-based tactics game set in the same world. Every battle has its own goal, counted in '
        'strokes: hold the dampers until the tenth stroke, walk a basket up to the gate, get three people out of '
        'a burning street. Fighters move and strike on a grid, each with their own Move, Speed and Reach, and the '
        'order of turns runs along the top of the screen.</p>'
        '<p class="actions"><a class="btn" href="%s">Play in your browser</a></p>'
        '%s')
        % (HOLLOW_MARCH + "tactics/", carousel("Hollow March Tactics pictures", "Hollow March Tactics", tactics_shots)))
    body += CAROUSEL_JS
    body += section("Educational games", '<p class="big">Educational games that support Ferralith Learning '
                    'titles are in development.</p>')
    body += section("Contact", '<p class="big">For press and partnership enquiries, write to '
                    '<a href="mailto:%s">%s</a>.</p>' % (EMAIL, EMAIL))
    pages.append(page("/interactive/", "Ferralith Interactive | Ferralith Group Inc.",
                      "Ferralith Interactive develops games for PC, mobile, and console, including Hollow "
                      "March and Hollow March Tactics.", body))

    # Contact
    body = hero("Contact", "Get in touch.",
                "Email or call Ferralith Group Inc.")
    body += section("Email", (
        '<p class="email"><a href="mailto:%s">%s</a></p>'
        '<div class="prose"><p>To help us respond quickly, include:</p><ul>'
        '<li>which service or division your enquiry is about,</li>'
        '<li>where the project or site is,</li>'
        '<li>what you need and when you need it.</li></ul></div>') % (EMAIL, EMAIL))
    body += section("Phone", '<p class="email"><a href="tel:%s">%s</a></p>' % (PHONE_TEL, PHONE))
    pages.append(page("/contact/", "Contact | Ferralith Group Inc.",
                      "Contact Ferralith Group Inc. by email at hello@ferralith.com or by phone at %s." % PHONE, body))

    # 404 (not in sitemap)
    page("/404/", "Page not found | Ferralith Group Inc.", "The page you asked for was not found.",
         hero("Not found", "This page isn't here.", 'Try the <a href="/">home page</a> or '
              '<a href="/contact/">contact us</a>.'))
    src = os.path.join(ROOT, "404", "index.html")
    html = open(src).read().replace(BASE + "/404/", BASE + "/404.html")
    with open(os.path.join(ROOT, "404.html"), "w") as fh:
        fh.write(html)
    os.remove(src)
    os.rmdir(os.path.join(ROOT, "404"))

    # sitemap + robots
    urls = "".join("<url><loc>%s%s</loc></url>" % (BASE, p) for p in pages)
    with open(os.path.join(ROOT, "sitemap.xml"), "w") as fh:
        fh.write('<?xml version="1.0" encoding="UTF-8"?>\n<urlset xmlns="http://www.sitemaps.org/schemas/'
                 'sitemap/0.9">%s</urlset>\n' % urls)
    with open(os.path.join(ROOT, "robots.txt"), "w") as fh:
        fh.write("User-agent: *\nAllow: /\n\nSitemap: %s/sitemap.xml\n" % BASE)


if __name__ == "__main__":
    build()
