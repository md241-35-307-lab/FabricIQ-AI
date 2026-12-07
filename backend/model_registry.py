"""Keeps several YOLO models available. Every .pt file in the weights folder is one model;
a model is loaded the first time it is used and then kept in memory."""
import glob
import os

_w = os.getenv("YOLO_WEIGHTS", "weights/defects.pt")
WEIGHTS_DIR = os.path.dirname(_w) or "weights"
DEFAULT = os.path.splitext(os.path.basename(_w))[0]      # e.g. "defects"
_cache, _errors = {}, {}


def available():
    """Names (file names without .pt) of the models in the weights folder."""
    return sorted(os.path.splitext(os.path.basename(p))[0] for p in glob.glob(os.path.join(WEIGHTS_DIR, "*.pt")))


def resolve(name):
    """Only names of real files in the weights folder are accepted; anything else gives the default model."""
    names = available()
    if name in names:
        return name
    if DEFAULT in names:
        return DEFAULT
    return names[0] if names else DEFAULT


def get(name=None):
    """Returns (model or None, error or None, name actually used)."""
    name = resolve(name)
    if name in _cache:
        return _cache[name], None, name
    if name in _errors:
        return None, _errors[name], name
    path = os.path.join(WEIGHTS_DIR, name + ".pt")
    if not os.path.exists(path):
        _errors[name] = f"weights file not found at {path}"
        return None, _errors[name], name
    try:
        from ultralytics import YOLO
        _cache[name] = YOLO(path)
        return _cache[name], None, name
    except Exception as e:
        _errors[name] = f"{type(e).__name__}: {str(e)[:160]}"
        print("AI model could not be loaded:", name, e)
        return None, _errors[name], name
