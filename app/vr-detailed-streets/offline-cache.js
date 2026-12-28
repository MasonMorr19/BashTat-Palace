'use strict';
const cacheBtn=document.getElementById('prepareOffline'),cacheLabel=document.getElementById('offlineState'),forgetBtn=document.getElementById('forgetOffline');
const PREFIX='bashtat-vr-detailed-streets-v26-';
async function inspectCache(){
 if(!('serviceWorker'in navigator)||!('caches'in window)){cacheLabel.textContent='Offline browser caching is unavailable here.';cacheBtn.disabled=true;return}
 const reg=await navigator.serviceWorker.getRegistration();
 const names=(await caches.keys()).filter(x=>x.startsWith(PREFIX));
 if(reg?.active&&names.length){const c=await caches.open(names[names.length-1]);const entries=await c.keys();cacheLabel.textContent=entries.length+' local assets saved on this device. Reopen the same localhost address while offline.';forgetBtn.disabled=false}
 else {cacheLabel.textContent='Not cached on this device. Connect to the local server first.';forgetBtn.disabled=true}
}
cacheBtn.onclick=async()=>{cacheBtn.disabled=true;cacheLabel.textContent='Preparing all local assets. Keep the connection open…';
 try{const reg=await navigator.serviceWorker.register('sw.js',{updateViaCache:'none'});await reg.update();const ready=await Promise.race([navigator.serviceWorker.ready,new Promise((_,reject)=>setTimeout(()=>reject(Error('Cache preparation timed out. Keep the local server connected and try again.')),60000))]);if(!ready.active)throw Error('No active offline worker');await inspectCache();if(!navigator.serviceWorker.controller){cacheLabel.textContent+=' Refresh once before disconnecting.'}}
 catch(e){cacheLabel.textContent='Offline preparation failed: '+e.message}finally{cacheBtn.disabled=false;}
};
forgetBtn.onclick=async()=>{if(!confirm('Remove only the Memory Palace offline copy from this browser?'))return;const reg=await navigator.serviceWorker.getRegistration();if(reg)await reg.unregister();for(const name of await caches.keys())if(name.startsWith(PREFIX))await caches.delete(name);cacheLabel.textContent='Offline copy removed. Reconnect to prepare again.';forgetBtn.disabled=true;};
navigator.serviceWorker?.addEventListener('controllerchange',()=>inspectCache().catch(()=>{}));
inspectCache().catch(e=>{cacheLabel.textContent='Offline status unavailable: '+e.message});
