from typing import Tuple
import numpy as np
import cv2
from PIL import Image

def to_cv(img_pil: Image.Image) -> np.ndarray:
    arr = np.array(img_pil, dtype=np.uint8)
    return cv2.cvtColor(arr, cv2.COLOR_RGB2BGR)

def to_pil(img_bgr: np.ndarray) -> Image.Image:
    rgb = cv2.cvtColor(img_bgr, cv2.COLOR_BGR2RGB)
    return Image.fromarray(rgb)

def _guided_filter_ok() -> bool:
    return hasattr(cv2, "ximgproc") and hasattr(cv2.ximgproc, "guidedFilter")

def suavizar_preservando_borda(img_bgr: np.ndarray, repeticoes: int = 2) -> np.ndarray:
    out = img_bgr.copy()
    if _guided_filter_ok():
        for _ in range(repeticoes):
            out = cv2.ximgproc.guidedFilter(guide=out, src=out, radius=8, eps=1e-2)
        out = np.clip(out, 0, 255).astype(np.uint8)
    else:
        for _ in range(repeticoes * 2):
            out = cv2.bilateralFilter(out, d=7, sigmaColor=75, sigmaSpace=75)
    return out

def xdog_map01(img_gray: np.ndarray, sigma: float = 0.8, k: float = 1.6, epsilon: float = -0.1, phi: float = 10.0) -> np.ndarray:
    g = img_gray.astype(np.float32) / 255.0
    g1 = cv2.GaussianBlur(g, (0, 0), sigmaX=sigma, sigmaY=sigma)
    g2 = cv2.GaussianBlur(g, (0, 0), sigmaX=sigma * k, sigmaY=sigma * k)
    dog = (g1 - g2)
    dog = dog / (np.max(np.abs(dog)) + 1e-8)
    x = 1.0 + np.tanh(phi * (dog - epsilon))   
    x = np.clip(x * 0.5, 0.0, 1.0)            
    return x

def canny_auto(img_gray: np.ndarray, sigma: float = 0.33) -> np.ndarray:
    v = np.median(img_gray)
    lower = int(max(0, (1.0 - sigma) * v))
    upper = int(min(255, (1.0 + sigma) * v))
    edges = cv2.Canny(img_gray, lower, upper, L2gradient=True)
    return edges  

def binarizar_bordas_adaptativo(img_gray: np.ndarray,
                                metodo: str = "xdog",
                                sigma_xdog: float = 0.8,
                                percentil: float = 85.0,
                                canny_sigma: float = 0.33,
                                dilatacao: int = 1) -> np.ndarray:
    """
    Retorna bordas binárias 255=linha / 0=fundo, com thresholds mais estáveis.
    - metodo: "xdog" (default) ou "canny"
    - percentil: para XDoG (quanto maior, menos borda; 80..92 recomendado)
    """
    if metodo.lower() == "canny":
        edges = canny_auto(img_gray, sigma=canny_sigma)
        bordas = edges
    else:
        x = xdog_map01(img_gray, sigma=sigma_xdog)
        inv = 1.0 - x
        t = np.percentile(inv, percentil)
        bordas = (inv >= t).astype(np.uint8) * 255

    if dilatacao > 0:
        kernel = cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (dilatacao, dilatacao))
        bordas = cv2.dilate(bordas, kernel, iterations=1)

    return bordas  

def quantizar_cores_lab_kmeans(img_bgr: np.ndarray, k: int = 9, tentativas: int = 3) -> np.ndarray:
    lab = cv2.cvtColor(img_bgr, cv2.COLOR_BGR2LAB)
    h, w, c = lab.shape
    Z = lab.reshape((-1, c)).astype(np.float32)
    crit = (cv2.TERM_CRITERIA_EPS + cv2.TERM_CRITERIA_MAX_ITER, 20, 1.0)
    _, labels, centers = cv2.kmeans(Z, k, None, crit, tentativas, cv2.KMEANS_PP_CENTERS)
    centers = centers.astype(np.uint8)
    quant = centers[labels.flatten()].reshape((h, w, c))
    out = cv2.cvtColor(quant, cv2.COLOR_LAB2BGR)
    return out

def sobrepor_bordas(img_bgr: np.ndarray, bordas_255: np.ndarray) -> np.ndarray:
    out = img_bgr.copy()
    mask = bordas_255 == 255
    out[mask] = (0, 0, 0)
    return out

def unsharp_mask_bgr(img_bgr: np.ndarray, radius: float = 0.8, amount: float = 0.35) -> np.ndarray:
    if amount <= 0:
        return img_bgr
    sigma = max(0.3, float(radius))
    blur = cv2.GaussianBlur(img_bgr, (0,0), sigmaX=sigma, sigmaY=sigma)
    out = cv2.addWeighted(img_bgr.astype(np.float32), 1.0 + amount, blur.astype(np.float32), -amount, 0)
    return np.clip(out, 0, 255).astype(np.uint8)

def floyd_steinberg_dither(gray: np.ndarray) -> np.ndarray:
    H, W = gray.shape
    arr = gray.astype(np.float32).copy()
    for y in range(H-1):
        for x in range(1, W-1):
            old = arr[y, x]
            new = 255.0 if old >= 128.0 else 0.0
            err = old - new
            arr[y, x] = new
            arr[y, x+1] += err * (7/16)
            arr[y+1, x-1] += err * (3/16)
            arr[y+1, x]   += err * (5/16)
            arr[y+1, x+1] += err * (1/16)
    out = np.clip(arr, 0, 255).astype(np.uint8)
    return (out >= 128).astype(np.uint8) * 255

def _bayer_matrix(n: int = 8) -> np.ndarray:
    def bayer2():
        return np.array([[0, 2],
                         [3, 1]], dtype=np.float32)
    def expand(M):
        a = 4 * M
        return np.block([[a + 0, a + 2],
                         [a + 3, a + 1]])
    if n == 2:
        M = bayer2()
    else:
        M = bayer2()
        size = 2
        while size < n:
            M = expand(M)
            size *= 2
    M = (M + 0.5) / (n * n)
    return M

def ordered_dither_bayer(gray: np.ndarray, n: int = 8) -> np.ndarray:
    H, W = gray.shape
    M = _bayer_matrix(n)
    tile_y = int(np.ceil(H / n))
    tile_x = int(np.ceil(W / n))
    thresh = np.tile(M, (tile_y, tile_x))[:H, :W]
    norm = gray.astype(np.float32) / 255.0
    out = (norm >= thresh).astype(np.uint8) * 255
    return out

def segmentar_tons_manga_kmeans(gray: np.ndarray):
    """
    Retorna 3 máscaras booleanas: branco, médio, escuro
    Usa K-means em intensidades e ordena por claridade.
    """
    g = gray.reshape(-1, 1).astype(np.float32)
    crit = (cv2.TERM_CRITERIA_EPS + cv2.TERM_CRITERIA_MAX_ITER, 30, 0.1)
    _, labels, centers = cv2.kmeans(g, 3, None, crit, 5, cv2.KMEANS_PP_CENTERS)
    centers = centers.flatten()
    order = np.argsort(centers)
    labels_ord = np.take([0,1,2], order.argsort())[labels.flatten()]
    h, w = gray.shape
    L = labels_ord.reshape(h, w)

    escuro = (L == 0)
    medio  = (L == 1)
    branco = (L == 2)
    return branco, medio, escuro
def escurecer_nas_bordas(img_bgr: np.ndarray, edges_255: np.ndarray, alpha: float = 0.35) -> np.ndarray:
    import numpy as np
    out = img_bgr.astype(np.float32).copy()
    mask = (edges_255 == 255).astype(np.float32)
    if mask.ndim == 2:
        mask = mask[..., None]
    out = out * (1.0 - alpha * mask)
    return np.clip(out, 0, 255).astype(np.uint8)

def gamma_corr(img_bgr: np.ndarray, gamma: float = 1.0) -> np.ndarray:
    import numpy as np, cv2
    if gamma == 1.0:
        return img_bgr
    inv = 1.0 / max(gamma, 1e-6)
    table = (np.linspace(0, 1, 256) ** inv * 255.0).astype(np.uint8)
    return cv2.LUT(img_bgr, table)
def saturate_hsv(img_bgr, factor: float = 1.0):
    import cv2, numpy as np
    if abs(factor - 1.0) < 1e-6:
        return img_bgr
    hsv = cv2.cvtColor(img_bgr, cv2.COLOR_BGR2HSV)
    h, s, v = cv2.split(hsv)
    s = np.clip(s.astype(np.float32) * float(factor), 0, 255).astype(np.uint8)
    return cv2.cvtColor(cv2.merge([h, s, v]), cv2.COLOR_HSV2BGR)

def add_luma_grain_bgr(img_bgr, strength: float = 0.06, grain_size: float = 1.4):
    import cv2, numpy as np
    lab = cv2.cvtColor(img_bgr, cv2.COLOR_BGR2LAB)
    L, a, b = cv2.split(lab)
    H, W = L.shape
    noise = np.random.normal(0, 1, (H, W)).astype(np.float32)
    if grain_size > 0:
        noise = cv2.GaussianBlur(noise, (0,0), grain_size)
    noise = (noise - noise.min()) / (noise.max() - noise.min() + 1e-8) 
    noise = (noise - 0.5) * 2.0 
    Lf = L.astype(np.float32) + strength * 40.0 * noise 
    Lf = np.clip(Lf, 0, 255).astype(np.uint8)
    out = cv2.merge([Lf, a, b])
    return cv2.cvtColor(out, cv2.COLOR_LAB2BGR)

def escurecer_nas_bordas_soft(img_bgr, edges_float01, alpha: float = 0.3):
    import numpy as np
    m = np.clip(edges_float01.astype(np.float32), 0.0, 1.0)
    if m.ndim == 2:
        m = m[..., None]
    out = img_bgr.astype(np.float32) * (1.0 - alpha * m)
    return np.clip(out, 0, 255).astype(np.uint8)

def clahe_gray(gray, clip: float = 2.0, tile: int = 8):
    import cv2
    clahe = cv2.createCLAHE(clipLimit=float(clip), tileGridSize=(tile, tile))
    return clahe.apply(gray)
def clahe_lab_bgr(img_bgr, clip: float = 1.8, tile: int = 8):
    import cv2, numpy as np
    lab = cv2.cvtColor(img_bgr, cv2.COLOR_BGR2LAB)
    L, a, b = cv2.split(lab)
    clahe = cv2.createCLAHE(clipLimit=float(clip), tileGridSize=(tile, tile))
    L2 = clahe.apply(L)
    return cv2.cvtColor(cv2.merge([L2, a, b]), cv2.COLOR_LAB2BGR)

def pyr_meanshift(img_bgr, sp: int = 12, sr: int = 20, level: int = 1):
    import cv2
    return cv2.pyrMeanShiftFiltering(img_bgr, sp= int(sp), sr= int(sr), maxLevel=int(level))

def hatch_pattern(shape, angle: int = 45, spacing: int = 6, thickness: int = 1):
    import cv2, numpy as np
    H, W = shape[:2]
    pat = np.full((H, W), 255, np.uint8)
    if angle == 45:
        rng = range(-H, W, spacing)
        for x in rng:
            cv2.line(pat, (x, 0), (x + H, H), 0, thickness)
    elif angle == -45:
        rng = range(0, W + H, spacing)
        for x in rng:
            cv2.line(pat, (x, 0), (x - H, H), 0, thickness)
    elif angle == 0:
        for y in range(0, H, spacing):
            cv2.line(pat, (0, y), (W, y), 0, thickness)
    else:  
        for x in range(0, W, spacing):
            cv2.line(pat, (x, 0), (x, H), 0, thickness)
    return pat

def multiply_with_gray_pattern(img_bgr, pattern_gray, alpha: float = 0.2):
    import numpy as np
    pat = pattern_gray.astype(np.float32) / 255.0
    pat = 1.0 - alpha + alpha * pat
    out = img_bgr.astype(np.float32)
    out *= pat[..., None]
    return np.clip(out, 0, 255).astype(np.uint8)

def make_paper_texture(h: int, w: int, strength: float = 0.06, scale: float = 8.0):
    import cv2, numpy as np
    noise = np.random.normal(0, 1, (h, w)).astype(np.float32)
    tex = cv2.GaussianBlur(noise, (0,0), scale)
    tex -= tex.min()
    rng = tex.max() - tex.min() + 1e-8
    tex = tex / rng   
    tex = 1.0 + strength * (tex - 0.5) * 2.0  
    return tex 

def apply_texture_multiply(img_bgr, tex2d):
    import numpy as np
    out = img_bgr.astype(np.float32) * tex2d[..., None].astype(np.float32)
    return np.clip(out, 0, 255).astype(np.uint8)

def gradient_mag(gray):
    import cv2, numpy as np
    gx = cv2.Sobel(gray, cv2.CV_32F, 1, 0, ksize=3)
    gy = cv2.Sobel(gray, cv2.CV_32F, 0, 1, ksize=3)
    mag = cv2.magnitude(gx, gy)
    mag = (mag / (mag.max() + 1e-8) * 255).astype(np.uint8)
    return mag

def soft_wet_edges_mask(gray, width: int = 3, sigma: float = 1.2):
    import cv2, numpy as np
    edges = cv2.Canny(gray, 0, 0) 
    if width > 1:
        k = cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (width, width))
        edges = cv2.dilate(edges, k, iterations=1)
    m = cv2.GaussianBlur(edges, (0,0), sigma).astype(np.float32) / 255.0
    return m 

def watercolor_bloom(base_bgr, gray, strength: float = 0.30, wash_sigma: float = 5.0):
    import cv2, numpy as np
    wash = cv2.GaussianBlur(base_bgr, (0,0), wash_sigma)
    m = soft_wet_edges_mask(gray, width=3, sigma=1.5)
    out = base_bgr.astype(np.float32) * (1.0 - strength * m[..., None]) + wash.astype(np.float32) * (strength * m[..., None])
    return np.clip(out, 0, 255).astype(np.uint8)
def painterly_strokes(
    img_bgr,
    radii=(10, 6, 3),
    steps=(10, 6, 3),
    thresh=(35.0, 25.0, 15.0),
    len_scales=(12, 8, 5),
    jitter: float = 0.5
):
    """
    Renderizador clássico "paint-by-strokes".
    - Para cada camada (grossa -> fina), criamos uma referência suavizada.
    - Percorremos uma malha (grid). Onde a diferença entre canvas e ref for alta,
      pintamos um traço (linha) orientado perpendicular ao gradiente local.
    """
    import cv2, numpy as np, math
    H, W = img_bgr.shape[:2]
    canvas = np.full_like(img_bgr, 255)  

    refs = []
    for r in radii:
        sigma = max(0.8, r * 0.6)
        ref = cv2.GaussianBlur(img_bgr, (0, 0), sigma)
        refs.append(ref)

    rng = np.random.default_rng(2025)

    for L, r in enumerate(radii):
        step = max(2, int(steps[L]))
        T = float(thresh[L])
        Lscale = float(len_scales[L])

        ref = refs[L]
        gray = cv2.cvtColor(ref, cv2.COLOR_BGR2GRAY)
        gx = cv2.Sobel(gray, cv2.CV_32F, 1, 0, ksize=3)
        gy = cv2.Sobel(gray, cv2.CV_32F, 0, 1, ksize=3)

        for y in range(r, H - r, step):
            for x in range(r, W - r, step):
                col_ref = ref[y, x].astype(np.float32)
                col_can = canvas[y, x].astype(np.float32)
                err = np.linalg.norm(col_ref - col_can)
                if err < T:
                    continue

                gxv, gyv = float(gx[y, x]), float(gy[y, x])
                angle = math.atan2(gyv, gxv) + math.pi / 2.0

                Lhalf = max(2.0, Lscale * 0.5)
                j = jitter * r
                dx = math.cos(angle) * Lhalf + rng.normal(0, j)
                dy = math.sin(angle) * Lhalf + rng.normal(0, j)

                x0 = int(round(x - dx)); y0 = int(round(y - dy))
                x1 = int(round(x + dx)); y1 = int(round(y + dy))

                color = tuple(int(c) for c in col_ref)
                cv2.line(canvas, (x0, y0), (x1, y1), color, thickness=int(max(1, r)), lineType=cv2.LINE_AA)

    return canvas
