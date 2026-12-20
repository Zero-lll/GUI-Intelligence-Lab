create table public.gui_lab_assets (digest text primary key,bytes text not null);
alter table public.gui_lab_assets enable row level security;
revoke all on public.gui_lab_assets from public,anon,authenticated;
create function public.gui_lab_asset(proof text, ref text, encoded text default null)
returns jsonb language plpgsql security definer set search_path=pg_catalog as $$
begin
 if proof is null or encode(sha256(convert_to(proof,'UTF8')),'hex')<>'REPLACE_HASH' then raise exception 'denied';end if;
 if encoded is not null and length(encoded)<1000000 and encode(sha256(decode(encoded,'base64')),'hex')=ref then
 insert into public.gui_lab_assets values(ref,encoded) on conflict do nothing;
 return '{"ok":true}'::jsonb;end if;
 return (select jsonb_build_object('image',bytes) from public.gui_lab_assets where digest=ref);
end $$;
revoke all on function public.gui_lab_asset(text,text,text) from public;
grant execute on function public.gui_lab_asset(text,text,text) to anon;
