# Como contribuir

Abra uma issue antes de mudanças grandes: descreva o problema, o comportamento esperado, a CPU, o driver, a distribuição e a versão do COSMIC. Não inclua senhas, tokens ou logs pessoais.

1. Faça um fork e crie uma branch para a alteração.
2. Preserve o suporte a Python 3.10+ e mantenha o auxiliar privilegiado pequeno, com caminhos e argumentos limitados.
3. Execute `python3 -m unittest discover -s tests -v` e `python3 -m compileall -q .`.
4. Para mudanças de interface, valide o clique em sessão COSMIC real. Para mudanças na instalação, valide em uma máquina de teste. Nunca use a máquina de terceiros sem autorização.
5. Atualize README e changelog quando o comportamento ou a instalação mudarem.
6. Abra um pull request com problema resolvido, alteração, validação e limitações conhecidas.

Testes não devem precisar de root nem modificar o sysfs real. Não adicione dependências de execução sem justificar. Configurações alheias, backups e arquivos pessoais devem ser preservados. Mudanças no polkit precisam explicar quem passa a receber quais permissões.

Ao contribuir, você aceita publicar sua contribuição sob a licença MIT do projeto. Não é necessário CLA.
