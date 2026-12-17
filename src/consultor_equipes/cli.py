import json,sys
from http.server import BaseHTTPRequestHandler,HTTPServer
from pathlib import Path
from .core import demo,diagnose,grafico_svg,parse_input
from .web import PAGE
PORT=12660
def report(r):
    lines=["ARA 1266 Team Consultant — demo (fictional people) (2026-12-17)",
      f"People: {r['summary']['people']} · Avg strain: {r['summary']['avgStrain']} · Bottlenecks: {', '.join(r['summary']['bottlenecks']) or 'none'}",""]
    for i in r["items"]: lines.append(f"  {i['name']:<8} strain {i['score']:>5}  {i['status']:<9} {i['detail']}")
    lines.append(""); lines.append("Suggestions:")
    for s in r["summary"]["suggestions"]: lines.append(f"  - {s}")
    return "\n".join(lines)
class H(BaseHTTPRequestHandler):
    def log_message(self,*x): pass
    def _send(self,code,body,ct="application/json"):
        b=body.encode(); self.send_response(code); self.send_header("Content-Type",ct); self.send_header("Content-Length",str(len(b))); self.end_headers(); self.wfile.write(b)
    def do_GET(self):
        if self.path=="/": self._send(200,PAGE,"text/html; charset=utf-8")
        elif self.path=="/api/health": self._send(200,json.dumps({"ok":True,"agente":"ara1266","porta":PORT},separators=(",",":")))
        elif self.path=="/api/demo": self._send(200,json.dumps(demo()))
        else: self._send(404,json.dumps({"error":"not found"}))
    def do_POST(self):
        if self.path!="/api/analyze": return self._send(404,json.dumps({"error":"not found"}))
        try:
            n=int(self.headers.get("Content-Length",0)); r=parse_input(self.rfile.read(n).decode())
            self._send(200,json.dumps(r))
        except Exception as e: self._send(400,json.dumps({"error":str(e)}))
def main(argv=None):
    argv=list(sys.argv[1:] if argv is None else argv)
    if not argv or argv[0]=="demo": print(report(demo())); return 0
    c=argv[0]
    if c=="--version": print("ara1266 1.0.0"); return 0
    if c=="grafico":
        svg=grafico_svg()
        if len(argv)>1: Path(argv[1]).write_text(svg)
        else: print(svg,end="")
        return 0
    if c=="diagnose":
        if len(argv)<2: print("usage: ara1266 diagnose <people.json> [--json]",file=sys.stderr); return 2
        try: r=parse_input(Path(argv[1]).read_text())
        except Exception as e: print(f"error: {e}",file=sys.stderr); return 1
        print(json.dumps(r,indent=2) if "--json" in argv else report(r)); return 0
    if c=="serve":
        print(f"ARA 1266 at http://127.0.0.1:{PORT}/"); HTTPServer(("127.0.0.1",PORT),H).serve_forever(); return 0
    print(f"unknown command: {c}",file=sys.stderr); return 2
