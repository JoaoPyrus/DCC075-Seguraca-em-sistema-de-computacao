# Relatório — Anonimato e OpenVPN

## Objetivo

Comparar a navegação em um navegador comum e no Tor Browser, observar os endereços IP apresentados pelo site `meuip.com.br` e testar o acesso ao endereço `.onion` listado no enunciado. Na segunda parte, verificar a interface do túnel OpenVPN, a porta UDP 1194 e a conectividade do cliente com o servidor.

## Parte 1 — Navegação direta e Tor

O site `https://meuip.com.br/` foi aberto no Chromium e no Tor Browser:

- No Chromium, o site apresentou o IP público **191.250.15.35** (`prints/01-ip-navegador-padrao.png`).
- No Tor Browser conectado, apresentou **85.137.56.182** (`prints/02-ip-tor.png`). O valor exibido foi diferente do acesso direto, como esperado ao observar o acesso por meio da rede Tor.
- O endereço onion transcrito na atividade (`duckduckgogg42xjoc72x3sjasowafrbgcmvfimaft6twagswzczad.onion`) foi aberto nos dois navegadores. No Tor Browser apareceu **“Invalid onion site address”** (`prints/03-onion-tor-endereco-invalido.png`); no Chromium apareceu **`ERR_NAME_NOT_RESOLVED`** (`prints/04-onion-sem-tor.png`).

### Acesso ao endereço `.onion` solicitado

O endereço fornecido no enunciado foi preservado na execução e nas capturas. O Tor Browser informa que o endereço é inválido; portanto, não foi possível demonstrar o carregamento do serviço onion usando exatamente esse link. A tela do Chromium confirma que o endereço também não é resolvido fora do Tor. Para concluir a demonstração de acesso bem-sucedido no Tor, é necessário confirmar com o professor/cópia original do roteiro qual é o endereço onion correto.

## Parte 2 — OpenVPN cliente/servidor

A topologia foi reproduzida no laboratório usando containers isolados em vez de duas VMs: `dcc075-vpn-server` e `dcc075-vpn-client`. O túnel estava ativo antes da coleta das evidências.

No servidor:

- `ip a show tun0` mostrou `tun0` ativa com `172.16.0.1` e par `172.16.0.2` (`prints/05-openvpn-servidor.png`).
- `ss -lunp | grep 1194` mostrou o processo OpenVPN escutando em `0.0.0.0:1194/UDP`, como requerido.

No cliente:

- `ping -c 4 172.16.0.1` recebeu quatro respostas, com **0% de perda** (`prints/06-openvpn-cliente-ping.png`).

## Escopo e observações

As evidências pedidas para os comandos do servidor e do cliente estão incluídas. A demonstração opcional de restrição do SSH a usuários da VPN não foi executada. O roteiro original está mantido nesta pasta para consulta. Nenhuma chave privada foi incluída na entrega.
