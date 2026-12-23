-- Pinpoint leaderboards — run this once in the Supabase SQL editor.
--
-- Only what a board needs: a name, the country Cloudflare already knows from
-- the request, and the score the server worked out. No addresses, no IPs.

create table if not exists entries (
  id         bigserial primary key,
  day        date        not null,
  player_id  text        not null,         -- random id the browser keeps, not an account
  first_name text        not null,
  last_name  text        not null,
  country    text,                         -- ISO-3166 alpha-2
  score      int         not null,
  avg_km     real,
  created_at timestamptz not null default now(),
  unique (day, player_id)                  -- one entry a day a player
);
create index if not exists idx_entries_day     on entries (day, score desc, avg_km asc);
create index if not exists idx_entries_country on entries (day, country, score desc);
create index if not exists idx_entries_player  on entries (player_id);

create table if not exists groups (
  code       text primary key,             -- short join code, e.g. KX7P2M
  name       text        not null,
  created_at timestamptz not null default now()
);
create table if not exists group_members (
  code      text        not null references groups (code) on delete cascade,
  player_id text        not null,
  joined_at timestamptz not null default now(),
  primary key (code, player_id)
);
create index if not exists idx_members_player on group_members (player_id);

-- Row level security on with no policies at all: the anon key can read nothing.
-- Every query comes from the Cloudflare function with the service role, which
-- bypasses RLS, so the browser never talks to the database directly.
alter table entries       enable row level security;
alter table groups        enable row level security;
alter table group_members enable row level security;

-- Put a day on the board. Replaying can only improve a score, never lower it.
create or replace function submit_entry(
  p_day date, p_player text, p_first text, p_last text,
  p_country text, p_score int, p_avg_km real
) returns json language plpgsql as $$
declare v_score int; v_rank bigint; v_players bigint;
begin
  insert into entries (day, player_id, first_name, last_name, country, score, avg_km)
  values (p_day, p_player, p_first, p_last, p_country, p_score, p_avg_km)
  on conflict (day, player_id) do update set
    first_name = excluded.first_name,
    last_name  = excluded.last_name,
    country    = excluded.country,
    avg_km     = case when excluded.score > entries.score then excluded.avg_km else entries.avg_km end,
    score      = greatest(entries.score, excluded.score);

  select score into v_score from entries where day = p_day and player_id = p_player;
  select count(*) + 1 into v_rank from entries where day = p_day and score > v_score;
  select count(*) into v_players from entries where day = p_day;
  return json_build_object('score', v_score, 'rank', v_rank, 'players', v_players);
end $$;

-- The day's standings: everyone, one country, or one group.
create or replace function board(
  p_day date, p_scope text default 'world',
  p_country text default null, p_code text default null, p_player text default null
) returns json language plpgsql as $$
declare v_rows json; v_you json := null; v_score int; v_players bigint;
begin
  select coalesce(json_agg(r order by r.score desc, r.avg_km asc nulls last), '[]'::json)
    into v_rows
  from (
    select e.first_name as first, e.last_name as last, e.country,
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

-- How the countries compare, for one day or over all time.
create or replace function country_stats(p_day date default null)
returns json language plpgsql as $$
declare v json;
begin
  select coalesce(json_agg(c order by c."avgScore" desc, c.players desc), '[]'::json) into v
  from (
    select country,
           count(*)::int           as players,
           round(avg(score))::int  as "avgScore",
           max(score)::int         as best,
           round(avg(avg_km))::int as "avgKm"
    from entries
    where country is not null and (p_day is null or day = p_day)
    group by country
  ) c;
  return v;
end $$;

-- The groups a browser belongs to, with how many have joined each.
create or replace function my_groups(p_player text)
returns json language plpgsql as $$
declare v json;
begin
  select coalesce(json_agg(g order by g.joined_at), '[]'::json) into v
  from (
    select gr.code, gr.name, m.joined_at,
           (select count(*)::int from group_members x where x.code = gr.code) as members
    from group_members m join groups gr on gr.code = m.code
    where m.player_id = p_player
  ) g;
  return v;
end $$;
