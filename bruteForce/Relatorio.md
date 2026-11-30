# Relatório — Prática de Força Bruta de Senhas

**Disciplina:** DCC075 — Segurança em Sistemas de Computação  
**Data:** 29/11/2026  
**Janela dos testes:** aproximadamente 21h39–21h48 (UTC−3)  
**Roteiro:** `DCC075_Pratica_Forca_Bruta.docx`

## 1. Objetivo

Demonstrar, em um laboratório isolado, que uma senha fraca de SSH pode ser encontrada por uma lista curta; observar os registros de falha e sucesso; e comparar o resultado depois da troca da senha, da aplicação do Fail2ban e da desativação do login por senha.

## 2. Ambiente e escopo

Os testes foram executados nos containers locais de laboratório, conectados à rede Docker interna `lab_dcc075lab` (`172.31.88.0/24`). As tentativas foram direcionadas somente ao SSH da vítima.

| Papel | Endereço | Ambiente |
|---|---|---|
| Atacante | `172.31.88.3` | Ubuntu do laboratório, Hydra 9.6 e OpenSSH client |
| Vítima | `172.31.88.2` | Ubuntu 26.04.1 LTS, OpenSSH server e Fail2ban |

O usuário `labuser` e as senhas usadas são credenciais sintéticas de laboratório. A lista continha cinco entradas: `senha`, `123456`, `qwerty`, `admin` e `labpass123`. O Hydra foi limitado a uma tarefa paralela e interrompeu a busca ao encontrar uma senha.

## 3. Procedimento e resultados

### 3.1 Senha fraca, sem Fail2ban

Foi habilitada temporariamente a autenticação por senha no SSH e definida para `labuser` a senha fraca do roteiro, `labpass123`. O Hydra percorreu a lista e encontrou a credencial na quinta tentativa. Antes do sucesso, o log da vítima registrou quatro falhas de autenticação; em seguida, registrou `Accepted password` para o mesmo usuário e IP atacante.

### 3.2 Troca por senha forte

A senha de `labuser` foi alterada para `C0rr!da-2026#Lab`, senha sintética do enunciado. A mesma lista foi executada novamente: as cinco entradas falharam e nenhuma senha válida foi encontrada.

### 3.3 Fail2ban

Foi ativada a jail SSH já configurada na vítima com `maxretry = 3`, `findtime = 600` segundos e `bantime = 600` segundos. Na repetição da lista, a vítima registrou três falhas e o Fail2ban baniu `172.31.88.3`. O Hydra terminou sem encontrar senha válida. O status da jail mostrou um IP banido.

### 3.4 Desativação do login por senha e chave SSH

Por fim, a configuração SSH ficou com `PasswordAuthentication no`, `PubkeyAuthentication yes` e `MaxAuthTries 3`. O Hydra informou que o servidor não aceita autenticação por senha. Uma chave Ed25519 de laboratório foi instalada para `labuser`; a conexão com essa chave foi aceita, demonstrando que a chave continua funcional sem login por senha.

## 4. Evidências

Os prints foram capturados diretamente das janelas do XTerm durante a execução dos comandos:

- `prints/01-hydra-senha-fraca.png` — Hydra encontra `labpass123` na quinta tentativa.
- `prints/02-hydra-senha-forte.png` — cinco senhas da lista tentadas; nenhuma encontrada.
- `prints/03-logs-ssh.png` — quatro falhas seguidas do login aceito na fase vulnerável.
- `prints/04-fail2ban-banimento.png` — três falhas e banimento do IP `172.31.88.3`.
- `prints/05-senha-desativada-chave-ssh.png` — Hydra sem autenticação por senha e login por chave bem-sucedido.

## 5. Conclusão

A senha fraca foi descoberta rapidamente porque constava na lista. A troca por uma senha forte que não estava na lista impediu a descoberta nesse teste. O Fail2ban interrompeu as tentativas após três falhas e baniu o atacante. A defesa mais forte demonstrada foi desativar autenticação por senha e usar chave SSH: o Hydra não pôde continuar a adivinhação, mas a autenticação por chave funcionou.

Os resultados descrevem somente este laboratório e esta lista curta; não representam uma avaliação de todas as senhas possíveis nem substituem MFA, monitoramento ou controles adicionais.
