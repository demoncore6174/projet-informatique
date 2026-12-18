import time
import random

from grove_button import GroveButton
from chainable_led import ChainableLED
from grove_rgb_lcd import setRGB
from sh1107g import SH1107G
import RPi.GPIO as GPIO
from simondb import UtilisateurDb



class Simon:
    def __init__(self):
        self.ecran = Ecran()                       
        self.son = Buzzer() 
        self.db = UtilisateurDb()                     #initialisation de la base de données pour stocker les scores des joueurs
        self.pseudo_jeu = ""                        
        self.score = [0,1]                          #initialisation du score et du level   [score, level]
        self.sequence = [[],4,None]                      #initialisation de la séquence         [séquence, longueur de la séquence,temps mis à faire la séquence]
        self.boutton = [Boutton(16, 0, self), Boutton(18, 1, self), Boutton(24, 2, self), Boutton(26, 3, self)]
        self.lumieres = Led(4, self.son)
        self.partie = True                          #initialisation de la variable partie pour savoir si le jeu est en cours ou non
        self.pseudo()                               #début du jeu avec la demande du pseudo du joueur

    def pseudo(self):
        self.ecran.couleur(0, 128, 255)                                 #couleur bleu pour indiquer que le jeu est en attente du pseudo du joueur ( "interface")
        self.pseudo_jeu = input("Veuillez saisir votre pseudo: ")                                
        self.ecran.ecriture_texte("Bienvenue", self.pseudo_jeu, False)
        time.sleep(1)
        self.jeu()       

    def jeu(self):                              #fonction qui gère le tirage de la séquence et l'affichage des informations sur l'écran
        if self.score[1] == 1:                  # Dans le cas où le joueur commence une nouvelle partie, on lui indique que la partie va commencer
           self.ecran.couleur(0, 128, 255)
           self.ecran.ecriture_texte("La partie va\\demarrer...")
           time.sleep(2)
           self.ecran.couleur(255, 128, 0)          # écran orange pour indiquer que le jeu est en cours
           self.ecran.ecriture_texte("La partie \\commence !")
           time.sleep(1)
        self.sequence[0] = [random.randint(0,3) for i in range(self.sequence[1])]
        for element in self.sequence[0]:
            if element == 0:
                self.lumieres.allumer((0, 0, 40), 0, 1)
            elif element == 1:
                self.lumieres.allumer((40, 0, 0), 1, 1)
            elif element == 2:
                self.lumieres.allumer((0, 40, 0), 2, 1)
            else:
                self.lumieres.allumer((40, 40, 40), 3, 1)
            time.sleep(1)
        self.ecran.couleur(255, 255, 0)         # écran jaune pour indiquer que c'est au tour du joueur de jouer
        self.ecran.ecriture_texte("a toi de jouer")
        self.sequence[2] = time.perf_counter()          #on enregistre le temps de début du tour du joueur pour calculer le temps mis à reproduire la séquence
    
    def signal(self,emplacement):
        if emplacement == 0:
            self.lumieres.allumer((0, 0, 40), 0)
        elif emplacement == 1:
            self.lumieres.allumer((40, 0, 0), 1)
        elif emplacement == 2:
            self.lumieres.allumer((0, 40, 0), 2)
        else:
            self.lumieres.allumer((40, 40, 40), 3)
        if self.sequence[0][0] == emplacement:              #dans le cas le bon bouton a été pressé
            self.ecran.couleur(0, 255, 0)                   # écran vert pour indiquer que le joueur a bien appuyé sur le bon bouton
            self.ecran.ecriture_texte("bien joue")
            self.sequence[0].pop(0)
            if len(self.sequence[0]) == 0:                  #dans le cas où le joueur a réussi à reproduire toute la séquence
                self.sequence[2] = round(time.perf_counter() - self.sequence[2], 3 )     #on calcule le temps mis à reproduire la séquence
                self.ecran.couleur(0, 255, 0)
                self.son.victoire()
                self.ecran.ecriture_texte("gagne")
                time.sleep(1)
                self.lumieres.eteindre(emplacement)
                self.gagne_level()                          #passage au level suivant
        else:          #dans le cas où le joueur a appuyé sur le mauvais bouton
            self.ecran.couleur(255, 0, 0)                   # écran rouge pour indiquer que le joueur a 
            self.son.defaite()
            self.ecran.ecriture_texte("Perdu !\\Score : ", self.score[0], True)
            time.sleep(4)
            self.ecran.ecriture_texte("Level \\atteint : ", self.score[1], True)
            time.sleep(2)
            self.partie = False                             #le jeu est terminé, le joueur peut relancer une partie en appuyant sur le bouton 1
            self.ecran.couleur(0, 128, 255)
            self.ecran.ecriture_texte("boutton 1 pour \\relancer \\une partie")
            self.sauvegarde_base_de_donnees()                          #sauvegarde du score du joueur dans la base de données
            
    def gagne_level(self):      #fonction qui gère le passage au level suivant
        self.score[0] += int(200 * self.score[1] + min(400,max(0, 250 * ((self.sequence[1] * 1.2) / max(self.sequence[2], 0.1)))))     #calcul du score en fonction de la longueur de la séquence et du temps mis à reproduire la séquence
        self.score[1] += 1
        self.sequence[1] = 4 + (self.score[1] //3)      #augmentation de la longueur de la séquence tous les 3 levels
        time.sleep(1)
        self.jeu()                                      #lancement du level suivant

    def sauvegarde_base_de_donnees(self):           #fonction qui gère la sauvegarde du score du joueur dans la base de données
        donnees_existantes = self.db.recuperer_par_pseudo(self.pseudo_jeu)
        if donnees_existantes is not None:    #Si le pseudo est déjà présent dans la base de données, on compare les scores
            if self.score[0] > donnees_existantes[1]: 
                self.db.changer_valeurs(donnees_existantes[0], self.pseudo_jeu, self.score[0], self.score[1])
        else:                                 #sinon on insère les nouvelles valeurs dans la base de données
            self.db.insert_valeurs(self.pseudo_jeu, self.score[0], self.score[1])

    def réinitialisation_jeu(self):   #fonction qui réinitialise le jeu pour permettre au joueur de relancer une partie
        self.score = [0,1]
        self.sequence = [[],4,None]
        self.partie = True
        self.jeu()
            
                        
              


class Boutton:
    def __init__(self, pin, position, jeu):
        self.pin = pin
        self.jeu = jeu
        self.button = GroveButton(pin)
        self.position = position
        self.button.on_press = self.on_press
        self.button.on_release = self.on_release
    def on_press(self,t):               # fonction qui gère l'appui sur le bouton
        if (t is None or t >= 0.03) and self.jeu.partie:             #dans le cas où le jeu est en cours
           self.jeu.signal(self.position)
        elif not(self.jeu.partie) and self.position == 0:            #dans le cas où le jeu est terminé et que le joueur appuie sur le bouton 1 pour relancer une partie
           self.jeu.réinitialisation_jeu()        
    def on_release(self,t):             #fonction qui gère le relachement du bouton
        self.jeu.lumieres.eteindre(self.position)  #après que le joueur a relâché le bouton, on éteint la lumière correspondante
        if self.jeu.partie:              #dans le cas où le jeu est en cours, on remet la couleur de l'écran en jaune
            self.jeu.ecran.couleur(255,255,0)        
                   

class Ecran:
    def __init__(self):
        self.ecriture = SH1107G()
        self.ecriture.clear()
    def couleur(self,r,g,b):    #fonction qui gère la couleur de l'écran
        setRGB(r,g,b)
    def ecriture_texte(self,contenu,variable = None,ligne_texte = False): #fonction qui gère l'écriture sur l'écran Oled
        self.ecriture.clear()
        liste_contenu = [""]
        for elem in contenu:        #on parcourt le texte à afficher et on le sépare en plusieurs lignes si on rencontre un caractère "\"
            if elem == "\\":
                liste_contenu.append("")
                continue
            liste_contenu[-1] += elem
        i = -1
        for texte in liste_contenu:     #on affiche le texte sur l'écran Oled
            i += 1
            self.ecriture.setCursor(i, 0)
            self.ecriture.write(texte)
        if variable is not None:        #dans le cas où on veut afficher une variable sur l'écran Oled, on l'affiche sur la même ligne que le texte précédent si ligne_texte est True, 
            if ligne_texte:             #sinon on l'affiche sur la ligne suivante
                self.ecriture.write(str(variable))
            else:
                self.ecriture.setCursor(i + 1, 0)
                self.ecriture.write(str(variable))

class Led:
    def __init__(self, nbr, son):
        self.leds = ChainableLED(5, 6, nbr)
        self.son = son
    def allumer(self, rgb, position, temps = None):             #fonction qui gère l'allumage des leds, on peut spécifier la couleur, la position et le temps d'allumage si besoin
        self.leds.setColorRGB(rgb[0], rgb[1], rgb[2], position)
        if temps is not None:
            self.son.son([523,587,659,784][position],temps/2)
            time.sleep(temps/2)
            self.leds.setColorRGB(0, 0, 0, position)
        else:
            self.son.son([523,587,659,784][position])
    def eteindre(self, position):
        self.leds.setColorRGB(0, 0, 0, position)
        self.son.eteindre()
        




class Buzzer:
    def __init__(self):
        GPIO.setmode(GPIO.BCM)
        GPIO.setup(22, GPIO.OUT)
        self.buzz = GPIO.PWM(22, 80)
    def son(self,frequence,durée = None ):
        self.buzz.ChangeFrequency(frequence)
        self.buzz.start(10) 
        if durée is not None:
            time.sleep(durée)
            self.buzz.stop()
    def eteindre(self):
        self.buzz.stop()
    def victoire(self):
        note = [(523,0.12),(659,0.12),(784,0.12),(1047,0.25),(784,0.12),(1047,0.5)]
        for freq, duree in note:
            self.son(freq,duree)
            time.sleep(0.04)
    def defaite(self):
        note = [ (440,0.20), (392,0.20),(349,0.20),(262,0.50)]
        for freq, duree in note:
            self.son(freq,duree)
            time.sleep(0.04)
        

jeu = Simon()
while True:
    time.sleep(2)
