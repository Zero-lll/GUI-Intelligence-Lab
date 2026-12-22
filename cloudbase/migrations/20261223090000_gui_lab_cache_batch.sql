-- Insert after proof verification, preserving credentials, quota and write logic.
DO $migration$
DECLARE def text; marker text := ' perform pg_advisory_xact_lock(786531205);';
BEGIN
 SELECT pg_get_functiondef('public.gui_lab_v3(text,text,text,jsonb)'::regprocedure) INTO def;
 IF position('op=''batch''' in def)>0 THEN RETURN; END IF;
 IF position('raise exception ''denied''' in def)=0 OR position(marker in def)<=position('raise exception ''denied''' in def) THEN
  RAISE EXCEPTION 'unexpected meter definition';
 END IF;
 EXECUTE replace(def,marker,$read$ if op='batch' then
  if jsonb_typeof(result) is distinct from 'array' or jsonb_array_length(result) not between 1 and 64 then
   raise exception 'invalid batch';
  end if;
  return jsonb_build_object('items',(select coalesce(jsonb_object_agg(slot,payload-'shape'-'reason'),'{}'::jsonb)
   from public.gui_lab_multi where state='done' and slot in (select jsonb_array_elements_text(result))
   and slot ~ '^v3-[0-4]-[WC0-9-]{4,8}([+][WC0-9-]{4,8}){0,4}$'));
 end if;
$read$||marker);
END
$migration$;
