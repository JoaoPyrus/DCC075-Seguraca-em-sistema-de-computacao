# Prática de DoS e DDoS

## Resumo

A atividade do roteiro `DCC075 - Prática de DoS e DDoS.pdf` foi executada em duas VMs Alpine Linux no QEMU: `ddos-attacker` e `ddos-victim`. A rede de laboratório é privada, com atacante em `10.44.0.2/24` e vítima em `10.44.0.1/24`. Durante os ensaios, as duas VMs ficaram sem rota padrão; os pacotes dos cenários foram capturados na interface privada `eth1` da vítima.

Na vítima, o Apache foi configurado com limite de 150 processos (`MaxRequestWorkers`). O `monitor_dos.py` acompanhou conexões e disponibilidade, `htop` registrou o estado da VM e `tcpdump` produziu as capturas. Foram feitos três ensaios SYN com `hping3`, um Slow Headers com `slowhttptest` e um Slowloris. Os SYN não tiraram o Apache do ar; os ataques de conexões lentas atingiram o limite observado e causaram timeout. O serviço voltou a responder HTTP 200 após o fim dos ensaios.

As VMs rodam no mesmo computador, emuladas pelo QEMU TCG (sem aceleração KVM). Há apenas uma VM atacante: quatro processos de `hping3` ou endereços de origem aleatórios não equivalem a várias máquinas independentes. Portanto, os ensaios demonstram DoS e técnicas relacionadas, mas não constituem uma DDoS distribuída por hosts independentes.

## Evidências entregues

- `Relatorio.md`: ambiente, procedimento, resultados, análise e limitações.
- `ataque-*.pcap`: amostras capturadas na interface privada da vítima.
- `slowhttptest.csv` e `slowhttptest.html`: dados e gráfico do teste Slow Headers.
- `print-*.png`: painel antes, após SYN e durante os testes de conexões lentas, além de telas do `htop` antes e durante o Slowloris.
- `monitor_dos.py`: painel de conexões, disponibilidade e latência.
- `DCC075 - Prática de DoS e DDoS.pdf`: roteiro da atividade.

As capturas `.pcap` são limitadas em número de pacotes para controlar o tamanho da entrega. O CSV registra o teste Slow Headers completo.

## Reproduzir o monitor

Na VM vítima, com Apache iniciado:

```bash
python3 monitor_dos.py --victim-host 127.0.0.1 --victim-port 80 \
  --panel-host 0.0.0.0 --panel-port 8080 --limit 150
```

No computador hospedeiro, abra `http://127.0.0.1:18085` (redirecionado para a porta 8080 da VM vítima). O painel escuta em `0.0.0.0` dentro da VM para aceitar esse encaminhamento do QEMU; a porta publicada no host está vinculada ao loopback.

Para observar novamente o tráfego, inicie `tcpdump` na interface `eth1` da vítima. Execute as ferramentas somente contra `10.44.0.1` na rede isolada do laboratório e limite o tempo de execução.

## Limitação sobre DDoS

Uma demonstração de DDoS propriamente distribuída exigiria mais de uma máquina atacante independente além da vítima. Os ensaios desta entrega usam uma VM atacante; o cenário de quatro processos é concorrência em uma única origem, não várias origens distribuídas.
