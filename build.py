"""Run python3 build.py for GitHub Pages or pass --production EMPTY_DIRECTORY."""
import argparse
import hashlib
from functools import lru_cache
import re
import shutil
from blog import META, journal, render_blog
import json
from html import escape
from pathlib import Path
from urllib.parse import quote_plus
from visits import render_visits, quick_visit
from optimize import optimize
from guide import TREATMENTS, treatments
from content import FAQ, TERMS, TERMS_DATE, PRIVACY, PRIVACY_DATE

parser = argparse.ArgumentParser(description=__doc__)
parser.add_argument('--production',type=Path,metavar='EMPTY_DIRECTORY',help='Generate an indexable domain build separately from the preview')
args = parser.parse_args()
BASE = Path(__file__).resolve().parent
OUT = args.production.resolve() if args.production else BASE
if args.production and OUT.exists() and (not OUT.is_dir() or any(OUT.iterdir())):
    parser.error('Use an empty destination to keep existing files intact.')
OUT.mkdir(parents=True,exist_ok=True)
ROBOTS = 'index,follow,max-image-preview:large' if args.production else 'noindex,nofollow'

SITE = 'https://www.aimssportsrecovery.com'
BOOK = 'https://aimssportsrecovery.as.me/schedule/35fb547c'
CALL = 'https://calendly.com/oscar-olguin97/10min'
EMAIL = 'aims.sportsrecovery@outlook.com'
LOCATIONS = [('Elk Grove','10471 Grant Line Rd, Unit 170','95624','9162450495'),('Sacramento','1210 G St','95814','9169701327')]
PAGES = {
    '': ('AIMS Sports Recovery | Sports Massage in Elk Grove & Sacramento', 'Sports massage and manual therapy in Elk Grove and Sacramento. Your 90-minute first visit includes a movement assessment and hands-on treatment for $150.'),
    'appointments': ('Book a session', 'Book a first visit or a return appointment with AIMS in Elk Grove or Sacramento, or schedule a free 10-minute call.'),
    'therapists': ('Our therapists', 'Meet Oscar Olguin, Rodrigo and CJ, the team behind AIMS Sports Recovery.'),
    'locations': ('Our locations', 'Find our Elk Grove and Sacramento studios, get directions, call the team and check hours.'),
    'faqs': ('Frequently asked questions', 'Learn about your first visit, session prices, payment options, preparation and recovery services.'),
    'terms-and-conditions': ('Terms and conditions', 'Terms for using the AIMS Sports Recovery site and services.'),
    'privacy-policy': ('Privacy policy', 'How AIMS Sports Recovery uses personal information and how to get in touch.'),
}
PAGES.update(META)
def canonical(route):
    return SITE + '/' + (route.strip('/')+'/' if route else '')

paths={
'arrow':'<path d="M5 19 19 5M5.5 5H19v13.5"/>',
'right':'<path d="M3 12h18M14 5l7 7-7 7"/>',
'pin':'<path d="M20 10c0 5-8 12-8 12S4 15 4 10a8 8 0 1 1 16 0Z"/><circle cx="12" cy="10" r="2.8"/>',
'clock':'<circle cx="12" cy="12" r="9.5"/><path d="M12 6.5V12l4 2.5"/>',
'phone':'<path d="M6.3 2.5h-2a2 2 0 0 0-2 2.3C3.7 14 10.2 20.4 19.2 21.7a2 2 0 0 0 2.3-2v-2.3c0-1.2-.5-1.7-1.6-2l-3.6-1a2 2 0 0 0-1.9.6L13 16.4a16.6 16.6 0 0 1-5.5-5.5l1.4-1.4a2 2 0 0 0 .5-2l-1-3.4c-.3-1-.8-1.6-2.1-1.6Z"/>',
'calendar':'<rect x="3" y="5" width="18" height="16" rx="2.5"/><path d="M7.5 3v4m9-4v4M3 10h18M8 15h2m4 0h2"/>',
'play':'<path d="M7 4.8Q7 3 8.6 4l12 7q1.5 1 0 2l-12 7Q7 21 7 19Z" fill="currentColor" stroke="none"/>',
'pause':'<path d="M8.5 5.5v13m7-13v13" stroke-width="3.2"/>',
'close':'<path d="m5 5 14 14M5 19 19 5"/>',
'plus':'<path d="M4 12h16m-8-8v16"/>',
'chevron':'<path d="m9 5 7 7-7 7"/>',
}
def icon(i):
    return f'<svg class="ic {i}" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.7" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true">{paths[i]}</svg>'
def tel(n):
    return f'<a href="tel:+1{n}">({n[:3]}) {n[3:6]}-{n[6:]}</a>'
def button(label='Book a session',href='appointments/',cls='',ic=''):
    mark = icon('calendar') if not ic and (href.startswith('appointments/') or href==BOOK) else ''
    return f'''<a class="button-04 button-01 {cls}" href="{href}">
      {mark}<span class="button-label" data-btn-01="stagger">{label}</span>{icon(ic) if ic else ""}
    </a>'''
def call(label='Free 10-minute call'):
    return f'<a class="call" href="{CALL}">{icon("phone")}<span>{label}</span></a>'
def logo(color):
    return f'<a class="brand" href="./" aria-label="AIMS Sports Recovery home"><img src="img/logo-{color}.png" width="64" height="64" alt="AIMS Sports Recovery"></a>'
def intro(label='Book my first visit',cls=''):
    return button(label,'appointments/?visit=intro',cls)

# Exact excerpts from the studio's Google review feed, checked Dec 21, 2026.
REVIEWS=[
    ('Juliet Han','Oscar was a good listener and made sure to check in throughout the session.'),
    ('Trinity Norris','Very easy going crew and very knowledgeable in assessing what problem areas need work.'),
    ('Brianna Schoenherr','As a bodybuilder, I need bodywork done often and he takes care of me.'),
    ('Aaron Plumlee','The whole experience was very comfortable, and he was very informative throughout the whole process, letting me know what was going on.'),
    ('Rahul Deo','Did my first session with Oscar and it was a very good experience!'),
]
STAR='<svg aria-hidden="true" viewBox="0 0 20 20" fill="currentColor"><path d="m10 1 2.79 5.68 6.25.91-4.52 4.4 1.07 6.22L10 15.27l-5.59 2.94 1.07-6.22L.96 7.59l6.25-.91Z"/></svg>'
STARS='<span class="stars" aria-hidden="true">'+STAR*5+'</span>'
@lru_cache(None)
def asset(name):
    token=hashlib.sha256((BASE/name).read_bytes()).hexdigest()[:10]
    return f'{name}?v={token}'

def announcement():
    def items(a,b):
        return ''.join(f'<a class="service" href="./#tech-{key}">{escape(name)}</a>' for key,name,_ in TREATMENTS[a:b])
    return f"""
<div class="announce" role="region" aria-label="Studio information">
 <a class="phone-locations" href="locations/">{icon('pin')} Elk Grove &amp; Sacramento</a>
 <div class="ribbon-window"><div class="ribbon">
 <div class="ribbon-part">
   {items(0,3)}
   <a href="./#google-reviews">{STARS} <b data-score>4.9 on Google</b> <span data-count>48 reviews</span></a>
   {items(3,9)}
   <a href="appointments/?visit=intro">First visit? Start with a 90-minute assessment + treatment. <strong>Book online.</strong></a>
   <a class="service" href="./#tech-plunge">Cold plunge <span>Elk Grove add-on</span></a>
   <a class="service" href="./#tech-sauna">Infrared sauna <span>Elk Grove add-on</span></a>
 </div>
 </div></div>
 <button type="button" class="ribbon-control" aria-label="Pause page motion" title="Pause page motion">{icon('pause')}{icon('play')}</button>
</div>"""
def nav(route):
    def menu_group(items,kind):
        return ''.join('<li><a href="'+h+'" data-nav-'+kind+'-word'+(' aria-current="page"' if route+'/'==h else '')+'><span class="word">'+label+'</span></a></li>' for h,label in items)
    pages = menu_group([('./#process','Our process'),('./#treatments','Treatments'),('./#google-reviews','Reviews'),('./#pricing','Pricing'),('therapists/','Therapists'),('locations/','Locations'),('blog/','Blog'),('faqs/','FAQs')],'page')
    secondary = menu_group([(CALL,'Free 10-minute call'),('https://www.instagram.com/osc.olguin_5/','Instagram')],'social')
    dock=(BASE/'dock.html').read_text().format(pages=pages,secondary=secondary)
    action = '<a class="link" href="./">Home</a>' if route=='appointments' else button('Book now','appointments/','compact')
    return f"""
<a class="skip" href="{route+'/' if route else './'}#content">Skip to content</a>
{announcement()}
<header class="mast">
 <div class="liquid" data-persistent-header>
  {logo('black')}
  <nav aria-label="Site"><a href="./#process">Our process</a><a href="./#treatments">Treatments</a><a href="./#google-reviews">Reviews</a><a href="./#pricing">Pricing</a><a href="therapists/">Therapists</a><a href="locations/">Locations</a><a href="blog/">Blog</a><a href="faqs/">FAQs</a></nav>
  <div class="nav-actions">{action}<button type="button" class="header-menu" aria-controls="navigation-03-panel" aria-expanded="false"><span class="sr-only">Menu</span></button></div>
 </div>
</header>
{dock}
{quick_visit(icon,call,BOOK) if route!='appointments' else ''}"""
def address(i):
    name,st,z,n=LOCATIONS[i]
    slug=name.lower().replace(' ','-')
    return f'<div class="footer-studio"><h3><a href="locations/#{slug}">{name}{icon("arrow")}</a></h3><p>{st}<br>{name}, CA {z}</p>{tel(n)}</div>'
footer=f"""
<footer class="dark woven"><div class="wrap">
<div class="footer-grid">
<div class="foot-brand">{logo("white")}<p>Monday to Friday<br>9am to 6pm</p></div>
{address(0)}{address(1)}
<details class="foot-links" open><summary>Explore AIMS{icon("plus")}</summary>
<nav aria-label="Footer"><a href="appointments/">Appointments</a><a href="therapists/">Therapists</a><a href="locations/">Locations</a><a href="./#pricing">Pricing</a><a href="blog/">Blog</a><a href="faqs/">FAQs</a></nav></details>
<details class="foot-links" open><summary>Get in touch{icon("plus")}</summary><div>
<a href="mailto:{EMAIL}">{EMAIL}</a><a href="{CALL}">Free 10-minute call</a><a href="https://www.instagram.com/osc.olguin_5/">Instagram</a></div></details>
</div>
<div class="endmark" aria-hidden="true">AIMS SPORTS RECOVERY</div>
<div class="credits"><span>© AIMS Sports Recovery</span><a href="terms-and-conditions/">Terms &amp; conditions</a><a href="privacy-policy/">Privacy policy</a><a href="https://vessel-archive.com/" target="_blank" rel="noopener">Designed by Vessel Archive</a></div>
</div></footer>"""
def schema():
    org=SITE+'/#organization'
    items=[{'@type':'Organization','@id':org,'name':'AIMS Sports Recovery','url':SITE,'email':EMAIL,'logo':SITE+'/img/logo-black.png'}]
    for city,st,z,n in LOCATIONS:
        slug=city.lower().replace(' ','-')
        items.append({'@type':'LocalBusiness','@id':SITE+'/#'+slug,'url':canonical('locations')+'#'+slug,'name':'AIMS Sports Recovery '+city,'parentOrganization':{'@id':org},'telephone':'+1'+n,'image':SITE+'/img/poster.webp','priceRange':'$125 - $175','address':{'@type':'PostalAddress','streetAddress':st,'addressLocality':city,'addressRegion':'CA','postalCode':z,'addressCountry':'US'},'openingHoursSpecification':[{'@type':'OpeningHoursSpecification','dayOfWeek':['Monday','Tuesday','Wednesday','Thursday','Friday'],'opens':'09:00','closes':'18:00'}],'makesOffer':[{'@type':'Offer','price':price,'priceCurrency':'USD','url':canonical('appointments'),'itemOffered':{'@type':'Service','name':name}} for name,price in [('90-minute Intro Session',150),('60-minute sports massage',125),('90-minute sports massage',175)]]})
    return json.dumps({'@context':'https://schema.org','@graph':items},indent=2)
def write(route,main):
    title,desc=PAGES[route]
    title=escape(title+(' | AIMS Sports Recovery' if route else ''))
    path=OUT/route
    path.mkdir(parents=True,exist_ok=True)
    css = ['styles','dock']
    js = ['studio','dock']
    if not route:
        css+=['film']
        js+=['film']
    elif route=='appointments':
        css+=['visits']
        js+=['visits']
    elif route in ('locations','therapists'):
        css+=['inside']
    if route in ('','appointments','therapists'):
        css+=['player']
        js+=['player']
    if route in ('','faqs','therapists','locations'):
        css+=['depth']
    if not route or route.split('/')[0]=='blog':
        css+=['blog']
    if route=='blog':
        js+=['blog']
    relative='../'*len(Path(route).parts) if route else './'
    assets='\n'.join([f'<link rel="stylesheet" href="{asset(src+".css")}">' for src in css] + [f'<script defer src="{asset(src+".js")}"></script>' for src in js])
    html=f"""<!doctype html>
<html lang="en">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width,initial-scale=1">
<base href="{relative}">
<title>{title}</title>
<meta name="description" content="{escape(desc)}">
<meta name="robots" content="{ROBOTS}">
<meta name="theme-color" content="#0E3623">
<link rel="canonical" href="{canonical(route)}">
<meta property="og:title" content="{title}">
<meta property="og:description" content="{escape(desc)}">
<meta property="og:image" content="{SITE}/img/poster.webp">
<meta property="og:url" content="{SITE}/{route}">
<meta property="og:type" content="website">
<link rel="icon" href="img/logo-black.png">
<link rel="preload" href="fonts/inter-var.woff2" as="font" type="font/woff2" crossorigin>
{assets}
<script type="application/ld+json">{schema()}</script>
</head>
<body class="page-{route.split('/')[0] or 'home'}">
{nav(route)}
<main id="content">{main}</main>
{footer}
<dialog id="player" aria-label="AIMS video"></dialog>
</body></html>"""
    # In-page anchors must preserve the current query (including preview links).
    if not route:
        html=html.replace('<base href="./">','').replace('href="./#','href="#')
    html = optimize(html,route)
    html=re.sub(r'\n[ \t]*', '\n', html)
    (path/'index.html').write_text(html,encoding='utf-8')
def movie(num,label,alt,photo):
    return f'''<button type="button" class="movie" data-film="{num}" aria-label="{label}">
    <img loading="lazy" decoding="async" src="img/{photo}.webp" width="800" height="900" alt="{alt}">
    <span class="play-disc">{icon("play")}</span><span class="movie-label">{label}</span></button>'''
def questions(faq):
    rows=[]
    for index,(question,answer) in enumerate(faq):
        rows.append(f"""<div class="item">
          <input id="question-{index}" class="toggle" type="checkbox" aria-controls="answer-{index}" {'checked' if not index else ''}>
          <label class="question" for="question-{index}"><span>{escape(question)}</span><span class="icon" aria-hidden="true"><span class="icon-mark"></span></span></label>
          <div class="answer" id="answer-{index}"><div class="answer-inner"><p>{escape(answer)}</p></div></div>
        </div>""")
    return '<div class="accordion questions"><div class="list">'+''.join(rows)+'</div></div>'
def close_section():
    return f"""<section class="closer dark">
    <picture class="last-frame" aria-hidden="true">
      <source media="(max-width:780px)" srcset="img/reach-sm.webp" width="984" height="634">
      <img src="img/reach.webp" alt="" loading="lazy" decoding="async">
    </picture>
    <div class="wrap">
     <h2>Get back to <span>moving.</span></h2>
     <p>Start with a 90-minute session in Elk&nbsp;Grove or Sacramento.</p>
     <div class="actions">{intro('Book my first visit · $150','light')}</div>
    </div></section>"""

def interview(num,name,length):
    return f"""<button class="interview" type="button" data-film="{num}" aria-label="Watch {name}’s story">
      <img src="img/{name.lower()}.webp" width="800" height="900" alt="" loading="lazy" decoding="async">
      <span class="movie-caption"><span class="play-disc">{icon('play')}</span>
      <span class="movie-name">{name}’s story</span><span class="runtime">{length}</span></span>
    </button>"""
quotes=''.join(f"""<figure class="quote" {'hidden' if i else ''}>
  <blockquote>“{escape(q)}”</blockquote>
  <figcaption>{escape(name)} <span>Google review</span></figcaption></figure>""" for i,(name,q) in enumerate(REVIEWS))

steps=[
 ('assess','Assess','Show us where you feel tight or sore. We’ll check how you move.','Oscar reviewing an assessment with a client','assessment'),
 ('treat','Treat','Your therapist targets those areas and adjusts the pressure with you.','A therapist applying pressure with both hands','hands'),
 ('move','Move','Try the movement again and practice an exercise you can use at home.','A client practicing a single-leg exercise in the studio','exercise')]
panels=''.join(f"""<article class="moment" data-step="{i}">
 <div class="take"><picture>
  <source media="(max-width:820px), (any-pointer:coarse), (prefers-reduced-motion:reduce)" srcset="img/{still}.webp" width="920" height="988">
  <img loading="lazy" src="img/{source}-start.jpg" alt="{alt}"></picture>
 <video muted playsinline preload="none" data-loop="videos/{source}.mp4" aria-hidden="true"></video></div>
 <h3><span aria-hidden="true">0{i+1}</span>{title}</h3>
 <p>{copy}</p></article>""" for i,(source,title,copy,alt,still) in enumerate(steps))
write('',f"""
<section class="opening" aria-labelledby="studio-title">
 <video id="treatment" muted loop playsinline preload="metadata" poster="img/poster.webp" aria-label="Sports massage and mobility work at AIMS"><source src="videos/session-phone.mp4" type="video/mp4" media="(max-width: 700px)"><source src="videos/session.mp4?v=996ada6" type="video/mp4"></video>
 <div class="hero-body">
  <h1 id="studio-title"><span>Sports massage</span> <span>&amp; manual therapy</span></h1>
  <p><span>Tight after a workout or a day at your desk?</span> <span>We check how you move, then tailor your treatment.</span></p>
  <div class="actions">{intro('Book 90-min intro · $150','light')}<a class="expect" href="#process">What to expect</a></div>
 </div>
 <div class="film-foot">
  <div class="film-places">{icon('pin')}<a href="locations/#elk-grove">Elk Grove</a><span></span><a href="locations/#sacramento">Sacramento</a></div>
 </div>
</section>

<section class="wrap help" id="goals" aria-labelledby="goals-title">
 <div class="help-copy">
  <h2 id="goals-title">What brings you in?</h2>
  <div class="concerns">
   <details name="goal" open><summary>Training or competition {icon("plus")}</summary><p>Sore calves after a run or tight hips in a squat? We’ll look at the movements you repeat in training, on the court or on the field.</p></details>
   <details name="goal"><summary>Long hours at a desk {icon("plus")}</summary><p>Tell us when your neck or lower back feels stiff. We’ll check the way you sit, turn and reach at work.</p></details>
   <details name="goal"><summary>Long shifts on my feet {icon("plus")}</summary><p>Standing on concrete or lifting through a shift can leave your feet, legs or shoulders sore. Show us where you feel it most.</p></details>
   <details name="goal"><summary>Returning after injury or surgery {icon("plus")}</summary><p>If you’re working on range of motion after an injury or surgery, start with <a href="{CALL}"><u>a free 10-minute call</u></a>. We’ll discuss your care team’s guidance and whether a session makes sense for you.</p></details>
  </div>
  <a class="link" href="#pricing">See session pricing {icon("right")}</a>
 </div>
 <div class="treatment-pair"><div class="photo-team">
 <picture>
   <source media="(max-width:550px)" srcset="img/intake-sm.webp" width="784" height="884">
   <img loading="lazy" src="img/intake.webp" alt="Oscar listening to a client during a movement assessment at AIMS">
 </picture>
 {button('Meet the therapists','therapists/','light')}</div>
 <img class="detail-shot" src="img/shoulder.webp" alt="" loading="lazy" decoding="async">
 </div>
</section>
<section class="process dark space" id="process" aria-labelledby="visit-title">
 <div class="wrap first">
  <h2 id="visit-title">Your first <span>90 minutes</span></h2>
  <div class="moments">{panels}</div>
  <div class="actions">{intro('Book your first visit · $150','mint')}</div>
 </div>
</section>
<section id="stories" class="proof" aria-labelledby="stories-title">
 <div class="wrap">
 <h2 id="stories-title">Client stories</h2>
 <div class="voices">{interview(1202697843,"Sefin","0:48")}{interview(1213406676,"Jael","1:32")}</div>
</div></section>
<section class="voices-print" id="google-reviews" aria-labelledby="reviews-title"><div class="wrap social-proof">
 <div class="proof-title"><h2 class="sr-only" id="reviews-title">Google reviews</h2>
   <button class="score" data-all-reviews>{STARS}<span data-score>4.9 on Google</span><span data-count>48 reviews</span>{icon('arrow')}</button>
 </div>
   <div class="reviews" aria-label="Featured Google reviews" aria-roledescription="carousel" role="region">
    <div class="quotes" aria-live="off" aria-atomic="true">{quotes}</div>
    <div class="quote-tools">
     <button class="turn" aria-label="Previous review">{icon('chevron')}</button>
     <button class="under" data-all-reviews aria-haspopup="dialog">Read more reviews</button>
     <button class="turn" aria-label="Next review">{icon('chevron')}</button>
    </div>
   </div>
 <dialog id="all-reviews" aria-labelledby="feed-title">
  <div class="review-head"><h2 id="feed-title">Google reviews</h2><button aria-label="Close reviews">{icon('close')}</button></div>
  <div class="review-feed"><div class="elfsight-app-7a53d1b5-dc8c-4929-8df3-22d00d682f90" data-elfsight-app-lazy></div>
  <p class="fallback"><a class="link" href="https://www.google.com/maps/search/?api=1&amp;query=AIMS+Sports+Recovery+Elk+Grove+CA">Elk Grove on Google {icon('arrow')}</a>
  <a class="link" href="https://www.google.com/maps/search/?api=1&amp;query=AIMS+Sports+Recovery+Sacramento+CA">Sacramento on Google {icon('arrow')}</a></p></div>
 </dialog>
 </div>
</section>
{treatments(icon)}
<section id="pricing" aria-labelledby="rates-title">
 <article class="rate new-rate dark">
  <picture class="price-scene">
    <source media="(max-width:700px)" srcset="img/manual-sm.webp" width="850" height="786">
    <img src="img/manual.webp" alt="" loading="lazy">
  </picture>
  <div class="wrap">
   <h2 id="rates-title">Session pricing</h2>
   <h3>90-minute intro session</h3>
   <div class="rate-amount"><strong>$150</strong></div>
   <p>Your first visit includes a movement assessment, hands-on treatment and exercises to take home.</p>
   {intro('Book my intro session','light')}
  </div>
 </article>
 <div class="followup">
  <article class="wrap rate return-rate">
   <h3>Return visits</h3>
   <dl class="return-prices">
    <div><dt>60 minutes</dt><dd>$125</dd></div>
    <div><dt>90 minutes</dt><dd>$175</dd></div>
   </dl>
   {button("Book return visit",BOOK)}
  </article>
  <div class="wrap payment"><p>Pay per visit. We don’t bill insurance. HSA and FSA cards may be accepted.</p></div>
 </div>
</section>
<section class="dark woven space" id="faq"><div class="wrap split"><div class="faq-heading"><h2>Common questions</h2><a class="link" href="faqs/">View all FAQs {icon('arrow')}</a></div>{questions(FAQ[:5])}</div></section>
{journal(icon)}
{close_section()}""")
render_blog(write,intro,icon,button,BOOK)
render_visits(write, button, call, icon, tel, LOCATIONS, BOOK, CALL)
from inside import render_inside
render_inside(write, button, call, movie, icon, tel, LOCATIONS, BOOK)
write('faqs',f'<section class="wrap subpage split allfaq"><div><h1>FAQs</h1>{call("Free 10-minute call")}</div>{questions(FAQ)}</section><div class="stone">{close_section()}</div>')
def linked(s):
    return escape(s).replace(EMAIL,f'<a href="mailto:{EMAIL}">{EMAIL}</a>').replace('adssettings.google.com','<a href="https://adssettings.google.com/">adssettings.google.com</a>').replace('www.facebook.com/privacy','<a href="https://www.facebook.com/privacy/">www.facebook.com/privacy</a>').replace('our Privacy Policy','our <a href="privacy-policy/">Privacy Policy</a>')
for route,rows,date in [('terms-and-conditions',TERMS,TERMS_DATE),('privacy-policy',PRIVACY,PRIVACY_DATE)]:
    copy=''.join(f'<h2>{escape(q)}</h2><p>{linked(a)}</p>' for q,a in rows)
    write(route,f'<article class="wrap legal space"><h1>{PAGES[route][0]}</h1><p>Updated {date}</p>{copy}</article>')
(OUT/'sitemap.xml').write_text('<?xml version="1.0" encoding="UTF-8"?>\n<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">\n'+''.join(f'<url><loc>{canonical(r)}</loc></url>\n' for r in PAGES)+'</urlset>\n')
for alias,target in [('faqs-1','faqs'),('book','appointments'),('store','appointments'),('contact','locations'),('instructors','therapists'),('membership-subscriptions','')]:
    (OUT/alias).mkdir(exist_ok=True)
    url='../'+(target+'/' if target else '')
    (OUT/alias/'index.html').write_text(f'<!doctype html><html lang="en"><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1"><meta name="robots" content="noindex,follow"><title>AIMS Sports Recovery</title><link rel="canonical" href="{canonical(target)}"><meta http-equiv="refresh" content="0; url={url}"><a href="{url}">Continue to AIMS</a></html>\n')

if args.production:
    (OUT/'robots.txt').write_text(f'User-agent: *\nAllow: /\nSitemap: {SITE}/sitemap.xml\n')
    # Only ship referenced assets. Build scripts and development files stay in the project.
    markup='\n'.join(path.read_text() for path in OUT.rglob('*.html'))
    files=set(re.findall(r'(?:href|src)="((?:vendor/)?[\w.-]+\.(?:css|js))\?',markup))
    styles='\n'.join((BASE/name).read_text() for name in files if name.endswith('.css'))
    files.update(re.findall(r'(?:img|videos|fonts)/[\w.-]+\.(?:webp|jpg|jpeg|png|svg|mp4|woff2)',markup+styles))
    for name in sorted(files):
        (OUT/name).parent.mkdir(exist_ok=True,parents=True)
        shutil.copyfile(BASE/name,OUT/name)
    print('Generated',len(PAGES),'indexable pages and',len(files),'web assets in',OUT)
