"""The AIMS appointment guide. Scheduling stays with the booking provider."""


def visit_options(icon):
    return f"""<a href="appointments/?visit=team" data-visit-to="team">
          <span><b>I’m new to AIMS</b>90-minute Intro Session</span>
          <strong>$150</strong>{icon('right')}
        </a>
        <a href="appointments/?visit=returning" data-visit-to="returning">
          <span><b>I’m a returning client</b>60 or 90 minutes</span>
          <strong><small>From</small> $125</strong>{icon('right')}
        </a>"""


def quick_visit(icon,call):
    return f"""<dialog id="quick-visit" aria-labelledby="quick-title">
      <div class="quick-body">
        <div class="quick-title"><h2 id="quick-title">Book a session</h2>
          <button type="button" aria-label="Close booking options">{icon('close')}</button>
        </div>
        <div class="quick-options">{visit_options(icon)}</div>
        <div class="quick-call">{call('Book a free 10-minute call')}</div>
      </div>
    </dialog>"""


def render_visits(write, button, call, icon, tel, LOCATIONS, BOOK, CALL):
    def team_video(name, video):
        return f"""<a class="vr-watch" data-film="{video}" href="https://vimeo.com/{video}"
            aria-label="Watch {name}’s introduction">{icon('play')} Watch</a>"""

    studios = ' &amp; '.join(city for city, *_ in LOCATIONS)
    write('appointments', f"""
<section class="wrap visit-guide" aria-labelledby="vr-title" data-visit-guide>
  <div class="vr-copy">
    <div class="vr-head">
      <div class="vr-meter">
        <progress max="3" value="1" aria-label="Booking progress"></progress>
        <span id="vr-step">Step 1 of 3</span>
      </div>
      <a class="vr-back" href="appointments/" data-visit-back hidden>
        {icon('right')} <span>Back</span>
      </a>
    </div>
    <h1 tabindex="-1" aria-describedby="vr-step" id="vr-title">Book a session</h1>

    <div data-visit-panel="start" data-title="Book a session" data-step="1" data-total="3">
      <p class="vr-lead">Is this your first visit to AIMS?</p>
      <div class="vr-options">
        {visit_options(icon)}
      </div>
      <noscript>
        <style>.visit-guide .vr-options,.visit-guide .vr-head {{display:none}}</style>
        <p>Start with a 90-minute Intro Session for $150. Returning clients can book 60 minutes for $125 or 90 minutes for $175.</p>
        <div class="vr-actions">{button('See available times',BOOK)}</div>
      </noscript>
    </div>

    <div data-visit-panel="team" data-title="Meet the team" data-step="2" data-total="3" hidden>
      <p class="vr-lead">You’ll choose your therapist when you book.</p>
      <div class="vr-team">
        <article>
          <div><h2>Oscar Olguin</h2><p>Owner and sports manual therapist. Oscar draws on his kinesiology training to assess how you move at work and in the gym.</p></div>
        </article>
        <article>
          <div><h2>CJ</h2><p>CJ is a Board Certified Athletic Trainer who helps athletes of all levels practice corrective exercises.</p></div>
          {team_video('CJ',1216811318)}
        </article>
        <article>
          <div><h2>Rodrigo</h2><p>A former athlete and recovery specialist, Rodrigo helps you fit recovery around training and long shifts.</p></div>
          {team_video('Rodrigo',1216811317)}
        </article>
      </div>
      <div class="vr-actions" data-visit-to="intro">
        {button('Continue to my intro session','appointments/?visit=intro')}
      </div>
    </div>

    <div data-visit-panel="intro" data-title="Intro session" data-step="3" data-total="3" hidden>
      <div class="vr-rates">
        <div><span>90 minutes</span><strong>$150</strong></div>
      </div>
      <p class="vr-lead">We’ll assess how you move, work on the areas that bother you and practice exercises you can do at home.</p>
      <p class="vr-note">On the calendar, choose the Intro Session and your preferred studio, therapist and time.</p>
      <div class="vr-actions">
        {button('Book my intro session',BOOK)}
        <a class="link" href="appointments/?visit=team" data-visit-to="team">Meet the therapists</a>
      </div>
    </div>

    <div data-visit-panel="returning" data-title="Welcome back" data-step="2" data-total="2" hidden>
      <div class="vr-rates">
        <div><span>60 minutes</span><strong>$125</strong></div>
        <div><span>90 minutes</span><strong>$175</strong></div>
      </div>
      <p class="vr-lead">Choose your session length, studio, therapist and time on the calendar.</p>
      <div class="vr-actions">{button('Book my next session',BOOK)}</div>
    </div>

    <div class="vr-help">Questions first? {call('Book a free 10-minute call')}</div>
  </div>
  <figure class="vr-photo">
    <div>
      <img data-visit-photo="start" class="active" src="img/assessment.webp" width="920" height="988" alt="Oscar reviewing a movement assessment with a client">
      <img data-visit-photo="team" src="img/calf.webp" alt="Oscar working with a client in Elk Grove" aria-hidden="true">
      <img data-visit-photo="intro" src="img/hands.webp" alt="Hands-on work during a sports massage" aria-hidden="true">
      <img data-visit-photo="returning" src="img/exercise.webp" alt="A client practicing a supported exercise" aria-hidden="true">
    </div>
    <figcaption>
      <a href="locations">{icon('pin')} {studios}</a>
      <span>Mon to Fri, 9am to 6pm</span>
    </figcaption>
  </figure>
</section>""")
