#!/usr/bin/env pybricks-micropython
from pybricks.hubs import EV3Brick
from pybricks.ev3devices import ColorSensor, UltrasonicSensor
from pybricks.parameters import Port, Color, Button
from pybricks.tools import wait
import funcoes

ev3 = EV3Brick()
sensor_e = ColorSensor(Port.S2)
sensor_d = ColorSensor(Port.S3)
sensor_f = UltrasonicSensor(Port.S1)
sensor_ultra = UltrasonicSensor(Port.S4)

# Função de calibração genérica
def calibrate_color(message, button_handler=None):
    ev3.screen.clear()
    ev3.screen.draw_text(2, 2, message)
    
    while True:
        # Exibe valores atuais
        se_val = sensor_e.reflection()
        sd_val = sensor_d.reflection()
        ev3.screen.draw_text(2, 25, "E: {0} D: {1}".format(se_val, sd_val))
        
        if Button.RIGHT in ev3.buttons.pressed():
            wait(200)
            return se_val, sd_val
        
        if button_handler:
            button_handler()
        
        wait(100)

# Calibração automática dos valores
funcoes.se_min, funcoes.sd_min = calibrate_color("Posicione no PRETO")
funcoes.se_max, funcoes.sd_max = calibrate_color("Posicione no BRANCO")

# Calibração de cores
funcoes.se_green, funcoes.sd_green = calibrate_color("Posicione no VERDE")
funcoes.se_red, funcoes.sd_red = calibrate_color("Posicione no VERMELHO")
funcoes.se_gray, funcoes.sd_gray = calibrate_color("Posicione no CINZA")

ev3.screen.draw_text(2, 50, "Calibracao concluida!")
wait(1000)