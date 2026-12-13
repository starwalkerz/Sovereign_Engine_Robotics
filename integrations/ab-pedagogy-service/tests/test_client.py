import json, threading
from http.server import BaseHTTPRequestHandler,HTTPServer
from sovereign_ab_pedagogy.client import PedagogyClient
from sovereign_ab_pedagogy.config import ServiceConfig
class H(BaseHTTPRequestHandler):
 def do_POST(self):
  n=int(self.headers["Content-Length"]); body=json.loads(self.rfile.read(n)); raw=json.dumps({"ok":True,"result":{"echo":body}}).encode();self.send_response(200);self.send_header("Content-Length",str(len(raw)));self.end_headers();self.wfile.write(raw)
 def log_message(self,*a): pass
def test_local_http_roundtrip():
 server=HTTPServer(("127.0.0.1",0),H);thread=threading.Thread(target=server.serve_forever,daemon=True);thread.start()
 try:
  c=PedagogyClient(ServiceConfig(f"http://127.0.0.1:{server.server_port}")); assert c.axis1_step({"x":1})["echo"]=={"x":1}
 finally: server.shutdown();thread.join()


def test_adapter_has_no_sovereign_or_sibling_imports():
 import ast
 from pathlib import Path
 forbidden={"sovereign","sovereign_robotics","sovereign_reasoning","sovereign_prime_rl","sovereign_eros_psyche"}
 root=Path(__file__).parents[1]/"src"
 for path in root.rglob("*.py"):
  tree=ast.parse(path.read_text(encoding="utf-8"))
  for node in ast.walk(tree):
   if isinstance(node,ast.Import):
    assert all(alias.name.split(".")[0] not in forbidden for alias in node.names)
   elif isinstance(node,ast.ImportFrom) and node.module:
    assert node.module.split(".")[0] not in forbidden
