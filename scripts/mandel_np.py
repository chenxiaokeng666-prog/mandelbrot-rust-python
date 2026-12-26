"""NumPy version of the computation in mandel_rs, for the speed comparison."""

import numpy as np


def image_counts(n_cols, n_rows, x_min, x_max, y_min, y_max, max_iter):
    """Escape counts for the whole image, as a NumPy array of n_rows x n_cols."""
    # width and height of one pixel on the plane
    dx = (x_max - x_min) / n_cols
    dy = (y_max - y_min) / n_rows
    # middle of each column (left to right) and of each row (top to bottom)
    cx = x_min + (np.arange(n_cols) + 0.5) * dx
    cy = y_max - (np.arange(n_rows) + 0.5) * dy
    # two tables of n_rows x n_cols: the cx and the cy of every pixel
    cx_grid, cy_grid = np.meshgrid(cx, cy)
    # z starts at 0 for every pixel, and every count starts at 0
    zx = np.zeros_like(cx_grid)
    zy = np.zeros_like(cx_grid)
    counts = np.zeros(cx_grid.shape, dtype=np.int64)
    for _ in range(max_iter):
        # True for every pixel where z is still small
        active = zx * zx + zy * zy <= 4.0
        # z and c of these pixels only
        zx_a, zy_a = zx[active], zy[active]
        cx_a, cy_a = cx_grid[active], cy_grid[active]
        # one step for these pixels, the same formula as in Rust
        zx[active] = zx_a * zx_a - zy_a * zy_a + cx_a
        zy[active] = 2.0 * zx_a * zy_a + cy_a
        counts[active] += 1
    return counts


if __name__ == "__main__":
    # runs only with "python scripts/mandel_np.py", not when another script imports this file
    import mandel_rs

    print(image_counts(4, 3, -2.0, 0.5, -1.2, 1.2, 100))
    args = (800, 768, -2.0, 0.5, -1.2, 1.2, 100)
    same = np.array_equal(image_counts(*args), mandel_rs.image_counts(*args))
    print("same counts as Rust:", same)
