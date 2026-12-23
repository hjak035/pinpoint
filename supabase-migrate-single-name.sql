-- Pinpoint: one name instead of a first name and a surname.
-- Run once against the live database. Existing entries keep their name,
-- joined back into the single field.

alter table entries add column if not exists name text;

update entries
   set name = btrim(coalesce(first_name, '') || ' ' || coalesce(last_name, ''))
 where name is null or name = '';

alter table entries alter column name set not null;
alter table entries drop column if exists first_name;
alter table entries drop column if exists last_name;

-- The old functions take p_first and p_last, so a new definition would sit
-- alongside them as an overload rather than replace them. Drop every version
-- of the two by name first.
do $mig$
declare r record;
begin
  for r in select oid::regprocedure as sig
             from pg_proc
            where pronamespace = 'public'::regnamespace
              and proname in ('submit_entry', 'board')
  loop
    execute 'drop function ' || r.sig;
  end loop;
end $mig$;

create or replace function submit_entry(
  p_day date, p_player text, p_name text,
  p_country text, p_score int, p_avg_km real
) returns json language plpgsql as $$
declare v_score int; v_rank bigint; v_players bigint;
begin
  insert into entries (day, player_id, name, country, score, avg_km)
  values (p_day, p_player, p_name, p_country, p_score, p_avg_km)
  on conflict (day, player_id) do update set
    name       = excluded.name,
    country    = excluded.country,
    avg_km     = case when excluded.score > entries.score then excluded.avg_km else entries.avg_km end,
    score      = greatest(entries.score, excluded.score);

  select score into v_score from entries where day = p_day and player_id = p_player;
  select count(*) + 1 into v_rank from entries where day = p_day and score > v_score;
  select count(*) into v_players from entries where day = p_day;
  return json_build_object('score', v_score, 'rank', v_rank, 'players', v_players);
end $$;

create or replace function board(
  p_day date, p_scope text default 'world',
  p_country text default null, p_code text default null, p_player text default null
) returns json language plpgsql as $$
declare v_rows json; v_you json := null; v_score int; v_players bigint;
begin
  select coalesce(json_agg(r order by r.score desc, r.avg_km asc nulls last), '[]'::json)
    into v_rows
  from (
    select e.name, e.country,
           e.score, e.avg_km, (p_player is not null and e.player_id = p_player) as you
    from entries e
    where e.day = p_day
      and (p_scope <> 'country' or e.country = p_country)
      and (p_scope <> 'group'
           or exists (select 1 from group_members m
                      where m.code = p_code and m.player_id = e.player_id))
    order by e.score desc, e.avg_km asc nulls last
    limit 100
  ) r;

  if p_player is not null then
    select score into v_score from entries where day = p_day and player_id = p_player;
    if v_score is not null then
      v_you := json_build_object(
        'score', v_score,
        'rank', (select count(*) + 1 from entries where day = p_day and score > v_score));
    end if;
  end if;

  select count(*) into v_players from entries where day = p_day;
  return json_build_object('rows', v_rows, 'you', v_you, 'players', v_players);
end $$;
