"""Compare the generated quad study with the source using KiCad 10."""
import subprocess
import tempfile
import xml.etree.ElementTree as ET
from pathlib import Path

from generate import SOURCE


def export(path, target):
    subprocess.run(['kicad-cli', 'sch', 'export', 'netlist', '--format', 'kicadxml',
                    '-o', str(target), str(path)], check=True)
    return ET.parse(target)


def parts(tree):
    return {c.get('ref'): (c.findtext('value'), c.findtext('footprint'))
            for c in tree.findall('.//comp')}


def nets(tree, keep):
    result = set()
    for net in tree.findall('.//net'):
        pins = frozenset((p.get('ref'), p.get('pin')) for p in net.findall('node')
                         if p.get('ref') in keep)
        if len(pins) > 1:
            result.add(pins)
    return result


def verify(tmp):
    import sys
    quad = tmp / 'quad'
    subprocess.run([sys.executable, str(Path(__file__).with_name('generate.py')), str(quad)],
                   check=True)
    root = quad / 'astra_flight' / 'astra.kicad_sch'
    before = export(SOURCE / root.name, tmp / 'before.xml')
    after = export(root, tmp / 'after.xml')
    old, new = parts(before), parts(after)
    removed = set(old) - set(new)
    if len(old) != 331 or len(new) != 277 or not {'J7', 'J42', 'U50', 'U601'} <= removed:
        raise ValueError('Unexpected component inventory. Review source revision.')
    if not {'J6', 'J40', 'J41', 'U10', 'U20'} <= new.keys() or not new.items() <= old.items():
        raise ValueError('Unexpected component changes')
    if nets(before, new) != nets(after, new):
        raise ValueError('Retained multi-pin connectivity changed')
    subprocess.run(['kicad-cli', 'sch', 'erc', '--severity-error', '--exit-code-violations',
                    '-o', str(tmp / 'erc.rpt'), str(root)], check=True)
    print('331 -> 277 components. Retained multi-pin nets match.')


if __name__ == '__main__':
    with tempfile.TemporaryDirectory() as directory:
        verify(Path(directory))
