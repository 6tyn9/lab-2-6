import RPi.GPIO as GPIO
import time
import spidev
from time import sleep

GPIO.setwarnings(False)
GPIO.setmode(GPIO.BCM)

# ---------------- LCD Driver (used in Lab 4) ----------------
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
        for char in text.ljust(16):  # pad to clear previous content
            self.send_byte(ord(char), True)

# ---------------- Lab 4: Quiz Game (No LEDs) ----------------
def lab4():
    BUTTON_A = 22
    BUTTON_B = 15

    GPIO.setup(BUTTON_A, GPIO.IN, pull_up_down=GPIO.PUD_UP)
    GPIO.setup(BUTTON_B, GPIO.IN, pull_up_down=GPIO.PUD_UP)

    lcd = LCD1602(rs=5, en=12, d4=25, d5=24, d6=23, d7=18)

    questions = [
        "GPIO pins count?",
        "2 + 2 = ?",
        "Raspberry Pi is?",
        "Integral of x?",
        "What is Orange?"
    ]
    choices = [
        "A)40 B)42",
        "A)3  B)4",
        "A)Fruit B)Comp",
        "A)x^2 B=x^2/2+C",
        "A)Fruit B)Color"
    ]
    answers = ['A', 'B', 'B', 'B', 'A']

    lcd.clear()
    lcd.write("Quiz Starting...", 1)
    time.sleep(2)

    score = 0
    for i in range(len(questions)):
        lcd.clear()
        lcd.write(questions[i], 1)
        lcd.write(choices[i], 2)

        timer = 9
        answer = None
        while timer > 0:
            if GPIO.input(BUTTON_A) == GPIO.LOW:
                answer = 'A'
                break
            elif GPIO.input(BUTTON_B) == GPIO.LOW:
                answer = 'B'
                break
            time.sleep(1)
            timer -= 1

        lcd.clear()
        if answer is None:
            lcd.write("Time's up!", 1)
        elif answer == answers[i]:
            lcd.write("Correct!", 1)
            score += 1
        else:
            lcd.write("Wrong!", 1)

        time.sleep(2)

    lcd.clear()
    lcd.write(f"Score: {score}", 1)
    time.sleep(4)

# ---------------- Lab 5: Potentiometer LED Levels ----------------
def lab5():
    LED_LEFT = 15
    LED_MIDDLE = 14
    LED_RIGHT = 16
    GPIO.setup(LED_LEFT, GPIO.OUT)
    GPIO.setup(LED_MIDDLE, GPIO.OUT)
    GPIO.setup(LED_RIGHT, GPIO.OUT)

    spi = spidev.SpiDev()
    spi.open(0, 0)
    spi.max_speed_hz = 1350000

    def read_adc(channel):
        adc = spi.xfer2([1, (8 + channel) << 4, 0])
        return ((adc[1] & 3) << 8) | adc[2]

    try:
        while True:
            adc_value = read_adc(0)
            voltage = (adc_value * 3.3) / 1023

            # Light LEDs depending on ADC value ranges
            if adc_value < 341:
                GPIO.output(LED_LEFT, True)
                GPIO.output(LED_MIDDLE, False)
                GPIO.output(LED_RIGHT, False)
            elif adc_value < 682:
                GPIO.output(LED_LEFT, True)
                GPIO.output(LED_MIDDLE, True)
                GPIO.output(LED_RIGHT, False)
            else:
                GPIO.output(LED_LEFT, True)
                GPIO.output(LED_MIDDLE, True)
                GPIO.output(LED_RIGHT, True)

            print(f"ADC: {adc_value} Voltage: {voltage:.2f} V")
            sleep(0.3)

    except KeyboardInterrupt:
        GPIO.cleanup()
        spi.close()

# ---------------- Lab 6: Joystick LED Control ----------------
def lab6():
    LED_LEFT = 15
    LED_MIDDLE = 14
    LED_RIGHT = 16
    GPIO.setup(LED_LEFT, GPIO.OUT)
    GPIO.setup(LED_MIDDLE, GPIO.OUT)
    GPIO.setup(LED_RIGHT, GPIO.OUT)

    spi = spidev.SpiDev()
    spi.open(0, 0)
    spi.max_speed_hz = 1350000

    def read_channel(channel):
        adc = spi.xfer2([1, (8 + channel) << 4, 0])
        return ((adc[1] & 3) << 8) | adc[2]

    try:
        while True:
            x = read_channel(1)
            y = read_channel(2)

            # Turn off all LEDs initially
            GPIO.output(LED_LEFT, False)
            GPIO.output(LED_MIDDLE, False)
            GPIO.output(LED_RIGHT, False)

            # Joystick directions & LED logic
            if 400 < x < 600 and 400 < y < 600:
                # Neutral
                pass
            elif y < 200:
                # UP → middle LED
                GPIO.output(LED_MIDDLE, True)
            elif y > 980:
                # DOWN → all LEDs
                GPIO.output(LED_LEFT, True)
                GPIO.output(LED_MIDDLE, True)
                GPIO.output(LED_RIGHT, True)
            elif x < 200:
                # LEFT → left LED
                GPIO.output(LED_LEFT, True)
            elif x > 980:
                # RIGHT → right LED
                GPIO.output(LED_RIGHT, True)

            print(f"Joystick X={x} Y={y}")
            time.sleep(0.1)

    except KeyboardInterrupt:
        GPIO.cleanup()
        spi.close()

# ---------------- Lab Selector ----------------
if __name__ == "__main__":
    try:
        while True:
            print("\nSelect Lab to run:")
            print("4 - Quiz Game")
            print("5 - ADC + LEDs")
            print("6 - Joystick + LEDs")
            print("q - Quit")
            choice = input("Enter choice: ").strip().lower()

            if choice == '4':
                lab4()
            elif choice == '5':
                lab5()
            elif choice == '6':
                lab6()
            elif choice == 'q':
                print("Exiting...")
                GPIO.cleanup()
                break
            else:
                print("Invalid choice. Try again.")
    except KeyboardInterrupt:
        GPIO.cleanup()
        print("\nProgram terminated by user.")

