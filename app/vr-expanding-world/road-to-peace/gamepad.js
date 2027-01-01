/* PS4 and other standard controllers, for a page made of real buttons.
   PadMenu({groups, main, hear, back, step, look, centre}) moves the keyboard focus and presses the focused button, so the
   page needs no second set of rules. The same file is used by The Road to Peace and The Rider at the Edge. */
(function(root){'use strict';
const DEAD=.35,LOOK=.14,FIRST=380,AGAIN=170;
/* Chrome and Edge give a PS4 pad the standard order. Firefox on Windows gives the raw order: square, cross, circle, triangle. */
const order=p=>p.mapping==='standard'?[0,1,2,3]:/054c|dualshock|wireless controller/i.test(p.id)?[1,2,0,3]:null;
const curve=v=>Math.abs(v)<LOOK?0:Math.sign(v)*(Math.abs(v)-LOOK)/(1-LOOK);
/* What one look at the pad means: which buttons are down, and which way the left stick or the arrows point. */
function read(p){const o=order(p);if(!o)return null;const b=i=>!!(p.buttons[i]&&p.buttons[i].pressed),a=i=>Number(p.axes[i])||0,std=p.mapping==='standard',x=a(0),y=a(1);
 let dir='';if(std&&b(14)||x<-DEAD&&Math.abs(x)>=Math.abs(y))dir='left';else if(std&&b(15)||x>DEAD&&Math.abs(x)>=Math.abs(y))dir='right';else if(std&&b(12)||y<-DEAD)dir='up';else if(std&&b(13)||y>DEAD)dir='down';
 return{cross:b(o[0]),circle:b(o[1]),square:b(o[2]),triangle:b(o[3]),l1:b(4),r1:b(5),options:b(9),r3:b(11),dir,lx:curve(a(2)),ly:curve(a(std?3:5))}}
/* Where the focus goes: left and right inside a group, up and down between groups that have something in them. */
function move(groups,now,dir){const G=groups.filter(g=>g.length);if(!G.length)return null;let g=G.findIndex(x=>x.includes(now));if(g<0)return G[0][0];const i=G[g].indexOf(now);
 if(dir==='left'||dir==='right'){const n=G[g].length;return G[g][(i+(dir==='left'?n-1:1))%n]}
 g=Math.max(0,Math.min(G.length-1,g+(dir==='down'?1:-1)));return G[g].includes(now)?now:G[g][Math.min(i,G[g].length-1)]}
if(typeof module!=='undefined'&&module.exports){module.exports={read,move,curve};return}
root.PadMenu=function(page){
 let was={},active=false,held=0,going='',t0=0,lastMain=null,loop=0,hint=null,hideAt=0,ring=null;const P=root.PadMenu;P.active=false;
 const seen=e=>e&&e.isConnected&&!e.hidden&&!e.disabled,groups=()=>page.groups().map(g=>[...g].filter(seen)),now=()=>document.activeElement,on=v=>{active=P.active=v;if(!v)mark(null)};
 const css=document.createElement('style');css.textContent='.padOn{outline:4px solid #fff!important;outline-offset:3px!important;box-shadow:0 0 0 9px #f0b64a!important}';document.head.append(css);
 /* the browser may hide its own focus ring after a mouse click, so the chosen button gets ours */
 function mark(e){if(e===ring)return;if(ring)ring.classList.remove('padOn');ring=e;if(e)e.classList.add('padOn');if(page.mark)page.mark(e)}
 const say=()=>{if(!hint){hint=document.createElement('div');hint.id='padHint';hint.setAttribute('role','status');hint.style.cssText='position:fixed;right:12px;top:68px;z-index:6;max-width:330px;background:#0c1a26f0;color:#f5ecdc;border:1px solid #f0b64a;border-radius:10px;padding:9px 13px;font:15px/1.5 "Segoe UI",system-ui,sans-serif;pointer-events:none';document.body.append(hint)}
  const quiet=navigator.userActivation&&!navigator.userActivation.hasBeenActive;hint.textContent='PS4 controller ready. '+page.help+(quiet?' Click the page once with the mouse, or the browser keeps the sound off.':'');hint.hidden=false;hideAt=performance.now()+(quiet?20000:9000)};
 const start=()=>{const m=seen(page.main())&&page.main(),G=groups();return m||(G.find(g=>g.length)||[])[0]},focus=e=>{if(e&&e!==now())e.focus({preventScroll:false})};
 function press(s,name,f){if(s[name]&&!was[name])f()}
 function tick(t){loop=requestAnimationFrame(tick);const dt=Math.min(.05,(t-t0)/1000||0);t0=t;if(hint&&!hint.hidden&&t>hideAt)hint.hidden=true;if(document.hidden||!document.hasFocus()){was={};going='';return}
  const pads=[...navigator.getGamepads()].filter(p=>p&&p.connected).map(read).filter(Boolean);if(!pads.length){was={};on(false);return}
  const busy=p=>p.dir||p.lx||p.ly||p.cross||p.circle||p.square||p.triangle||p.l1||p.r1||p.options||p.r3,s=pads.find(busy)||pads[0];
  if(busy(s)&&!active){on(true);say();if(s.dir){focus(start());going=s.dir;held=t+FIRST}}
  if(!active){was=s;return}
  /* a new view: go to its main button, or to its first choice */
  const m=page.main();if(seen(m)?m!==lastMain:!seen(now())||now()===document.body)focus(start());lastMain=seen(m)?m:null;
  if(s.dir!==going){going=s.dir;held=t+FIRST;if(going)focus(move(groups(),now(),going))}else if(going&&t>held){held=t+AGAIN;focus(move(groups(),now(),going))}
  press(s,'cross',()=>{const e=now();if(seen(e)&&e!==document.body)e.click();else focus(start())});
  press(s,'triangle',()=>{const e=page.main();if(seen(e))e.click()});press(s,'square',()=>{const e=page.hear();if(seen(e))e.click()});
  press(s,'circle',page.back);press(s,'options',page.back);press(s,'l1',()=>page.step(-1));press(s,'r1',()=>page.step(1));press(s,'r3',page.centre);
  if(s.lx||s.ly)page.look(-s.lx*1.9*dt,-s.ly*1.3*dt);if(active)mark(now()===document.body?null:now());was=s}
 const go=()=>{if(!loop)loop=requestAnimationFrame(tick)};addEventListener('gamepadconnected',()=>{go();say()});addEventListener('gamepaddisconnected',()=>{on(false);if(hint)hint.hidden=true});
 addEventListener('pointerdown',()=>{on(false);if(hint)hideAt=Math.min(hideAt,performance.now()+4000)});if([...(navigator.getGamepads?navigator.getGamepads():[])].some(Boolean))go()};
})(typeof window==='undefined'?globalThis:window);
