# PRODUCT

**Name**: KALLAX ou KOUDOUGOU
**Type**: binary guessing game for the web, ten rounds, mobile-first.
**Format**: one name appears, two buttons, the player guesses whether it is an
IKEA catalogue product or a real African place name. Immediate reveal with the
card: furniture type and price, or country and population.

## Design context
One-handed play, standing, in a rush: a round has to be decided in under five
seconds. Everything must fit under a thumb, with two full-width buttons at the
bottom and the name in the middle. Desktop is a first-class layout too, not a
stretched phone: wide two-column score screen, keyboard shortcuts, hover states.

## Product truth
- Every name is **real**: IKEA US catalogue (July 2025, 30,511 products, 2,511
  unique names) and GeoNames (African towns >= 15,000 inhabitants plus reliefs
  and regions).
- The selection is data-driven: IKEA names whose closest African neighbour has a
  high spelling similarity, and African towns close to an IKEA name. The traps
  (EKET / Eket in Nigeria, TUNNIS / Tunis, BISSA / Bissau) are the heart of the
  game.
- After each answer, the revealed card is true information, not a joke: that is
  what makes the joke land.
- Images: IKEA product photo, else a Wikipedia photo checked by geographic
  proximity (25 km), else a geolocated Commons photo, else a silent satellite
  tile with a pin. No crests, flags or captioned maps: no local script may
  appear on screen.
- Answer state: solid green "Right" / red "Wrong" pill at the top of the reveal,
  plus the coloured progress bar. It is impossible to misread what just happened.

## Modes
- Quick: ten rounds, the IKEA / Africa split is drawn at random between 3 and 7
  (weighted toward 4/6 and 5/5), with never more than two cards of the same side
  in a row. Two easy cards to open, then medium and traps shuffled.
- Endless: a single mistake only resets the streak, the run never stops; the
  draw gets trap-heavy as the streak grows, best streak in localStorage.
- Reveal: the winning side floods the screen, the card slides up.
- Score: score, best streak, round-by-round recap, replay.
- Duel: two players, two devices, same ten names, 100 points per right answer
  plus a speed bonus up to 200. WebRTC through PeerJS, no server.

## Out of scope (POC)
No accounts, no online leaderboard, no sharing. 100% static, hosted on GitHub
Pages.
