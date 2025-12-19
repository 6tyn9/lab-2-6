import RPi.GPIO as GPIO
import spidev
import time

GPIO.setwarnings(False)
GPIO.setmode(GPIO.BCM)

# ---------------- LCD Driver ----------------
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
        for char in text.ljust(16):
            self.send_byte(ord(char), True)

# ---------------- Joystick LED Lab ----------------
LED_LEFT = 15
LED_MIDDLE = 14
LED_RIGHT = 16

GPIO.setup(LED_LEFT, GPIO.OUT)
GPIO.setup(LED_MIDDLE, GPIO.OUT)
GPIO.setup(LED_RIGHT, GPIO.OUT)

# Initialize SPI
spi = spidev.SpiDev()
spi.open(0, 0)
spi.max_speed_hz = 1350000

# Initialize LCD
lcd = LCD1602(rs=5, en=12, d4=25, d5=24, d6=23, d7=18)

def read_channel(channel):
    adc = spi.xfer2([1, (8 + channel) << 4, 0])
    return ((adc[1] & 3) << 8) | adc[2]

# ---------------- Calibrate Joystick Center ----------------
print("\nCalibrating joystick center... Move joystick to center and release.")
time.sleep(3)
x_center = read_channel(1)
y_center = read_channel(2)
print(f"Center values → X={x_center}, Y={y_center}")

# Map the center to 512
CAL_X_OFFSET = 512 - x_center
CAL_Y_OFFSET = 512 - y_center
print(f"Offsets applied → X offset={CAL_X_OFFSET}, Y offset={CAL_Y_OFFSET}")

try:
    while True:
        raw_x = read_channel(1)
        raw_y = read_channel(2)

        # Apply calibration
        x = raw_x + CAL_X_OFFSET
        y = raw_y + CAL_Y_OFFSET

        # Keep values within 0–1023 range
        x = max(0, min(1023, x))
        y = max(0, min(1023, y))

        # Turn off all LEDs initially
        GPIO.output(LED_LEFT, False)
        GPIO.output(LED_MIDDLE, False)
        GPIO.output(LED_RIGHT, False)

        direction = "Neutral"

        # Determine joystick direction
        if 400 < x < 600 and 400 < y < 600:
            direction = "Neutral"
        elif y < 400:
            GPIO.output(LED_MIDDLE, True)
            direction = "UP"
        elif y > 600:
            GPIO.output(LED_LEFT, True)
            GPIO.output(LED_MIDDLE, True)
            GPIO.output(LED_RIGHT, True)
            direction = "DOWN"
        elif x < 400:
            GPIO.output(LED_LEFT, True)
            direction = "LEFT"
        elif x > 600:
            GPIO.output(LED_RIGHT, True)
            direction = "RIGHT"

        # Print and display only calibrated values
        print(f"X={x:4d} Y={y:4d} → {direction}")
        lcd.write(f"X:{x:4} Y:{y:4}", 1)
        lcd.write(f"Dir: {direction}", 2)

        time.sleep(0.1)

except KeyboardInterrupt:
    print("\nExiting program...")
    GPIO.cleanup()
    spi.close()