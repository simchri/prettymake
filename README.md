# pmake

GNU make with a semi-TUI view. Takes the same arguments as `make`.

- Top: finished targets, one per line (`✔` / `✘` with duration), kept in scrollback.
- Middle: the last 10 lines of output.
- Bottom: running (`▶`) and pending targets.

## Install

Requirements: Linux, Python 3.8+ and GNU make (tested with 4.3). No other dependencies.

1. Clone the repository somewhere permanent:

   ```sh
   git clone https://github.com/simchri/prettymake.git ~/.local/share/prettymake
   ```

2. Link `pmake` into a directory on your `PATH`:

   ```sh
   mkdir -p ~/.local/bin
   ln -s ~/.local/share/prettymake/pmake ~/.local/bin/pmake
   ```

3. Check that it is found:

   ```sh
   command -v pmake
   ```

   If this prints nothing, add `export PATH="$HOME/.local/bin:$PATH"` to `~/.bashrc`
   (or `~/.zshrc`) and open a new terminal.

Then run `pmake` wherever you would run `make`.

To update:

```sh
git -C ~/.local/share/prettymake pull
```

## Uninstall

```sh
rm ~/.local/bin/pmake
rm -rf ~/.local/share/prettymake                  # the clone
rm -rf "${XDG_STATE_HOME:-$HOME/.local/state}/pmake"   # logs
```

If you cloned or linked elsewhere, remove those paths instead. Remove the `PATH` line
only if nothing else uses `~/.local/bin`.

## Notes

- Plain `make` is used when output is not a terminal, and with `-n -p -q -v -h -d --debug --trace`.
- The pending list comes from a dry run (`make -n`) first. As with any `make -n`,
  recipe lines starting with `+` or using `$(MAKE)` still execute, and `$(shell …)` is evaluated twice.
- Targets are detected through `--debug=b,j`, which sub-makes inherit. A recipe that captures
  the output of `make` (`x=$$($(MAKE) print-x)`) will also capture debug messages.
- On failure, or if warnings appeared, the path of the full log is repeated at the end.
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
  attributed to targets.
- Runs that fall back to plain `make` (see above) are not logged.

## Test

    python3 -m unittest

## License

[MIT](LICENSE)
