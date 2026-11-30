# Judge model, calibration, and where this entry stands

Written in-session after scouting the live board of
`post-x-nine-seconds-before-the-20261129-0600` (736 submissions at the time of
reading, GET /api/competitions/<slug>/leaderboard, 30 Nov 2026 12:0x UTC).

Two separate judges decide this bounty, and they barely overlap:

* **Gate judge** (automatic, pass/fail): POST.json shape, the post readable
  through FxTwitter, native video, `make.fun`/`@makefunai` in the text, one of
  our play codes, repo public + created after the opening + OSI license,
  transcript gate. Nothing here reads the video.
* **Audience judge** (the score): `views + 10 x (likes + reposts + quotes +
  replies)`, read once after the deadline. Admins only step in for
  disqualification (off-subject, missing end card, made outside the sessions).

## 1. What the board says (scout, real numbers)

| Rank | Score | Views | Handle |
|------|-------|-------|--------|
| 1 | 22,383 | 19,543 | pkpakkumis |
| 2 | 16,290 | 14,700 | pietsomo |
| 3 | 14,492 | 12,542 | peacemaker |
| 25 | 2,380 | 2,100 | pahing |
| 50 | 914 | 664 | picazo |
| 75 | 371 | 51 | zahra-alya |
| 100 | 201 | 161 | rapid-ibis-27 |
| 200 | 55 | 25 | hang |
| median | 17 | — | — |

Top three posts, read through FxTwitter:

| Post | Views | Likes | Reposts | Replies | Video |
|------|-------|-------|---------|---------|-------|
| @ODD_SYNDICATE | 19,548 | 269 | 9 | 5 | 30.5 s, 1080x1920 |
| @pietsumoys | 16,146 | 140 | 13 | 5 | 9.0 s, 720x1280 |
| @Kiencx999 | 25,365 | 109 | 4 | 5 | 14.5 s, 1280x720 |

Patterns that actually pay here:

1. **Views carry the score; interactions carry the placement.** 664 views plus
   ~25 interactions was enough for 50th. Placing is a distribution problem, not
   a production problem.
2. **Short wins.** The 9 s and 14.5 s entries outranked 30 s ones. Completion
   and replay beat length.
3. **Flat broadcast graphics beat cinematic footage.** Frames pulled from the
   top entries are a giant numeral, a stake line, and a short event log on
   near-black. No B-roll, no narration.
4. **The post text is a one-line summary, the bounty line verbatim, then the
   play code.** Nothing else.

## 2. The rubric used to score our own cut

Compliance is a hard gate (any miss = 0, not a deduction). After that, the
audience rubric, 100 points:

| Weight | Dimension | What earns the points |
|--------|-----------|----------------------|
| 25 | Hook (0-1.5 s) | Reads at thumbnail size; a number, a stake, a clock |
| 15 | Stake clarity | What is being won, how many are paid, when it closes |
| 20 | Tension | Countdown cadence, ranks changing, no dead air |
| 15 | Payoff | A named last entry, then LOCKED, then a frozen board |
| 15 | Reply/quote bait | A question the viewer can answer in one line |
| 10 | Craft | Legibility, safe margins, loudness, no overlap, end card intact |

Calibration: scoring the top three on this rubric puts them at 84-90. A cut
must land there, or it is not competitive on craft alone.

## 3. Scores

v1 (24.5 s content + 5 s card): hook 18, stake 13, tension 15, payoff 11,
bait 9, craft 7 = **73**. Defects found by looking at the frames: two texts
drawn on the same baseline in the hook, six crowded rows, a 5 s countdown tail
that added nothing, and the closing question fading in on top of the
leaderboard.

v2 (17.5 s content + 5 s card, the delivered file): hook 21, stake 14,
tension 17, payoff 13, bait 12, craft 9 = **86**.

Compliance gate on v2:

- [x] Subject: entries landing, board settling, the lock
- [x] Stake named on screen: `$100 pooled, 1st $20, top 50 paid`, close time
- [x] Last entry named and labelled: `LAST ENTRY: #5 - DRAMATIZED`
- [x] Ends on make.fun's own 9:16 card from the press pack, uncropped
- [x] Referral code `zq51226r` typed into the card's field
- [x] 1080x1920, 30 fps, H.264 + AAC, 22.5 s (limit 140 s)

Measured: 22.5 s, 1,427,148 bytes, 508 kb/s, -19.9 LUFS integrated,
-1.1 dBFS true peak, mono 48 kHz.

## 4. What the score needs (targets, not promises)

- To clear 50th (914): about 700 views and 25 interactions.
- To reach 14th (~2,500): about 1,800 views and 80 interactions.
- Interactions are worth 10 views each, so a reply-friendly line in the post
  text is worth more than a pretty frame.

Engagement is not bought, botted or podded: that is a disqualification, and the
plan is to post once from the public account, share it organically, and leave
it up.

## 5. Known gaps

- Views are the one variable this build cannot control; the video is only as
  good as the account's reach on the day.
- The leaderboard is fictional and labelled as such on every frame that shows
  it, so the video does not claim any real entry or result.
- Audio is synthesised (ticks, hits, a riser, a low bed). No licensed music.
