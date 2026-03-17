from pybricks.hubs import EV3Brick
from pybricks.ev3devices import Motor, ColorSensor, UltrasonicSensor
from pybricks.parameters import Port, Color
from pybricks.tools import wait

# Constantes de calibração (serão atualizadas durante a calibração)
se_min = 4
se_max = 40
sd_min = 4
sd_max = 37
se_green = 10
sd_green = 10
se_red = 58
sd_red = 60
se_gray = 43
sd_gray = 42

# Mapeamento otimizado - evita divisões repetidas
def map_range(value, from_low, from_high, to_low=0, to_high=100):
    scale = (to_high - to_low) / (from_high - from_low)
    return int((value - from_low) * scale + to_low)

# Leitura eficiente dos sensores
def read_color_sensors(sensor_e, sensor_d):
    return (map_range(sensor_e.reflection(), se_min, se_max),
            map_range(sensor_d.reflection(), sd_min, sd_max))

# PID otimizado com limites eficientes
def pid(sensor_e, sensor_d, P, VEL, motor_e, motor_d):
    se, sd = read_color_sensors(sensor_e, sensor_d)
    error = ((se - sd) // 2) // 15
    correction = error * P
    
    vel_e = VEL + correction
    vel_d = VEL - correction
    
    # Limites mais eficientes
    vel_e = max(-100, min(100, vel_e))
    vel_d = max(-100, min(100, vel_d))

    motor_e.dc(vel_e)
    motor_d.dc(vel_d)

# Detecção de verde otimizada
def green_test(sensor):
    green_count = 0
    for _ in range(20):  # Reduzido de 100 para 20
        if sensor.color() == Color.GREEN:
            green_count += 1
            if green_count >= 12:  # Early exit
                return True
        wait(5)  # Pequena pausa
    return green_count >= 12

# Funções auxiliares para desvio
def move_motors(motor_e, motor_d, speed_e, speed_d, duration=None):
    if duration:
        motor_e.run_angle(abs(speed_e), duration * abs(speed_e) // 360, wait=False)
        motor_d.run_angle(abs(speed_d), duration * abs(speed_d) // 360)
    else:
        motor_e.dc(speed_e)
        motor_d.dc(speed_d)

def align_to_line(sensor_e, sensor_d, motor_e, motor_d, reverse=False):
    speed = -45 if reverse else 45
    while True:
        se, sd = read_color_sensors(sensor_e, sensor_d)
        if se <= 50 or sd <= 50:
            move_motors(motor_e, motor_d, 0, 0)
            return se, sd

# Desvio de obstáculo otimizado
def desvio_obstaculo(direction, sensor_e, sensor_d, motor_e, motor_d, ev3):
    # Ré inicial
    move_motors(motor_e, motor_d, -360, -360, 50)
    
    # Gira 90°
    if direction == 'R':
        move_motors(motor_e, motor_d, 360, -360, 445)
    else:
        move_motors(motor_e, motor_d, -360, 360, 445)
    
    # Alinha no preto
    align_to_line(sensor_e, sensor_d, motor_e, motor_d, True)
    
    # Movimentos principais com valores otimizados
    move_motors(motor_e, motor_d, 360, 360, 850 if direction == 'R' else 800)
    
    # Gira
    if direction == 'R':
        move_motors(motor_e, motor_d, -360, 360, 445)
    else:
        move_motors(motor_e, motor_d, 360, -360, 445)
    
    # Continua com movimentos...
    move_motors(motor_e, motor_d, 360, 360, 1250 if direction == 'R' else 1200)
    
    # Gira novamente
    if direction == 'R':
        move_motors(motor_e, motor_d, -360, 360, 445)
    else:
        move_motors(motor_e, motor_d, 360, -360, 445)
    
    # Movimento final
    move_motors(motor_e, motor_d, 360, 360, 120)
    
    # Busca pela linha
    while True:
        move_motors(motor_e, motor_d, 50, 50)
        if (direction == 'R' and sensor_d.color() == Color.BLACK) or \
           (direction == 'L' and sensor_e.color() == Color.BLACK):
            move_motors(motor_e, motor_d, 360, 360, 50)
            
            # Gira para alinhar
            if direction == 'R':
                move_motors(motor_e, motor_d, 360, -360, 440)
            else:
                move_motors(motor_e, motor_d, -360, 360, 440)
            
            # Ré final
            move_motors(motor_e, motor_d, -50, -50, 50)
            break

# Área de resgate otimizada
def area_resgate(sensor_e, sensor_d, sensor_ultra, motor_e, motor_d, sensor_f, ev3):
    ev3.speaker.beep()
    move_motors(motor_e, motor_d, 660, 660, 2200)
    move_motors(motor_e, motor_d, 660, -660, 445)
    move_motors(motor_e, motor_d, -660, -660, 445)
    
    # Avança até obstáculo próximo
    while sensor_f.distance() > 50:
        move_motors(motor_e, motor_d, 90, 90)
    
    # Sequência de movimentos otimizada
    move_motors(motor_e, motor_d, 660, 660, 445)
    move_motors(motor_e, motor_d, -660, -660, 310)
    move_motors(motor_e, motor_d, -660, 660, 890)
    move_motors(motor_e, motor_d, -660, -660, 445)
    move_motors(motor_e, motor_d, 660, 660, 100)
    move_motors(motor_e, motor_d, 660, -660, 445)
    
    # Busca pela saída
    while True:
        move_motors(motor_e, motor_d, 80, 80)
        if sensor_d.color() == Color.BLACK and sensor_e.color() == Color.BLACK:
            move_motors(motor_e, motor_d, 0, 0)
            ev3.speaker.beep()
            move_motors(motor_e, motor_d, 360, 360, 250)
            break