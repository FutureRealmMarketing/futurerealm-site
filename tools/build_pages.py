"""Build the service pages from tools/src/pages.

Usage: python3 tools/build_pages.py            writes the pages into the repo
       python3 tools/build_pages.py --check    only reports whether they are up to date

Needs only Python. The footer is taken from the homepage design, so run this after changing it.
"""
import html, json, re, sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent
OUT = ROOT.parent
SITE = 'https://futurerealmdigital.com'
SMS = 'sms:+14173223743?&amp;body=Hi%20FutureRealm%2C%20I%27m%20interested%20in%20a%20website.'
AREA_US = {'@type': 'Country', 'name': 'United States'}

PAGES = {
    'website-design': {
        'title': 'Small Business Website Design | FutureRealm',
        'description': 'Custom website design for local businesses, starting at $2,495. See a free homepage concept before you pay. Most sites launch in 2 to 3 weeks.',
        'service': 'Website design',
        'area': AREA_US,
        'cta': ("Let's build <span class=\"hl\">what's next.</span>", "Tell us about your business and we'll design a free homepage concept.", 'Get a Free Homepage Concept'),
    },
    'local-seo': {
        'title': 'Local SEO Services for Small Businesses | FutureRealm',
        'description': 'Local SEO that helps nearby customers find you on Google, Maps and AI tools like ChatGPT. Clear pricing, plain monthly reports and a free website grade.',
        'service': 'Local SEO',
        'area': AREA_US,
        'cta': ('Ready to get <span class="hl">found?</span>', "Tell us what you do and where you work. We'll reply within 1 business day.", 'Talk to Us'),
    },
    'web-design-springfield-mo': {
        'title': 'Web Design in Springfield, MO | FutureRealm',
        'description': 'Web design from a studio based in Springfield, MO. Custom, phone-friendly websites starting at $2,495, with a free homepage concept before you pay.',
        'service': 'Web design in Springfield, Missouri',
        'area': {'@type': 'City', 'name': 'Springfield', 'containedInPlace': {'@type': 'State', 'name': 'Missouri'}},
        'cta': ('See your new website <span class="hl">first.</span>', "Tell us about your Springfield business and we'll design a free homepage concept.", 'Get a Free Homepage Concept'),
    },
}

NAV = [('Work', '/#work'), ('Services', '/#services'), ('Pricing', '/#packages'), ('About', '/#about'), ('Grade Your Website', '/#grader')]


def footer():
    """The homepage footer, with its links pointing back at the homepage."""
    src = (ROOT / 'src/main.dc.html').read_text()
    f = re.search(r'<footer.*?</footer>', src, re.S).group(0)
    f = f.replace('/_blob/cf3c44d302fc8560ad12e5a54b7209c4', 'assets/logo.png').replace('{{accent}}', '#0A7B8C')
    f = f.replace('href="#', 'href="/#')
    assert '{{' not in f and '/_blob/' not in f, 'the homepage footer uses something this script does not know'
    return f


def page(slug, p):
    body = (ROOT / f'src/pages/{slug}.html').read_text().strip().replace('{{sms}}', SMS)
    assert '{{' not in body, f'{slug}: unfilled placeholder'
    url = f'{SITE}/{slug}'
    title, desc = html.escape(p['title']), html.escape(p['description'])
    schema = {
        '@context': 'https://schema.org', '@type': 'Service', 'name': p['service'], 'serviceType': p['service'],
        'description': p['description'], 'url': url, 'areaServed': p['area'],
        'provider': {'@type': 'ProfessionalService', 'name': 'FutureRealm', 'url': SITE + '/', 'telephone': '+1-417-322-3743',
                     'image': SITE + '/assets/share-card.png',
                     'address': {'@type': 'PostalAddress', 'addressLocality': 'Springfield', 'addressRegion': 'MO', 'addressCountry': 'US'}},
    }
    links = ''.join(f'<a href="{h}">{t}</a>' for t, h in NAV)
    head, lead, button = p['cta']
    # Same Tag Manager, Google Ads tag and hidden Netlify badge as the homepage.
    build = (ROOT / 'build.py').read_text()
    gtag = re.search(r'GTAG = """(.*?)"""', build, re.S).group(1)
    gtm_head = re.search(r'GTM_HEAD = """(.*?)"""', build, re.S).group(1).strip()
    gtm_body = re.search(r'GTM_BODY = """(.*?)"""', build, re.S).group(1).strip()
    badge = re.search(r"HIDE_BADGE = '(.*?)'", build).group(1)
    return f"""<!doctype html>
<html lang="en">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
{gtm_head}
{gtag}
<title>{title}</title>
<meta name="description" content="{desc}">
<link rel="canonical" href="{url}">
<link rel="icon" type="image/png" href="assets/logo.png">
<link rel="apple-touch-icon" href="assets/logo.png">
<meta property="og:type" content="website">
<meta property="og:url" content="{url}">
<meta property="og:title" content="{title}">
<meta property="og:description" content="{desc}">
<meta property="og:site_name" content="FutureRealm">
<meta property="og:image" content="{SITE}/assets/share-card.png">
<meta property="og:image:width" content="1200">
<meta property="og:image:height" content="630">
<meta name="twitter:card" content="summary_large_image">
<script type="application/ld+json">{json.dumps(schema)}</script>
<link rel="preconnect" href="https://fonts.googleapis.com">
<link rel="preconnect" href="https://fonts.gstatic.com" crossorigin>
<link href="https://fonts.googleapis.com/css2?family=Inter+Tight:wght@400;500;600;700;800&amp;display=swap" rel="stylesheet">
<style>
{(ROOT / 'src/pages/page.css').read_text().strip()}
</style>
{badge}
</head>
<body>
{gtm_body}
<div class="top"><div class="wrap"><span>Branding · Website Design · Hosting · SEO &amp; AEO · Digital Strategy</span><span><a href="{SMS}">Text us: (417) 322-3743</a> · <a href="mailto:emily@futurerealmdigital.com">emily@futurerealmdigital.com</a></span></div></div>
<header class="head"><div class="wrap">
<a class="logo" href="/" aria-label="FutureRealm home"><img src="assets/logo.png" alt="">FutureRealm</a>
<nav class="nav" aria-label="Main">{links}<a class="btn" href="/#contact">Get a Free Concept</a></nav>
<details class="menu"><summary aria-label="Menu"><svg width="22" height="22" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2.2" stroke-linecap="round" aria-hidden="true"><path d="M4 7h16M4 12h16M4 17h16"></path></svg></summary><div>{links}<a class="btn" href="/#contact">Get a Free Concept</a></div></details>
</div></header>
<main>
{body}
<section class="dark grain end"><div class="wrap">
<div><h2>{head}</h2><p class="lead">{lead}</p></div>
<div class="btns"><a class="btn" href="/#contact">{button}</a><a class="btn line" href="{SMS}">Text (417) 322-3743</a></div>
</div></section>
</main>
{footer()}
</body>
</html>
"""


def main():
    check = '--check' in sys.argv[1:]
    stale = False
    for slug, p in PAGES.items():
        out, text = OUT / f'{slug}.html', page(slug, p)
        if check:
            same = out.exists() and out.read_text() == text
            stale |= not same
            print(out.name, 'up to date' if same else 'DIFFERS')
        else:
            out.write_text(text)
            print(out.name, len(text), 'bytes')
    sys.exit(1 if stale else 0)


if __name__ == '__main__':
    main()
