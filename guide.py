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
GROUPS = [('Hands‑on care',0,4),('Tools & taping',4,9),('Elk Grove extras',9,11)]

# The four tools without a clear studio photograph are illustrated to avoid
# representing equipment from another provider as the studio's own.
VISUALS={
 'deep-tissue':('hands.webp','Firm two-handed pressure on a client’s leg'),
 'art':('hip.webp','The therapist supporting a client’s hip as the leg moves'),
 'trigger-point':('pressure.webp','Applying steady pressure near the shoulder'),
 'stretch':('lift.webp','Oscar supporting a client’s arm during a stretch'),
 'iastm':('scraping.webp','A smooth handheld instrument gliding over the back'),
 'percussion':('percussion.jpg','A percussion massage gun in use at AIMS'),
 'sauna':('elk.webp','Infrared sauna at the Elk Grove studio'),
}
BOOT="""<path d="M-35 26Q-32 11 0 10T35 26L22 166Q22 178 26 185L43 212Q50 231 33 234L-7 232Q-28 225 -25 178Z"/>
 <path d="M-34 27Q0 43 35 26M-32 58Q0 74 32 57M-30 91Q0 104 29 90M-28 120Q0 136 26 120M-26 152Q0 164 23 150M-24 184Q0 198 25 183M-19 216Q18 224 39 209M-22 33L-14 198Q-13 218 5 230"/>"""
SKETCHES={
 'taping':"""<g transform="rotate(-24 215 140)">
 <path d="M71 163V109C71 68 203 68 203 109V163C203 211 71 211 71 163Z"/>
 <ellipse cx="137" cy="109" rx="66" ry="29"/><ellipse cx="137" cy="109" rx="28" ry="13"/>
 <path d="M104 110C105 84 170 84 170 110S105 136 104 110M82 124Q97 117 114 115M161 115Q187 118 192 124"/>
 <path fill="#0e3623" d="M136 138C222 138 254 84 343 129V190C260 145 199 206 136 193"/>
 <path d="M150 151Q209 151 234 134T329 137M150 165Q209 165 234 148T329 151M150 180Q209 180 234 163T329 166" stroke-dasharray="3 6"/>
 </g>""",
 'boots':f"""<g transform="translate(140 16) rotate(8)">{BOOT}</g>
 <g transform="translate(248 7) rotate(-6)">{BOOT}</g>
 <path d="M161 93C201 118 163 204 192 257M220 89C189 127 222 201 196 257"/>""",
 'tens':"""<g transform="rotate(-17 110 100)">
 <rect x="67" y="54" width="82" height="99" rx="15"/><rect x="75" y="62" width="66" height="83" rx="12" stroke-dasharray="2 5"/>
 <path d="M99 143V105Q108 93 117 105V143Z"/><path d="M108 143V188"/></g>
 <g transform="rotate(20 297 109)">
 <rect x="253" y="49" width="86" height="99" rx="15"/><rect x="261" y="57" width="70" height="83" rx="12" stroke-dasharray="2 5"/>
 <path d="M287 138V100Q296 88 305 100V138Z"/><path d="M296 138V179"/></g>
 <path d="M134 184C143 212 201 198 201 229M272 175C246 230 207 188 207 229M199 229H209V242H199ZM204 242V263M167 98H182L194 70L207 128L220 98H233"/>""",
 'plunge':"""<ellipse cx="200" cy="98" rx="131" ry="40"/>
 <path d="M69 98L85 201C94 247 306 247 315 201L331 98M76 140C85 188 316 188 324 140M88 103C116 68 284 68 312 103M144 105Q169 90 200 105T257 105M176 119Q200 110 222 119"/>
 <path d="M92 164L98 206M109 171L114 214M129 178L132 218M153 182L155 222M178 185V224M204 185V224M230 184V224M256 181L254 222M281 174L277 215M305 161L298 205"/>"""
}

def treatment_guide(icon):
    controls,panels=[],[]
    for i,(name,start,end) in enumerate(GROUPS):
        controls.append(f'<button type="button" id="category-{i}" aria-controls="options-{i}" aria-pressed="{str(i==0).lower()}">{escape(name)}</button>')
        rows=[]
        for key,label,copy in TREATMENTS[start:end]:
            short={'iastm':' (IASTM)','tens':' (TENS)'}.get(key,'')
            if key in VISUALS:
                filename,alt=VISUALS[key]
                visual=f'<img src="img/{filename}" alt="{alt}" loading="lazy" decoding="async">'
            else:
                visual=f'<svg viewBox="0 0 400 280" aria-hidden="true" fill="none" stroke="currentColor" stroke-width="2" stroke-linejoin="round" stroke-linecap="round">{SKETCHES[key]}</svg>'
            rows.append(f"""<details class="method" name="method-{i}" id="tech-{key}" {'open' if not rows else ''}>
              <summary><span>{escape(label)}{short}</span>{icon('plus')}</summary>
              <div class="method-visual"><div class="method-picture">{visual}</div><p>{escape(copy)}</p></div></details>""")
        extra='<p class="extra-note">Available for an extra charge at our Elk Grove studio.</p>' if i==2 else ''
        panels.append(f'<div class="method-set" id="options-{i}"><h3>{escape(name)}</h3>{extra}{"".join(rows)}</div>')
    return f"""<section class="methods wrap space" id="treatments" aria-labelledby="treatment-title">
      <div class="method-intro"><h2 id="treatment-title">Treatment guide</h2>
      <p>Tell us what feels tight or painful. We’ll help you choose which techniques to try during your visit.</p></div>
      <div class="method-body">
       <div class="guide-copy">
        <div class="categories" role="group" aria-label="Types of treatment" hidden>{"".join(controls)}</div>
        {"".join(panels)}
       </div>
      </div></section>"""
