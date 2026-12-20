"""Measures the time of the Rust, NumPy and pure Python versions."""

import argparse
import os
import time
import mandel_rs
import mandel_np
import mandel_py


def best_time(func, func_args, repeats):
    """Runs func(*func_args) `repeats` times and returns the shortest time in seconds."""
    times = []
    for _ in range(repeats):
        start = time.perf_counter()
        func(*func_args)
        times.append(time.perf_counter() - start)
    return min(times)


def format_plain_table(rows, t_python):
    """Formats benchmark rows as a plain-text aligned table."""
    lines = [f"{'version':<27}{'time (ms)':>11}{'vs Python':>12}"]
    for name, t in rows:
        lines.append(f"{name:<27}{t * 1000:>11.1f}{t_python / t:>11.1f}x")
    return "\n".join(lines)


def format_markdown_table(rows, t_python):
    """Formats benchmark rows as a Markdown table matching the README format."""
    name_w = max(len("Version"), *(len(name) for name, _ in rows))
    time_w = len("Time (ms)")
    speed_w = len("Speedup (vs. pure Python)")
    lines = [
        f"| {'Version':<{name_w}} | {'Time (ms)':>{time_w}} | {'Speedup (vs. pure Python)':>{speed_w}} |",
        f"| :{'-' * (name_w - 1)} | {'-' * (time_w - 1)}: | {'-' * (speed_w - 1)}: |",
    ]
    for name, t in rows:
        time_str = f"{t * 1000:.1f}"
        speed_str = f"{t_python / t:.1f}x"
        lines.append(f"| {name:<{name_w}} | {time_str:>{time_w}} | {speed_str:>{speed_w}} |")
    return "\n".join(lines)


def main(argv=None):
    parser = argparse.ArgumentParser(
        description="Measure the time of the Rust, NumPy and pure Python versions.",
        formatter_class=argparse.ArgumentDefaultsHelpFormatter,
    )
    parser.add_argument("--n-cols", type=int, default=800, help="image width in pixels")
    parser.add_argument("--max-iter", type=int, default=100,
                        help="steps before a point counts as inside the set")
    parser.add_argument("--repeats", type=int, default=5,
                        help="runs for Rust and NumPy; the shortest time counts")
    parser.add_argument("--markdown", action="store_true",
                        help="print the table in Markdown format")
    args = parser.parse_args(argv)

    # the whole set, as in draw.py
    X_MIN, X_MAX = -2.0, 0.5
    Y_MIN, Y_MAX = -1.2, 1.2
    n_rows = round(args.n_cols * (Y_MAX - Y_MIN) / (X_MAX - X_MIN))
    image_args = (args.n_cols, n_rows, X_MIN, X_MAX, Y_MIN, Y_MAX, args.max_iter)

    print(f"image: {args.n_cols} x {n_rows} pixels, max_iter = {args.max_iter}")
    print(f"CPU threads: {os.cpu_count()}")

    t_rust = best_time(mandel_rs.image_counts, image_args, args.repeats)
    t_rust_array = best_time(mandel_rs.image_counts_array, image_args, args.repeats)
    t_rust_parallel = best_time(mandel_rs.image_counts_parallel, image_args, args.repeats)
    t_rust_fast = best_time(mandel_rs.image_counts_fast, image_args, args.repeats)
    t_numpy = best_time(mandel_np.image_counts, image_args, args.repeats)
    # pure Python is slow, so it runs only once
    t_python = best_time(mandel_py.image_counts, image_args, 1)

    print()
    if args.markdown:
        rows = [
            ("Pure Python", t_python),
            ("NumPy", t_numpy),
            ("Rust (1 core) -> Python lists", t_rust),
            ("Rust (1 core) -> NumPy array", t_rust_array),
            ("Rust (all cores) -> NumPy array", t_rust_parallel),
            ("Rust (all cores) + shortcut -> NumPy array", t_rust_fast),
        ]
        print(format_markdown_table(rows, t_python))
    else:
        rows = [
            ("pure Python", t_python),
            ("NumPy", t_numpy),
            ("Rust, Python lists", t_rust),
            ("Rust, NumPy array", t_rust_array),
            ("Rust, all cores", t_rust_parallel),
            ("Rust, all cores, shortcut", t_rust_fast),
        ]
        print(format_plain_table(rows, t_python))


if __name__ == "__main__":
    main()
