"""Validate the preview and a freshly generated production build. Python standard library only."""
from pathlib import Path
from html.parser import HTMLParser
from urllib.parse import urljoin, urlsplit, parse_qs
import hashlib
import json
import re
import subprocess
import sys
import tempfile
import xml.etree.ElementTree as ET
from blog import POSTS

ROOT=Path(__file__).resolve().parent
SITE="https://www.aimssportsrecovery.com/"
class Checks(HTMLParser):
    def __init__(self,path):
        super().__init__()
        self.tags=[]
        self.html=path.read_text(encoding="utf-8")
        self.feed(self.html)

    def handle_starttag(self,tag,attrs):
        self.tags.append((tag,dict(attrs)))

    def find(self,tag,**attrs):
        return [a for n,a in self.tags if n==tag and all(a.get(k)==v for k,v in attrs.items())]

    def one(self,tag,**attrs):
        hits=self.find(tag,**attrs)
        assert len(hits)==1,(tag,attrs,hits)
        return hits[0]

def check(folder,live):
    urls=[n.text for n in ET.parse(folder/'sitemap.xml').iter('{http://www.sitemaps.org/schemas/sitemap/0.9}loc')]
    assert len(set(urls))==len(urls)==8+len(POSTS)+len(__import__("local_pages").META)
    if live:
        assert SITE+'sitemap.xml' in (folder/'robots.txt').read_text()
        assert not list(folder.rglob('*.py'))
        assert (folder/'404.html').exists() and '/home / 301!' in (folder/'_redirects').read_text()
        assert '/services /treatments/ 301!' in (folder/'_redirects').read_text()
        headers=json.loads((folder/'vercel.json').read_text())['headers']
        policies={r['source']:r['headers'][0]['value'] for r in headers}
        assert policies['/']=='public, max-age=0, must-revalidate'
        assert policies['/robots.txt']==policies['/sitemap.xml']==policies['/']
        raw=(folder/'_headers').read_text()
        for asset in folder.rglob('*'):
            if asset.is_file() and asset.suffix in ('.css','.js','.webp','.jpg','.jpeg','.svg','.png','.mp4','.woff2'):
                url='/'+str(asset.relative_to(folder))
                assert policies[url].startswith('public, max-age=604800'),url
                assert f'{url}\n  Cache-Control: {policies[url]}\n' in raw,url

    articles=0
    titles=set()
    descriptions=set()
    references=[]
    ids={}
    for url in urls:
        assert url.startswith(SITE) and url.endswith('/'),url
        path=folder/url[len(SITE):]/'index.html'
        page=Checks(path)
        assert page.one('link',rel='canonical')['href']==url
        assert page.one('meta',property='og:url')['content']==url
        expected='index,follow,max-image-preview:large' if live else 'noindex,nofollow'
        assert page.one('meta',name='robots')['content']==expected
        if live:
            assert 'teovesselarchive.github.io' not in page.html,url
        page.one('h1')
        assert page.one('meta',name='twitter:title')['content']==page.one('meta',property='og:title')['content']
        if live:
            assert page.one('meta',property='og:image')['content'].startswith(SITE)
        if url==SITE:
            assert 'Elk Grove &amp; Sacramento, CA</span></h1>' in page.html
        # Calls are an optional footer contact, never a step in booking.
        assert 'calendly.com/' not in page.html.split('<footer',1)[0],url
        assert 'start with a call' not in page.html.lower(),url
        assert not re.search(r'img/(?:manual|intake)(?:-sm)?\.webp',page.html),url
        # Every page in the sitemap shares the same mobile menu and moving banner.
        page.one('header',**{'class':'mast'})
        menu=page.one('button',**{'class':'header-menu'})
        page.one('div',id=menu['aria-controls'])
        page.one('div',**{'class':'ribbon-window'})
        page.one('button',**{'class':'ribbon-control'})
        assert 'phone-locations' not in page.html
        services=page.find('a',**{'class':'service'})
        assert len(services)==len({a['href'] for a in services})==11
        links=[urljoin(SITE,a['href']) for a in page.find('a') if 'data-nav-page-word' in a]
        assert links==[SITE+k for k in ('#process','#google-reviews','#treatments','#pricing','therapists/','locations/','blog/','faqs/')],(url,links)
        for name in ('styles.css','dock.css','studio.js','dock.js'):
            key=hashlib.sha256((folder/name).read_bytes()).hexdigest()[:10]
            assert f'"{name}?v={key}"' in page.html,(url,name)

        titles.add(re.search(r'<title>(.*?)</title>',page.html).group(1))
        descriptions.add(page.one('meta',name='description')['content'])
        base=urljoin(url,page.one('base')['href']) if page.find('base') else url
        ids[url]=[a['id'] for _,a in page.tags if a.get('id')]
        assert len(ids[url])==len(set(ids[url])),url
        for tag,attrs in page.tags:
            if tag=='base':
                continue
            if tag=='img':
                assert all(k in attrs for k in ['width','height','alt']),(url,attrs)
            for k in ['src','href','srcset','poster','data-loop']:
                if k in attrs:
                    references.append((url,urljoin(base,attrs[k])))
        graphs=[json.loads(x) for x in re.findall(r'<script type="application/ld\+json">(.*?)</script>',page.html,re.S)]
        assert len(graphs)==2 and graphs[1]['url']==url
        company,elk,sac=graphs[0]['@graph']
        assert [s['telephone'] for s in (elk,sac)]==['+19162450495','+19169701327']
        assert [s['address']['postalCode'] for s in (elk,sac)]==['95624','95814']
        scripts=page.find('script')
        assert all(not s.get('src','').startswith('vendor/') for s in scripts)
        if url==SITE:
            page.one('h2',id='treatment-title')
            assert 'Our treatments' in page.html and 'Read more reviews' in page.html
            assert len(page.find('button',**{'class':'turn'}))==2
            assert not page.find('span',**{'class':'counter'})
            assert not any('data-wide-motion' in tag for tag in scripts)
            goals=page.html.split('<section class="wrap help" id="goals"',1)[1].split('</section>',1)[0]
            assert not re.search(r'<(?:img|picture|video)\b',goals)
            assert 'Something else?' in goals and 'href="therapists/"' in goals
            pricing=page.html.split('<section id="pricing"',1)[1].split('</section>',1)[0]
            assert not re.search(r'<(?:img|picture|video)\b',pricing)
            assert 'href="appointments/?visit=intro"' in pricing and 'Book return visit' in pricing
            assert len(page.find('figure',**{'class':'quote'}))>=2
        if url in (SITE,SITE+'faqs/'):
            page.one('section',**{'class':'closer dark'})
            closing=page.html.split('<section class="closer dark">',1)[1].split('</section>',1)[0]
            assert not re.search(r'<(?:img|picture|video)\b',closing),url
            assert 'href="appointments/?visit=intro"' in closing,url
        if url==SITE+'appointments/':
            returning=[a['href'] for a in page.find('a') if 'data-return-booking' in a]
            assert returning==['https://aimssportsrecovery.as.me/schedule/35fb547c']
            assert 'tel:+19162450495' in page.html
        if url==SITE+'blog/':
            cards=[a['href'] for a in page.find('a') if 'data-topic' in a]
            assert len(cards)==len(POSTS)
            assert sorted(cards)==sorted(p['path']+'/' for p in POSTS)
            assert len(set(p['topic'] for p in POSTS))==4
            assert any(s.get('src','').startswith('blog.js?') for s in scripts)
        if url in (SITE+'locations/', SITE+'locations/elk-grove/', SITE+'locations/sacramento/'):
            maps=page.find('iframe')
            studios=[elk,sac] if url==SITE+'locations/' else [elk if 'elk-grove' in url else sac]
            assert len(maps)==len(studios)
            for frame,studio in zip(maps,studios):
                assert frame.get('loading')=='lazy' and frame.get('title')
                parts=urlsplit(frame['src'])
                query=parse_qs(parts.query)
                assert parts.hostname=='www.google.com' and query['output']==['embed']
                assert studio['address']['streetAddress'] in query['q'][0]
                assert studio['address']['postalCode'] in query['q'][0]
        else:
            assert not page.find('iframe')
        entity=graphs[1].get('mainEntity',{})
        if isinstance(entity,dict) and entity.get('@type')=='BlogPosting':
            articles+=1
            post=next(post for post in POSTS if url==SITE+post['path']+'/')
            assert bool(post.get('photo'))==('image' in entity)==('class="wrap post-frame"' in page.html)
            if post.get('photo'):
                assert entity['image'].endswith('/img/'+post['photo']) and f'src="img/{post["photo"]}"' in page.html
            assert 'class="story-crop"' not in page.html
            assert entity['url']==url and entity['author']['name']==company['name']
            assert len(graphs[1]['breadcrumb']['itemListElement'])==3
            assert entity['citation']
            page.one('aside',**{'class':'post-book dark woven'})
            assert len([a for a in page.find('a') if 'data-topic' in a])==2
            for i,source in enumerate(entity['citation'],1):
                assert f'id="source-{i}"' in page.html and f'#source-{i}"' in page.html
                assert source.startswith('https://')
    assert len(titles)==len(descriptions)==len(urls)
    assert articles==len(POSTS) and articles>=18
    for src,target in references:
        if not target.startswith(SITE):continue
        p=urlsplit(target)
        f=folder/p.path.lstrip('/')
        if f.is_dir():
            if p.fragment:
                assert p.fragment in ids[SITE+p.path.strip('/')+('/' if p.path.strip('/') else '')],(src,target)
            f=f/'index.html'
        assert f.is_file() and f.stat().st_size>0,(src,target)
    for css in folder.glob('*.css'):
        for resource in re.findall(r'url\(([^)]+)\)',css.read_text()):
            assert (folder/resource).is_file(),resource
    # Legacy URLs are immediate redirects. Check the destination and fallback
    # link, and require its complete page (including header) to pass above.
    redirects={'contact':'locations/','faqs-1':'faqs/','instructors':'therapists/',
               'book':'appointments/','store':'appointments/','membership-subscriptions':'','home':'','services':'treatments/'}
    known={folder/url[len(SITE):]/'index.html' for url in urls}
    for name,target in redirects.items():
        path=folder/name/'index.html'
        legacy=Checks(path)
        expected=SITE+target
        refresh=legacy.one('meta',**{'http-equiv':'refresh'})['content']
        assert refresh.startswith('0; url=') and expected in urls,(name,refresh)
        assert urljoin(SITE+name+'/',refresh[7:])==expected,(name,refresh)
        assert urljoin(SITE+name+'/',legacy.one('a')['href'])==expected
        assert legacy.one('link',rel='canonical')['href']==expected
        known.add(path)
    pages=set(folder.rglob('index.html'))
    # The separate built-to-move demo has its own sitemap and is never shipped.
    if not live and (folder/'built-to-move'/'sitemap.xml').is_file():
        pages.difference_update((folder/'built-to-move').rglob('index.html'))
    assert pages==known,'Unexpected page outside of sitemap or legacy redirects'
    print(f'{len(urls)} mobile headers with 11 treatments each, {len(redirects)} legacy redirects checked including /contact -> /locations/')
    print('Production' if live else 'Preview',len(urls),'pages,',articles,'cited articles,',len(references),'references checked')

if __name__=='__main__':
    check(ROOT,False)
    with tempfile.TemporaryDirectory() as dest:
        subprocess.run([sys.executable,'-B',str(ROOT/'build.py'),'--production',dest],check=True)
        check(Path(dest),True)
