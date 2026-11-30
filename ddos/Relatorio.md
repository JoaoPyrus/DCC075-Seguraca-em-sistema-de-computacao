# Relatório — Prática de DoS e DDoS

**Disciplina:** DCC075 — Segurança em Sistemas de Computação 
**Data:** 29/11/2026

## 1. Objetivo

Observar como diferentes formas de negação de serviço afetam um servidor HTTP, acompanhar conexões e disponibilidade durante os ensaios e preservar capturas e telas para análise. Os testes foram limitados no tempo e direcionados a um laboratório isolado.

## 2. Ambiente

- Duas máquinas virtuais Alpine Linux 3.24.4 no QEMU 11, emuladas com TCG (sem aceleração KVM).
- `ddos-attacker`: 768 MiB de memória, dois vCPUs e IP privado `10.44.0.2/24`.
- `ddos-victim`: 768 MiB de memória, dois vCPUs e IP privado `10.44.0.1/24`.
- Rede de laboratório QEMU entre as VMs pela interface `eth1`. As VMs ficaram sem rota padrão durante os testes; a rede de gerenciamento QEMU foi mantida para administração local.
- Apache 2.4 na vítima, com MPM prefork e `MaxRequestWorkers 150`.
- `monitor_dos.py` na vítima, consultando o servidor local a cada 0,5 segundo. A porta do painel foi encaminhada pelo QEMU para `127.0.0.1:18085` no hospedeiro.
- `tcpdump` capturou a interface privada `eth1`, filtrando tráfego TCP da porta 80. As amostras foram limitadas por cenário.

O serviço DVWA existente e o firewall do hospedeiro não foram usados nem alterados. Os pacotes de ataque foram enviados à vítima `10.44.0.1`; os ensaios não tiveram como destino a rede externa.

## 3. Procedimento e resultados

### 3.1 SYN com `hping3`

Foi enviado SYN à porta 80 por oito segundos. O `hping3` registrou 72.243 pacotes transmitidos. A captura `ataque-hping-syn.pcap` contém uma amostra de 5.000 pacotes. O Apache permaneceu disponível e respondeu HTTP 200 após o teste.

### 3.2 SYN com origem aleatória

O ensaio usou `--rand-source --flood` por três segundos, mantendo o destino em `10.44.0.1:80`. O programa registrou 69.687 pacotes transmitidos. A captura `ataque-hping-rand.pcap` contém 5.000 pacotes, com origens aleatórias e destino restrito à vítima. O Apache continuou respondendo HTTP 200.

### 3.3 Quatro processos SYN

Foram executados quatro processos `hping3` em paralelo, cada um por três segundos. Os registros totalizaram 29.327 pacotes transmitidos. A captura `ataque-hping-multithread.pcap` contém 10.000 pacotes. O Apache continuou respondendo HTTP 200.

Os três cenários SYN não causaram indisponibilidade neste ambiente virtualizado. O resultado não deve ser extrapolado para outro volume, configuração ou rede. Os quatro processos foram iniciados na mesma VM atacante; isso não constitui uma DDoS originada por várias máquinas independentes.

### 3.4 Slow Headers com `slowhttptest`

O teste usou o modo Slow Headers, 500 conexões, até 50 novas conexões por segundo, intervalo de 10 segundos entre cabeçalhos parciais, sondagem a cada três segundos e duração de 30 segundos. O CSV marcou o serviço indisponível a partir do segundo 6. Ao final, 350 conexões permaneciam conectadas e 150 estavam fechadas. O painel chegou a registrar 500 conexões e timeout no serviço HTTP.

`slowhttptest.csv` preserva os dados por segundo e `slowhttptest.html` contém o gráfico. A captura `ataque-slowhttptest.pcap` contém 7.562 pacotes observados na interface privada.

### 3.5 Slowloris

Foi usado um cliente Slowloris com 150 sockets, intervalo de cinco segundos entre cabeçalhos parciais e execução limitada a 30 segundos. Durante o ensaio, o painel registrou 150 conexões estabelecidas, 100% do limite configurado e timeout. A captura `ataque-slowloris.pcap` contém 3.617 pacotes. Depois do encerramento do cliente, o Apache voltou a responder HTTP 200 em aproximadamente 3 ms.

## 4. Evidências

- `print-1-monitor-linha-de-base.png`: estado normal antes dos testes.
- `print-2-monitor-hping.png`: painel após o SYN; o Apache permaneceu no ar, sem conexões estabelecidas pelo teste.
- `print-3-monitor-slowhttptest.png`: painel durante Slow Headers, com conexões abertas e serviço indisponível.
- `print-4-monitor-slowloris.png`: painel com 150 conexões estabelecidas e timeout durante Slowloris.
- `print-5-htop-antes.png` e `print-6-htop-durante-slowloris.png`: telas do `htop` da VM vítima antes e durante o Slowloris.
- `ataque-*.pcap`: amostras de tráfego por cenário.
- `slowhttptest.csv` e `slowhttptest.html`: dados e gráfico do Slow Headers.

## 5. Conclusão e limitações

Os ensaios SYN não degradaram o Apache neste laboratório. Slow Headers e Slowloris mantiveram conexões abertas e fizeram o painel indicar timeout; depois dos testes, o serviço se recuperou. Os resultados ilustram como ataques de baixa banda e conexões lentas podem afetar a disponibilidade de um servidor.

Esta entrega usa duas VMs no mesmo computador e apenas uma VM atacante. Processos paralelos e endereços IP de origem aleatórios não representam várias máquinas distribuídas; uma demonstração de DDoS propriamente distribuída requereria mais de uma máquina atacante independente. As capturas foram limitadas e não incluem todos os pacotes enviados nos ensaios.

Como contramedidas a estudar, o resultado pode ser relacionado a limites e timeouts de conexão, limitação de taxa, proteção contra SYN flood, IDS/firewall e uso de honeypot. A prática não avaliou a eficácia dessas medidas.
