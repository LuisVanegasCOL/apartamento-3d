# Recorrido 3D apartamento

De dos videos de celular y un plano sin medidas a un apartamento en 3D que se recorre y se amuebla desde el navegador.

**[Abrir el recorrido](https://luisvanegascol.github.io/apartamento-3d/)** (computador o celular)

| Vacío | Amoblado |
| - | - |
| ![Sala vacía](imagenes/sala_vacia.jpg) | ![Sala con sofá azul y comedor](imagenes/sala_amoblada.jpg) |
| ![Cocina con barra](imagenes/cocina.jpg) | ![Habitación con cama doble](imagenes/habitacion.jpg) |

![El apartamento visto desde arriba](imagenes/desde_arriba.jpg)

## El problema

El apartamento está lejos y no se podía ir a medir. Solo había dos videos caminando por dentro y un plano en PDF sin una sola cota. La idea era verlo tal como es y probar muebles antes de comprarlos.

## Cómo se hizo

```mermaid
flowchart LR
  P[Plano] --> E[Escala]
  V[Videos] --> C[Capturas]
  C --> A[Alturas]
  E --> A
  E --> M[Modelo]
  A --> M
  T[Texturas] --> R
  M --> L[Luz]
  M --> R[index.html]
  L --> R
  J[Visor three.js] --> R
```

### 1. Capturas de los videos

Con FFmpeg, 3 o 4 imágenes por segundo:

```sh
ffmpeg -i video.mp4 -vf fps=3 capturas/%04d.jpg
```

Si en el video sale alguien, aparta esas tomas desde el principio.

### 2. Escala del plano

El plano no traía medidas, pero sí se conocía el área construida. Se mide el contorno en puntos del PDF y se busca la escala que da esa área:

```
escala = raíz(área real en m² / área del contorno en puntos²)
```

Los videos mostraron algo más: el apartamento construido está **en espejo** respecto al plano. Conviene comprobarlo antes de modelar.

### 3. Alturas a partir de los videos

Un plano no dice a qué altura está el techo. Para calcularla:

1. Se eligen tomas donde se vean esquinas reconocibles: techo, ventanas, mesón, puertas.
2. Se anota en qué píxel cae cada esquina. Su posición en planta ya se conoce por el plano.
3. Un ajuste por mínimos cuadrados busca a la vez dónde estaba la cámara en cada toma y qué alturas explican mejor todos los puntos.

Se usaron 7 tomas. Para ver si el resultado es estable, el cálculo se repite quitando una toma cada vez. El error estimado es de 5 a 10 cm: sirve para hacerse una idea, no para comprar un mueble que entre justo.

Código: [`calcular_alturas.py`](estructura/calcular_alturas.py)

### 4. Modelo

No se usó un programa de modelado. Cada muro, ventana, mueble y grifo es una línea de Python con sus coordenadas, unas 330 piezas y 16.000 triángulos. Cambiar una altura es cambiar un número y volver a generar.

Código: [`generar_modelo.py`](estructura/generar_modelo.py)

### 5. Texturas

El piso, el mesón con vetas, el enchape y el edificio de enfrente se dibujan con ruido y líneas, imitando los colores de los videos. Solo la madera sale de una foto, sin sombras y con los bordes fundidos para que se repita sin cortes.

Código: [`generar_texturas.py`](estructura/generar_texturas.py)

### 6. Luz

Es lo que hace que parezca un lugar real. En vez de calcularla en el celular, se calcula una sola vez con trazado de rayos: luz de ventanas, lámparas y 5 rebotes entre paredes, para unos 730.000 puntos.

- El resultado se guarda en una imagen que se pega sobre las superficies, una de día y otra de noche.
- Los muebles se mueven, así que no pueden usar esa imagen. Para ellos se guarda la luz del aire en una rejilla de 22 × 4 × 19 puntos y 6 direcciones, y cada mueble toma la del sitio donde está.

Código: [`calcular_luz.py`](estructura/calcular_luz.py)

### 7. Visor y muebles

- [`visor.js`](estructura/visor/visor.js): cámara, reflejos del piso y del espejo, día y noche.
- [`muebles.js`](estructura/visor/muebles.js): los muebles, también hechos con código y con medidas editables.
- Los choques se revisan en planta, con rectángulos girados (teorema del eje separador), contra muros, muebles fijos, zonas de puertas y otros muebles.
- No hay servidor ni base de datos. El diseño se guarda en el navegador, y al compartir viaja dentro del enlace.

[`generar_recorrido.py`](estructura/generar_recorrido.py) junta todo en un solo `index.html` de 6 MB que también funciona sin internet.

## Tecnologías

| Para | Se usó |
| - | - |
| Sacar capturas | FFmpeg |
| Geometría y cálculo | Python, NumPy |
| Ajuste de alturas | SciPy (`least_squares`) |
| Texturas | Pillow |
| Trazado de rayos | Embree (`embreex`), trimesh |
| 3D en el navegador | three.js (WebGL 2) |
| Empaquetado | esbuild |
| Publicación | GitHub Pages |

## Generarlo en tu computador

Necesitas Python 3 y Node.js. Está probado en Windows.

```sh
git clone https://github.com/LuisVanegasCOL/apartamento-3d.git
cd apartamento-3d

python -m venv .venv
.venv\Scripts\activate          # en Mac o Linux: source .venv/bin/activate
pip install -r requirements.txt
npm install

python estructura/generar_texturas.py
python estructura/generar_modelo.py
python estructura/calcular_luz.py 1     # minuto y medio; usa 0.4 para un borrador
npm run visor
python estructura/generar_recorrido.py
```

Abre `index.html` con doble clic.

## Hacerlo con tu apartamento

1. **Mide si puedes.** Con medidas reales te saltas los pasos 2 y 3, que son la parte menos precisa.
2. En `generar_modelo.py`, cambia la escala `S`, el origen `X0, Y0` y las alturas del inicio. Después reemplaza los muros y las piezas por los tuyos. `W(x, y, z)` convierte un punto del plano a metros.
3. La planta también aparece escrita en otros archivos. Cámbiala en:
   - `calcular_luz.py`: los rectángulos que separan interior y exterior.
   - `generar_recorrido.py`: las zonas para caminar y las de puertas, y el enlace para compartir.
   - `visor.js`: el contorno del piso, el espejo y las vistas (`VISTAS`).
   - `muebles.js`: las propuestas amobladas (`PROPUESTAS`).
4. Si calculas las alturas con videos, cambia las tomas y los puntos en `calcular_alturas.py`.
5. Compara tu modelo con las capturas, desde el mismo ángulo. Así aparecen los errores.

## Lo que se aprendió

- Un plano comercial puede no coincidir con lo construido. El video manda.
- La luz aporta más realismo que el detalle de los muebles.
- Calcular la luz antes permite que se vea bien en un celular.

## Antes de publicar el tuyo

Un recorrido muestra cómo es tu casa por dentro. No subas los videos, los documentos ni la dirección, y revisa que las texturas sacadas de fotos no muestren nada personal.
