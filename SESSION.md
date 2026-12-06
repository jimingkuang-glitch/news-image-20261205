# Build notes — 5 December 2026 in one image

Entry for the make.fun bounty "Sum up 5 December's world news in one image"
($100, fifty paid places), at https://make.fun/bounty/news-image-20261205.
The bounty closes 2026-12-07 00:00 UTC, which is 08:00 CST the same day.

## The twelve stories

Each one below was checked on 2026-12-06 against reporting published on
5 December 2026. Nothing here was invented.

1. **Fujian tunnel fire, 26 dead** — A lorry tyre caught fire inside the
   Jikeng Tunnel on the Shenyang–Haikou Expressway and a bus was trapped
   behind it: 22 people died at the scene and four more in hospital.
   Reported by CCTV, Xinhua and AFP on Saturday 5 December.
2. **F-16 lost over the Strait of Hormuz** — A US F-16 went down in the
   strait; an unmanned US vessel picked up the pilot. The Pentagon's
   working belief is that an Iranian missile brought it down. AP and the
   Washington Post, 5 December.
3. **Fort Hood shooter put to death** — Former Army Major Nidal Hasan was
   executed by firing squad at Fort Hood for the 2009 attack in which
   13 people were killed. AP Top Stories, 5 December.
4. **Mine camp attacked in Balochistan** — Gunmen struck a mining camp,
   killing five people and taking about two dozen hostage. AP, 5 December.
5. **Waltz to be press secretary** — Trump picked UN Ambassador Mike Waltz,
   his former national security adviser, as the next White House press
   secretary. AP, 5 December.
6. **Gambia goes to the polls** — Gambians voted on Saturday, dropping
   marbles into metal drums to pick their next president. AP Top Stories,
   5 December.
7. **No exit strategy for the Iran war** — Regional and international
   leaders voiced concern that the US–Iran war has no clear exit
   strategy, while Iran's top diplomat warned things could spiral out of
   control at any moment. AP Top Stories, 5 December.
8. **Posthumous pardons for Billie Holiday and Joe Louis** — Trump pardoned
   jazz singer Billie Holiday over a 1947 drug conviction, and boxer Joe
   Louis over tax offences. AP and NPR (published 5 December; announced
   Friday 4 December).
9. **Chinese hackers inside CIA and FBI networks** — Suspected Chinese
   hackers got into sensitive US government networks, the CIA and FBI
   among them, with an advanced AI hacking tool. New York Times, via AJP,
   5 December.
10. **Democrats look to rein in the Iran war** — Democrats see fresh leverage
    to restrict Trump's war in Iran as a possible government shutdown
    approaches. AP, 5 December.
11. **US warning on gang attacks in Guatemala City** — The US Embassy
    warned of specific, credible information that a violent gang is
    planning attacks in Guatemala City. AP, 5 December.
12. **Brooklyn Bridge march for a slain chef** — New Yorkers marched across
    the Brooklyn Bridge to honour a Chinese chef killed on the subway.
    AP (Toronto Star), 5 December.

## How it is built

`main.py` uses only the Python 3 standard library. A hand-made 5x7 pixel
font is painted onto an RGB canvas to make a 1024x1024 newspaper front
page called "THE DAILY WIRE": a masthead, a date bar, and a 3-by-4 grid of
story cards, each with a colour-coded section kicker. A small PNG encoder
built on zlib and struct writes out `entry.png`. There is no network use,
no randomness and no clock, so two runs write the same bytes.

```sh
MAKEFUN_OUTPUT_DIR=out python3 main.py
```

## Self-test, 2026-12-06

- Two runs write byte-identical entry.png (sha256 8e1b7171…).
- entry.png measures 1024x1024 and 25,077 bytes, under the 1 MiB cap.
- The code asserts every story card fits its cell.
- The render was inspected at full size: no text overlaps anywhere.
