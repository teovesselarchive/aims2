// Details Morphing Navigation. CSS handles the reveal, JS manages focus.
(() => {
  const root=one('[data-navigation-03]');
  const opener=one('.header-menu'), toggle=one('[data-nav-toggle]',root);
  const panel=one('[data-nav-panel]',root), content=one('[data-nav-content]',root);
  const background=all('body > :is(header,main,footer,.announce,.skip)');
  const links=all('a',root);
  const targets=[...links,toggle];
  const wide=matchMedia('(min-width:1051px)');
  let previousOverflow='';
  let opened=false;
  all('li',content).forEach((el,i)=>el.style.setProperty('--delay', (65+i*22)+'ms'));
  opener.setAttribute('aria-haspopup','dialog');
  function setMenu(open){
    if(opened===open)return;
    opened=open;
    root.dataset.open=String(open);
    syncDock();
    opener.setAttribute('aria-expanded',String(open));
    toggle.setAttribute('aria-expanded',String(open));
    toggle.setAttribute('aria-label',open?'Close menu':'Open menu');
    if(open){
      previousOverflow=document.documentElement.style.overflow;
      root.setAttribute('aria-modal','true');
      root.setAttribute('role','dialog');
      root.setAttribute('aria-label','Site menu');
      root.classList.remove('keyboard');
      content.scrollTop=0;
    }else{
      ['aria-modal','role','aria-label'].forEach(a=>root.removeAttribute(a));
    }
    document.documentElement.style.overflow=open?'hidden':previousOverflow;
    background.forEach(el=>el.inert=open);
    panel.inert=!open;
    panel.setAttribute('aria-hidden',String(!open));
    (open?toggle:opener.offsetWidth?opener:one('.nav-actions a')).focus({preventScroll:true});
  }
  opener.addEventListener('click',()=>setMenu(true));
  root.addEventListener('click',e=>{
    if(e.target.closest('a,[data-nav-backdrop],[data-nav-toggle]'))setMenu(false);
  });
  window.addEventListener('keydown',e=>{
    if(!opened)return;
    if(e.key==='Escape'){e.preventDefault();setMenu(false)}
    if(e.key!=='Tab')return;
    e.preventDefault();
    root.classList.add('keyboard');
    const i=targets.indexOf(document.activeElement);
    targets[(i+(e.shiftKey?-1:1)+targets.length)%targets.length].focus();
  });
  wide.addEventListener('change',()=>{if(wide.matches)setMenu(false)});
  window.addEventListener('pagehide',()=>setMenu(false));
})();
