#!/usr/bin/python3
"""Install into the top COSMIC panel, preserving existing applets."""
import os
import shutil
import subprocess
from datetime import datetime
from pathlib import Path
from panel_config import add_applet


def main():
    if os.geteuid() == 0:
        raise SystemExit('Execute como usuário comum, sem sudo/pkexec.')
    root = Path(__file__).resolve().parent
    home = Path.home()
    target = home/'.local/lib/cpu-turbo-panel'
    config = home/'.config/cosmic/com.system76.CosmicPanel.Panel/v1/plugins_wings'
    current = config.read_text()
    updated = add_applet(current)
    if not Path('/usr/local/libexec/cpu-turbo-control').is_file():
        raise SystemExit('Instale primeiro o controle com install-system.py.')
    target.mkdir(parents=True, exist_ok=True)
    shutil.copy2(root/'applet.py', target/'applet.py')
    desktop = home/'.local/share/applications/local.CpuTurboPanel.desktop'
    desktop.parent.mkdir(parents=True, exist_ok=True)
    desktop.write_text(f'''[Desktop Entry]
Type=Application
Name=Modo do processador
Comment=Alternar entre Turbo e Normal na barra superior
Exec=/usr/bin/python3 "{target}/applet.py"
Icon=processor
Terminal=false
NoDisplay=true
Categories=System;COSMIC;
X-CosmicApplet=true
''')
    subprocess.run(['desktop-file-validate', str(desktop)], check=True)
    if updated != current:
        backups = target/'backups'
        backups.mkdir(exist_ok=True)
        shutil.copy2(config, backups/('plugins_wings-' + datetime.now().strftime('%Y%m%d-%H%M%S') + '.ron'))
        tmp = config.with_name('.cpu-turbo-install.tmp')
        tmp.write_text(updated)
        os.replace(tmp, config)
    print('Seletor instalado na barra superior COSMIC.')


if __name__ == "__main__":
    main()
