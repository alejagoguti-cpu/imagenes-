# Imágenes

Genera ilustraciones de vegetales en estilo **pop art flat** (contorno negro grueso, colores planos)
y las guarda como **PNG con fondo transparente**.

```bash
pip install -r requirements.txt
python generar.py naranja
python generar.py naranja zanahoria berenjena --variantes 4
```

Los resultados salen en `salida/`.

## Cómo funciona
1. Stable Diffusion XL crea la imagen con el prompt de estilo de `generar.py`.
2. Las imágenes de `references/` se usan como guía visual (IP-Adapter).
3. `rembg` quita el fondo.

## Ajustar el estilo
- Cambia o añade imágenes en `references/` (cuantas más del mismo estilo, mejor).
- `--fuerza-estilo` (0-1): más alto copia más la referencia; más bajo obedece más al texto.
- Añade traducciones en el diccionario `TRADUCCION` de `generar.py`.

Requiere GPU NVIDIA (o Google Colab con GPU). `extras/` guarda referencias que no se usan en la generación.
