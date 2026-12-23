// Shared bits for the leaderboard endpoints.

export const json = (data, status = 200) => new Response(JSON.stringify(data), {
  status,
  headers: {
    'content-type': 'application/json; charset=utf-8',
    'cache-control': 'no-store',
    'access-control-allow-origin': '*'          // the GitHub Pages copy posts here too
  }
});
export const bad = (msg, status = 400) => json({ error: msg }, status);

// Names are shown to other people, so they are trimmed, length-capped and
// stripped of control characters and anything that could pass for markup.
export function cleanName(v, max = 24) {
  if (typeof v !== 'string') return '';
  return v.replace(/[\u0000-\u001f\u007f<>]/g, ' ').replace(/\s+/g, ' ').trim().slice(0, max);
}

export const isDayKey = d => typeof d === 'string' && /^\d{4}-\d{2}-\d{2}$/.test(d);

// A player's local date can be a day either side of the edge's UTC date, and
// that is the only slack allowed: you cannot post a score for last week.
export function dayIsCurrent(day) {
  const now = Date.now();
  const target = Date.parse(day + 'T00:00:00Z');
  return Number.isFinite(target) && Math.abs(now - target) < 48 * 3600 * 1000;
}

export const playerId = v => (typeof v === 'string' && /^[a-z0-9-]{8,64}$/i.test(v)) ? v : null;

export const groupCode = v =>
  (typeof v === 'string' && /^[A-Z0-9]{6}$/.test(v.toUpperCase())) ? v.toUpperCase() : null;

/* ---------- Supabase ----------
 * The service key lives only in the Cloudflare environment. The browser never
 * sees it and never talks to Supabase: every query goes through these
 * functions, and the tables have row level security on with no policies, so
 * the public key is good for nothing.
 */
export function supabase(env) {
  const base = (env.SUPABASE_URL || '').replace(/\/+$/, '');
  const key = env.SUPABASE_SERVICE_KEY || '';
  if (!base || !key) return null;
  const headers = {
    apikey: key,
    authorization: `Bearer ${key}`,
    'content-type': 'application/json'
  };

  const call = async (path, init) => {
    const res = await fetch(base + path, { ...init, headers: { ...headers, ...(init && init.headers) } });
    const text = await res.text();
    let data = null;
    if (text) { try { data = JSON.parse(text); } catch { data = text; } }
    if (!res.ok) {
      const err = new Error((data && data.message) || `supabase ${res.status}`);
      err.status = res.status;
      err.code = data && data.code;
      throw err;
    }
    return data;
  };

  return {
    rpc: (fn, args) => call(`/rest/v1/rpc/${fn}`, { method: 'POST', body: JSON.stringify(args || {}) }),
    select: q => call(`/rest/v1/${q}`),
    insert: (table, row, prefer) => call(`/rest/v1/${table}`, {
      method: 'POST',
      headers: { prefer: prefer || 'return=representation' },
      body: JSON.stringify(row)
    }),
    remove: q => call(`/rest/v1/${q}`, { method: 'DELETE' })
  };
}

export const noDb = () => bad('the leaderboard is not switched on yet', 503);

// The place list, fetched once per isolate from the site itself.
let placesCache = null;
export async function getPlaces(request) {
  if (!placesCache) {
    const res = await fetch(new URL('/places.json', request.url), { cf: { cacheTtl: 3600 } });
    if (!res.ok) throw new Error('places.json unavailable');
    placesCache = await res.json();
  }
  return placesCache;
}
