# pmake

Compact terminal output for GNU make.

![pmake running a build, shown at 2x speed](docs/demo.gif)

- Top: finished targets (`✔` / `✘` with duration), kept in scrollback.
- Middle: output of the currently running target (serial builds only).
- Bottom: running targets (`⚙️`, one per line) and pending targets.

Parallel builds (`-j` / `--jobs`) hide live recipe output; `-j1` keeps the serial view.

## Install

Requirements: Linux, Python 3.8+, GNU make (tested with 4.3), git and curl.

These commands run a script from this repository, so use them only if you trust the authors
(or read [install.sh](install.sh) first).

```sh
curl -fsSL https://raw.githubusercontent.com/simchri/prettymake/master/install.sh | sh
```

This clones to `~/.local/share/prettymake` and links `~/.local/bin/pmake`.
Run it again to update.

Then use `pmake` wherever you would run `make`.

## Uninstall

```sh
curl -fsSL https://raw.githubusercontent.com/simchri/prettymake/master/uninstall.sh | sh
```

This removes the link, the clone and pmake's logs. A clone with tracked local changes
or a link not created by the installer is kept.

Prefer to do it by hand? See [manual installation](INSTALL.md).

## Notes

- Plain `make` is used when output is not a terminal, with `TERM=dumb`, inside another
  make invocation, and with `-n -p -q -v -h -d --debug --trace`.
- The pending list comes from a dry run (`make -n`) first. As with any `make -n`,
  recipe lines starting with `+` still execute. `$(MAKE)` calls are neutralized during
  planning, and nested targets are discovered as the real build starts them. `$(shell …)`
  is evaluated twice.
- Targets are detected through `--debug=b,j`, which sub-makes inherit. A recipe that captures
  the output of `make` (`x=$$($(MAKE) print-x)`) will also capture debug messages.
- On failure, or if warnings appeared, the path of the full log is repeated at the end.
- Ctrl-C and SIGTERM are forwarded to the build process group, including active recipes.
- Interactive recipes are not fully supported, especially with hidden parallel output.
- `PMAKE_MAKE` selects another make binary.

## Logs

`pmake lastlog` opens the latest run's log in `$VISUAL` (or `$EDITOR`): the first failed
target's log if there is one (serial builds), otherwise `_output.log`. The cursor starts on
the last line (`+N`; VS Code, Helix, Sublime and Zed get their own syntax).
To build a target named `lastlog`, use `pmake -- lastlog`.

Each run gets a directory under `$XDG_STATE_HOME/pmake/` (default `~/.local/state/pmake/`),
shown at the top of the output. The last 5 runs are kept.

- `_output.log`: everything the build printed.
- `<target>.log`: one per target, serial builds only (`/` in names becomes `%2F`).
  Same-named targets from sub-makes share a file.
- Parallel builds (`-j`) write only `_output.log`, as their output cannot be reliably
  attributed to targets. Recipe output is not shown in the live terminal view.
- Runs that fall back to plain `make` (see above) are not logged.

## Test

    python3 -m unittest

## License

[MIT](LICENSE)
