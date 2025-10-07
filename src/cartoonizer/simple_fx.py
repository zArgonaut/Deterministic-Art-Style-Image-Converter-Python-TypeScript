from PIL import Image
import cv2
import numpy as np
from .ops import to_cv, to_pil, binarizar_bordas_adaptativo, quantizar_cores_lab_kmeans

def bordas(img_pil: Image.Image,
           metodo_borda: str = "canny",
           sigma_xdog: float = 0.9,
           borda_percentil: float = 88.0,
           canny_sigma: float = 0.30,
           espessura_borda: int = 2,
           inverter: bool = False,
           **_):
    bgr = to_cv(img_pil)
    gray = cv2.cvtColor(bgr, cv2.COLOR_BGR2GRAY)
    edges = binarizar_bordas_adaptativo(gray, metodo=metodo_borda, sigma_xdog=sigma_xdog,
                                        percentil=borda_percentil, canny_sigma=canny_sigma,
                                        dilatacao=espessura_borda)
    if inverter:
        edges = cv2.bitwise_not(edges)
    out = np.full((*edges.shape, 3), 255, np.uint8)
    out[edges == 255] = (0, 0, 0)
    return to_pil(out)

def quantizacao(img_pil: Image.Image,
                k_cores: int = 9,
                ms_sp: int = 10,
                ms_sr: int = 18,
                ms_level: int = 1,
                bilateral_d: int = 7,
                bilateral_sigma_c: float = 60.0,
                bilateral_sigma_s: float = 60.0,
                **_):
    bgr = to_cv(img_pil)
    base = bgr
    if ms_sp > 0 and ms_sr > 0:
        base = cv2.pyrMeanShiftFiltering(base, sp=int(ms_sp), sr=int(ms_sr), maxLevel=int(ms_level))
    if bilateral_d > 0:
        base = cv2.bilateralFilter(base, d=int(bilateral_d),
                                   sigmaColor=float(bilateral_sigma_c),
                                   sigmaSpace=float(bilateral_sigma_s))
    out = quantizar_cores_lab_kmeans(base, k=int(k_cores), tentativas=3)
    return to_pil(out)
