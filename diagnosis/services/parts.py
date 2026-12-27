"""Shows which parts of the photo the answer depends on: cover one part, ask the model again
and see how far the confidence falls. It needs no Grad-CAM and works with the ONNX file."""
import cv2
import numpy as np

from .engine import engine, to256

GRID, SIZE = 7, 64


def parts_map(photo, class_key):
    engine.load()
    image = to256(photo)
    k = engine.info["classes"].index(class_key)
    base = engine.run(image)[k]
    fill = np.array([int(v) for v in image.reshape(-1, 3).mean(0)], np.uint8)
    drop, count = np.zeros((256, 256), np.float32), np.zeros((256, 256), np.float32)
    for y in np.linspace(0, 256 - SIZE, GRID).astype(int):
        for x in np.linspace(0, 256 - SIZE, GRID).astype(int):
            covered = image.copy()
            covered[y:y + SIZE, x:x + SIZE] = fill
            drop[y:y + SIZE, x:x + SIZE] += max(0., base - engine.run(covered)[k])
            count[y:y + SIZE, x:x + SIZE] += 1
    m = cv2.GaussianBlur(drop / count, (0, 0), 12)
    top = float(m.max())
    h, w = photo.shape[:2]
    m = cv2.resize(m / top if top > .01 else m * 0, (w, h), interpolation=cv2.INTER_CUBIC).clip(0, 1)[..., None]
    grey = cv2.cvtColor(cv2.cvtColor(photo, cv2.COLOR_RGB2GRAY), cv2.COLOR_GRAY2RGB).astype(np.float32) * .55
    return (photo * m + grey * (1 - m)).clip(0, 255).astype(np.uint8), top
