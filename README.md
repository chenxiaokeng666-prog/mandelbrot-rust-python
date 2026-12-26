# mandelbrot-rust-python

[![CI](https://github.com/nimodb/mandelbrot-rust-python/actions/workflows/ci.yml/badge.svg)](https://github.com/nimodb/mandelbrot-rust-python/actions/workflows/ci.yml)

![The Mandelbrot set, drawn with the default settings](docs/mandelbrot.png)

Draws the Mandelbrot set. Rust computes how many steps each pixel needs to escape, and Python turns these numbers into an image. The Rust code is a Python module, built with [PyO3](https://pyo3.rs) and [maturin](https://www.maturin.rs).

The repository also has the same computation in pure Python and with NumPy, and a benchmark that compares them with Rust on one core and on all cores.

## Requirements

Tested on Ubuntu 26 with Python 3.14.4 and Rust 1.100.1.

```bash
sudo apt install -y build-essential curl git python3 python3-venv
curl --proto '=https' --tlsv1.2 -sSf https://sh.rustup.rs | sh
source "$HOME/.cargo/env"
```

## Build

```bash
git clone https://github.com/nimodb/mandelbrot-rust-python.git
cd mandelbrot-rust-python
python3 -m venv .venv
source .venv/bin/activate
pip install maturin
pip install --group dev
maturin develop --release
```

Use `--release`. Without it, Rust builds in debug mode, and the computation is many times slower.

To check the build:

```bash
python3 -c "import mandel_rs; print(mandel_rs.step(1.0, 0.0, 1.0, 0.0))"
```

This prints `(2.0, 0.0)`.

## Tests

```bash
pytest
```

Github Actions runs the tests on every pull request and every push to `main`, on a fresh Ubuntu machine (see `.github/workflows/ci.yml`).

The tests are in `tests/`. They check the Rust functions against values computed by hand, and check that all five versions (Rust with lists, NumPy array and all cores, pure Python, NumPy) give the same counts.

## Run

```bash
python3 scripts/draw.py
```

This writes `output/mandelbrot.png`, 800 × 768 pixels. The window is the part of the plane that the image shows. The number of rows follows from the window, so that one pixel covers the same distance left-right and up-down.

| Option | Default | Description |
| :--- | :--- | :--- |
| `--max-iter` | `100` | Maximum iterations before a point is considered in-set |
| `--n-cols` | `800` | Image width in pixels |
| `--x-min`, `--x-max` | `-2.0`, `0.5` | Horizontal bounds of the complex plane |
| `--y-min`, `--y-max` | `-1.2`, `1.2` | Vertical bounds of the complex plane |
| `--output` | `output/mandelbrot.png` | Output PNG file path |
| `--cmap` | `magma` | Matplotlib colormap name, e.g. `viridis` or `twilight` |
| `--method` | `fast` | Rust function that computes the counts: `lists`, `array`, `parallel` or `fast` |
| `--smooth` | off | Smooth colors without bands (see "How it works"); `--method` is ignored |

For colors without bands:

```bash
python scripts/draw.py --smooth
```

Example: a zoom into "seahorse valley".

```bash
python3 scripts/draw.py --x-min -0.8 --x-max -0.7 --y-min 0.05 --y-max 0.15 --max-iter 500 --output output/seahorse.png
```

![Seahorse valley](docs/seahorse.png)

## How it works

Each pixel belongs to one point `c` on the plane: `c = cx + cy*i`, where `cx` is the horizontal and `cy` the vertical position. Starting with `z = 0`, the program applies the rule `z = z*z + c` again and again. If `z` gets larger than 2, the point is outside the Mandelbrot set. If it stays small, the point is inside.

Rust has no built-in complex number type, so `z` and `c` are each stored as two `f64` numbers. Because `i*i = -1`, one step is:

```text
new zx = zx*zx - zy*zy + cx
new zy = 2*zx*zy + cy
```

The program counts the steps until `z` gets larger than 2. This number is the escape count. Since `|z| > 2` is the same as `zx*zx + zy*zy > 4`, no square root is needed. If `z` is still small after `max_iter` steps, the point counts as inside the set, and the escape count is `max_iter`.

Each row of the image covers the plane from `x_min` to `x_max`. One pixel is `dx = (x_max - x_min) / n_cols` wide, and pixel number `col` uses the point in its middle: `cx = x_min + (col + 0.5) * dx`. All pixels in a row have the same `cy`.

The image has `n_rows` rows and covers the plane from `y_min` (bottom) to `y_max` (top). One row is `dy = (y_max - y_min) / n_rows` high. Row number `row` (0 is the top row) uses the height of its middle: `cy = y_max - (row + 0.5) * dy`.

Points inside the set need all max_iter steps, so they take the most time. Most of them lie in the two largest black shapes: the main cardioid (the large body on the right) and the period-2 bulb (the circle to its left, with center -1 and radius 1/4). For each shape there is a short test:

```text
cardioid: x = cx - 1/4, q = x*x + cy*cy, inside if q * (q + x) <= cy*cy / 4
bulb:     inside if (cx + 1)*(cx + 1) + cy*cy <= 1/16
```

`image_counts_fast` runs this test first and returns max_iter at once for points inside a shape. For all other points it runs the loop as before.

With `--smooth`, the colors come from a fractional count instead of the escape count. Once `z` is large, each step squares it, so `log |z|` doubles and `log2(log |z|)` grows by 1 per step. So `smooth = n + 1 - log2(log |z|)` changes gradually from pixel to pixel, and the colors have no bands. For this count the loop stops at |z| > 256 instead of 2, because "each step squares z" is only accurate when |z| is large. Points that don't escape get exactly max_iter, so they stay black.

<p>
  <img src="docs/mandelbrot.png" width="400" alt="The Mandelbrot set with color bands">
  <img src="docs/mandelbrot_smooth.png" width="400" alt="The Mandelbrot set with smooth colors">
</p>

The left image uses the escape count, the right one `--smooth`. The difference shows far from the set, where the counts are small: the purple rings on the left are bands of equal count. Close to the edge of the set, counts are large, and neighboring counts get almost the same color even without `--smooth`.

`scripts/draw.py` colors the image with the matplotlib colormap "magma" by default; `--cmap` chooses another one. Points inside the set are black. For the other points the color comes from `log(escape count)`: most points escape after only a few steps, and the log spreads these small counts over a larger part of the colormap.

## Speed results

Measured with `scripts/benchmark.py`:

- Image: 800 × 768 pixels
- CPU: AMD Ryzen 7 260, 8 cores, 16 threads
- Ubuntu 26, Python 3.14.4, Rust 1.100.1, PyO3 0.30
- Rust and NumPy: shortest of 5 runs. Pure Python: one run.

With `max_iter = 100` (`python scripts/benchmark.py`):

| Version                                     | Time (ms) | Speedup (vs. pure Python) |
| :------------------------------------------ | --------: | ------------------------: |
| Pure Python                                 |    1499.7 |                      1.0x |
| NumPy                                       |     566.3 |                      2.6x |
| Rust (1 core) -> Python lists               |      38.2 |                     39.3x |
| Rust (1 core) -> NumPy array                |      34.7 |                     43.2x |
| Rust (all cores) -> NumPy array             |       3.2 |                    473.4x |
| Rust (all cores) + shortcut -> NumPy array  |       1.1 |                   1378.5x |

With `max_iter = 1000` (`python scripts/benchmark.py --max-iter 1000`):

| Version                                     | Time (ms) | Speedup (vs. pure Python) |
| :------------------------------------------ | --------: | ------------------------: |
| Pure Python                                 |   12873.6 |                      1.0x |
| NumPy                                       |    5072.5 |                      2.5x |
| Rust (1 core) -> Python lists               |     306.5 |                     42.0x |
| Rust (1 core) -> NumPy array                |     298.2 |                     43.2x |
| Rust (all cores) -> NumPy array             |      24.9 |                    517.7x |
| Rust (all cores) + shortcut -> NumPy array  |       3.3 |                   3959.5x |

The times change a little from run to run, and more on other computers or on battery.

The NumPy version is slower than it could be: in each step it creates about ten temporary arrays as large as the image, and writing them to memory and reading them back takes most of its time.

The two "1 core" Rust rows do the same computation. Returning a NumPy array saves the time for building 768 Python lists: about 3.5 ms with `max_iter = 100` and about 8 ms with `max_iter = 1000`. The difference grows because Python reuses ready-made objects for the numbers -5 to 256; with `max_iter = 1000`, larger counts need new objects.

On all cores, Rust is 11 to 12 times faster than on one core. The 16 threads run on 8 cores, so two threads share each core, and with all cores busy each core runs at a lower clock speed.

The last row uses the shortcut from "How it works": points inside the main cardioid or the period-2 bulb skip the loop. It is the only row that does less work than the others, so its speedup comes from a faster method, not from a faster language. On all cores, the shortcut makes Rust 2.9 times faster with `max_iter = 100` (3.2 ms to 1.1 ms) and 7.5 times faster with `max_iter = 1000` (24.9 ms to 3.3 ms). The gain grows with `max_iter`, because each skipped point would need `max_iter` steps. The remaining time is mostly points of the set outside the two shapes, and points near the edge of the set, which need many steps before they escape.

## Python functions

- `mandel_rs.step(zx, zy, cx, cy)`: one step of the rule. Returns the new `z` as a tuple `(zx, zy)`.
- `mandel_rs.escape_count(cx, cy, max_iter)`: the escape count for the point `c = cx + cy*i`.
- `mandel_rs.escape_count_fast(cx, cy, max_iter)`: the same count as escape_count, but returns max_iter at once for points inside the main cardioid or the period-2 bulb.
- `mandel_rs.in_cardioid_or_bulb(cx, cy)`: True if the point is inside the main cardioid or the period-2 bulb. These points are in the set.
- `mandel_rs.row_counts(n_cols, x_min, x_max, cy, max_iter)`: the escape counts for one row of `n_cols` pixels, from left to right, as a list.
- `mandel_rs.image_counts(n_cols, n_rows, x_min, x_max, y_min, y_max, max_iter)`: the escape counts for the whole image, as a list of `n_rows` rows (top row first). Each row is a list of `n_cols` counts.
- `mandel_rs.image_counts_array(n_cols, n_rows, x_min, x_max, y_min, y_max, max_iter)`: the same counts as `image_counts`, as a NumPy array of shape `(n_rows, n_cols)` with type `uint32`. Faster, because Rust doesn't build a Python list for each row.
- `mandel_rs.image_counts_parallel(n_cols, n_rows, x_min, x_max, y_min, y_max, max_iter)`: the same NumPy array as `image_counts_array`, but the rows are computed in parallel on all CPU cores (Rust library rayon).
- `mandel_rs.image_counts_fast(n_cols, n_rows, x_min, x_max, y_min, y_max, max_iter)`: the same NumPy array as image_counts_parallel, with escape_count_fast for each pixel. `scripts/draw.py` uses this one.
- `mandel_rs.smooth_count(cx, cy, max_iter)`: the fractional count for one point (see "How it works"); max_iter for points that don't escape.
- `mandel_rs.image_smooth(n_cols, n_rows, x_min, x_max, y_min, y_max, max_iter)`: smooth_count for the whole image, as a NumPy array of float64, computed on all CPU cores.

The five image functions (`image_counts`, `image_counts_array`, `image_counts_parallel`, `image_counts_fast`, `image_smooth`) release Python's GIL while they compute, so other Python threads can run at the same time.

## Scripts

- `scripts/step_demo.py`: prints the first four steps of the rule for `c = 1` and `c = i`.
- `scripts/escape_demo.py`: prints the escape count for five points, with `max_iter = 100`.
- `scripts/row_demo.py`: prints the escape counts for three short rows, and the Mandelbrot set as text in the terminal.
- `scripts/image_demo.py`: prints the counts for a 4 × 3 image, and the Mandelbrot set as text, using `image_counts`.
- `scripts/image_array_demo.py`: prints the NumPy array from `image_counts_array` for a 4 × 3 image, and checks that it has the same counts as `image_counts`.
- `scripts/image_parallel_demo.py`: prints the NumPy array from `image_counts_parallel` for a 4 × 3 image, and checks that it has the same counts as `image_counts_array`.
- `scripts/draw.py`: computes the escape counts and saves the image as PNG. See "Run" for the options.
- `scripts/mandel_py.py`: the same computation in pure Python, for the speed comparison. Run it directly to check that it gives the same counts as the Rust module.
- `scripts/mandel_np.py`: the same computation with NumPy, for the speed comparison. Each step works on all pixels at once. Run it directly to check that it gives the same counts as the Rust module.
- `scripts/benchmark.py`: measures the time of the Rust, NumPy and pure Python versions for the same image and prints a table. Options: `--n-cols`, `--max-iter`, `--repeats` (see `--help`).
- `scripts/gil_demo.py`: measures one call of `image_counts_array`, two calls one after the other, and two calls in two threads. Because the Rust functions release the GIL, the two threads take about as long as one call.

## Project layout

```text
Cargo.toml                Rust package settings and dependencies
Cargo.lock                exact versions of the Rust dependencies
pyproject.toml            build settings for maturin and pip
src/lib.rs                Rust code of the Python module mandel_rs
scripts/draw.py           draws the image as PNG (see "Run")
scripts/*_demo.py         small demos of the functions in mandel_rs
scripts/mandel_py.py      pure Python version of the computation
scripts/mandel_np.py      NumPy version of the computation
scripts/benchmark.py      measures the speed of the three versions
docs/                     images for this README
LICENSE                   MIT license text
.github/workflows/ci.yml  CI: builds the module and runs the tests on GitHub
```

## Contributing

See [CONTRIBUTING.md](CONTRIBUTING.md).

## License

MIT, see [LICENSE](LICENSE).
