"""Builds the cooling, power and network machines of a data hall, complete with their close-up parts.

    blender -b --factory-startup -P scripts/server-room/machines.py -- crah-cooling-unit spine-switch-rack
    (no names: all of them)

cooling.py, power.py, infra.py and backbone.py hold the machines, details.py the small parts that go on top. Datacenter
Architect draws those two apart; here they are joined into one model. Also writes the picture and model.json.
"""
import json, os, sys
HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(os.path.dirname(HERE))
sys.path[:0] = [HERE, os.path.join(ROOT, 'scripts', 'shared')]
WANT = sys.argv[sys.argv.index('--') + 1:] if '--' in sys.argv else []
import tempfile
sys.argv = [sys.argv[0], tempfile.mkdtemp()]                 # the scripts take their output folder from the last argument
import kit, cooling, power, infra, backbone, details, preview

MODELS = {   # name: (function, module, title, description, tags, yaw of the picture)
    'crah-cooling-unit': ('crah', cooling, 'CRAH cooling unit', 'Computer room air handler with filter doors, touch screen, main switch and a pressure gauge over the filters.', ['cooling', 'indoor'], 35),
    'air-cooled-chiller': ('chiller', cooling, 'Air-cooled chiller', 'Outdoor chiller with V-shaped coils, roof fans, copper refrigerant lines with filter driers and chilled-water connections.', ['cooling', 'outdoor'], -35),
    'dry-cooler': ('dry_cooler', cooling, 'Dry cooler', 'Outdoor dry cooler on legs with a row of fans and the copper bends of its coil.', ['cooling', 'outdoor'], 35),
    'cooling-tower': ('cooling_tower', cooling, 'Cooling tower', 'Evaporative cooling tower with louvres, fan stack, railing, caged ladder and an access door.', ['cooling', 'outdoor'], 35),
    'coolant-distribution-unit': ('cdu', cooling, 'Coolant distribution unit', 'CDU for liquid-cooled racks with pump doors, gauges and primary and secondary pipe stubs.', ['cooling', 'liquid', 'indoor'], 35),
    'cast-resin-transformer': ('transformer', power, 'Cast-resin transformer', 'Dry transformer with three resin coils in a mesh enclosure.', ['power', 'high voltage'], 35),
    'main-switchboard': ('switchgear', power, 'Main switchboard', 'Low-voltage switchboard with a main breaker, feeder breakers, meters, a mimic diagram and a lockout padlock.', ['power'], 30),
    'modular-ups': ('ups', power, 'Modular UPS', 'Uninterruptible power supply with a touch screen and hot-swap power modules.', ['power', 'ups'], 30),
    'battery-rack-lead-acid': ('battery', power, 'Lead-acid battery rack', 'Open rack with numbered lead-acid battery blocks, links and a leak rope.', ['power', 'battery'], 35),
    'battery-rack-lithium-ion': ('battery_li', power, 'Lithium-ion battery rack', 'Cabinet with twelve numbered lithium-ion modules, status lights and daisy-chained power cables.', ['power', 'battery'], 25),
    'power-distribution-unit': ('pdu', infra, 'Power distribution unit', 'Floor-standing PDU with a meter and four rows of numbered circuit breakers.', ['power'], 25),
    'core-router-rack': ('core_router', infra, 'Core router rack', 'Cabinet with a chassis router, line cards, transceivers with pull tabs and fibre patching.', ['network', 'fibre', 'rack'], 25),
    'spine-switch-rack': ('spine', infra, 'Spine switch rack', 'Cabinet with spine switches, transceivers and coloured fibre patching.', ['network', 'fibre', 'rack'], 25),
    'optical-distribution-frame': ('odf', infra, 'Optical distribution frame', 'Cabinet with fibre patch panels, coloured adapters and labelled trays.', ['network', 'fibre', 'rack'], 25),
    'dwdm-cabinet': ('dwdm', backbone, 'DWDM cabinet', 'Long-distance fibre cabinet with transponder cards, multiplexers, amplifiers and rectifiers.', ['network', 'fibre', 'rack'], 25),
}


def build(name):
    func, module, title, about, tags, yaw = MODELS[name]
    parts = []
    collect = lambda path, objs, keep_separate=(): parts.extend(objs)
    keep = module.save, details.save, details.reset
    module.save = details.save = collect
    getattr(module, func)()
    details.reset = lambda: None                              # the small parts are added to the machine in the scene
    getattr(details, func)()
    module.save, details.save, details.reset = keep
    moving = sorted({o.name for o in parts if o.name.startswith('Fan')})
    folder = os.path.join(ROOT, 'models', 'server-room', name)
    os.makedirs(folder, exist_ok=True)
    glb = os.path.join(folder, name + '.glb')
    kit.save(glb.replace(os.sep, '/'), parts)
    info = {'name': title, 'description': about, 'tags': tags, 'project': 'Datacenter Architect', 'script': 'scripts/server-room/machines.py',
            'source_key': func, 'parts': moving}
    with open(os.path.join(folder, 'model.json'), 'w', encoding='utf-8', newline='\n') as f:
        f.write(json.dumps(info, indent=2, ensure_ascii=False) + '\n')
    preview.render(glb, os.path.join(folder, name + '.png'), 512, yaw, 14, 32)


for n in WANT or MODELS:
    build(n)
