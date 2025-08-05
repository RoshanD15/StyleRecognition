from PIL import Image
import os
from tkinter import Tk, filedialog

# Hide main tkinter window
Tk().withdraw()

file_paths = filedialog.askopenfilenames(
    title="Select a screenshot to crop (should be a 4x4 grid)",
    filetypes=[("PNG Images", "*.png"), ("JPEG Images", "*.jpg;*.jpeg")]
)

if not file_paths:
    print("No files selected!")
    exit()

cols = 4
rows = 4
output_dir = "grid_crops"
os.makedirs(output_dir, exist_ok=True)

for file_path in file_paths:
    img = Image.open(file_path)
    width, height = img.size
    img_w = width // cols
    img_h = height // rows

    base_name = os.path.splitext(os.path.basename(file_path))[0]
    count = 0
    for row in range(rows):
        for col in range(cols):
            left = col * img_w
            upper = row * img_h
            right = left + img_w
            lower = upper + img_h
            crop = img.crop((left, upper, right, lower))
            if crop.mode == 'RGBA':
                crop = crop.convert('RGB')
            crop.save(f"{output_dir}/{base_name}_r{row}_c{col}.jpg")
            count += 1

    print(f"Cropped {count} images from {file_path}")

print("All done!")