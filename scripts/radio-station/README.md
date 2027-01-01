# Model scripts

Everything is made from these scripts with Blender 5; they need nothing else. One unit is one metre, the origin is on the floor in the middle, the front is -Y in Blender (+Z in Godot).

```
blender -b -P build.py -- [keys] [--out folder] [--icons folder] [--no-icons] [--shots folder]
blender -b -P preview.py -- picture.png desk_curved mixer_2 mic_2
```

- No keys builds everything; `kit_*` builds a group. `--shots` writes larger pictures to check the work.
- `kit.py` has the shapes and materials, `tex.py` draws the textures, `catalog.py` lists the models. The models are in `studio.py`, `desks.py`, `tech.py`, `furniture.py`, `building.py`, `signal_parts.py`, `server.py` (server room), `newsroom.py` and `office.py` (meeting, trophies, show trailer), `tvstudio.py` (sets, cameras, lights), `control.py` (control room, editing, video rack) and `obvan.py`.
- Places (empties) are turned: put a model there with the turn of the place and its front looks the right way.

