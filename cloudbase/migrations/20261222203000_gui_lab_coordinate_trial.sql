-- Preserve the specific invalid-coordinate attempt and its reservation under a non-requestable key.
-- New claims still pass through the existing budget lock and are billed independently.
DO $retry$
DECLARE original text := 'v3-1-WC0-0047+WC0-0412+WC2-0073+WC2-0141+WC3-0031';
BEGIN
 PERFORM pg_advisory_xact_lock(786531205);
 UPDATE public.gui_lab_multi SET slot=original||':attempt4'
 WHERE slot=original AND state='done' AND reserved=1
 AND payload->>'format'='labeled-box-v1' AND NOT EXISTS (SELECT 1 FROM jsonb_each_text(payload->'status') WHERE value <> 'invalid_coordinate') AND payload->>'at'='2026-12-22T01:38:06.684Z'
 AND NOT EXISTS (SELECT 1 FROM public.gui_lab_multi WHERE slot=original||':attempt4');
END
$retry$;
