DO $budget$
DECLARE definition text;
BEGIN
  PERFORM pg_advisory_xact_lock(786531205);
  SELECT pg_get_functiondef('public.gui_lab_v3(text,text,text,jsonb)'::regprocedure) INTO definition;
  IF regexp_count(definition,'1000-used') <> 3 OR position('used+cost>1000' in definition)=0 THEN
    RAISE EXCEPTION 'Unexpected budget version';
  END IF;
  EXECUTE replace(replace(definition,'1000-used','2000-used'),'used+cost>1000','used+cost>2000');
END
$budget$;
