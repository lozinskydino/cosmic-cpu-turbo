#!/usr/bin/python3
"""Native COSMIC panel applet; reflects the actual kernel turbo state."""
import os
import signal
import subprocess
from pathlib import Path
import gi
os.environ['GDK_BACKEND'] = 'wayland'
gi.require_version('Gtk', '3.0')
from gi.repository import Gtk, GLib

TARGET = Path('/sys/devices/system/cpu/intel_pstate/no_turbo')

class TurboApplet:
    def __init__(self):
        self.process = None
        self.window = Gtk.Window(title='Modo do processador')
        self.window.set_decorated(False)
        self.window.set_resizable(False)
        self.window.set_app_paintable(True)
        visual = self.window.get_screen().get_rgba_visual()
        if visual:
            self.window.set_visual(visual)
        css = Gtk.CssProvider()
        css.load_from_data(b'''window { background: transparent; }
button { border-radius: 9px; padding: 3px 9px; color: #fff; background: #292929; }
button.turbo { background: #245c35; }
label { font: bold 12px sans-serif; }
''')
        Gtk.StyleContext.add_provider_for_screen(self.window.get_screen(), css, Gtk.STYLE_PROVIDER_PRIORITY_APPLICATION)
        self.button = Gtk.Button(label='CPU …')
        self.button.connect('clicked', self.toggle)
        self.window.add(self.button)
        self.window.connect('destroy', lambda *_: Gtk.main_quit())
        self.window.connect('map-event', lambda *_: print('CPU applet mapped in ' + os.environ.get('COSMIC_PANEL_NAME', 'panel'), flush=True))
        self.window.show_all()
        self.refresh()
        GLib.timeout_add_seconds(2, self.refresh)
        signal.signal(signal.SIGTERM, lambda *_: GLib.idle_add(Gtk.main_quit))

    def toggle(self, *_):
        try:
            value = TARGET.read_text().strip()
            if value not in ('0', '1'):
                raise ValueError('Estado inesperado')
            self.change('normal' if value == '0' else 'turbo')
        except (OSError, ValueError) as error:
            self.button.set_tooltip_text(str(error))

    def refresh(self):
        if self.process is not None:
            return True
        try:
            value = TARGET.read_text().strip()
            if value not in ('0', '1'):
                raise ValueError('Estado inesperado')
            turbo = value == '0'
            self.button.set_label('CPU Turbo' if turbo else 'CPU Normal')
            style = self.button.get_style_context()
            (style.add_class if turbo else style.remove_class)('turbo')
            self.button.set_tooltip_text('Clique para mudar para Normal (desativar boost).' if turbo else 'Clique para mudar para Turbo (permitir boost).')
        except (OSError, ValueError) as error:
            self.button.set_label('CPU indisponível')
            self.button.set_tooltip_text(str(error))
        return True

    def change(self, mode):
        if self.process is not None:
            return
        self.button.set_sensitive(False)
        self.button.set_label('Aplicando…')
        try:
            self.process = subprocess.Popen(['/usr/bin/pkexec', '/usr/local/libexec/cpu-turbo-control', mode], stdout=subprocess.PIPE, stderr=subprocess.PIPE, text=True, close_fds=True)
            GLib.timeout_add(150, self.completed)
        except OSError as error:
            self.button.set_sensitive(True)
            self.button.set_label('CPU erro')
            self.button.set_tooltip_text(str(error))

    def completed(self):
        if self.process.poll() is None:
            return True
        _, error = self.process.communicate()
        failed = self.process.returncode != 0
        self.button.set_sensitive(True)
        self.process = None
        self.refresh()
        if failed:
            self.button.set_label('CPU erro')
            self.button.set_tooltip_text('Não aplicado: ' + (error.strip() or 'autorização cancelada'))
        return False

if __name__ == '__main__':
    if not os.environ.get('WAYLAND_SOCKET'):
        raise SystemExit('Abra pelo painel COSMIC.')
    applet = TurboApplet()
    Gtk.main()
