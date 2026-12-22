"""Generate the static pages. Run with python3 build.py from the project root."""
import json
from html import escape
from pathlib import Path
from urllib.parse import quote_plus
from visits import render_visits, quick_visit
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
def button(label='Book a session',href='appointments/',cls='',ic=''):
    return f'''<a class="button-04 button-01 {cls}" href="{href}">
      <span class="button-label" data-btn-01="stagger">{label}</span>{icon(ic) if ic else ""}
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
# Treatments listed by AIMS. The studio selects them as part of a visit.
TREATMENTS=[
  ('deep-tissue','Deep tissue','Your therapist uses slow, sustained pressure on specific muscles. You can ask for more or less pressure at any time.'),
  ('art','Active release (ART)','Your therapist keeps contact with a spot while you move through a specific range of motion.'),
  ('trigger-point','Trigger point work','You identify a tender spot together. Your therapist applies focused pressure and checks in with you as you move.'),
  ('stretch','Stretching','Your therapist guides you through a stretch and shows you how to repeat it between visits.'),
  ('iastm','IASTM','Instrument-assisted soft tissue mobilization uses a smooth handheld tool to apply pressure along a muscle or tendon.'),
  ('taping','Kinesio taping','Your therapist places flexible tape across an area so you can move with it on.'),
  ('boots','Compression boots','Inflatable sleeves apply and release pressure in sections along your legs while you rest.'),
  ('percussion','Hypervolt+','Your therapist uses a handheld percussion device to apply quick pulses to a specific muscle.'),
  ('tens','TENS unit','Small pads on the skin deliver gentle electrical pulses. Your therapist adjusts the intensity with you.'),
  ('plunge','Cold plunge','At the Elk Grove studio, you can add a cold water immersion session for an additional charge.'),
  ('sauna','Infrared sauna','At the Elk Grove studio, you can add time in the infrared sauna for an additional charge.'),
]
def treatment_guide():
    options=''.join(f'<a href="#tech-{key}" data-method="{key}" aria-controls="tech-{key}">{escape(label)}</a>' for key,label,_ in TREATMENTS)
    descriptions=''.join(f'<div class="method-note" id="tech-{key}"><h3>{escape(label)}</h3><p>{escape(detail)}</p></div>' for key,label,detail in TREATMENTS)
    return f"""<section class="methods dark" id="treatments" aria-labelledby="treatment-title">
      <div class="wrap"><div class="rule"></div>
        <div class="method-intro"><h2 id="treatment-title">Techniques &amp; tools</h2>
        <p>Your therapist chooses techniques after your assessment. Cold plunge and infrared sauna are paid extras in Elk Grove.</p></div>
        <div class="method-body">
          <nav class="method-index" aria-label="Explore treatments">{options}</nav>
          <div class="notes" aria-live="polite" aria-atomic="true">{descriptions}</div>
        </div>
      </div></section>"""
def announcement():
    def items(a,b):
        return ''.join(f'<a class="service" href="./#tech-{key}">{escape(name)}</a>' for key,name,_ in TREATMENTS[a:b])
    return f"""
<div class="announce" role="region" aria-label="Treatments, studio news and client reviews">
 <div class="ribbon-window"><div class="ribbon">
 <div class="ribbon-part">
   {items(0,3)}
   <a href="./#stories">{STARS} <b data-score>4.9 on Google</b> <span data-count>48 reviews</span></a>
   {items(3,6)}
   <a href="./#stories"><q>{REVIEWS[0][1]}</q> <b>Juliet H.</b></a>
   {items(6,9)}
   <a href="appointments/?visit=intro">First visit? Start with a 90-minute assessment + treatment. <strong>Book online.</strong></a>
   <a class="service" href="./#tech-plunge">Cold plunge <span>Elk Grove add-on</span></a>
   <a class="service" href="./#tech-sauna">Infrared sauna <span>Elk Grove add-on</span></a>
   <a href="./#stories"><q>{REVIEWS[1][1]}</q> <b>Trinity N.</b></a>
 </div>
 </div></div>
 <button type="button" class="ribbon-control" aria-label="Pause announcements">{icon('pause')}{icon('play')}</button>
</div>"""
def nav(route):
    def menu_group(items,kind):
        return ''.join('<li><a href="'+h+'" data-nav-'+kind+'-word'+(' aria-current="page"' if route+'/'==h else '')+'><span class="word">'+label+'</span></a></li>' for h,label in items)
    pages = menu_group([('./#stories','Reviews'),('./#process','Our process'),('./#pricing','Pricing'),('therapists/','Therapists'),('locations/','Locations'),('faqs/','FAQs')],'page')
    secondary = menu_group([(CALL,'Free 10-minute call'),('https://www.instagram.com/osc.olguin_5/','Instagram')],'social')
    dock=Path('dock.html').read_text().format(pages=pages,secondary=secondary)
    action = '<a class="link" href="./">Home</a>' if route=='appointments' else button('Book now','appointments/','compact')
    return f"""
<a class="skip" href="{route+'/' if route else './'}#content">Skip to content</a>
{announcement()}
<header class="mast">
 <div class="liquid" data-persistent-header>
  {logo('black')}
  <nav aria-label="Site"><a href="./#stories">Reviews</a><a href="./#process">Our process</a><a href="./#pricing">Pricing</a><a href="therapists/">Therapists</a><a href="locations/">Locations</a><a href="faqs/">FAQs</a></nav>
  <div class="nav-actions">{action}<button type="button" class="header-menu" aria-controls="navigation-03-panel" aria-expanded="false">Menu</button></div>
 </div>
</header>
{dock}
{quick_visit(icon,call) if route!='appointments' else ''}"""
def address(i):
    name,st,z,n=LOCATIONS[i]
    return f'<div><h3><a href="locations/#{name.lower().replace(" ","-")}">{name}</a></h3><p>{st}<br>{name}, CA {z}<br>{tel(n)}</p></div>'
footer=f"""
<footer class="dark"><div class="wrap">
<div class="footer-grid">{logo("white")}<div><h3>Explore</h3><a href="appointments/">Appointments</a><a href="therapists/">Therapists</a><a href="locations/">Locations</a><a href="./#pricing">Pricing</a><a href="faqs/">FAQs</a></div>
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
    css = ['styles','dock']
    js = ['studio','vendor/gsap.min','vendor/CustomEase.min','dock']
    if not route:
        css+=['film']
        js+=['vendor/ScrollTrigger.min','vendor/SplitText.min','film']
    elif route=='appointments':
        css+=['visits']
        js+=['visits']
    elif route in ('locations','therapists'):
        css+=['inside']
    if route in ('','appointments','therapists'):
        css+=['player']
        js+=['player']
    version='motion2'
    assets='\n'.join([f'<link rel="stylesheet" href="{src}.css?v={version}">' for src in css] + [f'<script defer src="{src}.js?v={version}"></script>' for src in js])
    html=f"""<!doctype html>
<html lang="en" data-fade-transition>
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
<dialog id="player" aria-label="AIMS video"></dialog>
</body></html>"""
    # In-page anchors must preserve the current query (including preview links).
    if not route:
        html=html.replace('<base href="./">','').replace('href="./#','href="#')
    (path/'index.html').write_text(html,encoding='utf-8')
def movie(num,label,alt,cls=''):
    return f'''<button type="button" class="movie {cls}" data-film="{num}" aria-label="{label}">
    <img loading="lazy" src="img/{num}.jpg" width="640" height="360" alt="{alt}">
    <span class="play-disc">{icon("play")}</span></button>'''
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
    return f"""<section class="closer"><div class="wrap">
    <h2>Let’s talk about<br>your first visit.</h2><div><p>Tell us what’s bothering you on a free 10-minute call, or book your assessment and treatment in one visit.</p>
    <div class="actions">{intro('Book intro · $150')}{call()}</div></div>
    </div></section>"""

def case_photo(n):
    if n==0:
        return '<img class="interview-a" src="img/1202697843.jpg" alt="" width="640" height="360" loading="lazy">'
    # The existing cover includes oversized yellow lettering across the wall.
    # Crop to the interview portrait, following the subject's silhouette at the top.
    return """<svg class="interview-b" viewBox="205 0 288 360" preserveAspectRatio="xMidYMid slice" aria-hidden="true">
      <defs><clipPath id="portrait-crop"><path d="M0 156 H280 Q283 152 292 151 Q290 130 302 112 L312 101 L321 93 L324 78 Q320 58 331 46 Q344 32 362 32 Q383 34 399 52 L402 79 L421 108 Q437 122 427 151 L425 159 Q433 177 416 199 L408 203 L407 237 L451 253 L479 268 L509 274 L542 357 L550 360 H0 Z"/></clipPath>
      <linearGradient id="wall"><stop stop-color="#103f54"/><stop offset="1" stop-color="#0c354b"/></linearGradient></defs>
      <rect x="205" width="288" height="360" fill="url(#wall)"/>
      <image href="img/1213406676.jpg" width="640" height="360" clip-path="url(#portrait-crop)"/>
    </svg>"""
def interview(n,num):
    return f"""<button class="interview" type="button" data-film="{num}" aria-label="Play client interview {n+1}">
    <span class="interview-art">{case_photo(n)}</span>
    <span class="play-disc">{icon('play')}</span>
    </button>"""
quotes=''.join(f"""<figure class="quote" {'hidden' if i else ''}>
  <blockquote>“{escape(q)}”</blockquote>
  <figcaption>{escape(name)} <span>Google review</span></figcaption></figure>""" for i,(name,q) in enumerate(REVIEWS))

steps=[
 ('assessment','Movement assessment','We’ll ask what you want to get back to, then watch you move. Show us the squat, stride or turn of the head that’s giving you trouble.','Oscar reviewing a movement assessment with a client'),
 ('hands','Hands-on treatment','Your therapist uses what you found together to choose where to work. You set the pace and tell us how the pressure feels.','A therapist applying pressure during a session'),
 ('exercise','Corrective exercise','Try the movement again. We’ll practice exercises you can work into a training session or a break at your desk.','A client practicing a supported exercise in the studio')]
panels=''.join(f"""<details class="step" name="care" data-step="{i}" {'open' if i==0 else ''}>
<summary><span class="num">0{i+1}</span><span>{title}</span>{icon('plus')}</summary>
<p>{copy}</p></details>""" for i,(source,title,copy,alt) in enumerate(steps))
pictures=''.join(f'<img loading="lazy" src="img/{source}.webp" alt="{alt}" data-picture="{i}" class="{"current" if i==0 else ""}" aria-hidden="{"false" if i==0 else "true"}">' for i,(source,_,_,alt) in enumerate(steps))
write('',f"""
<section data-st-01="parallax" data-st-y="155" class="opening" aria-labelledby="studio-title">
 <video id="treatment" muted loop playsinline preload="metadata" poster="img/poster.webp" src="videos/session.mp4" aria-label="Sports massage and mobility work at AIMS"></video>
 <div class="hero-body">
  <h1 id="studio-title"><span>Sports massage</span> <span>&amp; manual therapy</span></h1>
  <p>We assess how you move, then tailor the treatment to you.</p>
  <div class="actions">{intro('Book 90-min intro · $150','light')}{call('Free 10-min call')}</div>
 </div>
 <div class="film-foot">
  <div class="film-places">{icon('pin')}<a href="locations/#elk-grove">Elk Grove</a><span></span><a href="locations/#sacramento">Sacramento</a></div>
  <div class="film-tools">
   <span class="timeline" aria-hidden="true"><span></span></span>
   <button class="film-toggle paused" aria-controls="treatment" aria-label="Play video">{icon('pause')}{icon('play')}</button>
  </div>
 </div>
</section>

<section id="stories" class="proof" aria-label="Clients at AIMS"><div class="wrap">
 <div class="proof-title">
   <h2 id="reviews-title">In their words</h2>
   <button class="score" data-all-reviews>{STARS}<span data-score>4.9 on Google</span><span data-count>48 reviews</span>{icon('arrow')}</button>
 </div>
 <div class="social-proof">
   <div class="voices" aria-label="Client interviews">{interview(0,1202697843)}{interview(1,1213406676)}</div>
   <div class="reviews" aria-label="Featured Google reviews" aria-roledescription="carousel" role="region">
    <div class="quotes" aria-live="polite">{quotes}</div>
    <div class="quote-tools"><div class="turn"><button aria-label="Previous review">{icon('right')}</button><button aria-label="Next review">{icon('right')}</button></div>
    <span class="progress"><span class="counter">01</span><i></i>0{len(REVIEWS)}</span>
    <button class="under" data-all-reviews>Read more reviews</button></div>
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
<section class="dark process" id="process">
 <div class="wrap">
  <figure class="sequence">{pictures}</figure>
  <div class="first">
   <h2>Your first <br>90 minutes</h2>
   <p>One visit, from the first movement check to the exercises you take home.</p>
   <div class="steps">{panels}</div>
   <div class="actions">{intro('Book your first visit · $150','mint')}</div>
  </div>
 </div>
</section>
{treatment_guide()}
<section class="wrap help" data-st-01="parallax" data-st-y="106">
 <div class="help-copy">
  <h2>What brings <br>you in?</h2>
  <div class="concerns">
   <details name="goal" open><summary>Training or competition {icon("plus")}</summary><p>Runners, lifters and court or field athletes bring us sore muscles, tight hips, runner’s knee and shin splints. We’ll look at the movements you repeat in training.</p></details>
   <details name="goal"><summary>Long hours at a desk {icon("plus")}</summary><p>Maybe it’s neck tension when you turn to the second monitor, or a stiff lower back when you get up. Tell us when you notice it and show us how you sit and move.</p></details>
   <details name="goal"><summary>Long shifts on my feet {icon("plus")}</summary><p>In healthcare, retail or the trades, you might spend a shift lifting, standing or walking on concrete. We’ll talk about sore shoulders, tired legs or heel pain such as plantar fasciitis.</p></details>
   <details name="goal"><summary>Returning after injury or surgery {icon("plus")}</summary><p>If you’re working on range of motion after an injury or surgery, start with a call. We’ll discuss your care team’s guidance and whether a session makes sense for you.</p></details>
  </div>
  {call("Talk it over in a free 10-minute call")}
 </div>
 <div class="photo-team"><img loading="lazy" src="img/calf.webp" alt="An AIMS therapist working on a client’s calf in the Elk Grove studio">
 {button('Meet the therapists','therapists/','light')}</div>
</section>
<section id="pricing" class="space" aria-labelledby="rates-title"><div class="wrap">
 <div class="section-head"><h2 id="rates-title">Session pricing</h2><p>Pay per visit. No memberships.</p></div>
 <div class="rate-sheet">
  <article class="rate new-rate dark">
   <h3>First visit</h3>
   <p>Start with an assessment, hands-on treatment and exercises to take home.</p>
   <div class="rate-amount"><strong>$150</strong><span>90 minutes</span></div>
   <div class="rule"></div>
   <div class="booking-line">{intro('Book my intro session','light')}</div>
  </article>
  <article class="rate return-rate">
   <h3>Return visit</h3>
   <p>Choose 60 minutes for $125 or 90 minutes for $175. We’ll pick up where you left off.</p>
   <div class="rate-amount" aria-live="polite" aria-atomic="true">
    <strong data-total>$125</strong><span data-duration>60 minutes</span>
   </div>
   <div class="rule"></div>
   <div class="booking-line">
    <div class="duration" role="group" aria-label="Return session length">
     <button type="button" aria-pressed="true" data-length="60" data-amount="125">60 min</button>
     <button type="button" aria-pressed="false" data-length="90" data-amount="175">90 min</button>
    </div>
    {button("Book return visit","appointments/?visit=returning&amp;minutes=60")}
   </div>
   <noscript><a class="link" href="appointments/?visit=returning&amp;minutes=90">90 minutes · $175</a></noscript>
  </article>
 </div>
 <div class="payment"><p>We don’t bill insurance. HSA and FSA cards may be accepted.</p>{call('Questions? Book a free call')}</div>
</div></section>
<section class="dark space" id="faq"><div class="wrap split"><div class="faq-heading"><h2>Common<br>questions</h2><a class="link" href="faqs/">View all FAQs {icon('arrow')}</a></div>{questions(FAQ[:5])}</div></section>
{close_section()}""")
render_visits(write, button, call, icon, tel, LOCATIONS, BOOK, CALL)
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

