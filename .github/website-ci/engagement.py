"""Customer-facing corporate and enquiry presentation. No runtime secrets."""
from html import escape as e

# Planned journeys use only synthetic labels. Verified access is explicitly bounded.
JOURNEYS = [
    ('01','Admissions','Admissions & staff onboarding','Start with scattered records, not another manual register.','A proposed review-led onboarding journey brings student, staff and guardian details together before creating authorized accounts.', ['Import sample records','Review matches and class assignments','Prepare authorized invitations'],['Student & staff lists','Guardian relationships','Review before invitation'],'Reduce repeated data entry and make access responsibility clearer.'),
    ('02','Administration','Academic administration','Keep the academic year organized.','A planned school administrator workspace connects terms, classes, subjects and teacher assignments.', ['Define year and classes','Assign subjects and teachers','Review the school timetable'],['Academic year','Classes & subjects','Teacher assignments'],'Help administrators coordinate classroom responsibilities from one place.'),
    ('03','Teacher','Attendance & leave','Make the school day easier to follow.','A proposed teacher journey combines class attendance, leave decisions and school communication.', ['Open assigned class','Record attendance or review leave','Share relevant school information'],['Class register','Leave requests','Diary & homework'],'Give teachers and families a clearer shared record of the school day.'),
    ('04','Accounts','Fees & payment records','Connect dues, collections and receipts.','A planned accounts workflow brings term fees and confirmed collections together, with online payments subject to an approved provider.', ['Review applicable dues','Confirm collection or payment','Issue a receipt and reconcile'],['Fee schedule','Collections','Receipts & reconciliation'],'Make it easier to trace payments and review outstanding balances.'),
    ('05','Examinations','Exam operations','Coordinate the exam day before it begins.','An illustrative examination workflow connects schedules, hall capacity, seat assignments, invigilation and hall-ticket review.', ['Prepare exam timetable','Review seats and invigilators','Review individual hall tickets'],['Exam sessions','Rooms & seats','Invigilation & hall tickets'],'Give coordinators an orderly view of examination responsibilities.'),
    ('06','Family','Parent & student engagement','Give families a clearer view of the school day.','A planned family experience uses linked children and authorized published information; separate university student and parent access is also planned.', ['Choose a linked child','Review published school information','Follow homework and announcements'],['Attendance & diary','Timetable','Fees & results'],'Help families find information relevant to their own children.'),
    ('07','Leadership','Management dashboards','Bring school priorities into focus.','A proposed management experience brings authorized enrollment, attendance, fees and academic summaries together for review.', ['Choose authorized school scope','Review school-wide summaries','Identify items needing follow-up'],['Enrollment & attendance','Dues & collections','Academic results'],'Support operational decisions with consistent, reviewed records.'),
    ('08','Access','Secure institutional access','Start with the right people and the right school.','The underlying sign-in, authorized school/campus selection, scoped access and context reset have been verified with sample data. This illustration is not a live application.', ['Sign in as an authorized user','Choose an allowed institution and campus','Return safely to an unselected context'],['Secure sign-in','School & campus','Role-based access'],'Keep institutional records separated and access accountable.'),
]

def walkthrough(button, intro=True):
    header = '''<div class="section-heading"><p class="eyebrow">Guided walkthrough</p><h2>Explore a day at Smart Campus.</h2><p>Choose a school responsibility to see how the proposed workflow could support your team. Illustrations use fictional labels, are not live ERP screens and do not create accounts. The access foundation has been verified with sample data.</p></div>''' if intro else ''
    nav = ''.join(f'<button type="button" class="journey-choice" data-journey-choice="{i}" aria-pressed="{"true" if i==0 else "false"}">{e(row[1])}</button>' for i,row in enumerate(JOURNEYS))
    panels=[]
    for i,(_,role,title,challenge,desc,steps,tiles,benefit) in enumerate(JOURNEYS):
        qualifier='Illustration of verified access' if i==7 else 'Planned solution illustration'
        panels.append(f'''<article class="journey-scene" data-journey-panel="{i}" id="journey-{i+1}">
          <div class="journey-story"><p class="journey-label">{e(qualifier)}</p><h3>{e(title)}</h3><p class="journey-challenge">{e(challenge)}</p><p>{e(desc)}</p><ol class="journey-steps">{''.join(f'<li>{e(x)}</li>' for x in steps)}</ol><p class="journey-benefit"><strong>Intended benefit</strong> {e(benefit)}</p></div>
          <figure class="journey-visual"><figcaption><img src="/assets/brand/laniex-symbol.svg" width="36" height="36" alt=""><div><strong>Smart Campus</strong><small>{e(role)} workspace · concept</small></div></figcaption><div class="journey-canvas"><div class="journey-canvas-head"><span>{e(title)}</span><small>Illustrative workflow</small></div><div class="journey-tiles">{''.join(f'<div class="journey-tile"><span class="journey-item-icon" aria-hidden="true">{j+1:02}</span><div><strong>{e(tile)}</strong><small>{e(steps[j])}</small></div></div>' for j,tile in enumerate(tiles))}</div><div class="journey-canvas-note">Fictional example · No live actions</div></div></figure>
        </article>''')
    return f'''<section class="wrap section engagement-walk" id="walkthrough" data-walkthrough>{header}<div class="journey-nav" aria-label="Choose a walkthrough" hidden>{nav}</div><div class="journey-panels">{''.join(panels)}</div><div class="journey-controls" hidden><button type="button" class="button secondary" data-journey-prev>Previous</button><p aria-live="polite" data-journey-counter>1 of {len(JOURNEYS)}</p><button type="button" class="button" data-journey-next>Next</button></div><div class="journey-end"><p>Have a specific workflow in mind? Let’s explore your institution’s needs together.</p>{button('/request-demo/','Request a Demo')}</div></section>'''

def demo_form():
    # Checked-in static preview is deliberately closed. No data entry, POST, or
    # confirmation is possible. Opening needs a reviewed server and config change.
    return '''<section class="wrap section enquiry-section" id="enquiry">
      <div class="enquiry-layout"><article class="enquiry-card">
      <h2>Request a personalized demonstration</h2><p>We use just the contact details needed to arrange a conversation about your institution.</p>
      <div class="enquiry-state" id="enquiry-availability"><strong>Enquiries are not open at present.</strong><p>In the meantime, explore the guided product walkthrough below. No information will be collected on this page.</p></div>
      <form id="demo-enquiry" class="enquiry-form" method="post" action="/api/enquiries" autocomplete="off" data-accepting="false" aria-describedby="enquiry-availability enquiry-privacy">
        <fieldset disabled><legend class="visually-hidden">Your institution and contact details</legend>
        <div class="enquiry-fields">
          <label>Full name<input name="fullName" type="text" maxlength="100" autocomplete="name" required placeholder="Your name"></label>
          <label>Institution name<input name="institutionName" type="text" maxlength="160" autocomplete="organization" required placeholder="Institution name"></label>
          <label>Institution type<select name="institutionType" required><option value="">Select institution type</option><option value="school">School</option><option value="college">College</option><option value="university">University</option><option value="other">Other educational institution</option></select></label>
          <label>Designation<input name="designation" type="text" maxlength="100" autocomplete="organization-title" required placeholder="Your role"></label>
          <label>Email address<input name="email" type="email" maxlength="254" autocomplete="email" required placeholder="name@example.org"></label>
          <label>Contact number<input name="phone" type="tel" maxlength="25" autocomplete="tel" inputmode="tel" required placeholder="+91 …"></label>
        </div>
        <p class="fine" id="enquiry-privacy">Use business contact information only. See our <a href="/privacy/">enquiry privacy information</a>. Do not enter student records or confidential information.</p>
        <button class="button enquiry-submit" type="submit">Request a personalized demo <span aria-hidden="true">↗</span></button>
        </fieldset>
        <p class="enquiry-feedback" role="status" aria-live="polite" hidden></p>
      </form>
      <div class="enquiry-received" hidden><h3 tabindex="-1">Your enquiry has been received.</h3><p>Thank you. Explore the illustrated walkthrough while our team reviews your enquiry. This does not create an ERP account or confirm a demonstration appointment.</p><a class="button" href="#walkthrough">Start guided walkthrough <span aria-hidden="true">→</span></a></div>
      <noscript><p class="fine">The enquiry form requires JavaScript and an available receiving service. The walkthrough remains available without JavaScript.</p></noscript>
      </article><aside class="enquiry-aside"><div class="enquiry-aside-top"><img src="/assets/brand/laniex-symbol.svg" width="48" height="48" alt=""><h2>Make your demonstration relevant.</h2><p>Discover the workflows that matter before speaking with our team.</p></div><ol class="enquiry-journey"><li><strong>Explore the solutions</strong><span>Learn how Smart Campus is designed around everyday school challenges.</span></li><li><strong>Tell us about your institution</strong><span>Share the minimum business contact details once enquiries open.</span></li><li><strong>Personalized conversation</strong><span>Discuss the right workflows and an arranged demonstration. No direct access to the ERP environment is provided.</span></li></ol><a class="button secondary" href="#walkthrough">Explore the walkthrough now <span aria-hidden="true">→</span></a></aside></div>
    </section>'''
