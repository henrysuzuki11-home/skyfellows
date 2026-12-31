// Language toggle, category filter and photo switching. No dependencies.
function setLang(l){
  document.body.className='lang-'+l;
  document.documentElement.lang=l==='jp'?'ja':'en';
  document.querySelectorAll('.lbtn').forEach(function(b){var on=b.dataset.l===l;b.classList.toggle('act',on);b.setAttribute('aria-pressed',on);});
  document.querySelectorAll('img[data-jp]').forEach(function(i){
    if(!i.dataset.en)i.dataset.en=i.alt;
    i.alt=l==='jp'?i.dataset.jp:i.dataset.en;
  });
  try{localStorage.setItem('skyfellow-lang',l);}catch(e){}
}
document.querySelectorAll('.lbtn').forEach(function(b){b.addEventListener('click',function(){setLang(b.dataset.l);});});
(function(){var l=null;try{l=localStorage.getItem('skyfellow-lang');}catch(e){}if(l==='jp')setLang('jp');})();

// Links shared before items had their own pages (#item-ginger-cat) go to the new page
(function(){
  if(location.hash.indexOf('#item-')!==0)return;
  var a=document.querySelector('[id="'+CSS.escape(location.hash.slice(1))+'"] h3 a');
  if(a)location.replace(a.href);
})();

// Category filter. The choice is kept in the address, so Back and shared links work
(function(){
  var buttons=document.querySelectorAll('.filters button');
  if(!buttons.length)return;
  function show(f){
    var n=0;
    buttons.forEach(function(b){b.setAttribute('aria-pressed',b.dataset.f===f);});
    document.querySelectorAll('#grid .item').forEach(function(i){i.hidden=f!=='all'&&i.dataset.g!==f;if(!i.hidden)n++;});
    document.getElementById('count').textContent=n;
  }
  buttons.forEach(function(b){b.addEventListener('click',function(){
    show(b.dataset.f);
    history.replaceState(null,'',location.pathname+(b.dataset.f==='all'?'':'?category='+b.dataset.f)+'#collection');
  });});
  var f=new URLSearchParams(location.search).get('category');
  if([].some.call(buttons,function(b){return b.dataset.f===f;}))show(f);
})();

// Several photos of one item
document.querySelectorAll('.th').forEach(function(b,_,all){b.addEventListener('click',function(){
  var big=document.querySelector('.d-main img'),t=b.querySelector('img');
  big.src=t.src;big.alt=t.alt;big.dataset.en=t.dataset.en||t.alt;
  all.forEach(function(x){x.setAttribute('aria-pressed',x===b);});
});});
