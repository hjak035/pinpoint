// GET /api/countries?day=&range=day|all
// How the countries are doing against each other.
import { json, bad, noDb, isDayKey, supabase } from './_lib.js';

export async function onRequestGet({ request, env }) {
  const sb = supabase(env);
  if (!sb) return noDb();

  const u = new URL(request.url);
  const day = u.searchParams.get('day');
  const all = u.searchParams.get('range') === 'all';
  if (!all && !isDayKey(day)) return bad('bad day');

  let rows;
  try {
    rows = await sb.rpc('country_stats', { p_day: all ? null : day });
  } catch {
    return bad('could not read the country table', 502);
  }

  // One brilliant player should not put a country top, so a country needs a few
  // entries before it is ranked; the rest are counted but set aside.
  const MIN = all ? 5 : 3;
  const ranked = (rows || []).filter(r => r.players >= MIN).map((r, i) => ({ rank: i + 1, ...r }));
  const few = (rows || []).filter(r => r.players < MIN);
  return json({ range: all ? 'all' : day, minPlayers: MIN, countries: ranked, tooFew: few });
}
