"""Serve only the public mock desktop, without remote input."""
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path
import subprocess
import threading
import time

HTML = """<!doctype html><html lang="pt-BR"><meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>Piloto Wine • Dotas</title>
<style>
body{margin:0;background:#101722;color:#f3f5f9;font:16px system-ui;padding:24px}
main{max-width:1050px;margin:auto}h1{font-size:24px;margin:0 0 8px}
p{color:#c0ccdc}img{width:100%;height:auto;background:#18212e;border:1px solid #465467;border-radius:8px}
</style><main><h1>Piloto Wine</h1>
<p>Vista da tela virtual, sem teclado ou mouse. O aplicativo ChatGPT ainda não foi instalado.</p>
<img id="frame" src="/tela.png" alt="Tela virtual do piloto Wine"></main>
<script>
const frame=document.getElementById('frame');
function refresh(){
 const next=new Image();
 next.onload=()=>{frame.src=next.src;setTimeout(refresh,2500)};
 next.onerror=()=>setTimeout(refresh,4000);
 next.src='/tela.png?t='+Date.now();
}
setTimeout(refresh,2500);
</script></html>""".encode()
VERIFIED_FRAME = Path("/run/verified-frame/frame.png")
FRAME = Path("/tmp/piloto.png")
NEXT = Path("/tmp/piloto-proximo.png")

def capture_loop():
    while True:
        r = subprocess.run(["scrot", "--overwrite", str(NEXT)],
                           capture_output=True, timeout=8)
        if r.returncode == 0 and NEXT.is_file():
            NEXT.replace(FRAME)
        time.sleep(2)

class Preview(BaseHTTPRequestHandler):
    def do_GET(self):
        path = self.path.partition("?")[0]
        if path in ("/", "/vnc.html"):
            payload, content = HTML, "text/html; charset=utf-8"
            if VERIFIED_FRAME.is_file():
                payload = HTML.decode().replace("O aplicativo ChatGPT ainda não foi instalado.", "Captura da janela real do ChatGPT Desktop no Wine, sem conta conectada. Os botões da imagem não são clicáveis.").encode()
        elif path == "/tela.png" and (VERIFIED_FRAME.is_file() or FRAME.is_file()):
            source = VERIFIED_FRAME if VERIFIED_FRAME.is_file() else FRAME
            payload, content = source.read_bytes(), "image/png"
        else:
            self.send_error(404)
            return
        self.send_response(200)
        self.send_header("Content-Type", content)
        self.send_header("Content-Length", str(len(payload)))
        self.send_header("Cache-Control", "no-store")
        self.send_header("X-Content-Type-Options", "nosniff")
        self.end_headers()
        self.wfile.write(payload)

threading.Thread(target=capture_loop, daemon=True).start()
ThreadingHTTPServer(("0.0.0.0", 6080), Preview).serve_forever()
