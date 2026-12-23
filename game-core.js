/* Pinpoint game core — the rules, with no browser in them.
 *
 * Loaded by index.html and imported by the leaderboard API, so that a score on
 * the board is one the server worked out from the pins themselves. Nothing here
 * touches the DOM; keep it that way.
 */
export const ROUNDS = 5;
export const PER_ROUND = 1000;
export const CLUE_COST = 150;
export const PERFECT_KM = 25;          // inside this, full marks
export const FALLOFF = 1200;           // score = 1000 * e^(-km/FALLOFF)
export const EPOCH = '2024-01-01';     // puzzle #1

/* ---------- geo ---------- */
export function haversine(a, b, c, d) {                   // km between (lat,lon) pairs
  const R = 6371, r = Math.PI / 180;
  const p1 = a * r, p2 = c * r, dp = (c - a) * r, dl = (d - b) * r;
  const h = Math.sin(dp / 2) ** 2 + Math.cos(p1) * Math.cos(p2) * Math.sin(dl / 2) ** 2;
  return 2 * R * Math.asin(Math.min(1, Math.sqrt(h)));
}
// How far a pin is from the place itself. A place carries `r`, a radius in km,
// and large ones also carry `g`: outlines as flat [lat,lon,...] rings. Anywhere
// on Lake Baikal, or inside a city, is zero — the centre is not the answer, the
// place is.
export function distanceTo(lat, lon, p) {
  const d = p.g ? ringDistance(lat, lon, p.g) : haversine(lat, lon, p.la, p.lo);
  return Math.max(0, d - (p.r || 0));
}
export function ringDistance(lat, lon, rings) {
  let best = Infinity;
  for (const f of rings) {
    const n = f.length / 2;
    if (n > 3 && pointInRing(lat, lon, f)) return 0;
    for (let i = 0; i < n - 1; i++)
      best = Math.min(best, segKm(lat, lon, f[2*i], f[2*i+1], f[2*i+2], f[2*i+3]));
  }
  return best === Infinity ? 0 : best;
}
export function pointInRing(y, x, f) {                    // even-odd crossing test
  const n = f.length / 2;
  let ins = false;
  for (let i = 0, j = n - 1; i < n; j = i++) {
    const yi = f[2*i], xi = f[2*i+1], yj = f[2*j], xj = f[2*j+1];
    if ((yi > y) !== (yj > y) && x < (xj - xi) * (y - yi) / ((yj - yi) || 1e-12) + xi) ins = !ins;
  }
  return ins;
}
export function segKm(py, px, ay, ax, by, bx) {           // point to segment, flattened locally
  const k = Math.cos((ay + by) / 2 * Math.PI / 180);
  const Ax = ax * k, Px = px * k, dx = bx * k - Ax, dy = by - ay;
  const t = (dx || dy) ? Math.max(0, Math.min(1, ((Px - Ax) * dx + (py - ay) * dy) / (dx * dx + dy * dy))) : 0;
  return Math.hypot(Px - (Ax + t * dx), py - (ay + t * dy)) * 111.32;
}

/* ---------- daily selection (same five places for everyone, every day) ---------- */
export function mulberry32(a) {
  return function () {
    a |= 0; a = a + 0x6D2B79F5 | 0;
    let t = Math.imul(a ^ a >>> 15, 1 | a);
    t = t + Math.imul(t ^ t >>> 7, 61 | t) ^ t;
    return ((t ^ t >>> 14) >>> 0) / 4294967296;
  };
}
export function shuffled(list, seed) {
  const a = list.slice(), rnd = mulberry32(seed);
  for (let i = a.length - 1; i > 0; i--) {
    const j = Math.floor(rnd() * (i + 1));
    [a[i], a[j]] = [a[j], a[i]];
  }
  return a;
}
export function localDateKey(d = new Date()) {
  const p = n => String(n).padStart(2, '0');
  return `${d.getFullYear()}-${p(d.getMonth() + 1)}-${p(d.getDate())}`;
}
export const dayNumber = key => Math.round((Date.parse(key + 'T00:00:00Z') - Date.parse(EPOCH + 'T00:00:00Z')) / 86400000);

// Each tier gets one fixed shuffled order, walked a little further every day, so a
// place cannot come back until its whole tier has been used once — and the gap
// between two outings of the same place is always the same.
export const TIER_PLAN = [[1, 1], [2, 2], [3, 2]];          // [tier, places per day] -> 5 a day, easy first
const orderCache = {};
export function tierOrder(pool, tier) {
  if (!orderCache[tier]) {
    const bucket = pool.filter(p => p.t === tier).slice().sort((a, b) => a.n < b.n ? -1 : 1);
    orderCache[tier] = shuffled(bucket, 1000 + tier * 7919);
  }
  return orderCache[tier];
}
export function dailyPicks(pool, dayKey) {
  const day = dayNumber(dayKey);
  const chosen = [];
  TIER_PLAN.forEach(([tier, count]) => {
    const order = tierOrder(pool, tier);
    const L = order.length;
    const at = i => order[((i % L) + L) % L];
    for (let slot = 0; slot < count; slot++) {
      const base = day * count + slot;
      let cand = at(base);
      // never two places in one day that sit on top of each other; a stand-in is
      // taken from far down the order so it cannot steal tomorrow's slot
      for (let a = 1; a <= 4 && chosen.some(c => c.n === cand.n || haversine(c.la, c.lo, cand.la, cand.lo) < 200); a++) {
        cand = at(base + a * (Math.floor(L / 3) + 1));
      }
      chosen.push(cand);
    }
  });
  return chosen;
}

/* ---------- scoring ---------- */
export const scoreFor = km => km <= PERFECT_KM ? PER_ROUND : Math.round(PER_ROUND * Math.exp(-km / FALLOFF));

// One player's day, scored from their pins alone.
export function scoreDay(places, dayKey, guesses) {
  const picks = dailyPicks(places, dayKey);
  const rounds = picks.map((p, i) => {
    const g = guesses[i];
    if (!g || !Number.isFinite(g.lat) || !Number.isFinite(g.lon)) {
      return { name: p.n, km: null, score: 0 };
    }
    const km = distanceTo(Math.max(-90, Math.min(90, g.lat)), g.lon, p);
    let score = scoreFor(km);
    if (g.clue && p.t !== 3) score = Math.max(0, score - CLUE_COST);
    return { name: p.n, km, score };
  });
  const scored = rounds.filter(r => r.km !== null);
  return {
    rounds,
    total: rounds.reduce((s, r) => s + r.score, 0),
    avgKm: scored.length ? scored.reduce((s, r) => s + r.km, 0) / scored.length : null
  };
}
