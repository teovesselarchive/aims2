"""Static AIMS booking, therapist and location pages."""
from urllib.parse import quote_plus


def render_inside(write, button, call, movie, icon, tel, LOCATIONS, BOOK):
    write('appointments', f"""
<section class="wrap booking" aria-labelledby="book-title">
  <div class="book-view">
    <a href="locations" class="book-locations">{icon('pin')} Elk Grove &amp; Sacramento</a>
    <h1 id="book-title">Book a session</h1>
    <div id="visit-choice">
      <p>Is this your first visit to AIMS?</p>
      <div class="choose">
        <a href="appointments?visit=intro" data-choice="intro">
          <span><b>I’m new to AIMS</b>90-minute Intro Session</span>
          <strong>$150</strong>{icon('chevron')}
        </a>
        <a href="appointments?visit=returning" data-choice="returning">
          <span><b>I’m a returning client</b>60 or 90 minutes</span>
          <strong>From $125</strong>{icon('chevron')}
        </a>
      </div>
    </div>
    <div class="visit" id="intro" hidden>
      <button class="back" data-choice="">{icon('chevron')} Change visit type</button>
      <h2 tabindex="-1">Intro session</h2>
      <strong>90 minutes · $150</strong>
      <p>We’ll assess how you move, work on the areas that need attention and show you exercises to take home.</p>
      <p>Choose the Intro Session, studio, therapist and time on our scheduling page.</p>
      <div class="actions">
        {button("Continue to booking",BOOK,"","calendar")}
        <a class="link team-link" href="therapists">Meet the therapists</a>
      </div>
    </div>
    <div class="visit" id="returning" hidden>
      <button class="back" data-choice="">{icon('chevron')} Change visit type</button>
      <h2 tabindex="-1">Welcome back</h2>
      <strong>60 minutes · $125 &nbsp; / &nbsp; 90 minutes · $175</strong>
      <p>Choose your session length, studio, therapist and time on our scheduling page.</p>
      {button("Continue to booking",BOOK,"","calendar")}
    </div>
    <noscript><p><a href="{BOOK}" class="link">Open appointment scheduler</a></p></noscript>
    <div class="booking-help">Have questions? {call("Book a free 10-minute call")}</div>
  </div>
  <div class="booking-shot">
    <img class="booking-img" src="img/hands.webp" alt="A therapist working on a client’s leg at AIMS" width="920" height="988">
  </div>
</section>""")

    people = [
        ('oscar', 'Oscar Olguin', 'Owner &amp; sports manual therapist',
         'Oscar grew up playing several sports in Los Angeles. His interest in movement led him to kinesiology and then to Sacramento, where he worked with local gyms. He starts by getting to know how you use your body at work, at home and in training.',
         '<img src="img/oscar.webp" width="500" height="521" alt="Oscar Olguin working with a client">'),
        ('cj', 'CJ', 'Board Certified Athletic Trainer',
         'CJ studied Health Science at Baylor University and earned her master’s in Athletic Training at the University of Texas at Arlington. She works with athletes of all ages and abilities, with a particular interest in corrective exercise.',
         movie(1216811318,'Meet CJ','CJ coaching an exercise','mono')),
        ('rodrigo', 'Rodrigo', 'Recovery specialist',
         'As a former athlete, Rodrigo knows what it’s like to fit recovery around a demanding training schedule. He works with clients on the movements that matter to them, from getting back on the field to getting through a shift.',
         movie(1216811317,'Meet Rodrigo','Rodrigo at work','mono'))
    ]

    profiles = ''.join(f"""
    <article class="profile" id="{slug}" aria-labelledby="name-{slug}">
      <div class="portrait">{pic}</div>
      <div class="profile-info">
        <h2 id="name-{slug}">{name}</h2>
        <strong>{role}</strong>
        <p>{bio}</p>
        {button('Book a session')}
      </div>
    </article>""" for slug,name,role,bio,pic in people)

    write('therapists',f"""
<section class="wrap directory" aria-labelledby="team-title">
  <div class="directory-head">
    <h1 id="team-title">Meet the team</h1>
    <nav aria-label="Jump to a therapist">
      <a href="therapists/#oscar">Oscar</a>
      <a href="therapists/#cj">CJ</a>
      <a href="therapists/#rodrigo">Rodrigo</a>
    </nav>
  </div>
  <div class="team-list">{profiles}</div>
</section>""")

    def location(i):
        city,st,z,n = LOCATIONS[i]
        slug = city.lower().replace(' ','-')
        street = quote_plus(f'{st}, {city}, CA {z}')
        directions = 'https://www.google.com/maps/dir/?api=1&amp;destination='+street
        return f"""
    <article class="studio" id="{slug}" aria-labelledby="place-{slug}">
      <h2 id="place-{slug}">{city}</h2>
      <div class="studio-info">
        <address>{st}<br>{city}, CA {z}</address>
        <div>{tel(n)}<br>Mon to Fri, 9am to 6pm</div>
      </div>
      {'<p>Cold plunge and infrared sauna available as add-ons.</p>' if i==0 else ''}
      <div class="actions">
        {button('Get directions',directions,'','pin')}
        <a class="link" href="appointments">Book a session</a>
      </div>
      <iframe loading="lazy" title="Map of AIMS Sports Recovery in {city}" src="https://www.google.com/maps?q={street}&amp;output=embed" referrerpolicy="no-referrer-when-downgrade" allowfullscreen></iframe>
    </article>"""

    write('locations',f"""
<section class="wrap directory" aria-labelledby="studios-title">
  <div class="directory-head">
    <h1 id="studios-title">Our locations</h1>
    <nav aria-label="Jump to a studio">
      <a href="locations/#elk-grove">Elk Grove</a>
      <a href="locations/#sacramento">Sacramento</a>
    </nav>
  </div>
  <div class="studio-list">{location(0)}{location(1)}</div>
</section>""")
