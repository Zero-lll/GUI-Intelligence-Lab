"""Optional. Review the Liquid model license before downloading."""
from restore_v3 import get
from v3_batch import read
if __name__=='__main__':
 a=read('docs/pro/weights.json')
 for k,v in a['files'].items():get('https://huggingface.co/LiquidAI/LFM2.5-VL-450M-GGUF/resolve/'+a['rev']+'/'+k,'.weights/'+k,v)
 print('Verified LFM weights. llama-server from restore_v3.py --smol is also required.')
