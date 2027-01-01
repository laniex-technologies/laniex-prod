"""Public Smart Campus showcase copy; illustrative workflows are clearly separated."""
from html import escape
from engagement import walkthrough

FOUNDATION = [
    ('Secure sign-in', 'Authorized users can sign in, maintain a protected session and sign out securely.'),
    ('Your school, your campus', 'Users can select only the institutions and campuses they are permitted to access.'),
    ('The right access for each role', 'Permissions, enabled modules and the selected school determine which records and actions a user can access.'),
    ('Accountable access', 'The preview includes records of access decisions without revealing confidential information and a safe return to an unselected school context without signing out.'),
]

CAPABILITIES = [
    ('School & academic administration', 'Organize school structures, classes and teaching responsibilities.', [
        'Manage institutions, campuses, administrators and staff permissions, including access changes.',
        'Set academic years and terms, LKG, UKG and Classes 1–12 where applicable, sections and subjects.',
        'Allocate teachers to classes and subjects while keeping academic record history.',
    ]),
    ('Admissions & digital onboarding', 'Make the transition from application to enrolled student easier to manage.', [
        'Import staff, student and guardian records in bulk, with checks for incomplete or duplicate information.',
        'Review admissions, confirm enrollment and place students on class rosters.',
        'Create unique login IDs and send secure, time-limited, single-use email invitations, subject to approved delivery and account policies.',
    ]),
    ('Family, student & staff experiences', 'Give people a clearer view of the information relevant to them.', [
        'School families: one parent-managed account for verified linked children, with a separate view for each child.',
        'Universities: distinct student and parent accounts, with permitted linked information. The wider university academic system is a later roadmap area.',
        'Responsive web portals for authorized student and family information, staff tasks, class rosters, timetables and duties.',
    ]),
    ('Fees, collections & reconciliation', 'Connect fee demands, collections and receipts in an accountable process.', [
        'Term-wise dues for applicable tuition, transport, books, library, lab, hostel, exam and other approved fee categories.',
        'Confirm offline collections, issue receipts and retain correction history.',
        'Online payments through a suitable approved provider, verified payment confirmation, settlement reconciliation and exceptions. No payment service is currently offered.',
    ]),
    ('Attendance, leave & communication', 'Keep the school day organized and families informed.', [
        'Class attendance and authorized corrections; staff attendance according to school policy.',
        'Student, family and staff leave requests with appropriate teacher and headteacher approval.',
        'Digital diary, homework and tasks, targeted circulars with acknowledgements and approved in-app notifications.',
    ]),
    ('Timetables & examinations', 'Coordinate classes, exam rooms, eligible students and invigilators.', [
        'Class and staff timetables with checks for scheduling conflicts and controlled publication.',
        'Exam schedules, hall allocation and capacity-aware seat allotment.',
        'Invigilator eligibility and conflict checks; individual hall ticket generation, review, private publication and revision.',
    ]),
    ('Academic results & management insight', 'Bring reviewed academic records and everyday school information together.', [
        'Teacher marks entry, valid score ranges, missing or absent status and reviewed corrections.',
        'Publish approved results, report cards and term-wise academic records.',
        'Management dashboards for authorized enrollment, attendance, dues, collections and results, with consistent totals.',
    ]),
    ('Institutional access & service management', 'Help institutions manage authorized module access and protect continuity.', [
        'Institution subscription and module access, validity, suspension and reactivation, with role and record permissions.',
        'Accountable business operations, scope protection, safe context reset and isolated sample-data cleanup.',
        'Service monitoring, protected connections, backup and recovery, and carefully reviewed service changes.',
    ]),
]

ROLES = [
    ('Platform administrator','Manages institutional onboarding, permitted school access and subscription selection.','No routine access to individual student records.'),
    ('School administrator','Organizes academic structures, imports, class rosters and staff responsibilities.','Assigned schools and campuses only.'),
    ('Admissions team','Reviews applications, checks student and guardian details and manages permitted enrollment.','Fee and marks changes require separate authority.'),
    ('Accounts team','Prepares dues, records confirmed collections, issues receipts and reviews payment differences.','Results publication is a separate responsibility.'),
    ('Class teacher','Works with assigned classes, attendance, diary, homework, leave decisions and marks submission.','Assigned class, subject and campus.'),
    ('Examination coordinator','Plans schedules, rooms, seats and staff duties, then reviews individual hall tickets.','Separate authority for results publication.'),
    ('Principal & management','Reviews relevant attendance, enrollment, collection and academic summaries.','Restricted to authorized school information.'),
    ('School family','Uses a verified family account to view linked children’s published records and school information.','No access to unrelated children or unpublished records.'),
    ('University student & parent','Uses separate accounts for own or verified linked academic information.','No impersonation or automatic access.'),
    ('Staff member','Views authorized own profile, roster, timetable and duties, including applicable leave and attendance.','Other staff records remain private.'),
]

FUTURE = [
    ('Student lifecycle & finance','Admission enquiries, promotion, transfer and exit; extended concessions and refund or reversal workflows.'),
    ('School engagement','Events, assigned tasks and progress shared through circulars; wider parent–teacher engagement, interventions, meetings and grievances.'),
    ('Advanced examinations & analytics','Scheduling optimization, exam attendance, answer-sheet reconciliation and evaluation; achievement, rank and extended analysis.'),
    ('Transport & campus services','Transport attendance, route visibility and approaching, boarding and arrival alerts; library, laboratory, hostel, visitor, pickup, health and inventory operations.'),
    ('Staff & management reporting','Advanced staff administration, richer management reporting and business intelligence.'),
    ('Mobile & connected devices','Role-based Android and mobile applications for students, parents and staff; biometric attendance and RFID for attendance, transport and library use.'),
    ('Integrations & wider services','Government reporting, advanced system and device integrations, wider subscription billing and invoicing, language options, approved automation and AI, and onboarding extensions.'),
    ('Higher education','A wider college and university academic model, including programme, credit and GPA workflows where confirmed.'),
]

def _e(s): return escape(s, quote=True)

def cards(items, class_name='sc-cap-grid', expand=False):
    out=[]
    for title, desc, *bullets in items:
        detail=''
        if bullets:
            detail='<ul>' + ''.join(f'<li>{_e(x)}</li>' for x in bullets[0]) + '</ul>'
            if expand:
                detail=f'<details class="sc-details"><summary aria-label="View details for {_e(title)}">View details</summary>{detail}</details>'
        out.append(f'<article class="sc-cap-card"><h3>{_e(title)}</h3><p>{_e(desc)}</p>{detail}</article>')
    return f'<div class="{class_name}">'+''.join(out)+'</div>'

def roles():
    return '<div class="sc-role-grid">'+''.join(
        f'<article class="sc-role"><h3>{_e(role)}</h3><p>{_e(flow)}</p><p class="sc-boundary">{_e(boundary)}</p></article>'
        for role, flow, boundary in ROLES)+'</div>'

def render_showcase(button, crumbs, heading, notice, cta, mark):
    return f'''
<section class="sc-hero">
  <div class="wrap">
    {crumbs([('Home','/'),('Products','/products/'),('Smart Campus ERP','/products/smart-campus/')])}
    <div class="sc-hero-grid">
      <div class="sc-hero-copy">
        <div class="sc-product-line">{mark()}<span>LANIEX Smart Campus ERP</span></div>
        <h1>School operations.<br>One connected vision.</h1>
        <p class="lede">Designed around the everyday needs of school leaders, teachers, families and administration teams. Explore verified access features and discover the solutions envisioned for academics, finance and engagement.</p>
        <div class="actions">{button('/request-demo/','Request a Demo')}{button('#concepts','Explore the experience',True)}</div>
        <p class="sc-hero-note">Explore the guided illustration or discuss a personalized demonstration. Verified access features use sample data.</p>
      </div>
      <figure class="sc-vision">
        <img src="/assets/media/axis-architecture.webp" width="1200" height="900" alt="" fetchpriority="high">
        <figcaption><strong>Designed around the school day.</strong><span>Academic operations · Family engagement · School administration</span><small>Solution vision — planned workflows</small></figcaption>
      </figure>
    </div>
  </div>
</section>
<nav class="sc-section-nav" aria-label="Smart Campus sections"><div class="wrap sc-section-nav-inner">
  <a href="#problems">School challenges</a><a href="#preview">Verified capabilities</a><a href="#roadmap">Solution roadmap</a><a href="#journeys">Who it is for</a><a href="#concepts">Solution previews</a><a href="#future">Looking ahead</a>
</div></nav>
<section class="wrap section sc-section" id="problems">
  {heading('For modern school operations','Less fragmentation. More clarity.','The Smart Campus solution roadmap is designed around the challenges that schools face in their everyday work.')}
  <div class="sc-problem-grid">
    <article><h3>Connected records</h3><p>Bring admissions, class lists and verified family information together instead of relying on disconnected spreadsheets.</p></article>
    <article><h3>Informed families</h3><p>Give teachers and families a clearer channel for attendance, diary, homework and school announcements.</p></article>
    <article><h3>Accountable collections</h3><p>Connect fee dues, confirmed payments and receipts so teams can review collections with greater clarity.</p></article>
    <article><h3>Coordinated examinations</h3><p>Plan schedules, halls, seating, staff duties and reviewed academic results within related workflows.</p></article>
  </div>
</section>
<section class="sc-foundation" id="preview"><div class="wrap section sc-section">
  {heading('Verified capabilities','Confidence starts with the right access.','The secure access features below have been verified with sample data. They protect institutional boundaries and help keep access accountable.')}
  {cards(FOUNDATION, 'sc-foundation-grid')}
  <div class="sc-foundation-cta"><p>Explore secure sign-in and school access in an arranged demonstration using sample data.</p>{button('/request-demo/','Discuss a demo',True)}</div>
</div></section>
<section class="wrap section sc-section" id="roadmap">
  {heading('Solution roadmap','A more connected school experience.','Explore the planned solutions for Smart Campus ERP. The following are planned school workflows, illustrated here to explain the intended business outcomes.')}
  {cards(CAPABILITIES,'sc-cap-grid',True)}
</section>
<section class="section tinted sc-section" id="journeys"><div class="wrap">
  {heading('Who it is for','Designed for the people behind every school.','The proposed role experiences illustrate how teams and families could work within authorized boundaries.')}
  {roles()}
</div></section>
<div id="concepts" class="tinted">{walkthrough(button)}</div>
<section class="section tinted sc-section" id="future"><div class="wrap">
  {heading('Looking ahead','A broader campus experience.','These are longer-term roadmap areas, separate from the planned school workflows above. Availability and integration details are not confirmed.')}
  {cards(FUTURE,'sc-future-grid')}
</div></section>
<section class="wrap section faq sc-section" id="faq">
  {heading('Smart Campus enquiries','Frequently asked questions.')}
  <div class="faq-list">
    <details><summary>Is the full school ERP available?</summary><p>The arranged demonstration focuses on verified sign-in and authorized school access. The other solution workflows are on the product roadmap.</p></details>
    <details><summary>Can we try it with our student data?</summary><p>No. The guided preview uses sample data. Customer pilots and real school information require separate arrangements and approval.</p></details>
    <details><summary>Are mobile apps and biometric devices available?</summary><p>Native mobile apps, biometric and RFID workflows are longer-term roadmap areas. Responsive web portals are planned.</p></details>
    <details><summary>Can a family use one account?</summary><p>A school family account for verified linked children is planned. University students and parents would use separate accounts with permitted access.</p></details>
    <details><summary>How can we discuss commercial terms?</summary><p>Tell us about your school size and requirements so we can understand your priorities.</p></details>
    <details><summary>Does it support Tamil or our school board?</summary><p>Tell us about your language, board and reporting needs. Specific configuration support must be confirmed.</p></details>
  </div>
</section>
<section class="cta-band" id="demo"><div class="wrap cta-inner"><div><h2>Let’s talk about your school.</h2><p>Share your institutional priorities for a personalized demonstration and explore the illustrated workflows.</p></div>{button('/request-demo/','Request a Demo')}</div></section>'''
