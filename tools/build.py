"""Build index.html and tree-service-concept.html from the design files in tools/src.

Usage: python3 tools/build.py            writes the two pages into the repo
       python3 tools/build.py --check    only reports whether they are up to date

See tools/README.md. Every other file in the repo is edited by hand.
"""
import html, json, os, re, shutil, sys, tempfile
from pathlib import Path
from playwright.sync_api import sync_playwright

ROOT = Path(__file__).resolve().parent
OUT = ROOT.parent
RUNTIME = (ROOT / 'dc-lite.js').read_text()
CHROME = os.environ.get('CHROME') or shutil.which('google-chrome') or shutil.which('chromium')

BLOBS = {
    'b62096c2b39e163c68c31d61acfad1d0': 'assets/ideas/tree-phone.webp',
    '92c68c79a46d8f1ee381022bd2636129': 'assets/seasonal-phone.webp',
    'cf3c44d302fc8560ad12e5a54b7209c4': 'assets/logo.png',
    'c02d4d265d463bf4f9519f17e17b1c4f': 'assets/grain.webp',
    'cdb5687d8c6b5e12c156150498b4bb74': 'assets/emily-headshot.webp',
    '5c50b7f6a0bf07e13e593dce660fa71a': 'assets/highview.webp',
    '5711c0f856cec73a8f0e3500c6d878e6': 'assets/seasonal-collective-packages.webp',
    '33a6516efdd94c149467e6be4757d61a': 'assets/cco.webp',
    '00184395f8a402d45ebce4f64bcd39b0': 'assets/ideas/tree.webp',
    '7b6079755cb7744a3aadf1d6e577a6f6': 'assets/emily-portrait.webp',
}

COMMON_CSS = """
html{scroll-behavior:smooth}
[id]{scroll-margin-top:84px}
dc-if{display:contents}
@media (prefers-reduced-motion: reduce){html{scroll-behavior:auto}}
"""


GTAG = """<script async src="https://www.googletagmanager.com/gtag/js?id=AW-18649285291"></script>
<script>window.dataLayer=window.dataLayer||[];function gtag(){dataLayer.push(arguments);}gtag('config','AW-18649285291');</script>
<script defer src="assets/track.js"></script>"""

# Google Tag Manager and the Meta Pixel. Added after the page is saved: run during the build, they would each leave a second copy behind.
GTM_HEAD = """<!-- Google tag: Tag Manager, Analytics (inside GTM-MJ2597LV) and Ads -->
<script async src="https://www.googletagmanager.com/gtm.js?id=GTM-PTNDJ9VJ"></script>
<script async src="https://www.googletagmanager.com/gtm.js?id=GTM-MJ2597LV"></script>
<script>
  window.dataLayer = window.dataLayer || [];
  function gtag(){dataLayer.push(arguments);}
  gtag('js', new Date());
</script>
<!-- Meta Pixel -->
<script>!function(f,b,e,v,n,t,s){if(f.fbq)return;n=f.fbq=function(){n.callMethod?
n.callMethod.apply(n,arguments):n.queue.push(arguments)};
if(!f._fbq)f._fbq=n;n.push=n;n.loaded=!0;n.version='2.0';
n.queue=[];t=b.createElement(e);t.async=!0;
t.src=v;s=b.getElementsByTagName(e)[0];
s.parentNode.insertBefore(t,s)}(window,document,'script',
'https://connect.facebook.net/en_US/fbevents.js');
fbq.disablePushState=true; // menu links within a page are not new page views
fbq('init','1505960495058481');fbq('track','PageView');</script>
<!-- End Meta Pixel -->
"""
GTM_BODY = """<!-- Google Tag Manager (noscript) -->
<noscript><iframe src="https://www.googletagmanager.com/ns.html?id=GTM-PTNDJ9VJ"
height="0" width="0" style="display:none;visibility:hidden"></iframe></noscript>
<noscript><iframe src="https://www.googletagmanager.com/ns.html?id=GTM-MJ2597LV"
height="0" width="0" style="display:none;visibility:hidden"></iframe></noscript>
<!-- End Google Tag Manager (noscript) -->
<noscript><img height="1" width="1" style="display:none" alt="" src="https://www.facebook.com/tr?id=1505960495058481&amp;ev=PageView&amp;noscript=1"></noscript>
"""
VIEWPORT = '<meta name="viewport" content="width=device-width, initial-scale=1">\n'


def add_gtm(text):
    assert text.count(VIEWPORT) == 1 and text.count('<body>\n') == 1, 'no place for Tag Manager'
    return text.replace(VIEWPORT, VIEWPORT + GTM_HEAD).replace('<body>\n', '<body>\n' + GTM_BODY)


HIDE_BADGE = '<style>#nl-badge-frame{display:none!important}</style>'


def add_motion(text):
    """Homepage only: its extra styles and script, added after the page is saved so the script doesn't run during the build."""
    i = text.rindex('</body>')
    text = text[:i] + '<script>\n' + (ROOT / 'src/main.js').read_text() + '</script>\n' + text[i:]
    return text.replace('</head>', '<style>\n' + (ROOT / 'src/main.css').read_text() + '</style></head>', 1)


def split(src):
    helmet = re.search(r'<helmet>(.*?)</helmet>', src, re.S).group(1)
    body = re.search(r'<x-dc>(.*?)</x-dc>', src, re.S).group(1)
    body = re.sub(r'<helmet>.*?</helmet>', '', body, flags=re.S)
    m = re.search(r"<script type=\"text/x-dc\" data-dc-script data-props='(.*?)'>(.*?)</script>", src, re.S)
    props_decl = json.loads(html.unescape(m.group(1)))
    props = {k: v['default'] for k, v in props_decl.items() if not k.startswith('$') and 'default' in v}
    return helmet.strip(), body.strip(), props, m.group(2).strip()


def page(src, head, body_extra_top='', transform=None):
    helmet, body, props, logic = split(src)
    for blob, path in BLOBS.items():
        helmet = helmet.replace('/_blob/' + blob, path)
        body = body.replace('/_blob/' + blob, path)
    if transform:
        body = transform(body)
    assert '/_blob/' not in helmet + body, 'an upload was not bundled'
    return f"""<!doctype html>
<html lang="en">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
{GTAG}
{head}
{helmet}
<style>{COMMON_CSS}</style>
{HIDE_BADGE}</head>
<body>
{body_extra_top}<div id="page">
{body}
</div>
<script>
{RUNTIME}
</script>
<script>
{logic}
DCLite.mount(Component, {json.dumps(props)}, document.getElementById('page'));
</script>
</body>
</html>
"""


HONEYPOT = '<p hidden><label>Leave this empty: <input name="bot-field"></label></p>'


def main_transform(b):
    b = b.replace('https://claude.ai/artifact/MnmggA8sKYLni7ZEWvgnPE', 'tree-service-concept.html')
    b = b.replace('<form onSubmit="{{sendGrader}}"',
                  '<form name="website-grader" method="POST" data-netlify="true" netlify-honeypot="bot-field" onSubmit="{{sendGrader}}"', 1)
    b = re.sub(r'(<form name="website-grader"[^>]*>)', r'\1<input type="hidden" name="form-name" value="website-grader">' + HONEYPOT, b, count=1)
    b = b.replace('<form onSubmit="{{sendContact}}"',
                  '<form name="contact" method="POST" data-netlify="true" netlify-honeypot="bot-field" onSubmit="{{sendContact}}"', 1)
    b = re.sub(r'(<form name="contact"[^>]*>)', r'\1<input type="hidden" name="form-name" value="contact">' + HONEYPOT, b, count=1)
    assert b.count('data-netlify') == 2
    return b


MAIN_HEAD = """<title>FutureRealm | Web Design, Hosting &amp; SEO for Local Businesses</title>
<meta name="description" content="FutureRealm is a web design, branding, and digital marketing studio in Springfield, MO, serving the Midwest and businesses nationwide. See your new homepage for free, before you pay.">
<link rel="canonical" href="https://futurerealmdigital.com/">
<link rel="icon" type="image/png" href="assets/logo.png">
<link rel="apple-touch-icon" href="assets/logo.png">
<meta property="og:type" content="website">
<meta property="og:url" content="https://futurerealmdigital.com/">
<meta property="og:title" content="FutureRealm | Building what's next for your business">
<meta property="og:description" content="Web design, hosting, SEO and branding for local businesses. See your new homepage for free, before you pay.">
<meta property="og:site_name" content="FutureRealm">
<meta property="og:image" content="https://futurerealmdigital.com/assets/share-card.png">
<meta property="og:image:type" content="image/png">
<meta property="og:image:width" content="1200">
<meta property="og:image:height" content="630">
<meta property="og:image:alt" content="FutureRealm: Building what's next for your business.">
<meta name="twitter:card" content="summary_large_image">
<script type="application/ld+json">{"@context":"https://schema.org","@type":"ProfessionalService","@id":"https://futurerealmdigital.com/#business","name":"FutureRealm","legalName":"FutureRealm LLC","url":"https://futurerealmdigital.com/","description":"FutureRealm is a web design, branding and digital marketing studio based in Springfield, Missouri, serving businesses across the Midwest and nationwide, including Missouri, Arkansas, Kansas, Illinois, Oklahoma, and Iowa. It builds websites for local businesses, helps them get found on Google and AI tools like ChatGPT, and sets up answering and booking for their calls, texts and emails. Customers see their new homepage free before they pay.","logo":"https://futurerealmdigital.com/assets/logo.png","image":"https://futurerealmdigital.com/assets/share-card.png","telephone":"+1-417-322-3743","email":"emily@futurerealmdigital.com","founder":{"@type":"Person","@id":"https://futurerealmdigital.com/about#emily","name":"Emily Hashagen","url":"https://futurerealmdigital.com/about"},"address":{"@type":"PostalAddress","addressLocality":"Springfield","addressRegion":"MO","addressCountry":"US"},"areaServed":[{"@type":"Country","name":"United States"},{"@type":"State","name":"Missouri"},{"@type":"State","name":"Arkansas"},{"@type":"State","name":"Kansas"},{"@type":"State","name":"Illinois"},{"@type":"State","name":"Oklahoma"},{"@type":"State","name":"Iowa"}],"hasOfferCatalog":{"@type":"OfferCatalog","name":"Services","itemListElement":[{"@type":"Offer","priceSpecification":{"@type":"PriceSpecification","minPrice":2495,"priceCurrency":"USD"},"itemOffered":{"@type":"Service","name":"Website design","description":"Custom mobile-friendly website, one-time cost. Most sites launch in 2 weeks or less.","url":"https://futurerealmdigital.com/website-design"}},{"@type":"Offer","priceSpecification":{"@type":"UnitPriceSpecification","price":149,"priceCurrency":"USD","unitCode":"MON"},"itemOffered":{"@type":"Service","name":"Care","description":"Website hosting, security, backups and 2 content updates a month.","url":"https://futurerealmdigital.com/services#hosting"}},{"@type":"Offer","priceSpecification":{"@type":"UnitPriceSpecification","price":695,"priceCurrency":"USD","unitCode":"MON"},"itemOffered":{"@type":"Service","name":"Get Found on Google & AI","description":"Ongoing local SEO for Google, Maps and AI tools, with hosting included. 4-month minimum.","url":"https://futurerealmdigital.com/local-seo"}},{"@type":"Offer","itemOffered":{"@type":"Service","name":"Calls, texts and emails answered for you","description":"Calls, texts and emails answered, appointments booked, and reminders sent automatically.","url":"https://futurerealmdigital.com/customer-service-automation"}},{"@type":"Offer","itemOffered":{"@type":"Service","name":"Logo and branding","description":"Logo, business cards, truck wraps, flyers and more.","url":"https://futurerealmdigital.com/services#branding"}}]},"sameAs":["https://www.facebook.com/profile.php?id=61597691499374","https://www.instagram.com/futurerealmmarketing/"]}</script>"""

TREE_HEAD = """<title>Tree Service Website Concept | FutureRealm</title>
<meta name="description" content="A sample home services website concept designed by FutureRealm.">
<meta name="robots" content="noindex">
<link rel="icon" type="image/png" href="assets/logo.png">"""

TREE_BANNER = """<nav aria-label="Breadcrumb" style="background: #FBF8F2; color: #55524b; font: 400 14.5px/1.4 system-ui, sans-serif; padding: 6px 20px"><a href="/" style="color: #086270; font-weight: 600; text-decoration: none; display: inline-block; padding: 6px 0">Home</a> <span aria-hidden="true">/</span> <a href="/work" style="color: #086270; font-weight: 600; text-decoration: none; display: inline-block; padding: 6px 0">Our Work</a> <span aria-hidden="true">/</span> <span aria-current="page">Tree Service Sample</span></nav>
<div style="position: sticky; top: 0; z-index: 100; background: #1E2322; color: #F4EEE3; font: 600 14px/1.4 system-ui, sans-serif; padding: 10px 16px; display: flex; gap: 12px; justify-content: center; align-items: center; flex-wrap: wrap; text-align: center"><span>Sample concept by FutureRealm. This is not a real business.</span><a href="index.html#contact" style="color: #22D3EE; text-decoration: none">See your new homepage for free</a></div>
"""


def build():
    check = '--check' in sys.argv[1:]
    raw = {
        'index.html': page((ROOT / 'src/main.dc.html').read_text(), MAIN_HEAD, transform=main_transform),
        'tree-service-concept.html': page((ROOT / 'src/tree.dc.html').read_text(), TREE_HEAD, TREE_BANNER),
    }
    stale = []
    with tempfile.TemporaryDirectory() as d, sync_playwright() as pw:
        tmp = Path(d)
        shutil.copytree(OUT / 'assets', tmp / 'assets')
        b = pw.chromium.launch(executable_path=CHROME, args=['--no-sandbox'])
        for name, text in raw.items():
            (tmp / name).write_text(text)
            pg = b.new_page()
            # Nothing from the network (Google Ads, fonts) may run or end up in the saved page.
            pg.route(re.compile(r'^https?://'), lambda route: route.abort())
            errs = []
            pg.on('pageerror', lambda e: errs.append(str(e)))
            pg.goto((tmp / name).as_uri())
            pg.wait_for_timeout(300)
            if errs:
                sys.exit(f'{name}: {errs}')
            out = add_gtm('<!doctype html>\n' + pg.evaluate('document.documentElement.outerHTML'))
            if name == 'index.html':
                out = add_motion(out)
            if check:
                same = (OUT / name).read_text() == out
                print(name, 'up to date' if same else 'DIFFERS')
                if not same:
                    stale.append(name)
            else:
                (OUT / name).write_text(out)
                print(name, len(out), 'bytes')
        b.close()
    if stale:
        sys.exit(1)


if __name__ == '__main__':
    build()
