"""Small, conservative transformations of COSMIC panel configuration."""
APPLET = 'local.CpuTurboPanel'
LINE = f'    "{APPLET}",\n'


def add_applet(current):
    if f'"{APPLET}"' in current:
        return current
    marker = '"com.system76.CosmicAppletBattery",'
    if current.count(marker) != 1 or not current.strip().startswith('Some((['):
        raise ValueError('Formato do painel não suportado; configuração preservada.')
    return current.replace(marker, marker + '\n' + LINE.rstrip('\n'))


def remove_applet(current):
    if f'"{APPLET}"' not in current:
        return current
    if current.count(LINE) != 1:
        raise ValueError('Entrada modificada manualmente; remova local.CpuTurboPanel nas configurações do COSMIC.')
    return current.replace(LINE, '')
