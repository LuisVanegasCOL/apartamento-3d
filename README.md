# Recorrido 3D apartamento

Recorrido interactivo de un apartamento pequeño, con un modo para probar muebles. Funciona en el navegador, en computador y en celular.

**[Abrir el recorrido](https://luisvanegascol.github.io/apartamento-3d/)**

## Qué se puede hacer

- Caminar por cada espacio o verlo todo desde arriba.
- Cambiar entre día y noche.
- Ver propuestas ya amobladas desde el menú.
- Poner muebles, moverlos, girarlos y cambiar sus medidas y color. Avisa si algo choca o estorba una puerta.
- Compartir un diseño con un enlace.

## Controles

| Acción | Computador | Celular |
| - | - | - |
| Mirar | Arrastrar | Arrastrar |
| Caminar | Flechas o WASD | Flechas en pantalla |
| Mover un mueble | Arrastrarlo, con "Amoblar" abierto | Igual |
| Girar un mueble | R | Botón "Girar 90°" |
| Quitar un mueble | Supr | Botón "Quitar" |

## Cómo está hecho

Todo el recorrido es un solo archivo, `index.html`, que también funciona sin internet. Usa [three.js](https://threejs.org), con la luz calculada de antemano.

Los diseños se guardan solo en el navegador de cada persona. Las medidas son aproximadas.
