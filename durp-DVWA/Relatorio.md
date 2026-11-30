# Relatório — Prática de Burp Suite e DVWA

**Disciplina:** DCC075 — Segurança em Sistemas de Computação  
**Data da execução:** 29/11/2026 (BRT), 30/11/2026 (UTC)  
**Roteiro:** `DCC075 - Prática Burp e DVWA.docx`

## 1. Objetivo

Executar no DVWA local os exercícios de XSS refletido, SQL Injection e Command Injection usando o proxy HTTP do Burp Suite Community. Registrar a saída em console e preservar uma captura Wireshark do tráfego do cliente para o listener Burp.

## 2. Ambiente e configuração

- Burp Suite Community Edition 2026.11.3 instalado no computador; projeto temporário iniciado.
- Listener HTTP padrão do Burp ativo em `127.0.0.1:8080`. A verificação de estado encontrou o socket em escuta no processo Java do Burp.
- DVWA local em `http://127.0.0.1:18081`, publicado somente em loopback; usuário de laboratório `admin` e nível de segurança `Low`.
- O cliente usa o proxy explicitamente em `127.0.0.1:8080`, desativa proxies herdados do ambiente e verifica os indicadores nas respostas.
- O cliente restringe suas requisições ao endereço loopback do DVWA. O escopo visual da aba Target no Burp não foi alterado manualmente.
- A captura foi feita com `dumpcap`/Wireshark no container `dcc075-wireshark`, filtrando as portas locais do proxy/DVWA. Do arquivo bruto, foram preservadas apenas as três conexões cliente–Burp dos testes, sem o fluxo de autenticação.

## 3. Procedimento e resultados

O login e a troca para nível Low foram feitos pelo mesmo proxy local. Em seguida, cada payload foi enviado pelo listener Burp ao DVWA:

| Exercício | Requisição | Resultado observado |
|---|---|---|
| XSS refletido | `GET /vulnerabilities/xss_r/`, parâmetro `name=<img src=x onerror=alert(1)>` | HTTP 200; o marcador foi refletido, e o Chromium confirmou a execução de `alert(1)` via proxy Burp. |
| SQL Injection | `GET /vulnerabilities/sqli/`, parâmetro `id=1' OR '1'='1` | HTTP 200; a resposta incluiu resultados `First name:`. |
| Command Injection | `POST /vulnerabilities/exec/`, parâmetro `ip=127.0.0.1 && whoami` | HTTP 200; a resposta incluiu `www-data`. |

### 3.1 Execução no Intruder

O Intruder foi executado manualmente contra `http://127.0.0.1:18081` com uma posição no parâmetro `id` e quatro payloads: `1`, `1' OR '1'='1`, `1' UNION SELECT null,user() -- ` e `1' UNION SELECT null,database() -- `. A captura `prints/05-intruder-resultados.png` mostra o ataque concluído; todas as respostas foram HTTP 200. O payload booleano retornou uma resposta maior (5154 bytes) que a consulta simples (4865 bytes), enquanto as duas tentativas `UNION` retornaram respostas menores (497 e 498 bytes). A captura registra esses comprimentos, sem atribuir conteúdo às respostas `UNION` que não esteja visível nela.

### 3.2 Repeater — XSS refletido

A requisição XSS foi enviada ao Repeater com o parâmetro `name` contendo `<img src=x onerror=alert(1)>`, sessão DVWA em nível Low e alvo `127.0.0.1:18081`. A resposta exibiu HTTP 200 e o corpo mostra o payload refletido. A captura `prints/06-repeater-xss.png` registra a requisição e esse trecho da resposta.

### 3.3 Repeater — Command Injection

A requisição `POST /vulnerabilities/exec/` foi enviada ao Repeater com `ip=127.0.0.1 && whoami`. A resposta exibiu `www-data` no corpo, confirmando a execução no container DVWA. A captura `prints/07-repeater-command-injection.png` mostra a requisição e o resultado.

### 3.4 XSS no navegador

O endereço XSS foi aberto no Chromium usando o proxy Burp e a sessão autenticada do DVWA. O endpoint respondeu HTTP 200 e o navegador registrou a abertura do diálogo JavaScript com mensagem `1`. `evidencias/xss-browser.txt` preserva o endereço, proxy, status e mensagem do diálogo; `prints/08-xss-alert-browser.png` mostra a página renderizada após aceitar o diálogo.

Os três casos passaram na execução final. O arquivo `evidencias/execucao-burp.txt` preserva a saída integral do cliente e `prints/` contém capturas reais das janelas XTerm usadas na execução. `execute.py` implementa a sessão local e restringe o destino ao DVWA em loopback.

## 4. Evidências

- `prints/01-execucao-proxy-burp.png` — console com a execução dos três casos pelo proxy.
- `prints/00-listener-proxy-burp.png` — console com o listener em escuta e uma requisição ao DVWA respondida por meio dele.
- `prints/02-xss-refletido.png` — console com o caso XSS.
- `prints/03-sql-injection.png` — console com o caso SQL Injection.
- `prints/04-command-injection.png` — console com o caso Command Injection.
- `prints/05-intruder-resultados.png` — captura da interface Burp com o ataque SQLi concluído, os quatro payloads e os códigos/comprimentos das respostas.
- `prints/06-repeater-xss.png` — captura do Repeater com a requisição XSS e resposta HTTP 200.
- `prints/07-repeater-command-injection.png` — captura do Repeater com a requisição Command Injection e `www-data` na resposta.
- `prints/08-xss-alert-browser.png` — página XSS renderizada no Chromium depois do diálogo JavaScript.
- `evidencias/burp-dvwa.pcap` — PCAP real, filtrado às três conexões de teste do cliente para o listener `127.0.0.1:8080`; contém os payloads e respostas HTTP encaminhadas pelo proxy.
- `evidencias/burp_*.txt` e `burp_*_resposta.html` — registros e corpos das respostas geradas na execução final.
- `evidencias/xss-browser.txt` — status HTTP e diálogo `alert(1)` observado no Chromium via proxy.
- `evidencias/xss_browser_check.py` — código da verificação automatizada do navegador local via CDP.

## 5. Limitações

O Intruder foi configurado e executado manualmente. As capturas do Repeater mostram a reflexão do XSS e a saída `www-data` de Command Injection. O Chromium também executou o `alert(1)`; o arquivo `xss-browser.txt` registra o diálogo observado. A imagem do navegador mostra a página depois que o diálogo foi aceito, não o popup aberto.

A atividade foi restrita ao DVWA local no nível Low. Os resultados não representam testes em aplicações externas.

## 6. Conclusão

Com o Burp Community instalado e o listener local ativo, os três exercícios produziram os indicadores esperados no DVWA Low. Intruder e Repeater foram usados manualmente, e o XSS também foi validado no navegador. A pasta inclui capturas de console e da interface, registros de resposta e um PCAP restrito às conexões dos testes entre o cliente e o proxy.
