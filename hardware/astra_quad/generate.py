"""Generate an isolated KiCad 10 quad study from the Rev 2 flight schematic."""
import argparse
import re
import shutil
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
SOURCE = ROOT / "astra_flight"


def edit(name, data):
    # KiCad 10 serializes each top-level item with one leading tab.
    items = re.split(r'(?=^\t\()', data, flags=re.M)
    remove = set()
    if name == "astra":
        remove = {i for i, item in enumerate(items)
                  if 'flight_camera.kicad_sch' in item or item.startswith('\t(text "LAN8720A')}
        assert len(remove) == 2
        data = ''.join(item for i, item in enumerate(items) if i not in remove)
        return (data.replace('Astra flight computer, revision 2', 'Astra quad, Option B study')
                .replace('RMII to the camera port', 'Camera RMII unused')
                .replace('2 x GH 2-pin, data and 28 V', '1 x GH 2-pin, data and 28 V')
                .replace('Air data = switch port 3', 'Port 3 unused'))
    if name == "flight_ports_podl":
        for i, item in enumerate(items):
            if not re.match(r'^\t\((rectangle|text|junction|wire|label|global_label|symbol|sheet)\b', item):
                continue
            ys = [float(y) for y in re.findall(r'\((?:at|start|end|xy) [\d.]+ ([\d.]+)', item)]
            if not ys or min(ys) < 140 <= max(ys):
                raise ValueError("Review PoDL sheet geometry before regenerating")
            if min(ys) >= 140:
                remove.add(i)
        result = ''.join(item for i, item in enumerate(items) if i not in remove)
        assert 'Air data' not in result and 'Radio line' in result
        return result
    if name in ('flight_mcu', 'flight_switch'):
        count = 0
        for i, item in enumerate(items):
            if not re.match(r'^\t\(global_label "(CAM_|AIR_DATA_|T3_)', item):
                continue
            pos = re.search(r'\(at ([\d.]+ [\d.]+)', item)[1]
            wires = [(j, re.findall(r'\(xy ([\d.]+ [\d.]+)\)', w))
                     for j, w in enumerate(items) if w.startswith('\t(wire\n') and f'(xy {pos})' in w]
            (j, ends), = wires
            ends.remove(pos)
            pin, = ends
            uid = re.search(r'\(uuid "[^"]+"\)', item)[0]
            items[i] = f'\t(no_connect\n\t\t(at {pin})\n\t\t{uid}\n\t)\n'
            remove.add(j)
            count += 1
        assert count == (6 if name == 'flight_mcu' else 9)
    return ''.join(item for i, item in enumerate(items) if i not in remove)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('output', type=Path, help='New directory outside the repository')
    out = parser.parse_args().output.resolve()
    if out.is_relative_to(ROOT.parent):
        parser.error('Choose an output folder outside this repository')
    out.mkdir(parents=True, exist_ok=False)
    dest = out / 'astra_flight'
    dest.mkdir()
    (out / 'blocks').mkdir()
    for name in ('podl_source', 'podl_line'):
        shutil.copy(ROOT / 'blocks' / (name + '.kicad_sch'), out / 'blocks')
    for name in ('astra', 'flight_mcu', 'flight_switch', 'flight_starter', 'flight_power',
                 'flight_sensors', 'flight_ports_esc', 'flight_ports_podl'):
        src = SOURCE / (name + '.kicad_sch')
        (dest / src.name).write_text(edit(name, src.read_text()))
    for name in ('astra.kicad_pro', 'fp-lib-table', 'sym-lib-table', 'astra_flight.kicad_sym'):
        if (SOURCE / name).exists():
            shutil.copy(SOURCE / name, dest)
    for name in ('Astra_Flight.pretty', 'astra_parts_library'):
        if (SOURCE / name).exists():
            shutil.copytree(SOURCE / name, dest / name)
    print(dest / 'astra.kicad_sch')


if __name__ == '__main__':
    main()
