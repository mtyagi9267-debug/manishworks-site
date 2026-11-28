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

  /* hero load sequence (one orchestrated moment) */
  var hero=d.querySelector('[data-load]');
  if(hero){ hero.classList.add('load'); hero.querySelectorAll('.ledger-row').forEach(function(r,i){ r.style.animationDelay=(250+i*70)+'ms'; }); }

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
