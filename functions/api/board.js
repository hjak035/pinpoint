// GET /api/board?day=&scope=world|country|group&code=&playerId=
// The day's standings, optionally narrowed to one country or one group.
import { json, bad, noDb, isDayKey, playerId, groupCode, supabase } from './_lib.js';

export async function onRequestGet({ request, env }) {
  const sb = supabase(env);
  if (!sb) return noDb();

  const u = new URL(request.url);
  const day = u.searchParams.get('day');
  const scope = ['world', 'country', 'group'].includes(u.searchParams.get('scope'))
    ? u.searchParams.get('scope') : 'world';
  const pid = playerId(u.searchParams.get('playerId'));
  if (!isDayKey(day)) return bad('bad day');

  let country = null, code = null;
  if (scope === 'country') {
    country = (u.searchParams.get('country') || (request.cf && request.cf.country) || '').toUpperCase();
    if (!/^[A-Z]{2}$/.test(country)) return bad('bad country');
  }
  if (scope === 'group') {
    code = groupCode(u.searchParams.get('code'));
    if (!code) return bad('bad group code');
  }

  let out;
  try {
    out = await sb.rpc('board', {
      p_day: day, p_scope: scope, p_country: country, p_code: code, p_player: pid
    });
  } catch {
    return bad('could not read the board', 502);
  }

  const rows = (out.rows || []).map((r, i) => ({
    rank: i + 1,
    first: r.first, last: r.last, country: r.country,
    score: r.score, avgKm: r.avg_km, you: !!r.you
  }));
  return json({ day, scope, country, code, rows, you: out.you, players: out.players });
}
