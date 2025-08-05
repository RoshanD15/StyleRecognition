try:
    import torch
    from torchvision import models, transforms
    from PIL import Image
    import os
    from tkinter import Tk, filedialog
    import matplotlib.pyplot as plt
    import numpy as np

    MODEL_PATH = "brand_classifier.pth"
    DATA_DIR = "C:/Users/super/OneDrive/Desktop/Projects/Data"

    classes = sorted([d for d in os.listdir(DATA_DIR) if os.path.isdir(os.path.join(DATA_DIR, d))])
    print("Loaded classes:", classes)

    preprocess = transforms.Compose([
        transforms.Resize((224, 224)),
        transforms.ToTensor(),
        transforms.Normalize([0.485, 0.456, 0.406],
                             [0.229, 0.224, 0.225]),
    ])

    model = models.resnet18()
    model.fc = torch.nn.Linear(model.fc.in_features, len(classes))
    model.load_state_dict(torch.load(MODEL_PATH, map_location='cpu'))
    model.eval()

    def predict_and_saliency(img_path):
        img = Image.open(img_path).convert('RGB')
        x = preprocess(img).unsqueeze(0).requires_grad_()
        # Forward
        output = model(x)
        pred_idx = torch.argmax(output, 1).item()
        pred_class = classes[pred_idx]

        # Saliency: Get gradient w.r.t. input image for predicted class
        model.zero_grad()
        output[0, pred_idx].backward()

        saliency, _ = torch.max(x.grad.data.abs(), dim=1)  # (1, 224, 224)
        saliency = saliency.squeeze().cpu().numpy()

        # Normalize for visualization
        saliency = (saliency - saliency.min()) / (saliency.max() - saliency.min() + 1e-8)

        # Display
        fig, ax = plt.subplots(1, 2, figsize=(10, 5))
        # Original image
        ax[0].imshow(img.resize((224, 224)))
        ax[0].set_title(f"Original: {os.path.basename(img_path)}")
        ax[0].axis('off')
        # Saliency overlay
        ax[1].imshow(img.resize((224, 224)))
        ax[1].imshow(saliency, cmap='hot', alpha=0.6)
        ax[1].set_title(f"Saliency Map (Class: {pred_class})")
        ax[1].axis('off')
        plt.tight_layout()
        plt.show()

        return pred_class

    Tk().withdraw()
    print("About to show file picker...")
    img_path = filedialog.askopenfilename(
        title="Select an image for brand prediction",
        filetypes=[("Image Files", "*.png;*.jpg;*.jpeg;*.bmp")]
    )

    if img_path:
        pred = predict_and_saliency(img_path)
        print(f"Prediction for {img_path}: {pred}")
    else:
        print("No file selected. Exiting.")

except Exception as e:
    print("ERROR:", e)
    import traceback
    traceback.print_exc()
    input("Press Enter to close...")