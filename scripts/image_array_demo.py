"""Shows the NumPy array from image_counts_array and checks it against image_counts."""

import numpy as np

import mandel_rs

counts = mandel_rs.image_counts_array(4, 3, -2.0, 0.5, -1.2, 1.2, 100)
print(type(counts), counts.shape, counts.dtype)
print(counts)

args = (800, 768, -2.0, 0.5, -1.2, 1.2, 100)
same = np.array_equal(
    mandel_rs.image_counts_array(*args), mandel_rs.image_counts(*args)
)
print("same as image_counts:", same)
