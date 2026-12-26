'use strict';
(()=>{
const $=id=>document.getElementById(id),entries=window.TATBASH_LINKS;
let favorites=new Set();try{favorites=new Set(JSON.parse(localStorage.getItem('tatbash-v29-favorites')||'[]'))}catch(e){}
function save(){try{localStorage.setItem('tatbash-v29-favorites',JSON.stringify([...favorites]))}catch(e){}}
function render(){const filter=$('tatbashFilter').value,q=$('tatbashSearch').value.trim().toLocaleLowerCase(),shown=entries.filter(e=>(filter==='all'||filter===e.type||filter==='saved'&&favorites.has(e.url))&&(!q||(e.title+' '+e.tag).toLocaleLowerCase().includes(q)));
 const box=$('tatbashResults');box.replaceChildren();for(const e of shown){const item=document.createElement('div');item.className='item';const a=document.createElement('a');a.href=e.url;a.target='_blank';a.rel='noopener noreferrer';a.textContent=e.title;const t=document.createElement('small');t.textContent=e.tag;const b=document.createElement('button');b.className='fav';b.textContent=favorites.has(e.url)?'Saved ★':'Save ☆';b.onclick=()=>{if(favorites.has(e.url))favorites.delete(e.url);else favorites.add(e.url);save();render()};item.append(a,t,b);box.appendChild(item);}
 $('tatbashCount').textContent=shown.length+' of '+entries.length+' references • '+favorites.size+' saved';}
 $('tatbashFilter').onchange=render;$('tatbashSearch').oninput=render;render();
 window.TatBashLibrary={get count(){return entries.length},get favorites(){return favorites.size},entries};
})();
