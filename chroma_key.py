"""
Chroma key robusto para arte flat/vetorial (fundo verde solido -> PNG transparente).
Funciona como o chroma key do CapCut: calculo de distancia de cor pixel a pixel,
em vez de selecao/mascara manual.
"""
from PIL import Image
import numpy as np
import sys

def chroma_key(input_path, output_path, low=10, high=100, spill_suppress=True):
    img = Image.open(input_path).convert('RGB')
    arr = np.array(img).astype(np.float32)
    R, G, B = arr[..., 0], arr[..., 1], arr[..., 2]

    # "Excesso de verde": positivo e alto so no fundo verde puro.
    # Pixels neutros (branco/cinza/preto do personagem) tem R=G=B, entao fica perto de 0.
    excess_green = G - np.maximum(R, B)

    # Rampa suave entre low (100% opaco) e high (100% transparente)
    alpha = np.clip((high - excess_green) / (high - low), 0, 1)

    if spill_suppress:
        # Nas bordas com residuo de verde, "puxa" o canal G pra baixo do nivel de R/B
        # -> elimina a franja verde sem precisar erodir a mascara
        spill = excess_green > 0
        G = np.where(spill, np.maximum(R, B), G)

    out = np.dstack([R, G, B, alpha * 255]).astype(np.uint8)
    Image.fromarray(out).save(output_path)
    return output_path

def process_folder(input_dir, output_dir, low=10, high=100):
    """Processa todos os .jpg/.jpeg/.png de uma pasta e salva PNGs com fundo transparente."""
    from pathlib import Path
    in_dir, out_dir = Path(input_dir), Path(output_dir)
    out_dir.mkdir(parents=True, exist_ok=True)
    exts = ('.jpg', '.jpeg', '.png')
    files = [f for f in in_dir.iterdir() if f.suffix.lower() in exts]
    for f in files:
        out_path = out_dir / f"{f.stem}_sem_fundo.png"
        chroma_key(str(f), str(out_path), low, high)
        print("OK:", f.name, "->", out_path.name)
    print(f"\n{len(files)} imagem(ns) processada(s).")


if __name__ == "__main__":
    # Uso: python chroma_key.py imagem.jpg saida.png
    #  ou: python chroma_key.py --pasta ./entrada ./saida
    if len(sys.argv) > 1 and sys.argv[1] == "--pasta":
        process_folder(sys.argv[2], sys.argv[3])
    else:
        inp = sys.argv[1] if len(sys.argv) > 1 else '/mnt/user-data/uploads/personagem.jpeg'
        out = sys.argv[2] if len(sys.argv) > 2 else '/mnt/user-data/outputs/personagem_sem_fundo.png'
        chroma_key(inp, out)
        print("Salvo em:", out)
