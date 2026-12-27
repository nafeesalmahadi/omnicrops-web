"""The numbers of the paper that the website shows. Change them here if the paper changes."""
LAB, FIELD_BEFORE, FIELD_AFTER = 98.90, 45.16, 78.34
FIELD_PHOTOS, LAB_PHOTOS, FIELD_CLASSES, CROPS, CLASSES = "2,881", "3,487", 28, 14, 38
PARAMETERS = 58.2
# model, million parameters, lab accuracy, field accuracy without field photos, after adaptation (3-fold test)
MODELS = [dict(name=n, size=s, lab=a, before=b, after=c) for n, s, a, b, c in [
    ("OmniNet-LG", 58.2, 98.90, 45.16, 78.34), ("ViT-Base", 85.8, 99.23, 41.13, 77.89), ("OmniNet-CS", 59.0, 98.64, 44.95, 77.40),
    ("ConvNeXt-Tiny", 27.8, 99.02, 44.91, 76.74), ("OmniNet-EV", 29.4, 98.32, 38.60, 73.00), ("Swin-Tiny", 27.5, 98.94, 41.62, 72.89),
    ("EfficientNetV2-S", 20.2, 98.48, 33.63, 68.41), ("ResNet-50", 23.6, 93.89, 24.68, 42.94)]]
SHOTS = [dict(label=l, value=v) for l, v in (("0", 43.28), ("5", 59.35), ("10", 63.80), ("20", 68.07), ("All", 78.34))]
