from base64 import b64encode
from io import BytesIO
from typing import List

from PIL.Image import Image, new
from pdf2image import convert_from_bytes

from libdocgpt.io_utils import read_binary


def to_images(pdf_bytes: bytes, *args, **kwargs) -> List[Image]:
    return convert_from_bytes(pdf_bytes, *args, dpi=300, **kwargs)


def cat_images(images: List[Image], direction='vertical') -> Image:
    if not images:
        raise ValueError("No images to concatenate")

    if direction not in ('vertical', 'horizontal'):
        raise ValueError("Direction should be either 'vertical' or 'horizontal'")

    width = max(image.width for image in images)
    height = sum(image.height for image in images)
    new_image = new('RGB', (width, height))
    offset = (lambda img, offset: (0, offset))

    if direction == 'horizontal':
        width = sum(image.width for image in images)
        height = max(image.height for image in images)
        new_image = new('RGB', (width, height))
        offset = (lambda img, offset: (offset, 0))

    current_offset = 0
    for image in images:
        new_image.paste(image, offset(image, current_offset))
        current_offset += image.height if direction == 'vertical' else image.width

    return new_image


def to_bytes(image: Image) -> bytes:
    file = BytesIO()
    image.save(file, format='JPEG')
    return file.getvalue()


def to_url(jpeg_bytes: bytes) -> str:
    base64_image = b64encode(jpeg_bytes).decode("utf-8")
    return f"data:image/jpeg;base64,{base64_image}"


def pdf_to_url(pdf_bytes: bytes) -> str:
    return to_url(to_bytes(cat_images(to_images(pdf_bytes))))


if __name__ == '__main__':
    example_images = to_images(read_binary("example.pdf"))
    composite_image = cat_images(example_images, )
    image_bytes = to_bytes(composite_image)
    image_url = to_url(image_bytes)
    print(image_url)
    composite_image.show()
