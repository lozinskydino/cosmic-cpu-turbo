#!/usr/bin/python3
"""One-time administrator installation, with a narrowly scoped polkit action."""
import os
import shutil
import subprocess
from pathlib import Path


def main():
    if os.geteuid() != 0:
        raise SystemExit('Execute com pkexec.')
    if not Path('/sys/devices/system/cpu/intel_pstate/no_turbo').is_file():
        raise SystemExit('Intel intel_pstate/no_turbo não disponível; instalação cancelada.')
    root = Path(__file__).resolve().parent
    helper = Path('/usr/local/libexec/cpu-turbo-control')
    helper.parent.mkdir(parents=True, exist_ok=True)
    shutil.copyfile(root/'control.py', helper)
    helper.chmod(0o755)
    os.chown(helper, 0, 0)
    policy = Path('/usr/share/polkit-1/actions/local.cpu-turbo.policy')
    policy.write_text('''<?xml version="1.0" encoding="UTF-8"?>
<!DOCTYPE policyconfig PUBLIC "-//freedesktop//DTD PolicyKit Policy Configuration 1.0//EN" "http://www.freedesktop.org/standards/PolicyKit/1/policyconfig.dtd">
<policyconfig>
 <action id="local.cpu-turbo.switch">
  <description>Alternar turbo do processador</description>
  <message>Autorize a mudança do turbo do processador</message>
  <defaults><allow_any>no</allow_any><allow_inactive>no</allow_inactive><allow_active>yes</allow_active></defaults>
  <annotate key="org.freedesktop.policykit.exec.path">/usr/local/libexec/cpu-turbo-control</annotate>
 </action>
</policyconfig>
''')
    service = Path('/etc/systemd/system/cpu-turbo-default.service')
    service.write_text('''[Unit]
Description=Enable CPU turbo by default
After=multi-user.target
ConditionPathExists=/sys/devices/system/cpu/intel_pstate/no_turbo

[Service]
Type=oneshot
ExecStart=/usr/local/libexec/cpu-turbo-control turbo

[Install]
WantedBy=graphical.target
''')
    subprocess.run(['systemctl', 'daemon-reload'], check=True)
    subprocess.run(['systemctl', 'enable', '--now', 'cpu-turbo-default.service'], check=True)
    print('Controle instalado; Turbo padrão ativado.')


if __name__ == "__main__":
    main()
