"""Build the AIMS article index, excerpts, articles and references at publish time."""
import math
import re
from html import escape
from blog_compare import ARTICLES as comparison
from blog_everyday import ARTICLES as everyday
from blog_local import ARTICLES as local

DATE = "2026-12-22"
POSTS = [comparison[0],everyday[1],local[0],comparison[1],everyday[0],local[1]]
PHOTOS = [
 ('scraping.webp','A therapist using a smooth instrument during treatment','50% 70%'),
 ('neck-support.webp','Neck work in the Elk Grove studio','50% 79%'),
 ('listen.webp','Oscar discussing a session with a client','60% 48%'),
 ('studio-wide.webp','Rodrigo working on a client’s leg at AIMS','65% 57%'),
 ('consultation.webp','Oscar and a client talking about movement goals','49% 50%'),
 ('lift.webp','A therapist assessing a client’s shoulder movement','65% 39%')
]
POST_BY_PATH = {}
for p,(filename,alt,focus) in zip(POSTS,PHOTOS):
    p['path']='blog/'+p['slug']
    p['photo'],p['alt'],p['focus']=filename,alt,focus
    count=sum(len(para.split()) for _,paras in p['sections'] for para in paras)
    p['minutes']=max(1,math.ceil(count/200))
    POST_BY_PATH[p['path']]=p
META={'blog':('Sports Massage Blog','Explore sports massage in Elk Grove and Sacramento, from session pricing and what to expect to race-day timing and neck tension at your desk.')}
META.update({route:(p['seo'],p['desc']) for route,p in POST_BY_PATH.items()})

def photo(post,priority=False,decorative=False):
    load='fetchpriority="high"' if priority else 'loading="lazy"'
    alt='' if decorative else escape(post['alt'])
    return f"""<img src="img/{post['photo']}" alt="{alt}" style="object-position:{post['focus']}" {load} decoding="async">"""

def card(post,tag='h2',priority=False):
    return f"""<a class="story-link" href="{post['path']}/">
     <div class="story-crop">{photo(post,priority,True)}</div>
     <div><span class="story-kicker">{escape(post['category'])} <span>· {post['minutes']} min read</span></span>
     <{tag}>{escape(post['title'])}</{tag}></div></a>"""

def journal(icon):
    return f"""<section class="wrap journal" aria-labelledby="journal-title">
     <div class="journal-top"><h2 id="journal-title">From the blog</h2>
      <a class="link" href="blog/">All articles {icon('arrow')}</a></div>
     <div class="story-row">{''.join(card(p,'h3') for p in POSTS[:3])}</div>
    </section>"""

def inline(p,words):
    def link(match):
        n=int(match.group(1))
        assert 1<=n<=len(p['sources'])
        return f'<sup><a href="{p["path"]}/#source-{n}" aria-label="Source {n}">[{n}]</a></sup>'
    return re.sub(r'\[(\d+)\]',link,escape(words))

def article(p,intro,icon):
    paragraphs=[]
    for heading,paras in p['sections']:
        paragraphs.append(f'<h2>{escape(heading)}</h2>')
        paragraphs += [f'<p>{inline(p,s)}</p>' for s in paras]
    sources=''.join(f'<li id="source-{n}"><a href="{escape(url)}">{escape(credit)}</a></li>'
                    for n,(credit,url) in enumerate(p['sources'],1))
    idx=POSTS.index(p)
    # Cross-link the two closest topics for each article.
    related=[(4,0,5,0,2,4)[idx],(2,4,4,1,5,0)[idx]]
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
       <h2>Book your first visit</h2>
       <p>90 minutes · $150<br>Elk Grove or Sacramento</p>
       {intro('Book my intro session','light')}
     </aside>
     <section class="post-sources" aria-label="References"><h2>Sources</h2><ol>{sources}</ol></section>
    </div>
    </article>
    <section class="wrap journal more-reading">
     <div class="journal-top"><h2>Keep reading</h2><a class="link" href="blog/">All articles {icon('arrow')}</a></div>
     <div class="story-row">{''.join(card(POSTS[i],'h3') for i in related)}</div>
    </section>"""

def render_blog(write, intro, icon):
    lead=POSTS[0]
    write('blog',f"""<section class="wrap journal index-reading">
     <h1>Sports massage blog</h1>
     <a class="feature-link story-link" href="{lead['path']}/">
      <div class="story-crop">{photo(lead,True,True)}</div>
      <div><span class="story-kicker">{escape(lead['category'])} <span>· {lead['minutes']} min read</span></span>
      <h2>{escape(lead['title'])}</h2><p>{escape(lead['deck'])}</p>
      <span class="link">Read article {icon('arrow')}</span></div>
     </a>
     <div class="story-row">{''.join(card(p) for p in POSTS[1:])}</div>
    </section>""")
    for path,p in POST_BY_PATH.items():
        write(path,article(p,intro,icon))
