# Segurança

A versão inicial é experimental. Correções serão aplicadas na branch `main`; não há compromisso de suporte a versões antigas nem prazo garantido de resposta.

## Relato de vulnerabilidades

Não publique exploração detalhada, credenciais ou dados pessoais em issues abertas. Na aba **Security** do repositório, use **Report a vulnerability**, quando disponível. Se o canal privado não estiver habilitado, abra uma issue apenas solicitando um canal privado, sem detalhes sensíveis, e aguarde orientação do mantenedor.

Informe versão/commit, ambiente, impacto, pré-condições e reprodução mínima pelo canal privado combinado.

## Modelo de permissões

- A interface não roda como root.
- O auxiliar root só aceita `turbo` e `normal` e escreve em um caminho sysfs fixo.
- A política polkit permite esse auxiliar a qualquer usuário local com sessão ativa, sem senha adicional.
- A instalação do sistema executa os scripts do clone como root; use apenas código revisado e confiável.
- Não torne o auxiliar ou seus diretórios graváveis por usuários comuns.
- Não amplie a regra para shells, interpretadores ou comandos arbitrários.

Turbo continua limitado pelas proteções do hardware. O projeto não garante temperaturas, desempenho nem economia de bateria em um equipamento específico.
