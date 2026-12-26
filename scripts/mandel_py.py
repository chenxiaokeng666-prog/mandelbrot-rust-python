"""Pure Python version of the computation in mandel_rs, for the speed comparison."""


def escape_count(cx, cy, max_iter):
    """Number of steps until z gets larger than 2, for the point c = cx + cy*i.

    Returns max_iter if z stays small for max_iter steps.
    """
    zx = 0.0
    zy = 0.0
    n = 0
    # |z| > 2 is the same as (zx*zx) + (zy*zy) > 4 (without square root)
    while n < max_iter and (zx * zx) + (zy * zy) <= 4:
        zx, zy = (zx * zx) - (zy * zy) + cx, 2.0 * zx * zy + cy
        n += 1
    return n


def row_counts(n_cols, x_min, x_max, cy, max_iter):
    """Escape counts for one row of n_cols pixels at height cy, from left to right.
    The row covers x_min..x_max and has `n_cols` pixels.
    Returns one count per pixel, from left to right.
    """
    # width of one pixel on the plane
    dx = (x_max - x_min) / n_cols
    counts = []
    for col in range(n_cols):
        # + 0.5: the middle of each pixel
        cx = x_min + ((col + 0.5) * dx)
        counts.append(escape_count(cx, cy, max_iter))
    return counts


def image_counts(n_cols, n_rows, x_min, x_max, y_min, y_max, max_iter):
    """Escape counts for the whole image: a list of n_rows rows, top row first.
    The image covers x_min..x_max (left to right) and y_min..y_max (bottom to top).
    Returns a list of rows, top row first. Each row is a list of counts.
    """
    # height of one row on the plane
    dy = (y_max - y_min) / n_rows
    rows = []
    for row in range(n_rows):
        # start at the top (y_max) and go down; + 0.5 = middle of the row
        cy = y_max - (row + 0.5) * dy
        rows.append(row_counts(n_cols, x_min, x_max, cy, max_iter))
    return rows


if __name__ == "__main__":
    # runs only with "python scripts/mandel_py.py", not when another script imports this file
    import mandel_rs

    args = (80, 40, -2.0, 0.5, -1.2, 1.2, 100)
    py = image_counts(*args)
    rs = mandel_rs.image_counts(*args)
    print("rows:", len(py), len(rs))
    print("cols:", len(py[0]), len(rs[0]))
    print("same counts as Rust:", py == rs)
