(() => {
  'use strict';
  const guide = document.querySelector('[data-visit-guide]');
  if (!guide) return;
  const panels = new Map([...guide.querySelectorAll('[data-visit-panel]')].map(p => [p.dataset.visitPanel, p]));
  const title = guide.querySelector('#vr-title');
  const progress = guide.querySelector('progress');
  const indicator = guide.querySelector('#vr-step');
  const back = guide.querySelector('[data-visit-back]');
  const baseTitle = document.title;
  let current;

  function urlFor(name) {
    const url = new URL(location.href);
    url.searchParams.delete('minutes');
    if (name === 'start') url.searchParams.delete('visit');
    else url.searchParams.set('visit', name);
    url.hash = '';
    return url;
  }

  function render(focus) {
    // A relative skip link would reset the visit type under the site's <base>.
    const url = new URL(location.href);
    url.hash = 'content';
    document.querySelector('.skip').href = url.href;
    const name = url.searchParams.get('visit');
    // Old bookmarks may include a duration. The scheduler handles that choice.
    if (name === 'returning') {
      location.replace(guide.querySelector('[data-return-booking]').href);
      return;
    }
    const next = name === 'team' || name === 'intro' ? 'intro' : 'start';
    if (next === current) return;
    current = next;
    const { step, title: label } = panels.get(current).dataset;
    panels.forEach((el, key) => { el.hidden = key !== current; });
    title.textContent = label;
    document.title = current === 'start' ? baseTitle : label + ' | AIMS Sports Recovery';
    const direct = current === 'intro' && history.state?.aimsVisitFrom !== 'start';
    progress.value = Number(step);
    progress.hidden = direct;
    indicator.textContent = direct ? 'First visit' : 'Step ' + step + ' of 2';
    back.hidden = current === 'start';
    back.href = urlFor('start');
    back.querySelector('span').textContent = direct ? 'Change visit type' : 'Back';
    // Only fetch the current photo. Keep previously seen photos available for Back.
    const pending=guide.querySelector('template[data-photo-for="'+current+'"]');
    if(pending){
      const fragment=pending.content.cloneNode(true);
      const image=fragment.querySelector('img');
      const belowFold=matchMedia('(max-width:800px)').matches;
      image.fetchPriority=focus||belowFold?'auto':'high';
      image.loading=belowFold?'lazy':'eager';
      image.decoding='async';
      pending.replaceWith(fragment);
    }
    guide.querySelectorAll('[data-visit-photo]').forEach(photo => {
      const visible = photo.dataset.visitPhoto === current;
      photo.classList.toggle('active', visible);
      photo.setAttribute('aria-hidden', !visible);
    });
    if (focus) {
      title.focus({preventScroll:true});
      requestAnimationFrame(() => {
        const head = guide.querySelector('.vr-head');
        if (head.getBoundingClientRect().top < 90) head.scrollIntoView({block:'start'});
      });
    }
  }

  guide.addEventListener('click', event => {
    if (event.defaultPrevented || event.button !== 0 || event.metaKey || event.ctrlKey || event.shiftKey || event.altKey) return;
    const link = event.target.closest('a');
    if (!link || (link !== back && !link.matches('[data-visit-to]'))) return;
    event.preventDefault();
    if (link === back) {
      if (history.state?.aimsVisitFrom === 'start') {
        history.back();
        return;
      }
      // A direct intro link has no previous picker in its history.
      history.replaceState(null, '', urlFor('start'));
    } else {
      history.pushState({aimsVisitFrom:'start'}, '', urlFor('intro'));
    }
    render(true);
  });
  window.addEventListener('popstate', () => render(true));
  render(false);
})();
