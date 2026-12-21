"""Datos de personajes y escenarios; aquí vive el contenido, no la lógica."""

from dataclasses import dataclass


@dataclass(frozen=True, slots=True)
class FighterSpec:
    id: str
    name: str
    title: str
    style: str
    motivation: str
    rivalry_id: str
    rivalry_line: str
    intro: str
    ending: str
    main_color: int
    trim_color: int
    skin_color: int
    hair_color: int
    speed: float
    max_health: int
    punch_damage: int
    kick_damage: int
    punch_range: float
    kick_range: float
    special_kind: str
    special_name: str
    special_damage: int
    special_range: float
    special_cooldown: int
    special_speed: float
    special_life: int
    ability_name: str
    ability_kind: str
    finish_style: str
    fatality_name: str
    fatality_line: str
    victory_line: str


@dataclass(frozen=True, slots=True)
class StageSpec:
    id: str
    name: str
    short_name: str
    subtitle: str
    description: str
    kind: str
    sky: int
    wall: int
    floor: int
    accent: int
    light: int


FIGHTERS = (
    FighterSpec(
        id="calvete", name="CALVETE", title="CAMPEON DEL GIMNASIO", style="Boxeo equilibrado",
        motivation="Recuperar el titulo y mantener abierto el gimnasio.", rivalry_id="calvito",
        rivalry_line="Esta vez, el nombre del cartel sera el mio.",
        intro="Una ultima pelea decidira quien cuida el gimnasio.",
        ending="Calvete cuelga los guantes en la entrada y deja la puerta abierta para todos.",
        main_color=9, trim_color=10, skin_color=14, hair_color=0, speed=1.65,
        max_health=110, punch_damage=7, kick_damage=10, punch_range=25, kick_range=34,
        special_kind="wave", special_name="Onda de campeon", special_damage=15,
        special_range=84, special_cooldown=68, special_speed=3.6, special_life=40,
        ability_name="Coraje", ability_kind="comeback",
        finish_style="champion", fatality_name="GOLPE DEL CAMPEON",
        fatality_line="La onda del titulo lo derriba entre destellos dorados.",
        victory_line="Levanta el cinturon y saluda a su gimnasio.",
    ),
    FighterSpec(
        id="calvito", name="EL CALVITO", title="EL RIVAL QUE FALTABA", style="Contraataque veloz",
        motivation="Demostrar que no es solo la sombra de Calvete.", rivalry_id="calvete",
        rivalry_line="Hoy me recordaran por mi propio nombre.",
        intro="El Calvito llega temprano; hoy no piensa quedarse en segundo plano.",
        ending="El Calvito firma el nuevo letrero del gimnasio con su propio apodo.",
        main_color=12, trim_color=7, skin_color=15, hair_color=0, speed=2.15,
        max_health=82, punch_damage=5, kick_damage=7, punch_range=23, kick_range=30,
        special_kind="dash", special_name="Rebote del barrio", special_damage=14,
        special_range=34, special_cooldown=56, special_speed=5.8, special_life=1,
        ability_name="Paso ligero", ability_kind="light_footed",
        finish_style="rebound", fatality_name="REBOTE FINAL",
        fatality_line="Cruza la arena en un ultimo rebote y queda KO.",
        victory_line="Da una voltereta y firma su propio nombre.",
    ),
    FighterSpec(
        id="chispa", name="LA CHISPA", title="REINA DE LA AZOTEA", style="Patadas acrobaticas",
        motivation="Ganar el premio para salvar el taller familiar.", rivalry_id="bigotes",
        rivalry_line="Si gano, el taller vuelve a encender sus luces.",
        intro="La Chispa convierte cada paso en una promesa para su familia.",
        ending="La Chispa usa el premio para reparar el viejo taller del barrio.",
        main_color=11, trim_color=8, skin_color=15, hair_color=10, speed=2.35,
        max_health=78, punch_damage=4, kick_damage=6, punch_range=22, kick_range=29,
        special_kind="fire_ring", special_name="Onda de fuego", special_damage=15,
        special_range=54, special_cooldown=60, special_speed=0, special_life=0,
        ability_name="Ritmo", ability_kind="quick_recovery",
        finish_style="fire", fatality_name="LLUVIA DE BRASAS",
        fatality_line="Un aro de chispas la envuelve hasta dejarla KO.",
        victory_line="Salta entre chispas y dedica el triunfo al taller.",
    ),
    FighterSpec(
        id="bigotes", name="DON BIGOTES", title="GUARDIAN DEL BARRIO", style="Guardia pesada",
        motivation="Proteger a quienes encontraron casa en el gimnasio.", rivalry_id="chispa",
        rivalry_line="El taller y el gimnasio seguiran en pie. Vamos.",
        intro="Don Bigotes ajusta los guantes que guarda desde su primera pelea.",
        ending="Don Bigotes cuelga una nueva foto en la pared: el barrio entero celebrando.",
        main_color=4, trim_color=10, skin_color=14, hair_color=7, speed=1.25,
        max_health=132, punch_damage=8, kick_damage=11, punch_range=26, kick_range=35,
        special_kind="counter", special_name="Muro de bigotes", special_damage=17,
        special_range=42, special_cooldown=78, special_speed=0, special_life=0,
        ability_name="Guardia ferrea", ability_kind="iron_guard",
        finish_style="moustache", fatality_name="BIGOTE ESTELAR",
        fatality_line="Un giro de bigote dorado lo aturde con elegancia.",
        victory_line="Se alisa el bigote mientras el barrio aplaude.",
    ),
    FighterSpec(
        id="tornillo", name="EL TORNILLO", title="PESO PESADO DEL PUERTO", style="Luchador colosal",
        motivation="Ganar el premio para levantar el taller mecanico.", rivalry_id="sombra",
        rivalry_line="A ver si puedes esquivar el suelo entero.",
        intro="El Tornillo entra despacio; cada paso hace temblar la azotea.",
        ending="El Tornillo abre el taller mecanico y ofrece trabajo a todo el barrio.",
        main_color=5, trim_color=9, skin_color=14, hair_color=4, speed=1.08,
        max_health=148, punch_damage=10, kick_damage=14, punch_range=29, kick_range=38,
        special_kind="quake", special_name="Temblor del puerto", special_damage=21,
        special_range=88, special_cooldown=86, special_speed=0, special_life=0,
        ability_name="Ancla", ability_kind="anchor",
        finish_style="quake", fatality_name="TEMBLOR DEL PUERTO",
        fatality_line="El ultimo temblor le quita el equilibrio y lo derriba.",
        victory_line="Golpea el suelo y ofrece abrir el taller a todos.",
    ),
    FighterSpec(
        id="sombra", name="SOMBRA", title="NADIE VE SU LLEGADA", style="Asaltos aereos",
        motivation="Descubrir quien cerro el viejo dojo de la colina.", rivalry_id="tornillo",
        rivalry_line="No puedes golpear lo que no alcanzas a ver.",
        intro="Sombra aparece en la azotea justo cuando se apagan las luces.",
        ending="Sombra encuentra la llave del dojo y deja una luz encendida.",
        main_color=1, trim_color=12, skin_color=13, hair_color=0, speed=2.45,
        max_health=72, punch_damage=5, kick_damage=7, punch_range=22, kick_range=30,
        special_kind="teleport", special_name="Paso fantasma", special_damage=15,
        special_range=34, special_cooldown=61, special_speed=0, special_life=0,
        ability_name="Doble salto", ability_kind="double_jump",
        finish_style="shadow", fatality_name="PASO FANTASMA",
        fatality_line="Tres sombras la confunden antes del golpe final.",
        victory_line="Desaparece y reaparece con la llave del dojo.",
    ),
    FighterSpec(
        id="brava", name="DONA BRAVA", title="CORAZON DEL GIMNASIO", style="Boxeo tecnico",
        motivation="Mantener el comedor del gimnasio abierto todo el invierno.", rivalry_id="rayo",
        rivalry_line="Una buena guardia tambien sabe cuidar a los suyos.",
        intro="Dona Brava saluda a la grada antes de subir al ring.",
        ending="Dona Brava convierte el premio en comida caliente para todo el gimnasio.",
        main_color=13, trim_color=9, skin_color=14, hair_color=4, speed=1.48,
        max_health=120, punch_damage=8, kick_damage=10, punch_range=25, kick_range=33,
        special_kind="heal_burst", special_name="Abrazo del barrio", special_damage=10,
        special_range=48, special_cooldown=90, special_speed=0, special_life=0,
        ability_name="Aguante", ability_kind="toughness_regen",
        finish_style="heart", fatality_name="ABRAZO DEL BARRIO",
        fatality_line="Un abrazo de luces la deja KO sin un rasguno.",
        victory_line="Abraza al rival y reparte la comida de la victoria.",
    ),
    FighterSpec(
        id="rayo", name="RAYO", title="EL RETADOR ELECTRICO", style="Combate electrico",
        motivation="Conseguir energia para iluminar la cancha del barrio.", rivalry_id="brava",
        rivalry_line="Esta chispa va a encender toda la cancha.",
        intro="Rayo carga los guantes y hace parpadear los focos del mercado.",
        ending="Rayo conecta la cancha al generador y organiza un torneo nocturno.",
        main_color=12, trim_color=10, skin_color=14, hair_color=10, speed=1.86,
        max_health=90, punch_damage=6, kick_damage=8, punch_range=24, kick_range=32,
        special_kind="bolt", special_name="Descarga azul", special_damage=17,
        special_range=100, special_cooldown=64, special_speed=6.2, special_life=48,
        ability_name="Sobrecarga", ability_kind="charged_shot",
        finish_style="lightning", fatality_name="DESCARGA FINAL",
        fatality_line="Una descarga azul lo tumba entre rayos electricos.",
        victory_line="Alza el guante y enciende la cancha del barrio.",
    ),
    FighterSpec(
        id="tung_tung_sahur", name="TUNG TUNG SAHUR", title="TAMBOR DE LA MADRUGADA",
        style="Golpes de kentongan",
        motivation="Despertar al barrio a tiempo para el sahur.", rivalry_id="calvete",
        rivalry_line="Tres golpes y nadie se queda dormido.",
        intro="Si ignoras tres golpes, el Tambor de la Madrugada ya esta aqui.",
        ending="Tras la final, reparte el desayuno y guarda la maza junto al kentongan.",
        main_color=9, trim_color=10, skin_color=14, hair_color=4, speed=1.55,
        max_health=114, punch_damage=7, kick_damage=9, punch_range=26, kick_range=32,
        special_kind="quake", special_name="Pulso de kentongan", special_damage=18,
        special_range=72, special_cooldown=82, special_speed=0, special_life=0,
        ability_name="Madera maciza", ability_kind="toughness",
        finish_style="drum", fatality_name="LLAMADA DE SAHUR",
        fatality_line="Un ultimo golpe de kentongan sacude toda la arena.",
        victory_line="Hace sonar el kentongan y despierta a todo el barrio.",
    ),
)

STAGES = (
    StageSpec(
        "dojo", "DOJO TRADICIONAL", "DOJO", "Aqui empezo todo",
        "Madera, tatami y faroles calidos.", "dojo", 1, 4, 3, 10, 9,
    ),
    StageSpec(
        "street", "CALLE URBANA DE NOCHE", "CALLE", "Neones en la lluvia",
        "Neones frios sobre asfalto mojado.", "street", 1, 1, 5, 12, 10,
    ),
    StageSpec(
        "market", "MERCADO ILUMINADO", "MERCADO", "La ultima luz sigue encendida",
        "Toldos, puestos y guirnaldas vivas.", "market", 1, 4, 3, 9, 10,
    ),
    StageSpec(
        "industrial", "ZONA INDUSTRIAL", "INDUSTRIA", "El turno de medianoche",
        "Acero, tuberias y luces de alarma.", "industrial", 0, 5, 5, 9, 10,
    ),
    StageSpec(
        "coast", "COSTA AL ATARDECER", "COSTA", "La marea trae otro reto",
        "Sol bajo, espuma y muelle de madera.", "coast", 8, 4, 5, 10, 9,
    ),
    StageSpec(
        "rooftop", "AZOTEA LLUVIOSA", "AZOTEA", "La ciudad mira desde abajo",
        "Lluvia fina, charcos y antenas.", "rooftop", 1, 1, 5, 12, 12,
    ),
    StageSpec(
        "festival", "PLAZA DEL FESTIVAL", "FESTIVAL", "Una pelea entre faroles",
        "Faroles rojos y puestos de comida.", "festival", 1, 4, 3, 8, 10,
    ),
    StageSpec(
        "forest", "BOSQUE DEL DOJO", "BOSQUE", "El camino de la colina",
        "Pinos en capas y bruma de dojo.", "forest", 1, 3, 5, 11, 12,
    ),
)
