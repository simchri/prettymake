# pmake

Compact terminal output for GNU make: finished, running and pending targets.

![pmake running a build, shown at 2x speed](docs/demo.gif)

Serial builds show live output; parallel builds (`-j`) show target progress only.

## Install

Requires Linux, Python 3.8+, GNU make, git and curl.

Review [install.sh](install.sh) before running:

```sh
curl -fsSL https://raw.githubusercontent.com/simchri/prettymake/master/install.sh | sh
```

Installs to `~/.local/bin/pmake`. Run again to update.

Use `pmake` instead of `make`, with the same arguments:

```sh
pmake release -j3
```

For interactive recipes, use plain `make`.

[Manual installation](INSTALL.md).

## Uninstall

```sh
curl -fsSL https://raw.githubusercontent.com/simchri/prettymake/master/uninstall.sh | sh
```

Removes the installation and logs.

## Logs

The log path is shown when a build starts. `pmake lastlog` opens the latest log
in `$VISUAL` or `$EDITOR`.

## License

[MIT](LICENSE)
