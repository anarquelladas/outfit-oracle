"""Quita el fondo de la foto de una prenda en el servidor, sin APIs de pago: U2-Net (version pequena, Apache-2.0) con onnxruntime."""
from functools import lru_cache
from pathlib import Path

import numpy as np
from PIL import Image, ImageFilter

MODEL = Path(__file__).resolve().parent.parent / "models" / "u2netp.onnx"
SIZE = 320
MEAN = np.array([0.485, 0.456, 0.406], dtype=np.float32)
STD = np.array([0.229, 0.224, 0.225], dtype=np.float32)


@lru_cache(maxsize=1)
def _session():
    import onnxruntime as ort

    opts = ort.SessionOptions()
    opts.intra_op_num_threads = 1  # la capa gratuita tiene poca CPU y poca RAM
    return ort.InferenceSession(str(MODEL), sess_options=opts, providers=["CPUExecutionProvider"])


def remove_background(img: Image.Image) -> Image.Image:
    """Devuelve la prenda en RGBA con el fondo transparente, recortada a su contenido."""
    rgb = img.convert("RGB")
    small = np.asarray(rgb.resize((SIZE, SIZE), Image.LANCZOS), dtype=np.float32) / 255.0
    small = (small - MEAN) / STD
    pred = _session().run(None, {"input.1": small.transpose(2, 0, 1)[None].astype(np.float32)})[0][0, 0]
    pred = (pred - pred.min()) / (pred.max() - pred.min() + 1e-8)
    mask = Image.fromarray((pred * 255).astype(np.uint8)).resize(rgb.size, Image.LANCZOS)
    # bordes limpios: contraste en la mascara y un pequeno suavizado
    m = np.asarray(mask, dtype=np.float32) / 255.0
    m = np.clip((m - 0.35) / 0.4, 0, 1)
    mask = Image.fromarray((m * 255).astype(np.uint8)).filter(ImageFilter.GaussianBlur(0.8))
    out = rgb.convert("RGBA")
    out.putalpha(mask)
    box = mask.point(lambda v: 255 if v > 20 else 0).getbbox()
    return out.crop(box) if box else out
