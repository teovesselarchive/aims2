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
GROUPS = [('Hands-on care',0,4),('Tools & taping',4,9),('Elk Grove add-ons',9,11)]


def treatments(icon):
    from local_pages import treatment_path
    columns=[]
    for name,start,end in GROUPS:
        rows=[]
        for key,label,copy in TREATMENTS[start:end]:
            short={'iastm':' (IASTM)','tens':' (TENS)'}.get(key,'')
            rows.append(f"""<details class="method" id="tech-{key}">
              <summary>{escape(label)}{short}{icon('plus')}</summary>
              <p>{escape(copy)} <a class="link" href="{treatment_path(key)}">About {escape(label)}{short}</a></p></details>""")
        note='<p class="extra-note">Optional, priced separately.</p>' if start==9 else ''
        columns.append(f'''<div class="method-family">
          <h3><span>{escape(name)}</span><button type="button" hidden aria-expanded="true" aria-controls="methods-{start}">{escape(name)}{icon('chevron')}</button></h3>
          <div id="methods-{start}">{"".join(rows)}{note}</div></div>''')
    return f"""<section class="methods wrap" id="treatments" aria-labelledby="treatment-title">
      <div class="section-head method-intro">
       <h2 id="treatment-title">Our treatments</h2>
       <p>No need to choose a technique before you book. Your therapist will recommend what fits your goals.</p>
      </div>
      <div class="treatment-list">{"".join(columns)}</div>
    </section>"""
