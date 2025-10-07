from __future__ import annotations
import json
from pathlib import Path
from typing import Dict, Any

DEFAULTS: Dict[str, Any] = {
    "bordas": {
        "simples": { "metodo_borda": "canny", "sigma_xdog": 0.9, "borda_percentil": 88.0, "canny_sigma": 0.30, "espessura_borda": 1, "inverter": False },
        "completa":{ "metodo_borda": "canny", "sigma_xdog": 0.9, "borda_percentil": 86.0, "canny_sigma": 0.25, "espessura_borda": 2, "inverter": False }
    },
    "quantizacao": {
        "simples": { "k_cores": 8, "ms_sp": 8,  "ms_sr": 12, "ms_level": 1, "bilateral_d": 5, "bilateral_sigma_c": 40, "bilateral_sigma_s": 40 },
        "completa":{ "k_cores": 10, "ms_sp": 14, "ms_sr": 22, "ms_level": 1, "bilateral_d": 7, "bilateral_sigma_c": 65, "bilateral_sigma_s": 65 }
    },
    "cartoon": {},
    "hq": {},
    "pintura": {}
}

def load_settings() -> Dict[str, Any]:
    base_dir = Path(__file__).resolve().parents[2]
    cfg_path = base_dir / "config" / "settings.json"
    data: Dict[str, Any] = {}
    if cfg_path.exists():
        try:
            with cfg_path.open("r", encoding="utf-8") as f:
                data = json.load(f)
        except Exception:
            data = {}
    merged: Dict[str, Any] = {}
    for k, v in DEFAULTS.items():
        if isinstance(v, dict):
            sec = {}
            user = data.get(k, {})
            if isinstance(v.get("simples"), dict) and isinstance(v.get("completa"), dict):
                s = dict(v["simples"]); c = dict(v["completa"])
                if isinstance(user.get("simples"), dict): s.update(user["simples"])
                if isinstance(user.get("completa"), dict): c.update(user["completa"])
                sec["simples"] = s; sec["completa"] = c
            else:
                sec = dict(v)
                if isinstance(user, dict): sec.update(user)
            merged[k] = sec
        else:
            merged[k] = v
    return merged

def params_for_style(style: str, settings: Dict[str, Any]) -> Dict[str, Any]:
    sec = settings.get(style, {})
    if isinstance(sec, dict) and not ("simples" in sec or "completa" in sec):
        return dict(sec)
    return {}

def params_for_preset(style: str, preset: str, settings: Dict[str, Any]) -> Dict[str, Any]:
    sec = settings.get(style, {})
    if isinstance(sec, dict):
        p = sec.get(preset)
        if isinstance(p, dict): return dict(p)
    return {}
