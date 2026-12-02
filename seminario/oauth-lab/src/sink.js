// "Atacante": servidor que so registra o que recebe. E aqui que aparecem o
// authorization code (cenario redirect) e o access token vazado pelo Referer (cenario leak).
import http from 'node:http';

const PORT = Number(process.env.SINK_PORT || 4000);

http
  .createServer((req, res) => {
    console.log('\n[SINK] %s %s', req.method, req.url);
    if (req.headers.referer) console.log('[SINK] Referer: %s', req.headers.referer);
    res.writeHead(200, { 'content-type': 'text/plain' });
    res.end('ok');
  })
  .listen(PORT, () => console.log('sink (atacante) em http://localhost:' + PORT));
