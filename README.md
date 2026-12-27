# Mortal Larpers

Juego de lucha local para dos personas, creado con Python y Pyxel. Es un prototipo original de pixel art que toma como referencia la sencillez de los arcades de lucha de 1987.

![Combate entre Calvete y Rayo en la Plaza del festival](docs/img/combate.gif)

| Nueve luchadores | Ocho mapas |
|---|---|
| ![Pantalla de selección de luchador](docs/img/luchadores.png) | ![Galería de mapas](docs/img/mapas.png) |

## Controles

Los dos jugadores comparten teclado. Puedes cambiar cada tecla desde **Controles** en el menú y guardar el cambio para próximas sesiones.

| Acción | Jugador 1 | Jugador 2 (sin teclado numérico) |
|---|---|---|
| Moverse | A / D | J / L |
| Saltar | W | I |
| Agacharse | S | K |
| Puñetazo | F | U |
| Patada | G | O |
| Especial | H | P |
| Defender | Shift izquierdo | Shift derecho |
| Interactuar | E | M |

El jugador 2 usa por defecto **J / L** para moverse, **I** para saltar, **K** para agacharse, **U / O** para atacar, **P** para el especial, **Shift derecho** para defender y **M** para interactuar. En la pantalla de controles, pulsa **Tab** para alternar al esquema con teclado numérico. También puedes reasignar cada acción individualmente.

Durante el combate puedes saltar por encima del rival y cambiar de lado. Los luchadores se orientan hacia su oponente, así que también puedes atacarlo desde detrás.

En selección de luchador, cada jugador se mueve con sus teclas izquierda/derecha y confirma con su puñetazo. En la galería de mapas, izquierda/derecha recorre columnas y salto/agacharse cambia de fila; cada jugador confirma con su puñetazo. Ambos deben confirmar el mismo mapa. **Esc** vuelve a la pantalla anterior y, durante el combate, abre la pausa. El menú se navega con flechas y Enter.

## Ejecutar

Necesitas Python 3.10 o posterior. Instala Pyxel y ejecuta el punto de entrada:

```bash
python -m pip install -r requirements.txt
python main.py
```

También puedes abrir `juego.html` en el navegador. El archivo incluye el juego y carga el runtime web oficial de Pyxel desde su CDN, por lo que necesita conexión a internet.

## Arquitectura

- `calvitos/components.py`: estado del luchador y componentes reutilizables de movimiento, salud, combate, animación e intención de entrada.
- `calvitos/systems/input.py`: lectura de controles.
- `calvitos/systems/movement.py`: movimiento, salto, gravedad y separación de los luchadores.
- `calvitos/systems/collision.py`: comprobaciones de alcance y aplicación del daño.
- `calvitos/systems/combat.py`: ataques, ventanas activas, defensa y proyectiles especiales.
- `calvitos/systems/animation.py`: estado visual derivado del combate y el movimiento.
- `calvitos/controls.py`: esquemas de teclado, reasignación y persistencia en la carpeta de usuario.
- `calvitos/content.py`: datos del elenco y ocho mapas, con sus nombres, descripciones, remates y celebraciones.
- `calvitos/drawing.py`: escenarios, miniaturas, HUD y composición de los luchadores.
- `calvitos/stage_drawing.py` y `calvitos/assets/maps/`: ilustraciones y animación ambiental de cada escenario.
- `calvitos/arena.py`, `calvitos/systems/arena.py` y `calvitos/arena_drawing.py`: estaciones, orbes y bonificaciones.
- `calvitos/sprites.py`: selección de poses y carga de las hojas PNG.
- `calvitos/effect_drawing.py`: partículas, ondas, remates finales y efectos de los especiales.
- `calvitos/music.py`: carga las pistas OGG una vez y las cambia según la pantalla y el mapa.
- `calvitos/sfx.py`: sonidos arcade sintetizados para la interfaz, el movimiento y el combate.
- `calvitos/screens/`: menú, selección de luchador, galería de mapas, controles, combate, pausa y resultados.
- `calvitos/app.py`: inicia Pyxel y conecta la pantalla activa con sus ciclos de actualización y dibujo.

El combate usa cajas de alcance simples en vez de comparar cada píxel. Los luchadores, componentes y controles se crean al empezar una partida. Las hojas de sprites se cargan en los bancos de Pyxel y se reutilizan mientras están visibles.

## Sprites y efectos

Las hojas de `calvitos/assets/sprites/` tienen 256 × 256 píxeles. Cada una contiene 16 poses de 64 × 64 organizadas en cuatro filas y cuatro columnas. La paleta es la predeterminada de Pyxel y el índice 0 es transparente al dibujar.

La música está en `calvitos/assets/music/`: `menu_theme.ogg` se usa fuera del combate, `fight_maps_1_4.ogg` en los cuatro primeros mapas y `fight_maps_5_8.ogg` en los cuatro últimos. La pausa y sus controles mantienen la pista del mapa actual.

Los efectos de sonido se sintetizan con Pyxel y usan canales separados de la música para no interrumpirla. Incluyen navegación y confirmación de menús, cambio de luchador, saltos, puñetazos, patadas, impactos, bloqueos, KO y un sonido propio para cada especial.

Los ocho luchadores originales usan hojas redibujadas con siluetas más grandes, sombreado por capas y detalles propios. Sus puñetazos recorren preparación, extensión, impacto y recuperación; las patadas recorren carga, extensión y retorno. El impacto se activa durante la extensión, y un pequeño desplazamiento del cuerpo acompaña el golpe. Tung Tung Sahur conserva su hoja original y usa una secuencia temporal de preparación, impacto y recuperación. Los pasos se reproducen en sentido inverso al retroceder.

Cada impacto tiene una breve pausa, sacudida de pantalla y destello de chispas. Los golpes más fuertes producen una sacudida más marcada.

Para crear hojas de reserva si falta alguna y generar una vista previa:

```bash
python tools/build_sprites.py
python tools/render_sprite_preview.py sprites.png
```

El manifest indica qué luchadores usan las poses nuevas (`modern_frames`) y cuáles mantienen la hoja clásica (`legacy_fighters`). El generador conserva las hojas que ya existen.

## Escenarios y objetos interactivos

Cada mapa tiene una ilustración de 384 × 224 píxeles y una capa animada con lluvia, luces, humo, agua, pétalos o luciérnagas. La galería muestra vistas de las ilustraciones. Para regenerarlas desde el código fuente, ejecuta `python tools/build_maps.py`.

Durante el combate aparecen entre una y tres estaciones activas. Acércate por el suelo y pulsa **Interactuar** cuando aparezca la indicación. Cada estación dispone de una a tres cargas para todo el combate y espera tres segundos entre usos.

- **Potencia** aumenta un 35 % el daño de los siguientes ataques y acumula hasta dos cargas.
- **Impulso** aumenta la velocidad de movimiento temporalmente.
- **Salud** recupera puntos de vida hasta el máximo del luchador.
- **Pulso** libera una onda de energía hacia el rival.

Cada 22 a 28 segundos de juego cae un orbe de energía. Lo recoge automáticamente el primer luchador que lo alcance y obtiene una o dos cargas de potencia. El orbe desaparece al recogerlo o tras unos diez segundos. Las cargas se gastan al iniciar un ataque, aunque falle. La cuenta de caídas continúa entre rondas. Las estaciones y las caídas tienen señales sonoras propias.

Para ejecutar las pruebas:

```bash
python -m unittest discover -s tests
```

## Elenco

La selección recorre nueve luchadores. Cada uno tiene salud, velocidad, daño y alcance propios, una habilidad pasiva y un especial con comportamiento distinto.

- **Calvete** usa Onda de campeón, una onda expansiva dorada que avanza por la pantalla.
- **El Calvito** usa Rebote del barrio, una carga con salto corto y estelas de partículas.
- **La Chispa** usa Onda de fuego, que se expande a su alrededor y daña a quien alcance.
- **Don Bigotes** usa Muro de bigotes, un escudo que permite contraatacar.
- **El Tornillo** usa Temblor del puerto, una onda que alcanza a rivales en el suelo.
- **Sombra** usa Paso fantasma y deja siluetas durante su desplazamiento. Puede saltar dos veces.
- **Doña Brava** usa Abrazo del barrio, que recupera salud y crea una ráfaga cercana.
- **Rayo** usa Descarga azul, un proyectil eléctrico que gana fuerza con Sobrecarga.
- **Tung Tung Sahur** golpea con su maza y libera el Pulso de kentongan; su Madera maciza reduce el daño recibido.

Las rivalidades, motivaciones y finales aparecen en las presentaciones de combate, los escenarios y la pantalla de victoria. Los mapas disponibles son:

- **Dojo tradicional**: madera, tatami y faroles.
- **Calle urbana de noche**: edificios, neones y asfalto mojado.
- **Mercado iluminado**: puestos, toldos y guirnaldas.
- **Zona industrial**: acero, tuberías y señales de alarma.
- **Costa al atardecer**: sol bajo, agua y muelle.
- **Azotea lluviosa**: antenas, lluvia y reflejos.
- **Plaza del festival**: puerta del santuario y faroles.
- **Bosque del dojo**: pinos en capas y bruma.

La galería enseña una miniatura de cada mapa y una vista ampliada de la elección de cada jugador. En una revancha o al reiniciar, vuelve a abrirse con el último mapa preseleccionado. Todos conservan el mismo suelo y límites; sus capas y texturas quedan al fondo para que los luchadores sigan siendo legibles. Las rondas son al mejor de tres. La ventana interna usa 384x224 píxeles, la resolución de la captura arcade de referencia.

En un KO aparece un rótulo breve sobre el luchador caído, que rebota por el aire antes de tocar el suelo. El impacto deja una salpicadura pixelada. Si ese KO decide la partida, se muestra un remate acorde con el personaje derrotado; la pantalla final anima una celebración propia del campeón y enseña sus líneas de victoria y cierre.
