// Which book? index.html?b=river. Only the names in this list can open.
(()=>{const L=["hello", "wet-shoes", "river", "night", "railway", "built"],q=new URLSearchParams(location.search).get("b"),b=L.includes(q)?q:L[0];for(const s of[b+"/story.js",b+"/scenes.js",...(b==="wet-shoes"?[]:["../shared/lib.js"])])document.write('<script src="'+s+'"><\/script>')})();
