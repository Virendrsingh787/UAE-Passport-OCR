
import pytest
import cv2
import numpy as np

from src.preprocessing.image_preprocessing import preprocess_image


def test_valid_image(tmp_path):

    image_path = tmp_path / "passport.jpg"

    image = np.ones((300, 400, 3), dtype=np.uint8) * 255

    cv2.putText(
        image,
        "PASSPORT",
        (50, 150),
        cv2.FONT_HERSHEY_SIMPLEX,
        1,
        (0, 0, 0),
        2
    )

    cv2.imwrite(str(image_path), image)

    result = preprocess_image(str(image_path))

    assert "original" in result
    assert "grayscale" in result
    assert "denoised" in result
    assert "enhanced" in result
    assert "threshold" in result


def test_missing_image():

    with pytest.raises(FileNotFoundError):
        preprocess_image("missing.jpg")


def test_invalid_extension(tmp_path):

    file_path = tmp_path / "sample.txt"
    file_path.write_text("sample")

    with pytest.raises(ValueError):
        preprocess_image(str(file_path))


def test_invalid_image_content(tmp_path):

    file_path = tmp_path / "invalid.jpg"
    file_path.write_text("not an image")

    with pytest.raises(ValueError):
        preprocess_image(str(file_path))
