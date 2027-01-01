"""Validate the actual static output, then stage only public files for a local HTTP test."""
from html.parser import HTMLParser
from pathlib import Path
from urllib.parse import urlsplit, unquote, parse_qs
from xml.etree import ElementTree as ET
import argparse, hashlib, json, re
from publication import DOCUMENTS, load_public, stage_public
from build import ROOT, HOST, PAGES, outputs
class Page(HTMLParser):
    def __init__(self, text):
        super().__init__(convert_charrefs=True)
        self.ids=set();self.refs=[];self.meta={};self.canonical=[];self.h1=0;self.title='';self.in_title=False;self.lang='';self.json=[];self.in_json=False;self.images=[];self.scripts=[];self.forms=0;self.form_attrs=[];self.fieldsets=[];self.controls=[];self.in_form=False
        self.feed(text)
    def handle_starttag(self,tag,attrs):
        a=dict(attrs)
        if 'id' in a:
            assert a['id'] not in self.ids, 'Duplicate id'
            self.ids.add(a['id'])
        if tag=='html': self.lang=a.get('lang')
        if tag=='h1': self.h1+=1
        if tag=='title': self.in_title=True
        if tag=='meta':
            key=a.get('name') or a.get('property')
            if key:
                assert key not in self.meta,'Duplicate meta '+key
                self.meta[key]=a.get('content')
        if tag=='link' and a.get('rel')=='canonical': self.canonical.append(a.get('href'))
        elif tag in ('a','link') and 'href' in a: self.refs.append((tag,a['href']))
        if tag=='img':
            assert 'alt' in a and 'width' in a and 'height' in a, 'Image dimensions or alt missing'
            self.refs.append((tag,a['src']));self.images.append(a['src'])
        if tag=='script':
            if a.get('type')=='application/ld+json': self.in_json=True
            else:
                assert 'src' in a,'Inline executable script'
                self.refs.append((tag,a['src']));self.scripts.append(a['src'])
        if tag=='form':
            self.forms+=1;self.form_attrs.append(a);self.in_form=True
        if self.in_form and tag=='fieldset': self.fieldsets.append(a)
        if self.in_form and tag in ('input','select','textarea','button'): self.controls.append((tag,a))
        assert not any(k.startswith('on') for k in a), 'Inline event'
    def handle_endtag(self,tag):
        if tag=='form':self.in_form=False
        if tag=='title':self.in_title=False
        if tag=='script':self.in_json=False
    def handle_data(self,text):
        if self.in_title:self.title+=text
        if self.in_json:self.json.append(json.loads(text))

def assert_asset(path):
    assert path.startswith('/'),path
    resolved=(ROOT/path.lstrip('/')).resolve()
    assert resolved.is_relative_to(ROOT.resolve()),path
    assert resolved.is_file(),path
def state_for_file(p):
    return '/'+p.removesuffix('index.html') if p.endswith('index.html') else '/'+p
def main(stage, manifest_path=None):
    expected=outputs();pages={}
    assert set(expected)==set(DOCUMENTS), 'Generated paths differ from approved inventory'
    for p,output in expected.items():
        assert (ROOT/p).read_text(encoding='utf-8')==output,'Generated mismatch: '+p
        if p.endswith('.html'): pages[state_for_file(p)]=Page(output)
    assert len(pages)==11
    titles=set();descriptions=set();mail_count=0;link_count=0
    for p,page in pages.items():
        assert page.lang=='en' and page.h1==1 and page.title, p
        if p=='/request-demo/':
            assert page.forms==1 and len(page.fieldsets)==1 and 'disabled' in page.fieldsets[0]
            a=page.form_attrs[0]
            assert a['id']=='demo-enquiry' and a['method']=='post' and a['action']=='/api/enquiries' and a['data-accepting']=='false'
            fields=[(tag,c['name'],c.get('type')) for tag,c in page.controls if tag!='button']
            assert fields==[('input','fullName','text'),('input','institutionName','text'),('select','institutionType',None),('input','designation','text'),('input','email','email'),('input','phone','tel')]
            assert all('required' in c for tag,c in page.controls if tag!='button')
            assert [c['type'] for tag,c in page.controls if tag=='button']==['submit']
        else: assert page.forms==0, p
        assert page.title not in titles,p
        titles.add(page.title)
        assert len(page.canonical)==1 and page.canonical[0].startswith(HOST+'/'),p
        assert page.meta['og:url']==page.canonical[0] and page.meta['og:title']==page.title,p
        assert page.meta['og:description']==page.meta['description'] and page.meta['description'],p
        assert page.meta['og:image'].startswith(HOST+'/assets/'),p
        assert_asset(page.meta['og:image'].removeprefix(HOST))
        if page.meta['robots']=='index,follow':
            assert page.meta['description'] not in descriptions,p
            descriptions.add(page.meta['description'])
            assert page.canonical==[HOST+p],p
        else:assert page.meta['robots']=='noindex,follow',p
        assert len(page.json)==1 and page.json[0][0]['@type']=='Organization' and page.json[0][0]['name']=='LANIEX Technologies'
        assert 'aggregateRating' not in json.dumps(page.json) and 'offers' not in json.dumps(page.json)
        if p=='/products/smart-campus/':
            assert page.json[0][1]['@type']=='BreadcrumbList' and len(page.json[0][1]['itemListElement'])==3
        for tag,href in page.refs:
            link_count+=1
            u=urlsplit(href)
            if u.scheme=='mailto':
                assert u.path=='sales@laniex.com' and not u.netloc
                q=parse_qs(u.query)
                assert set(q)<= {'subject','body'} and not re.search(r'\b(?:cc|bcc)=',u.query,re.I)
                mail_count+=1;continue
            assert not u.scheme and not u.netloc,href
            if u.path:
                assert u.path.startswith('/'),(p,href)
                if u.path in pages:
                    if u.fragment: assert unquote(u.fragment) in pages[u.path].ids,(p,href)
                else:
                    assert_asset(u.path);assert not u.fragment,href
            elif u.fragment: assert unquote(u.fragment) in page.ids,(p,href)
        assert page.scripts==['/assets/site.js']
    assert mail_count>=11
    assert {'smart-campus','product','previews','workflows','readiness','deployment','pilot','demo','readiness-checklist','readiness-score'}<=pages['/'].ids
    xml=ET.fromstring((ROOT/'sitemap.xml').read_text())
    locs=[x.text for x in xml.findall('{*}url/{*}loc')]
    assert set(locs)=={HOST+p for p,pg in pages.items() if pg.meta['robots']=='index,follow'} and len(locs)==6
    assert (ROOT/'robots.txt').read_text()==f'User-agent: *\nAllow: /\nSitemap: {HOST}/sitemap.xml\n'
    assert hashlib.sha256((ROOT/'assets/brand/laniex-logo.svg').read_bytes()).hexdigest()=='e53714e9e5a8537735494092b1c1960f34825c55a88c8603d288fe7bd9562cb4'
    # Only scan intended visitor-facing source and static assets (not git history or dependency SCA).
    scan_files=[ROOT/p for p in expected if p.endswith('.html')]+[ROOT/'assets/site.js',ROOT/'assets/site.css']
    for p in scan_files:
        s=p.read_text(encoding='utf-8')
        assert not re.search(r'contact@laniex\.com|(?:demo|qa|dev)\.laniex\.com|₹|BEGIN (?:RSA |EC |OPENSSH )?PRIVATE KEY|gh[pousr]_[A-Za-z0-9]{25,}|eyJ[\w-]{15,}\.[\w-]+\.[\w-]+',s,re.I),p
        assert 'http://' not in s.replace('http://www.w3.org/2000/svg',''),p
    public_bytes=sum(map(len,load_public(ROOT).values()))
    assert (ROOT/'assets/media/axis-architecture.webp').stat().st_size<180000
    assert (ROOT/'assets/fonts/inter-latin-variable.woff2').stat().st_size<100000
    print(f'PASS: {len(expected)} generated files; {len(pages)} HTML documents; {len(locs)} indexable canonicals; {link_count} resolved link/asset occurrences; {mail_count} approved mailto links; {public_bytes} bytes in staged public artifact')
    print('PASS: legacy route fragments, exact master logo, unique metadata/H1, sitemap/robots, no third-party resource, exactly one closed six-field enquiry form; no obvious restricted content')
    if stage:
        stage_public(ROOT, stage, manifest_path)
    elif manifest_path:
        raise ValueError('Manifest requires stage')
if __name__=='__main__':
    ap=argparse.ArgumentParser()
    ap.add_argument('--stage')
    ap.add_argument('--manifest')
    args=ap.parse_args()
    main(args.stage,args.manifest)
