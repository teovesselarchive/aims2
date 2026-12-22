"""Visitors can read all care options without scripting. Fragments also work from the ticker."""
from html import escape

# Short names stay readable while the announcement moves.
TREATMENTS = [
    ('deep-tissue','Deep tissue massage','We work slowly along a muscle using firm pressure. Tell us how it feels so we can ease up or go deeper.'),
    ('art','Active release (ART)','ART stands for Active Release Techniques. Your therapist holds a spot on a muscle while you move. For example, you might bend and straighten your knee as they work on your thigh.'),
    ('trigger-point','Trigger point work','A trigger point is a tender spot in a muscle. We apply steady pressure there and check how it feels when you move again.'),
    ('stretch','Assisted stretching','Your therapist supports your arm or leg as you move into a stretch. You decide how far to go, then practice a version you can do at home.'),
    ('iastm','Tool-assisted massage','Instrument-assisted soft tissue mobilization (IASTM) is a way of applying pressure with a smooth handheld tool. Your therapist glides the edge along a muscle or tendon and adjusts the pressure with you.'),
    ('taping','Kinesio taping','Your therapist applies strips of stretchy tape to your skin. The tape moves with you as you bend, reach or walk.'),
    ('boots','Compression boots','You rest with your legs inside padded sleeves. Different sections fill with air and release in sequence, creating a rolling squeeze along your legs.'),
    ('percussion','Hypervolt+ massage gun','Your therapist moves a handheld device along a muscle. You’ll feel a series of quick taps. You can ask to change the intensity.'),
    ('tens','Electrical stimulation','TENS stands for transcutaneous electrical nerve stimulation. Small pads on your skin deliver gentle electrical pulses. You may feel a light tingling sensation.'),
    ('plunge','Cold plunge','You spend a short time in a tub of chilled water. Ask the Elk Grove team about the temperature, timing and extra cost before adding it to your visit.'),
    ('sauna','Infrared sauna','You sit in a cabin where infrared panels warm your body directly. The Elk Grove team can explain how a session works and what it costs to add one.'),
]
GROUPS = [
    ('Hands-on care',0,4,'tape','A therapist applying pressure with both hands'),
    ('Tools & taping',4,9,'consult','Oscar discussing treatment options with a client'),
    ('Elk Grove extras',9,11,'elk','The sauna and treatment table at the Elk Grove studio')
]

def treatment_guide(icon):
    controls,panels,stills=[],[],[]
    for i,(name,start,end,photo,alt) in enumerate(GROUPS):
        controls.append(f'<button type="button" id="category-{i}" aria-controls="options-{i}" aria-pressed="{str(i==0).lower()}">{escape(name)}</button>')
        stills.append(f'<img src="img/{photo}.webp" loading="lazy" decoding="async" alt="{alt}">')
        rows=[]
        for key,label,copy in TREATMENTS[start:end]:
            short={'iastm':' (IASTM)','tens':' (TENS)'}.get(key,'')
            rows.append(f"""<details class="method" name="method-{i}" id="tech-{key}" {'open' if not rows else ''}>
              <summary><span>{escape(label)}{short}</span>{icon('plus')}</summary><p>{escape(copy)}</p></details>""")
        extra='<p class="extra-note">Available for an extra charge at our Elk Grove studio.</p>' if i==2 else ''
        panels.append(f'<div class="method-set" id="options-{i}"><h3>{escape(name)}</h3>{extra}{"".join(rows)}</div>')
    return f"""<section class="methods wrap space" id="treatments" aria-labelledby="treatment-title">
      <div class="method-intro"><h2 id="treatment-title">Treatment guide</h2>
      <p>You don’t need to pick a technique before you book. Tell us what feels tight or painful and we’ll choose what to try together.</p></div>
      <div class="method-body">
       <figure class="guide-photo">{"".join(stills)}</figure>
       <div class="guide-copy">
        <div class="categories" role="group" aria-label="Types of treatment" hidden>{"".join(controls)}</div>
        {"".join(panels)}
       </div>
      </div></section>"""
