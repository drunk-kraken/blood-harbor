(function(){
  function copy(text, btn){
    var done=function(){var old=btn.textContent;btn.textContent='Copied';btn.classList.add('ok');setTimeout(function(){btn.textContent=old;btn.classList.remove('ok')},1400)};
    if(navigator.clipboard&&navigator.clipboard.writeText){navigator.clipboard.writeText(text).then(done,fallback)}else{fallback()}
    function fallback(){var t=document.createElement('textarea');t.value=text;document.body.appendChild(t);t.select();try{document.execCommand('copy')}catch(e){}document.body.removeChild(t);done()}
  }
  document.addEventListener('click',function(e){
    var b=e.target.closest('[data-copy]');
    if(b){e.preventDefault();e.stopPropagation();copy(b.getAttribute('data-copy'),b)}
  });
  var norm=function(s){return (s||'').toLowerCase().normalize('NFKD')};
  function score(item,terms){
    var name=norm(item.name),hay=norm(item.name+' '+item.description+' '+(item.category||'')+' '+(item.repo||'')+' '+(item.tags||[]).join(' ')+' '+(item.author||''));
    var s=0;
    for(var i=0;i<terms.length;i++){
      var t=terms[i];
      if(name===t)s+=100;else if(name.indexOf(t)===0)s+=40;else if(name.indexOf(t)>=0)s+=20;
      else if(hay.indexOf(t)>=0)s+=5;else return -1;
    }
    return s;
  }
  // Homepage hero search: live dropdown of packages and spaces
  var hero=document.getElementById('hero-search');
  if(hero){
    var box=document.getElementById('hero-results');
    var data=null;
    var base=hero.getAttribute('data-base')||'';
    fetch(base+'search.json').then(function(r){return r.json()}).then(function(d){data=d});
    var render=function(){
      var q=hero.value.trim();
      if(!q||!data){box.classList.add('hidden');box.innerHTML='';return}
      var terms=norm(q).split(/\s+/);
      var hits=[];
      data.forEach(function(it){var s=score(it,terms);if(s>=0)hits.push([s,it])});
      hits.sort(function(a,b){return b[0]-a[0]||a[1].name.localeCompare(b[1].name)});
      var html=hits.slice(0,8).map(function(h){var it=h[1];return '<a class="hr" href="'+base+it.href+'"><span class="hk">'+it.type+'</span><b>'+esc(it.name)+'</b><span class="hd">'+esc(it.description)+'</span></a>'}).join('');
      if(!hits.length)html='<div class="hr none">No treasure by that name. Try “sql”, “json” or “game”.</div>';
      html+='<a class="hr all" href="'+base+'packages/?q='+encodeURIComponent(q)+'">See all package results for “'+esc(q)+'” →</a>';
      box.innerHTML=html;box.classList.remove('hidden');
    };
    hero.addEventListener('input',render);
    hero.addEventListener('focus',render);
    hero.form.addEventListener('submit',function(e){e.preventDefault();location.href=base+'packages/?q='+encodeURIComponent(hero.value.trim())});
    document.addEventListener('click',function(e){if(!e.target.closest('.search'))box.classList.add('hidden')});
    document.addEventListener('keydown',function(e){if(e.key==='/'&&document.activeElement!==hero&&!/input|textarea/i.test(document.activeElement.tagName)){e.preventDefault();hero.focus()}if(e.key==='Escape')box.classList.add('hidden')});
  }
  function esc(s){return String(s).replace(/[&<>"]/g,function(c){return{'&':'&amp;','<':'&lt;','>':'&gt;','"':'&quot;'}[c]})}
  // Packages listing: filter + search
  var list=document.getElementById('pkg-list');
  if(list){
    var input=document.getElementById('pkg-search');
    var cards=[].slice.call(list.querySelectorAll('.pcard'));
    var count=document.getElementById('pkg-count');
    var empty=document.getElementById('pkg-empty');
    var state={kind:'all',cat:'all',q:''};
    var params=new URLSearchParams(location.search);
    if(params.get('q')){state.q=params.get('q');input.value=state.q}
    if(params.get('kind'))state.kind=params.get('kind');
    var apply=function(){
      var terms=norm(state.q).trim().split(/\s+/).filter(Boolean);
      var shown=0;
      var ranked=[];
      cards.forEach(function(c){
        var it={name:c.dataset.name,description:c.dataset.desc,category:c.dataset.cat,repo:c.dataset.repo};
        var ok=(state.kind==='all'||c.dataset.kind===state.kind)&&(state.cat==='all'||c.dataset.cat===state.cat);
        var s=terms.length?score(it,terms):-0;
        if(terms.length&&s<0)ok=false;
        c.classList.toggle('hidden',!ok);
        if(ok){shown++;ranked.push([terms.length?s:0,c])}
      });
      if(terms.length){ranked.sort(function(a,b){return b[0]-a[0]});ranked.forEach(function(r){list.appendChild(r[1])})}
      count.textContent=shown+' package'+(shown===1?'':'s')+(state.q?' for “'+state.q+'”':'');
      empty.classList.toggle('hidden',shown>0);
      document.querySelectorAll('[data-filter-kind]').forEach(function(b){b.classList.toggle('on',b.dataset.filterKind===state.kind)});
      var u=new URL(location.href);
      if(state.q)u.searchParams.set('q',state.q);else u.searchParams.delete('q');
      if(state.kind!=='all')u.searchParams.set('kind',state.kind);else u.searchParams.delete('kind');
      history.replaceState(null,'',u.pathname+u.search);
    };
    input.addEventListener('input',function(){state.q=input.value;apply()});
    document.querySelectorAll('[data-filter-kind]').forEach(function(b){b.addEventListener('click',function(){state.kind=b.dataset.filterKind;apply()})});
    var sel=document.getElementById('pkg-cat');
    if(sel)sel.addEventListener('change',function(){state.cat=sel.value;apply()});
    var sort=document.getElementById('pkg-sort');
    if(sort)sort.addEventListener('change',function(){
      var v=sort.value;var arr=cards.slice();
      if(v==='stars')arr.sort(function(a,b){return (+b.dataset.stars)-(+a.dataset.stars)||a.dataset.name.localeCompare(b.dataset.name)});
      else if(v==='updated')arr.sort(function(a,b){return (b.dataset.updated||'').localeCompare(a.dataset.updated||'')});
      else arr.sort(function(a,b){return a.dataset.name.localeCompare(b.dataset.name)});
      arr.forEach(function(c){list.appendChild(c)});apply();
    });
    document.addEventListener('keydown',function(e){if(e.key==='/'&&document.activeElement!==input&&!/input|textarea/i.test(document.activeElement.tagName)){e.preventDefault();input.focus()}});
    apply();
  }
  // Spaces filter
  var sl=document.getElementById('space-list');
  if(sl){
    var scards=[].slice.call(sl.querySelectorAll('.space'));
    var si=document.getElementById('space-search');
    var sk='all';
    var sapply=function(){
      var terms=norm(si.value).trim().split(/\s+/).filter(Boolean);var n=0;
      scards.forEach(function(c){
        var it={name:c.dataset.name,description:c.dataset.desc,author:c.dataset.author,tags:(c.dataset.tags||'').split(',')};
        var ok=(sk==='all'||c.dataset.kind===sk)&&(!terms.length||score(it,terms)>=0);
        c.classList.toggle('hidden',!ok);if(ok)n++;
      });
      document.getElementById('space-count').textContent=n+' space'+(n===1?'':'s');
      document.querySelectorAll('[data-filter-space]').forEach(function(b){b.classList.toggle('on',b.dataset.filterSpace===sk)});
    };
    si.addEventListener('input',sapply);
    document.querySelectorAll('[data-filter-space]').forEach(function(b){b.addEventListener('click',function(){sk=b.dataset.filterSpace;sapply()})});
    sapply();
  }
})();
