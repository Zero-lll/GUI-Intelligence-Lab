"""Serve only the standalone snapshot at root and a Pages-style prefix."""
from http.server import ThreadingHTTPServer,BaseHTTPRequestHandler
from pathlib import Path
import os
class Preview(BaseHTTPRequestHandler):
 def do_GET(self):
  if self.path.split('?')[0] not in ('/','/index.html','/GUI-Intelligence-Lab/','/GUI-Intelligence-Lab/index.html'):return self.send_error(404)
  data=Path('dist/pages/index.html').read_bytes()
  self.send_response(200);self.send_header('Content-Type','text/html; charset=utf-8');self.send_header('Content-Length',str(len(data)));self.send_header('Cache-Control','no-store');self.end_headers();self.wfile.write(data)
if __name__=='__main__':
 for port in range(8770,8800):
  try:s=ThreadingHTTPServer(('127.0.0.1',port),Preview);break
  except OSError:continue
 else:raise OSError('No port available')
 print('http://127.0.0.1:%s/GUI-Intelligence-Lab/'%port,flush=True)
 s.serve_forever()
