# Relatório — Configurando um Firewall Básico com Iptables

**Atividade:** Configurando um Firewall Básico com Iptables  
**Data:** 29/11/2026  
**Janela dos testes:** aproximadamente 22h00–22h10 (UTC−3)  
**Enunciado:** `Configurando-um-Firewall-Basico-com-Iptables-Atividade.docx`

## Ambiente e escopo

Usei os containers da prática na rede Docker interna `firewall_firewall_lab` (`172.31.89.0/24`). O atacante foi `172.31.89.3`; a vítima principal foi `172.31.89.2`. O servidor oferece SSH (22/tcp), Apache HTTP (80/tcp) e Telnet (23/tcp). Os comandos de firewall foram aplicados somente aos namespaces dos containers; não alterei o firewall do host.

O container vítima já iniciou com as regras finais do exercício. Registrei esse estado e a conectividade e, depois, limpei as regras e refiz a sequência desde o baseline permissivo.

## Passos, comandos e resultados

Os comandos abaixo foram executados no host com `docker exec` para operar os containers isolados. Os prints correspondentes mostram o comando e a saída do terminal.

### 1. Estado inicial

```bash
docker exec dcc075-firewall-victim iptables -L -v -n
docker exec dcc075-firewall-attacker sh -c 'nc -zvw 2 172.31.89.2 22; nc -zvw 2 172.31.89.2 80'
docker exec dcc075-firewall-attacker ping -c 1 -W 1 172.31.89.2
```

SSH e HTTP estavam permitidos, enquanto ping já era descartado pelas regras carregadas no container.

![Estado inicial](prints/01-estado-inicial.png)

### 2. Limpeza e baseline permissivo

```bash
docker exec dcc075-firewall-victim sh -c 'iptables -P INPUT ACCEPT; iptables -P FORWARD ACCEPT; iptables -P OUTPUT ACCEPT; iptables -F'
docker exec dcc075-firewall-attacker sh -c 'nc -zvw 2 172.31.89.2 22; nc -zvw 2 172.31.89.2 80; ping -c 1 -W 1 172.31.89.2'
```

Após limpar as regras e usar políticas permissivas, as conexões SSH, HTTP e ICMP tiveram sucesso.

![Limpeza e baseline](prints/02-limpar-regras-baseline.png)

### 3. Políticas padrão

```bash
docker exec dcc075-firewall-victim iptables -P INPUT DROP
docker exec dcc075-firewall-victim iptables -P FORWARD DROP
docker exec dcc075-firewall-victim iptables -P OUTPUT ACCEPT
docker exec dcc075-firewall-victim iptables -L -v -n
docker exec dcc075-firewall-attacker sh -c 'nc -zvw 1 172.31.89.2 22; nc -zvw 1 172.31.89.2 80; ping -c 1 -W 1 172.31.89.2'
```

Sem exceções, novas conexões SSH e HTTP expiraram, o ping não recebeu resposta e os contadores da política INPUT DROP aumentaram.

![Políticas DROP](prints/03-politicas-drop.png)

### 4. Liberar loopback

```bash
docker exec dcc075-firewall-victim iptables -A INPUT -i lo -j ACCEPT
docker exec dcc075-firewall-victim iptables -A OUTPUT -o lo -j ACCEPT
docker exec dcc075-firewall-victim iptables -L -v -n
docker exec dcc075-firewall-victim sh -c 'nc -zvw 2 127.0.0.1 22; nc -zvw 2 127.0.0.1 80'
```

As conexões locais à porta SSH e à porta HTTP tiveram sucesso.

![Regra de loopback](prints/04-loopback.png)

### 5. Permitir conexões estabelecidas e relacionadas

```bash
docker exec dcc075-firewall-victim iptables -A INPUT -m state --state ESTABLISHED,RELATED -j ACCEPT
docker exec dcc075-firewall-victim ping -c 1 -W 2 172.31.89.3
docker exec dcc075-firewall-victim iptables -L INPUT -v -n
docker exec dcc075-firewall-attacker nc -zvw 1 172.31.89.2 22
```

O ping iniciado pela vítima recebeu resposta: o tráfego de retorno passou pela regra stateful. Uma nova conexão SSH iniciada pelo atacante continuou bloqueada.

![Regra stateful](prints/05-established-related.png)

### 6. Permitir SSH

```bash
docker exec dcc075-firewall-victim iptables -A INPUT -p tcp --dport 22 -j ACCEPT
docker exec dcc075-firewall-attacker nc -zvw 2 172.31.89.2 22
docker exec dcc075-firewall-victim iptables -L INPUT -v -n
```

A conexão TCP à porta 22 foi aceita. Também confirmei o handshake SSH sem tentar autenticar:

```bash
docker exec dcc075-firewall-attacker ssh -o BatchMode=yes -o StrictHostKeyChecking=no -o PreferredAuthentications=none -o ConnectTimeout=3 probe@172.31.89.2
```

O servidor respondeu com `Permission denied` na etapa de autenticação, confirmando que o protocolo SSH foi alcançado; nenhuma credencial foi testada.

![Regra SSH](prints/06-permitir-ssh.png)

![Handshake SSH](prints/11-handshake-ssh.png)

### 7. Permitir HTTP

```bash
docker exec dcc075-firewall-victim iptables -A INPUT -p tcp --dport 80 -j ACCEPT
docker exec dcc075-firewall-attacker sh -c 'printf "GET / HTTP/1.0\r\nHost: 172.31.89.2\r\n\r\n" | nc -w 2 172.31.89.2 80 | head -n 8'
docker exec dcc075-firewall-victim iptables -L INPUT -v -n
```

O Apache respondeu `HTTP/1.1 200 OK`, e o contador da regra TCP/80 aumentou.

![Regra HTTP](prints/07-permitir-http.png)

### 8. Bloquear ICMP echo-request

```bash
docker exec dcc075-firewall-victim iptables -A INPUT -p icmp --icmp-type echo-request -j DROP
docker exec dcc075-firewall-attacker ping -c 2 -W 1 172.31.89.2
docker exec dcc075-firewall-victim iptables -L INPUT -v -n
```

O ping do atacante não recebeu respostas; o contador da regra DROP para ICMP echo-request confirmou o descarte.

![Bloqueio ICMP](prints/08-bloquear-icmp.png)

### 9. Salvar e restaurar as regras

```bash
docker exec dcc075-firewall-victim sh -c 'iptables -F; iptables-restore < /etc/iptables/rules.v4'
docker exec dcc075-firewall-victim iptables -L -v -n
docker exec dcc075-firewall-attacker sh -c 'nc -zvw 2 172.31.89.2 22; nc -zvw 2 172.31.89.2 80; nc -zvw 1 172.31.89.2 23; ping -c 1 -W 1 172.31.89.2'
```

O container dedicado original já trazia um script de inicialização que restaura `/etc/iptables/rules.v4`. Para testar também o pacote do enunciado, usei uma segunda vítima temporária em `172.31.89.4`, com as mesmas regras e um arquivo de regras gravável. Como a rede do container é interna e não acessa repositórios externos, baixei os pacotes `.deb` no host e os instalei localmente:

```bash
docker exec dcc075-firewall-persistent-test sh -lc 'DEBIAN_FRONTEND=noninteractive dpkg -i /tmp/netfilter-persistent.deb /tmp/iptables-persistent.deb'
docker exec dcc075-firewall-persistent-test sh -lc 'DEBIAN_FRONTEND=noninteractive apt-get install -y /tmp/netfilter-persistent.deb /tmp/iptables-persistent.deb'
docker exec dcc075-firewall-persistent-test netfilter-persistent save
docker exec dcc075-firewall-persistent-test head -n 20 /etc/iptables/rules.v4
```

O `apt-get install` confirmou os pacotes na versão 1.0.24. `netfilter-persistent save` gravou as regras no arquivo persistente. Após a restauração, SSH e HTTP aceitaram conexões, Telnet (23/tcp) expirou e ping foi descartado.

![Arquivo de regras registrado](prints/09-salvar-regras.png)

![Restauração manual e testes](prints/10-restaurar-regras.png)

![Pacotes de persistência instalados](prints/13-iptables-persistent-instalado.png)

![netfilter-persistent save](prints/14-netfilter-persistent-save.png)

### 10. Persistência após reinício

```bash
docker restart dcc075-firewall-persistent-test
docker logs --tail 3 dcc075-firewall-persistent-test
docker exec dcc075-firewall-persistent-test iptables -L -v -n
docker exec dcc075-firewall-attacker sh -c 'nc -zvw 2 172.31.89.4 22; nc -zvw 2 172.31.89.4 80; ping -c 1 -W 1 172.31.89.4'
```

Após o reinício da vítima de teste, o carregador registrou a restauração das regras. SSH e HTTP permaneceram acessíveis e o ping foi descartado.

![Restauração pelo script de inicialização](prints/12-persistencia-apos-reinicio.png)

![Restauração após reinício com iptables-persistent](prints/15-persistencia-com-pacote.png)

## Observação sobre o container de laboratório

O container dedicado original apontava para arquivos de bind mount ausentes no host. Seu restart falhou, então usei uma instância substituta em `172.31.89.2` com arquivos de inicialização temporários em `/tmp`. A instância de teste do pacote em `172.31.89.4` também reiniciou e restaurou as regras. O container original permaneceu parado.

## Conclusão

As regras aplicam negação por padrão à entrada, permitem loopback e respostas a conexões existentes, liberam SSH e HTTP e descartam ping. Os testes de conexão e os contadores do iptables confirmaram cada etapa. O arquivo restaurado pelo script de inicialização preservou a política depois do reinício da instância de laboratório.
