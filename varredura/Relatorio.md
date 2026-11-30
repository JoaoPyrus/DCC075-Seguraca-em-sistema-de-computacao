# Relatório — Prática de Reconhecimento e Varredura

**Disciplina:** DCC075 — Segurança em Sistemas de Computação  
**Data:** 29/11/2026  
**Janela da execução:** aproximadamente 21h26–21h30 (UTC−3)  
**Roteiro:** `DCC075_Pratica_Reconhecimento_Varredura.docx`

## 1. Objetivo

Descobrir hosts ativos no laboratório, mapear as portas TCP da vítima, identificar serviços e versões e observar os resultados de scripts NSE e de uma sondagem SYN manual.

## 2. Ambiente e escopo

A atividade foi executada em dois containers já disponíveis nesta máquina, conectados à mesma rede Docker isolada (`lab_dcc075lab`). A varredura de portas foi direcionada exclusivamente à vítima `172.31.88.2`; a descoberta de hosts ficou restrita à sub-rede isolada `172.31.88.0/24`.

| Papel | Endereço | Ambiente |
|---|---|---|
| Atacante | `172.31.88.3` | Ubuntu 26.04, Nmap 7.98 e hping3 |
| Vítima | `172.31.88.2` | Ubuntu 26.04.1 LTS; Apache, OpenSSH, vsftpd e Telnet |

O Nmap também encontrou o gateway Docker `172.31.88.1` na descoberta de hosts. Nenhuma regra de firewall foi alterada. A captura de tráfego (`pcap`) não foi feita.

## 3. Procedimento e resultados

### 3.1 Descoberta de hosts

Com `nmap -sn 172.31.88.0/24`, foram encontrados três hosts ativos: gateway `.1`, vítima `.2` e atacante `.3`. A varredura levou 2,46 segundos.

### 3.2 Portas e serviços

A varredura padrão e a varredura SYN de todas as portas TCP (`nmap -sS -p-`) identificaram as mesmas quatro portas abertas. As outras 65.531 portas TCP apareceram como fechadas.

| Porta/protocolo | Estado | Serviço | Versão identificada | Observação |
|---|---|---|---|---|
| 21/tcp | open | FTP | vsftpd 3.0.5 | Serviço de transferência de arquivos |
| 22/tcp | open | SSH | OpenSSH 10.2p1 Ubuntu 2ubuntu3.8 | Protocolo 2.0 |
| 23/tcp | open | Telnet | Não identificada pelo Nmap | Porta aberta; serviço não respondeu a identificação de versão |
| 80/tcp | open | HTTP | Apache httpd 2.4.66 (Ubuntu) | Página padrão do Apache |

### 3.3 Sistema operacional e scripts NSE

O Nmap classificou o alvo como Unix/Linux, mas a detecção de SO não foi conclusiva: todas as portas observadas estavam abertas, sem uma porta fechada para comparação. As sugestões de kernel vieram com aviso de baixa confiabilidade e não são tratadas como identificação do SO. A consulta local a `/etc/os-release` na vítima confirmou Ubuntu 26.04.1 LTS.

Os scripts padrão (`-sC`) identificaram o título da página HTTP como “Apache2 Ubuntu Default Page: It works”. Na categoria `vuln`, os scripts HTTP executados não reportaram XSS baseado no DOM, CSRF nem XSS armazenado. Isso descreve somente os testes NSE realizados e não prova ausência de vulnerabilidades.

### 3.4 Sondagem manual com hping3

`hping3 -S -p 80 -c 3 172.31.88.2` transmitiu três pacotes e recebeu três respostas `SA` (SYN/ACK), sem perda. Esse resultado confirma a porta TCP 80 aberta.

## 4. Comandos executados

Os comandos foram executados no container atacante. As opções de tempo e o conjunto explícito de portas limitaram as sondas de identificação e dos scripts aos quatro serviços encontrados.

```bash
nmap -sn 172.31.88.0/24
nmap 172.31.88.2
nmap -sS -p- 172.31.88.2
nmap -sV -Pn -T4 --version-light --max-retries 1 --host-timeout 90s -p 21,22,23,80 172.31.88.2
nmap -O --osscan-guess --max-os-tries 1 -T4 --max-retries 1 -p 21,22,23,80 172.31.88.2
nmap -sC -Pn -T4 --max-retries 1 --script-timeout 15s -p 21,22,23,80 172.31.88.2
nmap -A -Pn -T4 --version-light --max-retries 1 --script-timeout 15s --host-timeout 90s -p 21,22,23,80 172.31.88.2
nmap --script vuln -sV -Pn -T4 --version-light --max-retries 1 --script-timeout 10s --host-timeout 90s -p 21,22,23,80 172.31.88.2
hping3 -S -p 80 -c 3 172.31.88.2
```

## 5. Evidências

Os prints foram capturados diretamente das janelas do XTerm enquanto os comandos eram executados no laboratório:

- `prints/01-descoberta-e-portas.png` — descoberta e varredura de portas comuns.
- `prints/02-todas-as-portas-e-versoes.png` — varredura TCP completa e identificação dos serviços.
- `prints/03-so-e-scripts.png` — resultado do modo agressivo, incluindo versões, título HTTP e estimativa de SO.
- `prints/04-vulnerabilidades-e-hping3.png` — resultado dos scripts da categoria `vuln` e sondagem manual.

## 6. Conclusão

A vítima apresentou FTP, SSH, Telnet e HTTP acessíveis na rede de laboratório. O reconhecimento identificou as versões de FTP, SSH e HTTP e confirmou a porta 80 com SYN/ACK. A detecção de SO feita por rede não foi precisa, embora a consulta interna tenha confirmado Ubuntu 26.04.1 LTS. A presença de Telnet e FTP merece revisão em um ambiente real; recomenda-se desativar serviços desnecessários e restringir o acesso aos serviços que precisem permanecer ativos.

Os resultados se aplicam somente a esses containers, nessa configuração e nessa execução. A categoria NSE `vuln` não substitui uma avaliação de segurança completa.
