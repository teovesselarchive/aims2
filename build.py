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
def button(label='Book a session',href='appointments',cls='',ic=''):
    return f'<a class="button {cls}" href="{href}">{icon(ic) if ic else ""}{label}</a>'
def call(label='Free 10-minute call'):
    return f'<a class="call" href="{CALL}">{icon("phone")}<span>{label}</span></a>'
def logo(color):
    return f'<a class="brand" href="./" aria-label="AIMS Sports Recovery home"><img src="img/logo-{color}.png" width="72" height="72" alt="AIMS Sports Recovery"></a>'
def liquid_button(label,href='appointments?visit=intro',cls=''):
    return f"""<a data-button-06 class="{cls}" href="{href}">
  <span class="surface" data-surface aria-hidden="true"></span>
  <span class="label">{label}</span>
  <span class="arrow" data-arrow aria-hidden="true">
    <svg viewBox="0 0 16 16" fill="none" focusable="false">
      <path d="M3 13 13 3M3 3h10v10"></path>
    </svg>
  </span>
</a>
"""
def glass(label,href):
    return f'<a class="button-05" href="{href}"><span class="glass" aria-hidden="true"></span><span class="content"><span class="copy">{label}</span></span></a>'
def nav(route):
    def menu_group(items,kind):
        return ''.join('<li><a href="'+h+'" data-nav-'+kind+'-word'+(' aria-current="page"' if route==h else '')+'><span class="word">'+label+'</span></a></li>' for h,label in items)
    pages = menu_group([('appointments','Book a session'),('./#process','Our process'),('./#pricing','Pricing'),('therapists','Therapists'),('locations','Locations'),('faqs','FAQs')],'page')
    secondary = menu_group([(CALL,'Free 10-minute call'),('https://www.instagram.com/osc.olguin_5/','Instagram')],'social')
    dock=Path('dock.html').read_text().format(pages=pages,secondary=secondary)
    action = '<a class="link" href="./">Back to home</a>' if route=='appointments' else liquid_button('Book intro · $150')
    cover='''<h1 class="headline" aria-label="AIMS Sports Recovery"><span class="lead"><span class="pulse">Aims</span> <span class="pulse">Sports</span></span> <span><span class="pulse">Recovery</span></span></h1>''' if not route else ''
    info=f"""<div class="cover-info">
      <div class="places">{icon('pin')}<a href="locations/#elk-grove">Elk Grove</a><span></span><a href="locations/#sacramento">Sacramento</a></div>
      <div>Sports massage &amp; manual therapy</div>
      {call('Free 10-minute call')}</div>""" if not route else ''
    return f"""
<a class="skip" href="{route+'/' if route else './'}#content">Skip to content</a>
<div class="announce"><a href="appointments?visit=intro">First visit? Start with a 90-minute assessment + treatment. <strong>Book online.</strong></a></div>
{cover}{info}
<header class="mast">
 <div class="liquid">
  <div class="identity">{logo('black')}<a href="./">AIMS Sports Recovery</a><button type="button" class="header-menu" aria-controls="navigation-03-panel" aria-expanded="false">Menu</button></div>
  <nav aria-label="Site"><a href="./#process">Our process</a><a href="./#pricing">Pricing</a><a href="therapists">Therapists</a><a href="locations">Locations</a><a href="faqs">FAQs</a></nav>
  {action}
 </div>
</header>
{dock}"""
def address(i):
    name,st,z,n=LOCATIONS[i]
    return f'<div><h3><a href="locations/#{name.lower().replace(" ","-")}">{name}</a></h3><p>{st}<br>{name}, CA {z}<br>{tel(n)}</p></div>'
footer=f"""
<footer class="dark"><div class="wrap">
<div class="footer-grid">{logo("white")}<div><h3>Explore</h3><a href="appointments">Appointments</a><a href="therapists">Therapists</a><a href="locations">Locations</a><a href="./#pricing">Pricing</a><a href="faqs">FAQs</a></div>
{address(0)}{address(1)}
<div><h3>Get in touch</h3><a href="mailto:{EMAIL}">{EMAIL}</a><a href="{CALL}">Free 10-minute call</a><a href="https://www.instagram.com/osc.olguin_5/">Instagram</a></div>
</div><div class="endmark" aria-hidden="true">AIMS SPORTS RECOVERY</div><div class="credits"><span>© AIMS Sports Recovery</span><a href="terms-and-conditions">Terms &amp; conditions</a><a href="privacy-policy">Privacy policy</a><a href="https://vessel-archive.com/" target="_blank" rel="noopener">Designed by Vessel Archive</a></div>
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
    css = ['styles','dock'] + (['film'] if not route else ['inside'] if route in ('therapists','locations','appointments') else [])
    js = ['studio','vendor/gsap.min','vendor/CustomEase.min','dock'] + (['vendor/ScrollTrigger.min','vendor/SplitText.min','film'] if not route else [])
    version='motion2'
    assets='\n'.join([f'<link rel="stylesheet" href="{src}.css?v={version}">' for src in css] + [f'<script defer src="{src}.js?v={version}"></script>' for src in js])
    html=f"""<!doctype html>
<html lang="en" data-diagonal-transition>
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
{assets}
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
    return f"""<section class="closer"><div class="wrap">
    <h2>Book your<br>first visit</h2><div><p>A movement assessment, hands-on treatment and exercises to take home.</p>
    <div class="actions">{liquid_button("90 min · $150")}{call()}</div></div>
    </div></section>"""

steps=[
 ('assessment','Movement assessment','Show us the movement that bothers you, whether it’s a deep squat or turning your head to check a blind spot. We’ll look at how you move and decide where to start.','Oscar and a client reviewing her movement assessment'),
 ('hands','Custom bodywork','Your therapist works on the areas you identified together. Tell us how the pressure feels so we can adjust as we go.','A therapist using both hands to apply pressure'),
 ('exercise','Corrective exercise','Try the movement again. We’ll practice a few exercises with you and talk through when to use them during your workday or training.','A client practicing a supported exercise in the studio')]
panels=''.join(f"""
<article class="step" id="step-{i}">
  <figure><img src="img/{img}.webp" alt="{alt}" loading="lazy"></figure>
  <div class="step-copy"><span class="counter">0{i} <i></i> 03</span><h3>{title}</h3><p>{copy}</p></div>
</article>""" for i,(img,title,copy,alt) in enumerate(steps,1))
def price(kind,service,length,cost,slug):
    return f"""<a class="price" href="appointments?visit={slug}">
    <span>{kind}</span><h3>{service}</h3><span>{length} min</span><strong>${cost}</strong>{icon("arrow")}</a>"""

write('',f"""
<section data-expand-scroll aria-label="Sports massage and manual therapy at AIMS">
  <div class="stage">
    <div class="row">
      <div class="side">
        <div class="photo" data-rise>
          <img src="img/studio-treatment.jpg" alt="Hands-on treatment in the studio" width="724" height="1086" decoding="async">
        </div>
      </div>
      <div class="center" data-center>
        <video data-picture id="treatment" muted loop playsinline preload="metadata" poster="img/poster.webp" src="videos/session.mp4" aria-label="AIMS therapist guiding a stretch and performing sports massage"></video>
        <div class="shade" data-shade></div>
      </div>
      <div class="side">
        <div class="photo" data-rise>
          <img src="img/exercise.webp" alt="Client checking her range of motion" decoding="async">
        </div>
      </div>
    </div>
    <div class="copy">
      <h2 data-text>What feels tight after a long run?</h2>
      <p data-text>How about after a day at your desk?</p>
    </div>
    <button class="film-toggle paused" aria-controls="treatment" aria-label="Play video">{icon('pause')}{icon('play')}</button>
  </div>
</section>

<section id="process" class="dark process">
 <div class="wrap">
  <div class="process-head"><h2>Your first<br>90 minutes</h2>
   <div><p>We start with an assessment. What we see shapes the rest of your session.</p>{liquid_button('Book intro · $150',cls='light')}</div>
  </div>
  <div class="session" role="region" aria-label="Inside an intro session">
   <div class="sequence">{panels}</div>
   <div class="step-controls" hidden><button aria-label="Previous step">{icon('right')}</button><button aria-label="Next step">{icon('right')}</button></div>
   <div class="sr-only" role="status" aria-live="polite"></div>
  </div>
 </div>
</section>
<section id="pricing" class="wrap space">
 <div class="section-head"><h2>Session pricing</h2><p>Pay per visit. No memberships.</p></div>
 <div class="prices">
 {price('New clients','Intro session',90,150,'intro')}
 {price('Returning clients','Sports massage',60,125,'returning')}
 {price('Returning clients','Sports massage',90,175,'returning')}
 </div>
 <div class="payment"><p>We don’t bill insurance. HSA and FSA cards may be accepted.</p>{call('Questions? Book a free call')}</div>
</section>
<section class="help stone" data-st-01="parallax" data-st-y="180" data-st-opacity="0.18" data-st-overlay="#0E3623">
 <div class="photo-team"><img loading="lazy" src="img/calf.webp" alt="AIMS therapist working on a client’s lower leg in the Elk Grove studio">{glass('Meet the therapists','therapists')}</div>
 <div class="help-copy">
 <h2>Who we help</h2>
 <p>For runners, lifters and court or field athletes, we look at the movements you repeat in training. For desk workers, we look at what happens after hours at a screen.</p>
 <p>On your feet all day in healthcare, retail or the trades? Tell us what feels different by the end of a shift.</p>
 <p>After an injury or surgery, we’ll talk through your care team’s guidance before you book.</p>
 <h3>Common concerns</h3>
 <ul><li>Neck and shoulder tension</li><li>Low back pain</li><li>Hip tightness</li><li>Runner’s knee</li><li>Shin splints</li><li>Plantar fasciitis</li><li>Post-workout soreness</li><li>Limited range of motion</li></ul>
 </div>
</section>
<section class="stories space" id="stories">
 <div class="wrap"><div class="section-head"><h2>Client stories</h2> </div>
 <div class="story-pair">
 {movie(1202697843,'Watch story 01','A client talking with her AIMS therapist')}
 {movie(1213406676,'Watch story 02','A client sharing her experience with AIMS','mono')}
 </div></div>
</section>
<section class="reviews wrap" aria-labelledby="reviews-title">
 <div class="section-head"><h2 id="reviews-title">Google reviews</h2><div class="review-fallback">
 <a class="link" href="https://www.google.com/maps/search/?api=1&amp;query=AIMS+Sports+Recovery+Elk+Grove+CA">Elk Grove reviews</a>
 <a class="link" href="https://www.google.com/maps/search/?api=1&amp;query=AIMS+Sports+Recovery+Sacramento+CA">Sacramento reviews</a></div></div>
 <div class="elfsight-app-7a53d1b5-dc8c-4929-8df3-22d00d682f90" data-elfsight-app-lazy></div>
</section>
<section class="dark space"><div class="wrap split"><div><h2>Common<br>questions</h2><a class="link" href="faqs">View all FAQs {icon('arrow')}</a></div>{questions(FAQ[:5])}</div></section>
{close_section()}""")

from inside import render_inside
render_inside(write, button, call, movie, icon, tel, LOCATIONS, BOOK)
write('faqs',f'<section class="wrap subpage split allfaq"><div><h1>FAQs</h1>{call("Book a free 10-minute call")}</div>{questions(FAQ)}</section><div class="stone">{close_section()}</div>')
def linked(s):
    return escape(s).replace(EMAIL,f'<a href="mailto:{EMAIL}">{EMAIL}</a>').replace('adssettings.google.com','<a href="https://adssettings.google.com/">adssettings.google.com</a>').replace('www.facebook.com/privacy','<a href="https://www.facebook.com/privacy/">www.facebook.com/privacy</a>').replace('our Privacy Policy','our <a href="privacy-policy">Privacy Policy</a>')
for route,rows,date in [('terms-and-conditions',TERMS,TERMS_DATE),('privacy-policy',PRIVACY,PRIVACY_DATE)]:
    copy=''.join(f'<h2>{escape(q)}</h2><p>{linked(a)}</p>' for q,a in rows)
    write(route,f'<article class="wrap legal space"><h1>{PAGES[route][0]}</h1><p>Updated {date}</p>{copy}</article>')
Path('sitemap.xml').write_text('<?xml version="1.0" encoding="UTF-8"?>\n<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">\n'+''.join(f'<url><loc>{SITE}/{r}</loc></url>\n' for r in PAGES)+'</urlset>\n')
for alias,target in [('faqs-1','faqs'),('book','appointments'),('store','appointments'),('contact','locations'),('instructors','therapists'),('membership-subscriptions','')]:
    Path(alias).mkdir(exist_ok=True)
    Path(alias,'index.html').write_text(f'<!doctype html><html lang="en"><meta charset="utf-8"><title>AIMS Sports Recovery</title><link rel="canonical" href="{SITE}/{target}"><meta http-equiv="refresh" content="0; url=../{target}"><a href="../{target}">Continue to AIMS</a></html>\n')

