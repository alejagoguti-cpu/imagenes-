"""Genera ilustraciones de vegetales en estilo flat/pop art, sin fondo (PNG transparente).

Uso:
    python generar.py naranja
    python generar.py naranja zanahoria berenjena --variantes 4
"""
import argparse
import random
from pathlib import Path

import torch
from diffusers import StableDiffusionXLPipeline
from PIL import Image
from rembg import new_session, remove

RAIZ = Path(__file__).parent
REFERENCIAS = RAIZ / "references"
SALIDA = RAIZ / "salida"

# El modelo entiende mejor el inglés. Si la palabra no está aquí, se usa tal cual.
TRADUCCION = {
    "naranja": "orange", "zanahoria": "carrot", "tomate": "tomato", "aguacate": "avocado",
    "brócoli": "broccoli", "brocoli": "broccoli", "brocolini": "broccolini",
    "remolacha": "beetroot", "cebolla": "onion", "ajo": "garlic", "pimiento": "bell pepper",
    "berenjena": "eggplant", "calabacín": "zucchini", "calabacin": "zucchini",
    "calabaza": "pumpkin", "pepino": "cucumber", "lechuga": "lettuce", "espinaca": "spinach",
    "patata": "potato", "papa": "potato", "maíz": "corn", "maiz": "corn", "champiñón": "mushroom",
    "limón": "lemon", "limon": "lemon", "manzana": "apple", "fresa": "strawberry",
    "plátano": "banana", "platano": "banana", "uva": "grapes", "piña": "pineapple",
    "topinambur": "jerusalem artichoke", "jengibre": "ginger root", "coliflor": "cauliflower",
    "apio": "celery", "puerro": "leek", "rábano": "radish", "rabano": "radish",
    "guisantes": "peas", "judías verdes": "green beans", "chile": "chili pepper",
}

ESTILO = (
    "flat vector illustration of {sujeto}, pop art sticker style, thick black outline, "
    "flat colors with simple soft shading, clean cartoon look, single object, centered, "
    "plain white background"
)
NEGATIVO = (
    "photo, realistic, 3d render, gradient background, shadow on the ground, text, watermark, "
    "multiple objects, plate, table, blurry"
)


def collage_referencias(tam=1024):
    """Une las imágenes de references/ en una sola cuadrícula para usarla como guía de estilo."""
    rutas = sorted(p for p in REFERENCIAS.iterdir() if p.suffix.lower() in {".png", ".jpg", ".jpeg", ".webp"})
    if not rutas:
        raise SystemExit("Pon al menos una imagen de referencia en la carpeta references/")
    n = len(rutas)
    cols = 2 if n > 1 else 1
    filas = (n + cols - 1) // cols
    celda = tam // max(cols, filas)
    lienzo = Image.new("RGB", (celda * cols, celda * filas), "white")
    for i, ruta in enumerate(rutas):
        img = Image.open(ruta).convert("RGBA")
        fondo = Image.new("RGBA", img.size, "white")
        img = Image.alpha_composite(fondo, img).convert("RGB")
        img.thumbnail((celda, celda))
        x = (i % cols) * celda + (celda - img.width) // 2
        y = (i // cols) * celda + (celda - img.height) // 2
        lienzo.paste(img, (x, y))
    return lienzo


def cargar_pipeline():
    pipe = StableDiffusionXLPipeline.from_pretrained(
        "stabilityai/stable-diffusion-xl-base-1.0", torch_dtype=torch.float16, variant="fp16"
    ).to("cuda")
    pipe.load_ip_adapter("h94/IP-Adapter", subfolder="sdxl_models", weight_name="ip-adapter_sdxl.bin")
    return pipe


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("vegetales", nargs="+", help="uno o varios nombres, p. ej. naranja zanahoria")
    ap.add_argument("--variantes", type=int, default=1, help="imágenes por vegetal")
    ap.add_argument("--fuerza-estilo", type=float, default=0.6, help="0-1: cuánto copia la referencia")
    ap.add_argument("--pasos", type=int, default=30)
    args = ap.parse_args()

    SALIDA.mkdir(exist_ok=True)
    pipe = cargar_pipeline()
    pipe.set_ip_adapter_scale(args.fuerza_estilo)
    referencia = collage_referencias()
    sesion = new_session("isnet-general-use")

    for nombre in args.vegetales:
        sujeto = TRADUCCION.get(nombre.lower(), nombre)
        for i in range(args.variantes):
            semilla = random.randint(0, 2**31 - 1)
            imagen = pipe(
                prompt=ESTILO.format(sujeto=sujeto),
                negative_prompt=NEGATIVO,
                ip_adapter_image=referencia,
                num_inference_steps=args.pasos,
                width=1024, height=1024,
                generator=torch.Generator("cuda").manual_seed(semilla),
            ).images[0]
            sin_fondo = remove(imagen, session=sesion)
            destino = SALIDA / f"{nombre.lower().replace(' ', '_')}_{i + 1}.png"
            sin_fondo.save(destino)
            print("guardado:", destino)


if __name__ == "__main__":
    main()
