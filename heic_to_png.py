import os

from PIL import Image

import pillow_heif

# Enable HEIC support in Pillow

pillow_heif.register_heif_opener()

input_folder = "heic"

output_folder = "png"

os.makedirs(output_folder, exist_ok=True)

for filename in os.listdir(input_folder):

    if filename.lower().endswith((".heic", ".heif")):

        input_path = os.path.join(input_folder, filename)

        output_name = os.path.splitext(filename)[0] + ".png"

        output_path = os.path.join(output_folder, output_name)

        with Image.open(input_path) as img:

            img.save(output_path, format="PNG")

print("Conversion complete.")