from database import AnnotationModel


def test_mask_fills_the_rounded_segmentation():
    square = [1.2, 1.2, 4.4, 1.2, 4.4, 3.6, 1.2, 3.6]

    mask = AnnotationModel(width=8, height=6, segmentation=[square]).mask()

    assert mask.shape == (6, 8)
    assert mask[1:5, 1:5].all()
    assert mask.sum() == 16
