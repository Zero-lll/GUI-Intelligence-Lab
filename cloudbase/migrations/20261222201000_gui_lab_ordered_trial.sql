-- Preserve the specific failed attempt and its reservation under a non-requestable key.
-- New claims still pass through the existing budget lock and are billed independently.
DO $retry$
DECLARE original text := 'v3-1-WC0-0047+WC0-0412+WC2-0073+WC2-0141+WC3-0031';
BEGIN
 PERFORM pg_advisory_xact_lock(786531205);
 UPDATE public.gui_lab_multi SET slot=original||':attempt2'
 WHERE slot=original AND state='failed' AND reserved=1
 AND payload->>'code'='duplicate_id' AND payload->>'at'='2026-12-22T01:34:52.398Z'
 AND NOT EXISTS (SELECT 1 FROM public.gui_lab_multi WHERE slot=original||':attempt2');
END
$retry$;
