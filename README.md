# blender-models

3D models made in Blender for the games of [rhisijmuiden](https://github.com/rhisijmuiden), free to use in any project. Every model is made by a script, so it can be changed and built again.

**All models: [CATALOG.md](CATALOG.md)**

## Use a model

Copy the `.glb` from `models/<collection>/<model>/`. It works in Godot, Unity, Unreal, Blender and three.js. One unit is one metre.

Licence: [Creative Commons Attribution 4.0](LICENSE). You may use and change everything, also commercially, as long as you give credit. For example:

> 3D models by rhisijmuiden, github.com/rhisijmuiden/blender-models, CC BY 4.0

## Layout

```
models/<collection>/<model>/
    <model>.glb      the model, textures included
    <model>.png      picture, 256 x 256 or larger, transparent
    model.json       name, description, tags, first project, script
scripts/<collection>/    Blender Python scripts that make the models
tools/check.py           checks everything and writes the catalogue
```

A collection is a **theme, not a game**: `radio-studio`, `server-room`, `furniture`, `mining`. Names are lower case with hyphens.

## Add a model

1. Look in the [catalogue](CATALOG.md) first. If something close exists, improve it or add a variant (`office-chair-leather`).
2. Put the script in `scripts/<collection>/` and the files in `models/<collection>/<model>/`.
3. Write `model.json`:
   ```json
   {
     "name": "Broadcast mixing desk",
     "description": "Digital desk with motor faders and small displays.",
     "tags": ["radio", "audio"],
     "project": "Airwave Architect",
     "script": "scripts/radio-studio/mixers.py"
   }
   ```
4. Run `python tools/check.py`. It checks the model and updates the catalogue.
5. Pull first, commit, and push. Never force-push: other projects work here too.

### Rules for a model

- One unit is one metre. The origin is on the floor, in the middle. The front is −Y in Blender, which is +Z in the `.glb`.
- Modifiers applied, no lights, cameras or loose parts. Textures are inside the `.glb`, at most 20 MB per file.
- A part that should move or light up is its own object or material with a clear name, such as `leaf` for a door or `Screen` for a display.
- Changing an existing model keeps its name, size, origin and the names of its parts, because games depend on them. Otherwise it becomes a new variant.
- **Own work only.** No models, textures or fonts from others, no real brands or logos, no portraits of real people. Everything here is published under CC BY 4.0, and that cannot be undone.
- No secrets, personal data or local paths in scripts and files.
