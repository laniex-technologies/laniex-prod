"""Deterministically render the static site. No network, environment, or secrets."""
from pathlib import Path
from html import escape
from urllib.parse import quote
import argparse
import json

ROOT = Path(__file__).resolve().parents[2]
HOST = 'https://www.laniex.com'  # preferred observed final host; verify on release
BRAND = 'LANIEX Technologies'
MAIL = 'sales@laniex.com'
DEMO = 'mailto:' + MAIL + '?subject=' + quote('Smart Campus ERP demo enquiry') + '&body=' + quote(
    'Hello LANIEX,\n\nInstitution name:\nMy role:\nBusiness email:\nSchool size (optional):\nWorkflow priorities:\n\nPlease discuss the controlled preview when available.\n', safe='')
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
    return f'''<section class="cta-band" id="demo"><div class="wrap cta-inner"><div><h2>Let’s discuss what your team needs.</h2><p>Tell us about your organization and priorities. We’ll discuss the scope of the preview when available.</p></div>{button("/request-demo/","Request demo discussion")}</div></section>'''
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
    return f'''<article class="product-feature" id="smart-campus"><div class="feature-content"><div class="product-name">{mark()}<span>LANIEX<br><strong>Smart Campus ERP</strong></span></div><p class="status"><span></span>{STATUS}</p><h2>School operations, with access at the foundation.</h2><p>Our first product is being developed around the people, records and responsibilities of school administration. The controlled preview focuses on verified access and does not represent a full ERP release.</p><div class="actions">{button("/products/smart-campus/","Explore Smart Campus")}{textlink("/request-demo/","Request demo discussion")}</div></div><div class="feature-visual" aria-label="Conceptual illustration of verified school and campus access"><div class="axis-art" aria-hidden="true"><div class="axis-node axis-main">School</div><div class="axis-line"></div><div class="axis-branches"><div class="axis-node">Campus</div><div class="axis-node">Role</div></div><div class="axis-line"></div><div class="axis-node axis-result">Verified access</div></div><p>Controlled preview: school, campus and role context</p></div></article>'''
def notice():
    return '<aside class="notice"><strong>Before you enquire</strong><p>Please do not include student information, passwords, confidential records or attachments. A demo request does not confirm access, commercial pricing or a release date.</p></aside>'

home=f'''<section class="hero"><div class="wrap hero-grid"><div class="hero-copy"><p class="eyebrow">LANIEX Technologies</p><h1>Technology for the<br class="desktop-break"> way you work.</h1><p class="lede">We develop software for the practical needs of organizations, starting with the people, records and responsibilities that make everyday operations work.</p><div class="actions">{button("/products/","Explore our products")}{button("/contact/","Discuss your requirements",True)}</div></div><div class="hero-media"><img src="/assets/media/axis-architecture.webp" alt="" width="1200" height="900" fetchpriority="high"><div class="hero-accent" aria-hidden="true"></div></div></div></section>
<section class="wrap section" id="product">{heading("Our products","From operational needs to purposeful software.","Products progress through defined scope, development and validation. Our first product is approaching a controlled demonstration stage.")}{product_feature()}</section>
<section class="section tinted" id="previews"><div class="wrap split-section"><div>{heading("Our approach","Build with purpose. Grow with clarity.","We build around real operational challenges, clear responsibilities and responsible development.")}{textlink("/about/","Learn about LANIEX")}</div><div class="approach-list"><article><h3>Understand the workflow</h3><p>Start with how teams work and the problems that matter.</p></article><article><h3>Design around responsibility</h3><p>Connect people, records and permissions with defined scope.</p></article><article><h3>Validate before release</h3><p>Separate what is ready to demonstrate from what is still planned.</p></article></div></div></section>
<section class="wrap section compact" id="workflows"><div class="split-section"><div>{heading("Developing portfolio","One master brand. Products for different needs.","Smart Campus is the first product. Additional product concepts remain in discovery; their scope and availability are not confirmed.")}</div><div class="small-panel" id="readiness"><h3>Explore the controlled preview</h3><p id="readiness-checklist">Review the currently validated access foundation and the planned school workflows separately.</p><p id="readiness-score">{textlink("/products/smart-campus/#roadmap","View the roadmap")}</p><p id="deployment">Deployment and pilot requirements are discussed during discovery, not promised.</p><p id="pilot">{textlink("/request-demo/","Discuss your school’s priorities")}</p></div></div></section>{cta()}'''

products=intro('Products designed around real needs.','Our products begin with a defined operational problem and progress through staged validation. We discuss each product’s current scope and planned capabilities separately.', 'Our products')+f'''
<section class="wrap section">{product_feature()}</section><section class="section tinted"><div class="wrap split-section">{heading("Product portfolio","A multi-product technology company.","We are evaluating additional product concepts beyond education. Scope, intended users and availability are not confirmed.")}<div class="small-panel"><h3>Products in discovery</h3><p>Future concepts are separate from the controlled Smart Campus demo. No other product has confirmed release, modules or pricing.</p>{textlink("/contact/","Discuss a business requirement")}</div></div></section>{cta()}'''

product=intro('A school ERP built around everyday school operations.','LANIEX Smart Campus ERP is being developed for schools that want clearer relationships between records, roles and approvals. The first controlled preview focuses on verified access using synthetic examples. It is not a full school ERP release.',STATUS,button("/request-demo/","Request a controlled demo discussion")+button("#roadmap","View planned workflows",True),crumbs([('Home','/'),('Products','/products/'),('Smart Campus ERP','/products/smart-campus/')]))+f'''
<section class="wrap section" id="preview">{heading("Candidate-validated scope","What the controlled preview is designed to show.","The secure access foundation has been validated in an isolated candidate. Actual demo access remains subject to readiness and approval.")}{cards(CAPABILITIES)}<aside class="notice"><strong>Synthetic data only.</strong><p>School onboarding, student records and full operational modules are not part of the initial controlled preview.</p></aside></section>
<section class="section tinted" id="roadmap"><div class="wrap">{heading("Planned functionality","School workflows on the roadmap.","These are planned capabilities, not features released or demonstrated today. Modules, delivery dates and integrations are subject to approval and validation.")}{cards(ROADMAP)}<p class="roadmap-note">Commercial pricing is enquiry-based and not finalized. Tell us about your school size and requested workflows.</p>{textlink("/request-demo/","Discuss your requirements")}</div></section>
<section class="wrap section faq" id="faq">{heading("Questions about Smart Campus","Frequently asked questions.")}<div class="faq-list">
<details><summary>Is the full school ERP available?</summary><p>Not yet. The initial controlled preview covers the secure access foundation; operational modules are planned for later phases.</p></details>
<details><summary>Can we try it with our student data?</summary><p>No. Controlled demonstrations use synthetic data. A customer pilot requires separate authorization and readiness.</p></details>
<details><summary>How much does Smart Campus cost?</summary><p>Commercial terms are not finalized. Tell us your school size and requested workflows so we can understand requirements.</p></details>
<details><summary>Does it support Tamil or our school board?</summary><p>Tell us your language, board and report needs. Support for a specific configuration must be confirmed before rollout.</p></details>
</div></section>{cta()}'''

about=intro('Build with purpose. Grow with clarity.','LANIEX Technologies is a product-focused technology initiative. We aim to build software that supports the people responsible for everyday operations.','About LANIEX',button('/contact/','Discuss your requirements'))+f'''
<section class="wrap section split-section"><div>{heading("Our purpose","Technology for the way you work.","We start by understanding how people, records and responsibilities fit together, then build products around the workflows that matter.")}<p>Our approach begins with discovery, progresses through defined requirements and validation, and separates what is ready to demonstrate from what is still planned.</p></div><div class="about-media"><img src="/assets/media/axis-architecture.webp" alt="" width="1200" height="900" loading="lazy"></div></section>
<section class="section tinted"><div class="wrap">{heading("How we work","A responsible product approach.")}{cards([("Discovery","Understand organizations’ needs before defining product scope."),("Defined requirements","Design around the roles, records and operational workflows that matter."),("Staged validation","Validate the defined scope and communicate what is ready separately from the roadmap.")])}</div></section>
<section class="wrap section split-section">{heading("Our first product","LANIEX Smart Campus ERP.","A school-first product in controlled demo preparation, with future workflows planned in stages.")}<div class="small-panel">{mark()}<h3>Explore Smart Campus</h3><p>Understand the current access-control preview and planned school operations.</p>{button("/products/smart-campus/","View product")}</div></section>{cta()}'''

contact=intro('Let’s discuss what your team needs.','Tell us which product or operational challenge you want to explore. Include your organization, role and the best business email address to reply to.','Contact')+f'''
<section class="wrap section contact-grid"><article class="contact-card"><h2>Corporate & product enquiries</h2><p>Reach LANIEX about Smart Campus ERP or other business requirements.</p><p class="contact-email"><a href="{esc(ENQUIRY)}">{MAIL}</a></p>{button(ENQUIRY,"Email LANIEX")}<p class="fine">Opens your email application with a suggested message. Your email is not sent automatically.</p></article><article class="contact-card"><h2>School demo discussion</h2><p>Interested in the controlled Smart Campus preview? Tell us about your school and the workflows you want to improve.</p>{button("/request-demo/","Request demo discussion",True)}</article></section><section class="wrap section compact">{notice()}<p class="fine">{textlink("/privacy/","Website enquiry information")}</p></section>'''

demo=intro('Tell us about your school.','Request a discussion about the controlled Smart Campus preview and planned ERP workflows. Share only business contact information and a short description of your school’s priorities.','Request demo')+f'''
<section class="wrap section contact-grid"><article class="contact-card"><h2>Start a demo enquiry</h2><p>Include the following details in your email:</p><ul class="check-list"><li>Institution name and your role</li><li>Business contact email</li><li>School size (optional)</li><li>Workflows you would like to improve</li></ul>{button(DEMO,"Email demo enquiry")}<p class="fine">Opens your email application with a suggested message. Review and send it yourself. No information is submitted by this site.</p><p>Or write to <a href="mailto:{MAIL}">{MAIL}</a>.</p></article><article class="contact-card demo-summary"><p class="status"><span></span>{STATUS}</p><h2>About the controlled preview</h2><p>Sign-in, verified school and campus context, role-based access decisions and safe context reset with synthetic data.</p>{textlink("/products/smart-campus/","Review the preview scope")}{notice()}</article></section>'''

privacy=intro('Website enquiry information.','This site provides product information and email enquiry links.','Privacy information')+f'''
<section class="wrap section legal-copy"><h2>How email enquiries work</h2><p>The website does not submit an online form, create an account or store the information you type in an email. The enquiry links open your email application; you decide whether to send a message.</p><h2>What to include</h2><p>Please use only the business contact details and information needed to discuss your request. Do not include student data, passwords, confidential records or attachments.</p><h2>Questions about enquiries</h2><p>For questions about your enquiry or handling of information, contact <a href="mailto:{MAIL}">{MAIL}</a>.</p><p class="fine">This page describes the website’s current enquiry mechanism.</p></section>'''

PAGES = {
'/': ('LANIEX Technologies | Software for Real-World Operations','Explore LANIEX Technologies and its first product, Smart Campus ERP, developed with a school-first approach to operational clarity and controlled access.',home,True),
'/products/': ('Technology Products | LANIEX Technologies','Discover LANIEX Smart Campus ERP and learn about our developing product portfolio. Product availability varies by release stage.',products,True),
'/about/': ('About LANIEX Technologies | Our Approach','Learn how LANIEX approaches product development, operational workflows, responsible access and staged validation.',about,True),
'/products/smart-campus/': ('School ERP Software in Tamil Nadu | LANIEX Smart Campus','Explore LANIEX Smart Campus ERP, a school-first product in controlled-demo preparation. Discuss role-based access and planned school workflows.',product,True),
'/contact/': ('Contact LANIEX Technologies | Product Enquiries','Contact LANIEX about Smart Campus ERP, business requirements or product enquiries. Tell us about your organization and priorities.',contact,True),
'/request-demo/': ('Request a Smart Campus ERP Demo | LANIEX','Tell LANIEX about your school and priorities. Request a discussion about the controlled Smart Campus preview and planned ERP workflows.',demo,True),
'/privacy/': ('Website Enquiry Information | LANIEX Technologies','Information about LANIEX website email enquiry links and how to contact us about an enquiry.',privacy,False)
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
  <footer class="site-footer"><div class="wrap footer-main"><div><a href="/" aria-label="LANIEX Technologies home"><img class="footer-logo" src="/assets/brand/laniex-logo-reverse.svg" width="960" height="308" alt="LANIEX Technologies"></a><p>Technology for the way you work.</p></div><div><h2>Company</h2><a href="/about/">About</a><a href="/products/">Products</a><a href="/products/smart-campus/">Smart Campus ERP</a></div><div><h2>Connect</h2><a href="/contact/">Contact</a><a href="/request-demo/">Request demo</a><a href="mailto:{MAIL}">{MAIL}</a><a href="/privacy/">Enquiry privacy</a></div></div><div class="wrap footer-bottom"><p>© 2026 LANIEX Technologies.</p><p>Product availability varies by release stage.</p></div></footer>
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
