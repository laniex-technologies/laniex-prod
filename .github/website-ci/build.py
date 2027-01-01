"""Deterministically render the static site. No network, environment, or secrets."""
from pathlib import Path
from html import escape
from urllib.parse import quote
import argparse
import json
from showcase import render_showcase
from engagement import walkthrough, demo_form

ROOT = Path(__file__).resolve().parents[2]
HOST = 'https://www.laniex.com'  # preferred observed final host; verify on release
BRAND = 'LANIEX Technologies'
MAIL = 'sales@laniex.com'
DEMO = 'mailto:' + MAIL + '?subject=' + quote('Smart Campus ERP demo enquiry') + '&body=' + quote(
    'Hello LANIEX,\n\nInstitution name:\nMy role:\nBusiness email:\nSchool size (optional):\nWorkflow priorities:\n\nPlease discuss the product demonstration.\n', safe='')
ENQUIRY = 'mailto:' + MAIL + '?subject=' + quote('LANIEX Technologies enquiry') + '&body=' + quote(
    'Hello LANIEX,\n\nOrganization:\nMy role:\nBusiness email:\nProduct or operational need:\n\nThank you.\n', safe='')
NAV = [('Home','/'),('About','/about/'),('Products','/products/'),('Smart Campus','/products/smart-campus/'),('Contact','/contact/')]
def esc(v): return escape(v, quote=True)
def button(href, label, secondary=False):
    return f'<a class="button{" secondary" if secondary else ""}" href="{esc(href)}">{esc(label)} <span aria-hidden="true">↗</span></a>'
def textlink(href, label):
    return f'<a class="text-link" href="{esc(href)}">{esc(label)} <span aria-hidden="true">→</span></a>'
def mark():
    return '<img class="product-symbol" src="/assets/brand/laniex-symbol.svg" width="48" height="48" alt="">'
def heading(kicker, title, body=''):
    # The kicker names the actual section, not a decorative numbering system.
    return f'<div class="section-heading"><p class="eyebrow">{kicker}</p><h2>{title}</h2>{f"<p>{body}</p>" if body else ""}</div>'
def cards(items):
    return '<div class="card-grid">' + ''.join(f'<article class="card"><h3>{h}</h3><p>{p}</p></article>' for h,p in items) + '</div>'
def cta():
    return f'''<section class="cta-band" id="demo"><div class="wrap cta-inner"><div><h2>Let’s discuss what your team needs.</h2><p>Explore our products and discover how LANIEX can help address the workflows that matter to your organization.</p></div>{button("/request-demo/","Request a Demo")}</div></section>'''
def crumbs(items):
    return '<nav class="breadcrumbs" aria-label="Breadcrumb"><ol>' + ''.join(
        f'<li><a href="{esc(url)}">{esc(label)}</a></li>' if i<len(items)-1 else f'<li aria-current="page">{esc(label)}</li>'
        for i,(label,url) in enumerate(items)) + '</ol></nav>'
def intro(title, desc, kicker='', links='', crumb=''):
    return f'<section class="page-intro"><div class="wrap">{crumb}{f"<p class=\"eyebrow\">{kicker}</p>" if kicker else ""}<h1>{title}</h1><p class="lede">{desc}</p>{f"<div class=\"actions\">{links}</div>" if links else ""}</div></section>'
# Keep the product status and scope consistent on all public pages.
STATUS = 'Controlled demo preparation'
PRODUCT = 'LANIEX Smart Campus ERP'
CAPABILITIES = [
 ('Secure sign-in and sessions','Explore sign-in, session protection and sign-out enforcement in the controlled preview.'),
 ('Verified school and campus context','Choose a verified institution and campus context based on your role and membership.'),
 ('Role-based and scoped access','See how access decisions respect permissions, enabled modules and the verified resource scope.'),
 ('Audit evidence and context reset','See existing sanitized evidence of access decisions and return safely to a neutral context.')
]
ROADMAP = [
 ('Admissions & academic setup','Academic configuration and student admission workflows.'),
 ('Examination operations','Exam timetable, room and seat allocation, invigilator assignment and student hall-ticket publication.'),
 ('Everyday school operations','Attendance, fees and receipts, class schedules and leave management.'),
 ('Communication & school services','Parent communication, library, transport and reporting.')
]
def product_feature():
    return f'''<article class="product-feature" id="smart-campus"><div class="feature-content"><div class="product-name">{mark()}<span>LANIEX<br><strong>Smart Campus ERP</strong></span></div><h2>School operations. One connected vision.</h2><p>Designed around the needs of school leaders, teachers and families. Explore verified access features and our planned school solutions.</p><div class="actions">{button("/products/smart-campus/","Explore Smart Campus")}{textlink("/request-demo/","Request a Demo")}</div></div><div class="feature-visual" aria-label="Conceptual illustration of verified school and campus access"><div class="axis-art" aria-hidden="true"><div class="axis-node axis-main">School</div><div class="axis-line"></div><div class="axis-branches"><div class="axis-node">Campus</div><div class="axis-node">Role</div></div><div class="axis-line"></div><div class="axis-node axis-result">Verified access</div></div><p>Illustrative access model</p></div></article>'''
def notice():
    return '<aside class="notice"><strong>Before you enquire</strong><p>Please do not include student information, passwords, confidential records or attachments. A demo request does not confirm access, commercial pricing or a release date.</p></aside>'

home=f'''<section class="enterprise-hero"><div class="wrap enterprise-hero-grid"><div class="enterprise-copy"><p class="eyebrow">LANIEX Technologies</p><h1>Technology built around the way you work.</h1><p class="lede">Purpose-built software for organizations. Discover our vision for connected school operations, clearer responsibilities and a better experience for the people who make institutions work.</p><div class="actions">{button("/products/smart-campus/","Explore Smart Campus")}{button("/request-demo/","Request a Demo",True)}</div></div><div class="enterprise-media"><img src="/assets/media/axis-architecture.webp" alt="" width="1200" height="900" fetchpriority="high"><div class="enterprise-media-caption"><img src="/assets/brand/laniex-logo-reverse.svg" alt="LANIEX Technologies" width="960" height="308"><strong>Technology for the way you work.</strong></div></div></div></section>
<section class="wrap section enterprise-spotlight" id="product"><div class="product-intro"><div><p class="eyebrow">Our first product</p><h2>Meet Smart Campus ERP.</h2><p>From the admissions office to the classroom, discover a school management software vision designed around institutional priorities.</p></div>{textlink("/products/","Explore our product portfolio")}</div><div class="spotlight-grid" id="smart-campus"><div class="spotlight-copy"><div class="product-name">{mark()}<span>LANIEX<br><strong>Smart Campus ERP</strong></span></div><h3>One connected school experience.</h3><p>Explore planned education ERP solutions for enrollment, academics, fees, examinations and family engagement, built on a verified secure access foundation.</p><div class="actions">{button("/products/smart-campus/","Discover the solutions")}{textlink("/request-demo/#walkthrough","See how it could work")}</div></div><figure class="spotlight-visual"><figcaption><span>School operations</span><small>Solution concept</small></figcaption><div class="spotlight-board"><div class="spotlight-board-top"><strong>Smart Campus</strong><span>Illustrative workspace</span></div><div class="spotlight-board-grid"><div><strong>Administration</strong><small>Students & staff</small></div><div><strong>Academics</strong><small>Classes & attendance</small></div><div><strong>Finance</strong><small>Dues & collections</small></div><div><strong>Engagement</strong><small>Families & teachers</small></div></div><div class="spotlight-board-bottom">Fictional layout · Planned workflows</div></div></figure></div></section>
<section class="section tinted" id="workflows"><div class="wrap">{heading("Designed for institutions","Solve the challenges behind every school day.","Smart Campus is designed to address these everyday challenges. The workflows below describe the planned school management solution.")}<div class="enterprise-outcomes"><article><h3>Organize students and staff</h3><p>Unify onboarding, class responsibilities and academic records.</p><a href="/products/smart-campus/#roadmap">Explore administration →</a></article><article><h3>Keep families informed</h3><p>Connect attendance, leave, homework and announcements with family access.</p><a href="/products/smart-campus/#journeys">Explore role experiences →</a></article><article><h3>Bring order to collections and exams</h3><p>Coordinate fee records, receipts, examination schedules and hall-ticket responsibilities.</p><a href="/request-demo/#walkthrough">Explore guided workflows →</a></article><article><h3>Support school leadership</h3><p>Bring management information together within authorized school boundaries.</p><a href="/products/smart-campus/#preview">Explore secure access →</a></article></div></div></section>
<section class="wrap section enterprise-journey" id="previews"><div>{heading("Explore the experience","See the story from your role.","Choose a responsibility and follow an illustrated school workflow. No ERP account or direct application access is needed.")}{button("/request-demo/#walkthrough","Start guided walkthrough")}</div><div class="journey-link-grid"><a href="/request-demo/#journey-1"><strong>Admissions team</strong><span>Enrollment and records</span></a><a href="/request-demo/#journey-3"><strong>Teachers</strong><span>Attendance and leave</span></a><a href="/request-demo/#journey-4"><strong>Accounts team</strong><span>Fee collections</span></a><a href="/request-demo/#journey-5"><strong>Exam coordinator</strong><span>Exam planning</span></a><a href="/request-demo/#journey-6"><strong>Families</strong><span>School information</span></a><a href="/request-demo/#journey-7"><strong>Management</strong><span>Institutional insight</span></a></div></section>
<section class="section enterprise-trust" id="readiness"><div class="wrap split-section"><div>{heading("Responsible institutional access","Confidence begins with the right access.","Smart Campus has verified secure sign-in, authorized school and campus selection and role-based access with sample data.")}{textlink("/products/smart-campus/#preview","Learn about secure access")}</div><div class="enterprise-trust-list" id="readiness-checklist"><p><strong>Secure access</strong><br>Authorized people and protected sessions.</p><p id="readiness-score"><strong>Institutional boundaries</strong><br>Only permitted schools and records.</p><p id="deployment"><strong>Accountable use</strong><br>Scope-aware access and safe context reset.</p><p id="pilot"><a href="/request-demo/">Discuss your institutional priorities →</a></p></div></div></section>
<section class="wrap section compact"><div class="split-section">{heading("LANIEX Technologies","A product company with a wider vision.","Our focus is purpose-built SaaS technology. Smart Campus is our first product, with further product concepts being explored for other operational needs.")}<div class="small-panel"><h3>Technology for the way you work.</h3><p>Discover our approach to creating focused products around real responsibilities and customer needs.</p>{textlink("/about/","About LANIEX")}</div></div></section>{cta()}''' 
products=intro('Purpose-built products for real challenges.','Explore the LANIEX product portfolio, starting with Smart Campus ERP — a school management software vision built around everyday institutional responsibilities.', 'Our products')+f'''
<section class="wrap section">{product_feature()}</section><section class="section tinted"><div class="wrap split-section">{heading("Product portfolio","A multi-product technology company.","Our wider vision is to create focused SaaS products for different sectors. Additional product concepts are being explored.")}<div class="small-panel"><h3>Explore business needs</h3><p>Tell us about the operational problems your organization would like to solve. No availability or commercial terms are implied for future products.</p>{textlink("/contact/","Discuss a business requirement")}</div></div></section>{cta()}'''

product=render_showcase(button, crumbs, heading, notice, cta, mark)

about=intro('Build with purpose. Grow with clarity.','LANIEX Technologies is a product-focused technology company building a portfolio of purpose-built software for organizations and institutions.','About LANIEX',button('/contact/','Discuss your requirements'))+f'''
<section class="wrap section split-section"><div>{heading("Our purpose","Technology for the way you work.","We start by understanding how people, records and responsibilities fit together, then build products around the workflows that matter.")}<p>We focus on real workflows, responsible institutional access and clear product experiences. Our first product is designed around the needs of education institutions.</p></div><div class="about-media"><img src="/assets/media/axis-architecture.webp" alt="" width="1200" height="900" loading="lazy"></div></section>
<section class="section tinted"><div class="wrap">{heading("How we work","A responsible product approach.")}{cards([("Discovery","Understand organizations’ needs before defining product scope."),("Practical solutions","Design around the roles, records and operational workflows that matter."),("Responsible technology","Protect information and respect the responsibilities of each user.")])}</div></section>
<section class="wrap section split-section">{heading("Our first product","LANIEX Smart Campus ERP.","A school-first education ERP vision that connects the people and responsibilities behind the school day.")}<div class="small-panel">{mark()}<h3>Explore Smart Campus</h3><p>Explore secure access features and the planned school workflows.</p>{button("/products/smart-campus/","View product")}</div></section>{cta()}'''

contact=intro('Let’s discuss what your team needs.','Tell us which product or operational challenge you want to explore. Include your organization, role and the best business email address to reply to.','Contact')+f'''
<section class="wrap section contact-grid"><article class="contact-card"><h2>Corporate & product enquiries</h2><p>Discuss Smart Campus ERP or other business requirements.</p><p class="contact-email"><a href="{esc(ENQUIRY)}">{MAIL}</a></p>{button(ENQUIRY,"Email LANIEX")}<p class="fine">Mailbox activation is pending; delivery has not been verified. The link only opens your email application and never confirms receipt.</p></article><article class="contact-card"><h2>School demo discussion</h2><p>Interested in a personalized Smart Campus demonstration? Tell us about your school and the workflows you want to improve.</p>{button("/request-demo/","Request a Demo",True)}</article></section><section class="wrap section compact">{notice()}<p class="fine">{textlink("/privacy/","Website enquiry information")}</p></section>'''

demo=intro('Let’s explore Smart Campus for your institution.','Discover a school management experience designed around your priorities, then discuss a personalized demonstration with LANIEX.','Request a demo',button('#walkthrough','Explore the guided walkthrough',True))+demo_form()+walkthrough(button)
privacy=intro('Website enquiry information.','Information about the corporate website and enquiry journey.','Privacy information')+f'''
<section class="wrap section legal-copy"><h2>Enquiry availability</h2><p>The online enquiry form is not currently accepting submissions. The website does not create ERP accounts, store the form fields or send form information to a receiving service while enquiries are closed. The guided walkthrough uses fictional information and is available without entering details.</p><h2>What to share when enquiries open</h2><p>Supply only your name, institution name and type, designation, business email and contact number. Do not include student data, passwords, confidential records or attachments. Enquiry handling and retention arrangements must be confirmed before the form accepts information.</p><h2>Email enquiries</h2><p>The mailbox <a href="mailto:{MAIL}">{MAIL}</a> is pending activation verification. Email links open your own email application and do not confirm receipt.</p></section>'''

PAGES = {
'/': ('LANIEX Technologies | SaaS Products & Smart Campus ERP','Explore LANIEX Technologies, a product-focused SaaS company, and Smart Campus education ERP: secure access and planned school management solutions.',home,True),
'/products/': ('Technology Products | LANIEX Technologies','Discover LANIEX Smart Campus ERP and learn about our developing product portfolio. Technology for people and organizations.',products,True),
'/about/': ('About LANIEX Technologies | Our Approach','Learn how LANIEX Technologies approaches purpose-built SaaS products, institutional workflows and responsible access.',about,True),
'/products/smart-campus/': ('Education ERP & School Management Software | LANIEX Smart Campus','Explore Smart Campus education ERP: verified institutional access and planned school management workflows for onboarding, academics, attendance, fees and exams.',product,True),
'/contact/': ('Contact LANIEX Technologies | Product Enquiries','Contact LANIEX about Smart Campus ERP, business requirements or product enquiries. Tell us about your organization and priorities.',contact,True),
'/request-demo/': ('Request a Smart Campus ERP Demo | LANIEX','Explore a guided Smart Campus ERP walkthrough and the personalized demo enquiry experience for schools, colleges and universities.',demo,True),
'/privacy/': ('Website Enquiry Information | LANIEX Technologies','Information about LANIEX website enquiries, walkthroughs and handling of business contact information.',privacy,False)
}
ORG={'@context':'https://schema.org','@type':'Organization','name':BRAND,'url':HOST+'/','logo':HOST+'/assets/brand/laniex-logo.svg'}
def render(path,title,description,body,indexable,canonical=None,legacy=False):
    canonical = canonical or path
    meta_url = HOST + canonical
    data = [ORG]
    if path == '/products/smart-campus/':
        data.append({'@context':'https://schema.org','@type':'BreadcrumbList','itemListElement':[
            {'@type':'ListItem','position':i+1,'name':name,'item':HOST+url}
            for i,(name,url) in enumerate([('Home','/'),('Products','/products/'),('Smart Campus ERP',path)])]})
    if path == '/':
        data.append({'@context':'https://schema.org','@type':'WebSite','name':BRAND,'url':HOST+'/'})
    nav = ''.join(f'<a href="{url}"{" aria-current=\"page\"" if path==url else ""}>{label}</a>' for label,url in NAV)
    return f'''<!doctype html>
<html lang="en">
<head>
  <meta charset="utf-8">
  <meta name="viewport" content="width=device-width, initial-scale=1">
  <title>{esc(title)}</title>
  <meta name="description" content="{esc(description)}">
  <meta name="robots" content="{'index,follow' if indexable else 'noindex,follow'}">
  <link rel="canonical" href="{esc(meta_url)}">
  <meta name="theme-color" content="#0B1F33">
  <meta property="og:type" content="website">
  <meta property="og:site_name" content="{BRAND}">
  <meta property="og:title" content="{esc(title)}">
  <meta property="og:description" content="{esc(description)}">
  <meta property="og:url" content="{esc(meta_url)}">
  <meta property="og:image" content="{HOST}/assets/media/laniex-social.jpg">
  <meta property="og:image:width" content="1200">
  <meta property="og:image:height" content="630">
  <meta property="og:image:alt" content="LANIEX Technologies — Technology for the way you work.">
  <meta name="twitter:card" content="summary_large_image">
  <link rel="icon" href="/assets/brand/laniex-symbol-favicon.svg" type="image/svg+xml">
  <link rel="icon" href="/assets/brand/favicon-32.png" type="image/png" sizes="32x32">
  <link rel="shortcut icon" href="/assets/brand/favicon.ico">
  <link rel="preload" href="/assets/fonts/inter-latin-variable.woff2" as="font" type="font/woff2" crossorigin>
  <link rel="stylesheet" href="/assets/site.css">
  <script type="application/ld+json">{json.dumps(data,ensure_ascii=False,separators=(',',':'))}</script>
  <script src="/assets/site.js"></script>
</head>
<body>
  <a class="skip" href="#main">Skip to content</a>
  <header class="site-header"><div class="wrap header-inner"><a href="/" class="brand" aria-label="LANIEX Technologies home"><img src="/assets/brand/laniex-logo.svg" width="960" height="308" alt="LANIEX Technologies"></a><button class="menu-toggle" type="button" aria-controls="site-nav" aria-expanded="false">Menu <span aria-hidden="true">☰</span></button><nav id="site-nav" class="site-nav" aria-label="Main navigation">{nav}<a class="button nav-cta" href="/request-demo/"{' aria-current="page"' if path=="/request-demo/" else ''}>Request demo <span aria-hidden="true">↗</span></a></nav></div></header>
  <main id="main" tabindex="-1">{body}</main>
  <footer class="site-footer"><div class="wrap footer-main"><div><a href="/" aria-label="LANIEX Technologies home"><img class="footer-logo" src="/assets/brand/laniex-logo-reverse.svg" width="960" height="308" alt="LANIEX Technologies"></a><p>Technology for the way you work.</p></div><div><h2>Company</h2><a href="/about/">About</a><a href="/products/">Products</a><a href="/products/smart-campus/">Smart Campus ERP</a></div><div><h2>Connect</h2><a href="/contact/">Contact</a><a href="/request-demo/">Request demo</a><a href="mailto:{MAIL}">{MAIL}</a><a href="/privacy/">Enquiry privacy</a></div></div><div class="wrap footer-bottom"><p>© 2027 LANIEX Technologies.</p><p>Technology for people and organizations.</p></div></footer>
</body>
</html>
'''
def outputs():
    out={}
    for path,(title,desc,body,index) in PAGES.items():
        dest = path.lstrip('/')+'index.html'
        out[dest]=render(path,title,desc,body,index)
    for legacy,target,label in [('/about.html','/about/','About LANIEX'),('/contact.html','/contact/','Contact LANIEX'),('/projects.html','/products/','Explore products')]:
        out[legacy.lstrip('/')]=render(legacy,label+' | LANIEX Technologies','Find the updated LANIEX Technologies page.',intro(label,'This page has moved to the updated corporate website.',links=button(target,label)),False,canonical=target)
    out['404.html']=render('/404.html','Page not found | LANIEX Technologies','Find the LANIEX corporate website.',intro('Page not found.','The page may have moved. Explore the corporate website or contact us.',links=button('/','Return home')+button('/products/','Explore products',True)),False)
    out['robots.txt']='User-agent: *\nAllow: /\nSitemap: '+HOST+'/sitemap.xml\n'
    out['sitemap.xml']='<?xml version="1.0" encoding="UTF-8"?>\n<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">\n'+''.join('  <url><loc>'+HOST+path+'</loc></url>\n' for path,p in PAGES.items() if p[3])+'</urlset>\n'
    return out
if __name__=='__main__':
    parser=argparse.ArgumentParser()
    parser.add_argument('--check',action='store_true')
    args=parser.parse_args()
    for name,data in outputs().items():
        file=ROOT/name
        if args.check:
            if not file.is_file() or file.read_text(encoding='utf-8')!=data: raise SystemExit('Generated file mismatch: '+name)
        else:
            file.parent.mkdir(parents=True,exist_ok=True)
            file.write_text(data,encoding='utf-8',newline='\n')
    print(f'{"Verified" if args.check else "Rendered"} {len(outputs())} static output files.')
