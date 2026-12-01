import time
import RPi.GPIO as GPIO


class ChainableLED:
    """Pilote pour LEDs RGB chaînables Grove (puce P9813)."""

    def __init__(self, clk_pin, data_pin, number_of_leds):
        self.clk_pin = clk_pin
        self.data_pin = data_pin
        self.number_of_leds = number_of_leds

        GPIO.setmode(GPIO.BCM)
        GPIO.setwarnings(False)
        GPIO.setup(self.clk_pin, GPIO.OUT, initial=GPIO.LOW)
        GPIO.setup(self.data_pin, GPIO.OUT, initial=GPIO.LOW)

        # État RGB (0..255) de chaque LED de la chaîne
        self.leds = [[0, 0, 0] for _ in range(self.number_of_leds)]
        self.clear()

    def _clk_pulse(self):
        GPIO.output(self.clk_pin, GPIO.LOW)
        time.sleep(0.00001)
        GPIO.output(self.clk_pin, GPIO.HIGH)
        time.sleep(0.00001)

    def _send_byte(self, value):
        for bit in range(7, -1, -1):
            GPIO.output(self.data_pin, GPIO.HIGH if ((value >> bit) & 1) else GPIO.LOW)
            self._clk_pulse()

    def _send_32bits(self, data):
        for bit in range(31, -1, -1):
            GPIO.output(self.data_pin, GPIO.HIGH if ((data >> bit) & 1) else GPIO.LOW)
            self._clk_pulse()

    @staticmethod
    def _checksum_byte(red, green, blue):
        # Calcul de l'octet de contrôle requis par le protocole P9813
        chk = 0xC0
        if (blue & 0x80) == 0:
            chk |= 0x20
        if (blue & 0x40) == 0:
            chk |= 0x10
        if (green & 0x80) == 0:
            chk |= 0x08
        if (green & 0x40) == 0:
            chk |= 0x04
        if (red & 0x80) == 0:
            chk |= 0x02
        if (red & 0x40) == 0:
            chk |= 0x01
        return chk

    def _update(self):
        # Trame de démarrage : 32 bits à 0
        self._send_32bits(0x00000000)

        # Trame pour chaque LED de la chaîne
        for red, green, blue in self.leds:
            red = max(0, min(255, int(red)))
            green = max(0, min(255, int(green)))
            blue = max(0, min(255, int(blue)))

            self._send_byte(self._checksum_byte(red, green, blue))
            self._send_byte(blue)
            self._send_byte(green)
            self._send_byte(red)

        # Trame de fin : 32 bits à 0
        self._send_32bits(0x00000000)

    def setColorRGB(self, red, green, blue, index=0):
        """Définit la couleur RGB (0..255) de la LED à l'indice `index`."""
        if 0 <= index < self.number_of_leds:
            self.leds[index] = [red, green, blue]
            self._update()

    def clear(self):
        """Éteint toutes les LEDs de la chaîne."""
        for i in range(self.number_of_leds):
            self.leds[i] = [0, 0, 0]
        self._update()

    def close(self):
        self.clear()
        GPIO.cleanup([self.clk_pin, self.data_pin])


if __name__ == "__main__":
    chaine = ChainableLED(6, 5, 4)
    try:
        chaine.setColorRGB(0, 0, 40, 0)
        chaine.setColorRGB(40, 0, 0, 1)
        chaine.setColorRGB(0, 40, 0, 2)
        chaine.setColorRGB(40, 40, 40, 3)
        time.sleep(2)
    finally:
        chaine.close()