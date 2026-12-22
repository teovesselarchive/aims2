"""Location and treatment landing pages with documented AIMS offerings."""
from html import escape
from urllib.parse import quote_plus
from guide import TREATMENTS

SLUGS = dict(zip((t[0] for t in TREATMENTS), (
    'deep-tissue-massage','active-release-techniques','trigger-point-massage',
    'assisted-stretching','iastm','kinesio-taping','compression-boots',
    'percussion-massage','tens','cold-plunge','infrared-sauna')))
NAMES = {'art':'Active Release Techniques (ART)','trigger-point':'Trigger point massage',
         'iastm':'Instrument-assisted soft tissue mobilization (IASTM)',
         'percussion':'Percussion massage','tens':'Electrical stimulation (TENS)'}
CONTEXT = {
 'deep-tissue':('Tell your therapist which areas feel tight, what pressure you prefer and when you usually notice discomfort.','Firm pressure can feel different from one area to the next. You can request lighter pressure at any time.'),
 'art':('Bring an example of the motion that feels restricted, such as reaching overhead or bending your knee.','Your therapist will explain the movement before starting and check in with you as you move.'),
 'trigger-point':('Point out where you notice tenderness and describe what you feel during your normal activities.','Your therapist will ask for feedback while working on the area and may ask you to repeat a movement.'),
 'stretch':('Tell us which positions are difficult and what activity you want to return to.','You stay involved in the stretch and can ask to stop or change the position.'),
 'iastm':('Tell us what area you want to work on and ask to see the tool before your session.','The therapist adjusts the contact and pressure with your feedback. Let them know if you prefer another approach.'),
 'taping':('Describe the activity you plan to do after your appointment and let the therapist know about any sensitivity to adhesives.','Ask how to care for the tape and when to remove it before leaving the studio.'),
 'boots':('Ask your therapist how compression boots fit into your visit and tell them about any relevant health history.','The team can demonstrate the settings and explain what the changing pressure will feel like.'),
 'percussion':('Tell us which areas you want addressed and whether you have tried a massage gun before.','Ask to try the settings and let your therapist know if the sensation is uncomfortable.'),
 'tens':('Tell your therapist whether you have used electrical stimulation before and share relevant medical history.','Ask the team to explain the device and discuss whether this option is appropriate for you before using it.'),
 'plunge':('Ask the Elk Grove team about availability, current temperature and the price of adding a cold plunge.','Discuss any relevant medical conditions with your care team and studio before using the plunge. You can visit for massage without adding it.'),
 'sauna':('Ask the Elk Grove team about availability, session length and the extra cost of the infrared sauna.','Discuss relevant medical conditions with your care team and studio before using the sauna. It is optional and separate from massage pricing.'),
}
META = {
 'locations/elk-grove':('Sports Massage in Elk Grove, CA','Book sports massage at 10471 Grant Line Rd, Unit 170 in Elk Grove. Meet the recovery team, see hours and ask about cold plunge or infrared sauna.'),
 'locations/sacramento':('Sports Massage in Sacramento, CA','Visit AIMS at 1210 G St in Sacramento. Meet Oscar Olguin, view session options, get directions and find the studio phone number.'),
 'treatments':('Sports Massage & Recovery Treatments','Explore hands-on massage, assisted stretching, recovery tools and optional Elk Grove cold plunge and infrared sauna.'),
}
for key,label,copy in TREATMENTS:
    name=NAMES.get(key,label)
    title={'iastm':'IASTM Tool-Assisted Massage','art':'Active Release Techniques (ART)','tens':'Electrical Stimulation (TENS)'}.get(key,name.title())
    local='Elk Grove' if key in ('plunge','sauna') else 'Elk Grove & Sacramento'
    META['treatments/'+SLUGS[key]]=(title+' in '+local, f'Learn how AIMS offers {name.lower()} in {local}, what to expect and how to plan your visit.')

def treatment_path(key):
    return 'treatments/'+SLUGS[key]+'/'

def render(write,button,icon,tel,locations):
    def link(label,href):return f'<a class="link" href="{href}">{escape(label)} {icon("right")}</a>'
    def links(items):return '<div class="seo-links">'+''.join(link(label,href) for label,href in items)+'</div>'
    def cta():return button('Book my intro session','appointments/?visit=intro')
    def wrap(title,lead,body,back):
        return f'<section class="wrap seo-page"><a class="link" href="{back[1]}">{icon("arrow")} {escape(back[0])}</a><h1>{escape(title)}</h1><p class="seo-lead">{escape(lead)}</p>{body}</section>'
    for i,(city,street,zip_code,phone) in enumerate(locations):
        slug=city.lower().replace(' ','-')
        address=f'{street}, {city}, CA {zip_code}'
        q=quote_plus(address)
        info = ('Oscar Olguin and Rodrigo offer online booking at Elk Grove. CJ, a Board Certified Athletic Trainer, sees clients here by phone appointment. Ask the studio about optional cold plunge and infrared sauna add-ons.' if i==0 else 'Oscar Olguin sees clients in Sacramento. You can book your first or return visit online. If you have a question about the Sacramento schedule, contact this location directly.')
        extra=links([('Cold plunge',treatment_path('plunge')),('Infrared sauna',treatment_path('sauna'))]) if i==0 else link('Explore all treatments','treatments/')
        body=f"""<div class="seo-columns"><div>
          <h2>Visit our {city} studio</h2><p>{info}</p>
          <h2>What to expect</h2><p>Start with a 90-minute intro session for $150. Your therapist will ask about your goals and check how you move before planning hands-on treatment and exercises to take home. Return visits are $125 for 60 minutes or $175 for 90 minutes.</p>
          <h2>Explore recovery options</h2><p>Tell us about your training, work or everyday movement. You can discuss deep tissue massage, assisted stretching and other options with your therapist during the session.</p>
          {links([('Deep tissue massage',treatment_path('deep-tissue')),('Assisted stretching',treatment_path('stretch'))])}{extra}
          <div class="seo-actions">{cta()}{link('Meet the therapists','therapists/')}</div>
        </div><aside class="seo-studio"><h2>Address &amp; hours</h2><address>{escape(street)}<br>{city}, CA {zip_code}</address>
         <p>Monday to Friday, 9am–6pm<br>{tel(phone)}</p>
         <iframe class="studio-map" loading="lazy" width="600" height="340" title="Google Maps for AIMS Sports Recovery in {city}" src="https://www.google.com/maps?q={q}&amp;output=embed" referrerpolicy="no-referrer-when-downgrade" allowfullscreen></iframe>
         {link('Get directions','https://www.google.com/maps/dir/?api=1&amp;destination='+q)}
        </aside></div>"""
        write('locations/'+slug,wrap(f'Sports massage in {city}',f'AIMS Sports Recovery in {city}, California offers personalized sports massage and movement-focused care.',body,('Our locations','locations/')))
    cards=''.join(f'<article><h2>{escape(NAMES.get(k,label))}</h2><p>{escape(copy)}</p>{link("Learn about this treatment",treatment_path(k))}</article>' for k,label,copy in TREATMENTS)
    write('treatments',wrap('Our treatments','Explore the techniques and optional recovery services available at AIMS. Your first visit helps us identify an approach suited to your goals.',f'<div class="seo-list">{cards}</div><div class="seo-actions">{cta()}{link("See session pricing","./#pricing")}</div>',('Home','./')))
    for key,label,copy in TREATMENTS:
        name=NAMES.get(key,label);prompt,expect=CONTEXT[key]
        addon=key in ('plunge','sauna')
        available='Available as a separately priced add-on at the Elk Grove studio.' if addon else 'Discuss this treatment with your therapist during your sports massage visit. Availability depends on the studio and your appointment.'
        where=[('Elk Grove studio','locations/elk-grove/')] if addon else [('Elk Grove studio','locations/elk-grove/'),('Sacramento studio','locations/sacramento/')]
        related=[(NAMES.get(k,l),treatment_path(k)) for k,l,_ in TREATMENTS if k!=key and (k in ('plunge','sauna'))==addon][:3]
        body=f"""<div class="seo-columns"><div><h2>How it works at AIMS</h2><p>{escape(copy)}</p>
          <h2>Before your session</h2><p>{escape(prompt)}</p><p>{escape(expect)}</p>
          <h2>Where to book</h2><p>{available}</p>{links(where)}
          <h2>First visit and session pricing</h2><p>{'Ask about pricing and suitability before adding this service to your massage appointment.' if addon else 'The 90-minute intro session costs $150 and includes an assessment, hands-on treatment and exercises to take home. Follow-up visits are $125 for 60 minutes or $175 for 90 minutes.'}</p>
          <div class="seo-actions">{cta()}{link('See all pricing','./#pricing')}</div></div>
          <aside class="seo-studio"><h2>Other options</h2>{links(related)}{link('View all treatments','treatments/')}</aside></div>"""
        write('treatments/'+SLUGS[key],wrap(name,available,body,('Our treatments','treatments/')))
