# Prática de anonimato e OpenVPN

Esta pasta reúne o roteiro fornecido, o relatório e as capturas de tela das duas partes da atividade. O vídeo era opcional; as evidências foram registradas em imagens detalhadas no padrão das atividades anteriores.

## Conteúdo

- `DCC075_-_VPN_servidor_e_cliente.docx`: roteiro da prática de OpenVPN fornecido para a atividade.
- `Relatorio.md`: procedimento, resultados observados e limitações da execução.
- `prints/`: capturas de navegação direta/Tor, acesso ao endereço onion e verificações do túnel VPN.

## Ambiente usado

A etapa OpenVPN foi executada em dois containers Linux isolados já disponíveis no laboratório Docker: `dcc075-vpn-server` e `dcc075-vpn-client`. O servidor usa `172.16.0.1`, o cliente `172.16.0.2`, e o OpenVPN escuta em UDP/1194. Os containers mantiveram o túnel ativo durante a verificação.

Para repetir as verificações enquanto os containers estiverem ativos:

```bash
docker exec dcc075-vpn-server sh -lc 'ip a show tun0'
docker exec dcc075-vpn-server sh -lc 'ss -lunp | grep 1194'
docker exec dcc075-vpn-client ping -c 4 172.16.0.1
```

As capturas registram a saída real desses comandos. O endereço onion exibido no enunciado foi testado exatamente como fornecido e o navegador Tor o identificou como inválido; o relatório descreve essa divergência.
