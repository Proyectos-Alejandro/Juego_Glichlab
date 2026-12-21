# Calvete y sus calvitos

Juego de lucha local para dos personas, creado con Python y Pyxel. Es un prototipo original de pixel art que toma como referencia la sencillez de los arcades de lucha de 1987.

## Controles

Los dos jugadores comparten teclado. Puedes cambiar cada tecla desde **Controles** en el menú y guardar el cambio para próximas sesiones.

| Acción | Jugador 1 | Jugador 2 (teclado numérico) |
|---|---|---|
| Moverse | A / D | Flechas izquierda / derecha |
| Saltar | W | Flecha arriba |
| Agacharse | S | Flecha abajo |
| Puñetazo | F | Num 1 |
| Patada | G | Num 2 |
| Especial | H | Num 3 |
| Defender | Shift izquierdo | Num 0 |

Para un teclado sin teclado numérico, pulsa **Tab** en la pantalla de controles para cambiar el esquema del jugador 2: **I / J / K / L** para moverse, **U / O** para atacar, **P** para el especial y **Shift derecho** para defender. También puedes reasignar cada acción individualmente.

En selección, cada jugador se mueve con sus teclas izquierda/derecha y confirma con su puñetazo. Durante el combate, **Esc** abre la pausa. El menú se navega con flechas y Enter.

## Ejecutar

Necesitas Python 3.10 o posterior. Instala Pyxel y ejecuta el punto de entrada:

```bash
python -m pip install -r requirements.txt
python main.py
```

## Arquitectura

- `calvitos/components.py`: estado del luchador y componentes reutilizables de movimiento, salud, combate, animación e intención de entrada.
- `calvitos/systems/input.py`: lectura de controles.
- `calvitos/systems/movement.py`: movimiento, salto, gravedad y separación de los luchadores.
- `calvitos/systems/collision.py`: comprobaciones de alcance y aplicación del daño.
- `calvitos/systems/combat.py`: ataques, ventanas activas, defensa y proyectiles especiales.
- `calvitos/systems/animation.py`: estado visual derivado del combate y el movimiento.
- `calvitos/controls.py`: esquemas de teclado, reasignación y persistencia en la carpeta de usuario.
- `calvitos/content.py`: datos del elenco y escenarios. Las estadísticas y el estilo cambian por personaje; los sistemas de combate son compartidos.
- `calvitos/drawing.py`: escenarios, HUD y composición de los luchadores.
- `calvitos/sprites.py`: selección de poses y carga de las hojas PNG.
- `calvitos/effect_drawing.py`: partículas, ondas y efectos de los especiales.
- `calvitos/screens/`: menú, selección, controles, combate, pausa y resultados.
- `calvitos/app.py`: inicia Pyxel y conecta la pantalla activa con sus ciclos de actualización y dibujo.

El combate usa cajas de alcance simples en vez de comparar cada píxel. Los luchadores, componentes y controles se crean al empezar una partida. Las hojas de sprites se cargan en los bancos de Pyxel y se reutilizan mientras están visibles.

## Sprites y efectos

Las hojas de `calvitos/assets/sprites/` tienen 256 × 256 píxeles. Cada una contiene 16 poses de 64 × 64 organizadas en cuatro filas y cuatro columnas. La paleta es la predeterminada de Pyxel y el índice 0 es transparente al dibujar.

Las poses incluyen reposo, pasos, salto, agacharse, guardia, puñetazo, patada, especial, impacto y caída. Los pasos se reproducen en sentido inverso al retroceder. Los efectos especiales se dibujan durante el combate con partículas animadas.

Para regenerar las hojas desde su código fuente y crear una vista previa:

```bash
python tools/build_sprites.py
python tools/render_sprite_preview.py sprites.png
```

Para ejecutar las pruebas:

```bash
python -m unittest discover -s tests
```

## Elenco

La selección recorre ocho luchadores. Cada uno tiene salud, velocidad, daño y alcance propios, una habilidad pasiva y un especial con comportamiento distinto.

- **Calvete** usa Onda de campeón, una onda expansiva dorada que avanza por la pantalla.
- **El Calvito** usa Rebote del barrio, una carga con salto corto y estelas de partículas.
- **La Chispa** usa Onda de fuego, que se expande a su alrededor y daña a quien alcance.
- **Don Bigotes** usa Muro de bigotes, un escudo que permite contraatacar.
- **El Tornillo** usa Temblor del puerto, una onda que alcanza a rivales en el suelo.
- **Sombra** usa Paso fantasma y deja siluetas durante su desplazamiento. Puede saltar dos veces.
- **Doña Brava** usa Abrazo del barrio, que recupera salud y crea una ráfaga cercana.
- **Rayo** usa Descarga azul, un proyectil eléctrico que gana fuerza con Sobrecarga.

Las rivalidades, motivaciones y finales aparecen en las presentaciones de combate, los escenarios y la pantalla de victoria. Las rondas son al mejor de tres. La ventana interna usa 384x224 píxeles, la resolución de la captura arcade de referencia.
