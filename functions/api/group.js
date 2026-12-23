// /api/group — make a group for family or friends, or join one by code.
// A group is just a code you pass around; there is nothing to administer and
// no invitation to accept.
import { json, bad, noDb, cleanName, playerId, groupCode, supabase } from './_lib.js';

// No vowels and no 0/O/1/I, so a code cannot spell anything or be misread aloud.
const ALPHABET = '23456789BCDFGHJKLMNPQRSTVWXYZ';
const newCode = () => Array.from(crypto.getRandomValues(new Uint8Array(6)))
  .map(b => ALPHABET[b % ALPHABET.length]).join('');

export async function onRequestPost({ request, env }) {
  const sb = supabase(env);
  if (!sb) return noDb();

  let body;
  try { body = await request.json(); } catch { return bad('expected JSON'); }
  const pid = playerId(body.playerId);
  if (!pid) return bad('bad player id');

  if (body.action === 'create') {
    const name = cleanName(body.name, 32);
    if (!name) return bad('a group name is needed');

    // Collisions are vanishingly rare, but a taken code comes back as a
    // conflict rather than a surprise, so try a few.
    let code = null;
    for (let i = 0; i < 5 && !code; i++) {
      const c = newCode();
      try {
        await sb.insert('groups', { code: c, name });
        code = c;
      } catch (e) {
        if (e.code !== '23505') return bad('could not make the group', 502);
      }
    }
    if (!code) return bad('could not make a code, try again', 503);

    try {
      await sb.insert('group_members', { code, player_id: pid },
        'resolution=ignore-duplicates,return=minimal');
    } catch {
      return bad('made the group but could not join it', 502);
    }
    return json({ ok: true, code, name, members: 1 });
  }

  if (body.action === 'join') {
    const code = groupCode(body.code);
    if (!code) return bad('that is not a code');

    let found;
    try {
      found = await sb.select(`groups?code=eq.${encodeURIComponent(code)}&select=code,name&limit=1`);
    } catch {
      return bad('could not look that code up', 502);
    }
    if (!found || !found.length) return bad('no group with that code', 404);

    try {
      await sb.insert('group_members', { code, player_id: pid },
        'resolution=ignore-duplicates,return=minimal');
    } catch {
      return bad('could not join that group', 502);
    }

    let groups = [];
    try { groups = await sb.rpc('my_groups', { p_player: pid }); } catch { /* not fatal */ }
    const mine = (groups || []).find(g => g.code === code);
    return json({ ok: true, code, name: found[0].name, members: mine ? mine.members : 1 });
  }

  if (body.action === 'leave') {
    const code = groupCode(body.code);
    if (!code) return bad('that is not a code');
    try {
      await sb.remove(`group_members?code=eq.${encodeURIComponent(code)}&player_id=eq.${encodeURIComponent(pid)}`);
    } catch {
      return bad('could not leave that group', 502);
    }
    return json({ ok: true, left: code });
  }

  return bad('unknown action');
}

// GET /api/group?playerId=  — the groups this browser belongs to.
// GET /api/group?code=XXXXXX — what one code is, so an invitation can say the
//                              group's name before anybody joins anything.
export async function onRequestGet({ request, env }) {
  const sb = supabase(env);
  if (!sb) return noDb();
  const u = new URL(request.url);

  const code = groupCode(u.searchParams.get('code'));
  if (code) {
    let found;
    try {
      found = await sb.select(`groups?code=eq.${encodeURIComponent(code)}&select=code,name&limit=1`);
    } catch {
      return bad('could not look that code up', 502);
    }
    if (!found || !found.length) return bad('no group with that code', 404);
    let members = 0;
    try {
      const rows = await sb.select(
        `group_members?code=eq.${encodeURIComponent(code)}&select=player_id`);
      members = (rows || []).length;
    } catch { /* the count is a nicety */ }
    return json({ code: found[0].code, name: found[0].name, members });
  }

  const pid = playerId(u.searchParams.get('playerId'));
  if (!pid) return json({ groups: [] });
  try {
    return json({ groups: await sb.rpc('my_groups', { p_player: pid }) || [] });
  } catch {
    return bad('could not read your groups', 502);
  }
}
