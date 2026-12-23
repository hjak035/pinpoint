// POST /api/submit — put a day's round on the leaderboard.
//
// The browser sends its five pins, not a score. The server works the score out
// with the same game-core.js the page plays by, so what lands on the board is
// what was actually pinned.
import { scoreDay } from '../../game-core.js';
import { json, bad, noDb, cleanName, isDayKey, dayIsCurrent, playerId, supabase, getPlaces } from './_lib.js';

export async function onRequestPost({ request, env }) {
  const sb = supabase(env);
  if (!sb) return noDb();

  let body;
  try { body = await request.json(); } catch { return bad('expected JSON'); }

  const day = body.day;
  const pid = playerId(body.playerId);
  const first = cleanName(body.firstName);
  const last = cleanName(body.lastName);

  if (!isDayKey(day)) return bad('bad day');
  if (!dayIsCurrent(day)) return bad("that day's board is closed");
  if (!pid) return bad('bad player id');
  if (!first) return bad('a first name is needed');
  if (!last) return bad('a surname is needed');
  if (!Array.isArray(body.guesses) || body.guesses.length !== 5) return bad('five guesses expected');

  const guesses = body.guesses.map(g => ({
    lat: Number(g && g.lat), lon: Number(g && g.lon), clue: !!(g && g.clue)
  }));

  let result;
  try {
    result = scoreDay(await getPlaces(request), day, guesses);
  } catch {
    return bad('could not score that day', 500);
  }

  const country = (request.cf && request.cf.country) || null;

  let out;
  try {
    out = await sb.rpc('submit_entry', {
      p_day: day, p_player: pid, p_first: first, p_last: last,
      p_country: country, p_score: result.total, p_avg_km: result.avgKm
    });
  } catch (e) {
    return bad('could not save that score', 502);
  }

  return json({
    ok: true,
    day,
    country,
    score: out.score,
    verified: result.total,
    rank: out.rank,
    players: out.players,
    rounds: result.rounds
  });
}
