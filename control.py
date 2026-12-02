#!/usr/bin/python3
"""Privileged, bounded Intel turbo switch. Install root-owned."""
import os
import sys
from pathlib import Path

TARGET = Path('/sys/devices/system/cpu/intel_pstate/no_turbo')

def main():
    if len(sys.argv) != 2 or sys.argv[1] not in ('turbo', 'normal'):
        raise SystemExit('Uso: cpu-turbo-control turbo|normal')
    if os.geteuid() != 0:
        raise SystemExit('Este controle exige autorização do sistema.')
    expected = '0' if sys.argv[1] == 'turbo' else '1'
    TARGET.write_text(expected + '\n')
    if TARGET.read_text().strip() != expected:
        raise SystemExit('O processador não confirmou a alteração.')

if __name__ == '__main__':
    main()
