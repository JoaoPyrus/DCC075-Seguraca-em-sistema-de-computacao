#!/usr/bin/env python3
"""
monitor_dos.py — Painel de monitoramento AO VIVO para demonstração de DoS (Slowloris)
Disciplina: Segurança em Redes — Módulo 2, Aula 1

Rode ESTE script na MÁQUINA-VÍTIMA (a mesma que serve o Apache na porta 80).
O painel sobe numa porta SEPARADA (8080 por padrão) para continuar respondendo
mesmo quando a porta atacada (80) estiver saturada — e é justamente isso que
torna o ataque visível: o painel mostra as conexões subindo até o limite e o
servidor-vítima virando "FORA DO AR".

Uso:
    sudo python3 monitor_dos.py
    sudo python3 monitor_dos.py --victim-port 80 --panel-port 8080 --limit 150

Sem dependências externas: usa apenas a biblioteca padrão do Python 3.
Projete a tela http://localhost:8080 e deixe a turma ver o estrago em tempo real.
"""

import argparse
import http.server
import json
import socket
import socketserver
import threading
import time

# --------------------------- Configuração (linha de comando) ---------------------------
parser = argparse.ArgumentParser(description="Painel ao vivo para demonstração de DoS")
parser.add_argument("--victim-host", default="127.0.0.1",
                    help="Host do servidor-vítima que o teste de disponibilidade vai sondar (padrão 127.0.0.1)")
parser.add_argument("--victim-port", type=int, default=80,
                    help="Porta atacada a monitorar (padrão 80)")
parser.add_argument("--panel-port", type=int, default=8080,
                    help="Porta do painel — deve ser DIFERENTE da porta atacada (padrão 8080)")
parser.add_argument("--panel-host", default="127.0.0.1",
                    help="Interface de rede do painel (padrão 127.0.0.1, somente acesso local)")
parser.add_argument("--limit", type=int, default=150,
                    help="Limite de conexões do servidor (ex.: MaxRequestWorkers do Apache; padrão 150)")
parser.add_argument("--probe-timeout", type=float, default=4.0,
                    help="Timeout (s) do teste de disponibilidade (padrão 4.0)")
args = parser.parse_args()

# Mapa de estados TCP como aparecem em /proc/net/tcp (coluna 'st', em hexadecimal)
TCP_STATES = {
    "01": "ESTABLISHED", "02": "SYN_SENT", "03": "SYN_RECV", "04": "FIN_WAIT1",
    "05": "FIN_WAIT2", "06": "TIME_WAIT", "07": "CLOSE", "08": "CLOSE_WAIT",
    "09": "LAST_ACK", "0A": "LISTEN", "0B": "CLOSING",
}

# Estado global compartilhado entre as threads (protegido por LOCK)
STATE = {
    "ts": 0.0,
    "active": 0,          # conexões ESTABLISHED na porta atacada (o que o Slowloris segura)
    "total": 0,           # conexões não-LISTEN na porta atacada
    "by_state": {},       # contagem por estado TCP
    "limit": args.limit,
    "up": True,           # o servidor-vítima ainda responde?
    "latency_ms": None,   # latência do teste, ou None se o serviço caiu
    "start": time.time(),
}
LOCK = threading.Lock()


def count_connections(port):
    """Lê /proc/net/tcp e /proc/net/tcp6 e conta conexões cuja porta LOCAL == port.
    Retorna (established, total_nao_listen, dict_por_estado)."""
    hexport = f"{port:04X}"
    by_state = {}
    total_non_listen = 0
    established = 0
    for path in ("/proc/net/tcp", "/proc/net/tcp6"):
        try:
            with open(path) as f:
                next(f)  # pula o cabeçalho
                for line in f:
                    parts = line.split()
                    if len(parts) < 4:
                        continue
                    local = parts[1]                 # "IP:PORT" em hexadecimal
                    st = parts[3].upper()
                    lport = local.rsplit(":", 1)[-1].upper()
                    if lport != hexport:
                        continue
                    name = TCP_STATES.get(st, st)
                    by_state[name] = by_state.get(name, 0) + 1
                    if name != "LISTEN":
                        total_non_listen += 1
                    if name == "ESTABLISHED":
                        established += 1
        except FileNotFoundError:
            pass
    return established, total_non_listen, by_state


def probe_victim(host, port, timeout):
    """Faz uma requisição HTTP mínima no servidor-vítima e mede o tempo de resposta.
    É o 'cliente honesto' tentando usar o serviço. Retorna (up: bool, latency_ms: float|None)."""
    start = time.time()
    try:
        with socket.create_connection((host, port), timeout=timeout) as s:
            s.settimeout(timeout)
            s.sendall(b"GET / HTTP/1.0\r\nHost: monitor\r\n\r\n")
            data = s.recv(16)  # basta o começo da resposta para saber que está vivo
            if not data:
                return False, None
            return True, (time.time() - start) * 1000.0
    except (socket.timeout, ConnectionRefusedError, OSError):
        return False, None


def sampler():
    """Thread de amostragem: atualiza STATE a cada 500 ms."""
    while True:
        established, total, by_state = count_connections(args.victim_port)
        up, latency = probe_victim(args.victim_host, args.victim_port, args.probe_timeout)
        with LOCK:
            STATE["ts"] = time.time()
            STATE["active"] = established
            STATE["total"] = total
            STATE["by_state"] = by_state
            STATE["up"] = up
            STATE["latency_ms"] = latency
        time.sleep(0.5)


# ----------------------------------- Página do painel -----------------------------------
DASHBOARD_HTML = r"""<!doctype html>
<html lang="pt-br">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>Painel de DoS ao vivo — Máquina-vítima</title>
<style>
  :root{
    --bg:#0b0f14; --panel:#121923; --ink:#e6edf3; --muted:#8b98a9;
    --up:#2ecc71; --down:#ff4d4f; --warn:#f0b429; --line:#4aa3ff; --grid:#1e2a38;
  }
  *{box-sizing:border-box}
  body{margin:0;background:var(--bg);color:var(--ink);
       font-family:ui-monospace,SFMono-Regular,Menlo,Consolas,monospace}
  header{padding:14px 20px;border-bottom:1px solid var(--grid);
         display:flex;align-items:center;justify-content:space-between;flex-wrap:wrap;gap:8px}
  h1{font-size:16px;margin:0;letter-spacing:.5px;font-weight:600}
  .sub{color:var(--muted);font-size:12px}
  .banner{font-size:34px;font-weight:800;letter-spacing:2px;padding:18px 20px;text-align:center;
          border-bottom:1px solid var(--grid);transition:background .2s}
  .banner.up{background:rgba(46,204,113,.12);color:var(--up)}
  .banner.down{background:rgba(255,77,79,.16);color:var(--down);animation:pulse 1s infinite}
  @keyframes pulse{50%{background:rgba(255,77,79,.30)}}
  .wrap{padding:18px 20px;display:grid;gap:18px;grid-template-columns:repeat(auto-fit,minmax(150px,1fr))}
  .tile{background:var(--panel);border:1px solid var(--grid);border-radius:10px;padding:14px}
  .tile .k{color:var(--muted);font-size:11px;text-transform:uppercase;letter-spacing:1px}
  .tile .v{font-size:30px;font-weight:700;margin-top:6px}
  .tile .v small{font-size:13px;color:var(--muted);font-weight:400}
  .chartwrap{padding:0 20px 24px}
  canvas{width:100%;height:280px;background:var(--panel);border:1px solid var(--grid);border-radius:10px}
  .states{padding:0 20px 24px;display:flex;flex-wrap:wrap;gap:8px}
  .chip{background:var(--panel);border:1px solid var(--grid);border-radius:20px;
        padding:6px 12px;font-size:12px;color:var(--muted)}
  .chip b{color:var(--ink)}
  .legend{color:var(--muted);font-size:12px;padding:0 20px 8px}
</style>
</head>
<body>
  <header>
    <div>
      <h1>PAINEL DE DoS — MÁQUINA-VÍTIMA</h1>
      <div class="sub" id="sub">aguardando dados…</div>
    </div>
    <div class="sub">atualização a cada 0,5 s</div>
  </header>

  <div class="banner up" id="banner">INICIANDO…</div>

  <div class="wrap">
    <div class="tile"><div class="k">Conexões ativas</div>
      <div class="v"><span id="active">0</span> <small>/ <span id="limit">0</span></small></div></div>
    <div class="tile"><div class="k">Capacidade usada</div>
      <div class="v"><span id="pct">0</span><small>%</small></div></div>
    <div class="tile"><div class="k">Resposta ao cliente</div>
      <div class="v" id="lat">—</div></div>
    <div class="tile"><div class="k">Tempo de ataque</div>
      <div class="v" id="elapsed">0<small>s</small></div></div>
  </div>

  <div class="legend">Conexões ativas (azul) ao longo do tempo — a linha vermelha é o limite do servidor.</div>
  <div class="chartwrap"><canvas id="chart"></canvas></div>

  <div class="states" id="states"></div>

<script>
const MAXPTS = 160;
const pts = [];
let limit = 150;

const canvas = document.getElementById('chart');
const ctx = canvas.getContext('2d');
function resize(){ canvas.width = canvas.clientWidth * devicePixelRatio;
                  canvas.height = canvas.clientHeight * devicePixelRatio; }
window.addEventListener('resize', resize); resize();

function draw(){
  const W = canvas.width, H = canvas.height, pad = 28*devicePixelRatio;
  ctx.clearRect(0,0,W,H);
  const top = Math.max(limit*1.15, 10, ...pts);
  // grade
  ctx.strokeStyle = '#1e2a38'; ctx.lineWidth = 1*devicePixelRatio;
  ctx.fillStyle = '#8b98a9'; ctx.font = (11*devicePixelRatio)+'px monospace';
  for(let i=0;i<=4;i++){
    const y = pad + (H-2*pad)*i/4;
    ctx.beginPath(); ctx.moveTo(pad,y); ctx.lineTo(W-pad,y); ctx.stroke();
    ctx.fillText(Math.round(top*(1-i/4)), 2*devicePixelRatio, y+4*devicePixelRatio);
  }
  // linha do limite
  const yl = pad + (H-2*pad)*(1 - limit/top);
  ctx.strokeStyle = '#ff4d4f'; ctx.setLineDash([6*devicePixelRatio,6*devicePixelRatio]);
  ctx.beginPath(); ctx.moveTo(pad,yl); ctx.lineTo(W-pad,yl); ctx.stroke();
  ctx.setLineDash([]);
  ctx.fillStyle = '#ff4d4f'; ctx.fillText('limite '+limit, W-pad-70*devicePixelRatio, yl-6*devicePixelRatio);
  // série
  if(pts.length>1){
    ctx.strokeStyle = '#4aa3ff'; ctx.lineWidth = 2*devicePixelRatio; ctx.beginPath();
    pts.forEach((v,i)=>{
      const x = pad + (W-2*pad)*i/(MAXPTS-1);
      const y = pad + (H-2*pad)*(1 - v/top);
      i?ctx.lineTo(x,y):ctx.moveTo(x,y);
    });
    ctx.stroke();
  }
}

const es = new EventSource('/stream');
es.onmessage = (ev)=>{
  const d = JSON.parse(ev.data);
  limit = d.limit;
  document.getElementById('active').textContent = d.active;
  document.getElementById('limit').textContent = d.limit;
  document.getElementById('elapsed').innerHTML = d.elapsed + '<small>s</small>';
  const pct = Math.min(100, Math.round(100*d.active/d.limit));
  document.getElementById('pct').textContent = pct;

  const banner = document.getElementById('banner');
  const lat = document.getElementById('lat');
  if(d.up){
    banner.className = 'banner up'; banner.textContent = 'NO AR';
    lat.textContent = (d.latency_ms!=null? d.latency_ms.toFixed(0):'—') + ' ms';
    lat.style.color = d.latency_ms>1000 ? 'var(--warn)' : 'var(--up)';
  } else {
    banner.className = 'banner down'; banner.textContent = 'FORA DO AR';
    lat.textContent = 'timeout'; lat.style.color = 'var(--down)';
  }
  document.getElementById('sub').textContent =
    'vítima ' + ' • ' + pct + '% da capacidade • ' + d.total + ' conexões abertas na porta atacada';

  // chips de estado TCP
  const box = document.getElementById('states'); box.innerHTML='';
  Object.entries(d.by_state).sort((a,b)=>b[1]-a[1]).forEach(([k,v])=>{
    const c = document.createElement('div'); c.className='chip';
    c.innerHTML = k + ' <b>' + v + '</b>'; box.appendChild(c);
  });

  pts.push(d.active); if(pts.length>MAXPTS) pts.shift();
  draw();
};
es.onerror = ()=>{ document.getElementById('sub').textContent = 'conexão com o painel perdida — recarregue'; };
</script>
</body>
</html>
"""


class Handler(http.server.BaseHTTPRequestHandler):
    def log_message(self, *a):
        pass  # silencia o log de acesso padrão

    def do_GET(self):
        if self.path == "/" or self.path.startswith("/index"):
            body = DASHBOARD_HTML.encode("utf-8")
            self.send_response(200)
            self.send_header("Content-Type", "text/html; charset=utf-8")
            self.send_header("Content-Length", str(len(body)))
            self.end_headers()
            self.wfile.write(body)
        elif self.path == "/stream":
            self.send_response(200)
            self.send_header("Content-Type", "text/event-stream")
            self.send_header("Cache-Control", "no-cache")
            self.send_header("Connection", "keep-alive")
            self.end_headers()
            try:
                while True:
                    with LOCK:
                        payload = dict(STATE)
                        payload["elapsed"] = round(time.time() - STATE["start"], 1)
                    self.wfile.write(("data: " + json.dumps(payload) + "\n\n").encode("utf-8"))
                    self.wfile.flush()
                    time.sleep(0.5)
            except (BrokenPipeError, ConnectionResetError):
                return
        elif self.path == "/data":          # JSON pontual (útil para depurar com curl)
            with LOCK:
                payload = dict(STATE)
                payload["elapsed"] = round(time.time() - STATE["start"], 1)
            body = json.dumps(payload).encode("utf-8")
            self.send_response(200)
            self.send_header("Content-Type", "application/json")
            self.send_header("Content-Length", str(len(body)))
            self.end_headers()
            self.wfile.write(body)
        else:
            self.send_error(404)


class ThreadingHTTPServer(socketserver.ThreadingMixIn, http.server.HTTPServer):
    daemon_threads = True
    allow_reuse_address = True


def main():
    threading.Thread(target=sampler, daemon=True).start()
    srv = ThreadingHTTPServer((args.panel_host, args.panel_port), Handler)
    display_host = "localhost" if args.panel_host in ("127.0.0.1", "::1", "localhost") else args.panel_host
    print(f"[monitor] Painel no ar: http://{display_host}:{args.panel_port}")
    print(f"[monitor] Vigiando {args.victim_host}:{args.victim_port}  |  limite = {args.limit} conexões")
    print("[monitor] Ctrl+C para encerrar.")
    try:
        srv.serve_forever()
    except KeyboardInterrupt:
        print("\n[monitor] encerrado.")


if __name__ == "__main__":
    main()
