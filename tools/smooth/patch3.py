#!/usr/bin/env python3
"""OGSMOOTH3 (Dec 28 2026, v303u): white screen on a FAST zoom-out ("god mode").
Usage: python3 -I tools/smooth/patch3.py <index.html> [out]. Refuses to run twice. Restamp sw.js afterwards (tools/smooth/restamp.py).

Cause: during a pinch the whole map (tiles, SVG, pin canvas) is moved as one CSS-transformed piece and only redrawn after the fingers
lift. A fast pinch-out shrank that piece to 1/12 of its size before any redraw, while tiles for the new view kept loading into it at
the old scale. The piece then covered ~144 screens of its own space; iPhone Safari paints such layers at full 3x resolution (it does not
lower the resolution for a shrunk layer), so a single fast pinch asked for over 1.5 GB of graphics memory and iOS killed the page.
Fix: as soon as the map piece is shrunk below 0.6x mid-gesture, redraw at the current view and carry on with the gesture from there
(at most once per frame, at once below 0.4x), so the painted area stays within a few screens."""
import sys
src = sys.argv[1]; out = sys.argv[2] if len(sys.argv) > 2 else src
s = open(src, encoding='utf-8').read()
if 'OGSMOOTH3' in s: sys.exit('already has OGSMOOTH3')
old = ("  stage.style.transform=`matrix(${k},0,0,${k},${tx},${ty})`; if(T3.on) T3.fast(); tilesSoon(); }")
new = ("  stage.style.transform=`matrix(${k},0,0,${k},${tx},${ty})`; if(T3.on) T3.fast(); tilesSoon();\n"
       "  // OGSMOOTH3: a fast pinch-out shrank the map piece to ~1/12 before any redraw (iPhone paints it at full size: >1.5 GB, white screen).\n"
       "  // Below 0.6x, redraw at the current view mid-gesture (once per frame; at once below 0.4x).\n"
       "  if(GES.active&&k<0.6){ const rb=()=>{ if(stageFast.rq){ cancelAnimationFrame(stageFast.rq); stageFast.rq=0; } if(!GES.active||!VIEW.vb||VIEW.vb.w/vb.w>=0.6) return;\n"
       "    try{ commit(true); }catch(e){ OGE.err('rebase',e); } GES.dirty=false; }; if(k<0.4) rb(); else if(!stageFast.rq) stageFast.rq=requestAnimationFrame(rb); } }")
if s.count(old) != 1: sys.exit('stageFast not found')
s = s.replace(old, new)
open(out, 'w', encoding='utf-8').write(s)
print('OGSMOOTH3 applied ->', out)
