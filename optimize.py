"""Build-time metadata and image loading hints for the AIMS page template."""
import json
import re
from html import escape, unescape
from urllib.parse import quote_plus, urljoin
from blog import META, POST_BY_PATH, DATE, INDEX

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
        'Get directions, the phone number and hours for AIMS Sports Recovery in Sacramento and Elk Grove, CA. Elk Grove also offers a cold plunge and infrared sauna.'),
    'therapists': (
        'Meet Our Sports Recovery Team',
        'Meet the AIMS sports massage team in Sacramento and Elk Grove. Learn about Oscar Olguin, Rodrigo and CJ, their backgrounds and where to book.'),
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

PAGES.update(META)
from local_pages import META as LOCAL_META
PAGES.update(LOCAL_META)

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
              'neck-stretch.webp': (1120, 1400), 'neck-close.webp': (1600, 926), 'tool-glide.webp': (1280, 918)})


SIZES.update({'intake.webp': (1420,1600), 'intake-sm.webp': (784,884),
              'manual.webp': (1440,1330), 'manual-sm.webp': (850,786),
              'reach.webp': (2160,1392), 'reach-sm.webp': (984,634),
              'contact.webp': (1440,1380), 'shoulder.webp': (720,900), 'mobility.webp': (1600,1000)})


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
        studio['url'] = site+'locations/'+a['addressLocality'].lower().replace(' ','-')+'/'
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
    if route == 'blog':
        page.update({'@type':'CollectionPage','mainEntity':{
          '@type':'ItemList','itemListElement':[
            {'@type':'ListItem','position':i,'url':site+post['path']+'/', 'name':post['title']}
            for i,post in enumerate(INDEX,1)
          ]}})
    if route in POST_BY_PATH:
        post=POST_BY_PATH[route]
        crumbs=page['breadcrumb']['itemListElement']
        crumbs[-1].update({'position':3,'name':post['title']})
        crumbs.insert(1,{'@type':'ListItem','position':2,'name':'Blog','item':site+'blog/'})
        page['mainEntity']={
            '@type':'BlogPosting','@id':canonical+'#article','url':canonical,
            'mainEntityOfPage':{'@id':page['@id']},'headline':post['title'],
            'description':desc,'inLanguage':'en-US','datePublished':DATE,
            'articleSection':post['category'],
            'author':{'@type':'Organization','@id':company['@id'],'name':company['name'],'url':site},
            'publisher':{'@id':company['@id']},
            'citation':[urljoin(site,uri) for _,uri in post['sources']]
        }
        if post.get('photo'):
            page['mainEntity']['image']=assets+'/img/'+post['photo']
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
    elif route.startswith('locations/'):
        page['mainEntity'] = {'@id': next(studio['@id'] for studio in studios if studio['url']==canonical)}
    elif route.startswith('treatments/'):
        page['mainEntity'] = {'@type':'Service','name':PAGES[route][0].split(' in ')[0],'provider':{'@id':company['@id']},'url':canonical}
    elif not route:
        page['mainEntity'] = {'@id': company['@id']}
    return _script(data) + '\n' + _script(page)


def optimize(html, route):
    """Apply once to each canonical page immediately before writing HTML."""
    head, body = html.split('</head>', 1)
    markup = re.search(r'<script type="application/ld\+json">(.*?)</script>', head, re.S)
    data = json.loads(markup.group(1))
    company = data['@graph'][0]
    canonical = company['url'].rstrip('/') + '/' + (route+'/' if route else '')
    assets = PREVIEW if 'content="noindex,nofollow"' in head else company['url'].rstrip('/')
    if route:
        name, desc = PAGES[route]
        title = name + ' | AIMS'
        if len(title)>60 and ' in ' in name:
            title = name.split(' in ')[0] + ' | AIMS'
    else:
        title = unescape(re.search(r'<title>([^<]+)</title>', head).group(1))
        desc = unescape(re.search(r'<meta name="description" content="([^"]+)"', head).group(1))
    # Keep metadata and schema in sync, retaining the template's robots tag.
    head = re.sub(r'<title>.*?</title>\n|<meta (?:name="description"|property="og:[^"]+")[^>]+>\n', '', head)
    title_attr, desc_attr = escape(title), escape(desc)
    post = POST_BY_PATH.get(route)
    # A shared studio preview keeps text articles shareable without a placeholder in the article.
    cover = INDEX[0] if route=='blog' else post
    photo = cover['photo'] if cover and cover.get('photo') else 'studio-wide.webp'
    image_width, image_height=SIZES[photo]
    image_alt=escape(cover['alt'] if cover and cover.get('photo') else 'Rodrigo working with a client at AIMS Sports Recovery')
    metadata = f"""<title>{title_attr}</title>
<meta name="description" content="{desc_attr}">
<link rel="canonical" href="{canonical}">
<meta property="og:title" content="{title_attr}">
<meta property="og:description" content="{desc_attr}">
<meta property="og:url" content="{canonical}">
<meta property="og:site_name" content="{escape(company['name'])}">
<meta property="og:type" content="{'article' if post else 'website'}">
<meta property="og:locale" content="en_US">
<meta property="og:image" content="{assets}/img/{photo}">
<meta property="og:image:width" content="{image_width}">
<meta property="og:image:height" content="{image_height}">
<meta property="og:image:alt" content="{image_alt}">
<meta name="twitter:card" content="summary_large_image">
<meta name="twitter:title" content="{title_attr}">
<meta name="twitter:description" content="{desc_attr}">
<meta name="twitter:image" content="{assets}/img/{photo}">"""
    if not route and 'poster="img/poster.webp"' in body:
        metadata += '\n<link rel="preload" href="img/poster.webp" as="image" fetchpriority="high">'
        # JS calls play() on visible video unless reduced motion is requested.
        body = body.replace('preload="metadata" poster="img/poster.webp"',
                            'preload="none" poster="img/poster.webp"')
    head = re.sub(r'<link rel="canonical"[^>]+>', lambda _: metadata, head)
    head = head.replace(markup.group(), _structured(data, route, title, desc, canonical, assets, body))
    body = re.sub(r'<img [^>]*?src="img/([^"?]+)"[^>]*>', _photo, body)
    return head + '</head>' + body
