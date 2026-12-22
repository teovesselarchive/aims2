"""Build the AIMS article index, excerpts, articles and references at publish time."""
import math
import re
from html import escape
from blog_compare import ARTICLES as comparison
from blog_everyday import ARTICLES as everyday
from blog_local import ARTICLES as local

from blog_visiting import ARTICLES as visiting
from blog_sport import ARTICLES as sport
from blog_care import ARTICLES as care

DATE = "2026-12-22"
POSTS = [comparison[0],everyday[1],local[0],comparison[1],everyday[0],local[1]] + visiting + sport + care
PHOTOS = [
 ('hands.webp','Two-handed pressure during a sports massage at AIMS','50% 51%'),
 ('neck-support.webp','Neck work in the Elk Grove studio','50% 79%'),
 ('listen.webp','Oscar discussing a session with a client','60% 48%'),
 ('studio-wide.webp','Rodrigo working on a client’s leg at AIMS','65% 57%'),
 ('consultation.webp','Oscar and a client talking about movement goals','49% 50%'),
 ('lift.webp','A therapist assessing a client’s shoulder movement','65% 39%'),
 ('neck-close.webp','A therapist supporting a client’s neck during massage','52% 52%'),
 ('pressure.webp','AIMS therapist applying pressure at the shoulder','56% 56%'),
 ('consult.webp','A client and therapist discussing the session in the studio','50% 48%'),
 ('exercise.webp','A client practicing a standing stretch beside the massage table','62% 47%'),
 ('calf.webp','A therapist working with a client’s lower leg in Elk Grove','50% 50%'),
 ('poster.webp','Oscar checking a client’s shoulder movement','53% 55%'),
 ('tool-glide.webp','A therapist treating a client’s upper back at AIMS','50% 55%'),
 ('scraping.webp','Instrument-assisted work on a client’s back','49% 61%'),
 ('tape.webp','A therapist applying sports tape to a client’s leg','50% 58%'),
 ('assessment.webp','Reviewing the assessment together at AIMS','48% 50%'),
 ('neck-stretch.webp','An assisted neck stretch in the Elk Grove studio','52% 79%'),
 ('hands.webp','A therapist using both hands during a massage','50% 47%')
]
TOPICS = {'Booking':(2,4,5,8,9), 'Training':(3,10,11,12,13),
          'Daily life':(1,14), 'Treatments':(0,6,7,15,16,17)}
ORDER = (0,10,14,2,7,11,9,15,1,3,8,12,16,4,13,17,5,6)
assert sorted(ORDER)==sorted(i for group in TOPICS.values() for i in group)==list(range(len(POSTS)))
assert len(POSTS)==len(PHOTOS)
for topic,indices in TOPICS.items():
    for i in indices:
        POSTS[i]['topic']=topic

POST_BY_PATH = {}
for p,(filename,alt,focus) in zip(POSTS,PHOTOS):
    p['path']='blog/'+p['slug']
    p['photo'],p['alt'],p['focus']=filename,alt,focus
    count=sum(len(para.split()) for _,paras in p['sections'] for para in paras)
    p['minutes']=max(1,math.ceil(count/200))
    POST_BY_PATH[p['path']]=p
INDEX = [POSTS[i] for i in ORDER]
META={'blog':('Sports Massage Blog','Find answers about sports massage in Sacramento and Elk Grove. Explore pricing, first visits, recovery after training and tightness from work.')}
META.update({route:(p['seo'],p['desc']) for route,p in POST_BY_PATH.items()})

def photo(post,priority=False,decorative=False):
    load='fetchpriority="high"' if priority else 'loading="lazy"'
    alt='' if decorative else escape(post['alt'])
    return f"""<img src="img/{post['photo']}" alt="{alt}" style="object-position:{post['focus']}" {load} decoding="async">"""

def card(post,tag='h2',priority=False):
    return f"""<a class="story-link" data-topic="{post['topic']}" href="{post['path']}/">
     <div class="story-crop">{photo(post,priority,True)}</div>
     <div><span class="story-kicker">{escape(post['category'])} <span>· {post['minutes']} min read</span></span>
     <{tag}>{escape(post['title'])}</{tag}></div></a>"""

def journal(icon):
    return f"""<section class="wrap journal" aria-labelledby="journal-title">
     <div class="journal-top"><h2 id="journal-title">From the blog</h2>
      <a class="link" href="blog/">All articles {icon('arrow')}</a></div>
     <div class="story-row">{''.join(card(p,'h3') for p in INDEX[:3])}</div>
    </section>"""

def inline(p,words):
    def link(match):
        n=int(match.group(1))
        assert 1<=n<=len(p['sources'])
        return f'<sup><a href="{p["path"]}/#source-{n}" aria-label="Source {n}">[{n}]</a></sup>'
    return re.sub(r'\[(\d+)\]',link,escape(words))

def article(p,intro,icon,button,book):
    paragraphs=[]
    for heading,paras in p['sections']:
        paragraphs.append(f'<h2>{escape(heading)}</h2>')
        paragraphs += [f'<p>{inline(p,s)}</p>' for s in paras]
    sources=''.join(f'<li id="source-{n}"><a href="{escape(url)}">{escape(credit)}</a></li>'
                    for n,(credit,url) in enumerate(p['sources'],1))
    idx=POSTS.index(p)
    # Cross-link the two closest topics for each article.
    related=[(6,7),(14,17),(8,4),(10,12),(9,7),(2,15),
             (0,7),(17,4),(2,5),(4,7),(3,12),(12,13),
             (11,3),(16,11),(1,4),(5,4),(13,0),(7,1)][idx]
    returning = idx==8
    return f"""<article class="post">
    <header class="post-title wrap">
     <a class="link journal-back" href="blog/">{icon('right')} Sports massage blog</a>
     <h1>{escape(p['title'])}</h1>
     <p class="post-byline">AIMS Sports Recovery <span>·</span> <time datetime="{DATE}">Dec 22, 2026</time> <span>· {p["minutes"]} min read</span></p>
    </header>
    <div class="wrap post-frame">{photo(p,True)}</div>
    <div class="post-copy wrap">
     <p class="post-lead">{inline(p,p['deck'])}</p>
     {''.join(paragraphs)}
     <aside class="post-book dark woven">
       <h2>{'Book a return visit' if returning else 'Book your first visit'}</h2>
       <p>{'60 minutes · $125<br>90 minutes · $175' if returning else '90 minutes · $150<br>Elk Grove or Sacramento'}</p>
       {button('See available times',book,'light') if returning else intro('Book my intro session','light')}
     </aside>
     <section class="post-sources" aria-label="References"><h2>Sources</h2><ol>{sources}</ol></section>
    </div>
    </article>
    <section class="wrap journal more-reading">
     <div class="journal-top"><h2>Keep reading</h2><a class="link" href="blog/">All articles {icon('arrow')}</a></div>
     <div class="story-row">{''.join(card(POSTS[i],'h3') for i in related)}</div>
    </section>"""

def render_blog(write, intro, icon, button, book):
    lead=INDEX[0]
    topics=['All topics',*TOPICS]
    filters=''.join(f'<button type="button" aria-pressed="{str(i==0).lower()}">{label}</button>' for i,label in enumerate(topics))
    options=''.join(f'<option>{label}</option>' for label in topics)
    write('blog',f"""<section class="wrap journal index-reading">
     <h1>Sports massage blog</h1>
     <div class="topics" hidden>
       <div role="group" aria-label="Filter articles by topic">{filters}</div>
       <select aria-label="Filter articles by topic">{options}</select>
       <span role="status">{len(POSTS)} articles</span>
     </div>
     <a class="feature-link story-link" data-topic="{lead['topic']}" href="{lead['path']}/">
      <div class="story-crop">{photo(lead,True,True)}</div>
      <div><span class="story-kicker">{escape(lead['category'])} <span>· {lead['minutes']} min read</span></span>
      <h2>{escape(lead['title'])}</h2><p>{escape(lead['deck'])}</p>
      <span class="link">Read article {icon('arrow')}</span></div>
     </a>
     <div class="story-row">{''.join(card(p) for p in INDEX[1:])}</div>
    </section>""")
    for path,p in POST_BY_PATH.items():
        write(path,article(p,intro,icon,button,book))
