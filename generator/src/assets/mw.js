(function(){
  var d=document;
  /* header border on scroll */
  var hd=d.querySelector('.hd');
  function onScroll(){ if(hd) hd.classList.toggle('scrolled', window.scrollY>8); }
  window.addEventListener('scroll', onScroll, {passive:true}); onScroll();

  /* services mega menu */
  d.querySelectorAll('.dd').forEach(function(dd){
    var b=dd.querySelector('button'), t;
    function set(o){ dd.classList.toggle('open',o); b.setAttribute('aria-expanded',o?'true':'false'); }
    b.addEventListener('click',function(e){ e.stopPropagation(); set(!dd.classList.contains('open')); });
    dd.addEventListener('mouseenter',function(){ clearTimeout(t); if(matchMedia('(hover:hover)').matches) set(true); });
    dd.addEventListener('mouseleave',function(){ t=setTimeout(function(){ set(false); },180); });
    d.addEventListener('click',function(e){ if(!dd.contains(e.target)) set(false); });
    d.addEventListener('keydown',function(e){ if(e.key==='Escape'){ set(false); b.focus(); } });
  });

  /* mobile sheet */
  var mb=d.getElementById('menuBtn'), sh=d.getElementById('sheet');
  if(mb&&sh){ mb.addEventListener('click',function(){ var open=sh.hasAttribute('hidden'); if(open){sh.removeAttribute('hidden');}else{sh.setAttribute('hidden','');} mb.setAttribute('aria-expanded',open?'true':'false'); mb.textContent=open?'Close':'Menu'; d.body.style.overflow=open?'hidden':''; }); }

  var reduce=matchMedia('(prefers-reduced-motion: reduce)').matches;
  /* hero entrance */
  var hero=d.querySelector('.hero');
  if(hero){ requestAnimationFrame(function(){ setTimeout(function(){ hero.classList.add('ready'); },60); });
    hero.querySelectorAll('.op').forEach(function(o,i){ o.style.transitionDelay=(450+i*110)+'ms'; }); }
  /* live operations console: cycles real task types per channel */
  var ops=d.querySelectorAll('.op[data-tasks]');
  ops.forEach(function(o,i){
    var tasks=o.getAttribute('data-tasks').split('|'), k=0, txt=o.querySelector('.op-t span'), bar=o.querySelector('.op-bar i'), pill=o.querySelector('.pill');
    function step(){ txt.style.opacity=0; setTimeout(function(){ txt.textContent=tasks[k%tasks.length]; txt.style.opacity=1; k++; },300);
      pill.textContent='Running'; pill.classList.add('run'); bar.style.transition='none'; bar.style.width='0';
      requestAnimationFrame(function(){ requestAnimationFrame(function(){ bar.style.transition=''; bar.style.width=(70+Math.round(Math.random()*30))+'%'; }); });
      setTimeout(function(){ bar.style.width='100%'; pill.textContent='Done'; pill.classList.remove('run'); },1900); }
    if(reduce){ txt.textContent=tasks[0]; bar.style.width='100%'; return; }
    setTimeout(function(){ step(); setInterval(step, 5200+i*450); }, 900+i*600);
  });
  /* scroll reveal */
  var targets=d.querySelectorAll('.sec .wrap>*, .practice, .cases>li, .certs>.cert, .facts>div, .who>div, .scope>div, .steps>li, .notes>article, .tools>div, .index>li');
  if('IntersectionObserver' in window && !reduce){
    var io=new IntersectionObserver(function(es){ es.forEach(function(e){ if(e.isIntersecting){ e.target.classList.add('in'); io.unobserve(e.target); } }); },{rootMargin:'0px 0px -8% 0px'});
    targets.forEach(function(el){ var p=el.parentElement, idx=p?[].indexOf.call(p.children,el):0; el.classList.add('rv'); el.style.transitionDelay=Math.min(idx,6)*70+'ms'; io.observe(el); });
  }
  /* count-up for real figures */
  d.querySelectorAll('[data-count]').forEach(function(el){
    var end=parseInt(el.getAttribute('data-count'),10), suf=el.getAttribute('data-suffix')||'';
    if(reduce||!('IntersectionObserver' in window)){ el.textContent=end+suf; return; }
    el.textContent='0'+suf;
    var o=new IntersectionObserver(function(es){ if(!es[0].isIntersecting) return; o.disconnect(); var t0=performance.now();
      (function f(t){ var p=Math.min(1,(t-t0)/1200), v=Math.round(end*(1-Math.pow(1-p,3))); el.textContent=v+suf; if(p<1) requestAnimationFrame(f); })(t0); });
    o.observe(el);
  });

  /* analytics-ready event hooks (GA4 gtag or GTM dataLayer, whichever is installed) */
  function track(name,params){ params=params||{}; params.page_path=location.pathname; try{ if(typeof gtag==='function'){ gtag('event',name,params); } else { (window.dataLayer=window.dataLayer||[]).push(Object.assign({event:name},params)); } }catch(e){} }
  d.querySelectorAll('a[href^="https://wa.me/"]').forEach(function(a){ a.addEventListener('click',function(){ track('whatsapp_click',{link_text:a.textContent.trim()}); }); });
  d.querySelectorAll('a[href^="mailto:"]').forEach(function(a){ a.addEventListener('click',function(){ track('email_click'); }); });
  d.querySelectorAll('a[href^="tel:"]').forEach(function(a){ a.addEventListener('click',function(){ track('phone_click'); }); });

  /* enquiry forms: preselect service from ?service= and record the source page */
  var qs=new URLSearchParams(location.search);
  d.querySelectorAll('form.enquiry').forEach(function(f){
    var s=f.querySelector('select[name=service]'); var pre=qs.get('service');
    if(s&&pre){ for(var i=0;i<s.options.length;i++){ if(s.options[i].value===pre){ s.selectedIndex=i; } } }
    var src=f.querySelector('input[name=source]'); if(src) src.value=location.pathname;
    var ts=f.querySelector('input[name=ts]'); if(ts) ts.value=Math.floor(Date.now()/1000);
    f.addEventListener('submit',function(e){
      var bad=[].slice.call(f.querySelectorAll('[required]')).filter(function(el){ return !el.value.trim(); });
      var em=f.querySelector('input[name=email]'), ph=f.querySelector('input[name=phone]');
      var msg=f.querySelector('.form-error');
      if(bad.length){ e.preventDefault(); bad[0].focus(); if(msg){ msg.textContent='Fill in the highlighted fields to send your enquiry.'; } return; }
      if(em&&ph&&!em.value.trim()&&!ph.value.trim()){ e.preventDefault(); em.focus(); if(msg){ msg.textContent='Add an email address or a phone number so I can reply.'; } return; }
      track('generate_lead',{form:f.getAttribute('data-form')||'enquiry'});
    });
  });
  if(qs.get('sent')==='1'){ var ok=d.getElementById('sent'); if(ok){ ok.hidden=false; ok.focus(); } }
})();
