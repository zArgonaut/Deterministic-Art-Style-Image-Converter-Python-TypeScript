from PIL import Image
import cv2
import numpy as np
from .ops import (
    to_cv, to_pil, quantizar_cores_lab_kmeans, binarizar_bordas_adaptativo,
    ordered_dither_bayer, segmentar_tons_manga_kmeans, unsharp_mask_bgr,
    clahe_gray, gamma_corr, saturate_hsv, add_luma_grain_bgr,
    hatch_pattern, multiply_with_gray_pattern, make_paper_texture,
    apply_texture_multiply, painterly_strokes
)

def cartoon_color(img_pil: Image.Image,
                  k_cores: int = 10,
                  sat: float = 1.10,
                  gamma: float = 1.02,
                  metodo_borda: str = "xdog",
                  sigma_xdog: float = 0.9,
                  borda_percentil: float = 88.0,
                  canny_sigma: float = 0.33,
                  espessura_borda: int = 2,
                  hatch_on: bool = True,
                  hatch_spacing: int = 7,
                  hatch_thickness: int = 1,
                  hatch_alpha: float = 0.12,
                  paper_strength: float = 0.10,
                  paper_scale: float = 10.0,
                  grain_strength: float = 0.02,
                  grain_size: float = 1.2,
                  nitidez: float = 0.28,
                  raio_nitidez: float = 0.8,
                  **_):
    bgr = to_cv(img_pil)

    base_suave = cv2.bilateralFilter(bgr, d=7, sigmaColor=60, sigmaSpace=60)
    base = quantizar_cores_lab_kmeans(base_suave, k=k_cores, tentativas=3)
    base = saturate_hsv(base, sat)

    H, W = base.shape[:2]
    paper = make_paper_texture(H, W, strength=paper_strength, scale=paper_scale)
    base = apply_texture_multiply(base, paper)

    gray = cv2.cvtColor(bgr, cv2.COLOR_BGR2GRAY)
    edges = binarizar_bordas_adaptativo(
        gray, metodo=metodo_borda, sigma_xdog=sigma_xdog,
        percentil=borda_percentil, canny_sigma=canny_sigma,
        dilatacao=espessura_borda
    )
    out = base.copy()
    out[edges == 255] = (0, 0, 0)

    if hatch_on:
        L = cv2.cvtColor(out, cv2.COLOR_BGR2GRAY)
        mask_dark = (L < 140).astype(np.uint8) * 255
        pat = hatch_pattern(out.shape, angle=45, spacing=hatch_spacing, thickness=hatch_thickness)
        hatch_applied = multiply_with_gray_pattern(out, pat, alpha=hatch_alpha)
        out = np.where(mask_dark[..., None] > 0, hatch_applied, out)

    out = add_luma_grain_bgr(out, strength=grain_strength, grain_size=grain_size)
    out = unsharp_mask_bgr(out, radius=raio_nitidez, amount=nitidez)
    out = gamma_corr(out, gamma=gamma)
    return to_pil(out)


def hq_pb(img_pil: Image.Image,
          metodo_borda: str = "canny",
          sigma_xdog: float = 0.9,
          borda_percentil: float = 88.0,
          canny_sigma: float = 0.25,
          espessura_borda: int = 2,
          usar_halftone: bool = True,
          halftone_n: int = 8,
          nitidez: float = 0.2,
          contraste_clip: float = 2.2,
          contraste_tile: int = 8,
          preto_reforco_t: int = 25,
          **_):
    bgr = to_cv(img_pil)
    gray = cv2.cvtColor(bgr, cv2.COLOR_BGR2GRAY)
    gray_suave = cv2.bilateralFilter(gray, d=9, sigmaColor=90, sigmaSpace=90)

    branco, medio, escuro = segmentar_tons_manga_kmeans(gray_suave)
    base = np.full_like(gray_suave, 255)
    if usar_halftone:
        dots = ordered_dither_bayer(gray_suave, n=halftone_n)
        base[medio] = dots[medio]
    else:
        base[medio] = 200
    base[escuro] = 0

    edges = binarizar_bordas_adaptativo(
        gray_suave, metodo=metodo_borda, sigma_xdog=sigma_xdog,
        percentil=borda_percentil, canny_sigma=canny_sigma,
        dilatacao=espessura_borda
    )
    base[edges == 255] = 0

    eq = clahe_gray(base, clip=contraste_clip, tile=contraste_tile)
    if preto_reforco_t > 0:
        eq = np.where(eq < preto_reforco_t, 0, eq).astype(np.uint8)

    out_bgr = cv2.cvtColor(eq, cv2.COLOR_GRAY2BGR)
    out_bgr = unsharp_mask_bgr(out_bgr, radius=0.7, amount=nitidez)
    return to_pil(out_bgr)

def pintura_quadro(img_pil: Image.Image,
                   strokes_radii=(12, 7, 4),
                   strokes_steps=(10, 7, 4),
                   strokes_thresh=(32.0, 22.0, 14.0),
                   strokes_len=(14, 9, 6),
                   stroke_jitter: float = 0.6,
                   sat: float = 1.10,
                   gamma: float = 1.02,
                   wet_edges_alpha: float = 0.22,
                   canny_sigma: float = 0.33,
                   sigma_xdog: float = 0.9,
                   borda_percentil: float = 92.0,
                   espessura_borda: int = 1,
                   paper_strength: float = 0.07,
                   paper_scale: float = 12.0,
                   grain_strength: float = 0.05,
                   grain_size: float = 2.2,
                   nitidez: float = 0.20,
                   raio_nitidez: float = 0.9,
                   **_):
    bgr = to_cv(img_pil)

    canvas = painterly_strokes(
        bgr,
        radii=strokes_radii,
        steps=strokes_steps,
        thresh=strokes_thresh,
        len_scales=strokes_len,
        jitter=stroke_jitter
    )

    gray_src = cv2.cvtColor(bgr, cv2.COLOR_BGR2GRAY)
    edges = binarizar_bordas_adaptativo(
        gray_src, metodo="xdog", sigma_xdog=sigma_xdog,
        percentil=borda_percentil, canny_sigma=canny_sigma,
        dilatacao=espessura_borda
    )
    edges_soft = cv2.GaussianBlur(edges, (0,0), 1.4).astype(np.float32) / 255.0
    out = canvas.astype(np.float32) * (1.0 - wet_edges_alpha * edges_soft[..., None])
    out = np.clip(out, 0, 255).astype(np.uint8)

    H, W = out.shape[:2]
    paper = make_paper_texture(H, W, strength=paper_strength, scale=paper_scale)
    out = apply_texture_multiply(out, paper)
    out = add_luma_grain_bgr(out, strength=grain_strength, grain_size=grain_size)

    out = saturate_hsv(out, sat)
    out = unsharp_mask_bgr(out, radius=raio_nitidez, amount=nitidez)
    out = gamma_corr(out, gamma=gamma)
    return to_pil(out)
