"""Reproduce V3 on Windows. See docs/v3/reproduce.md. Run in a new copy."""
import sys,subprocess
from pathlib import Path
from v3_batch import read,save,payload,Worker,batch
from v3_trials import trials
import contextlib
def launch(*args):subprocess.run([sys.executable,*args],check=True)
def main():
 if '--recompute' not in sys.argv:
  print('In a separate copy, pass --recompute to run the full CPU benchmark. No external API.')
  return
 if not Path('.web/index.json').exists():launch('fetch_web.py')
 for q in read('output/v3/controls.json'):
  if not Path('.v3/controls',q['source']).exists():
   launch('v3_controls.py');break
 # Reuse existing records only when the request fingerprint agrees.
 launch('local_vlm.py')
 batch('RapidOCR',12,'标准',960,'dev')
 batch('RapidOCR',100)
 batch('RapidOCR',6,'标准',1440,'dev')
 with contextlib.closing(Worker('RapidOCR')) as w:
  for q in read('output/v3/controls.json'):w.run(payload(q,'标准',960))
 batch('SmolVLM',12)
 launch('v3_controls.py','test')
 batch('GoClick',3,'标准',960,'dev')
 trials()
 launch('v3_analyze.py')
 launch('v3_publish.py')
 launch('v3_checks.py')
if __name__=='__main__':main()
