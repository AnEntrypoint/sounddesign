# sounddesign

A working reference for building sounds on any synth: steps, the sweet spot of each setting, how far it can go, and what breaks past the ends.

GitHub Pages project site: <https://anentrypoint.github.io/sounddesign/>

- `data/<slug>.json` holds one page each. `data/_SCHEMA.md` says how a page is written, `data/_map.json` lists sections and pages.
- `python3 tools/build.py` checks every page and writes the HTML, `index.html`, `data/index.json` and `llms.txt`. Commit what it writes: Pages serves the files as they are, with no build step.
- Programs start at `data/index.json` or `llms.txt`.

## Develop

```sh
python3 tools/build.py
python3 -m http.server
```

## License

MIT, see `LICENSE`.
