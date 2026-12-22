// Keep the full reading list in the HTML for browsing without JavaScript.
(() => {
  const toolbar=document.querySelector('.topics');
  const choices=toolbar.querySelectorAll('button');
  const select=toolbar.querySelector('select');
  const status=toolbar.querySelector('[role=status]');
  const links=document.querySelectorAll('.index-reading [data-topic]');
  function filter(index){
    let count=0;
    select.selectedIndex=index;
    choices.forEach((button,i)=>button.setAttribute('aria-pressed',i===index));
    links.forEach(link=>{
      link.hidden=index!==0 && link.dataset.topic!==select.value;
      if(!link.hidden) count++;
    });
    status.textContent=count+' article'+(count===1?'':'s');
  }
  select.addEventListener('change',()=>filter(select.selectedIndex));
  choices.forEach((button,i)=>button.addEventListener('click',()=>filter(i)));
  window.addEventListener('pageshow',()=>filter(select.selectedIndex));
  toolbar.hidden=false;
})();
