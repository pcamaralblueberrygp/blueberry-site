/* Blueberry GP: tema claro/escuro e menu do celular (todas as páginas) */
(function(){
  var root=document.documentElement;
  var meta=document.querySelector('meta[name="theme-color"]');
  var tt=document.getElementById('themeToggle');
  function apply(t){
    root.setAttribute('data-theme',t);
    if(meta)meta.content=t==='dark'?'#0a1633':'#f5f7fb';
    if(tt){tt.setAttribute('aria-pressed',t==='dark');tt.title=t==='dark'?'Mudar para o tema claro':'Mudar para o tema escuro';}
    if(window.__bbRedraw)window.__bbRedraw();
  }
  apply(root.getAttribute('data-theme')==='dark'?'dark':'light');
  if(tt)tt.addEventListener('click',function(){
    var t=root.getAttribute('data-theme')==='dark'?'light':'dark';
    try{localStorage.setItem('bb-theme',t);}catch(e){}
    apply(t);
    tt.classList.remove('spin');void tt.offsetWidth;tt.classList.add('spin');
  });
  var btn=document.getElementById('navToggle'),nav=document.getElementById('navMain');
  if(btn&&nav){
    btn.addEventListener('click',function(){var o=nav.classList.toggle('open');btn.setAttribute('aria-expanded',o);});
    document.addEventListener('click',function(e){if(!btn.contains(e.target)&&!nav.contains(e.target)){nav.classList.remove('open');btn.setAttribute('aria-expanded','false');}});
  }
  /* Perguntas frequentes em acordeão (.faq-item com h3/h4 + resposta) */
  document.querySelectorAll('.faq-item').forEach(function(item,i){
    var q=item.querySelector('h3,h4');
    if(!q||item.classList.contains('faq-js'))return;
    var a=document.createElement('div');a.className='faq-a';
    var inner=document.createElement('div');
    while(q.nextSibling)inner.appendChild(q.nextSibling);
    a.appendChild(inner);item.appendChild(a);
    var id='faq-a-'+i;a.id=id;
    var b=document.createElement('button');b.type='button';b.className='faq-q';
    b.setAttribute('aria-expanded','false');b.setAttribute('aria-controls',id);
    b.innerHTML='<span>'+q.innerHTML+'</span><i class="fa-solid fa-plus" aria-hidden="true"></i>';
    q.innerHTML='';q.appendChild(b);
    item.classList.add('faq-js');
    b.addEventListener('click',function(){var o=item.classList.toggle('open');b.setAttribute('aria-expanded',o);});
  });
  /* Botões que já escolhem o objetivo no formulário (ex.: análise gratuita) */
  document.querySelectorAll('[data-objetivo]').forEach(function(a){
    a.addEventListener('click',function(){
      var v=a.getAttribute('data-objetivo');
      document.querySelectorAll('input[name="objetivo"]').forEach(function(r){if(r.value===v)r.checked=true;});
    });
  });

  /* Home: atualiza os 3 últimos posts a partir da página do blog */
  var hp=document.getElementById('homePosts');
  if(hp&&window.fetch&&window.DOMParser){
    fetch('/blog/',{cache:'no-cache'}).then(function(r){return r.ok?r.text():null;}).then(function(t){
      if(!t)return;
      var d=new DOMParser().parseFromString(t,'text/html');
      var cards=[].slice.call(d.querySelectorAll('a.blog-card')).slice(0,3);
      if(cards.length<3)return;
      var esc=function(x){var e=document.createElement('div');e.textContent=x||'';return e.innerHTML;};
      hp.innerHTML=cards.map(function(c){
        var img=c.querySelector('img'),tag=c.querySelector('.blog-card-tag'),h=c.querySelector('h2,h3'),p=c.querySelector('p'),dt=c.querySelector('.blog-card-meta');
        return '<a class="post-card reveal in" href="'+esc(c.getAttribute('href'))+'"><span class="post-img"><img src="'+esc(img?img.getAttribute('src'):'')+'" alt="" loading="lazy" decoding="async"></span>'+
          '<span class="post-body"><span class="post-tag">'+esc(tag&&tag.textContent.trim())+'</span><h3>'+esc(h&&h.textContent.trim())+'</h3><p>'+esc(p&&p.textContent.trim())+'</p>'+
          '<span class="post-date"><i class="fa-regular fa-calendar"></i>'+esc(dt&&dt.textContent.trim())+'</span></span></a>';
      }).join('');
    }).catch(function(){});
  }
})();
