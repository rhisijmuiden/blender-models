"""Every model: name, what it is, theme, footprint (width, depth) in metres, script and how its picture is taken."""
ITEMS = {}


def _add(script, collection, rows):
    for key, name, about, tags, size, shared, *more in rows:
        ITEMS[key] = {**dict(name=name, description=about, tags=tags.split(), size=size, shared_name=shared, script=script, collection=collection), **(more[0] if more else {})}


_add('studio.py', 'radio-studio', [
    ('mixer_1', 'Analogue mixing desk', 'Compact analogue desk with rows of knobs, faders, two needle meters and wooden sides.', 'radio audio mixer', (.6, .52), 'analogue-mixing-desk', dict(icon='mixer_1', view=(28, 40), close=(-.05, -.02, .09, .26, 20, 42))),
    ('mixer_2', 'Broadcast mixing desk', 'Digital desk with motor faders, lit buttons and small displays.', 'radio audio mixer', (1.0, .58), 'broadcast-mixing-desk', dict(icon='mixer_2', view=(28, 42), close=(-.2, 0, .08, .34, 20, 42))),
    ('mixer_3', 'Touch screen mixing desk', 'Two large touch screens with a fader wing on either side.', 'radio audio mixer', (1.14, .6), 'touchscreen-mixing-desk', dict(icon='mixer_3', view=(28, 40), close=(.3, 0, .1, .4, 15, 42))),
    ('mic_1', 'Table microphone', 'Studio microphone on a table stand with a pop filter.', 'radio audio microphone', (.3, .5), 'table-microphone', dict(icon='mic_1', view=(40, 18), close=(0, -.03, .36, .22, 50, 12))),
    ('mic_2', 'Microphone on a boom arm', 'Broadcast microphone on a sprung arm that clamps to a desk.', 'radio audio microphone', (.3, 1.0), 'boom-arm-microphone', dict(icon='mic_2', view=(55, 16), close=(0, -.36, .45, .26, 50, 10))),
    ('mic_3', 'Microphone with live ring', 'Broadcast microphone on a sprung arm; a ring lights up when it is live.', 'radio audio microphone live', (.3, 1.0), 'boom-arm-microphone-live', dict(icon='mic_3', view=(55, 16), close=(0, -.36, .45, .26, 50, 10))),
    ('screens', 'Playout screens', 'Two monitors on arms with a playout picture: blocks, waveforms and levels.', 'radio screen monitor', (1.3, .6), 'playout-screens', dict(icon='screens', view=(25, 14), close=(-.3, -.1, .35, .5, 5, 8))),
    ('speaker', 'Studio speaker', 'Small monitor speaker with a woofer, a dome tweeter and a bass port.', 'audio speaker', (.24, .28), 'studio-speaker', dict(icon='speakers', view=(32, 16))),
    ('phone', 'Phone-in box', 'Box for listeners who call: a handset, lit line buttons and a display.', 'radio phone', (.32, .28), 'phone-in-box', dict(icon='phone', view=(25, 38), close=(.03, 0, .05, .2, 15, 45))),
    ('camera', 'Studio camera', 'Small camera that turns and tilts, on a slim stand.', 'camera studio', (.24, .24), 'studio-camera', dict(icon='camera', view=(32, 14), close=(0, 0, .55, .28, 35, 12))),
    ('turntables', 'Pair of turntables', 'Two record players with grooved records and curved tonearms.', 'audio vinyl records', (1.0, .42), 'turntable-pair', dict(icon='turntables', view=(28, 36), close=(-.24, 0, .06, .44, 20, 40))),
])
_desk = dict(slots='mixer mic1 mic2 mic3 screens speaker_l speaker_r phone camera turntables')
_add('desks.py', 'radio-studio', [
    ('desk_old', 'Worn studio table', 'Old wooden table raised on blocks, with tape marks, sticky notes and a tangle of cables.', 'radio desk furniture', (3, 2), 'worn-studio-table', dict(icon='desk_old', view=(28, 28), close=(-1.05, -.2, .8, 1.1, 20, 30))),
    ('desk_standup', 'Standing studio desk', 'Birch sit-stand desk on telescopic legs with a felt screen and a cable tray.', 'radio desk furniture', (3, 2), 'standing-studio-desk', dict(icon='desk_standup', view=(28, 28), close=(-1.0, .2, .9, 1.0, 200, 30))),
    ('desk_curved', 'Curved broadcast desk', 'Curved desk with walnut slats, a padded arm rest and cable trays.', 'radio desk furniture', (3, 2), 'curved-broadcast-desk', dict(icon='desk_curved', view=(28, 28), close=(1.0, -.2, .7, 1.2, 30, 22))),
    ('desk_lit', 'Lit broadcast desk', 'Luxurious curved desk with light strips, a lit emblem and a meter bridge.', 'radio desk furniture light', (3, 2), 'lit-broadcast-desk', dict(icon='desk_lit', view=(28, 28), close=(-1.1, .25, 1.0, .9, 205, 32))),
])
for _k in ('desk_old', 'desk_standup', 'desk_curved', 'desk_lit'):
    ITEMS[_k]['places'] = ['slot_' + q for q in _desk['slots'].split()] + ['place_host', 'place_guest1', 'place_guest2']
_unit = lambda k, close=(-.1, -.2, .066, .3, 18, 16): dict(icon=k, view=(28, 18), close=close)
_add('tech.py', 'server-room', [
    ('pctable', 'Shelf table for computers', 'Steel shelf table with four marked places for computers, a screen and tidy cables.', 'computer furniture', (2, 1), 'computer-shelf-table', dict(icon='pctable', view=(28, 24), places=['slot_1', 'slot_2', 'slot_3', 'slot_4'])),
    ('computer', 'Tower computer', 'Tower computer with a mesh front, lit fans and a glass side.', 'computer server', (.3, .5), 'tower-computer', dict(icon='computer', view=(38, 20))),
    ('audiorack', 'Equipment rack', 'Open 19 inch rack with square-hole rails, cage nuts, cable guides and a drawer.', 'rack audio server', (1, 1), 'equipment-rack', dict(icon='audiorack', view=(32, 16), places=['slot_%d' % i for i in range(1, 9)], close=(.15, -.3, .75, .6, 30, 14))),
])
_add('tech.py', 'radio-studio', [
    ('kit_pre', 'Microphone preamp', 'Rack unit with four gain knobs, level lights and microphone sockets.', 'rack audio radio', (.5, .5), 'microphone-preamp', _unit('kit_pre')),
    ('kit_port', 'Network switch', 'Rack unit with two rows of network ports, lights and coloured cables.', 'rack network', (.5, .5), 'network-switch', _unit('kit_port')),
    ('kit_core', 'Audio mixing core', 'Rack unit that does the mixing: a wall of level lights, a display and two power modules.', 'rack audio radio', (.5, .5), 'audio-mixing-core', _unit('kit_core')),
    ('kit_proc', 'Sound processor', 'Orange rack unit with a wide display and a jog wheel.', 'rack audio radio', (.5, .5), 'sound-processor', _unit('kit_proc')),
    ('kit_amp', 'Amplifier', 'Silver rack unit with two needle meters, fans and cooling fins.', 'rack audio', (.5, .5), 'rack-amplifier', _unit('kit_amp')),
    ('kit_silence', 'Silence detector', 'Rack unit that raises the alarm when the sound stops.', 'rack audio radio', (.5, .5), 'silence-detector', _unit('kit_silence')),
    ('txcabinet', 'FM transmitter', 'Transmitter cabinet with meters, a window on the power stage and a thick antenna line.', 'radio transmitter', (1, 1), 'fm-transmitter', dict(icon='txcabinet', icon2='tx', view=(30, 16), close=(0, -.4, 1.3, .8, 18, 10))),
    ('backup', 'Backup transmitter', 'Small transmitter in a flight case, ready to take over.', 'radio transmitter', (1, 1), 'backup-transmitter', dict(icon='backup', view=(30, 24))),
    ('techdesk', 'Technician workbench', 'Workbench with a soldering station, oscilloscope, tools on a board, cable spools and a chair.', 'furniture tools radio', (2, 2), 'technician-workbench', dict(icon='techdesk', view=(28, 26), places=['place_seat'], close=(0, .4, 1.0, 1.1, 10, 24))),
])
_add('tech.py', 'server-room', [
    ('aircon', 'Indoor air conditioner', 'Floor-standing cooling unit with a fan grille, louvres and pipes to the wall.', 'cooling', (1, 1), 'indoor-air-conditioner', dict(icon='aircon', view=(32, 14))),
    ('battery', 'Battery cabinet', 'Emergency power cabinet with visible battery blocks and a display.', 'power battery', (1, 1), 'battery-cabinet', dict(icon='battery', view=(32, 16), close=(0, -.35, .7, .7, 20, 14))),
])
_add('furniture.py', 'furniture', [
    ('desk', 'Office desk', 'Oak desk with a computer, screen, lamp, paper trays and an office chair.', 'office furniture computer', (2, 2), 'office-desk', dict(icon='desk', view=(28, 26), places=['place_seat'], close=(0, .4, .85, 1.0, 15, 30))),
    ('counter', 'Reception counter', 'Counter with slats, a light strip, a screen, a lamp and a stool behind it.', 'office furniture reception', (2, 2), 'reception-counter', dict(icon='counter', view=(28, 26), places=['place_seat'], close=(.1, .1, 1.0, 1.2, 200, 30))),
    ('sofa', 'Sofa', 'Two-seat sofa with loose cushions, piping and a blanket.', 'furniture seat', (2, 1), 'two-seat-sofa', dict(icon='sofa', view=(28, 22), places=['place_seat1', 'place_seat2'])),
    ('table', 'Table with four chairs', 'Oak table with four shell chairs, mugs and a bowl of fruit.', 'furniture canteen', (2, 2), 'table-with-chairs', dict(icon='table', view=(32, 28), places=['place_seat1', 'place_seat2', 'place_seat3', 'place_seat4'])),
    ('coffee', 'Coffee corner', 'Coffee machine on a cabinet with cups, beans and sugar.', 'canteen coffee furniture', (1, 1), 'coffee-corner', dict(icon='coffee', view=(28, 20), close=(0, -.1, 1.1, .8, 25, 18))),
    ('kitchen', 'Kitchen block', 'Kitchen block with a sink, tiles, a shelf with crockery and a kettle.', 'canteen kitchen furniture', (2, 1), 'kitchen-block', dict(icon='kitchen', view=(26, 24), close=(-.2, 0, 1.0, 1.1, 15, 28))),
    ('fridge', 'Fridge with magnets', 'Rounded fridge with magnets, a drawing and a basket on top.', 'canteen kitchen', (1, 1), 'fridge-with-magnets', dict(icon='fridge', view=(30, 14), close=(0, -.35, 1.35, .75, 15, 8))),
    ('cabinet', 'Office cabinet', 'Cabinet with ring binders above and two doors below.', 'office furniture storage', (1, 1), 'office-cabinet', dict(icon='cabinet', view=(30, 16))),
    ('bookcase', 'Bookcase', 'Wide bookcase with separate books, an old radio, a globe and plants.', 'office furniture storage', (2, 1), 'bookcase', dict(icon='bookcase', view=(26, 14), close=(.2, 0, 1.2, .9, 15, 8))),
    ('records', 'Record cabinet', 'Cabinet full of records with colourful sleeves and a browsing box on top.', 'audio vinyl records storage', (1, 1), 'record-cabinet', dict(icon='records', view=(28, 26), close=(0, 0, .85, .8, 15, 35))),
    ('armchair', 'Armchair', 'Leather armchair in a wooden frame.', 'furniture seat', (1, 1), 'armchair', dict(icon='armchair', view=(32, 20), places=['place_seat1'])),
    ('lamp', 'Floor lamp', 'Floor lamp on three wooden legs with a pleated shade.', 'furniture light', (1, 1), 'floor-lamp', dict(icon='lamp', view=(28, 12))),
    ('plant', 'Plant', 'Plant with large cut leaves in a ceramic pot.', 'furniture plant', (1, 1), 'split-leaf-plant', dict(icon='plant', view=(28, 20))),
])
_add('building.py', 'building', [
    ('door', 'Studio door', 'Oak door with a window, lever handles and a steel frame. The leaf turns on its hinges.', 'building door studio', (1, 1), 'studio-door', dict(view=(28, 12), parts=['leaf'], close=(.15, 0, 1.15, .8, 20, 8))),
    ('frontdoor', 'Shop door', 'Glass front door with a long handle, a letter slot and a door closer. The leaf turns on its hinges.', 'building door entrance', (1, 1), 'glass-shop-door', dict(view=(28, 12), parts=['leaf'], close=(.15, 0, 1.2, .9, 20, 8))),
    ('panel', 'Acoustic wall panel', 'One square metre of foam wedges for a studio wall. Panels join without a gap; the back is at y = 0.', 'building acoustics studio wall', (1, 1), 'acoustic-wall-panel', dict(view=(30, 14))),
    ('onair', 'Live lamp', 'Red lamp for above a studio door, with a microphone sign. The back is at y = 0.', 'building studio lamp signal', (1, 1), 'studio-live-lamp', dict(view=(28, 10))),
    ('headphones', 'Headphones', 'Studio headphones that fit a head about 0.2 m wide. The origin is the middle of the head.', 'audio headphones studio person', (1, 1), 'studio-headphones', dict(collection='radio-studio', view=(35, 18))),
])
_add('signal_parts.py', 'antennas', [
    ('mast', 'Lattice mast piece', 'One metre of square lattice mast with a ladder and feeder cables. Pieces stack without a gap.', 'antenna mast tower', (1, 1), 'lattice-mast-section', dict(view=(30, 14), close=(.05, -.1, .5, .6, 30, 15))),
    ('antenna_dipole', 'FM dipole', 'One broadcast dipole on a short arm. The origin is the middle of the mast.', 'antenna radio fm', (1, 1), 'fm-dipole-antenna', dict(icon='antenna_dipole', view=(48, 14))),
    ('antenna_stacked', 'Stacked FM dipoles', 'Four dipoles above each other with a power divider. The origin is the middle of the mast.', 'antenna radio fm', (1, 1), 'stacked-fm-dipoles', dict(icon='antenna_stacked', view=(48, 12))),
    ('antenna_beam', 'FM beam antenna', 'Directional antenna with five elements. The origin is the middle of the mast.', 'antenna radio fm directional', (1, 1), 'fm-beam-antenna', dict(icon='antenna_beam', view=(50, 22))),
    ('dish', 'Microwave dish', 'Dish with a cover, a radio unit and a bracket for a mast. The origin is the middle of the mast.', 'antenna microwave link dish', (1, 1), 'microwave-link-dish', dict(icon='dish', view=(40, 12))),
])

# phase 3: servers and network, newsroom, research and events
_srv = lambda k: dict(icon=k, view=(28, 18), close=(-.08, -.2, .05, .30, 18, 14))
_add('server.py', 'server-room', [
    ('serverrack', 'Server cabinet', 'Tall 19 inch cabinet with two glass doors, a patch panel, cable guides, power strips, emergency power and light strips. Four places for units up to 4U.', 'rack server network', (1, 1), 'server-cabinet', dict(icon='serverrack', view=(26, 16), places=['slot_1', 'slot_2', 'slot_3', 'slot_4'], close=(0, -.2, 1.62, .75, 16, 12))),
    ('server_1', 'Rack server 1U', 'Flat rack server with ten small drive bays and a status display.', 'rack server', (.5, .8), 'rack-server-1u', _srv('server_1')),
    ('server_2', 'Rack server 2U', 'Rack server with sixteen upright drive bays and a display in the middle.', 'rack server storage', (.5, .8), 'rack-server-2u', _srv('server_2')),
    ('server_3', 'Rack server 4U', 'Large rack server with twelve wide drive bays and three lit fans.', 'rack server storage', (.5, .8), 'rack-server-4u', _srv('server_3')),
    ('kit_switch', 'Fibre network switch', 'Rack switch for sound over the network: two cards with fibre ports and orange and aqua cables.', 'rack network audio fibre', (.5, .5), 'fibre-network-switch', _unit('kit_switch')),
    ('kit_firewall', 'Firewall', 'Security box with a lit shield on a brick wall, a traffic display and network ports.', 'rack network security', (.5, .5), 'network-firewall', _unit('kit_firewall')),
    ('kit_nas', 'Backup storage', 'Rack storage with sixteen drive trays and a display that shows how full it is.', 'rack storage server', (.5, .5), 'backup-storage', _unit('kit_nas')),
    ('generator', 'Silent diesel generator', 'Generator in a soundproof case with a control panel, gauges, louvres, a fuel filler and an exhaust.', 'power generator diesel', (2, 1), 'silent-diesel-generator', dict(icon='generator', view=(28, 20), close=(.66, -.4, .92, .75, 14, 10))),
])
_add('server.py', 'radio-studio', [
    ('kit_dab', 'Digital radio encoder', 'Violet rack unit that packs stations into one digital signal, with a spectrum display and a jog wheel.', 'rack radio audio digital', (.5, .5), 'digital-radio-encoder', _unit('kit_dab')),
    ('kit_stream', 'Stream encoder', 'White rack unit for internet radio with a wide level display.', 'rack radio audio stream', (.5, .5), 'stream-encoder', _unit('kit_stream')),
])
_add('newsroom.py', 'newsroom', [
    ('newsdesk', 'Newsroom island', 'Desk for two reporters who face each other, with two screens each, phones, lamps, papers and chairs.', 'news office desk furniture', (2, 2), 'newsroom-island', dict(icon='newsdesk', view=(28, 28), places=['place_seat1', 'place_seat2'], close=(-.45, -.3, .85, .95, 20, 34))),
    ('newswall', 'News wall', 'Six screens on a slim wheeled frame, with three world clocks above and a running news strip below.', 'news screen clock', (2, 1), 'news-wall', dict(icon='newswall', view=(24, 12), close=(.45, -.05, 1.55, 1.0, 14, 8))),
    ('planboard', 'Planning board', 'Wheeled whiteboard with a week plan drawn by hand, sticky notes, magnets and photos.', 'news office planning', (2, 1), 'planning-board', dict(icon='planboard', view=(26, 12), close=(.4, 0, 1.2, .9, 15, 10))),
    ('phonebooth', 'Interview booth', 'Soundproof booth for one person with a glass door, a bench, a microphone and a lamp. The roof has a glass middle.', 'news office acoustics interview', (1, 1), 'interview-booth', dict(icon='phonebooth', view=(28, 14), places=['place_seat1'], close=(.05, 0, 1.1, 1.1, 8, 14))),
    ('ticker', 'Caption machine', 'Wheeled machine for news captions: a wide screen with a news bar, caption keys, a jog wheel and two small displays.', 'news television caption screen', (1, 1), 'news-caption-machine', dict(icon='ticker', view=(28, 20), close=(0, -.2, .98, .95, 12, 36))),
])
_add('newsroom.py', 'radio-studio', [
    ('podcast', 'Podcast table', 'Round table with four microphones on arms, headphones, a recorder, a lamp and four chairs on a rug.', 'podcast radio audio furniture', (2, 2), 'podcast-table', dict(icon='podcast', view=(20, 30), places=['place_seat1', 'place_seat2', 'place_seat3', 'place_seat4'], close=(0, 0, .85, 1.1, 10, 30))),
])
_add('office.py', 'furniture', [
    ('meeting', 'Meeting table with six chairs', 'Oak meeting table with six round chairs, a laptop, a water jug, a conference phone and a screen on a wheeled stand.', 'office furniture meeting', (3, 2), 'meeting-table', dict(icon='meeting', view=(-24, 28), places=['place_seat%d' % i for i in range(1, 7)], close=(-.1, 0, .85, 1.3, -15, 32))),
    ('printer', 'Office printer', 'Large printer and copier with four paper drawers, a feeder, a touch panel and packs of paper.', 'office printer', (1, 1), 'office-printer', dict(icon='printer', view=(30, 22), close=(0, -.2, .95, .75, 18, 30))),
    ('watercooler', 'Water cooler', 'Water cooler with a large bottle, two taps, cups, a bin and a rack with spare bottles.', 'office canteen water', (1, 1), 'water-cooler', dict(icon='watercooler', view=(28, 16), close=(-.18, 0, .85, .7, 20, 14))),
    ('trophies', 'Award cabinet', 'Walnut and glass cabinet with lit shelves full of radio awards: a golden microphone, cups, a gold record and more.', 'office award trophy storage radio', (1, 1), 'award-cabinet', dict(icon='trophies', view=(24, 10), close=(0, 0, 1.32, .95, 12, 8))),
])
_add('office.py', 'radio-studio', [
    ('mobilestudio', 'Mobile radio studio', 'Show trailer with an open hatch and a counter, a radio desk with two microphones, a live lamp, loudspeakers, a telescopic mast and a blank plate for a name.', 'radio event trailer vehicle', (5.5, 2.4), 'mobile-radio-studio', dict(icon='mobilestudio', view=(26, 14), places=['place_host', 'slot_name', 'slot_name_back'], close=(-.28, -.4, 1.75, 2.1, 12, 14))),
])

_add('workplace.py', 'furniture', [
    ('flexdesk', 'Flex desks for four', 'Bench desk for four people with their own laptop: a soft screen in the middle, power and network, two extra screens and four chairs.', 'office furniture desk laptop', (3, 2), 'flex-desks', dict(icon='flexdesk', view=(-26, 30), places=['place_seat%d' % i for i in range(1, 5)], close=(-.3, -.1, .9, 1.2, -18, 32))),
    ('boardtable', 'Long meeting table with ten chairs', 'Walnut boardroom table on two round feet with ten round chairs, laptops, water, notebooks and a conference phone.', 'office furniture meeting', (5, 3), 'long-meeting-table', dict(icon='boardtable', view=(-26, 30), places=['place_seat%d' % i for i in range(1, 11)], close=(-.3, -.1, .85, 1.5, -18, 30))),
    ('coffeebar', 'Coffee bar', 'Bar with oak slats, a red espresso machine with two groups, a grinder, cakes under glass and a blackboard with the menu.', 'canteen coffee furniture espresso', (2, 1), 'coffee-bar', dict(icon='coffeebar', view=(24, 16), close=(-.2, 0, 1.2, 1.0, 20, 14))),
    ('walltv', 'Television on the wall', 'Large television on a wall bracket with a sound bar.', 'television screen wall', (2, 1), 'wall-television', dict(icon='walltv', view=(24, 8), close=(.3, .4, 1.0, .8, 24, 6))),
    ('lockers', 'Lockers', 'Twelve coloured lockers with number locks; one stands open with a bag in it. A plant and a box on top.', 'office storage lockers', (1, 1), 'lockers', dict(icon='lockers', view=(26, 14), close=(.05, -.1, 1.1, .8, 20, 10))),
])

# internet, energy, antenna sites and AI
_add('network.py', 'server-room', [
    ('kit_aiserver', 'AI server', 'Rack server with eight accelerators behind a lit grille, golden grips and a display.', 'rack server ai', (.5, .8), 'ai-server', _unit('kit_aiserver')),
    ('net_cable', 'Cable modem', 'Modem that stands on its foot, with five lights, network ports and two cables.', 'internet network modem', (0.5, 0.5), 'cable-modem', dict(icon='net_cable', view=(40, 18))),
    ('net_neighbour', 'Internet from the neighbours', 'Window sill with a small aerial aimed at the neighbours, a plate of cookies and a note with the password.', 'internet wifi window', (0.8, 0.5), 'neighbour-internet', dict(icon='net_neighbour', view=(28, 16))),
    ('net_fibre', 'Fibre box', 'Fibre box on a wooden board with yellow fibres in a loop and a small router.', 'internet fibre network', (0.5, 0.5), 'fibre-box', dict(icon='net_fibre', view=(28, 12))),
    ('net_mobile', 'Mobile internet modem', 'Modem with four aerials, lights and bars that show the signal.', 'internet mobile modem', (0.5, 0.5), 'mobile-internet-modem', dict(icon='net_mobile', view=(34, 26))),
    ('net_satellite', 'Satellite internet dish', 'Flat satellite dish on a tripod with a cable.', 'internet satellite dish', (1, 1), 'satellite-internet-dish', dict(icon='net_satellite', view=(34, 20))),
    ('tool_monitoring', 'Monitoring box', 'Small desk box that watches the equipment, with a display, a warning lamp and an aerial.', 'monitoring network display', (0.5, 0.5), 'monitoring-box', dict(icon='tool_monitoring', view=(30, 24))),
    ('tool_solar', 'Solar panels', 'Two solar panels on a tilted frame with concrete ballast and a converter, for a flat roof.', 'solar energy roof', (2.4, 1.6), 'solar-panels', dict(icon='tool_solar', view=(30, 26))),
    ('tool_batterypack', 'Battery pack', 'Three stacked batteries with a converter on top, a display and a strip that shows how full they are.', 'battery energy', (1, 1), 'battery-pack', dict(icon='tool_batterypack', view=(30, 14))),
    ('tool_wifi', 'Wireless access point', 'Round access point with a lit ring, for on a wall.', 'wifi network', (0.5, 0.5), 'wireless-access-point', dict(icon='tool_wifi', view=(34, 14))),
    ('tool_sdwan', 'Line joiner', 'Desk box that joins three internet lines into one, with coloured cables.', 'internet network router', (0.6, 0.6), 'internet-line-joiner', dict(icon='tool_sdwan', view=(30, 40))),
    ('mpx_simple', 'Multiplex box', 'Box that makes the signal for an FM transmitter, with a display of the spectrum and a knob.', 'radio transmitter mpx', (0.6, 0.6), 'multiplex-box', dict(icon='mpx_simple', view=(28, 22))),
    ('mpx_sync', 'Multiplex box with satellite clock', 'The same box with a satellite clock on top, so that all transmitters run exactly alike.', 'radio transmitter mpx clock', (0.6, 0.6), 'multiplex-box-satellite-clock', dict(icon='mpx_sync', view=(28, 20))),
    ('extra_locationset', 'Receiver for reports on location', 'Orange box with two aerials on a mast, for reports on location. The origin is the middle of the mast.', 'radio receiver mast antenna', (1, 1), 'location-receiver', dict(icon='extra_locationset', view=(34, 10))),
    ('extra_weather', 'Weather station', 'Weather station on an arm with wind cups, a vane and a white shelter. The origin is the middle of the mast.', 'weather mast', (1, 1.3), 'weather-station', dict(icon='extra_weather', view=(50, 16))),
    ('extra_webcam', 'Dome camera', 'Camera under a dome on an arm, for on a mast. The origin is the middle of the mast.', 'camera webcam mast', (1, 1), 'dome-camera', dict(icon='extra_webcam', view=(34, -8))),
])

_add('newsgear.py', 'newsroom', [
    ('news_tipline', 'Red telephone', 'Heavy red telephone with a dial, a coiled cord and a lamp that is lit when somebody calls.', 'telephone phone news retro', (0.5, 0.5), 'red-telephone', dict(icon='news_tipline', view=(28, 26))),
    ('news_agency', 'Press agency receiver', 'Desk box with headlines on a display and a roll of paper that runs out at the front.', 'news printer press agency', (0.6, 0.7), 'press-agency-receiver', dict(icon='news_agency', view=(30, 26))),
    ('news_phonekit', 'Phone kit for reporters', 'Phone in a grip with two handles, a microphone with a foam cap, a lamp and a small tripod.', 'phone reporter microphone news', (0.5, 0.5), 'phone-reporting-kit', dict(icon='news_phonekit', view=(26, 12))),
    ('news_correspondent', 'Press card and notebook', 'Press card on a ribbon, on a notebook with a pen.', 'press card notebook news', (0.5, 0.5), 'press-card-and-notebook', dict(icon='news_correspondent', view=(18, 52))),
    ('news_election', 'Results board', 'Large screen with bars on a stand, with a ballot box and a red pencil in front.', 'elections news screen ballot', (1.6, 1.2), 'election-results-board', dict(icon='news_election', view=(28, 12))),
])
_add('contact.py', 'radio-studio', [
    ('contact_phone', 'Studio telephone', 'Sloping desk telephone for a radio studio, with a display with waiting callers and lit line buttons.', 'telephone phone radio studio callers', (0.6, 0.5), 'studio-telephone', dict(icon='contact_phone', view=(26, 34))),
    ('contact_requests', 'Crate with request records', 'Birch crate full of records, with request cards pinned to the front.', 'records vinyl crate music radio', (0.6, 0.6), 'request-records-crate', dict(icon='contact_requests', view=(26, 22))),
    ('contact_chart', 'Chart trophy', 'Golden record with a laurel on a stand, with three steps in front.', 'trophy record chart music award', (0.5, 0.4), 'chart-trophy', dict(icon='contact_chart', view=(22, 12))),
    ('contact_delay', 'Delay button', 'Large red button on a yellow box, with the seconds on a display.', 'button radio studio delay', (0.4, 0.4), 'delay-button', dict(icon='contact_delay', view=(26, 30))),
    ('rival_station', 'Lighthouse radio station', 'Red and white lighthouse that sends radio waves, on a rock with a small studio and a dish.', 'lighthouse radio station building', (0.6, 0.6), 'lighthouse-radio-station', dict(icon='rival_station', view=(26, 12))),
])
_add('seasons.py', 'radio-studio', [
    ('season_snowman', 'Snowman with headphones', 'Snowman with headphones, a striped scarf and a carrot nose.', 'snowman winter snow outside', (1.3, 1.3), 'snowman-with-headphones', dict(icon='season_snowman', view=(18, 12))),
    ('season_tree', 'Christmas tree in a crate', 'Christmas tree with lights, balls and a star, in a wooden crate.', 'christmas tree winter december lights', (1.5, 1.5), 'christmas-tree-in-crate', dict(icon='season_tree', view=(20, 12))),
    ('season_leaves', 'Heap of autumn leaves', 'Heap of leaves in autumn colours with a rake.', 'autumn leaves rake garden', (1.7, 1.7), 'heap-of-autumn-leaves', dict(icon='season_leaves', view=(24, 24))),
    ('season_tulips', 'Trough of tulips', 'Wooden trough full of tulips in five colours.', 'tulips flowers spring garden', (1.1, 0.5), 'trough-of-tulips', dict(icon='season_tulips', view=(24, 20))),
    ('season_deckchair', 'Deckchair and paddling pool', 'Striped deckchair under a parasol, a paddling pool with a duck and a portable radio.', 'summer deckchair parasol pool radio', (2.6, 2.4), 'deckchair-and-paddling-pool', dict(icon='season_deckchair', view=(20, 18))),
    ('season_umbrella', 'Umbrella and boots', 'Open umbrella in a puddle, with yellow boots and a few leaves.', 'umbrella rain autumn boots', (1.0, 0.8), 'umbrella-and-boots', dict(icon='season_umbrella', view=(24, 20))),
    ('season_year', 'Year calendar', 'Calendar with twelve months, a sun and a snow crystal.', 'calendar year seasons', (0.4, 0.2), 'year-calendar', dict(icon='season_year', view=(24, 16))),
    ('award_wave', 'Golden wave trophy', 'Golden wave with radio rings on a dark foot.', 'award trophy gold wave radio', (0.2, 0.2), 'golden-wave-trophy', dict(icon='award_wave', view=(24, 14))),
    ('medal_1', 'Bronze medal', 'Bronze medal with an antenna on a stand, with one star.', 'medal bronze award', (0.2, 0.2), 'bronze-medal', dict(icon='medal_1', view=(20, 10))),
    ('medal_2', 'Silver medal', 'Silver medal with an antenna on a stand, with two stars.', 'medal silver award', (0.2, 0.2), 'silver-medal', dict(icon='medal_2', view=(20, 10))),
    ('medal_3', 'Gold medal', 'Gold medal with an antenna on a stand, with three stars.', 'medal gold award', (0.2, 0.2), 'gold-medal', dict(icon='medal_3', view=(20, 10))),
    ('life_jubilee', 'Jubilee cake', 'Cake in two layers with candles and a small record.', 'cake party jubilee', (0.4, 0.4), 'jubilee-cake', dict(icon='life_jubilee', view=(22, 18))),
    ('life_quarrel', 'Broken mug', 'Mug broken in a red and a blue-green half, in spilled coffee.', 'mug broken coffee quarrel', (0.3, 0.3), 'broken-mug', dict(icon='life_quarrel', view=(16, 22))),
    ('life_intern', 'Backpack of the intern', 'Blue backpack with headphones and a school notebook.', 'backpack school intern headphones', (0.5, 0.4), 'backpack-with-headphones', dict(icon='life_intern', view=(24, 14))),
    ('life_star', 'Golden microphone', 'Golden microphone on a red carpet with star-shaped sunglasses.', 'microphone star sunglasses celebrity', (0.4, 0.3), 'golden-star-microphone', dict(icon='life_star', view=(22, 14))),
    ('life_parent', 'Pram with music notes', 'Blue-green pram with a mobile of music notes.', 'pram baby music', (0.6, 0.3), 'pram-with-music-notes', dict(icon='life_parent', view=(24, 12))),
    ('life_tired', 'Pillow and coffee mugs', 'Pillow with an eye mask beside a pile of coffee mugs.', 'pillow sleep coffee tired', (0.5, 0.4), 'pillow-and-coffee-mugs', dict(icon='life_tired', view=(22, 24))),
    ('life_blunder', 'Live lamp with balloon', 'Lit live lamp with a microphone and a speech balloon full of signs.', 'on air lamp microphone mistake', (0.4, 0.3), 'live-lamp-with-balloon', dict(icon='life_blunder', view=(20, 12))),
    ('life_farewell', 'Farewell box', 'Moving box with a plant, a photo and a record.', 'box moving farewell plant', (0.5, 0.4), 'farewell-box', dict(icon='life_farewell', view=(24, 24))),
    ('life_idea', 'Bulb on notes', 'Lit bulb on a pile of notes with a pencil.', 'idea bulb notes pencil', (0.3, 0.3), 'bulb-on-notes', dict(icon='life_idea', view=(22, 18))),
])
_add('software.py', 'tech', [
    ('devdesk', 'Desk for two developers', 'Long adjustable desk with four screens full of code, two lit computers, a whiteboard with cards, two chairs and a rubber duck.', 'office desk computer developer code', (2, 2), 'developer-desk', dict(icon='devdesk', view=(28, 24), places=['place_seat1', 'place_seat2'])),
    ('soft_shop', 'Software boxes', 'Three boxes of software on a small stand: radio, television and an app.', 'software shop boxes', (0.7, 0.5), 'software-boxes', dict(icon='soft_shop', view=(22, 16))),
    ('tool_offsite', 'Backup case', 'Yellow case with disks in foam, a handle and a padlock.', 'backup disk case security', (0.5, 0.6), 'backup-case', dict(icon='tool_offsite', view=(28, 34))),
    ('tool_smartcooling', 'Smart thermostat', 'Round thermostat with a lit ring on a stand, and two wireless sensors.', 'thermostat cooling sensor', (0.5, 0.5), 'smart-thermostat', dict(icon='tool_smartcooling', view=(24, 16))),
])

for _k in ITEMS:
    if _k.startswith(('mpx_', 'extra_')):
        ITEMS[_k]['collection'] = 'antennas'

# phase 4: television studio, control room, editing and outside broadcast
_set = ['place_host', 'place_guest1', 'place_guest2', 'slot_wall'] + [q % i for q, n in (('slot_cam%d', 3), ('place_cam%d', 3), ('slot_light%d', 4), ('slot_mic%d', 3)) for i in range(1, n + 1)]
_add('tvstudio.py', 'tv-studio', [
    ('tvset_news', 'News set', 'Television set with a news desk on a low stage, two towers and a monitor on the floor. Places for a host, two guests, three cameras, four lights, microphones and a backdrop.', 'television studio news set', (5, 4), 'news-set', dict(icon='tvset_news', view=(28, 28), places=_set, close=(0, .6, .9, 2.0, 200, 32))),
    ('tvset_talk', 'Interview set', 'Television set with three arm chairs round a low table, a rug, a plant, a lamp and towers of wooden slats.', 'television studio interview set', (5, 4), 'interview-set', dict(icon='tvset_talk', view=(28, 28), places=_set, close=(0, .6, .5, 2.2, 20, 30))),
    ('tvset_lit', 'Lit studio set', 'Television set with a curved desk with a display, a stage with two lit steps and columns of light.', 'television studio set light', (5, 4), 'lit-studio-set', dict(icon='tvset_lit', view=(28, 28), places=_set, close=(0, .5, .8, 2.3, 20, 22))),
    ('tvcam_1', 'Camera on a tripod', 'Video camera on a tripod with a fluid head, a viewfinder and a microphone.', 'television camera', (1, 1.3), 'tripod-video-camera', dict(icon='tvcam_1', view=(42, 14), close=(0, 0, 1.45, .75, 140, 16))),
    ('tvcam_2', 'Studio camera with autocue', 'Studio camera on a pedestal with a steering ring, an autocue and a live lamp.', 'television camera studio', (1, 1.6), 'studio-pedestal-camera', dict(icon='tvcam_2', view=(38, 14), close=(0, -.1, 1.5, 1.0, 32, 10))),
    ('tvcam_3', 'Robot camera', 'Camera on a motor base that drives, turns and tilts by itself, with an autocue.', 'television camera studio robot', (1, 1.6), 'robot-studio-camera', dict(icon='tvcam_3', view=(38, 14), close=(0, -.1, 1.4, 1.0, 145, 16))),
    ('tvlight_1', 'Softbox on a stand', 'Soft light with a grid on a stand with a sand bag.', 'television light studio', (.8, .9), 'softbox-on-stand', dict(icon='tvlight_1', view=(30, 6), close=(0, 0, 2.05, .9, 150, 14))),
    ('tvlight_2', 'Light panel on a stand', 'Flat light panel with four barn doors on a stand.', 'television light studio', (.8, .9), 'light-panel-on-stand', dict(icon='tvlight_2', view=(30, 6), close=(0, 0, 2.18, .9, 28, 4))),
    ('tvwall_1', 'Printed backdrop', 'Printed cloth in an aluminium frame: the region at dusk with a mast, chimneys, a canal and old roofs.', 'television studio backdrop', (3.6, .36), 'printed-skyline-backdrop', dict(icon='tvwall_1', view=(20, 8))),
    ('tvwall_2', 'Video wall', 'Wall of 24 display cabinets that shows one picture.', 'television studio screen', (3.6, .36), 'studio-video-wall', dict(icon='tvwall_2', view=(20, 8))),
    ('tvmic', 'Table microphone', 'Small microphone on a bent neck with a live ring.', 'television studio microphone audio', (.2, .2), 'gooseneck-table-microphone', dict(icon='tvmic', view=(40, 18))),
    ('camkit', 'Camera shelf', 'Open shelf with cameras, lenses, a battery charger, bags, tripods and cases.', 'television camera storage', (2, 1), 'camera-equipment-shelf', dict(icon='camkit', view=(24, 16), close=(-.35, 0, 1.15, 1.1, 14, 14))),
    ('makeup', 'Make-up table', 'Make-up table with a mirror with bulbs, brushes, a wig, a hair dryer and a stool.', 'television studio furniture', (2, 1), 'make-up-table', dict(icon='makeup', view=(26, 18), places=['place_seat'], close=(-.3, .2, .9, .9, 16, 26))),
    ('flightcases', 'Flight cases', 'Stack of three flight cases with butterfly latches, ball corners and wheels.', 'television event storage', (1, 1), 'stacked-flight-cases', dict(icon='flightcases', view=(30, 20), close=(0, -.2, .55, .7, 20, 16))),
    ('directorchair', 'Folding canvas chair', 'Folding chair of beech with violet canvas.', 'television studio furniture seat', (1, 1), 'folding-canvas-chair', dict(icon='directorchair', view=(32, 20), places=['place_seat1'])),
    ('handcam', 'Shoulder camera', 'Shoulder camera with a microphone and a sender. The origin is the hand grip.', 'television camera news', (1, 1), 'shoulder-camera', dict(view=(38, 16))),
])
_add('control.py', 'tv-control-room', [
    ('videodesk', 'Control room desk', 'Long desk for two with a bridge for screens, clocks, speakers and two chairs. Places for a video mixer, intercom, titles keyboard and lighting desk.', 'television control room furniture', (3, 2), 'control-room-desk', dict(icon='videodesk', view=(26, 26), places=['slot_vmixer', 'slot_intercom', 'slot_captions', 'slot_lightdesk', 'place_seat1', 'place_seat2'], close=(.4, .5, .85, 1.5, 20, 24))),
    ('vmixer_1', 'Small video mixer', 'Desktop video mixer with eight sources, two rows of buttons and a lever.', 'television video mixer', (.6, .4), 'small-video-mixer', dict(icon='vmixer_1', view=(24, 40))),
    ('vmixer_2', 'Production video mixer', 'Large video mixer with three banks of lit buttons, levers, a joystick and two displays.', 'television video mixer', (1, .5), 'production-video-mixer', dict(icon='vmixer_2', view=(24, 40), close=(.2, 0, .07, .45, 20, 38))),
    ('intercom', 'Intercom panel', 'Intercom panel with talk buttons, a loudspeaker and a microphone on a bent neck.', 'television audio communication', (.3, .3), 'intercom-panel', dict(icon='intercom', view=(26, 32))),
    ('captions', 'Titles keyboard', 'Keyboard with lit keys and a small screen that shows the title over the picture.', 'television titles computer', (.5, .4), 'titles-keyboard', dict(icon='captions', view=(24, 28))),
    ('lightdesk', 'Lighting desk', 'Lighting desk with twelve faders, colour knobs, a display and a small lamp.', 'television theatre light', (.65, .4), 'lighting-desk', dict(icon='lightdesk', view=(24, 36))),
    ('monitorwall', 'Monitor wall', 'Free standing wall with programme and preview, twelve sources, a clock and a level meter.', 'television control room screen', (3, 1), 'monitor-wall', dict(icon='monitorwall', view=(20, 10), close=(-.5, 0, 1.2, 1.3, 14, 6))),
    ('editdesk', 'Video editing desk', 'Desk with three screens, two speakers, a keyboard with coloured keys, a jog wheel and a chair.', 'television editing furniture computer', (2, 2), 'video-editing-desk', dict(icon='editdesk', view=(26, 24), places=['place_seat'], close=(.1, .3, .85, 1.1, 14, 34))),
    ('videorack', 'Video rack', 'Light grey rack with glass sides, a small monitor and a coax patch field. Eight places for rack units.', 'rack television', (1, 1), 'video-equipment-rack', dict(icon='videorack', view=(26, 12), places=['slot_%d' % i for i in range(1, 9)], close=(0, -.3, .35, .8, 20, 14))),
    ('kit_router', 'Video router', 'Rack unit that connects every picture to every screen: four rows of buttons round a display.', 'rack television video', (.5, .5), 'video-router', _unit('kit_router')),
    ('kit_encoder', 'Channel encoder', 'Rack unit that packs the television channel, with a programme picture, a spectrum and a jog wheel.', 'rack television video', (.5, .5), 'channel-encoder', _unit('kit_encoder')),
    ('kit_vplayout', 'Automatic playout', 'Rack unit that plays clips from a list, with transport keys and eight drives.', 'rack television video', (.5, .5), 'video-playout', _unit('kit_vplayout')),
    ('kit_archive', 'Archive storage', 'Rack storage with 28 drive bays and a display that shows how full it is.', 'rack television storage', (.5, .5), 'archive-storage', _unit('kit_archive')),
])
_add('obvan.py', 'tv-outside-broadcast', [
    ('obvan', 'Outside broadcast van', 'Van for outside broadcasts with stripes, a closed awning, a ladder and a roof rack. Places for a dish and antennas on the roof.', 'television vehicle outside broadcast', (2.1, 6.1), 'outside-broadcast-van', dict(icon='obvan', view=(38, 16), places=['slot_dish', 'slot_modem'], close=(0, -2.3, 1.2, 2.4, 32, 14))),
    ('vandish', 'Satellite dish for the van', 'Dish on a turntable with a light ring, tilted to the sky.', 'television satellite antenna vehicle', (1.3, 1.3), 'vehicle-satellite-dish', dict(icon='vandish', view=(36, 12), close=(0, 0, .45, 1.3, 155, 16))),
    ('vanmodem', 'Mobile network sender', 'Box with four flat antennas on a short mast that sends a picture over mobile networks.', 'television network antenna vehicle', (.4, .4), 'mobile-network-sender', dict(icon='vanmodem', view=(34, 14))),
])
