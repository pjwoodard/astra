# Inspect the Astra assembly in Onshape

This local Python 3.10+ prototype lists top-level instances in the default configuration of a standard cad.onshape.com assembly. It makes a single GET and prints JSON to stdout. Subassemblies appear as single instances. It does not upload files, modify CAD, inspect solids or detect collisions.

## First assembly

1. Import the 10-inch frame STEP into a new Onshape document. Keep the assembly structure where available. Record the model source and revision. The community Mark 4 model is based on a clone, so check it against the frame drawing or physical kit.
2. In a master assembly, insert the frame and separate board models. Name instances consistently, e.g. Frame, Flight, Power, ESC-1 through ESC-4, Radio, VTX. Keep the commercial and custom layouts in separate tabs.
3. Open the assembly tab and copy its URL. Use a version URL for repeatable reviews. Workspace URLs follow changes. Configured URLs and enterprise domains are unsupported.
4. For local testing, generate a read-only key pair for cad.onshape.com following the [Onshape API key guide](https://onshape-public.github.io/docs/auth/apikeys/). Keep credentials private. Run from the repository root in an interactive terminal and enter both keys at the hidden prompts.

```sh
python3 mechanical/onshape/inspect_assembly.py --url 'https://cad.onshape.com/documents/DID/w/WID/e/EID'
```

Replace the example URL with your own. The local client uses Onshape's Basic authentication over HTTPS for development and refuses redirects. It also accepts ONSHAPE_ACCESS_KEY and ONSHAPE_SECRET_KEY from a local environment. Keep keys, private exports and reports out of Git. For offline use with a saved [assembly definition](https://onshape-public.github.io/docs/api-adv/assemblies/), run:

```sh
python3 mechanical/onshape/inspect_assembly.py --file /path/to/assembly.json
python3 -m unittest discover -s mechanical/onshape
```

## First fit review

- Measure the center hole pitch, standoff positions, clear height between plates and rear bay. Check the proposed 35 mm FC pattern against the nominal 30.5 mm frame pattern before designing an adapter.
- Model the 64 × 52 mm ESC bench outline four times. Reserve space for components on both faces, wire exits and fasteners. The flight Rev 1 outline cannot establish Rev 2 fit.
- Include both 44 × 32 mm radio boards, their stack spacing and tray. Include the camera, coax routing, antennas, battery, strap paths and USB plug volumes.
- Use [Onshape interference detection](https://cad.onshape.com/help/Content/View/interference_detection.htm) on each assembly. Measure minimum gaps separately. Record the assembly version, any collisions, missing geometry and physical checks in the [verification log](../../docs/verification.md).

The inventory only confirms what was inserted. A clean result with simplified geometry still requires physical verification.
