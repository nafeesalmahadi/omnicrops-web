"""Runs OmniNet-LG. The photo is prepared in the same way as in training:
256 x 256 pixels, RGB. The model file itself does the step from 256 to 224 pixels."""
import json
import threading
import time

import cv2
import numpy as np
from django.conf import settings

from .. import knowledge


class ModelNotReady(Exception):
    pass


class BadPhoto(Exception):
    pass


class Engine:
    def __init__(self):
        self.lock = threading.Lock()
        self.session = None
        self.info = {}

    def load(self):
        if self.session:
            return self
        with self.lock:
            if self.session:
                return self
            path, info = settings.MODEL_DIR / settings.MODEL_FILE, settings.MODEL_DIR / "model_info.json"
            missing = [p.name for p in (path, info) if not p.exists()]
            if missing:
                raise ModelNotReady(f"Missing in the folder {settings.MODEL_DIR}: {', '.join(missing)}")
            data = json.loads(info.read_text(encoding="utf-8"))
            wrong = [c for c in data.get("classes", []) if c not in knowledge.KEYS]
            if wrong or not data.get("classes"):
                raise ModelNotReady(f"model_info.json has class names that the website does not know: {wrong[:3]}")
            import onnxruntime as ort
            try:
                session = ort.InferenceSession(str(path), providers=["CPUExecutionProvider"])
            except Exception as error:
                raise ModelNotReady(f"The model file could not be opened: {str(error)[:200]}") from error
            inp = session.get_inputs()[0]
            dtype = np.uint8 if "uint8" in inp.type else np.float32
            out = session.run(None, {inp.name: np.zeros((1, 256, 256, 3), dtype)})[0]
            if out.shape != (1, len(data["classes"])):
                raise ModelNotReady(f"The model gives {out.shape} values but model_info.json has {len(data['classes'])} classes.")
            self.info, self.input, self.dtype, self.session = data, inp.name, dtype, session
        return self

    @property
    def ready(self):
        try:
            self.load()
            return True
        except ModelNotReady:
            return False

    @property
    def limit(self):
        """The lowest confidence at which the site calls an answer safe."""
        return float(self.info.get("min_confidence", .77))

    def run(self, image256):
        return self.session.run(None, {self.input: image256[None].astype(self.dtype)})[0][0].astype(float)

    def predict(self, photo, crop=""):
        """photo: RGB picture. crop: name of the crop if the user knows it."""
        self.load()
        start = time.perf_counter()
        p = self.run(to256(photo))
        ms = 1000 * (time.perf_counter() - start)
        keys = self.info["classes"]
        free, share = keys[int(p.argmax())], 1.0
        if crop:
            keep = np.array([knowledge.get(k)["crop"] == crop for k in keys])
            if keep.any():
                share = float(p[keep].sum())
                p = np.where(keep, p, 0) / max(share, 1e-9)
        order = [int(i) for i in np.argsort(-p)[:3] if p[i] > 0]
        best = keys[order[0]]
        return {
            "class_key": best,
            "confidence": float(p[order[0]]),
            # If the crop is given the model must also agree with it to at least one half.
            "sure": bool(p[order[0]] >= self.limit and share >= .5),
            "field_tested": best in self.info.get("field_tested_classes", []),
            "top": [[keys[i], round(float(p[i]), 6)] for i in order],
            "free_class_key": free if free != best else "",
            "model_name": self.info.get("model", "OmniNet-LG"),
            "time_ms": round(ms, 1),
        }


def read_photo(data):
    """File content -> RGB picture. The turn that phones save in the file is applied."""
    picture = cv2.imdecode(np.frombuffer(data, np.uint8), cv2.IMREAD_COLOR)
    if picture is None:
        raise BadPhoto("not an image")
    return cv2.cvtColor(picture, cv2.COLOR_BGR2RGB)


def to256(photo):
    way = cv2.INTER_AREA if min(photo.shape[:2]) > 256 else cv2.INTER_LINEAR
    return cv2.resize(photo, (256, 256), interpolation=way)


def to_jpeg(photo, longest=1400, quality=90):
    """A new JPEG without the hidden data of the camera, such as the place where it was taken."""
    h, w = photo.shape[:2]
    s = min(1, longest / max(h, w))
    if s < 1:
        photo = cv2.resize(photo, (max(1, round(w * s)), max(1, round(h * s))), interpolation=cv2.INTER_AREA)
    ok, data = cv2.imencode(".jpg", cv2.cvtColor(photo, cv2.COLOR_RGB2BGR), [cv2.IMWRITE_JPEG_QUALITY, quality])
    return data.tobytes()


engine = Engine()
