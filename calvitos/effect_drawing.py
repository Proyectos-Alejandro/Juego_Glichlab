"""Efectos pixelados de movimiento y de los ocho especiales."""

import math

import pyxel

from .components import Fighter, FighterState
from .sprites import draw_fighter_pose
from .systems.effects import fire_ring_radius


_KO_GLYPHS = {
    "K": ("10001", "10010", "10100", "11000", "10100", "10010", "10001"),
    "O": ("01110", "10001", "10001", "10001", "10001", "10001", "01110"),
    ".": ("00", "00", "00", "00", "00", "11", "11"),
}
_IMPACT_RAYS = (
    (-1, -1), (0, -1), (1, -1), (-1, 0),
    (1, 0), (-1, 1), (0, 1), (1, 1),
)


def _dot(x, y, color):
    pyxel.rect(round(x), round(y), 1, 1, color)


def _path(points, color):
    for (x1, y1), (x2, y2) in zip(points, points[1:]):
        pyxel.line(round(x1), round(y1), round(x2), round(y2), color)


def _arc(x, y, rx, ry, start, end, color, step=12):
    angles = list(range(start, end, step)) + [end]
    _path([(x + rx * math.cos(math.radians(a)), y + ry * math.sin(math.radians(a))) for a in angles], color)


def _spark(x, y, color, size=2, core=7):
    x, y = round(x), round(y)
    pyxel.line(x - size, y, x + size, y, color)
    pyxel.line(x, y - size, x, y + size, color)
    _dot(x, y, core)


def _noise(index, salt=0):
    """Variación estable para que las partículas no parpadeen al dibujar."""
    return ((index * 73 + salt * 37 + 19) ^ (index * 29 + salt * 11)) & 255


def _flame(x, y, size, phase):
    x, y, size = round(x), round(y), max(1, round(size))
    bend = -1 if phase % 2 else 1
    pyxel.tri(x-size,y,x-size,y-size,x+bend,y-2*size,8)
    pyxel.tri(x-size,y,x+bend,y-2*size,x+size,y,8)
    pyxel.tri(x-size,y,x+bend,y-size-1,x+size,y,9)
    pyxel.tri(x-size+1,y,x,y-size,x+size-1,y,10)
    _dot(x,y,10)


def _fire_ring(fighter, age):
    x, y = fighter.x, fighter.foot_y - 21
    radius = fire_ring_radius(fighter.spec.special_range, age)
    color = 10 if age < 15 else 9
    _arc(x,y,radius,radius*0.58,0,360,8,8)
    _arc(x,y,max(2,radius-3),max(2,radius*0.58-2),0,360,color,8)
    for angle in range(0, 360, 40):
        _arc(x,y,max(2,radius-1),max(2,radius*0.58-1),angle,angle+19,10,5)
    for i in range(18):
        angle = math.tau * i / 18 + age * 0.035
        px = x + radius * math.cos(angle)
        py = y + radius * 0.58 * math.sin(angle)
        if age < 19 and i % 2 == 0:
            _flame(px,py,2+(_noise(i,age//3)%3),i+age)
        else:
            _spark(px,py,9 if i%2 else 10,1,7)
    for i in range(10):
        angle = math.tau * _noise(i,2) / 256
        distance = radius + 3 + (_noise(i,3) % 8) * age / 24
        _dot(x + math.cos(angle)*distance, y + math.sin(angle)*distance*0.6 - age*0.3, 10 if i%2 else 8)


def _bounce(fighter, effect):
    x, y = fighter.x, fighter.foot_y
    for offset in (0, 5, 10):
        if effect.age >= offset:
            px = x - fighter.facing * (offset + 7)
            _arc(px,y-2-offset*0.2,5,2,0,360,10 if offset==0 else 11,45)
    for i in range(9):
        px = x - fighter.facing * (8 + _noise(i,1)%22)
        py = y - 3 - (_noise(i,2)%12) * (1 - (effect.age%9)/12)
        _dot(px,py,7 if i%3==0 else 11)
    if effect.age < 9:
        _arc(effect.x,effect.foot_y,9+effect.age,3,180,360,10,20)


def _shield(fighter, effect):
    x, y, direction = fighter.x, fighter.foot_y - 25, fighter.facing
    for inset, color in ((0,10),(3,7),(6,9)):
        points = []
        for dy in range(-23, 24, 3):
            bulge = math.sqrt(max(0, 1 - (dy/24)**2)) * (12-inset/2)
            points.append((x + direction*(13+bulge-inset), y+dy))
        _path(points,color)
    center = x + direction*21
    # Dos espirales forman los extremos del bigote del escudo.
    for side in (-1,1):
        points = [(center,y), (center+side*4,y-3), (center+side*8,y-2),
                  (center+side*10,y-4), (center+side*10,y-7), (center+side*8,y-8),
                  (center+side*7,y-6)]
        _path(points,10)
        _path([(a,b+1) for a,b in points[:-2]],7)
    for i in range(6):
        _spark(x+direction*(16+_noise(i,2)%15),y-20+_noise(i,effect.age//6)%41,10,1)


def _quake(fighter, effect):
    direction = effect.facing
    reach = min(fighter.spec.special_range, 12 * (effect.age + 1))
    x, y = effect.x, effect.foot_y + 1
    for layer, color in ((0,9),(3,10)):
        points = [(x,y-layer)]
        for distance in range(8, int(reach)+1, 8):
            rise = (3 + _noise(distance,layer)%5) * (1 if distance%16 else -1)
            points.append((x+direction*distance,y-layer-rise))
        _path(points,color)
    for i in range(14):
        distance = _noise(i,4) % max(1, int(reach))
        height = 3 + ((_noise(i,5)%12) * (1 - (effect.age%12)/14))
        px, py = x+direction*distance, y-height
        pyxel.rect(round(px),round(py),2,2,9 if i%2 else 4)
        _dot(px,py-1,10)


def _ghosts(fighter, effect):
    if effect.age > 17:
        return
    for index in range(3, 0, -1):
        fraction = index / 4
        x = round(fighter.x + (effect.x-fighter.x)*fraction)
        y = round(fighter.foot_y + (effect.foot_y-fighter.foot_y)*fraction)
        try:
            if hasattr(pyxel, "dither"):
                pyxel.dither(0.35 + (3-index)*0.12)
            for color in range(1,16):
                pyxel.pal(color, 5 if index==3 else 12 if index==2 else 6)
            draw_fighter_pose(fighter.spec,x,y,effect.facing,FighterState.WALK,index*3,shadow=False)
        finally:
            pyxel.pal()
            if hasattr(pyxel, "dither"):
                pyxel.dither(1.0)
    for i in range(12):
        f = _noise(i,3)/255
        px = effect.x + (fighter.x-effect.x)*f
        py = effect.foot_y - 12 - _noise(i,6)%35
        _spark(px,py,6 if i%2 else 12,1)


def _heart(x, y, color):
    _path([(x,y+3),(x-4,y-1),(x-4,y-3),(x-2,y-4),(x,y-2),(x+2,y-4),
           (x+4,y-3),(x+4,y-1),(x,y+3)],color)
    _dot(x-2,y-2,7)


def _embrace(fighter, effect):
    x, y = fighter.x, fighter.foot_y-22
    radius = 15 + min(12, effect.age)
    _arc(x,y,radius,20,20,155,14)
    _arc(x,y,radius,20,205,340,10)
    for side in (-1, 1):
        _path([(x+side*radius,y-6),(x+side*(radius+2),y+1),
               (x+side*(radius-2),y+8),(x+side*8,y+12),(x+side*3,y+10)],14)
        _spark(x+side*3,y+10,10,2)
    for i in range(7):
        angle = math.tau*i/7 + effect.age*0.045
        _heart(x + (radius+4)*math.cos(angle), y + 22*math.sin(angle), 14 if i%2 else 10)
    for i in range(8):
        _dot(x-18+_noise(i,2)%37,y+12-((effect.age+_noise(i,1))%36),7)


def _cast_flash(fighter, effect):
    x = fighter.x + fighter.facing*15
    y = fighter.foot_y-31
    color = 10 if fighter.spec.special_kind == "wave" else 12
    _spark(x,y,color,3)
    for i in range(5):
        _dot(x+fighter.facing*(_noise(i,2)%8),y-4+_noise(i,effect.age//3)%9,7)


def draw_effects(fighters: list[Fighter], foreground: bool) -> None:
    for fighter in fighters:
        if not foreground:
            state = fighter.animation.state
            if state == FighterState.WALK:
                direction = 1 if fighter.movement.x_velocity > 0 else -1
                for i in range(4):
                    x = fighter.x - direction*(8 + (_noise(i,2)+fighter.animation.frame)%13)
                    y = fighter.foot_y - 1 - (_noise(i,1)%4)
                    _dot(x,y,6 if i%2 else 5)
            elif state == FighterState.JUMP:
                for i in range(3):
                    _dot(fighter.x-fighter.facing*(4+i*3),fighter.foot_y+2+i*2,6)
        effect = fighter.combat.effect
        if not effect.active:
            continue
        kind = fighter.spec.special_kind
        if not foreground:
            if kind == "teleport":
                _ghosts(fighter,effect)
            elif kind == "quake":
                _quake(fighter,effect)
            elif kind == "dash":
                _bounce(fighter,effect)
        else:
            if kind == "fire_ring":
                _fire_ring(fighter,effect.age)
            elif kind == "counter" and fighter.combat.counter_timer > 0:
                _shield(fighter,effect)
            elif kind == "heal_burst":
                _embrace(fighter,effect)
            elif kind in ("wave", "bolt") and effect.age < 8:
                _cast_flash(fighter,effect)


def _champion_wave(projectile, direction, age):
    x, y = int(projectile.x), int(projectile.y)
    radius = 6 + min(9, age // 3)
    for inset, color in ((0,10),(2,9),(4,7)):
        points = []
        for dy in range(-radius, radius+1, 2):
            bulge = math.sqrt(max(0, 1-(dy/radius)**2))*radius*0.6
            points.append((x+direction*(bulge-inset),y+dy))
        _path(points,color)
    for i in range(8):
        px = x-direction*(4+_noise(i,2)%14)
        py = y-radius+_noise(i,3)%(radius*2+1)
        _spark(px,py,10,1)


def _blue_bolt(projectile, direction, age):
    x, y = int(projectile.x), int(projectile.y)
    points = []
    for i in range(9):
        px = x - direction*(i*3-5)
        py = y + (0 if i in (0,8) else (_noise(i,age//2)%9)-4)
        points.append((px,py))
    _path(points,5)
    _path([(px,py-1) for px,py in points],12)
    _path(points[:6],7)
    _spark(x,y,6,3)
    for i in range(5):
        _dot(x-direction*(7+_noise(i,1)%23),y-6+_noise(i,age//3)%13,12 if i%2 else 7)


def draw_projectiles(fighters: list[Fighter]) -> None:
    for fighter in fighters:
        projectile = fighter.combat.projectile
        if not projectile.active:
            continue
        direction = 1 if projectile.velocity_x > 0 else -1
        age = max(0, fighter.spec.special_life - projectile.life)
        if fighter.spec.special_kind == "bolt":
            _blue_bolt(projectile,direction,age)
        else:
            _champion_wave(projectile,direction,age)


def draw_ko_text(
    fighter: Fighter,
    age: int,
    center_x: float | None = None,
    foot_y: float | None = None,
) -> None:
    """Rótulo de K.O. en letras pixeladas durante la caída."""
    x = fighter.x if center_x is None else center_x
    floor = fighter.foot_y if foot_y is None else foot_y
    scale = 3
    width = 16 * scale
    height = 7 * scale
    text_x = max(4, min(380 - width, round(x) - width // 2))
    text_y = max(34, round(floor) - 87 - (age // 4) % 2)
    flash = age % 12 < 3

    pyxel.rect(text_x - 5, text_y - 4, width + 10, height + 8, 0)
    pyxel.rectb(text_x - 5, text_y - 4, width + 10, height + 8, 10 if flash else 8)
    pyxel.line(text_x - 11, text_y + height // 2, text_x - 6, text_y + height // 2, 10)
    pyxel.line(
        text_x + width + 5,
        text_y + height // 2,
        text_x + width + 10,
        text_y + height // 2,
        10,
    )

    for letter, offset in (("K", 0), (".", 7), ("O", 11)):
        for row, pattern in enumerate(_KO_GLYPHS[letter]):
            for column, pixel in enumerate(pattern):
                if pixel != "1":
                    continue
                pixel_x = text_x + (offset + column) * scale
                pixel_y = text_y + row * scale
                pyxel.rect(pixel_x + 1, pixel_y + 1, scale, scale, 8)
                pyxel.rect(pixel_x, pixel_y, scale, scale, 7 if flash else 10)


def draw_impact_sparks(x: float, y: float, age: int, strength: int, color: int) -> None:
    """Chispa breve de impacto, con rayos que se abren desde el punto del golpe."""
    if age < 0 or age >= 12:
        return
    center_x, center_y = round(x), round(y)
    reach = 3 + age * 2 + strength
    flash_color = 7 if age < 2 else color
    for index, (direction_x, direction_y) in enumerate(_IMPACT_RAYS):
        if index % 2 and age > 7:
            continue
        inner = 2 + age // 2
        outer = reach + (index % 3)
        pyxel.line(
            center_x + direction_x * inner,
            center_y + direction_y * inner,
            center_x + direction_x * outer,
            center_y + direction_y * outer,
            flash_color if index % 2 == 0 else 10,
        )
    if age < 5:
        pyxel.circb(center_x, center_y, max(2, 8 - age), 7 if age < 2 else color)


def draw_blood_splatter(
    fighter: Fighter,
    age: int,
    center_x: float | None = None,
    foot_y: float | None = None,
    intensity: float = 1.0,
) -> None:
    """Gotas y una pequena mancha roja en el impacto del KO."""
    impact_age = age - 74
    if impact_age < 0:
        return

    x = fighter.x if center_x is None else center_x
    floor = 166.0 if foot_y is None else foot_y
    count = max(8, int(12 * intensity))
    if impact_age < 36:
        for index in range(count):
            side = (index * 5) % 9 - 4
            velocity_x = side * 0.52
            velocity_y = 1.1 + (index * 3 % 6) * 0.22
            px = x + velocity_x * impact_age
            py = floor - 17 - velocity_y * impact_age + 0.085 * impact_age * impact_age
            if py < floor - 2:
                color = 8 if index % 3 else 2
                size = 2 if index % 4 == 0 else 1
                pyxel.rect(round(px), round(py), size, size, color)

    if impact_age >= 7:
        width = min(26, max(4, int((impact_age - 4) * intensity)))
        left = round(x) - width // 2
        top = round(floor) - 2
        pyxel.rect(left, top, width, 3, 2)
        if width > 6:
            pyxel.rect(left + 2, top, width - 4, 2, 8)
            pyxel.rect(left + width // 3, top - 1, max(2, width // 3), 1, 14)


def draw_fatality_effect(
    fighter: Fighter,
    age: int,
    center_x: float | None = None,
    foot_y: float | None = None,
) -> None:
    """Remate pixelado y no gráfico, elegido por el estilo de quien cae."""
    x = fighter.x if center_x is None else center_x
    floor = fighter.foot_y if foot_y is None else foot_y
    y = floor - 25
    age = max(0, age)
    style = fighter.spec.finish_style

    if style == "champion":
        radius = min(34, 5 + age * 1.15)
        _arc(x, y, radius, radius * 0.62, 0, 360, 10, 12)
        if age < 28:
            for index in range(8):
                angle = math.tau * index / 8
                _spark(
                    x + math.cos(angle) * radius,
                    y + math.sin(angle) * radius * 0.62,
                    10 if index % 2 else 7,
                    2,
                )
    elif style == "rebound":
        for index in range(3):
            delay = index * 6
            local_age = age - delay
            if 0 <= local_age < 24:
                drift = (index - 1) * (4 + local_age // 3)
                height = 8 + local_age // 2
                _arc(x + drift, y - height, 5 + local_age // 2, 3, 0, 360, 11, 30)
        for index in range(5):
            star_y = y - 10 - ((age * 2 + index * 9) % 38)
            star_x = x + (index - 2) * 9
            if age < 50:
                _spark(star_x, star_y, 7 if index % 2 else 10, 1)
    elif style == "fire":
        if age < 68:
            for index in range(9):
                rise = (age * (1 + index % 2) + index * 11) % 43
                flame_x = x + (index - 4) * 7 + (_noise(index, age // 8) % 5) - 2
                _flame(flame_x, floor - 3 - rise, 2 + index % 2, age + index)
    elif style == "moustache":
        scale = 1.0 + min(0.7, age / 45)
        for side in (-1, 1):
            points = [
                (x, y + 4),
                (x + side * 6 * scale, y + 1),
                (x + side * 11 * scale, y + 3),
                (x + side * 15 * scale, y - 1),
                (x + side * 17 * scale, y - 6),
                (x + side * 14 * scale, y - 9),
            ]
            _path(points, 10)
            _path([(px, py + 2) for px, py in points[:-1]], 7)
        if age < 48:
            _spark(x, y - 13, 10, 3)
    elif style == "quake":
        reach = min(58, age * 2 + 5)
        for side in (-1, 1):
            points = [(x, floor + 1)]
            for index in range(1, 6):
                points.append((x + side * min(reach, index * 11), floor + (index % 2) * 3))
            _path(points, 9)
            _path([(px, py + 2) for px, py in points], 4)
        if age < 34:
            _spark(x, floor - 2, 10, max(1, 4 - age // 12))
    elif style == "drum":
        for ring in range(3):
            ring_age = age - ring * 7
            if 0 <= ring_age < 32:
                radius = 4 + ring_age * 2
                color = 10 if ring % 2 == 0 else 9
                _arc(x, floor - 30, radius, radius * 0.48, 205, 335, color, 12)
        if age < 24 and age % 6 < 3:
            _spark(x, floor - 30, 7, 3)
    elif style == "shadow":
        for index in range(3):
            offset = (index - 1) * (10 + age // 4)
            fade = max(3, 6 - age // 20)
            pyxel.rectb(round(x + offset - 10), round(floor - 49), 20, 42, fade)
            _arc(x + offset, y, 7 + index * 3, 12 + index * 2, 205, 335, 12, 22)
        if age < 38:
            for index in range(4):
                _spark(x + (index - 2) * 12, y - 16 - _noise(index, age // 4) % 19, 6, 1)
    elif style == "heart":
        if age < 75:
            for index in range(8):
                rise = (age + index * 7) % 42
                side = -1 if index % 2 else 1
                heart_x = x + side * (11 + (index % 3) * 7)
                _heart(heart_x, floor - 17 - rise, 14 if index % 2 else 10)
    elif style == "lightning":
        if age < 64:
            for index in range(4):
                side = -1 if index % 2 else 1
                start_x = x + side * (6 + index * 3)
                start_y = floor - 49 - (index % 2) * 9
                points = [(start_x, start_y)]
                for step in range(1, 6):
                    points.append(
                        (start_x + side * (step % 2) * 7, start_y + step * 8)
                    )
                _path(points, 5)
                _path([(px + side, py) for px, py in points], 12)
            if age % 8 < 4:
                _spark(x, y, 7, 4)


def draw_victory_celebration(
    fighter: Fighter,
    age: int,
    center_x: float | None = None,
    foot_y: float | None = None,
    facing: int | None = None,
) -> None:
    """Dibuja una pose y un efecto de victoria propios de cada personaje."""
    x = fighter.x if center_x is None else center_x
    floor = fighter.foot_y if foot_y is None else foot_y
    direction = fighter.facing if facing is None else facing
    style = fighter.spec.finish_style
    cycle = age % 48
    lift = cycle if cycle < 9 else 18 - cycle if cycle < 18 else 0
    pose = FighterState.IDLE
    attack_kind = 0
    attack_timer = 0

    if style == "champion":
        pose, attack_kind, attack_timer = FighterState.ATTACK, 1, 5 + age % 6
    elif style in ("rebound", "fire"):
        pose = FighterState.JUMP
    elif style == "moustache":
        pose = FighterState.GUARD
    elif style == "quake":
        pose, attack_kind, attack_timer = FighterState.ATTACK, 2, 8
    elif style == "shadow":
        pose = FighterState.WALK
    elif style == "heart":
        pose = FighterState.GUARD
    elif style == "lightning":
        pose, attack_kind, attack_timer = FighterState.ATTACK, 3, 7
    elif style == "drum":
        pose, attack_kind, attack_timer = FighterState.ATTACK, 3, 7

    bob = -lift if style in ("rebound", "fire", "shadow") else 0
    shake = (age % 3) - 1 if style == "quake" and age % 24 < 4 else 0
    x = round(x + shake)
    floor = round(floor + bob)
    draw_fighter_pose(
        fighter.spec,
        x,
        floor,
        direction,
        pose,
        age,
        attack_kind,
        attack_timer,
    )

    y = floor - 48
    if style == "champion":
        for index in range(5):
            _spark(x + (index - 2) * 10, y - _noise(index, age // 5) % 11, 10, 2)
    elif style == "rebound":
        _arc(x, floor - 12, 15 + age % 10, 5, 0, 360, 11, 30)
        _spark(x - direction * 23, floor - 20, 7, 2)
    elif style == "fire":
        for index in range(7):
            _flame(x + (index - 3) * 8, floor - 2 - _noise(index, age // 4) % 16, 2, age + index)
    elif style == "moustache":
        for side in (-1, 1):
            points = [
                (x, y + 3),
                (x + side * 6, y),
                (x + side * 11, y + 2),
                (x + side * 15, y - 2),
                (x + side * 17, y - 7),
            ]
            _path(points, 10)
            _path([(px, py + 2) for px, py in points], 7)
    elif style == "quake":
        for side in (-1, 1):
            pyxel.line(x, floor, x + side * (20 + age % 12), floor - 3, 9)
            pyxel.line(x + side * 9, floor - 1, x + side * 15, floor - 5, 10)
    elif style == "drum":
        pulse_x = x + direction * 13
        for ring in range(3):
            radius = 8 + (age * 2 + ring * 8) % 22
            color = 10 if ring % 2 == 0 else 9
            _arc(pulse_x, floor - 31, radius, radius * 0.48, 205, 335, color, 12)
        if age % 8 < 3:
            _spark(pulse_x, floor - 31, 7, 3)
    elif style == "shadow":
        for index in range(3):
            trail_x = x - direction * (10 + index * 9)
            pyxel.rectb(trail_x - 8, floor - 43, 16, 35, 6 if index == 0 else 5)
    elif style == "heart":
        for index in range(5):
            side = -1 if index % 2 else 1
            _heart(x + side * (12 + index * 3), y - _noise(index, age // 5) % 23, 14)
    elif style == "lightning":
        points = [
            (x - 19, y + 2),
            (x - 10, y - 6),
            (x - 4, y - 1),
            (x + 4, y - 15),
            (x + 9, y - 5),
            (x + 18, y - 9),
        ]
        _path(points, 5)
        _path([(px, py - 1) for px, py in points], 12)
        if age % 6 < 3:
            _spark(x, y - 8, 7, 3)
