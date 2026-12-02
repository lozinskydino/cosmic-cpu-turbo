# COSMIC CPU Turbo

[![Tests](https://github.com/lozinskydino/cosmic-cpu-turbo/actions/workflows/ci.yml/badge.svg)](https://github.com/lozinskydino/cosmic-cpu-turbo/actions/workflows/ci.yml)
[![License: MIT](https://img.shields.io/badge/License-MIT-blue.svg)](LICENSE)

Alterne o Intel Turbo Boost diretamente na barra superior do **COSMIC**, com um clique e indicação do estado real do processador.

**CPU Turbo**: clique para desativar o boost. **CPU Normal**: clique para permitir o boost novamente. Não há menu intermediário.

> Este projeto é comunitário, independente da System76 e da Intel. A versão inicial foi usada em Pop!_OS 26.04 com COSMIC e `intel_pstate`. Não é um applet genérico para todo Linux.

## Conteúdo

- [Como funciona](#como-funciona)
- [Compatibilidade e dependências](#compatibilidade-e-dependências)
- [Instalação](#instalação)
- [Uso e padrão ao ligar](#uso-e-padrão-ao-ligar)
- [Atualização](#atualização)
- [Desinstalação](#desinstalação)
- [Solução de problemas](#solução-de-problemas)
- [Arquitetura e segurança](#arquitetura-e-segurança)
- [Desenvolvimento e testes](#desenvolvimento-e-testes)
- [Contribuição e licença](#contribuição-e-licença)

## Como funciona

O applet lê `/sys/devices/system/cpu/intel_pstate/no_turbo` a cada dois segundos:

| Indicador | Valor no kernel | Comportamento |
| --- | --- | --- |
| CPU Turbo | `0` | Turbo Boost permitido |
| CPU Normal | `1` | Turbo Boost desativado |
| Aplicando… | alteração em andamento | Botão temporariamente desabilitado |
| CPU indisponível | leitura falhou | Detalhes na dica do botão |
| CPU erro | alteração falhou ou foi cancelada | Detalhes na dica do botão |

**Permitir turbo não fixa a frequência no máximo.** O processador continua respeitando carga, temperatura, firmware e limites elétricos. O applet não faz overclock, não altera voltagem, governor ou limites térmicos e não troca o perfil de energia do sistema. Um perfil de energia ou outra ferramenta pode alterar esse mesmo controle; o indicador acompanha o valor efetivo.

A instalação também habilita um serviço systemd que permite Turbo durante a inicialização gráfica. A escolha **Normal não persiste após reiniciar**, enquanto esse serviço estiver habilitado.

## Compatibilidade e dependências

Requisitos:

- Linux com desktop **COSMIC**, painel superior habilitado e sessão Wayland.
- CPU Intel usando `intel_pstate`, com o arquivo `no_turbo` disponível.
- Python **3.10+**, PyGObject e GTK **3**.
- systemd, polkit (`pkexec`) e agente de autenticação ativo.
- `desktop-file-validate` para validar o registro do applet.
- Configuração COSMIC padrão em `~/.config/cosmic/`, com o applet de bateria no painel superior.

O instalador conserva os applets existentes e recusa formatos de configuração que não reconhece. Ainda não há suporte a AMD, GNOME, KDE, X11, caminhos XDG personalizados ou painéis muito personalizados. Estar em outra distribuição com COSMIC não garante compatibilidade; contribuições com testes são bem-vindas.

Em Pop!_OS / distribuições baseadas em Ubuntu:

```sh
sudo apt update
sudo apt install git python3 python3-gi gir1.2-gtk-3.0 desktop-file-utils pkexec
```

O desktop COSMIC e seu agente polkit devem estar previamente instalados. Não é necessário Node.js, npm, pnpm, pip ou ambiente virtual.

Confira o suporte antes de instalar:

```sh
cat /sys/devices/system/cpu/cpufreq/policy0/scaling_driver
cat /sys/devices/system/cpu/intel_pstate/no_turbo
/usr/bin/python3 -c "import gi; gi.require_version('Gtk', '3.0'); from gi.repository import Gtk; print(Gtk.MAJOR_VERSION)"
```

O driver esperado é `intel_pstate`; `no_turbo` deve retornar `0` ou `1`.

## Instalação

Execute os comandos em um terminal da sua sessão COSMIC:

```sh
git clone https://github.com/lozinskydino/cosmic-cpu-turbo.git
cd cosmic-cpu-turbo

# Opcional: conferir o código e executar testes antes da instalação.
/usr/bin/python3 -m unittest discover -s tests -v

# 1. Instala o controle restrito, a política polkit e o padrão Turbo ao ligar.
pkexec /usr/bin/python3 "$(pwd)/install-system.py"

# 2. Instala o applet para o seu usuário. Não use sudo/pkexec nesta etapa.
/usr/bin/python3 install-panel.py
```

A primeira etapa solicita autenticação administrativa e **ativa Turbo imediatamente**. Leia os scripts antes de conceder privilégios. A segunda etapa adiciona **CPU Turbo** ao lado da bateria. Em configurações com múltiplos monitores, o COSMIC pode criar uma instância por painel; todas refletem o mesmo estado global do processador.

O painel normalmente identifica a alteração automaticamente. Se o botão não aparecer, encerre e inicie a sessão COSMIC, depois de salvar seu trabalho. Executar `applet.py` diretamente no terminal não funciona: o applet precisa do socket Wayland fornecido pelo painel.

### Arquivos instalados

| Caminho | Finalidade |
| --- | --- |
| `~/.local/lib/cpu-turbo-panel/applet.py` | Interface, sem privilégios administrativos |
| `~/.local/share/applications/local.CpuTurboPanel.desktop` | Registro do applet no COSMIC |
| `~/.config/cosmic/com.system76.CosmicPanel.Panel/v1/plugins_wings` | Lista de applets, atualizada preservando os demais |
| `~/.local/lib/cpu-turbo-panel/backups/` | Cópias da configuração anterior à alteração |
| `/usr/local/libexec/cpu-turbo-control` | Auxiliar root que aceita somente `turbo` ou `normal` |
| `/usr/share/polkit-1/actions/local.cpu-turbo.policy` | Autorização restrita ao auxiliar |
| `/etc/systemd/system/cpu-turbo-default.service` | Ativa Turbo na inicialização gráfica |

## Uso e padrão ao ligar

- Clique em **CPU Turbo** para mudar para Normal.
- Clique em **CPU Normal** para voltar ao Turbo.
- Passe o mouse sobre o botão para consultar a ação ou erro.
- O estado vale para o computador inteiro, inclusive outros usuários.

Para conferir pelo terminal:

```sh
cat /sys/devices/system/cpu/intel_pstate/no_turbo
systemctl is-enabled cpu-turbo-default.service
systemctl status cpu-turbo-default.service --no-pager
```

O serviço é `oneshot`: ficar **inactive (dead)** após uma execução bem-sucedida é esperado. Confira `Result=success`:

```sh
systemctl show cpu-turbo-default.service -p Result -p ExecMainStatus
```

Para parar de impor Turbo nas próximas inicializações, mantendo o seletor funcionando:

```sh
sudo systemctl disable cpu-turbo-default.service
```

Isso não muda o estado atual nem garante o estado que firmware ou outros serviços escolherão no próximo boot. Para reativar o padrão e aplicar Turbo agora:

```sh
sudo systemctl enable --now cpu-turbo-default.service
```

## Atualização

Na pasta do clone:

```sh
git pull --ff-only
pkexec /usr/bin/python3 "$(pwd)/install-system.py"
/usr/bin/python3 install-panel.py
```

A atualização do sistema reabilita o padrão Turbo. Processos do applet já abertos continuam usando o código anterior até reiniciarem; salvar o trabalho e sair/entrar na sessão garante o carregamento da nova versão. Não é necessário remover outros applets ou restaurar backups.

## Desinstalação

Na pasta do clone, primeiro remova o applet do seu usuário, depois os componentes compartilhados:

```sh
/usr/bin/python3 uninstall.py
pkexec /usr/bin/python3 "$(pwd)/uninstall.py" --system
```

A remoção preserva os outros applets, os backups, o clone e o estado atual do turbo. Não restaura uma cópia antiga sobre a configuração atual. Se outras contas usarem o applet, remova-o dessas contas antes de remover o auxiliar compartilhado. Não há necessidade de apagar o diretório de backups.

Se o clone tiver sido apagado, clone o projeto novamente para usar os scripts. Se a configuração foi editada manualmente e o removedor recusar o formato, remova **Modo do processador** nas configurações de applets do COSMIC e execute a remoção novamente.

## Solução de problemas

### O applet não apareceu

Confirme que a segunda etapa foi executada como usuário comum, em uma sessão COSMIC, e que a configuração do painel contém `local.CpuTurboPanel`. O instalador exige a configuração padrão com o applet de bateria. Se a instalação terminou sem erros, saia e entre na sessão para recarregar o painel.

### O clique mostra erro ou não muda o modo

Confira o arquivo `no_turbo`, as permissões do auxiliar e a instalação do polkit:

```sh
stat -c '%U %a %n' /usr/local/libexec/cpu-turbo-control
pkexec /usr/local/libexec/cpu-turbo-control normal
cat /sys/devices/system/cpu/intel_pstate/no_turbo
pkexec /usr/local/libexec/cpu-turbo-control turbo
```

O auxiliar deve pertencer a `root`, modo `755`. O último comando restaura Turbo. Não use `chmod 777`, regras sudo genéricas ou mudança de permissões do sysfs como solução. Sessões remotas/inativas não recebem autorização automática.

### O modo muda sozinho

Outras ferramentas de energia, o firmware ou uma retomada de suspensão podem influenciar o controle. O projeto aplica o padrão na inicialização gráfica; não reaplica Turbo continuamente nem na retomada. Verifique quais serviços estão alterando os perfis de energia.

### Logs

```sh
journalctl -u cpu-turbo-default.service -b --no-pager
journalctl --user -b --no-pager | grep -iE 'cpu-turbo|CpuTurboPanel'
```

A disponibilidade dos logs do applet depende de como a sessão COSMIC captura a saída. Remova dados pessoais antes de anexar logs a uma issue.

## Arquitetura e segurança

`applet.py` roda como usuário comum. Ao clicar, lê o estado atual e executa `pkexec /usr/local/libexec/cpu-turbo-control normal|turbo`. O auxiliar valida o argumento e a identidade root, escreve somente no caminho fixo `intel_pstate/no_turbo` e confirma a leitura.

A política permite a execução desse auxiliar **sem nova senha para qualquer usuário de sessão local ativa**. Sessões inativas ou sem sessão local não são autorizadas por essa política. A permissão é compartilhada no computador, não limitada ao usuário que instalou. A interface não precisa ser root; não há serviço próprio em rede, telemetria ou armazenamento de credenciais.

Os instaladores administrativos executam código do clone com privilégios. Revise o código e use uma cópia confiável. O helper instalado não deve ser substituível por usuários comuns. Consulte [SECURITY.md](SECURITY.md) para relatar vulnerabilidades.

## Desenvolvimento e testes

```sh
/usr/bin/python3 -m unittest discover -s tests -v
/usr/bin/python3 -m compileall -q .
```

Os testes não precisam de root, GTK ou sessão gráfica e não alteram o processador. Usam arquivos temporários e simulações para validar os argumentos, a leitura após escrita, a preservação de applets, a instalação repetida, a remoção e os arquivos de serviço/política gerados.

O GitHub Actions executa esses testes em Python 3.10, 3.12 e 3.13. Isso **não substitui testes reais do painel**. Antes de enviar mudanças na interface, teste em COSMIC: clique Turbo → Normal → Turbo, confirme o texto e o arquivo do kernel, teste cancelamento/erro de autorização e, se alterar o serviço, teste reinicialização. A persistência após reboot não foi verificada na validação inicial; o serviço foi habilitado e executado com sucesso.

Principais arquivos:

- `applet.py`: interface GTK e alternância assíncrona.
- `control.py`: auxiliar privilegiado mínimo.
- `panel_config.py`: transformação conservadora da configuração COSMIC.
- `install-system.py`, `install-panel.py`: instalação em duas etapas.
- `uninstall.py`: remoção do usuário ou do sistema.
- `tests/`: testes sem privilégios.

## Contribuição e licença

Leia [CONTRIBUTING.md](CONTRIBUTING.md), [CODE_OF_CONDUCT.md](CODE_OF_CONDUCT.md) e [CHANGELOG.md](CHANGELOG.md). Bugs e propostas podem ser enviados pelas issues; melhorias, por pull requests. Não há garantia de prazo de suporte.

Licença [MIT](LICENSE). Copyright © 2026 lozinskydino e contribuidores.
