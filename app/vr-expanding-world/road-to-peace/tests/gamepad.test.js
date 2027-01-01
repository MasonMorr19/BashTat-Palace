// node --test gamepad.test.js
const test=require('node:test'),assert=require('node:assert'),path=require('node:path'),{read,move}=require(path.join(__dirname,'../gamepad.js'));
const pad=(down=[],axes=[0,0,0,0],o={})=>({mapping:'standard',id:'Wireless Controller (Vendor: 054c)',buttons:Array.from({length:18},(_,i)=>({pressed:down.includes(i)})),axes,...o});
test('standard PS4 buttons',()=>{const s=read(pad([0,9]));assert.ok(s.cross&&s.options);assert.ok(!s.circle);assert.ok(read(pad([1])).circle);assert.ok(read(pad([2])).square);assert.ok(read(pad([3])).triangle)});
test('raw PS4 order, as Firefox gives it',()=>{const o={mapping:''};assert.ok(read(pad([1],undefined,o)).cross);assert.ok(read(pad([0],undefined,o)).square)});
test('an unknown device is left alone',()=>assert.equal(read(pad([0],undefined,{mapping:'',id:'Flight pedals'})),null));
test('arrows and left stick, and a resting stick does nothing',()=>{assert.equal(read(pad([14])).dir,'left');assert.equal(read(pad([],[.9,.2,0,0])).dir,'right');assert.equal(read(pad([],[0,.8,0,0])).dir,'down');const r=read(pad([],[.1,-.08,.1,.05]));assert.deepEqual([r.dir,r.lx,r.ly],['',0,0])});
test('focus moves inside and between groups, and skips empty ones',()=>{const G=[['a','b','c'],[],['x','y']];assert.equal(move(G,'a','left'),'c');assert.equal(move(G,'c','right'),'a');assert.equal(move(G,'c','down'),'y');assert.equal(move(G,'y','down'),'y');assert.equal(move(G,'x','up'),'a');assert.equal(move(G,null,'down'),'a');assert.equal(move([[],[]],null,'up'),null)});
