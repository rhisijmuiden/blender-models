"""Makes the models: blender -b -P build.py -- [keys] [--out folder] [--icons folder] [--no-icons] [--shots folder]

No keys = all. A key may end in * (kit_*). --shots also writes larger pictures to check the work.
Results go to the folder out next to this file; copy them to models/<collection>/<model>/ with the name from catalog.py.
"""
import fnmatch, importlib, os, shutil, sys, time
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import bpy
import kit, render
from catalog import ITEMS

HERE = os.path.dirname(os.path.abspath(__file__)); ASSETS = os.path.join(HERE, 'out')


def main():
    args = sys.argv[sys.argv.index('--') + 1:] if '--' in sys.argv else []; opt = {}; keys = []
    while args:
        a = args.pop(0)
        if a == '--no-icons':
            opt['icons'] = None
        elif a.startswith('--'):
            opt[a[2:]] = os.path.abspath(args.pop(0))
        else:
            keys.append(a)
    todo = [k for k in ITEMS if not keys or any(fnmatch.fnmatch(k, q) for q in keys)]
    out = opt.get('out') or os.path.normpath(os.path.join(ASSETS, 'models', 'made')); icons = opt.get('icons', os.path.normpath(os.path.join(ASSETS, 'icons')))
    for k in todo:
        t = time.time(); it = ITEMS[k]; fn = getattr(importlib.import_module(it['script'][:-3]), 'make_' + k)
        kit.reset(); m = kit.Model(k); fn(m); objs = m.build(); m.export(os.path.join(out, k + '.glb'))
        if icons and it.get('icon'):
            os.makedirs(icons, exist_ok=True); render.icon(os.path.join(icons, it['icon'] + '.png'), objs, it.get('view', (32, 28)))
            if it.get('icon2'):
                shutil.copyfile(os.path.join(icons, it['icon'] + '.png'), os.path.join(icons, it['icon2'] + '.png'))
            if opt.get('shots'):
                for o in [o for o in bpy.data.objects if o.type in ('LIGHT', 'CAMERA')]:
                    bpy.data.objects.remove(o)
        if opt.get('shots'):
            os.makedirs(opt['shots'], exist_ok=True); render.shots(opt['shots'], k, objs, it.get('view', (32, 28)), it.get('close'))
        lo, hi = render.bounds(objs)
        print('MADE %-16s %6d tris  %.2f x %.2f x %.2f m  %.1f MB  %.0fs' % (k, m.tris(), *(hi - lo), os.path.getsize(os.path.join(out, k + '.glb')) / 1e6, time.time() - t), flush=True)
    if opt.get('shots') and todo:
        render.sheet(os.path.join(opt['shots'], 'sheet_' + (keys[0].strip('*_') if keys else 'all') + '.jpg'), [os.path.join(opt['shots'], k + '_' + q + '.png') for k in todo for q in 'abc'], 3)


try:
    main()
except Exception:
    import traceback; traceback.print_exc(); sys.stdout.flush(); os._exit(1)
