import argparse
import os

from PIL import Image

import pillow_heif

# Enable HEIC support in Pillow
pillow_heif.register_heif_opener()

script_folder = os.path.dirname(os.path.abspath(__file__))

parser = argparse.ArgumentParser(description="Convert HEIC/HEIF images to JPEG (quality 95).")
parser.add_argument("input_folder", nargs="?", default=os.path.join(script_folder, "heic"),
                    help="folder containing .heic/.heif files (default: ./heic next to this script)")
parser.add_argument("output_folder", nargs="?", default=os.path.join(script_folder, "jpeg"),
                    help="folder to write .jpg files to (default: ./jpeg next to this script)")
args = parser.parse_args()

input_folder = os.path.abspath(args.input_folder)
output_folder = os.path.abspath(args.output_folder)

if not os.path.isdir(input_folder):
    parser.error(f"input folder not found: {input_folder}")

os.makedirs(output_folder, exist_ok=True)

files = sorted(f for f in os.listdir(input_folder) if f.lower().endswith((".heic", ".heif")))
total = len(files)

print(f"Input:  {input_folder}")
print(f"Output: {output_folder}")
print(f"Found {total} HEIC/HEIF file(s).\n")

BAR_WIDTH = 40
JPEG_QUALITY = 95


def show_progress(done, total):
    fraction = done / total if total else 1
    filled = int(BAR_WIDTH * fraction)
    bar = "#" * filled + "-" * (BAR_WIDTH - filled)
    print(f"\r[{bar}] {fraction:4.0%}  {done}/{total}", end="", flush=True)


converted = skipped = failed = 0

show_progress(0, total)

for i, filename in enumerate(files, start=1):

    input_path = os.path.join(input_folder, filename)

    output_name = os.path.splitext(filename)[0] + ".jpg"

    output_path = os.path.join(output_folder, output_name)

    if os.path.exists(output_path):
        skipped += 1
    else:
        try:
            with Image.open(input_path) as img:
                # JPEG has no alpha channel; keep EXIF (date, location) and the colour profile.
                # subsampling=0 keeps full colour resolution instead of the default 4:2:0.
                img.convert("RGB").save(
                    output_path,
                    format="JPEG",
                    quality=JPEG_QUALITY,
                    subsampling=0,
                    exif=img.info.get("exif", b""),
                    icc_profile=img.info.get("icc_profile"),
                )
            converted += 1
        except Exception as e:
            # Print the error on its own line, then redraw the bar below it
            print(f"\rFAILED {filename}: {e}".ljust(BAR_WIDTH + 20))
            failed += 1

    show_progress(i, total)

print(f"\n\nConversion complete. Converted: {converted}, skipped: {skipped}, failed: {failed}.")
