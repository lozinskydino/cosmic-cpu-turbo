#!/usr/bin/python3
"""Remove only this project's files; preserve backups and other applets."""
import argparse
import os
import subprocess
from pathlib import Path
from panel_config import remove_applet


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--system', action='store_true', help='Remove shared helper, policy and boot service (root).')
    args = parser.parse_args()
    if args.system:
        if os.geteuid() != 0:
            parser.error('Use pkexec para remover os componentes do sistema.')
        subprocess.run(['systemctl', 'disable', '--now', 'cpu-turbo-default.service'], check=True)
        for path in ('/etc/systemd/system/cpu-turbo-default.service',
                     '/usr/share/polkit-1/actions/local.cpu-turbo.policy',
                     '/usr/local/libexec/cpu-turbo-control'):
            Path(path).unlink(missing_ok=True)
        subprocess.run(['systemctl', 'daemon-reload'], check=True)
    else:
        if os.geteuid() == 0:
            parser.error('Execute a remoção do painel como usuário comum, sem sudo/pkexec.')
        home = Path.home()
        config = home/'.config/cosmic/com.system76.CosmicPanel.Panel/v1/plugins_wings'
        if config.exists():
            current = config.read_text()
            updated = remove_applet(current)
            if updated != current:
                tmp = config.with_name('.cpu-turbo-uninstall.tmp')
                tmp.write_text(updated)
                os.replace(tmp, config)
        for path in (home/'.local/share/applications/local.CpuTurboPanel.desktop',
                     home/'.local/lib/cpu-turbo-panel/applet.py'):
            path.unlink(missing_ok=True)
    print('Remoção concluída. Backups e estado atual do turbo preservados.')


if __name__ == '__main__':
    main()
