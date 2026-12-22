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
    if (name !== 'returning') url.searchParams.delete('minutes');
    if (name === 'start') url.searchParams.delete('visit');
    else url.searchParams.set('visit', name);
    url.hash = '';
    return url;
  }

  function render(focus) {
    const name = new URL(location.href).searchParams.get('visit');
    const next = panels.has(name) ? name : 'start';
    const length = new URL(location.href).searchParams.get('minutes');
    const preferred = next==='returning' && ['60','90'].includes(length);
    guide.querySelectorAll('[data-rate]').forEach(row=>{
      row.classList.toggle('chosen',preferred && row.dataset.rate===length);
    });
    const instructions = panels.get('returning').querySelector('.vr-lead');
    instructions.textContent = preferred
      ? 'Select '+length+' minutes on the booking calendar, then choose your studio, therapist and time.'
      : 'Choose your session length, studio, therapist and time on the calendar.';
    if (next === current) return;
    current = next;
    const { step, total, title: label } = panels.get(current).dataset;
    panels.forEach((el, key) => { el.hidden = key !== current; });
    title.textContent = label;
    document.title = current === 'start' ? baseTitle : label + ' | AIMS Sports Recovery';
    progress.max = Number(total);
    progress.value = Number(step);
    indicator.textContent = 'Step ' + step + ' of ' + total;
    back.hidden = current === 'start';
    const previous = history.state?.aimsVisitFrom;
    const shortcut = !previous && (current === 'intro' || current === 'returning');
    progress.hidden = shortcut;
    if (shortcut) indicator.textContent = current === 'intro' ? 'First visit' : 'Return visit';
    guide.querySelectorAll('[data-visit-photo]').forEach(photo=>{
      const isShown = photo.dataset.visitPhoto === current;
      photo.classList.toggle('active',isShown);
      photo.setAttribute('aria-hidden',!isShown);
    });
    back.href = urlFor(panels.has(previous) ? previous : 'start');
    back.querySelector('span').textContent = previous ? 'Back' : 'Change visit type';

    if (focus) {
      title.focus({preventScroll:true});
      // After a long team view, keep the next heading clear of the sticky navigation.
      requestAnimationFrame(() => {
        const head = guide.querySelector('.vr-head');
        if (head.getBoundingClientRect().top < 90) head.scrollIntoView({block:'start'});
      });
    }
  }

  guide.addEventListener('click', event => {
    if (event.defaultPrevented || event.button !== 0 || event.metaKey || event.ctrlKey || event.shiftKey || event.altKey) return;
    const link = event.target.closest('a');
    if (!link) return;
    const previous = history.state?.aimsVisitFrom;
    const target = link === back ? (previous || 'start') : link.closest('[data-visit-to]')?.dataset.visitTo;
    if (!panels.has(target)) return;
    event.preventDefault();
    // Revisiting a therapist bio must not accumulate duplicate history entries.
    if (target === previous) {
      history.back();
      return;
    }
    history.pushState({aimsVisitFrom: current}, '', urlFor(target));
    render(true);
  });
  window.addEventListener('popstate', () => render(true));
  render(false);
})();
