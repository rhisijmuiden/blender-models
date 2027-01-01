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
