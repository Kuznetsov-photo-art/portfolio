# QA matrix: widths × themes × languages on a page; reports horizontal overflow, text spilling out of
# the checked blocks, JS errors; saves a crop of a chosen block for each combination
import sys, time, json
sys.path.insert(0, '.')
from cdp import C

BASE = sys.argv[1]            # e.g. https://stage.andrewkuznetsov.com
PAGE = sys.argv[2]            # '/' or '/cases/lab4u/'
TAG = sys.argv[3]
WIDTHS = [(320, 640), (390, 844), (768, 1024), (1024, 768), (1440, 900), (1920, 1080)]
INIT = ("window.__errs=[];addEventListener('error',e=>__errs.push(String(e.message)));"
        "addEventListener('unhandledrejection',e=>__errs.push('promise: '+String(e.reason)));"
        "sessionStorage.setItem('pre','1');")
# blocks to check for spill-over: every element inside them must stay within the block's box
BLOCKS = {'/': ["[...document.querySelectorAll('.row')].find(r=>r.textContent.includes('Lab4U'))"],
          '/cases/lab4u/': ["document.querySelector('.specs')", "[...document.querySelectorAll('.specs')].pop()",
                            "document.querySelector('.awards')", "document.querySelector('.intro .g, .g')"]}
CHECK = """(sels=>{const out={overflowX:document.documentElement.scrollWidth-innerWidth,spill:[]};
  for(const s of sels){const b=eval(s); if(!b){out.spill.push('missing '+s.slice(0,40));continue}
    const R=b.getBoundingClientRect();
    b.querySelectorAll('*').forEach(e=>{if(!e.getClientRects().length) return; const r=e.getBoundingClientRect();
      if(getComputedStyle(e).visibility==='hidden') return;
      if(r.right>R.right+1.5||r.left<R.left-1.5){ if(!e.closest('.od')) out.spill.push((e.textContent||e.tagName).trim().slice(0,30)+' @'+Math.round(r.left)+'-'+Math.round(r.right)+' in '+Math.round(R.left)+'-'+Math.round(R.right)); }});
  }
  out.errs=window.__errs; return out})(%s)"""
port = 10100 + (hash(TAG) % 50) * 3
rows = []
for w, h in WIDTHS:
    for theme in ('dark', 'light'):
        for lang in ('ru', 'en'):
            c = C(port=port, gl=True); port += 1
            c.size(w, h, dpr=1, mobile=w < 768)
            c.go(BASE + PAGE + f'?qa={w}{theme}{lang}', init=INIT + f"localStorage.setItem('theme','{theme}');localStorage.setItem('lang','{lang}')")
            time.sleep(2.5)
            c.js("document.documentElement.style.scrollBehavior='auto'")
            # walk the page so lazy blocks and reveals run
            H = c.js('document.documentElement.scrollHeight')
            for y in range(0, H, h):
                c.js(f'scrollTo(0,{y})'); time.sleep(.12)
            time.sleep(.8)
            r = c.js(CHECK % json.dumps(BLOCKS[PAGE]))
            rows.append({'w': w, 'theme': theme, 'lang': lang, **r})
            c.close()
bad = [x for x in rows if x['overflowX'] > 0 or x['spill'] or x['errs']]
print(f'{TAG}: {len(rows)} combinations, problems in {len(bad)}')
for x in bad:
    print(' ', x['w'], x['theme'], x['lang'], 'overflowX', x['overflowX'], 'spill', x['spill'][:4], 'errs', x['errs'][:3])
json.dump(rows, open(f'qa_{TAG}.json', 'w'), ensure_ascii=False, indent=1)
