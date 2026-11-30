# Prática Burp Suite e DVWA

O roteiro original está em [`DCC075 - Prática Burp e DVWA.docx`](DCC075%20-%20Pr%C3%A1tica%20Burp%20e%20DVWA.docx). O relatório desta execução e as evidências ficam em [`Relatorio.md`](Relatorio.md), `prints/` e `evidencias/`. Os prints 05 a 08 documentam Intruder, Repeater e a página XSS renderizada no navegador.

Para repetir os testes, mantenha o DVWA local em `127.0.0.1:18081` e o listener do Burp em `127.0.0.1:8080`, com o Intercept desativado durante o envio automatizado. Execute:

```bash
python3 durp-DVWA/execute.py all
```

O cliente aceita `xss`, `sqli` ou `command_injection` para executar um caso específico. A execução manual das etapas Repeater/Intruder também está documentada nas capturas de tela.
