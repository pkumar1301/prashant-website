#!/usr/bin/env python3
"""Builds the site's pages from content/site.json.

Run after editing the JSON:
    python3 scripts/build-pages.py

Writes index.html and about/, work/, experience/, portfolio/, mit-sloan/,
teaching/ and contact/ (each an index.html). The pages are plain static HTML,
so Amplify still publishes them as they are, with no build step there.
Standard library only.
"""

import json
from html import escape
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
SITE = json.loads((ROOT / "content" / "site.json").read_text(encoding="utf-8"))["site"]
BASE = "https://www.pkumarpmleader.com"
CV = "/assets/cv/Prashant-Kumar-CV.pdf"


def e(s):
    return escape(str(s), quote=True)


# ---------- shared frame ----------

NAV = [
    ("/work/", "Work"),
    ("/about/", "About"),
    ("/experience/", "Experience"),
    ("/portfolio/", "Portfolio"),
    ("/mit-sloan/", "MIT Sloan"),
    ("/teaching/", "Teaching"),
    ("/articles/", "Writing"),
    ("/contact/", "Contact"),
]

FONTS = (
    '<link rel="preconnect" href="https://fonts.googleapis.com">\n'
    '  <link rel="preconnect" href="https://fonts.gstatic.com" crossorigin>\n'
    '  <link href="https://fonts.googleapis.com/css2?family=IBM+Plex+Sans:wght@400;500&amp;family=Newsreader:ital,opsz,wght@0,6..72,300;0,6..72,400;1,6..72,300&amp;display=swap" rel="stylesheet">'
)

PERSON = {
    "@context": "https://schema.org",
    "@type": "Person",
    "name": "Prashant Kumar",
    "url": BASE + "/",
    "image": BASE + "/assets/prashant-kumar-portrait.jpg",
    "jobTitle": "Founding Product Lead",
    "worksFor": {"@type": "Organization", "name": "Crafting Tomorrow"},
    "alumniOf": [
        {"@type": "CollegeOrUniversity", "name": "MIT Sloan School of Management"},
        {"@type": "CollegeOrUniversity", "name": "IE Business School"},
        {"@type": "CollegeOrUniversity", "name": "Manipal Institute of Technology"},
    ],
    "address": {"@type": "PostalAddress", "addressLocality": "Cambridge", "addressRegion": "MA", "addressCountry": "US"},
    "email": "mailto:" + SITE["contact"]["email"],
    "knowsLanguage": ["English", "Hindi", "Spanish"],
    "sameAs": [SITE["contact"]["linkedin"], SITE["contact"]["github"]],
}


def head(path, title, description, extra=""):
    url = BASE + path
    og = SITE["meta"]["og_description"] if path == "/" else description
    return f"""<!doctype html>
<html lang="en">
<head>
  <meta charset="utf-8">
  <meta name="viewport" content="width=device-width, initial-scale=1, viewport-fit=cover">
  <title>{e(title)}</title>
  <meta name="description" content="{e(description)}">
  <link rel="canonical" href="{url}">
  <meta name="theme-color" content="{'#6f7590' if path == '/' else '#eeeff4'}">

  <meta property="og:type" content="{'profile' if path == '/' else 'website'}">
  <meta property="og:url" content="{url}">
  <meta property="og:title" content="{e(title)}">
  <meta property="og:description" content="{e(og)}">
  <meta property="og:image" content="{BASE}/assets/og-image.jpg">
  <meta property="og:image:width" content="1200">
  <meta property="og:image:height" content="630">
  <meta name="twitter:card" content="summary_large_image">

  <link rel="icon" href="/favicon.svg" type="image/svg+xml">
  <link rel="apple-touch-icon" href="/assets/apple-touch-icon.png">

  {FONTS}
{extra}  <link rel="stylesheet" href="/styles.css">
</head>
<body>
  <a class="skip" href="#main">Skip to content</a>
"""


def nav_links(current):
    out = []
    for href, label in NAV:
        cur = ' aria-current="page"' if href == current else ""
        out.append(f'<li><a href="{href}"{cur}>{label}</a></li>')
    return "\n        ".join(out)


def page_header(current):
    return f"""
  <header class="page-head">
    <div class="page-head-inner">
      <a class="page-mark" href="/" aria-label="Prashant Kumar, home">PK</a>
      <nav aria-label="Pages">
        <ul>
        {nav_links(current)}
        </ul>
      </nav>
    </div>
  </header>
"""


def footer():
    return f"""
  <footer class="footer">
    <p>Prashant Kumar, 2026</p>
    <p><a href="{CV}" download>Download CV</a> · <a href="{e(SITE['contact']['linkedin'])}" target="_blank" rel="noopener">LinkedIn</a> · <a href="{e(SITE['contact']['github'])}" target="_blank" rel="noopener">GitHub</a></p>
  </footer>

  <div class="dock" role="group" aria-label="Contact actions">
    <a class="dock-btn dock-btn--solid" href="/prashant-kumar.vcf" download>Save contact</a>
    <button type="button" class="dock-btn" data-share><span>Share</span></button>
  </div>

  <script src="/main.js" defer></script>
</body>
</html>
"""


def page_intro(kicker, title, lede=""):
    lede_html = f'\n      <p class="page-lede">{e(lede)}</p>' if lede else ""
    return f"""
    <div class="page-intro">
      <p class="page-kicker">{e(kicker)}</p>
      <h1>{e(title)}</h1>{lede_html}
    </div>
"""


def write(rel, html):
    p = ROOT / rel
    p.parent.mkdir(parents=True, exist_ok=True)
    p.write_text(html, encoding="utf-8")
    print("wrote", rel)


def case_card(c, full=True):
    tags = "".join(f"<li>{e(t)}</li>" for t in c["tags"])
    if not full:
        return f"""
        <li class="case-teaser">
          <a href="/work/#{e(c['slug'])}">
            <span class="case-meta">{e(c['company'])}, {e(c['year'])}</span>
            <span class="case-title">{e(c['title'])}</span>
            <span class="case-result">{e(c['result'].split('. ')[0].rstrip('.') + '.')}</span>
            <span class="case-more">Read the case</span>
          </a>
        </li>"""
    return f"""
      <article class="case" id="{e(c['slug'])}" aria-labelledby="{e(c['slug'])}-title">
        <header class="case-head">
          <p class="case-meta">{e(c['company'])}, {e(c['year'])}</p>
          <h2 id="{e(c['slug'])}-title">{e(c['title'])}</h2>
          <ul class="tags">{tags}</ul>
        </header>
        <dl class="case-body">
          <div><dt>The problem</dt><dd>{e(c['problem'])}</dd></div>
          <div><dt>What I did</dt><dd>{e(c['what_i_did'])}</dd></div>
          <div><dt>The result</dt><dd>{e(c['result'])}</dd></div>
        </dl>
      </article>"""


def star(cases):
    """The seven decisions as points on a star. Panels are plain HTML, so the
    page reads fine without JavaScript; main.js turns them into tabs."""
    import math
    n, cx, cy = len(cases), 280, 224

    def pt(i, r):
        a = -math.pi / 2 + i * 2 * math.pi / n
        return cx + math.cos(a) * r, cy + math.sin(a) * r

    shape = " ".join("%.1f,%.1f %.1f,%.1f" % (*pt(i, 165), *pt(i + .5, 67)) for i in range(n))
    weave = " ".join("%.1f,%.1f" % pt(i * 3, 165) for i in range(n))
    points, panels = [], []
    for i, c in enumerate(cases):
        d, slug = c["decision"], c["slug"]
        x, y = pt(i, 165)
        side = "top" if y < cy - 120 else ("left" if x < cx - 60 else ("right" if x > cx + 60 else "bottom"))
        points.append(
            f'<button type="button" class="star-point star-point--{side}" role="tab" id="point-{e(slug)}" '
            f'aria-controls="story-{e(slug)}" aria-selected="{"true" if i == 0 else "false"}" tabindex="{0 if i == 0 else -1}" '
            f'data-x="{x:.1f}" data-y="{y:.1f}" style="--x:{100 * x / 560:.2f}%;--y:{100 * y / 460:.2f}%">'
            f'<span class="star-num">{i + 1}</span><span class="star-label">{e(d["label"])}</span></button>'
        )
        panels.append(f"""
        <article class="decision" id="story-{e(slug)}" role="tabpanel" aria-labelledby="point-{e(slug)}" tabindex="0">
          <p class="decision-meta">{e(c['company'])}, {e(c['year'])}</p>
          <h3>{e(d['title'])}</h3>
          <dl>
            <dt>The choice I faced</dt><dd>{e(d['choice'])}</dd>
            <dt>What I decided</dt><dd>{e(d['decided'])}</dd>
            <dt>What happened</dt><dd>{e(d['happened'])}</dd>
          </dl>
          <a href="#{e(slug)}">Read the full case</a>
        </article>""")
    x0, y0 = pt(0, 165)
    return f"""
    <section class="star" aria-label="Seven decisions">
      <div class="star-stage">
        <div class="star-wrap">
          <svg viewBox="0 0 560 460" aria-hidden="true">
            <circle cx="280" cy="224" r="208" fill="none" stroke="#b3b6ce" stroke-opacity=".25" stroke-dasharray="2 8"/>
            <circle cx="280" cy="224" r="195" fill="none" stroke="#b3b6ce" stroke-opacity=".2"/>
            <circle cx="280" cy="224" r="102" fill="none" stroke="#b3b6ce" stroke-opacity=".16"/>
            <polygon points="{shape}" fill="#b3b6ce" fill-opacity=".1" stroke="#c9cde2" stroke-width="1.5"/>
            <polygon points="{weave}" fill="none" stroke="#c9cde2" stroke-width=".9" opacity=".5"/>
            <line class="star-ray" x1="280" y1="224" x2="{x0:.1f}" y2="{y0:.1f}" stroke="#ffffff" opacity=".7"/>
            <circle cx="280" cy="224" r="5" fill="#ffffff"/>
            <circle cx="280" cy="224" r="14" fill="none" stroke="#ffffff" opacity=".6"/>
          </svg>
          <div class="star-points" role="tablist" aria-label="Seven decisions">
            {"".join(points)}
          </div>
        </div>
      </div>
      <div class="star-details">{"".join(panels)}
      </div>
    </section>"""


def build_card(b, heading="h2"):
    links = "".join(
        f'<a href="{e(l["url"])}" target="_blank" rel="noopener">{e(l["label"])}</a>' for l in b.get("links", [])
    )
    first = b["links"][0]["url"] if b.get("links") else None
    media = ""
    if b.get("image"):
        img = f'<img src="{e(b["image"])}" alt="" width="960" height="720" loading="lazy">'
        media = (
            f'<a class="build-media" href="{e(first)}" target="_blank" rel="noopener" tabindex="-1" aria-hidden="true">{img}</a>'
            if first else f'<div class="build-media">{img}</div>'
        )
    name = f'<a href="{e(first)}" target="_blank" rel="noopener">{e(b["name"])}</a>' if first else e(b["name"])
    parts = [f'<p class="build-meta">{e(b["status"])}</p>', f'<{heading} class="build-title">{name}</{heading}>',
             f'<p class="build-desc">{e(b["description"])}</p>']
    if b.get("decision"):
        parts.append(f'<p class="build-desc">{e(b["decision"])}</p>')
    if b.get("credit"):
        parts.append(f'<p class="build-desc">{e(b["credit"])}</p>')
    if b.get("specs"):
        parts.append('<ul class="build-specs">' + "".join(f"<li>{e(s)}</li>" for s in b["specs"]) + "</ul>")
    if b.get("note"):
        parts.append(f'<p class="build-note">{e(b["note"])}</p>')
    if links:
        parts.append(f'<p class="build-links">{links}</p>')
    cls = "build" if b.get("image") else "build build--text"
    return f'\n        <li class="{cls}">\n          {media}\n          ' + "\n          ".join(parts) + "\n        </li>"


# ---------- home ----------

def home():
    h, m = SITE["home"], SITE["meta"]
    stats = "\n".join(
        f'        <div>\n          <dt>{e(s["value"])}</dt>\n          <dd>{e(s["label"])}</dd>\n        </div>' for s in h["stats"]
    )
    ctas = h["ctas"]
    cta_html = (
        f'<a class="btn btn--solid" href="{e(ctas[0]["target"])}">{e(ctas[0]["label"])}</a>\n'
        f'        <a class="btn" href="{e(ctas[1]["target"])}" download>{e(ctas[1]["label"])}</a>\n'
        f'        <a class="btn" href="{e(ctas[2]["target"])}">{e(ctas[2]["label"])}</a>'
    )
    now = "\n".join(f"          <li>{e(x)}</li>" for x in h["now"])
    featured = [c for c in SITE["case_studies"] if c["slug"] in ("amazon-business-checkout", "agentic-platform", "oesia-knowledge-manager")]
    teasers = "".join(case_card(c, full=False) for c in featured)
    builds = "".join(
        f"""
        <li class="build-teaser">
          <a href="/portfolio/">
            <img src="{e(b['image'])}" alt="" width="960" height="720" loading="lazy">
            <span class="build-meta">{e(b['status'])}</span>
            <span class="build-teaser-title">{e(b['name'])}</span>
          </a>
        </li>""" for b in SITE["portfolio"] if b.get("image")
    )
    c = SITE["contact"]
    extra = (
        '  <link rel="preload" as="image" href="/assets/prashant-kumar-portrait.webp" type="image/webp">\n'
        f'  <script type="application/ld+json">\n{json.dumps(PERSON, ensure_ascii=False, indent=2)}\n  </script>\n'
    )
    html = head("/", m["site_title"], m["meta_description"], extra)
    html += f"""
  <header class="cover">
    <picture class="cover-photo">
      <source type="image/webp" srcset="/assets/prashant-kumar-portrait-720.webp 720w, /assets/prashant-kumar-portrait.webp 1200w" sizes="(max-width: 760px) 100vw, 60vw">
      <img src="/assets/prashant-kumar-portrait.jpg" alt="Portrait of Prashant Kumar" width="1200" height="1500" fetchpriority="high">
    </picture>

    <nav class="cover-nav" aria-label="Pages">
      <a class="cover-mark" href="/" aria-label="Prashant Kumar, home">PK</a>
      <ul>
        {nav_links("/")}
      </ul>
    </nav>

    <div class="cover-text">
      <h1 class="cover-name"><span>Prashant</span> <span>Kumar</span></h1>
      <p class="cover-role">AI product leader</p>
      <p class="cover-creds">MIT Sloan Fellow, class of 2027. Previously at Amazon and Grupo Oesia. Based in Cambridge, Massachusetts.</p>
    </div>
  </header>

  <main id="main">
    <section class="intro" id="record" aria-labelledby="intro-title">
      <h2 class="intro-title" id="intro-title">{e(h['headline'])}</h2>
      <div class="intro-body">
        <p>{e(h['subheadline'])}</p>
        <p>{e(h['positioning'])}</p>
        <p class="cta-row">
        {cta_html}
        </p>
      </div>
      <dl class="figures figures--5">
{stats}
      </dl>
    </section>

    <section class="now" aria-labelledby="now-title">
      <div class="now-inner">
        <h2 id="now-title">Now</h2>
        <ul class="now-list">
{now}
        </ul>
        <p class="now-lede">{e(h['availability'])}</p>
      </div>
    </section>

    <section class="home-block" aria-labelledby="work-title">
      <div class="block-head">
        <h2 id="work-title">Selected work</h2>
        <p><a href="/work/">All seven case studies</a></p>
      </div>
      <ul class="case-teasers">{teasers}
      </ul>
    </section>

    <section class="home-block" aria-labelledby="builds-title">
      <div class="block-head">
        <h2 id="builds-title">Portfolio</h2>
        <p><a href="/portfolio/">Things I build outside work</a></p>
      </div>
      <ul class="build-teasers">{builds}
      </ul>
    </section>

    <section class="contact" id="contact" aria-labelledby="contact-title">
      <p class="contact-kicker">{e(c['intro'])}</p>
      <h2 id="contact-title">If you're building something serious with AI, I'd like to hear about it.</h2>
      <ul class="contact-links">
        <li><a href="mailto:{e(c['email'])}"><span>Email</span><span>{e(c['email'])}</span></a></li>
        <li><a href="{e(c['linkedin'])}" target="_blank" rel="noopener"><span>LinkedIn</span><span>in/pkumarpmleader</span></a></li>
        <li><a href="{CV}" download><span>CV</span><span>Download the PDF</span></a></li>
        <li><a href="/prashant-kumar.vcf" download><span>Contact card</span><span>Save to your phone</span></a></li>
      </ul>
      <p class="contact-note">Based in {e(c['location'])}. {e(h['availability'])}</p>
    </section>
  </main>
"""
    html += footer()
    write("index.html", html)


# ---------- inner pages ----------

def inner(path, title, description, body):
    html = head(path, f"{title} | Prashant Kumar", description)
    html += page_header(path)
    html += f'\n  <main id="main" class="page">{body}\n  </main>\n'
    html += footer()
    write(path.strip("/") + "/index.html", html)


def about():
    a, sk = SITE["about"], SITE["skills"]
    bio = "\n".join(f"        <p>{e(p)}</p>" for p in a["long_bio"])
    lst = lambda xs: "".join(f"<li>{e(x)}</li>" for x in xs)
    body = page_intro("About", "Product leader, engineer by training, teacher by habit.")
    body += f"""
    <div class="about">
      <figure class="about-photo">
        <img src="/assets/prashant-kumar-about.webp" alt="Prashant Kumar in a navy jacket, hands clasped" width="1086" height="724">
      </figure>
      <div class="prose">
{bio}
      </div>
    </div>

    <section class="bios" aria-labelledby="bios-title">
      <h2 id="bios-title">Bios for programs and introductions</h2>
      <div class="bio-box">
        <p class="bio-label">Short bio, third person</p>
        <p>{e(a['short_bio'])}</p>
      </div>
      <div class="bio-box">
        <p class="bio-label">One line</p>
        <p>{e(a['one_line_bio'])}</p>
      </div>
    </section>

    <section class="skills" aria-labelledby="skills-title">
      <h2 id="skills-title" class="visually-hidden">Skills and languages</h2>
      <div><h3>Expertise</h3><ul class="chips">{lst(sk['expertise'])}</ul></div>
      <div><h3>Toolkit</h3><ul class="chips">{lst(sk['toolkit'])}</ul></div>
      <div><h3>Languages</h3><ul class="plain">{lst(sk['languages'])}</ul></div>
    </section>"""
    inner("/about/", "About", SITE["about"]["one_line_bio"] + " The longer story, bios and skills.", body)


def work():
    body = page_intro("Selected work", "Seven decisions and what followed.",
                      "Choose a point on the star to read the decision. Every case is set out in full below it.")
    body += star(SITE["case_studies"])
    body += '\n    <h2 class="sub-head">The seven cases in full</h2>'
    body += '\n    <div class="cases">' + "".join(case_card(c) for c in SITE["case_studies"]) + "\n    </div>"
    inner("/work/", "Selected work", "Seven decisions from Amazon, HICX, Grupo Oesia and Crafting Tomorrow: the choice, what Prashant Kumar decided and what happened.", body)


def experience():
    items = []
    for r in SITE["experience"]:
        hl = "".join(f"<li>{e(x)}</li>" for x in r["highlights"])
        hl_html = f'\n            <ul class="role-points">{hl}</ul>' if hl else ""
        items.append(f"""
        <li>
          <div class="role-when"><p>{e(r['dates'])}</p><p>{e(r['location'])}</p></div>
          <div>
            <h2>{e(r['title'])}, <span>{e(r['company'])}</span></h2>
            <p>{e(r['summary'])}</p>{hl_html}
          </div>
        </li>""")
    body = page_intro("Experience", "17+ years across product, data and AI.",
                      "Four countries, from a business intelligence team in Delhi to running a product P&L in Madrid.")
    stops = "".join(
        f'<li class="{"is-branch" if j.get("branch") else ""}"><span class="journey-place">{e(j["place"])}</span><span class="journey-detail">{e(j["detail"])}</span></li>'
        for j in SITE["journey"]
    )
    route = "; ".join(f'{j["place"]}, {j["detail"].replace(" · ", ", ")}' for j in SITE["journey"])
    body += f"""
    <figure class="journey">
      <img src="/assets/career-journey.webp" alt="An illustrated map of the route: {e(route)}." width="1536" height="1024">
    </figure>
    <ol class="journey-list" aria-label="Career route">{stops}</ol>"""
    body += f'\n    <ol class="roles roles--full">{"".join(items)}\n    </ol>\n    <p class="page-more"><a href="{CV}" download>Download the CV as a PDF</a></p>'
    inner("/experience/", "Experience", "Prashant Kumar's career: Crafting Tomorrow, Grupo Oesia, HICX, Amazon, Movinga and Tata Consultancy Services.", body)


def portfolio():
    shown = [b for b in SITE["portfolio"] if b.get("image")]
    text = [b for b in SITE["portfolio"] if not b.get("image")]
    body = page_intro("Portfolio", "Things I build outside work.",
                      "I build small projects to try ideas for myself. The games and the almanac run in your browser; the code for each is on GitHub.")
    body += '\n    <ul class="builds">' + "".join(build_card(b) for b in shown) + "\n    </ul>"
    if text:
        body += '\n    <h2 class="sub-head">Teaching tools and prototypes</h2>'
        body += '\n    <ul class="builds builds--text">' + "".join(build_card(b, "h3") for b in text) + "\n    </ul>"
    inner("/portfolio/", "Portfolio", "Personal builds by Prashant Kumar: a fantasy basketball auction model, the World Cup Almanac and two browser games.", body)


def mit():
    m = SITE["mit_sloan"]
    proj = "".join(f"<li>{e(x)}</li>" for x in m["projects"])
    roles = "".join(f"<li>{e(x)}</li>" for x in m["roles"])
    edu = "".join(
        f'<li><p class="edu-when">{e(x["dates"])}</p><div><h3>{e(x["school"])}</h3><p>{e(x["degree"])}</p></div></li>'
        for x in SITE["education"]
    )
    body = page_intro("MIT Sloan and education", "MIT Sloan Fellows MBA, class of 2027.", m["degree"])
    body += f"""
    <div class="columns">
      <section aria-labelledby="proj-title">
        <h2 id="proj-title">Projects and courses</h2>
        <ul class="plain-list">{proj}</ul>
      </section>
      <section aria-labelledby="roles-title">
        <h2 id="roles-title">On campus</h2>
        <ul class="plain-list">{roles}</ul>
      </section>
    </div>

    <section class="edu" aria-labelledby="edu-title">
      <h2 id="edu-title">Education</h2>
      <ol class="edu-list">{edu}</ol>
    </section>"""
    inner("/mit-sloan/", "MIT Sloan and education", "Prashant Kumar at MIT Sloan: the Sloan Fellows MBA, the DIRECTV Product Management Lab project and campus roles.", body)


def teaching():
    t = SITE["teaching_speaking"]
    teach = "".join(f"<li>{e(x)}</li>" for x in t["teaching"])
    cards, others = [], []
    for s in t["speaking"]:
        if s.get("image") and s.get("video"):
            cards.append(f"""
        <li class="item item--video">
          <div class="video" data-video="{e(s['video'])}" data-title="{e(s['title'])}, Prashant Kumar">
            <img src="{e(s['image'])}" alt="" width="960" height="540" loading="lazy">
            <button type="button" class="video-play" aria-label="Play the TEDx talk, 14 minutes">
              <svg viewBox="0 0 24 24" aria-hidden="true"><path d="M8 5.5v13l11-6.5z"/></svg>
            </button>
          </div>
          <span class="item-meta">{e(s['meta'])}</span>
          <span class="item-title">{e(s['title'])}</span>
          <a class="item-source" href="{e(s['url'])}" target="_blank" rel="noopener">{e(s['label'])}</a>
        </li>""")
        elif s.get("image"):
            cards.append(f"""
        <li class="item">
          <a class="item-link" href="{e(s['url'])}" target="_blank" rel="noopener" hreflang="es">
            <img src="{e(s['image'])}" alt="Prashant speaking on stage at the VI Observatorio 5G" width="960" height="540" loading="lazy">
            <span class="item-meta">{e(s['meta'])}</span>
            <span class="item-title">{e(s['title'])}</span>
            <span class="item-source">{e(s['label'])}</span>
          </a>
        </li>""")
        else:
            others.append(f"<li>{e(s['text'])}</li>")
    body = page_intro("Teaching and speaking", "Teaching product management since 2018.",
                      "If you can't explain product strategy clearly, you don't understand it well enough yet.")
    body += f"""
    <section aria-labelledby="teach-title" class="block">
      <h2 id="teach-title">Teaching</h2>
      <ul class="plain-list">{teach}</ul>
    </section>

    <section aria-labelledby="speak-title" class="block">
      <h2 id="speak-title">Speaking</h2>
      <ul class="talks">{"".join(cards)}
      </ul>
      <ul class="plain-list">{"".join(others)}</ul>
      <p class="page-more"><a href="/articles/">Articles I've written</a></p>
    </section>"""
    inner("/teaching/", "Teaching and speaking", "Prashant Kumar teaches product management at IE Business School and AI and product management at EU Business School, and has spoken at TEDxIEMadrid.", body)


def contact():
    c, h = SITE["contact"], SITE["home"]
    body = page_intro("Contact", "If you're building something serious with AI, I'd like to hear about it.", c["intro"])
    body += f"""
    <ul class="contact-links contact-links--page">
      <li><a href="mailto:{e(c['email'])}"><span>Email</span><span>{e(c['email'])}</span></a></li>
      <li><a href="{e(c['linkedin'])}" target="_blank" rel="noopener"><span>LinkedIn</span><span>in/pkumarpmleader</span></a></li>
      <li><a href="{e(c['github'])}" target="_blank" rel="noopener"><span>GitHub</span><span>github.com/pkumar1301</span></a></li>
      <li><a href="{CV}" download><span>CV</span><span>Download the PDF</span></a></li>
      <li><a href="/prashant-kumar.vcf" download><span>Contact card</span><span>Save to your phone</span></a></li>
    </ul>
    <p class="contact-note">Based in {e(c['location'])}. {e(h['availability'])}</p>"""
    inner("/contact/", "Contact", "How to reach Prashant Kumar: email, LinkedIn, GitHub and a downloadable CV.", body)


if __name__ == "__main__":
    home(); about(); work(); experience(); portfolio(); mit(); teaching(); contact()
