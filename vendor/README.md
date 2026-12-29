# Offline artifacts

`wheels/` holds the Mitos 0.1.0 source tarball and pure wheel, plus the optional Textual extra and its dependencies.

BC-250 / Pithos core install (no third-party packages):

```fish
python3 -m pip install --no-index --find-links vendor/wheels mitos-0.1.0-py3-none-any.whl
```

Bigger machines that want the Textual renderer:

```fish
python3 -m pip install --no-index --find-links vendor/wheels 'mitos[textual]'
```
