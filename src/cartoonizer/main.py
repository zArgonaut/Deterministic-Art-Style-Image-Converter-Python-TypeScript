import argparse
from pathlib import Path
from PIL import Image
from typing import List, Dict, Callable

try:
    from .simple_fx import bordas as fx_bordas, quantizacao as fx_quantizacao
    from .pipeline import cartoon_color, hq_pb, pintura_quadro
    from .config_loader import load_settings, params_for_style, params_for_preset
except ImportError:
    import sys, os
    sys.path.append(os.path.abspath(os.path.join(os.path.dirname(__file__), "..")))
    from cartoonizer.simple_fx import bordas as fx_bordas, quantizacao as fx_quantizacao
    from cartoonizer.pipeline import cartoon_color, hq_pb, pintura_quadro
    from cartoonizer.config_loader import load_settings, params_for_style, params_for_preset

ESTILOS: Dict[str, str] = {
    "bordas": "Bordas",
    "quantizacao": "Quantização",
    "cartoon": "Cartoon",
    "hq": "HQ",
    "pintura": "Pintura"
}

FUNCOES: Dict[str, Callable] = {
    "bordas": fx_bordas,
    "quantizacao": fx_quantizacao,
    "cartoon": cartoon_color,
    "hq": hq_pb,
    "pintura": pintura_quadro
}

SETTINGS = load_settings()

def ler_imagem(caminho: Path):
    img = Image.open(caminho).convert("RGB")
    return img

def salvar_imagem(img_pil: Image.Image, saida: Path, nome_base: str, sufixo: str):
    saida.mkdir(parents=True, exist_ok=True)
    out = saida / f"{nome_base}_{sufixo}.png"
    img_pil.save(out)
    return out

def processar_arquivo(caminho: Path, saida: Path, estilo: str, sufixo_extra: str = "", **kwargs):
    img = ler_imagem(caminho)
    nome_base = caminho.stem
    if estilo not in FUNCOES:
        raise ValueError("Estilo inválido.")
    out = FUNCOES[estilo](img, **kwargs)
    base = {"bordas":"bordas","quantizacao":"quant","cartoon":"cartoon","hq":"hq","pintura":"pintura"}[estilo]
    sufixo = f"{base}_{sufixo_extra}" if sufixo_extra else base
    destino = salvar_imagem(out, saida, nome_base, sufixo)
    print(f"[OK] {caminho.name} -> {destino}")
    print("Imagem processada com Sucesso")

def listar_imagens(pasta: Path) -> List[Path]:
    exts = {".jpg", ".jpeg", ".png", ".bmp", ".tiff", ".webp"}
    if not pasta.exists():
        return []
    return [p for p in sorted(pasta.iterdir()) if p.is_file() and p.suffix.lower() in exts]

def prompt_numero(msg: str, minimo: int, maximo: int) -> int:
    while True:
        try:
            v = int(input(msg).strip())
            if minimo <= v <= maximo:
                return v
        except Exception:
            pass
        print("Opção inválida. Tente novamente.")

def submenu_forca() -> str:
    print("\nForça de processamento:")
    print("  1) Simples")
    print("  2) Completa")
    esc = prompt_numero("Escolha (1-2): ", 1, 2)
    return "simples" if esc == 1 else "completa"

def submenu_escolha_imagem(imgs: List[Path]) -> List[Path]:
    print("\n1) Selecionar imagem")
    print("2) Todas as imagens")
    escolha = prompt_numero("Escolha (1-2): ", 1, 2)
    if escolha == 2:
        return imgs
    print("\nImagens disponíveis:")
    for i, p in enumerate(imgs, 1):
        print(f"  {i}) {p.name}")
    idx = prompt_numero("Escolha a imagem (número): ", 1, len(imgs))
    return [imgs[idx - 1]]

def aplicar_estilo_em_imagens(estilo: str, imagens: List[Path], saida: Path, parametros: dict, sufixo_extra: str = ""):
    for img in imagens:
        processar_arquivo(img, saida, estilo, sufixo_extra=sufixo_extra, **parametros)

def conversao_completa(imagens: List[Path], saida: Path):
    ordem = ["bordas","quantizacao","cartoon","hq","pintura"]
    for img in imagens:
        for estilo in ordem:
            if estilo in ("bordas","quantizacao"):
                parametros = params_for_preset(estilo, "completa", SETTINGS)
                aplicar_estilo_em_imagens(estilo, [img], saida, parametros, sufixo_extra="Completa")
            else:
                parametros = params_for_style(estilo, SETTINGS)
                aplicar_estilo_em_imagens(estilo, [img], saida, parametros)

def menu_principal(pasta_entrada: Path, pasta_saida: Path):
    while True:
        print("\n=== Cartoonizador — Menu Principal ===")
        print("Estilos disponíveis:")
        keys = ["bordas","quantizacao","cartoon","hq","pintura"]
        for i, k in enumerate(keys, 1):
            print(f"  {i}) {ESTILOS[k]}")
        extra_inicio = len(keys) + 1
        print(f"  {extra_inicio}) Conversão completa (Aplique todos os estilos)")
        print(f"  {extra_inicio+1}) Encerrar")

        escolha = prompt_numero("\nEscolha uma opção: ", 1, extra_inicio+1)
        if escolha == extra_inicio + 1:
            print("Encerrando. Até mais!")
            return

        imgs = listar_imagens(pasta_entrada)
        if not imgs:
            print(f"\nNenhuma imagem encontrada em: {pasta_entrada}")
            print("Coloque arquivos em data/entradas e rode novamente.")
            continue

        if escolha == extra_inicio:
            selecionadas = submenu_escolha_imagem(imgs)
            conversao_completa(selecionadas, pasta_saida)
            continue

        estilo = keys[escolha - 1]
        if estilo in ("bordas","quantizacao"):
            preset = submenu_forca()
            parametros = params_for_preset(estilo, preset, SETTINGS)
            label = "Simples" if preset == "simples" else "Completa"
            selecionadas = submenu_escolha_imagem(imgs)
            aplicar_estilo_em_imagens(estilo, selecionadas, pasta_saida, parametros, sufixo_extra=label)
        else:
            parametros = params_for_style(estilo, SETTINGS)
            selecionadas = submenu_escolha_imagem(imgs)
            aplicar_estilo_em_imagens(estilo, selecionadas, pasta_saida, parametros)

def main():
    parser = argparse.ArgumentParser(description="Cartoonizador")
    parser.add_argument("--entrada", help="Arquivo ou pasta de entrada (default: ./data/entradas)")
    parser.add_argument("--saida", help="Pasta de saída (default: ./data/resultados)")
    parser.add_argument("--estilo", choices=["bordas","quantizacao","cartoon","hq","pintura"], help="Estilo (modo não interativo)")
    parser.add_argument("--forca", choices=["simples","completa"], help="Somente para bordas/quantizacao no modo CLI")
    parser.add_argument("--menu", action="store_true", help="Abrir menu interativo")
    args = parser.parse_args()

    entrada = Path(args.entrada) if args.entrada else Path("./data/entradas")
    saida = Path(args.saida) if args.saida else Path("./data/resultados")
    saida.mkdir(parents=True, exist_ok=True)

    if args.menu or (args.estilo is None and (not args.entrada or Path(args.entrada).is_dir())):
        menu_principal(entrada, saida)
    else:
        if args.estilo is None:
            print("Falta especificar --estilo ou usar --menu.")
            return
        if args.estilo in ("bordas","quantizacao"):
            preset = args.forca or "simples"
            parametros = params_for_preset(args.estilo, preset, SETTINGS)
            label = "Simples" if preset == "simples" else "Completa"
            if entrada.is_dir():
                arquivos = listar_imagens(entrada)
                if not arquivos:
                    print(f"Nenhuma imagem encontrada em {entrada}")
                    return
                for img in arquivos:
                    processar_arquivo(img, saida, args.estilo, sufixo_extra=label, **parametros)
            else:
                processar_arquivo(entrada, saida, args.estilo, sufixo_extra=label, **parametros)
        else:
            parametros = params_for_style(args.estilo, SETTINGS)
            if entrada.is_dir():
                arquivos = listar_imagens(entrada)
                if not arquivos:
                    print(f"Nenhuma imagem encontrada em {entrada}")
                    return
                for img in arquivos:
                    processar_arquivo(img, saida, args.estilo, **parametros)
            else:
                processar_arquivo(entrada, saida, args.estilo, **parametros)

if __name__ == "__main__":
    main()
