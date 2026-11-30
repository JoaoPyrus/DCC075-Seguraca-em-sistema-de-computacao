# Relatório — Prática de Telnet e SSH

**Disciplina:** DCC075 — Segurança em Sistemas de Computação  
**Roteiro:** `DCC075 Telnet e SSH.docx`

## 1. Objetivo

Comparar a transmissão de dados em Telnet e SSH por meio de sessões cliente-servidor e inspeção dos pacotes no Wireshark. O exercício também pede acesso por SSH, transferência com SCP e configuração de chave pública.

## 2. Ambiente e captura

- Cliente `dcc075-lab-attacker`, Ubuntu 26.04, IP `172.31.88.3`.
- Servidor `dcc075-lab-victim`, Ubuntu 26.04, IP `172.31.88.2`.
- Rede isolada `lab_dcc075lab`, `172.31.88.0/24`.
- Telnet em TCP/23, servido por `inetd`; OpenSSH em TCP/22.
- Captura feita com TShark, componente do Wireshark, na interface bridge `br-fb38b77eab37`. Filtro de captura: `host 172.31.88.2 and (tcp port 22 or tcp port 23)`.

O arquivo `evidencias/telnet-ssh.pcap` contém 426 quadros (98.242 bytes) dos fluxos entre o cliente e o servidor nas portas estudadas. O pcap foi aberto também na interface gráfica do Wireshark para inspeção dos quadros e dos cabeçalhos Ethernet, IPv4 e TCP.

## 3. Procedimento e resultados

### 3.1 Telnet

O cliente conectou a `172.31.88.2:23`, autenticou com a conta descartável preparada para o laboratório e executou `hostname` e `whoami`. O servidor respondeu com seu identificador de host e com o usuário `labuser`.

No Wireshark, o fluxo TCP 0 foi seguido em modo ASCII. O payload mostra o prompt de login, `labuser`, o prompt de senha e a senha de demonstração, seguidos pelos comandos e respostas. Isso confirma que Telnet transmite os dados da sessão sem criptografia. As credenciais são próprias deste laboratório e não devem ser reutilizadas.

### 3.2 SSH com senha

O servidor estava inicialmente configurado para não aceitar autenticação SSH por senha. Para cumprir a comparação do roteiro, essa opção foi habilitada temporariamente apenas no container vítima e a sessão interativa foi autenticada com a mesma conta de laboratório. O cliente executou `hostname` e `whoami` com sucesso.

No pcap, os banners de versão e os parâmetros de negociação SSH aparecem antes da troca de chaves. Depois das mensagens `New Keys`, o Wireshark identifica os dados como `Encrypted packet`; a senha e os comandos da sessão não aparecem em texto claro. Ao final, a configuração original foi restaurada (`PasswordAuthentication no`).

### 3.3 Chave pública e SCP

Foi criado um par RSA de 3072 bits descartável no cliente e instalada somente a chave pública na conta de laboratório com `ssh-copy-id`. O login usando a chave privada foi aceito. Em seguida, o cliente enviou por SCP o arquivo de teste `/tmp/arquivo-teste.txt`, de 41 bytes. O SHA-256 calculado no destino coincidiu com o do arquivo de origem: `2692ae4464bd4c17b0e136722b2d026fe8d216caff52577151d0accae46cdcef`.

Nenhuma chave privada foi incluída na pasta da atividade. Depois do teste, o servidor voltou à configuração SSH original e o acesso por chave foi confirmado.

## 4. Evidências

- `evidencias/telnet-ssh.pcap`: captura dos pacotes Telnet/SSH da atividade.
- `prints/01-telnet-sessao.png`: conexão Telnet, autenticação e comandos executados.
- `prints/02-ssh-scp.png`: SSH por senha e chave, cópia SCP e conferência do hash.
- `prints/03-wireshark-telnet-payload.png`: fluxo Telnet seguido em ASCII, com credenciais e comandos legíveis.
- `prints/04-wireshark-ssh-payload.png`: troca de chaves e pacotes de dados identificados como cifrados.
- `prints/05-wireshark-pacotes-e-cabecalho.png`: lista de quadros e detalhes dos cabeçalhos de um pacote TCP.

## 5. Conclusão

O exercício demonstrou a diferença central entre os protocolos: o conteúdo de Telnet pôde ser lido no payload da captura, enquanto a autenticação e os comandos SSH ficaram protegidos após a negociação de chaves. O SCP reutilizou o canal SSH cifrado e a integridade da transferência foi conferida pelo hash do arquivo. Os resultados valem para as sessões e o laboratório isolado usados nesta execução.
