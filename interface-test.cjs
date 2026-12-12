const fs=require('fs'),assert=require('node:assert/strict'),vm=require('node:vm')
const html=fs.readFileSync('KZPS-S07-v0.5-seed.html','utf8');
const make=()=>({listeners:{},setAttribute(k,v){this[k]=v},addEventListener(k,v){this.listeners[k]=v}})
const items=Object.fromEntries(Array.from(html.matchAll(/\sid="([\w-]+)"/g),m=>[m[1],make()]));
items.cut.value='0';items.mw.value='24';items.state.value='base'
const tabs=Array.from(html.matchAll(/data-tab="(\w+)"/g),m=>Object.assign(make(),{dataset:{tab:m[1]},parentNode:{offsetLeft:0},offsetLeft:0}));
const ctx={document:{getElementById:id=>items[id],querySelectorAll:s=>tabs},window:{scrollTo:()=>{},addEventListener:()=>{}},location:{hash:''}};
const script=html.split('<script>')[1].split('</script>')[0]
vm.runInNewContext(script,ctx)
assert.equal(tabs.length,7)
for(const tab of tabs){
 tab.listeners.click();assert.equal(items[tab.dataset.tab].hidden,false)
 assert.equal(tabs.filter(t=>!items[t.dataset.tab].hidden).length,1)
}
let n=0
const strip=x=>x.replaceAll(/<[^>]*>/g,'').replaceAll('≥ ','')
for(let j=0;j<2;j++)for(const k of ['base','zero','missing'])for(let m=0;m<=40;m++){
 items.cut.value=String(j);items.state.value=k;items.mw.value=String(m);items.mw.listeners.input()
 const unconstrained=[-26,-15,j?-26:-20,k==='zero'?-22:-32]
 const expected=[[m*0,m,m,0],[0,m*0,m,m],[m,0,0,m]].map((offsets,i)=>{
 const a=offsets.map((v,z)=>unconstrained[z]+v).filter((x,h)=>x>0 && (k!=='missing'||h!==2));
 return ['A','B','C'][i]+[Math.max(0,...a),a.length,a.reduce((a,b)=>a+b,0)].join('')
 })
 assert.equal(strip(items.totals.innerHTML),expected.join(''))
 if(k==='missing')assert.equal((items.grid.innerHTML.match(/missing/g)||[]).length,3)
 n++;
}
items.clear.onclick();assert.equal(strip(items.totals.innerHTML),'A9213B414C000')
assert.equal(items.best.textContent,'Сначала проверить B')
console.log(n,'combinations verified, seven sections and reset OK')
