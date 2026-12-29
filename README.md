# Mitos

> utque ope virginea nullis iterata priorum  
> ianua difficilis filo est inventa relecto
>
> "and by a maiden's help the difficult door, which none of those before him had retraced, was found again by the gathered thread."
>
> Ovid, *Metamorphoses* 8.172–173

*Mitos* (Greek μίτος) is the thread. In the labyrinth, Ariadne's thread is what lets a person walk in, do the work, and still know the way back. This repository is that thread for the BuboTheWise tools: the unified TUI contract every long-running tool inherits, so the human never loses track of where they are or what to do next.

Mitos sits beside [Pithos](https://github.com/BuboTheWise/Pithos), [Melos](https://github.com/BuboTheWise/Melos), [Opsis](https://github.com/BuboTheWise/Opsis), [Kryptos](https://github.com/BuboTheWise/Kryptos), [Pinax](https://github.com/BuboTheWise/Pinax), [Polygraph](https://github.com/BuboTheWise/Polygraph), and [Aedifico](https://github.com/BuboTheWise/Aedifico). Melos makes the song. Opsis makes the pictures. Mitos is the inherited interface: numbered steps, one next action, and a way home. App code stays in each tool repository. Tools subclass `MitosApp` the way a theme or a base class is inherited.

The baseline machine is a headless AMD BC-250 Pithos box: 16 GB unified memory, a ~9B Ollama model often loaded, media jobs running, often offline, often reached over SSH from a phone. Bigger machines use the same contract. The default renderer is stdlib curses. Textual is an optional extra.

## Guided quick start

```fish
python3 -m pip install -e .
mitos contract
mitos next --json
mitos-example tui --plain
mitos-example tui
```

On a TTY, `mitos-example tui` opens the curses renderer. Pass `--ui textual` only after installing the extra:

```fish
python3 -m pip install -e '.[textual]'
mitos-example tui --ui textual
```

`--plain` is the linear mode for phone SSH and screen readers. With no TTY, plain mode is selected automatically.

## Offline install on a Pithos box

Pithos ships CPython 3.14 on CachyOS. The core package has no third-party dependencies, so a source tarball or a pure wheel is enough:

```fish
python3 -m pip install --no-index --find-links vendor/wheels mitos
# or
python3 -m pip install dist/mitos-0.1.0.tar.gz
```

The optional Textual extra, for bigger machines, installs from the same vendored wheel directory:

```fish
python3 -m pip install --no-index --find-links vendor/wheels 'mitos[textual]'
```

Build those artifacts with `python3 scripts/build_offline.py`. The Pithos USB installer can stage `dist/` and `vendor/wheels/` on the payload stick.

## Docs

- [docs/DESIGN.md](docs/DESIGN.md) — the inherited contract
- [docs/ADOPTION.md](docs/ADOPTION.md) — how Opsis and Melos subclass Mitos
- [src/mitos/interface.json](src/mitos/interface.json) — machine-readable spec `mitos-interface/1`

## License

MIT, matching Opsis and Melos.
