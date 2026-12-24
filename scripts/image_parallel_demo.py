"""Shows the NumPy array from image_counts_parallel and checks it against image_counts_array."""

import numpy as np

import mandel_rs

counts = mandel_rs.image_counts_parallel(4, 3, -2.0, 0.5, -1.2, 1.2, 100)

print(type(counts), counts.shape, counts.dtype)
print(counts)

args = (800, 768, -2.0, 0.5, -1.2, 1.2, 100)
same = np.array_equal(
    mandel_rs.image_counts_parallel(*args), mandel_rs.image_counts_array(*args)
)
print("same as image_counts_array:", same)
