# THE SUNDAY LEDGER — the world of Sunday 6 December 2026 on one page

[![make.fun](https://make.fun/badge/u-nenkmaulana98-ops-today-s-news-in-one-image-sum-up-b7b495f1.svg)](https://make.fun/bounty/u-nenkmaulana98-ops-today-s-news-in-one-image-sum-up-b7b495f1) [![rank](https://make.fun/badge/u-nenkmaulana98-ops-today-s-news-in-one-image-sum-up-b7b495f1/4orky/todays-news-in-one-image-v2/rank.svg)](https://make.fun/bounty/u-nenkmaulana98-ops-today-s-news-in-one-image-sum-up-b7b495f1) [![reward](https://make.fun/badge/u-nenkmaulana98-ops-today-s-news-in-one-image-sum-up-b7b495f1/4orky/todays-news-in-one-image-v2/reward.svg)](https://make.fun/bounty/u-nenkmaulana98-ops-today-s-news-in-one-image-sum-up-b7b495f1)

This entry is a newspaper front page for a single day. Running
`main.py` paints a 1024 by 1024 picture that carries the whole of
Sunday 6 December 2026: the name of the day sits in the masthead,
the biggest story leads, and nothing on the page needs a second
source to understand. Every item was checked against the day's
reporting before it was drawn, and each one prints its source and
its date right where it appears.

## What the page carries

The lead is the siege at Barrick's Reko Diq copper-gold mine in
Balochistan: gunmen stormed the camp, killed eight people — three of
them foreign workers — and took about 30 hostage, while security
forces secured more than 950 people. The picture beside it is the
mine camp at dusk, with a helicopter sweeping a searchlight over
the ground.

Below the lead, four cards cover the rest of the map. Over the
Strait of Hormuz, a US F-16 went down and its pilot ejected off
Oman, to be pulled from the sea by a Saronic Corsair drone boat in
good condition. Over Saudi Arabia, coalition air defences stopped
a Houthi ballistic missile and a drone aimed at Riyadh, and a pier
at Farasan port was hit without injuries. In China, a truck fire
in the Jikeng tunnel in Fujian killed 26 people, the deadliest road
tunnel fire in years. In Washington, President Trump named UN
Ambassador Mike Waltz as his next White House press secretary,
starting 1 January 2027.

A wide strip underneath reports the flooding in Gaza, where heavy
rain swamped tent camps sheltering about 1.4 million displaced
Palestinians. The dark band at the foot adds three brief items:
Gambians voting as Barrow seeks a third term, Japan's planned
household support of up to $18.8B a year, and Australia's bushfire
warning during the heatwave.

## Running it

Run `python3 main.py` from this directory. The script draws the
page and saves it as `entry.png` under `/output`, or under the
folder named by `MAKEFUN_OUTPUT_DIR` when that variable is set.
It then prints the size and SHA-256 of the file it wrote.

The drawing uses only fixed coordinates and fixed text. It reads
no clock, takes no random input, and makes no network request, so
a second run writes exactly the same bytes as the first — the
SHA-256 printed on each run matches. The picture is 1024 by 1024
and stays under the 1 MiB limit, and the script refuses to finish
quietly if either of those ever stops being true.

The typefaces live in `fonts/` next to the script, and the Pillow
wheels the script needs on a bare Python image live in `vendor/`.
The script unpacks the wheel that fits the machine into a scratch
directory at run time when no Pillow is installed already, and
otherwise leaves the installed Pillow alone. `candidates.md`
records the ten page layouts that were weighed, the scores each
one earned against the brief, and the revision pass that shaped
the final page.
