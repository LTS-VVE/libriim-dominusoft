"""Checks for uploaded covers and category photos."""
from django.core.exceptions import ValidationError
from django.core.validators import FileExtensionValidator

IMAGE_TYPES = ["jpg", "jpeg", "png", "webp"]
MAX_IMAGE_MB = 2

validate_image_type = FileExtensionValidator(
    IMAGE_TYPES, message="Lejohen vetëm imazhe JPG, PNG ose WebP."
)


def validate_image_size(file):
    if file.size > MAX_IMAGE_MB * 1024 * 1024:
        raise ValidationError(f"Imazhi duhet të jetë më i vogël se {MAX_IMAGE_MB} MB.")
