"""The AIMS appointment guide. Scheduling stays with the booking provider."""


def visit_options(BOOK):
    return f"""<a href="appointments/?visit=intro" data-visit-to="intro">
          <span><b>I’m new to AIMS</b>90-minute Intro Session</span>
          <strong>$150</strong>
        </a>
        <a href="{BOOK}" data-return-booking>
          <span><b>I’m a returning client</b>Go straight to the calendar</span>
          <strong><small>From</small> $125</strong>
        </a>"""


def quick_visit(icon, call, BOOK):
    return f"""<dialog id="quick-visit" aria-labelledby="quick-title">
      <div class="quick-body">
        <div class="quick-title"><h2 id="quick-title">Book a session</h2>
          <button type="button" aria-label="Close booking options">{icon('close')}</button>
        </div>
        <div class="quick-options">{visit_options(BOOK)}</div>
        <div class="quick-call">{call('Book a free 10-minute call')}</div>
      </div>
    </dialog>"""


def render_visits(write, button, call, icon, tel, LOCATIONS, BOOK, CALL):
    def team_video(name, video):
        return f"""<a class="vr-watch" data-film="{video}" href="https://vimeo.com/{video}"
            aria-label="Watch {name}’s introduction">{icon('play')} Watch</a>"""

    studios = ' &amp; '.join(city for city, *_ in LOCATIONS)
    elk_phone = LOCATIONS[0][-1]
    elk_display = f"({elk_phone[:3]}) {elk_phone[3:6]}-{elk_phone[6:]}"
    write('appointments', f"""
<section class="wrap visit-guide" aria-labelledby="vr-title" data-visit-guide>
  <div class="vr-copy">
    <div class="vr-head">
      <div class="vr-meter">
        <progress max="2" value="1" aria-label="Booking progress"></progress>
        <span id="vr-step">Step 1 of 2</span>
      </div>
      <a class="vr-back" href="appointments/" data-visit-back hidden>
         <span>Back</span>
      </a>
    </div>
    <h1 tabindex="-1" aria-describedby="vr-step" id="vr-title">Book a session</h1>

    <div data-visit-panel="start" data-title="Book a session" data-step="1">
      <p class="vr-lead">Is this your first visit to AIMS?</p>
      <div class="vr-options">
        {visit_options(BOOK)}
      </div>
      <noscript>
        <style>.visit-guide .vr-options,.visit-guide .vr-head {{display:none}}</style>
        <p>Start with a 90-minute Intro Session for $150. You can book online with Oscar in Elk Grove or Sacramento, or with Rodrigo in Elk Grove. For CJ, call Elk Grove at {tel(elk_phone)}.</p>
        <div class="vr-actions">{button('See available times',BOOK)}</div>
      </noscript>
    </div>

    <div data-visit-panel="intro" data-title="Intro session" data-step="2" hidden>
      <p class="vr-lead"><strong>90 minutes · $150</strong> for a movement assessment, hands-on treatment and exercises to take home.</p>
      <p class="vr-note">All three therapists are trained in the AIMS approach. Most clients choose the appointment time that works best for them.</p>
      <div class="vr-team">
        <article>
          <div><h2>Oscar Olguin</h2><p>{studios}</p></div>
        </article>
        <article>
          <div><h2>Rodrigo</h2><p>Elk Grove</p></div>
          {team_video('Rodrigo',1216811317)}
        </article>
        <div class="vr-online">
          <p>Select “Intro Session” on the booking form.</p>
          {button('Book online with Oscar or Rodrigo',BOOK)}
        </div>
        <article class="vr-cj">
          <div>
            <h2>CJ</h2><p>Elk Grove · By phone only</p>
            <a href="tel:+1{elk_phone}" aria-label="Call Elk Grove to book with CJ at {elk_display}">{icon('phone')} Call {elk_display}</a>
          </div>
          {team_video('CJ',1216811318)}
        </article>
      </div>
    </div>

    <div class="vr-help">Questions first? {call('Book a free 10-minute call')}</div>
  </div>
  <figure class="vr-photo">
    <div>
      <template data-photo-for="start"><img data-visit-photo="start" class="active" src="img/consultation.webp" width="1600" height="1422" alt="Oscar talking through a client’s goals at the start of a visit"></template>
      <template data-photo-for="intro"><picture>
       <source media="(max-width:800px)" srcset="img/neck-close.webp" width="1600" height="926">
       <img data-visit-photo="intro" src="img/neck-stretch.webp" width="1120" height="1400" alt="A therapist supporting a client’s neck during treatment" aria-hidden="true">
      </picture></template>
      <noscript><img loading="lazy" class="active" src="img/consultation.webp" width="1600" height="1422" alt="Oscar talking through a client’s goals"></noscript>
    </div>
    <figcaption>
      <a href="locations/">{icon('pin')} {studios}</a>
      <span>Mon to Fri, 9am to 6pm</span>
    </figcaption>
  </figure>
</section>""")
