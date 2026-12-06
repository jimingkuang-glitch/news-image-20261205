# SESSION.md — news-image-20261205

Bounty: make.fun "Sum up 5 December's world news in one image" ($100, 50 places).
Deadline: 2026-12-07 00:00 UTC (2026-12-07 08:00 CST).
Official page: https://make.fun/bounty/news-image-20261205

## News used (all verified 2026-12-06 against reporting of 5 December 2026)

1. **Tunnel fire kills 26 in Fujian** — A truck tyre fire in the Jikeng Tunnel on the Shenyang-Haikou Expressway trapped a bus behind it; 22 died at the scene, 4 more in hospital. Sources: CCTV, Xinhua, AFP (reported Saturday 5 Dec).
2. **F-16 down in Strait of Hormuz** — A US F-16 crashed in the strait; its pilot was rescued by an unmanned US vessel. The Pentagon believes an Iranian missile likely downed it. Sources: AP, Washington Post (5 Dec).
3. **Fort Hood shooter executed** — Former Army Major Nidal Hasan was executed by firing squad at Fort Hood for the 2009 attack that killed 13 people. Source: AP Top Stories, 5 Dec.
4. **Gunmen hit Balochistan mine camp** — Gunmen attacked a mining camp in Balochistan, killing 5 and taking about two dozen hostage. Source: AP, 5 Dec.
5. **Waltz named press secretary** — Trump named UN Ambassador Mike Waltz, his former national security adviser, as the next White House press secretary. Source: AP, 5 Dec.
6. **Gambia votes for president** — Gambians voted on Saturday, dropping marbles into metal drums to choose their next president. Source: AP Top Stories, 5 Dec.
7. **Iran war: no exit strategy** — Regional and international leaders voiced concern over the lack of a clear exit strategy for the US-Iran war, while Iran's top diplomat warned things could go out of control at any moment. Source: AP Top Stories, 5 Dec.
8. **Trump pardons Billie Holiday** — Trump granted a posthumous pardon to jazz singer Billie Holiday for a 1947 drug conviction, and one to boxer Joe Louis for tax offences. Sources: AP, NPR (published 5 Dec; announced Friday 4 Dec).
9. **China hackers hit CIA, FBI** — Suspected Chinese hackers breached sensitive US government networks, including the CIA and FBI, using an advanced AI hacking tool. Source: New York Times, via AJP, 5 Dec.
10. **Democrats press to curb Iran war** — Democrats see new leverage to restrict Trump's war in Iran as a possible government shutdown looms. Source: AP, 5 Dec.
11. **US warns of gang attacks in Guatemala** — The US Embassy warned of specific and credible information that a violent gang is planning attacks in Guatemala City. Source: AP, 5 Dec.
12. **March for chef killed on subway** — New Yorkers marched across the Brooklyn Bridge to honour a Chinese chef killed on the subway. Source: AP (Toronto Star), 5 Dec.

No story was invented. All twelve stories were reported on 5 December 2026.

## Build

Pure Python 3 standard library only (`main.py`): a hand-built 5x7 pixel
font on an RGB raster draws a 1024x1024 newspaper front page ("THE DAILY
WIRE": masthead, date bar, 3 columns x 4 rows = 12 story cards with
colour-coded section kickers) and writes `entry.png` via a small
zlib/struct PNG encoder. No network, no randomness, no clock — two runs
are byte-identical (verified by sha256 comparison; see self-test below).

```sh
MAKEFUN_OUTPUT_DIR=out python3 main.py
```

## Self-test (2026-12-06)

- Two runs produce byte-identical entry.png (sha256 8e1b7171…).
- entry.png is 1024x1024, 25,077 bytes, under 1 MiB.
- Layout asserted in code: no story card overflows its cell.
- Visual check: render inspected at full size, no overlapping text.
