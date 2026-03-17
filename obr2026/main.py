#!/usr/bin/env pybricks-micropython

from pybricks.hubs import EV3Brick
from pybricks.ev3devices import Motor, ColorSensor, UltrasonicSensor
from pybricks.parameters import Port, Color, Button
from pybricks.tools import wait, StopWatch
from pybricks.media.ev3dev import ImageFile
import funcoes

# Constantes ajustadas
P = 25 
VEL = 60
OBSTACLE_DISTANCE = 40

# Inicialização
ev3 = EV3Brick()
sensor_e = ColorSensor(Port.S2)
sensor_d = ColorSensor(Port.S3)
sensor_f = UltrasonicSensor(Port.S1)
sensor_ultra = UltrasonicSensor(Port.S4)
motor_e = Motor(Port.B)
motor_d = Motor(Port.C)
action_timer = StopWatch()

ev3.screen.load_image(ImageFile.EV3_ICON)

# Variáveis de estado
obstacle_count = 0
last_detection = 0

# Loop principal otimizado
while True:
    # Detecção de obstáculo com debounce
    current_time = action_timer.time()
    if sensor_f.distance() <= OBSTACLE_DISTANCE:
        if current_time - last_detection > 250:  # Debounce
            obstacle_count += 1
            last_detection = current_time
    else:
        obstacle_count = 0
    
    # Desvia obstáculo após 3 detecções consistentes
    if obstacle_count >= 3:
        motor_e.hold()
        motor_d.hold()
        funcoes.desvio_obstaculo('L', sensor_d, sensor_e, motor_e, motor_d, ev3)
        obstacle_count = 0
        continue
    
    # Segue linha
    funcoes.pid(sensor_e, sensor_d, P, VEL, motor_e, motor_d)
    
    # Leitura dos sensores (uma vez por ciclo)
    se, sd = funcoes.read_color_sensors(sensor_e, sensor_d)
    
    # Detecção de verde
    if sd <= funcoes.sd_green or se <= funcoes.se_green:
        motor_e.hold()
        motor_d.hold()
        
        # Verifica se é verde
        is_green_e = funcoes.green_test(sensor_e) if se <= funcoes.se_green else False
        is_green_d = funcoes.green_test(sensor_d) if sd <= funcoes.sd_green else False
        
        if is_green_e and is_green_d:
            # Beco sem saída
            funcoes.move_motors(motor_e, motor_d, 360, -360, 890)
            funcoes.move_motors(motor_e, motor_d, 360, 360, 120)
        elif is_green_d:
            # Curva verde direita
            funcoes.move_motors(motor_e, motor_d, 360, 360, 100)
            funcoes.move_motors(motor_e, motor_d, 360, -360, 430)
            funcoes.move_motors(motor_e, motor_d, 360, 360, 130)
        elif is_green_e:
            # Curva verde esquerda
            funcoes.move_motors(motor_e, motor_d, 360, 360, 100)
            funcoes.move_motors(motor_e, motor_d, -360, 360, 430)
            funcoes.move_motors(motor_e, motor_d, 360, 360, 130)
        
        # Encruzilhada
        elif sd <= funcoes.sd_green and se <= funcoes.se_green:
            ev3.speaker.beep()
            funcoes.move_motors(motor_e, motor_d, 360, 360, 30)
            
            # Gira para alinhar
            while sd >= 70:
                funcoes.move_motors(motor_e, motor_d, -60, 60)
                se, sd = funcoes.read_color_sensors(sensor_e, sensor_d)
            
            # Segue por tempo fixo
            timer_start = action_timer.time()
            while action_timer.time() - timer_start < 500:
                funcoes.pid(sensor_e, sensor_d, 75, VEL, motor_e, motor_d)
    
    # Detecção de vermelho
    if (abs(se - funcoes.se_red) <= 10 and abs(sd - funcoes.sd_red) <= 10 and
        sensor_d.color() == Color.RED and sensor_e.color() == Color.RED):
        motor_e.hold()
        motor_d.hold()
        ev3.light.on(Color.RED)
        wait(1000)
        ev3.light.off()
    
    # Detecção de área de resgate
    if (abs(se - funcoes.se_gray) <= 10 and abs(sd - funcoes.sd_gray) <= 10 and
        sensor_d.color() == Color.BLUE and sensor_e.color() == Color.BLUE and
        sensor_ultra.distance() < 100):
        motor_e.hold()
        motor_d.hold()
        funcoes.area_resgate(sensor_e, sensor_d, sensor_ultra, motor_e, motor_d, sensor_f, ev3)
    
    # Pequena pausa para evitar sobrecarga
    wait(10)