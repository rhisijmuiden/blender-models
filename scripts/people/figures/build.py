"""Builds the clothed, rigged figures of the people collection, with textures and a picture.
pip install bpy==5.3.1 numpy scipy pillow ; python build.py <mpfb2 data dir> [model ...]      data dir: see README.md
python build.py --pack <assets dir> [model ...]      only packs figures that are already built"""
import sys, os, json, subprocess
HERE = os.path.dirname(os.path.abspath(__file__)); ROOT = os.path.join(HERE, '..', '..', '..'); sys.path.insert(0, os.path.join(HERE, '..', '..', 'shared'))
import glb, preview
BASE = ' Body shape based on the CC0 base mesh of MakeHuman.'
DEAD = 'Animations: attack, chase, crawl, die, hit, idle, limp, walk.'; ALIVE = 'The Weapon is a separate object in the right hand. Animations: aim, die, down_call, down_idle, hit, idle, idle_sit, look_around, run, shoot, walk.'
# name: source file, title, description, tags
MODELS = {
    'zombie-plaid-shirt': ('zombie_a', 'Zombie, plaid shirt', 'Walking dead man in a torn plaid shirt and jeans, with a skeleton. ' + DEAD, ['zombie', 'rigged', 'animated', 'post-apocalyptic']),
    'zombie-long-hair': ('zombie_b', 'Zombie, long hair', 'Walking dead woman with long hair, a torn shirt and one shoe, with a skeleton. ' + DEAD, ['zombie', 'rigged', 'animated', 'post-apocalyptic']),
    'zombie-beanie': ('zombie_c', 'Zombie, beanie', 'Walking dead man in a beanie and a torn green jacket, with a skeleton. ' + DEAD, ['zombie', 'rigged', 'animated', 'post-apocalyptic']),
    'guard-beanie': ('guard_a', 'Guard, beanie', 'Masked guard in dark clothes with a beanie, chest pouches and a carbine, with a skeleton. ' + ALIVE, ['person', 'rigged', 'animated', 'guard', 'post-apocalyptic']),
    'guard-hood': ('guard_b', 'Guard, hood', 'Masked guard in a brown hooded jacket with chest pouches, a backpack and a carbine, with a skeleton. ' + ALIVE, ['person', 'rigged', 'animated', 'guard', 'post-apocalyptic']),
    'survivor-woman': ('survivor_a', 'Survivor, woman', 'Woman in a knitted sweater, padded vest and jeans with a carbine, with a skeleton. ' + ALIVE, ['person', 'rigged', 'animated', 'survivor', 'post-apocalyptic']),
    'survivor-man': ('survivor_b', 'Survivor, man', 'Grey-haired man in a long coat and plaid shirt with a carbine, with a skeleton. ' + ALIVE, ['person', 'rigged', 'animated', 'survivor', 'post-apocalyptic']),
    'gloved-hands': ('arms', 'Gloved hands', 'Two gloved hands with forearms for a first-person view, HandL and HandR, holding a rifle. Morph targets: open, pinch.', ['person', 'hands', 'first-person']),
}


def sources(data, keys):
    def run(script, *a): subprocess.run([sys.executable, os.path.join(HERE, script), *a], check=True)
    os.makedirs(os.path.join(HERE, 'build'), exist_ok=True); f = [MODELS[k][0] for k in keys]
    z = [n[-1] for n in f if n.startswith('zombie')]; p = [n for n in f if n.startswith(('guard', 'survivor'))]
    if z: run('zombies.py', data, *z); run('pack_zombies.py', *z)
    if p: run('people.py', data, *[n[0] + n[-1] for n in p]); run('pack_people.py', *p); run('carbine.py', '1024', *p)
    if 'arms' in f: run('hands.py', data)


def pack(assets, key):
    n, title, text, tags = MODELS[key]; g = glb.Glb(os.path.join(assets, 'models', n + '.glb')); T = lambda *p: os.path.join(assets, 'textures', *p); sub = {'zombie': 'zombie', 'arms': 'arms'}.get(n.split('_')[0], 'people')
    for i, m in enumerate(g.j['materials']):
        if m['name'] == 'gun':
            B = lambda f: open(T('people', f), 'rb').read(); o = g.image('gun_orm', B('gun_orm.jpg')); x = glb.pbr(g, g.image('gun_albedo', B('gun_albedo.jpg')), o, g.image('gun_normal', B('gun_normal.png')), metal=1., occlusionTexture=glb.tx(o))
        else:
            a, b = glb.nr(g, n, T(sub, n + '_nr.png')); al = glb.rd(T(sub, n + '_albedo.png')); mask = al.shape[2] == 4 and n != 'arms'
            x = glb.pbr(g, g.image(n + '_albedo', al if mask else al[..., :3], 'PNG' if mask else 'JPEG', 94), b, a, ns=1.15 if sub == 'zombie' else 1., **(dict(alphaMode='MASK', alphaCutoff=.45) if mask else {}), **({} if n == 'arms' else dict(doubleSided=True)))
        x['name'] = {'gun': 'Weapon', 'arms': 'Gloves'}.get(m['name'], 'Figure'); g.j['materials'][i] = x
    # the figures look along -Z, here the front is +Z; the hands also go to the floor and the middle
    top = dict(name='Hands' if n == 'arms' else 'Figure', children=g.j['scenes'][0]['nodes'], rotation=[0, 1, 0, 0])
    if n == 'arms':
        A = [g.j['accessors'][q['attributes']['POSITION']] for m in g.j['meshes'] for q in m['primitives']]; lo = [min(a['min'][i] for a in A) for i in range(3)]; hi = [max(a['max'][i] for a in A) for i in range(3)]; top['translation'] = [(lo[0] + hi[0]) / 2, -lo[1], (lo[2] + hi[2]) / 2]
    g.j['nodes'].append(top); g.j['scenes'][0]['nodes'] = [len(g.j['nodes']) - 1]
    out = os.path.join(ROOT, 'models', 'people', key); os.makedirs(out, exist_ok=True); f = os.path.join(out, key + '.glb'); g.save(f)
    with open(os.path.join(out, 'model.json'), 'w') as h: json.dump(dict(name=title, description=text + BASE, tags=tags, project='Quiet Ridge', script='scripts/people/figures/build.py'), h, indent=2); h.write('\n')
    preview.render(f, os.path.join(out, key + '.png'), yaw=25, pitch=8, threads=int(os.environ.get('THREADS', 0))); print('BUILT', key, os.path.getsize(f) >> 10, 'KB', flush=True)


if __name__ == '__main__':
    a = sys.argv[1:]; only = a[0] == '--pack'; a = a[only:]; keys = a[1:] or list(MODELS); assets = a[0] if only else os.path.join(HERE, 'build', 'assets')
    if not only: sources(os.path.abspath(a[0]), keys)
    for k in keys: pack(assets, k)
