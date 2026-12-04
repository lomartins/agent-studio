import json,subprocess,sys
url="file://~/research/agent-studio/apps/macos/mockup/index.html"
js="""(()=>{const q=s=>document.querySelector(s);const cs=(e,p)=>e?getComputedStyle(e)[p]:null;
const out={};
const run=[...document.querySelectorAll('button,[role=button]')].filter(b=>/^\\s*(Run|Rodar)/i.test(b.textContent||'')&&b.getBoundingClientRect().top<90).map(b=>({t:b.textContent.trim().slice(0,20),bg:cs(b,'backgroundColor'),c:cs(b,'color'),h:b.getBoundingClientRect().height}));
out.run=run;
const accentBtns=[...document.querySelectorAll('button')].filter(b=>{const r=b.getBoundingClientRect();const bg=cs(b,'backgroundColor');return r.width>0&&r.top<900&&/rgb\\((10, 95, 88|95, 212, 200)/.test(bg)}).map(b=>b.textContent.trim().slice(0,20)||b.getAttribute('aria-label'));
out.accentFilled=accentBtns;
const tb=q('#top, .top, header.toolbar, [data-role=toolbar]');out.tb=tb?{id:tb.id,cls:tb.className,bf:cs(tb,'backdropFilter'),bg:cs(tb,'backgroundColor'),h:tb.getBoundingClientRect().height}:null;
const sb=q('#side, .side, aside');out.sb=sb?{id:sb.id,cls:sb.className,bf:cs(sb,'backdropFilter'),bg:cs(sb,'backgroundColor'),w:sb.getBoundingClientRect().width}:null;
out.sel=[...document.querySelectorAll('[aria-selected=true],.sel,.on')].slice(0,5).map(e=>({c:e.className.toString().slice(0,30),bg:cs(e,'backgroundColor')}));
out.rail=!!q('.rail,#rail,nav.rail');
out.body=q('body').className;out.theme=document.documentElement.dataset.theme||document.documentElement.className;
out.minW=[...document.querySelectorAll('*')].map(e=>cs(e,'minWidth')).filter(x=>x&&x!='auto'&&x!='0px').length;
return out})()"""
steps=[{"viewport":[1440,900]},{"goto":url},{"wait":600},{"eval":js,"as":"d"}]
r=subprocess.run([sys.executable,"tools/cdp.py","-"],input=json.dumps(steps),capture_output=True,text=True)
print(r.stdout[:3500],r.stderr[-500:])
