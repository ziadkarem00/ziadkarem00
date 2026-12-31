"""Render Night Shift as a self-contained, periodically refreshed SVG."""
import argparse, base64, datetime as dt, html, json, math, os, re, urllib.request
from pathlib import Path
from zoneinfo import ZoneInfo

ROOT = Path(__file__).resolve().parents[1]
CAIRO = ZoneInfo("Africa/Cairo")
USER = "ziadkarem00"
UTC = dt.timezone.utc
WEATHER_URL = "https://aviationweather.gov/api/data/metar?ids=HECA&format=json"

def request_json(url, token=None):
    headers = {"User-Agent": "NightShift-public-profile", "Accept": "application/json"}
    if token and url.startswith("https://api.github.com/"):
        headers["Authorization"] = "Bearer " + token
        headers["X-GitHub-Api-Version"] = "2022-11-28"
    req = urllib.request.Request(url, headers=headers)
    with urllib.request.urlopen(req, timeout=15) as response:
        return json.load(response)

def solar_altitude(now):
    # Approximate NOAA solar position equations, Cairo city center, no geolocation.
    utc = now.astimezone(UTC)
    gamma = 2 * math.pi / 365 * (utc.timetuple().tm_yday - 1 + (utc.hour - 12 + utc.minute/60)/24)
    e = 229.18*(0.000075+0.001868*math.cos(gamma)-0.032077*math.sin(gamma)-0.014615*math.cos(2*gamma)-0.040849*math.sin(2*gamma))
    dec = 0.006918-0.399912*math.cos(gamma)+0.070257*math.sin(gamma)-0.006758*math.cos(2*gamma)+0.000907*math.sin(2*gamma)-0.002697*math.cos(3*gamma)+0.00148*math.sin(3*gamma)
    angle = math.radians(((utc.hour*60+utc.minute+e+4*31.2357) % 1440)/4-180)
    lat = math.radians(30.0444)
    return math.degrees(math.asin(math.sin(lat)*math.sin(dec)+math.cos(lat)*math.cos(dec)*math.cos(angle)))

def phase(now):
    angle = solar_altitude(now)
    h = now.astimezone(CAIRO).hour
    if angle > 5: return "Morning" if h < 11 else "Daylight"
    if angle >= -6: return "Sunrise" if h < 12 else "Sunset"
    return "Midnight" if h < 3 else "Night"

def weather(now):
    try:
        rows = request_json(WEATHER_URL)
        row = next(x for x in rows if x.get("icaoId") == "HECA")
        observed = dt.datetime.fromtimestamp(int(row["obsTime"]), UTC)
        if not dt.timedelta(minutes=-10) <= now-observed <= dt.timedelta(hours=3):
            raise ValueError("stale observation")
        temp = float(row["temp"])
        if not -50 < temp < 60: raise ValueError("temperature out of range")
        raw = str(row.get("wxString") or "") + " " + str(row.get("rawOb") or "")
        words = raw.split()
        mode = ("Rain" if any(re.fullmatch(r"[-+]?\b(?:SH|TS|FZ)?(?:RA|DZ)(?:[A-Z]{2})?", w) for w in words)
                else "Haze" if any(w in {"HZ","BR","FG","DU","SA"} for w in words)
                else "Clouds" if row.get("cover") in {"FEW","SCT","BKN","OVC"} else "Clear" if row.get("cover") in {"CLR","SKC","NSC","NCD","CAVOK"} or "CAVOK" in words else "Unknown")
        return {"mode":mode,"label":f"{temp:g}°C · {mode}","observed":observed.astimezone(CAIRO).strftime("%H:%M")}
    except (ValueError, StopIteration, KeyError, TypeError, OSError):
        return {"mode":"Unknown","label":"Weather unavailable","observed":None}

def commits():
    # No authenticated private listing. Public owner repositories only and author-filtered
    # default branch commits. Never read private repo content or expose commit emails.
    token = os.environ.get("GITHUB_TOKEN")
    try:
        repos = request_json(f"https://api.github.com/users/{USER}/repos?type=owner&sort=pushed&direction=desc&per_page=100", token)
        rows = []
        repo_list = [r for r in repos if r.get("private") is False and r.get("owner",{}).get("login","").lower()==USER and r.get("name","").lower()!=USER and not r.get("fork")]
        for repo in repo_list[:10]:
            name = repo.get("name","")
            if not re.fullmatch(r"[A-Za-z0-9_.-]{1,100}",name): continue
            try:
                entries = request_json(f"https://api.github.com/repos/{USER}/{name}/commits?author={USER}&per_page=3", token)
                for c in entries:
                    if (c.get("author") or {}).get("login","").lower()!=USER: continue
                    sha = c.get("sha","")
                    if not re.fullmatch(r"[0-9a-f]{40}",sha): continue
                    info = c.get("commit",{})
                    # Screen shows repo and hash only; avoid publishing raw author strings/messages.
                    stamp = dt.datetime.fromisoformat(info["committer"]["date"].replace("Z","+00:00"))
                    rows.append((stamp,name,sha[:7]))
            except (ValueError,KeyError,TypeError,OSError): continue
        rows.sort(reverse=True)
        return [(name,sha) for _,name,sha in rows[:2]]
    except (ValueError,KeyError,TypeError,OSError): return []

def esc(v): return html.escape(str(v),quote=True)

def render(now, wx, recent):
    local=now.astimezone(CAIRO)
    stage=phase(now)
    palette={
      "Sunrise":("#536f82","#efac72",.89),
      "Morning":("#5989a6","#cfb891",.83),
      "Daylight":("#709cae","#dfcca5",.88),
      "Sunset":("#68557c","#e4a060",.9),
      "Night":("#101f36","#28415c",.12),
      "Midnight":("#0a1429","#1e2d49",.14)
    }
    top, bottom, opacity=palette[stage]
    art=base64.b64encode((ROOT/"assets/night-shift/hero-banner.jpg").read_bytes()).decode()
    # Mask sky before the roof silhouettes; never tint frame, plant, raccoon, lamp or desk.
    sky='M0 0H94L94 99L0 90Z M116 0H188L189 105L116 100Z M0 112L94 124L94 164L78 166L76 128L71 128L66 136L66 170L34 168L34 173L0 181Z M120 121L204 131L204 190L181 190L178 170L173 170L170 179L167 190L151 190L151 163L147 151L143 160L140 193L121 193Z'
    # Keep the original glass housings and wooden base, but their display is off.
    # Dark glass masks conceal the baked-in numerals and colon, not the surrounding art.
    dark_tubes='<rect x="323" y="168" width="8" height="35" fill="#44352b" opacity=".98"/>'+''.join(
        f'<rect x="{x}" y="165" width="18" height="36" rx="7" fill="url(#tube-off)" stroke="#6d5140" stroke-width=".6"/><path d="M{x+4} 172L{x+4} 191" stroke="#ae8f66" opacity=".25" stroke-width="1.1"/>'
        for x in (281,306,331,356))
    if wx["mode"]=="Rain":
        weather_art='<g class="rain" stroke="#bbd8df" opacity=".66" stroke-width="1.3">'+''.join(f'<path d="M{x} {y}l-5 12"/>' for x,y in [(20,20),(42,46),(70,10),(85,69),(131,15),(151,47),(177,20),(192,74)])+'</g>'
    elif wx["mode"]=="Clouds":
        weather_art='<g class="drift" fill="#e5d9c4" stroke="#575c65" stroke-width="1" opacity=".72"><path d="M-16 55 Q1 43 16 51Q30 27 48 45Q54 38 65 56Z"/><path d="M114 43Q130 36 143 43Q159 21 174 39Q191 29 211 49L114 49Z" /></g>'
    elif wx["mode"]=="Haze":
        weather_art='<path d="M-10 44H215M-10 59H215M-10 83H215" stroke="#c1ae91" opacity=".55" stroke-width="13"/>'
    elif wx["mode"]=="Clear" and stage in {"Sunrise","Morning","Daylight","Sunset"}:
        weather_art='<circle cx="47" cy="38" r="18" fill="#ffe0a5" opacity=".9" />'
    else: weather_art=""
    rows=""
    for i,(name,sha) in enumerate(recent):
        y=254+18*i
        label=name if len(name)<=13 else name[:12]+"~"
        rows+=f'<g class="commit-row commit-{i}"><text x="311" y="{y}" class="crt-label">{esc(label)}</text><text x="311" y="{y+8}" class="crt-hash">&gt; {esc(sha)}</text></g>'
    if not rows: rows='<text x="311" y="260" class="crt-label">public feed</text><text x="311" y="274" class="crt-hash">unavailable</text>'
    weather_caption=f'HECA {wx["observed"]} · {wx["label"]}' if wx["observed"] else wx["label"]
    details="; ".join(f"{name} {sha}" for name,sha in recent) or "Public commit feed unavailable"
    stamp=local.strftime("%d %b %Y %H:%M")
    return f'''<svg xmlns="http://www.w3.org/2000/svg" xmlns:xlink="http://www.w3.org/1999/xlink" viewBox="0 0 1400 466" role="img">
<title>Night Shift · {esc(stage)} · Cairo {esc(stamp)}</title>
<desc>{esc(weather_caption)}. Latest sampled public default-branch commits: {esc(details)}. Hourly snapshot; the original numeral display is off.</desc>
<defs><clipPath id="sky"><path d="{sky}"/></clipPath><clipPath id="screen"><path d="M305 245Q306 237 317 237L372 233Q381 233 384 242L386 279Q387 288 376 291L318 294Q310 294 309 285Z"/></clipPath>
<linearGradient id="outside" x2="0" y2="1"><stop stop-color="{top}"/><stop offset="1" stop-color="{bottom}"/></linearGradient>
<radialGradient id="tube-off" cx=".36" cy=".32" r=".8"><stop stop-color="#514335"/><stop offset="1" stop-color="#211e1b"/></radialGradient>
<linearGradient id="crt" x2="0" y2="1"><stop stop-color="#143a34"/><stop offset="1" stop-color="#275b45"/></linearGradient>
<pattern id="scanlines" width="4" height="2" patternUnits="userSpaceOnUse"><path d="M0 0H4" stroke="#c7ffc1" stroke-width=".3" opacity=".16"/></pattern></defs>
<style>.crt-label{{font: bold 7.5px monospace;fill:#d9ffc9}} .crt-hash{{font:7px monospace;fill:#99da9c}} .caption{{font: 10px monospace;fill:#eee5cb}} .drift{{animation:drift 18s ease-in-out infinite alternate}} .rain{{animation:rain 2s linear infinite}} .cursor{{animation:blink 1.8s steps(1) infinite}} .commit-row{{animation:commit-focus 8s ease-in-out infinite}} .commit-1{{animation-delay:-4s}} @keyframes commit-focus{{0%,100%{{opacity:1}} 50%{{opacity:.48}}}} @keyframes drift{{to{{transform:translateX(8px)}}}} @keyframes rain{{to{{transform:translate(-6px,16px)}}}} @keyframes blink{{50%{{opacity:.15}}}} @media(prefers-reduced-motion:reduce){{.drift,.rain,.cursor,.commit-row{{animation:none}}}}</style>
<image width="1400" height="466" xlink:href="data:image/jpeg;base64,{art}"/>
<g clip-path="url(#sky)"><rect width="220" height="210" fill="url(#outside)" opacity="{opacity}"/>{weather_art}</g>
<g>{dark_tubes}</g>
<g clip-path="url(#screen)"><path d="M300 230H391V300H300Z" fill="url(#crt)"/><rect x="300" y="230" width="91" height="70" fill="url(#scanlines)"/><text x="311" y="243" class="crt-hash">GIT / PUBLIC</text>{rows}<rect class="cursor" x="364" y="283" width="5" height="2.5" fill="#d9ffc9"/></g>
<g><rect x="5" y="5" width="202" height="25" rx="3" fill="#142125" opacity=".89"/><text x="12" y="15" class="caption">CAIRO · {esc(stage.upper())}</text><text x="12" y="25" class="caption">{esc(wx["label"])}</text></g>
<g><rect x="1008" y="445" width="386" height="15" rx="3" fill="#172227" opacity=".94"/><text x="1390" y="456" text-anchor="end" class="caption">HOURLY SNAPSHOT · NOAA HECA / PUBLIC GIT</text></g>
</svg>'''

def main():
    p=argparse.ArgumentParser()
    p.add_argument("--output",type=Path,required=True)
    p.add_argument("--fixture",type=Path,help="Local visual-only fixture instead of network")
    args=p.parse_args()
    if args.fixture:
        f=json.loads(args.fixture.read_text())
        now=dt.datetime.fromisoformat(f["now"])
        wx=f["weather"]; recent=f["commits"]
    else:
        now=dt.datetime.now(UTC); wx=weather(now); recent=commits()
    svg=render(now,wx,recent)
    args.output.parent.mkdir(parents=True,exist_ok=True)
    args.output.write_text(svg)
    print(f"Rendered {phase(now)}: {wx['label']}; {len(recent)} public entries")

if __name__=="__main__": main()
