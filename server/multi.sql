create table public.gui_lab_multi (
 slot text primary key, state text not null default 'pending',payload jsonb,started timestamptz default now(),reserved int not null check (
 reserved=case when slot like 'v3-0-%' then 3 when slot like 'v3-1-%' then 1 when slot like 'v3-3-%' then 8 else 25 end
));
alter table public.gui_lab_multi enable row level security;
revoke all on public.gui_lab_multi from public,anon,authenticated;
create or replace function public.gui_lab_v3(proof text, job text, op text, result jsonb default null)
returns jsonb language plpgsql security definer set search_path=pg_catalog as $$
declare rec public.gui_lab_multi; used int; cost int;
begin
 if proof is null or encode(sha256(convert_to(proof,'UTF8')),'hex')<>'REPLACE_HASH' then raise exception 'denied'; end if;
 if op='batch' then
  if jsonb_typeof(result) is distinct from 'array' or jsonb_array_length(result) not between 1 and 64 then
   raise exception 'invalid batch';
  end if;
  return jsonb_build_object('items',(select coalesce(jsonb_object_agg(slot,payload-'shape'-'reason'),'{}'::jsonb)
   from public.gui_lab_multi where state='done' and slot in (select jsonb_array_elements_text(result))
   and slot ~ '^v3-[0-4]-[WC0-9-]{4,8}([+][WC0-9-]{4,8}){0,4}$'));
 end if;
 perform pg_advisory_xact_lock(786531205);
 select coalesce(sum(reserved),0) into used from (select reserved from public.gui_lab_meter union all select reserved from public.gui_lab_pages union all select reserved from public.gui_lab_multi) charges;
 if op='status' then return jsonb_build_object('remaining',2000-used,'states',(select coalesce(jsonb_object_agg(slot,state),'{}'::jsonb) from public.gui_lab_multi where slot like 'v3-%'),'costs',array[3,1,25,8,25]);end if;
 if job is null or job !~ '^v3-[0-4]-[WC0-9-]{4,8}([+][WC0-9-]{4,8}){0,4}$' then raise exception 'unknown';end if;
 select * into rec from public.gui_lab_multi where slot=job;
 if op='claim' and rec.slot is null then
  cost=(array[3,1,25,8,25])[substring(job,4,1)::int+1];
  if used+cost>2000 then return '{"state":"limit"}'::jsonb; end if;
  insert into public.gui_lab_multi(slot,reserved) values(job,cost);
  return jsonb_build_object('state','new','remaining',2000-used-cost);
 end if;
 if op in ('done','failed') then
  update public.gui_lab_multi set state=op,payload=result where slot=job and state='pending' returning * into rec;
 end if;
 return jsonb_build_object('state',rec.state,'data',rec.payload,'remaining',2000-used);
end $$;
revoke all on function public.gui_lab_v3(text,text,text,jsonb) from public;
grant execute on function public.gui_lab_v3(text,text,text,jsonb) to anon;
