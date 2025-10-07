export interface BordasPreset {
  metodo_borda: "xdog" | "canny"
  sigma_xdog: number
  borda_percentil: number
  canny_sigma: number
  espessura_borda: number
  inverter: boolean
}
export interface QuantizacaoPreset {
  k_cores: number
  ms_sp: number
  ms_sr: number
  ms_level: number
  bilateral_d: number
  bilateral_sigma_c: number
  bilateral_sigma_s: number
}
export interface CartoonSettings {
  k_cores: number
  sat: number
  gamma: number
  metodo_borda: "xdog" | "canny"
  sigma_xdog: number
  borda_percentil: number
  canny_sigma: number
  espessura_borda: number
  hatch_on: boolean
  hatch_spacing: number
  hatch_thickness: number
  hatch_alpha: number
  paper_strength: number
  paper_scale: number
  grain_strength: number
  grain_size: number
  nitidez: number
  raio_nitidez: number
}
export interface HqSettings {
  metodo_borda: "xdog" | "canny"
  sigma_xdog: number
  borda_percentil: number
  canny_sigma: number
  espessura_borda: number
  usar_halftone: boolean
  halftone_n: number
  nitidez: number
  contraste_clip: number
  contraste_tile: number
  preto_reforco_t: number
}
export interface PinturaSettings {
  strokes_radii: number[]
  strokes_steps: number[]
  strokes_thresh: number[]
  strokes_len: number[]
  stroke_jitter: number
  sat: number
  gamma: number
  wet_edges_alpha: number
  canny_sigma: number
  sigma_xdog: number
  borda_percentil: number
  espessura_borda: number
  paper_strength: number
  paper_scale: number
  grain_strength: number
  grain_size: number
  nitidez: number
  raio_nitidez: number
}
export interface Settings {
  bordas: { simples: BordasPreset; completa: BordasPreset }
  quantizacao: { simples: QuantizacaoPreset; completa: QuantizacaoPreset }
  cartoon: CartoonSettings
  hq: HqSettings
  pintura: PinturaSettings
}
const settings: Settings = {
  bordas: {
    simples: { metodo_borda: "canny", sigma_xdog: 0.9, borda_percentil: 96.0, canny_sigma: 0.60, espessura_borda: 1, inverter: false },
    completa:{ metodo_borda: "canny", sigma_xdog: 0.9, borda_percentil: 84.0, canny_sigma: 0.22, espessura_borda: 3, inverter: false }
  },
  quantizacao: {
    simples: { k_cores: 4, ms_sp: 6,  ms_sr: 10, ms_level: 1, bilateral_d: 3, bilateral_sigma_c: 30, bilateral_sigma_s: 30 },
    completa:{ k_cores: 12, ms_sp: 16, ms_sr: 24, ms_level: 1, bilateral_d: 7, bilateral_sigma_c: 70, bilateral_sigma_s: 70 }
  },
  cartoon: {
    k_cores: 10, sat: 1.10, gamma: 1.02, metodo_borda: "xdog", sigma_xdog: 0.9, borda_percentil: 88.0, canny_sigma: 0.33, espessura_borda: 2,
    hatch_on: true, hatch_spacing: 7, hatch_thickness: 1, hatch_alpha: 0.12, paper_strength: 0.10, paper_scale: 10.0,
    grain_strength: 0.02, grain_size: 1.2, nitidez: 0.28, raio_nitidez: 0.8
  },
  hq: {
    metodo_borda: "canny", sigma_xdog: 0.9, borda_percentil: 88.0, canny_sigma: 0.25, espessura_borda: 2,
    usar_halftone: true, halftone_n: 8, nitidez: 0.2, contraste_clip: 2.2, contraste_tile: 8, preto_reforco_t: 25
  },
  pintura: {
    strokes_radii: [12, 7, 4], strokes_steps: [10, 7, 4], strokes_thresh: [32.0, 22.0, 14.0], strokes_len: [14, 9, 6], stroke_jitter: 0.6,
    sat: 1.10, gamma: 1.02, wet_edges_alpha: 0.22, canny_sigma: 0.33, sigma_xdog: 0.9, borda_percentil: 92.0, espessura_borda: 1,
    paper_strength: 0.07, paper_scale: 12.0, grain_strength: 0.05, grain_size: 2.2, nitidez: 0.20, raio_nitidez: 0.9
  }
}
export default settings
