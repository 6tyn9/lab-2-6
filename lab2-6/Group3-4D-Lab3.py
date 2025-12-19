import RPi.GPIO as GPIO
import time

GPIO.setwarnings(False)
GPIO.setmode(GPIO.BCM)

# ==============================
# Traffic Light Pins
# ==============================
ew_red = 3
ew_yellow = 2
ew_green = 4
ns_red = 13
ns_yellow = 19
ns_green = 26

traffic_pins = [ew_red, ew_yellow, ew_green, ns_red, ns_yellow, ns_green]

for pin in traffic_pins:
    GPIO.setup(pin, GPIO.OUT)
    GPIO.output(pin, GPIO.LOW)

# ==============================
# Shift Register Pins (74HC595)
# SER = GPIO 0, RCLK = GPIO 1, SRCLK = GPIO 21
# ==============================
DS = 0     # SER / Data
STCP = 1   # RCLK / Latch
SHCP = 21  # SRCLK / Clock

for pin in [DS, STCP, SHCP]:
    GPIO.setup(pin, GPIO.OUT)
    GPIO.output(pin, GPIO.LOW)

# ==============================
# 7-Segment Patterns (Common Cathode)
# Q0-Q6 = a-g; Q7 = unused
# ==============================
num_patterns = [
    0b00111111,  # 0
    0b00000110,  # 1
    0b00111011,  # 2
    0b00101111,  # 3
    0b01100110,  # 4
    0b01101101,  # 5
    0b01111101,  # 6
    0b00000111   # 7
]

# ==============================
# Shift Register Display Functions
# ==============================
def shift_out(data):
    GPIO.output(STCP, GPIO.LOW)
    for i in range(7, -1, -1):  # MSB to LSB
        GPIO.output(SHCP, GPIO.LOW)
        GPIO.output(DS, (data >> i) & 0x01)
        GPIO.output(SHCP, GPIO.HIGH)
    GPIO.output(STCP, GPIO.HIGH)

def show_number(n):
    if 1 <= n <= 7:
        shift_out(num_patterns[n])
    else:
        shift_out(0b00000000)

# ==============================
# Traffic Light Functions
# ==============================
def reset_lights():
    for pin in traffic_pins:
        GPIO.output(pin, GPIO.LOW)
    shift_out(0b00000000)

def set_lights(ew_state, ns_state, duration):
    # Set traffic lights for both directions
    GPIO.output(ew_red, ew_state[0])
    GPIO.output(ew_yellow, ew_state[1])
    GPIO.output(ew_green, ew_state[2])

    GPIO.output(ns_red, ns_state[0])
    GPIO.output(ns_yellow, ns_state[1])
    GPIO.output(ns_green, ns_state[2])

    # Countdown from `duration` to 1
    for t in range(duration, 0, -1):
        show_number(t)
        time.sleep(1)

    shift_out(0b00000000)  # Clear display after countdown

# ==============================
# Main Loop
# ==============================
try:
    print("Running Traffic Light System with 7-Segment Display")
    while True:
        set_lights([0, 0, 1], [1, 0, 0], 7)  # EW Green, NS Red (7–1)
        set_lights([0, 1, 0], [1, 0, 0], 2)  # EW Yellow, NS Red (2–1)
        set_lights([1, 0, 0], [1, 0, 0], 2)  # All Red (2–1)
        set_lights([1, 0, 0], [0, 0, 1], 7)  # NS Green, EW Red (7–1)
        set_lights([1, 0, 0], [0, 1, 0], 2)  # NS Yellow, EW Red (2–1)
        set_lights([1, 0, 0], [1, 0, 0], 2)  # All Red (2–1)

except KeyboardInterrupt:
    print("\nProgram stopped by user.")
    reset_lights()
    GPIO.cleanup()
