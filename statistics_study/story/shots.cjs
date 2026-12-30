/* Screenshots of every chapter and of the print layout, and the text of the chapters:
     node shots.cjs test.html 1240 800 wide     (wide-top.png, wide-0.png ... wide-print.png) */
const {chromium}=require(process.env.PLAYWRIGHT || "playwright");
(async()=>{const [f,w,h,pre]=[process.argv[2],+process.argv[3],+process.argv[4],process.argv[5]];
const b=await chromium.launch({executablePath:process.env.CHROME || undefined,args:["--no-sandbox"]});const p=await b.newPage({viewport:{width:w,height:h}});
p.on('pageerror',e=>console.log('ERR',e.message));await p.goto('file://'+process.cwd()+'/'+f);await p.waitForTimeout(600);
await p.screenshot({path:`${pre}-top.png`});
const n=await p.locator('.st-step').count();
for(let i=0;i<n;i++){await p.evaluate(([i])=>{const s=document.querySelectorAll('.st-step')[i],c=document.querySelector('.st-stage-col').offsetHeight,H=innerHeight,r=s.getBoundingClientRect();scrollBy(0,c>=H*.95?r.top+r.height/2-H/2:r.top-c-5)},[i]);await p.waitForTimeout(2300);await p.screenshot({path:`${pre}-${i}.png`});
 console.log(i,await p.evaluate(()=>[...document.querySelectorAll('.st-step')].findIndex(s=>s.classList.contains('is-on'))))}
console.log(await p.evaluate(()=>[JSON.stringify(window.__errors),document.documentElement.scrollWidth,innerWidth,document.querySelector('.st-lead').textContent, [...document.querySelectorAll('.st-step')].map(s=>s.innerText.replace(/\s+/g,' ')).join('\n')].join('\n')));
await p.emulateMedia({media:'print'});await p.evaluate(()=>dispatchEvent(new Event('beforeprint')));await p.waitForTimeout(300);await p.screenshot({path:`${pre}-print.png`,fullPage:true});
await b.close()})();
