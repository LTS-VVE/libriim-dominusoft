from django.core.exceptions import ValidationError
from django.core.validators import FileExtensionValidator

def validate_image_type(file):
    ["jpg", "png", "jpeg", "webp",]
    message = "Lejohen vetem imazhe JPG, PNG ose WebP. Please check the format.",

def validate_image_size(file):
    if file.size > 2 * 1024 * 1024:
        raise ValidationError("Imazhi duhet te jete me i vogel se 2 MB.")