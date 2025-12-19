import RPi.GPIO as GPIO
import spidev
import time
from time import sleep

GPIO.setwarnings(False)
GPIO.setmode(GPIO.BCM)

# ---------------- LCD1602 Driver ----------------
class LCD1602:
    def __init__(self, rs, en, d4, d5, d6, d7):
        self.rs = rs
        self.en = en
        self.data_pins = [d4, d5, d6, d7]
        GPIO.setup(self.rs, GPIO.OUT)
        GPIO.setup(self.en, GPIO.OUT)
        for p in self.data_pins:
            GPIO.setup(p, GPIO.OUT)
        self.lcd_init()

    def pulse_enable(self):
        GPIO.output(self.en, False)
        time.sleep(0.0005)
        GPIO.output(self.en, True)
        time.sleep(0.0005)
        GPIO.output(self.en, False)
        time.sleep(0.0005)

    def send_nibble(self, data):
        for i in range(4):
            GPIO.output(self.data_pins[i], (data >> i) & 0x01)
        self.pulse_enable()

    def send_byte(self, data, char_mode=False):
        GPIO.output(self.rs, char_mode)
        self.send_nibble(data >> 4)
        self.send_nibble(data & 0x0F)
        time.sleep(0.0005)

    def lcd_init(self):
        self.send_byte(0x33)
        self.send_byte(0x32)
        self.send_byte(0x28)
        self.send_byte(0x0C)
        self.send_byte(0x06)
        self.clear()

    def clear(self):
        self.send_byte(0x01)
        time.sleep(0.002)

    def write(self, text, line=1):
        if line == 1:
            self.send_byte(0x80)
        else:
            self.send_byte(0xC0)
        for char in text:
            self.send_byte(ord(char), True)

# ---------------- GPIO Setup ----------------
LED_LEFT = 15     # COOL
LED_MIDDLE = 14   # WARM
LED_RIGHT = 16    # HOT

GPIO.setup(LED_LEFT, GPIO.OUT)
GPIO.setup(LED_MIDDLE, GPIO.OUT)
GPIO.setup(LED_RIGHT, GPIO.OUT)

# ---------------- LCD Setup ----------------
lcd = LCD1602(rs=5, en=12, d4=25, d5=24, d6=23, d7=18)
lcd.clear()

# ---------------- SPI Setup ----------------
spi = spidev.SpiDev()
spi.open(0, 0)
spi.max_speed_hz = 1350000

def read_adc(channel):
    adc = spi.xfer2([1, (8 + channel) << 4, 0])
    return ((adc[1] & 3) << 8) | adc[2]

# ---------------- Main Loop ----------------
try:
    while True:
        adc_value = read_adc(0)
        voltage = (adc_value * 3.3) / 1023
        temperature = voltage / 0.01  # LM35 (10mV per °C)

        # Limit temperature to 0–100°C
        if temperature < 0:
            temperature = 0
        elif temperature > 100:
            temperature = 100

        # LED control based on temperature range
        if temperature < 26:  # COOL
            GPIO.output(LED_LEFT, True)
            GPIO.output(LED_MIDDLE, False)
            GPIO.output(LED_RIGHT, False)
        elif temperature < 71:  # WARM
            GPIO.output(LED_LEFT, True)
            GPIO.output(LED_MIDDLE, True)
            GPIO.output(LED_RIGHT, False)
        else:  # HOT
            GPIO.output(LED_LEFT, True)
            GPIO.output(LED_MIDDLE, True)
            GPIO.output(LED_RIGHT, True)

        # Print and Display on LCD
        print(f"ADC: {adc_value} | Voltage: {voltage:.2f} V | Temp: {temperature:.2f} °C")
        lcd.clear()
        lcd.write(f"ADC:{adc_value:4d}  {voltage:.2f}V", 1)
        lcd.write(f"Temp:{temperature:.1f}C", 2)

        sleep(0.8)

except KeyboardInterrupt:
    print("Exiting Lab 5...")
    lcd.clear()
    lcd.write("Goodbye!", 1)
    GPIO.cleanup()
    spi.close()
