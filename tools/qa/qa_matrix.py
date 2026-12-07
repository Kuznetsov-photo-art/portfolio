# Pre-release QA matrix for the portfolio: 6 widths × dark/light × RU/EN on a page.
# Checks per combination:
#   overflowX  — the page scrolls sideways
#   spill      — something sticks out of a checked block (BLOCKS)
#   errs       — JS errors and rejected promises
#   badImg     — images that finished loading but have no pixels (broken src)
#   badReq     — the page itself or any request answered 4xx/5xx (resource timing responseStatus)
#   cyrInEn    — visible Cyrillic text left in the English version (a missing translation)
#   dotEnd     — RU/EN paragraphs and captions that end with a full stop (the site's rule: no final period)
# Usage: python3 qa_matrix.py <base> <page> <tag> [--quick]
#   --quick: 390 and 1440 only, dark only — a fast pass while working; the full run is for «катим»
import sys, time, json, os
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from cdp import C

BASE, PAGE, TAG = sys.argv[1], sys.argv[2], sys.argv[3]
QUICK = '--quick' in sys.argv
WIDTHS = [(390, 844), (1440, 900)] if QUICK else [(320, 640), (390, 844), (768, 1024), (1024, 768), (1440, 900), (1920, 1080)]
THEMES = ('dark',) if QUICK else ('dark', 'light')
INIT = ("window.__errs=[];addEventListener('error',e=>__errs.push(String(e.message)));"
        "addEventListener('unhandledrejection',e=>__errs.push('promise: '+String(e.reason)));"
        "sessionStorage.setItem('pre','1');")
# blocks to check for spill-over: everything inside must stay within the block's box; add the blocks you changed
BLOCKS = {'/': ["[...document.querySelectorAll('.row')].find(r=>r.textContent.includes('Lab4U'))"],
          '/cases/lab4u/': ["document.querySelector('.specs')", "[...document.querySelectorAll('.specs')].pop()",
                            "document.querySelector('.awards')", "document.querySelector('.intro .g, .g')",
                            "document.querySelector('.pains')", "document.querySelector('.feats')"],
          '/cases/obzhora/': ["document.querySelector('.specs')"]}
CHECK = r"""((sels,lang)=>{const out={overflowX:document.documentElement.scrollWidth-innerWidth,spill:[],badImg:[],badReq:[],cyrInEn:[],dotEnd:[]};
  const vis=e=>{if(!e.getClientRects().length) return false; const cs=getComputedStyle(e); return cs.visibility!=='hidden'&&cs.display!=='none'&&+cs.opacity>0};
  for(const s of sels){let b; try{b=eval(s)}catch(e){b=null} if(!b){out.spill.push('missing block '+s.slice(0,40));continue}
    const R=b.getBoundingClientRect();
    b.querySelectorAll('*').forEach(e=>{if(!vis(e)||e.closest('.od')) return; const r=e.getBoundingClientRect();
      if(r.right>R.right+1.5||r.left<R.left-1.5) out.spill.push((e.textContent||e.tagName).trim().slice(0,30)+' @'+Math.round(r.left)+'-'+Math.round(r.right)+' in '+Math.round(R.left)+'-'+Math.round(R.right));});
  }
  document.querySelectorAll('img').forEach(i=>{ if(i.complete&&i.currentSrc&&i.naturalWidth===0) out.badImg.push(i.currentSrc.split('/').pop()); });
  const nav=performance.getEntriesByType('navigation')[0]; if(nav&&nav.responseStatus>=400) out.badReq.push('PAGE '+nav.responseStatus);
  performance.getEntriesByType('resource').forEach(r=>{ if(r.responseStatus>=400) out.badReq.push(r.responseStatus+' '+r.name.split('/').slice(3).join('/').slice(0,60)); });
  const w=document.createTreeWalker(document.body,NodeFilter.SHOW_TEXT); let n;
  while((n=w.nextNode())){ const t=n.nodeValue.trim(); if(!t) continue; const el=n.parentElement; if(!el||el.closest('script,style,noscript,[aria-hidden="true"],.mq,#mq')) continue;
    if(lang==='en'&&/[а-яё]{3,}/i.test(t)&&vis(el)) out.cyrInEn.push(t.slice(0,40));
    if(/[а-яёa-z]{2,}\.$/i.test(t)&&!/\b(н\.\s?в|т\.\s?д|т\.\s?п|г|гг|руб|млн|млрд|тыс|etc|Inc|Ltd|vs)\.$/i.test(t)&&t.length>25&&el.matches('p,figcaption,li,span,b,h1,h2,h3')&&vis(el)) out.dotEnd.push(t.slice(-40)); }
  out.cyrInEn=[...new Set(out.cyrInEn)].slice(0,8); out.dotEnd=[...new Set(out.dotEnd)].slice(0,8);
  out.errs=window.__errs; return out})(%s,%s)"""
port = 10400 + (sum(map(ord, TAG)) % 60) * 3
rows = []
for w, h in WIDTHS:
    for theme in THEMES:
        for lang in ('ru', 'en'):
            c = C(port=port, gl=True); port += 1
            try:
                c.size(w, h, dpr=1, mobile=w < 768)
                c.go(BASE + PAGE + f'?qa={w}{theme}{lang}', init=INIT + f"localStorage.setItem('theme','{theme}');localStorage.setItem('lang','{lang}')")
                time.sleep(2.5)
                c.js("document.documentElement.style.scrollBehavior='auto'")
                H = c.js('document.documentElement.scrollHeight')
                for y in range(0, H, h):  # walk the page so lazy images and reveals run
                    c.js(f'scrollTo(0,{y})'); time.sleep(.12)
                time.sleep(1)
                r = c.js(CHECK % (json.dumps(BLOCKS.get(PAGE, [])), json.dumps(lang)))
            finally:
                c.close()
            rows.append({'w': w, 'theme': theme, 'lang': lang, **r})
KEYS = ('overflowX', 'spill', 'errs', 'badImg', 'badReq', 'cyrInEn', 'dotEnd')
bad = [x for x in rows if x['overflowX'] > 0 or any(x[k] for k in KEYS[1:])]
print(f'{TAG}: {len(rows)} combinations, problems in {len(bad)}')
for x in bad:
    print(' ', x['w'], x['theme'], x['lang'], {k: x[k] for k in KEYS if (x[k] if k != 'overflowX' else x[k] > 0)})
json.dump(rows, open(f'qa_{TAG}.json', 'w'), ensure_ascii=False, indent=1)
