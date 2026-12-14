import time
import smbus2 as smbus

# Sur Raspberry Pi (modèles 2, 3, 4, 5, Zero), le bus I2C est le 1
bus = smbus.SMBus(1)

# L'écran possède deux adresses I2C distinctes : une pour les LED RGB, une pour le texte
DISPLAY_RGB_ADDR = 0x62
DISPLAY_TEXT_ADDR = 0x3e

# Changer la couleur du rétroéclairage (R, G, B de 0 à 255)
def setRGB(r, g, b):
    bus.write_byte_data(DISPLAY_RGB_ADDR, 0, 0)
    bus.write_byte_data(DISPLAY_RGB_ADDR, 1, 0)
    bus.write_byte_data(DISPLAY_RGB_ADDR, 0x08, 0xaa)
    bus.write_byte_data(DISPLAY_RGB_ADDR, 4, r)
    bus.write_byte_data(DISPLAY_RGB_ADDR, 3, g)
    bus.write_byte_data(DISPLAY_RGB_ADDR, 2, b)

# Envoyer une commande interne à l'écran LCD
def textCommand(cmd):
    bus.write_byte_data(DISPLAY_TEXT_ADDR, 0x80, cmd)

# Afficher du texte (efface l'écran avant d'écrire, \n pour passer à la 2e ligne)
def setText(text):
    textCommand(0x01)  # Effacer l'écran
    time.sleep(0.05)
    textCommand(0x08 | 0x04)  # Écran allumé, sans curseur
    textCommand(0x28)  # Mode 2 lignes
    time.sleep(0.05)
    count = 0
    row = 0
    for c in text:
        if c == '\n' or count == 16:
            count = 0
            row += 1
            if row == 2:
                break
            textCommand(0xc0)
            if c == '\n':
                continue
        count += 1
        bus.write_byte_data(DISPLAY_TEXT_ADDR, 0x40, ord(c))

# Mettre à jour le texte sans faire clignoter/effacer tout l'écran (idéal pour un compteur)
def setText_norefresh(text):
    textCommand(0x02)  # Retour au début
    time.sleep(0.05)
    textCommand(0x08 | 0x04)
    textCommand(0x28)
    time.sleep(0.05)
    count = 0
    row = 0
    while len(text) < 32:
        text += ' '
    for c in text:
        if c == '\n' or count == 16:
            count = 0
            row += 1
            if row == 2:
                break
            textCommand(0xc0)
            if c == '\n':
                continue
        count += 1
        bus.write_byte_data(DISPLAY_TEXT_ADDR, 0x40, ord(c))