"""Build-time metadata and image loading hints for the AIMS page template."""
import json
import re
from html import escape, unescape
from urllib.parse import quote_plus

from content import FAQ


# These addresses belong to the preview host. The sitemap and canonical URLs
# always describe the client site. Once indexable, use its own assets too.
PREVIEW = 'https://teovesselarchive.github.io/aims2'
PAGES = {
    'appointments': (
        'Book a Sports Massage',
        'Book a 90-minute first visit for $150 in Elk Grove or Sacramento. Returning clients can choose 60 minutes for $125 or 90 minutes for $175.'),
    'locations': (
        'Elk Grove & Sacramento Locations',
        'Find directions, phone numbers and hours for both AIMS studios. Visit Elk Grove for cold plunge and infrared sauna add-ons.'),
    'therapists': (
        'Meet Our Sports Recovery Team',
        'Meet Oscar Olguin, Rodrigo and CJ. Learn about their backgrounds in sports manual therapy, athletic training and recovery before you book.'),
    'faqs': (
        'Sports Massage FAQs',
        'Learn what to wear, what happens at your first sports massage, how much sessions cost and how AIMS handles insurance and HSA or FSA payments.'),
    'privacy-policy': (
        'Privacy Policy',
        'Learn what information AIMS Sports Recovery collects, how we use it for appointments and communications, and how to contact us about privacy.'),
    'terms-and-conditions': (
        'Terms and Conditions',
        'Read the AIMS Sports Recovery terms for booking and using our services, text and email preferences, and website content.'),
}

# Intrinsic dimensions of the studio's local stills, including the photos
# brought in by the booking steps. Preserve explicit sizing from templates.
SIZES = {name + '.webp': (920, 988) for name in
         ('ankle', 'assessment', 'calf', 'consult', 'exercise', 'hands', 'hip')}
SIZES.update({'tape.webp': (825, 1467), 'elk.webp': (825, 1467), 'sac.webp': (825, 1467)})
SIZES.update({'oscar.webp': (500, 521), 'studio-treatment.jpg': (724, 1086),
              'poster.webp': (960, 960)})
SIZES.update({f'{n}.jpg': (640, 360) for n in
              (1202697843, 1213406676, 1216811317, 1216811318)})


SIZES.update({f'{s}-start.jpg': (540, 680) for s in ('assess', 'treat', 'move')})
SIZES.update({'lift.webp': (1086, 724), 'percussion.jpg': (1200, 2134),
              'studio-wide.webp': (1280, 720), 'listen.webp': (1600, 1356),
              'consultation.webp': (1600, 1422), 'pressure.webp': (1600, 1000),
              'scraping.webp': (1120, 1400), 'neck-support.webp': (1120, 1400),
              'neck-close.webp': (1600, 926), 'tool-glide.webp': (1280, 918)})


def _photo(match):
    tag, name = match.group(), match.group(1)
    if name not in SIZES:
        return tag
    attrs = []
    if ' width=' not in tag and ' height=' not in tag:
        w, h = SIZES[name]
        attrs.append(f'width="{w}" height="{h}"')
    if ' decoding=' not in tag:
        attrs.append('decoding="async"')
    if ' fetchpriority=' not in tag and 'data-visit-photo=' in tag and 'aria-hidden="true"' in tag:
        attrs.append('fetchpriority="low"')
    return tag.replace('<img ', '<img ' + ' '.join(attrs) + ' ', 1) if attrs else tag


def _script(data):
    payload = json.dumps(data, separators=(',', ':'), ensure_ascii=False).replace('<', r'\u003c')
    return f'<script type="application/ld+json">{payload}</script>'


def _structured(data, route, title, desc, canonical, assets, html):
    company, *studios = data['@graph']
    site = company['url'].rstrip('/') + '/'
    company['logo'] = assets + '/img/logo-black.png'
    for studio in studios:
        a = studio['address']
        street = f"{a['streetAddress']}, {a['addressLocality']}, {a['addressRegion']} {a['postalCode']}"
        studio['image'] = assets + ('/img/elk.webp' if a['addressLocality']=='Elk Grove' else '/img/sac.webp')
        studio['hasMap'] = 'https://www.google.com/maps/search/?api=1&query=' + quote_plus(street)
        studio['currenciesAccepted'] = 'USD'
        for offer in studio['makesOffer']:
            offer['itemOffered']['provider'] = {'@id': studio['@id']}

    page = {
        '@context': 'https://schema.org', '@type': 'WebPage', '@id': canonical + '#webpage',
        'url': canonical, 'name': title, 'description': desc, 'inLanguage': 'en-US',
        'isPartOf': {'@type': 'WebSite', '@id': site + '#website', 'url': site,
                     'name': company['name'], 'publisher': {'@id': company['@id']}},
    }
    if route:
        page['breadcrumb'] = {'@type': 'BreadcrumbList', 'itemListElement': [
            {'@type': 'ListItem', 'position': 1, 'name': 'Home', 'item': site},
            {'@type': 'ListItem', 'position': 2, 'name': PAGES[route][0], 'item': canonical},
        ]}
    if route == 'faqs':
        # Only include answers actually present in the page's accordion.
        questions = [
            {'@type': 'Question', 'name': q, 'acceptedAnswer': {'@type': 'Answer', 'text': a}}
            for q, a in FAQ if escape(q) in html and escape(a) in html
        ]
        if questions:
            page.update({'@type': 'FAQPage', 'mainEntity': questions})
    elif route == 'locations':
        page['mainEntity'] = [{'@id': studio['@id']} for studio in studios]
    elif not route:
        page['mainEntity'] = {'@id': company['@id']}
    return _script(data) + '\n' + _script(page)


def optimize(html, route):
    """Apply once to each canonical page immediately before writing HTML."""
    head, body = html.split('</head>', 1)
    markup = re.search(r'<script type="application/ld\+json">(.*?)</script>', head, re.S)
    data = json.loads(markup.group(1))
    company = data['@graph'][0]
    canonical = company['url'].rstrip('/') + '/' + route
    assets = PREVIEW if 'content="noindex,nofollow"' in head else company['url'].rstrip('/')
    if route:
        name, desc = PAGES[route]
        title = name + ' | ' + company['name']
    else:
        title = unescape(re.search(r'<title>([^<]+)</title>', head).group(1))
        desc = unescape(re.search(r'<meta name="description" content="([^"]+)"', head).group(1))
    # Keep metadata and schema in sync, retaining the template's robots tag.
    head = re.sub(r'<title>.*?</title>\n|<meta (?:name="description"|property="og:[^"]+")[^>]+>\n', '', head)
    title_attr, desc_attr = escape(title), escape(desc)
    metadata = f"""<title>{title_attr}</title>
<meta name="description" content="{desc_attr}">
<link rel="canonical" href="{canonical}">
<meta property="og:title" content="{title_attr}">
<meta property="og:description" content="{desc_attr}">
<meta property="og:url" content="{canonical}">
<meta property="og:site_name" content="{escape(company['name'])}">
<meta property="og:type" content="website">
<meta property="og:locale" content="en_US">
<meta property="og:image" content="{assets}/img/poster.webp">
<meta property="og:image:width" content="960">
<meta property="og:image:height" content="960">
<meta property="og:image:alt" content="Hands-on sports massage at AIMS Sports Recovery">
<meta name="twitter:card" content="summary">"""
    if not route and 'poster="img/poster.webp"' in body:
        metadata += '\n<link rel="preload" href="img/poster.webp" as="image" fetchpriority="high">'
        # JS calls play() on visible video unless reduced motion is requested.
        body = body.replace('preload="metadata" poster="img/poster.webp"',
                            'preload="none" poster="img/poster.webp"')
    head = re.sub(r'<link rel="canonical"[^>]+>', lambda _: metadata, head)
    head = head.replace(markup.group(), _structured(data, route, title, desc, canonical, assets, body))
    body = re.sub(r'<img [^>]*?src="img/([^"?]+)"[^>]*>', _photo, body)
    return head + '</head>' + body
