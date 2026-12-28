import numpy as np

from database import AnnotationModel


def test_mask_fills_the_rounded_segmentation():
    square = [1.2, 1.2, 4.4, 1.2, 4.4, 3.6, 1.2, 3.6]

    mask = AnnotationModel(width=8, height=6, segmentation=[square]).mask()

    assert mask.shape == (6, 8)
    assert mask[1:5, 1:5].all()
    assert mask.sum() == 16


def test_draw_tints_only_the_annotated_pixels():
    square = [10, 20, 30, 20, 30, 40, 10, 40]
    canvas = np.zeros((60, 80, 3), dtype=np.uint8)

    AnnotationModel(width=80, height=60, segmentation=[square]).draw(canvas, "#ff0000", "cat")

    assert canvas[30, 20].tolist() == [127, 0, 0]
    assert canvas[50, 60].tolist() == [0, 0, 0]
