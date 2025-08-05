import cv2
import numpy as np
import os
from PIL import Image
from tkinter import Tk, filedialog

# Hide main tkinter window
Tk().withdraw()

file_paths = filedialog.askopenfilenames(
    title="Select screenshot(s)",
    filetypes=[("PNG Images", "*.png"), ("JPEG Images", "*.jpg;*.jpeg")]
)

if not file_paths:
    print("No files selected!")
    exit()

rows = 5  # Set to match your screenshot rows!
output_dir = "crops"
os.makedirs(output_dir, exist_ok=True)

for file_path in file_paths:
    img = cv2.imread(file_path)
    height, width = img.shape[:2]
    row_height = height // rows
    base_name = os.path.splitext(os.path.basename(file_path))[0]
    img_count = 0

    for row in range(rows):
        y1 = row * row_height
        y2 = (row + 1) * row_height if row < rows - 1 else height
        row_img = img[y1:y2, 0:width]

        # --- Projection-based vertical splitting ---
        gray = cv2.cvtColor(row_img, cv2.COLOR_BGR2GRAY)
        vertical_sum = np.sum(gray, axis=0)

        # Find likely borders: columns where intensity is much lower than the mean
        threshold = np.percentile(vertical_sum, 15)  # Lower percentile = more aggressive splitting
        border_indices = np.where(vertical_sum < threshold)[0]

        # Group border indices into splits
        splits = []
        last = -100
        for idx in border_indices:
            if idx - last > 10:  # 10px gap means a new border
                splits.append(idx)
            last = idx

        # Always include start and end of row
        splits = [0] + splits + [row_img.shape[1]]

        # Debug: Draw splitting lines
        debug_img = row_img.copy()
        for x in splits:
            cv2.line(debug_img, (x, 0), (x, row_img.shape[0]-1), (0, 255, 0), 2)
        

        # Crop between splits
        for i in range(len(splits) - 1):
            left = splits[i]
            right = splits[i+1]
            if right - left > 50:  # Only keep wide enough crops
                crop = row_img[:, left:right]
                crop_rgb = cv2.cvtColor(crop, cv2.COLOR_BGR2RGB)
                pil_img = Image.fromarray(crop_rgb)
                if pil_img.mode == 'RGBA':
                    pil_img = pil_img.convert('RGB')
                pil_img.save(f"{output_dir}/{base_name}_r{row}_c{img_count:02d}.jpg")
                img_count += 1

    print(f"Cropped {img_count} images from {file_path}")

print("All done!")