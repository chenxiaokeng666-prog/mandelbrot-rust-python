"""Tests for converting escape counts to RGBA bytes."""

import numpy as np
import pytest

from coloring import to_rgba


def test_rgba_shape_and_dtype():
    """Keep the row and column order and add four byte channels."""
    counts = np.array([[1, 2, 8], [4, 8, 1]])
    rgba = to_rgba(counts, max_iter=8)
    assert rgba.shape == (2, 3, 4)
    assert rgba.dtype == np.uint8


@pytest.mark.parametrize("cmap_name", ["magma", "gray"])
def test_inside_and_first_escape_colors(cmap_name):
    """Only points inside the set should be black, even on a black-to-white scale."""
    counts = np.array([[1, 4, 8], [8, 2, 1]])
    rgba = to_rgba(counts, max_iter=8, cmap_name=cmap_name)
    assert np.all(rgba[counts == 8] == [0, 0, 0, 255])
    assert np.all(np.any(rgba[counts == 1, :3] != 0, axis=1))


def test_unknown_colormap():
    """Reject an unregistered colormap name."""
    with pytest.raises(KeyError):
        to_rgba(np.array([[1, 2]]), max_iter=8, cmap_name="not-a-colormap")
