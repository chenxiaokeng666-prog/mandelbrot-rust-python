# Contributing

Contributions are welcome. This file explains how to set up the project, check a change, and send it as a pull request.

## Before you start

- Pick an open issue. Issues labelled `good first issue` are small and don't need much knowledge of the project. Issues labelled `help wanted` are larger, or need something the maintainer doesn't have.
- Write a comment on the issue that you want to work on it, so two people don't do the same work.
- For an idea without an issue, open an issue first and describe it. A short discussion before the work saves time on both sides.

## Set up

Tested on Ubuntu 26 with Python 3.14 and Rust 1.100.
Tested on Ubuntu 26 with Python 3.14. Rust version is set in `rust-toolchain.toml`; rustup installs it by itself, or with `rustup toolchain install` in the project folder.

```bash
sudo apt install -y build-essential curl git python3 python3-venv python3-tk
curl --proto '=https' --tlsv1.2 -sSf https://sh.rustup.rs | sh
source "$HOME/.cargo/env"

git clone https://github.com/<your-user>/mandelbrot-rust-python.git
cd mandelbrot-rust-python
python3 -m venv .venv
source .venv/bin/activate
pip install --upgrade pip
pip install maturin
pip install --group dev
maturin develop --release
pytest
```

Replace `<your-user>` with your GitHub user name: clone your fork, not the original repository.

`maturin develop --release` builds the Rust code in `src/lib.rs` and installs it into `.venv` as the Python module `mandel_rs`. Python always uses the module from the last build, so run it again after every change in `src/lib.rs`. Without `--release`, Rust builds in debug mode, which is many times slower.

## Check your change

Run these before every commit:

```bash
cargo fmt
cargo clippy --all-targets -- -D warnings
ruff format .
ruff check .
pytest
```

- `cargo clippy` and `ruff check` should show no warnings.
- All tests must pass.
- If you change a computation, add tests in `tests/test_counts.py`. A new function that computes the whole image goes into `VERSIONS` there, so the tests compare it with the other versions.
- If you change a script, run it yourself as well. The tests don't cover the scripts in `scripts/`.

If you can't build the Rust module or run something, say so in the pull request, and say what you did test.

## Code style

- Rust: the layout of `cargo fmt`, and no `cargo clippy` warnings.
- Python: the layout of `ruff format`, and no `ruff check` warnings. Imports in three groups with an empty line between them: standard library, packages from pip, the project's own modules.
- Every function has a short docstring (`///` in Rust, `"""` in Python) that says what it does. Comments explain why, where the code alone doesn't show it.
- Use the names the project already uses: `cx`, `cy` for the point of one pixel; `n_cols`, `n_rows` for the image size; `window = (x_min, x_max, y_min, y_max)` for the part of the plane; `max_iter` for the step limit.

## Branches and commits

- Branch name: the issue number and a short name, for example `25-save-png`.
- One commit for each step that works. A commit message is short (about 50 characters), says what the commit does as a command, and ends with the issue number: `Add key w to save the view (#25)`.
- Don't commit generated files. `output/`, `target/` and `.venv/` are in `.gitignore`.

## Pull requests

- One issue per pull request.
- Write `Closes #<number>` in the description, so the issue closes when the pull request is merged.
- Say what you changed and how you tested it. The pull request template has a checklist for this.
- If you add a dependency to `Cargo.toml` or `pyproject.toml`, say why it's needed.
- The CI workflow builds the module and runs the tests on GitHub. For a first contribution, the maintainer starts it after reading the changes.
- The maintainer reads every change before merging, and may ask for changes. Changes in `.github/` get a closer look, because code there runs on GitHub's machines.

## License

By sending a contribution, you agree that it is released under the MIT license of this project (see [LICENSE](LICENSE)).
