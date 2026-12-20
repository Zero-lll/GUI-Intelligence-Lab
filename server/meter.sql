create table public.gui_lab_meter (
 slot text primary key, state text not null default 'pending',
 payload jsonb, started timestamptz default now(), reserved int not null default 25 check(reserved=25)
);
alter table public.gui_lab_meter enable row level security;
revoke all on public.gui_lab_meter from anon,authenticated,public;
create function public.gui_lab_v1(proof text, job text, op text, result jsonb default null)
returns jsonb language plpgsql security definer set search_path=pg_catalog as $$
declare rec public.gui_lab_meter; used int;
begin
 if proof is null or encode(sha256(convert_to(proof,'UTF8')),'hex')<>'REPLACE_HASH' then raise exception 'denied'; end if;
 perform pg_advisory_xact_lock(786531205);
 select coalesce(sum(reserved),0) into used from public.gui_lab_meter;
 if op='status' then return jsonb_build_object('remaining',1000-used);end if;
 if job is null or job !~ '^v1-[0-4]-[0-6]$' then raise exception 'unknown';end if;
 select * into rec from public.gui_lab_meter where slot=job;
 if op='claim' and rec.slot is null then
  if used+25>1000 then return '{"state":"limit"}'::jsonb; end if;
  insert into public.gui_lab_meter(slot) values(job);
  return jsonb_build_object('state','new','remaining',975-used);
 end if;
 if op in ('done','failed') then
  update public.gui_lab_meter set state=op,payload=result where slot=job and state='pending' returning * into rec;
 end if;
 return jsonb_build_object('state',rec.state,'data',rec.payload,'remaining',1000-used);
end $$;
revoke all on function public.gui_lab_v1(text,text,text,jsonb) from public;
grant execute on function public.gui_lab_v1(text,text,text,jsonb) to anon;
