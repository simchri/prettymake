# Manual installation

For the scripted alternative, see the [README](README.md#install).

Requirements: Linux, Python 3.8+, GNU make (tested with 4.3) and git.

## Install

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

## Update

```sh
git -C ~/.local/share/prettymake pull
```

## Uninstall

```sh
rm ~/.local/bin/pmake
rm -rf ~/.local/share/prettymake                       # the clone
rm -rf "${XDG_STATE_HOME:-$HOME/.local/state}/pmake"   # logs
```

If you cloned or linked elsewhere, remove those paths instead. Remove the `PATH` line
only if nothing else uses `~/.local/bin`.
