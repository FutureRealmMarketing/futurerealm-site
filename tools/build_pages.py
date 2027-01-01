"""Build the service pages from tools/src/pages.

Usage: python3 tools/build_pages.py            writes the pages into the repo
       python3 tools/build_pages.py --check    only reports whether they are up to date

Needs only Python. The footer is taken from the homepage design, so run this after changing it.
"""
import html, json, re, sys
from urllib.parse import quote
from pathlib import Path

ROOT = Path(__file__).resolve().parent
OUT = ROOT.parent
SITE = 'https://futurerealmdigital.com'
SMS = 'sms:+14173223743?&amp;body=Hi%20FutureRealm%2C%20I%27m%20interested%20in%20a%20website.'
AREA_US = {'@type': 'Country', 'name': 'United States'}

PAGES = {
    'work': {
        'title': 'Our Work: Client Websites and Results | FutureRealm',
        'description': 'See websites FutureRealm has built, what they do, and the results: 55+ first-season bookings and 80,000+ more visitors from search.',
    },
    'services': {
        'title': 'Services: Websites, Google, Branding, Calls | FutureRealm',
        'description': 'Website design, getting found on Google and ChatGPT, logos, calls and texts answered for you, hosting, and reviews. See what you get and what it costs.',
        'cta': ('Not sure what you <span class="hl">need?</span>', "Tell us about your business. We'll help you pick.", 'Talk to Us'),
    },
    'about': {
        'title': 'About Emily Hashagen, Founder | FutureRealm',
        'description': 'Meet Emily Hashagen, founder of FutureRealm. A marketing and customer experience leader with over 15 years of experience helping businesses grow across the country.',
        'cta': ("Let's build <span class=\"hl\">what's next.</span>", "Tell us about your business and we'll design your new homepage, free.", 'See Your New Homepage for Free'),
    },
    'website-design': {
        'title': 'Small Business Website Design | FutureRealm',
        'description': 'Custom website design for local businesses, starting at $2,495. See your new homepage for free, before you pay. Most sites launch in 2 weeks or less.',
        'service': 'Website design',
        'area': AREA_US,
        'cta': ("Let's build <span class=\"hl\">what's next.</span>", "Tell us about your business and we'll design your new homepage, free.", 'See Your New Homepage for Free'),
    },
    'local-seo': {
        'title': 'Local SEO Services for Small Businesses | FutureRealm',
        'description': 'Local SEO that helps nearby customers find you on Google, Maps and AI tools like ChatGPT. Clear pricing, plain monthly reports and a free website grade.',
        'service': 'Local SEO',
        'area': AREA_US,
        'cta': ('Ready to get <span class="hl">found?</span>', "Tell us what you do and where you work. We'll reply within 1 business day.", 'Talk to Us'),
    },
    'customer-service-automation': {
        'title': 'Missed-Call & Appointment Automation | FutureRealm',
        'description': "Missed-call automation, appointment scheduling, follow-ups, and AI-powered customer service for small businesses. No new website needed.",
        'service': 'Customer service automation',
        'area': AREA_US,
        'cta': ('Catch the contacts <span class="hl">you miss.</span>', "Tell us how customers reach you now. We'll show you what we can take off your plate.", 'Book a Free 20-Minute Call', '/#book'),
        'sms': "Hi FutureRealm, I'd like help answering my calls, texts, and emails.",
        'bar': ('Book a Free Call', '/#book'),
    },
    'web-design-springfield-mo': {
        'title': 'Web Design in Springfield, MO | FutureRealm',
        'description': 'Web design from a studio based in Springfield, MO. Custom, phone-friendly websites starting at $2,495, and you see your new homepage free before you pay.',
        'service': 'Web design in Springfield, Missouri',
        'area': {'@type': 'City', 'name': 'Springfield', 'containedInPlace': {'@type': 'State', 'name': 'Missouri'}},
        'cta': ('See your new website <span class="hl">first.</span>', "Tell us about your Springfield business and we'll design your new homepage, free.", 'See Your New Homepage for Free'),
    },
}

# Where each page sits, for the breadcrumb under the menu
CRUMBS = {
    'work': [('Our Work', '/work')],
    'services': [('Services', '/services')],
    'about': [('About', '/about')],
    'website-design': [('Services', '/services'), ('Website Design', '/website-design')],
    'local-seo': [('Services', '/services'), ('Get Found on Google', '/local-seo')],
    'customer-service-automation': [('Services', '/services'), ('Calls, Texts &amp; Emails', '/customer-service-automation')],
    'web-design-springfield-mo': [('Services', '/services'), ('Springfield, MO', '/web-design-springfield-mo')],
}

# The phone menu's list under Services: a section of /services, or the service's own page
SERVICES = [('#website', 'Website Design'), ('/customer-service-automation', 'Calls, Texts &amp; Emails Answered for You'), ('#google', 'Get Found on Google &amp; ChatGPT'), ('#branding', 'Logo &amp; Branding'), ('#hosting', 'We Keep Your Site Running'), ('#growth', 'Reviews, Social Media &amp; Email Growth Plan')]
NAV = [('Our Work', '/work'), ('Services', '/services'), ('Pricing', '/#packages'), ('About', '/about'), ('Grade Your Website', '/#grader')]

BAR = f'<div class="stickBar"><a href="{SMS}"><svg width="18" height="18" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2.2" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><path d="M21 12a8 8 0 0 1-11.6 7.1L4 20.5l1.4-5.1A8 8 0 1 1 21 12z"/></svg>Text Us</a><a href="/#contact">See Your New Homepage for Free</a></div>'


def crumbs(slug):
    trail = [('Home', '/')] + CRUMBS[slug]
    items = ''.join(f'<li><a href="{h}">{t}</a></li>' for t, h in trail[:-1]) + f'<li aria-current="page">{trail[-1][0]}</li>'
    data = {'@context': 'https://schema.org', '@type': 'BreadcrumbList', 'itemListElement': [
        {'@type': 'ListItem', 'position': i + 1, 'name': html.unescape(t), 'item': SITE + h} for i, (t, h) in enumerate(trail)]}
    return f'<nav class="crumbs" aria-label="Breadcrumb"><ol class="wrap">{items}</ol></nav>', json.dumps(data)


def footer():
    """The homepage footer, with its links pointing back at the homepage."""
    src = (ROOT / 'src/main.dc.html').read_text()
    f = re.findall(r'<footer class="grain".*?</footer>', src, re.S)[-1]  # not the quote's footer
    f = f.replace('/_blob/cf3c44d302fc8560ad12e5a54b7209c4', 'assets/logo.png').replace('{{accent}}', '#0A7B8C')
    f = f.replace('href="#', 'href="/#')
    assert '{{' not in f and '/_blob/' not in f, 'the homepage footer uses something this script does not know'
    return f


def scene(name):
    """One of the homepage's service pictures, so both pages always show the same one."""
    src = (ROOT / 'src/main.dc.html').read_text()
    start = src.index(f'<div class="sv {name}">')
    depth = 0
    for m in re.finditer(r'<div\b|</div>', src[start:]):
        depth += 1 if m.group(0) != '</div>' else -1
        if depth == 0:
            return src[start:start + m.end()].replace(' loading="lazy"', '').replace('<img ', '<img loading="lazy" ')


def page(slug, p):
    body = (ROOT / f'src/pages/{slug}.html').read_text().strip().replace('{{sms}}', SMS)
    scenes = '{{scene:' in body
    body = re.sub(r'\{\{scene:(\w+)\}\}', lambda m: scene(m.group(1)), body)
    assert '{{' not in body, f'{slug}: unfilled placeholder'
    url = f'{SITE}/{slug}'
    title, desc = html.escape(p['title']), html.escape(p['description'])
    schema = {'@context': 'https://schema.org', '@type': 'CollectionPage', 'name': p['title'], 'description': p['description'], 'url': url} if 'service' not in p else {
        '@context': 'https://schema.org', '@type': 'Service', 'name': p['service'], 'serviceType': p['service'],
        'description': p['description'], 'url': url, 'areaServed': p['area'],
        'provider': {'@type': 'ProfessionalService', '@id': SITE + '/#business', 'name': 'FutureRealm', 'url': SITE + '/', 'telephone': '+1-417-322-3743',
                     'image': SITE + '/assets/share-card.png',
                     'address': {'@type': 'PostalAddress', 'addressLocality': 'Springfield', 'addressRegion': 'MO', 'addressCountry': 'US'}},
    }
    if slug == 'about':  # who Emily is, in the words on the page; '/#business' is described on the homepage
        schema |= {'@type': 'AboutPage', 'mainEntity': {
            '@type': 'Person', '@id': url + '#emily', 'name': 'Emily Hashagen', 'jobTitle': 'Founder', 'url': url,
            'description': 'Marketing and customer experience leader with over 15 years of experience.',
            'worksFor': {'@type': 'ProfessionalService', '@id': SITE + '/#business', 'name': 'FutureRealm', 'url': SITE + '/'},
            'alumniOf': {'@type': 'CollegeOrUniversity', 'name': 'University of South Florida'},
            'sameAs': ['https://www.linkedin.com/in/emilyhashagen/']}}
    links = ''.join(f'<a href="{h}">{t}</a>' for t, h in NAV)
    subs = ''.join(f'<a href="{h if h[0] == "/" else "/services" + h}">{t}</a>' for h, t in SERVICES)
    menu = ''.join(f'<a href="{h}">{t}</a>' if t != 'Services' else f'<span class="ms"><a href="{h}">{t}</a><details><summary aria-label="Services list"><svg width="18" height="18" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2.4" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><path d="M5 9l7 7 7-7"></path></svg></summary>{subs}</details></span>' for t, h in NAV)
    extra = ROOT / f'src/pages/{slug}.css'
    css = (ROOT / 'src/pages/page.css').read_text().strip() + '\n' + ((ROOT / 'src/main.css').read_text() if scenes else '') + (extra.read_text() if extra.exists() else '') + (ROOT / 'src/pages/bar.css').read_text().strip()
    end = ''
    trail, trail_data = crumbs(slug)
    if 'cta' in p:
        head, lead, button, *link = p['cta']
        end = f'''
<section class="dark grain end"><div class="wrap">
<div><h2>{head}</h2><p class="lead">{lead}</p></div>
<div class="btns"><a class="btn" href="{link[0] if link else '/#contact'}">{button}</a><a class="btn line" href="{SMS}">Text (417) 322-3743</a></div>
</div></section>'''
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
<script type="application/ld+json">{trail_data}</script>
<link rel="preconnect" href="https://fonts.googleapis.com">
<link rel="preconnect" href="https://fonts.gstatic.com" crossorigin>
<link href="https://fonts.googleapis.com/css2?family=Inter+Tight:wght@400;500;600;700;800&amp;display=swap" rel="stylesheet">
<style>
{css}
</style>
{badge}
</head>
<body>
{gtm_body}
<div class="top"><div class="wrap"><span>Websites · Logos · Google · Calls and texts · Hosting</span><span><a href="{SMS}">Text us: (417) 322-3743</a> · <a href="mailto:emily@futurerealmdigital.com">emily@futurerealmdigital.com</a></span></div></div>
<header class="head"><div class="wrap">
<a class="logo" href="/" aria-label="FutureRealm home"><img src="assets/logo.png" alt="">FutureRealm</a>
<nav class="nav" aria-label="Main">{links}<a class="btn" href="/#contact">See Your New Homepage for Free</a></nav>
<details class="menu"><summary aria-label="Menu"><svg width="22" height="22" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2.2" stroke-linecap="round" aria-hidden="true"><path d="M4 7h16M4 12h16M4 17h16"></path></svg></summary><div>{menu}<a class="btn" href="/#contact">See Your New Homepage for Free</a></div></details>
</div></header>
{trail}
<main>
{body}{end}
</main>
{footer()}
{BAR}
<script>document.querySelector('.menu').addEventListener('click',e=>{{if(e.target.closest('a'))e.currentTarget.open=false}})</script>
</body>
</html>
"""


def finish(text, p):
    """A page can have its own ready-written text message and its own button in the phone bar."""
    if 'sms' in p:
        text = text.replace(SMS, 'sms:+14173223743?&amp;body=' + quote(p['sms'], safe="'").replace("'", '%27'))
    if 'bar' in p:
        label, link = p['bar']
        old = 'Text Us</a><a href="/#contact">See Your New Homepage for Free</a></div>'
        assert old in text, 'the phone bar changed'
        text = text.replace(old, f'Text Us</a><a href="{link}">{label}</a></div>')
    return text


def main():
    check = '--check' in sys.argv[1:]
    stale = False
    for slug, p in PAGES.items():
        out, text = OUT / f'{slug}.html', finish(page(slug, p), p)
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
