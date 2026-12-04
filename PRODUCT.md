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
  unique names) and GeoNames (African towns from 5,000 inhabitants, plus the
  reliefs and regions of the original pool). The deck holds 1,122 cards: 349
  catalogue products and 773 African places in 54 countries and territories.
- The selection is data-driven: IKEA names whose closest African neighbour has a
  high spelling similarity, and African towns close to an IKEA name. The traps
  (EKET / Eket in Nigeria, TUNNIS / Tunis, BISSA / Bissau) are the heart of the
  game. The most recognisable catalogue names (KALLAX, BILLY, MALM...) are kept
  out of the deck.
- The 413 added towns come from GeoNames `cities5000`: 5,000+ inhabitants, no
  state capital, no city district, and a name that still scores high against the
  catalogue. They are there to slow the deck down, not to dilute the accent.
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
- Random: ten cards straight from the deck, no shaping, no balancing.
- Traps: ten cards from the top difficulty tier only.
- Time attack: sixty seconds, no reveal panel, the name flashes and the next
  card comes at once; one best score.
- Endless: a single mistake only resets the streak, the run never stops; the
  draw gets trap-heavy as the streak grows, best streak in localStorage.
- Ultra: ten cards, no IKEA. Each name is either a real but obscure African
  town (hardest tier of the deck) or a toponym invented from African
  morphology, with a made-up card on reveal. Five of each, never three in a
  row. The invented pool is generated offline and checked against every
  GeoNames feature worldwide, including alternate names, so none of them
  exists anywhere; best score in localStorage.
- Daily challenge: one seeded ten-card run per day, identical for everyone,
  derived from the local date; one attempt, a day streak and a 14-day calendar,
  plus a Wordle-style share grid.
- Atlas: two-tab classified dossier. The catalogue tab groups every IKEA card by
  product family; the Africa tab groups every town by country, with a progress
  bar per group. Met names are revealed with their card, the rest stays behind
  black redaction bars; a tab with no discovery is stamped CLASSIFIED. All local.
- Reveal: the winning side floods the screen, the card slides up.
- Score: score, best streak, round-by-round recap, replay, share.
- Duel: two players, two devices, same ten names, 100 points per right answer
  plus a speed bonus up to 200. WebRTC through PeerJS, no server.

## Out of scope (POC)
No accounts and no online leaderboard. 100% static, hosted on GitHub Pages; the
only optional network dependency is PeerJS's public broker for duels. The whole
game works offline once loaded (service worker).
