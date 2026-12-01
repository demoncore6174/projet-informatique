import time
import random

from grove_button import GroveButton
from chainable_led import ChainableLED
from grove_rgb_lcd import setRGB, setText, setText_norefresh
from sh1107g import SH1107G


class Simon:
    def __init__(self):
        self.ecran = Ecran()
        self.score = 0
        self.pseudo_jeu = ""
        self.sequence = []
        self.level = 1
        self.longueur_sequence = 4
        self.boutton = [Boutton(16,0), Boutton(18,1), Boutton(24,2), Boutton(26,3)]
        self.leds = ChainableLED(6, 5, 4)
        self.partie = True
        self.pseudo()
    def jeu(self):
        if self.level == 1:
           self.ecran.couleur(0, 128, 255)
           self.ecran.ecriture_texte("La partie va\\demarrer...")
           time.sleep(2)
           self.ecran.couleur(0, 255, 0)
           self.ecran.ecriture_texte("La partie \\commence !")
           time.sleep(1)
        nbr_sequence = self.longueur_sequence
        self.sequence = [random.randint(0,3) for i in range(nbr_sequence)]
        for element in self.sequence:
            if element == 0:
                self.leds.setColorRGB(0,0,40,0)
                time.sleep(1)
                self.leds.setColorRGB(0,0,0,0)
            elif element == 1:
                self.leds.setColorRGB(40,0,0,1)
                time.sleep(1)
                self.leds.setColorRGB(0,0,0,1)
            elif element == 2:
                self.leds.setColorRGB(0,40,0,2)
                time.sleep(1)
                self.leds.setColorRGB(0,0,0,2)
            else:
                self.leds.setColorRGB(40,40,40,3)
                time.sleep(1)
                self.leds.setColorRGB(0,0,0,3)
            time.sleep(1)
        self.ecran.couleur(0, 255, 0)
        self.ecran.ecriture_texte("à toi de jouer")
    def pseudo(self):
        self.pseudo_jeu = input("Veuillez saisir votre pseudo: ") 
        self.ecran.couleur(0, 128, 255)
        self.ecran.ecriture_texte("Bienvenue", self.pseudo_jeu, False)
        time.sleep(1)
        self.jeu()       
    
    def signal(self,emplacement):
        if emplacement == 0:
            self.leds.setColorRGB(0,0,40,0)
        elif emplacement == 1:
            self.leds.setColorRGB(40,0,0,1)
        elif emplacement == 2:
            self.leds.setColorRGB(0,40,0,2)
        else:
            self.leds.setColorRGB(40,40,40,3)
        if self.sequence[0] == emplacement:
            self.ecran.couleur(0, 128, 0)
            self.ecran.ecriture_texte("bien joué")
            self.sequence.pop(0)
            if len(self.sequence) == 0:
                self.ecran.couleur(0, 128, 0)
                self.ecran.ecriture_texte("gagné")
                time.sleep(1)
                self.leds.setColorRGB(0,0,0,emplacement)
                self.gagne_level()
        else:
            self.ecran.couleur(256, 0, 0)
            self.ecran.ecriture_texte("Perdu !\\Score : ", self.score, True)
            time.sleep(2)
            self.ecran.ecriture_texte("Level atteint : ", self.level, True)
            time.sleep(2)
            self.partie = False
            self.ecran.couleur(0, 128, 256)
            self.ecran.ecriture_texte("boutton 1 pour \\relancer une partie")
            
    def gagne_level(self):
        self.score += 200 * self.level
        self.level += 1
        self.longueur_sequence = 4 + (self.level //3)
        time.sleep(1)
        self.jeu()
    
    def réinitialisation_jeu(self):
        self.score = 0
        self.level = 1
        self.sequence = 4
        self.partie = True
        self.jeu()
            
                        
              


class Boutton:
    def __init__(self, pin, position):
        self.pin = pin
        self.button = GroveButton(pin)
        self.position = position
        self.button.on_press = self.on_press
        self.button.on_release = self.on_release
    def on_press(self,t):
        if (t is None or t >= 0.03) and jeu.partie:
           jeu.signal(self.position)
        elif not(jeu.partie) and self.position == 0:
           jeu.réinitialisation_jeu()        
    def on_release(self,t):
        jeu.leds.setColorRGB(0,0,0,0)    
        jeu.leds.setColorRGB(0,0,0,1)
        jeu.leds.setColorRGB(0,0,0,2)
        jeu.leds.setColorRGB(0,0,0,3)            
                   

class Ecran:
    def __init__(self):
        self.ecriture = SH1107G()
        self.ecriture.clear()
    def couleur(self,r,g,b):
        setRGB(r,g,b)
    def ecriture_texte(self,contenu,variable = None,ligne_texte = False):
        self.ecriture.clear()
        liste_contenu = [""]
        for elem in contenu:
            if elem == "\\":
                liste_contenu.append("")
                continue
            liste_contenu[-1] += elem
        i = -1
        for texte in liste_contenu:
            i += 1
            self.ecriture.setCursor(i, 0)
            self.ecriture.write(texte)
        if variable is not None:
            if ligne_texte:
                self.ecriture.write(variable)
            else:
                self.ecriture.setCursor(i + 1, 0)
                self.ecriture.write(variable)



jeu = Simon()
while True:
    time.sleep(2)
