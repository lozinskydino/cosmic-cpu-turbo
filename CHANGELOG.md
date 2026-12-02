# Changelog

## 0.1.0 — 2026-12-02

- Applet GTK integrado à barra superior COSMIC.
- Alternância direta entre Turbo e Normal com estado real do kernel.
- Controle limitado a Intel `intel_pstate/no_turbo`.
- Serviço systemd para permitir Turbo na inicialização gráfica.
- Política polkit restrita ao auxiliar e a sessões locais ativas.
- Instalação em duas etapas, backups e remoção que preserva outros applets.
- Testes sem root e CI para Python 3.10, 3.12 e 3.13.

Limitações: compatibilidade inicial com a configuração padrão do COSMIC; sem suporte a AMD ou outros desktops. Inicialização do serviço validada sem teste de reinicialização do computador.
