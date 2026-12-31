"""Create visual-only accents over the four genuine featured screenshots.

Pass --sources DIR containing the source screenshots named context.png, md.png,
slipweft.png, cache.png for fully local regeneration; otherwise fetch the
original public PNGs explicitly. No metrics, screenshot text, or app state
are modified. All dimensions and accents are calibrated to the source images.
"""
import argparse, base64, hashlib, struct, urllib.request
from pathlib import Path

ROOT=Path(__file__).resolve().parents[1]
CARDS={
"context":("Context Forge — workspace and token budget",1543,972,
"https://raw.githubusercontent.com/ziadkarem00/Context-Forge/main/docs/screenshots/context-forge-workspace.png",
'<path class="accent trace" d="M1189 152h317v239h-317z" stroke="#e9b477" stroke-width="5" fill="none" stroke-linecap="round" stroke-dasharray="104 1010"/>',
'.trace{animation:trace 6.8s ease-in-out infinite;opacity:.88}@keyframes trace{from{stroke-dashoffset:0}to{stroke-dashoffset:-1114}}'),
"md":("MD Forge — document converter",1618,997,
"https://raw.githubusercontent.com/ziadkarem00/md-forge/main/docs/screenshots/md-forge-converter.png",
'<g class="accent breathe" stroke="#efbf8b" stroke-width="5" stroke-linecap="round" fill="none"><path d="M820 544h18m-18 0v20M954 544h-18m18 0v20M820 602h18m-18 0v-20M954 602h-18m18 0v-20"/></g>',
'.breathe{animation:breathe 5.6s ease-in-out infinite}@keyframes breathe{0%,100%{opacity:.20}50%{opacity:.95}}'),
"slipweft":("Slipweft — synthetic ticket review",1366,1060,
"https://raw.githubusercontent.com/ziadkarem00/Slipweft/v1.1.0/docs/review.png",
'<path class="accent reveal" d="M154 408H1211" fill="none" stroke="#b9794b" stroke-width="4" stroke-linecap="round" stroke-dasharray="140 920"/>',
'.reveal{animation:reveal 7s ease-in-out infinite;opacity:.81}@keyframes reveal{0%{stroke-dashoffset:140;opacity:0}15%{opacity:.9}85%{opacity:.9}100%{stroke-dashoffset:-1058;opacity:0}}'),
"cache":("CacheScope — project storage scan",1200,1060,
"https://raw.githubusercontent.com/ziadkarem00/CacheScope/v0.2.0/screenshots/scan.png",
'<g class="accent bracket" stroke="#f3bc91" stroke-width="5.5" fill="none" stroke-linecap="round"><path d="M49 472v-22h31M49 915v22h31"/><path d="M625 472v-22h-31M625 915v22h-31"/></g>',
'.bracket{animation:bracket 8s ease-in-out infinite}@keyframes bracket{0%,100%{opacity:.15}30%,65%{opacity:.95}}')
}

def render(key, png):
    title,w,h,url,accent,motion=CARDS[key]
    assert png[:8]==b'\x89PNG\r\n\x1a\n', "Expected genuine PNG"
    assert struct.unpack('>II',png[16:24])==(w,h), "Source dimensions changed; inspect and recalibrate"
    digest=hashlib.sha256(png).hexdigest()
    b64=base64.b64encode(png).decode()
    return f"""<svg xmlns="http://www.w3.org/2000/svg" xmlns:xlink="http://www.w3.org/1999/xlink" viewBox="0 0 {w} {h}" role="img">
<title>{title}</title>
<desc>Unmodified genuine screenshot, source SHA256 {digest}. Animated editorial emphasis only; not a recorded app interaction.</desc>
<style>{motion}@media(prefers-reduced-motion:reduce){{.accent{{animation:none;opacity:0}}}}</style>
<image width="{w}" height="{h}" xlink:href="data:image/png;base64,{b64}"/>
{accent}
</svg>"""

def main():
    ap=argparse.ArgumentParser()
    ap.add_argument("--sources",type=Path)
    ap.add_argument("--output",type=Path,default=ROOT/"assets/featured")
    args=ap.parse_args()
    args.output.mkdir(parents=True,exist_ok=True)
    for key,(_,_,_,url,_,_) in CARDS.items():
        data=(args.sources/(key+".png")).read_bytes() if args.sources else urllib.request.urlopen(urllib.request.Request(url,headers={"User-Agent":"NightShift featured screenshots"}),timeout=30).read()
        (args.output/(key+".svg")).write_text(render(key,data))
        print(key,len(data),"source SHA256",hashlib.sha256(data).hexdigest())

if __name__=="__main__":main()
