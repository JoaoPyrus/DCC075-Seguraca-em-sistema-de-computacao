# Prática de Telnet e SSH

## Resumo

A atividade do roteiro `DCC075 Telnet e SSH.docx` foi feita em dois containers Ubuntu da rede Docker isolada `lab_dcc075lab`:

- Cliente `dcc075-lab-attacker`: `172.31.88.3`.
- Servidor `dcc075-lab-victim`: `172.31.88.2`.

Foi aberta uma sessão Telnet, autenticada com a conta descartável do laboratório, e executados `hostname` e `whoami`. Depois foi realizada uma sessão SSH por senha, criado e instalado um par RSA de laboratório com `ssh-copy-id`, validado o acesso por chave e copiado um arquivo de teste por SCP. O hash SHA-256 do arquivo foi conferido no destino.

A captura foi feita pelo Wireshark/TShark na bridge da rede isolada, com filtro `host 172.31.88.2 and (tcp port 22 or tcp port 23)`. Ela contém 426 quadros e está em `evidencias/telnet-ssh.pcap`. A análise confirma que usuário, senha e comandos da sessão Telnet aparecem em texto claro. No SSH, o banner e a negociação de chaves são visíveis, mas os pacotes de dados após a troca de chaves são identificados como cifrados.

Para permitir o ensaio comparativo por senha, a autenticação por senha foi habilitada temporariamente no SSH do container vítima. Ao final, a configuração original foi restaurada (`PasswordAuthentication no`) e o acesso por chave foi confirmado. Nenhuma chave privada foi copiada para a entrega.

## Conteúdo

- `Relatorio.md`: ambiente, procedimentos, resultados, análise do pcap e conclusão.
- `evidencias/telnet-ssh.pcap`: captura dos fluxos Telnet/SSH da execução.
- `prints/01-telnet-sessao.png`: conexão e login Telnet no cliente.
- `prints/02-ssh-scp.png`: login SSH, teste de acesso por chave e transferência SCP.
- `prints/03-wireshark-telnet-payload.png`: seguimento TCP mostrando dados Telnet em texto claro, inclusive as credenciais de laboratório.
- `prints/04-wireshark-ssh-payload.png`: negociação e pacotes SSH cifrados após a troca de chaves.
- `prints/05-wireshark-pacotes-e-cabecalho.png`: captura aberta na interface gráfica do Wireshark com cabeçalho Ethernet, IPv4 e TCP.
- `DCC075 Telnet e SSH.docx`: guia fornecido para a atividade.

## Reproduzir a análise

O pcap pode ser aberto no Wireshark. Para inspecionar a sessão Telnet pelo TShark:

```bash
docker cp ssh/evidencias/telnet-ssh.pcap dcc075-wireshark:/tmp/telnet-ssh.pcap
docker exec dcc075-wireshark tshark -r /tmp/telnet-ssh.pcap -q -z follow,tcp,ascii,0
```

Esse fluxo mostra as credenciais de demonstração sem criptografia. Não use credenciais pessoais em Telnet. Para ver a negociação e os pacotes de dados SSH:

```bash
docker exec dcc075-wireshark tshark -r /tmp/telnet-ssh.pcap -Y 'tcp.stream == 1' \
  -T fields -e frame.number -e _ws.col.Protocol -e _ws.col.Info
```

O filtro da captura limitou o arquivo aos pacotes das portas 22 e 23 entre o cliente e o servidor do laboratório.
