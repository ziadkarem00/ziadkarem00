# Night Shift hourly artwork

The original hero-banner.jpg remains unchanged. A standard-library Python generator embeds it in a self-contained SVG. Precisely clipped sky and CRT overlays display an approximate Cairo solar phase and an airport METAR observation from NOAA Aviation Weather Center (HECA). The clock display is visibly switched off; observation and generation times remain in the accessible SVG description/title as freshness metadata. Weather older than three hours or unavailable is labeled unavailable, not invented. No geolocation, viewer tracking, third-party script, API key or paid plan is needed.

The CRT samples author-matched default-branch commits in the ten most recently pushed public, owned, non-fork repositories. It excludes this profile repository and does not show private commits or raw commit messages. Repository names may be abbreviated to fit the original screen. The view is a snapshot, not live traffic or a comprehensive audit of all commits.

Motion is subtle CSS cloud drift, rain (when reported), alternating emphasis on the two actual public commit rows and a blinking CRT cursor. The reduced-motion media query disables animations. Static renderers may show a single frame.

The workflow runs approximately hourly (minute 17) on the default branch and can be manually dispatched. GitHub may delay or skip scheduled runs and may disable public repository schedules after 60 days of inactivity; GitHub's image cache may delay displays as well. Output lives on the dedicated `night-shift-render` branch; the profile source is not rewritten every hour. No secrets beyond the built-in repository-scoped GITHUB_TOKEN are required. A missing source yields an honest fallback; don't rerun repeatedly. To disable, disable the refresh workflow and restore the original illustration path in README.md.

Local test:
```
python3 -m unittest discover -s scripts -p 'test_night_shift.py'
python3 scripts/night_shift.py --output /tmp/night-shift.svg
```

## Featured work

The four featured cards embed the genuine public screenshots with subtle editorial accents only (not fake app actions). Every original image is the static reduced-motion fallback, and each original link is retained. Regenerate deliberately only after checking the source dimensions and recalibrating accents if changed: python3 scripts/feature_art.py. Source screenshot hashes are embedded in each SVG description.
