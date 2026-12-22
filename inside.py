"""Static AIMS booking, therapist and location pages."""
from urllib.parse import quote_plus


def render_inside(write, button, movie, icon, tel, LOCATIONS, BOOK):
    people = [
        ('oscar', 'Oscar Olguin', 'Owner &amp; sports manual therapist',
         'Oscar grew up playing several sports in Los Angeles. His interest in movement led him to kinesiology and then to Sacramento, where he worked with local gyms. He starts by getting to know how you use your body at work, at home and in training.',
         '<img src="img/oscar-session.webp" width="800" height="900" fetchpriority="high" alt="Oscar Olguin working with a client in Elk Grove">'),
        ('rodrigo', 'Rodrigo', 'Recovery specialist',
         'As a former athlete, Rodrigo knows what it’s like to fit recovery around a demanding training schedule. He works with clients on the movements that matter to them, from getting back on the field to getting through a shift.',
         movie(1216811317,'Meet Rodrigo','Rodrigo at work','rodrigo')),
        ('cj', 'CJ', 'Board Certified Athletic Trainer',
         'CJ studied Health Science at Baylor University and earned her master’s in Athletic Training at the University of Texas at Arlington. She works with athletes of all ages and abilities, with a particular interest in corrective exercise.',
         movie(1216811318,'Meet CJ','CJ at the studio','cj'))
    ]

    profile_links = ''.join(f'<a href="therapists/#{slug}">{name.split()[0]}</a>' for slug,name,*_ in people)
    profiles = ''.join(f"""
    <article class="profile" id="{slug}" aria-labelledby="name-{slug}">
      <div class="portrait">{pic}</div>
      <div class="profile-info">
        <h2 id="name-{slug}">{name}</h2>
        <strong>{role}</strong>
        <span class="profile-place">{icon('pin')} {'Elk Grove &amp; Sacramento' if slug=='oscar' else 'Elk Grove'}{' · By phone only' if slug=='cj' else ''}</span>
        <p>{bio}</p>
        {button('Call to book with CJ','tel:+1'+LOCATIONS[0][-1],'','phone') if slug=='cj' else button('Book online',BOOK)}
      </div>
    </article>""" for slug,name,role,bio,pic in people)

    write('therapists',f"""
<section class="directory" aria-labelledby="team-title">
  <div class="directory-head dark woven"><div class="wrap">
    <h1 id="team-title">Meet your therapists</h1>
    <nav aria-label="Jump to a therapist">{profile_links}</nav>
  </div></div>
  <div class="team-list wrap">{profiles}</div>
</section>""")

    def location(i):
        city,st,z,n = LOCATIONS[i]
        slug = city.lower().replace(' ','-')
        street = quote_plus(f'{st}, {city}, CA {z}')
        directions = 'https://www.google.com/maps/dir/?api=1&amp;destination='+street
        note = ('Book online with Oscar or Rodrigo. For CJ, call the studio. Cold plunge and infrared sauna cost extra.'
                if i==0 else 'Oscar Olguin sees clients at this studio.')
        return f"""
    <article class="studio" id="{slug}" aria-labelledby="place-{slug}">
      <div class="studio-address">
        <h2 id="place-{slug}">{city}</h2>
        <address>{st}<br>{city}, CA {z}</address>
      </div>
      <iframe class="studio-map" loading="lazy" width="600" height="340"
        title="Google Maps for AIMS Sports Recovery in {city}"
        src="https://www.google.com/maps?q={street}&amp;output=embed"
        referrerpolicy="no-referrer-when-downgrade" allowfullscreen></iframe>
      <div class="studio-contact">
        <span>{icon('phone')}{tel(n)}</span>
        <span>{icon('clock')}Mon to Fri, 9am to 6pm</span>
      </div>
      <div class="studio-actions">
        {button('Book a session','appointments/').replace('<a ',f'<a aria-label="Book a session in {city}" ')}
        <a class="link" href="{directions}" aria-label="Get directions to {city}">Get directions</a>
      </div>
      <p class="studio-note">{note} <a class="link" href="locations/{slug}/">View {city} studio details</a></p>
    </article>"""

    write('locations',f"""
<section class="directory" aria-labelledby="studios-title">
  <div class="directory-head dark woven"><div class="wrap">
    <h1 id="studios-title">Our locations</h1>
    <nav aria-label="Jump to a studio">
      <a href="locations/#elk-grove">Elk Grove</a>
      <a href="locations/#sacramento">Sacramento</a>
    </nav>
  </div></div>
  <div class="studio-list wrap">{location(0)}{location(1)}</div>
</section>""")
