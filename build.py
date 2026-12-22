"""Generate the static pages. Run with python3 build.py from the project root."""
import json
from html import escape
from pathlib import Path
from urllib.parse import quote_plus
from content import FAQ, TERMS, TERMS_DATE, PRIVACY, PRIVACY_DATE

SITE = 'https://www.aimssportsrecovery.com'
BOOK = 'https://aimssportsrecovery.as.me/schedule/35fb547c'
CALL = 'https://calendly.com/oscar-olguin97/10min'
EMAIL = 'aims.sportsrecovery@outlook.com'
LOCATIONS = [('Elk Grove','10471 Grant Line Rd, Unit 170','95624','9162450495'),('Sacramento','1210 G St','95811','9169701327')]
PAGES = {
    '': ('AIMS Sports Recovery | Sports Massage in Elk Grove & Sacramento', 'Assessment-first sports massage and manual therapy. Book a 90-minute intro session for $150 in Elk Grove or Sacramento.'),
    'appointments': ('Book a session', 'Book a first visit or a return appointment with AIMS in Elk Grove or Sacramento, or schedule a free 10-minute call.'),
    'therapists': ('Our therapists', 'Meet Oscar Olguin, CJ and Rodrigo, the team behind AIMS Sports Recovery.'),
    'locations': ('Our locations', 'Find our Elk Grove and Sacramento studios, get directions, call the team and check hours.'),
    'faqs': ('Frequently asked questions', 'Learn about your first visit, session prices, payment options, preparation and recovery services.'),
    'terms-and-conditions': ('Terms and conditions', 'Terms for using the AIMS Sports Recovery site and services.'),
    'privacy-policy': ('Privacy policy', 'How AIMS Sports Recovery uses personal information and how to get in touch.'),
}
paths={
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
def button(label='Book a session',href='appointments',cls='',ic=''):
    return f'<a class="button {cls}" href="{href}">{icon(ic) if ic else ""}{label}</a>'
def call(label='Free 10-minute call'):
    return f'<a class="call" href="{CALL}">{icon("phone")}<span>{label}</span></a>'
def logo(color):
    return f'<a class="brand" href="./" aria-label="AIMS Sports Recovery home"><img src="img/logo-{color}.png" width="72" height="72" alt="AIMS Sports Recovery"></a>'
navlinks=[('./#process','How it works'),('./#pricing','Pricing'),('therapists','Therapists'),('locations','Locations'),('faqs','FAQs')]
def nav(route):
    links=''.join('<a href="'+h+'"'+(' aria-current="page"' if route==h else '')+'>'+label+'</a>' for h,label in navlinks)
    return f"""
<a class="skip" href="{route+'/' if route else './'}#content">Skip to content</a>
<div class="announce"><a href="appointments?visit=intro">First visit? Start with a 90-minute assessment + treatment. <strong>Book online.</strong></a></div>
<header class="header"><div class="wrap mast">
{logo("black")}
<nav id="navigation" aria-label="Main navigation">{links}</nav>
{button(ic="calendar")}
<button class="menu" aria-expanded="false" aria-label="Open menu" aria-controls="navigation"><span></span><span></span></button>
</div></header>"""
def address(i):
    name,st,z,n=LOCATIONS[i]
    return f'<div><h3><a href="locations#{name.lower().replace(" ","-")}">{name}</a></h3><p>{st}<br>{name}, CA {z}<br>{tel(n)}</p></div>'
footer=f"""
<footer class="dark"><div class="wrap">
<div class="footer-grid">{logo("white")}<div><h3>Explore</h3><a href="appointments">Appointments</a><a href="therapists">Therapists</a><a href="locations">Locations</a><a href="./#pricing">Pricing</a><a href="faqs">FAQs</a></div>
{address(0)}{address(1)}
<div><h3>Get in touch</h3><a href="mailto:{EMAIL}">{EMAIL}</a><a href="{CALL}">Free 10-minute call</a><a href="https://www.instagram.com/osc.olguin_5/">Instagram</a></div>
</div><div class="credits"><span>© AIMS Sports Recovery</span><a href="terms-and-conditions">Terms &amp; conditions</a><a href="privacy-policy">Privacy policy</a><a href="https://vessel-archive.com/" target="_blank" rel="noopener">Designed by Vessel Archive</a></div>
</div></footer>"""
def schema():
    org=SITE+'/#organization'
    items=[{'@type':'Organization','@id':org,'name':'AIMS Sports Recovery','url':SITE,'email':EMAIL,'logo':SITE+'/img/logo-black.png'}]
    for city,st,z,n in LOCATIONS:
        slug=city.lower().replace(' ','-')
        items.append({'@type':'LocalBusiness','@id':SITE+'/#'+slug,'url':SITE+'/locations#'+slug,'name':'AIMS Sports Recovery '+city,'parentOrganization':{'@id':org},'telephone':'+1'+n,'image':SITE+'/img/poster.webp','priceRange':'$125 - $175','address':{'@type':'PostalAddress','streetAddress':st,'addressLocality':city,'addressRegion':'CA','postalCode':z,'addressCountry':'US'},'openingHoursSpecification':[{'@type':'OpeningHoursSpecification','dayOfWeek':['Monday','Tuesday','Wednesday','Thursday','Friday'],'opens':'09:00','closes':'18:00'}],'makesOffer':[{'@type':'Offer','price':price,'priceCurrency':'USD','url':SITE+'/appointments','itemOffered':{'@type':'Service','name':name}} for name,price in [('90-minute Intro Session',150),('60-minute sports massage',125),('90-minute sports massage',175)]]})
    return json.dumps({'@context':'https://schema.org','@graph':items},indent=2)
def write(route,main):
    title,desc=PAGES[route]
    title=escape(title+(' | AIMS Sports Recovery' if route else ''))
    path=Path(route or '.')
    path.mkdir(exist_ok=True)
    html=f"""<!doctype html>
<html lang="en">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width,initial-scale=1">
<base href="{'../' if route else './'}">
<title>{title}</title>
<meta name="description" content="{escape(desc)}">
<meta name="robots" content="noindex,nofollow">
<meta name="theme-color" content="#0E3623">
<link rel="canonical" href="{SITE}/{route}">
<meta property="og:title" content="{title}">
<meta property="og:description" content="{escape(desc)}">
<meta property="og:image" content="{SITE}/img/poster.webp">
<meta property="og:url" content="{SITE}/{route}">
<meta property="og:type" content="website">
<link rel="icon" href="img/logo-black.png">
<link rel="preload" href="fonts/bebas-neue.woff2" as="font" type="font/woff2" crossorigin>
<link rel="preload" href="fonts/inter-var.woff2" as="font" type="font/woff2" crossorigin>
<link rel="stylesheet" href="styles.css?v=studio1">
<script defer src="studio.js?v=studio1"></script>
<script type="application/ld+json">{schema()}</script>
</head>
<body class="page-{route or 'home'}">
{nav(route)}
<main id="content">{main}</main>
{footer}
<dialog id="player" aria-label="AIMS video"><div class="watch"><a href="https://vimeo.com" target="_blank" rel="noopener">Watch on Vimeo</a><button aria-label="Close video">{icon('close')}</button></div><div class="screen"></div></dialog>
</body></html>"""
    (path/'index.html').write_text(html,encoding='utf-8')
def movie(num,label,alt,cls=''):
    return f'<a class="movie {cls}" data-film="{num}" href="https://vimeo.com/{num}" aria-label="{label}"><img loading="lazy" src="img/{num}.jpg" width="640" height="360" alt="{alt}"><span class="movie-control">{icon("play")}<span>{label}</span></span></a>'
def questions(faq):
    return '<div class="questions">'+''.join(f'<details><summary>{escape(q)}{icon("plus")}</summary><p>{escape(a)}</p></details>' for q,a in faq)+'</div>'
def close_section():
    return f"""<section class="closer wrap"><h2>Book your<br>intro session<span>.</span></h2>
    <div><p>Your first 90 minutes include a movement assessment and hands-on treatment for $150.</p>
    <div class="actions">{button("Book my first visit","appointments?visit=intro")}{call()}</div></div></section>"""
def rail():
    return f"""<div class="rail dark"><div class="wrap">
    <div>{icon("pin")}<div><h3><a href="locations#elk-grove">Elk Grove</a></h3>{tel(LOCATIONS[0][-1])}</div></div>
    <div>{icon("pin")}<div><h3><a href="locations#sacramento">Sacramento</a></h3>{tel(LOCATIONS[1][-1])}</div></div>
    <div>{icon("clock")}<div><h3>Studio hours</h3><p>Mon to Fri, 9am to 6pm</p></div></div>
    </div></div>"""

steps=[
 ('assessment','Movement assessment','We ask what brings you in, then watch you move. That could mean turning your neck, reaching overhead or doing a squat.','A therapist reviewing movement with a client'),
 ('hands','Custom bodywork','Your therapist uses what they learned to choose where to work and how much pressure to use. You can ask for adjustments at any time.','Hands-on massage during an AIMS session'),
 ('exercise','Corrective exercise','We practice a few movements together and show you how to fit them into your training or workday.','A client practicing a supported exercise in the studio')]
process=''.join(f"""<details name="process-steps" data-stage="{img}" {'open' if i==1 else ''}><summary><span class="step">{i:02}</span>{title}{icon('plus')}</summary><p>{copy}</p><img src="img/{img}.webp" loading="lazy" alt="{alt}"></details>""" for i,(img,title,copy,alt) in enumerate(steps,1))
intro=button('Book intro · $150','appointments?visit=intro','intro')
write('',f"""
<section class="hero wrap">
<div class="hero-copy">
<h1>Built to<br>move<span>.</span></h1>
<p>Sports massage and manual therapy in Elk Grove and Sacramento. We start with how you move, from long runs to long days at a desk.</p>
<div class="actions">{intro}{call()}</div>
</div>
<figure class="reel">
<video id="treatment" autoplay loop muted playsinline poster="img/poster.webp" preload="metadata" aria-label="Therapist guiding a stretch and performing hands-on bodywork at AIMS" src="videos/session.mp4"></video>
<button class="film-toggle" aria-label="Pause video" aria-controls="treatment">{icon("pause")}{icon("play")}</button>
</figure></section>
{rail()}
<section id="process" class="wrap space process">
<div class="process-copy"><h2>Inside your<br>first session<span>.</span></h2>
<div class="steps">{process}</div>
</div><figure class="process-frame"><img loading="lazy" src="img/assessment.webp" alt="{steps[0][3]}"></figure>
</section>
<section class="stories dark space" id="stories"><div class="wrap">
<h2>Hear from our clients<span>.</span></h2><div class="story-pair">
{movie(1202697843,'Watch the first client story','Client talking with an AIMS therapist')}
{movie(1213406676,'Watch the second client story','Client sharing her experience with AIMS','mono')}
</div></div></section>
<section class="reviews wrap" aria-labelledby="reviews-title">
<div class="reviews-head"><h2 id="reviews-title">Google reviews<span>.</span></h2><div class="review-fallback">
<a class="link" href="https://www.google.com/maps/search/?api=1&amp;query=AIMS+Sports+Recovery+Elk+Grove+CA">Elk Grove reviews</a>
<a class="link" href="https://www.google.com/maps/search/?api=1&amp;query=AIMS+Sports+Recovery+Sacramento+CA">Sacramento reviews</a></div></div>
<div class="elfsight-app-7a53d1b5-dc8c-4929-8df3-22d00d682f90" data-elfsight-app-lazy></div>
</section>
<section id="pricing" class="stone space"><div class="wrap split">
<div><h2>Session <br>pricing<span>.</span></h2><p>Pay per visit. No memberships.<br>We don’t bill insurance. HSA and FSA cards may be accepted.</p></div>
<div class="rates">
<div class="new-rate dark"><div><h3>Intro session</h3><strong>$150</strong></div><p>90 minutes for new clients. Your assessment, hands-on treatment and exercises are included.</p>
{button('Book intro session','appointments?visit=intro','light')}</div>
<div class="rate"><h3>Returning clients</h3>
<a href="appointments?visit=returning"><span>60 minutes</span><strong>$125</strong>{icon('chevron')}</a>
<a href="appointments?visit=returning"><span>90 minutes</span><strong>$175</strong>{icon('chevron')}</a></div>
</div></div></section>
<section class="wrap space help">
<div class="help-pic"><img loading="lazy" src="img/calf.webp" alt="AIMS therapist working on a client's lower leg in the Elk Grove studio"></div>
<div><h2>Who we help<span>.</span></h2>
<p>Runners, lifters, court and field athletes come in between training days. Desk workers, tradespeople, nurses and retail staff come in after hours at a screen or on their feet.</p>
<p>Recovering from an injury or surgery? Talk with us first about where you are in recovery and what your care team recommends.</p>
<details class="conditions" open><summary>Common concerns {icon('plus')}</summary>
<ul><li>Neck and shoulder tension</li><li>Low back pain</li><li>Hip tightness</li><li>Runner’s knee</li><li>Shin splints</li><li>Plantar fasciitis</li><li>Post-workout soreness</li><li>Limited range of motion</li></ul></details>
{call('Talk it through for free')}</div></section>
<section class="dark space"><div class="wrap split"><div><h2>Common <br>questions<span>.</span></h2><a class="link" href="faqs">View all FAQs</a></div>{questions(FAQ[:5])}</div></section>
{close_section()}""")
write('appointments',f"""
<section class="wrap booking space"><div class="book-view"><h1>Book a session<span>.</span></h1>
<div id="visit-choice">
<p>Is this your first visit to AIMS?</p>
<div class="choose">
<a href="appointments?visit=intro" data-choice="intro"><span><b>I’m new to AIMS</b>90-minute Intro Session · $150</span>{icon('chevron')}</a>
<a href="appointments?visit=returning" data-choice="returning"><span><b>I’m a returning client</b>60 or 90 minutes · From $125</span>{icon('chevron')}</a>
</div></div>
<div class="visit" id="intro" hidden>
<button class="back" data-choice="">{icon('chevron')} Change visit type</button>
<h2 tabindex="-1">Intro session</h2><strong>90 minutes · $150</strong>
<p>We’ll start with a movement assessment, then move into hands-on treatment and exercises you can take home.</p>
<p>Choose the Intro Session, your studio, therapist and time on our scheduling page.</p>
{button("Continue to booking",BOOK,"","calendar")}<a class="link team-link" href="therapists">Meet the therapists</a>
</div>
<div class="visit" id="returning" hidden>
<button class="back" data-choice="">{icon('chevron')} Change visit type</button>
<h2 tabindex="-1">Welcome back</h2><strong>60 minutes · $125 &nbsp; / &nbsp; 90 minutes · $175</strong>
<p>Choose your session length, studio, therapist and time on our scheduling page.</p>
{button("Continue to booking",BOOK,"","calendar")}
</div>
<noscript><p><a href="{BOOK}" class="link">Open appointment scheduler</a></p></noscript>
<div class="booking-help">Have questions? {call("Book a free 10-minute call")}</div>
</div><img class="booking-img" src="img/hands.webp" alt="A hands-on treatment at AIMS"></section>{rail()}
""")
people=[
 ('Oscar Olguin','Owner &amp; sports manual therapist','Oscar grew up playing several sports in Los Angeles. His interest in movement led him to kinesiology and then to Sacramento, where he worked with local gyms. He starts by getting to know how you use your body at work, at home and in training.','<img src="img/oscar.webp" alt="Oscar Olguin">'),
 ('CJ','Board Certified Athletic Trainer','CJ studied Health Science at Baylor University and earned her master’s in Athletic Training at the University of Texas at Arlington. She works with athletes of all ages and abilities, with a particular interest in corrective exercise.',movie(1216811318,'Meet CJ','CJ coaching an exercise','mono')),
 ('Rodrigo','Recovery specialist','As a former athlete, Rodrigo knows what it’s like to fit recovery around a demanding training schedule. He works with clients on the movements that matter to them, from getting back on the field to getting through a shift.',movie(1216811317,'Meet Rodrigo','Rodrigo at work','mono'))]
profiles=''.join(f"""<article class="profile"><div class="portrait">{pic}</div><div><h2>{name}</h2><strong>{role}</strong><p>{bio}</p>{button('Book a session')}</div></article>""" for name,role,bio,pic in people)
write('therapists',f"""<section class="wrap subpage"><h1>Meet the team<span>.</span></h1>{profiles}</section>{rail()}""")
def location(i):
    city,st,z,n=LOCATIONS[i]
    street=quote_plus(f'{st}, {city}, CA {z}')
    directions='https://www.google.com/maps/dir/?api=1&amp;destination='+street
    return f"""<article class="studio" id="{city.lower().replace(" ","-")}">
<div><h2>{city}</h2>
<p>{st}<br>{city}, CA {z}</p>
<p>{tel(n)}<br>Monday to Friday, 9am to 6pm</p>
{'<p>Cold plunge and infrared sauna available as add-ons.</p>' if i==0 else ''}
<div class="actions">{button('Get directions',directions,'','pin')}<a class="link" href="appointments">Book a session</a></div></div>
<iframe loading="lazy" title="Map of AIMS Sports Recovery in {city}" src="https://www.google.com/maps?q={street}&amp;output=embed" referrerpolicy="no-referrer-when-downgrade" allowfullscreen></iframe></article>"""
write('locations',f'<section class="wrap subpage"><h1>Our locations<span>.</span></h1>{location(0)}{location(1)}</section>')
write('faqs',f'<section class="wrap subpage split allfaq"><div><h1>FAQs<span>.</span></h1>{call("Book a free 10-minute call")}</div>{questions(FAQ)}</section><div class="stone">{close_section()}</div>')
def linked(s):
    return escape(s).replace(EMAIL,f'<a href="mailto:{EMAIL}">{EMAIL}</a>').replace('adssettings.google.com','<a href="https://adssettings.google.com/">adssettings.google.com</a>').replace('www.facebook.com/privacy','<a href="https://www.facebook.com/privacy/">www.facebook.com/privacy</a>').replace('our Privacy Policy','our <a href="privacy-policy">Privacy Policy</a>')
for route,rows,date in [('terms-and-conditions',TERMS,TERMS_DATE),('privacy-policy',PRIVACY,PRIVACY_DATE)]:
    copy=''.join(f'<h2>{escape(q)}</h2><p>{linked(a)}</p>' for q,a in rows)
    write(route,f'<article class="wrap legal space"><h1>{PAGES[route][0]}<span>.</span></h1><p>Updated {date}</p>{copy}</article>')
Path('sitemap.xml').write_text('<?xml version="1.0" encoding="UTF-8"?>\n<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">\n'+''.join(f'<url><loc>{SITE}/{r}</loc></url>\n' for r in PAGES)+'</urlset>\n')
for alias,target in [('faqs-1','faqs'),('book','appointments'),('store','appointments'),('contact','locations'),('instructors','therapists'),('membership-subscriptions','')]:
    Path(alias).mkdir(exist_ok=True)
    Path(alias,'index.html').write_text(f'<!doctype html><html lang="en"><meta charset="utf-8"><title>AIMS Sports Recovery</title><link rel="canonical" href="{SITE}/{target}"><meta http-equiv="refresh" content="0; url=../{target}"><a href="../{target}">Continue to AIMS</a></html>\n')

