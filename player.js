// The embed and the player SDK are only requested when someone opens a film.
(() => {
  'use strict';
  const dialog = document.getElementById('player');
  if (!dialog || !document.querySelector('[data-film]')) return;

  const paths = {
    close: '<path d="M5 5 19 19M5 19 19 5"/>',
    play: '<path fill="currentColor" stroke="none" d="M6 4.8a1 1 0 0 1 1.5-.9l13 7.2a1.04 1.04 0 0 1 0 1.8l-13 7.2a1 1 0 0 1-1.5-.9z"/>',
    pause: '<path stroke-width="4" stroke-linecap="butt" d="M8 4v16M16 4v16"/>',
    replay: '<path d="M4 10a8.2 8.2 0 1 1 1.5 7M4 4v6h6"/>',
    sound: '<path d="M3 9v6h4l5 4V5L7 9zM15.5 9a5 5 0 0 1 0 6M18 6a8 8 0 0 1 0 12"/>',
    silent: '<path d="M3 9v6h4l5 4V5L7 9zM16 10l5 5m0-5-5 5"/>',
    expand: '<path d="M4 10V4h6m4 0h6v6m0 4v6h-6m-4 0H4v-6"/>',
    contract: '<path d="M4 10h6V4m4 0v6h6m0 4h-6v6m-4 0v-6H4"/>',
    cc: '<rect x="2" y="5" width="20" height="14" rx="3"/><path d="M10 10a2.5 2.5 0 1 0 0 4m8-4a2.5 2.5 0 1 0 0 4"/>'
  };
  const svg = name => '<svg viewBox="0 0 24 24" stroke="currentColor" stroke-width="1.8" stroke-linecap="round" stroke-linejoin="round" fill="none" aria-hidden="true">'+paths[name]+'</svg>';
  const time = value => Math.floor(value / 60) + ':' + String(Math.floor(value % 60)).padStart(2,'0');
  const icon = (button, glyph, label) => {
    button.innerHTML = svg(glyph);
    button.setAttribute('aria-label',label);
    button.title = label;
  };

  let sdk, release;
  function loadSDK() {
    if (window.Vimeo?.Player) return Promise.resolve(window.Vimeo.Player);
    if (!sdk) sdk = new Promise((resolve,reject) => {
      const script = document.createElement('script');
      script.src = 'https://player.vimeo.com/api/player.js';
      script.async = true;
      script.onload = () => window.Vimeo?.Player ? resolve(window.Vimeo.Player) : reject();
      script.onerror = reject;
      document.head.append(script);
    }).catch(() => {sdk = null; throw new Error('Video controls unavailable');});
    return sdk;
  }

  function openFilm(trigger) {
    const id = trigger.dataset.film;
    if (dialog.open || !/^\d+$/.test(id)) return;
    const title = trigger.getAttribute('aria-label') || 'AIMS film';
    const abort = new AbortController();
    const listen = (node,type,fn) => node.addEventListener(type,fn,{signal:abort.signal});
    dialog.setAttribute('aria-label',title);
    dialog.innerHTML = `
      <div class="ap-stage">
        <button type="button" class="ap-close" aria-label="Close video" autofocus>${svg('close')}</button>
        <div class="ap-image">
          <div class="ap-mount"></div>
          <button type="button" class="ap-hit" aria-label="Play" tabindex="-1" hidden></button>
          <div class="ap-load" role="status" aria-label="Loading video"><i></i></div>
        </div>
        <div class="ap-tools" role="group" aria-label="Playback controls" hidden>
          <button type="button" class="ap-toggle"></button>
          <span class="ap-current">0:00</span>
          <input type="range" min="0" max="1" value="0" step="0.1" class="ap-seek" aria-label="Video position" disabled>
          <span class="ap-duration">0:00</span>
          <button type="button" class="ap-captions" aria-label="Captions" aria-pressed="false" hidden>${svg('cc')}</button>
          <button type="button" class="ap-sound"></button>
          <button type="button" class="ap-full" hidden></button>
        </div>
      </div>`;
    const get = key => dialog.querySelector('.ap-'+key);
    const stage = get('stage'), mount = get('mount'), hit = get('hit'), spinner = get('load');
    const bar = get('tools'), toggle = get('toggle'), seek = get('seek'), cc = get('captions');
    const sound = get('sound'), full = get('full'), close = get('close');
    let api, timer, fallback = false, paused = true, ended = false, muted = false;
    let duration = 0, elapsed = 0, dragging = false, track;
    const active = () => !abort.signal.aborted && !fallback;
    const inFull = () => (document.fullscreenElement || document.webkitFullscreenElement) === stage;
    const exitFull = () => (document.exitFullscreen || document.webkitExitFullscreen)?.call(document);
    const closeFilm = () => {
      if (inFull()) exitFull()?.catch(()=>{});
      dialog.close();
    };
    release = () => {
      abort.abort();
      clearTimeout(timer);
      api?.destroy().catch(()=>{});
      dialog.replaceChildren();
      trigger.focus({preventScroll:true});
    };
    listen(close,'click',closeFilm);
    listen(dialog,'click',e=>{if (e.target === dialog || e.target === stage) closeFilm();});
    dialog.showModal();

    function embed(native) {
      const iframe = document.createElement('iframe');
      iframe.title = title;
      iframe.allow = 'autoplay; fullscreen; picture-in-picture';
      iframe.allowFullscreen = true;
      iframe.referrerPolicy = 'strict-origin-when-cross-origin';
      if (!native) iframe.tabIndex = -1;
      const options = new URLSearchParams({
        autoplay:1, playsinline:1, dnt:1, title:0, portrait:0, byline:0, vimeo_logo:0,
        badge:0, controls:native?1:0, keyboard:native?1:0, color:'5eb37f'
      });
      iframe.src = 'https://player.vimeo.com/video/'+id+'?'+options;
      mount.replaceChildren(iframe);
      return iframe;
    }

    function useNative() {
      if (!active()) return;
      fallback = true;
      clearTimeout(timer);
      api?.destroy().catch(()=>{});
      api = null;
      spinner.hidden = bar.hidden = hit.hidden = true;
      stage.classList.add('ap-native');
      embed(true);
    }
    function playing(running,done=false) {
      if (!active()) return;
      paused = !running;
      ended = done;
      const label = ended ? 'Replay' : paused ? 'Play' : 'Pause';
      icon(toggle,label.toLowerCase(),label);
      hit.setAttribute('aria-label',label);
      hit.innerHTML = paused ? '<span>'+svg(ended?'replay':'play')+'</span>' : '';
    }
    function syncAudio(value) {
      muted = value;
      icon(sound,muted?'silent':'sound',muted?'Unmute':'Mute');
    }
    function syncTime(seconds, length=duration) {
      if (length>0 && Number.isFinite(length)) {
        duration = length;
        seek.disabled = false;
        seek.max = duration;
        get('duration').textContent = time(duration);
      }
      elapsed = Math.max(0,Math.min(seconds,duration));
      seek.value = elapsed;
      seek.style.setProperty('--played', (duration ? elapsed/duration*100 : 0)+'%');
      seek.setAttribute('aria-valuetext',time(elapsed)+' of '+time(duration));
      get('current').textContent = time(elapsed);
    }
    function togglePlay() {
      if (!active()) return;
      if (!paused) api.pause().catch(useNative);
      else {
        if (ended) api.setCurrentTime(0).catch(()=>{});
        api.play().catch(useNative);
      }
    }
    function toggleAudio() {api.setMuted(!muted).then(syncAudio).catch(useNative);}
    function toggleCC() {
      if (!track) return;
      const enabled = cc.getAttribute('aria-pressed') === 'true';
      const request = enabled ? api.disableTextTrack() : api.enableTextTrack(track.language,track.kind);
      request.then(()=>cc.setAttribute('aria-pressed',String(!enabled))).catch(()=>{cc.hidden=true;});
    }
    function toggleFull() {
      const request = stage.requestFullscreen || stage.webkitRequestFullscreen;
      if (inFull()) exitFull()?.catch(()=>{});
      else if (request) {
        request.call(stage)?.catch(()=>api?.requestFullscreen().catch(()=>{full.hidden=true;}));
      }
    }
    const syncFull = () => icon(full,inFull()?'contract':'expand',inFull()?'Exit fullscreen':'Fullscreen');
    function jump(seconds) {
      if (!active() || !duration) return;
      syncTime(seconds);
      api.setCurrentTime(elapsed).catch(()=>{});
    }

    const frame = embed(false);
    timer = setTimeout(useNative,10000);
    loadSDK().then(Player=>{
      if (!active()) return;
      api = new Player(frame);
      api.on('play',()=>playing(true));
      api.on('pause',()=>playing(false));
      api.on('ended',()=>playing(false,true));
      api.on('timeupdate',event=>{if (active() && !dragging) syncTime(event.seconds,event.duration);});
      api.on('volumechange',event=>{if(active()) syncAudio(event.muted || event.volume===0);});
      api.on('texttrackchange',event=>cc.setAttribute('aria-pressed',String(!!event.language)));
      api.on('error',e=>{if (['PrivacyError','PasswordError'].includes(e.name)) useNative();});
      return api.ready().then(async()=>{
        if (!active()) return;
        const [width,height,length,stopped,silent] = await Promise.all([
          api.getVideoWidth(),api.getVideoHeight(),api.getDuration(),api.getPaused(),api.getMuted().catch(()=>false)
        ]);
        if (!active()) return;
        clearTimeout(timer);
        if (width && height) stage.style.setProperty('--film-ratio',width/height);
        syncTime(elapsed,length);
        syncAudio(silent);
        playing(!stopped);
        syncFull();
        full.hidden = !(stage.requestFullscreen || stage.webkitRequestFullscreen);
        spinner.hidden = true;
        bar.hidden = hit.hidden = false;
        api.getTextTracks().then(tracks=>{
          track = tracks.find(t=>t.mode==='showing') || tracks.find(t=>t.language.startsWith('en')) || tracks[0];
          if (!track || !active()) return;
          cc.hidden = false;
          cc.setAttribute('aria-pressed',String(track.mode==='showing'));
        }).catch(()=>{});
        listen(toggle,'click',togglePlay);
        listen(hit,'click',togglePlay);
        listen(sound,'click',toggleAudio);
        listen(cc,'click',toggleCC);
        listen(full,'click',toggleFull);
        listen(document,'fullscreenchange',syncFull);
        listen(document,'webkitfullscreenchange',syncFull);
        listen(seek,'pointerdown',()=>{dragging=true;});
        listen(window,'pointerup',()=>{dragging=false;});
        listen(window,'pointercancel',()=>{dragging=false;});
        listen(seek,'input',()=>syncTime(seek.valueAsNumber));
        listen(seek,'change',()=>jump(seek.valueAsNumber));
        listen(dialog,'keydown',e=>{
          if (!active() || e.altKey || e.ctrlKey || e.metaKey) return;
          switch (e.key.toLowerCase()) {
            case ' ': if (e.target.closest('button')) return;
            case 'k': togglePlay();break;
            case 'm': toggleAudio();break;
            case 'c': toggleCC();break;
            case 'f': toggleFull();break;
            case 'arrowleft': jump(elapsed-5);break;
            case 'arrowright': jump(elapsed+5);break;
            default:return;
          }
          e.preventDefault();
        });
      });
    }).catch(useNative);
  }

  document.addEventListener('click',event=>{
    const link = event.target.closest('[data-film]');
    if (!link || event.defaultPrevented || !dialog.showModal) return;
    event.preventDefault();
    openFilm(link);
  });
  dialog.addEventListener('close',()=>{release?.();release=null;});
  window.addEventListener('pagehide',()=>{if (dialog.open) dialog.close();});
})();
