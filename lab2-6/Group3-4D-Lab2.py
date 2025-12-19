import RPi.GPIO as GPIO
from time import sleep

# ----------------------------
# Setup
# ----------------------------
GPIO.setmode(GPIO.BCM)
GPIO.setwarnings(False)

# Define LED pins
led_pins = [3, 2, 4, 27, 6, 13, 19, 26]

# Set all LED pins as outputs and turn them off
for pin in led_pins:
    GPIO.setup(pin, GPIO.OUT)
    GPIO.output(pin, GPIO.LOW)

delay = 0.5

# ----------------------------
# Helper Functions
# ----------------------------
def digitalWrite(pin, state):
    GPIO.output(pin, GPIO.HIGH if state else GPIO.LOW)

def turn_off_all_leds():
    for pin in led_pins:
        GPIO.output(pin, GPIO.LOW)

# ----------------------------
# LED Patterns
# ----------------------------
def pattern1():
    for i in range(len(led_pins)):
        digitalWrite(led_pins[i], 1)
        sleep(delay)
        digitalWrite(led_pins[i], 0)

    for i in reversed(range(len(led_pins))):
        digitalWrite(led_pins[i], 1)
        sleep(delay)
        digitalWrite(led_pins[i], 0)

def pattern2():
    for i in [0, 2, 4, 6]:
        digitalWrite(led_pins[i], 1)
    sleep(delay)
    for i in [0, 2, 4, 6]:
        digitalWrite(led_pins[i], 0)
    sleep(delay)

    for i in [1, 3, 5, 7]:
        digitalWrite(led_pins[i], 1)
    sleep(delay)
    for i in [1, 3, 5, 7]:
        digitalWrite(led_pins[i], 0)
    sleep(delay)

    for i in [1, 3, 5, 7]:
        digitalWrite(led_pins[i], 1)
    sleep(delay)
    for i in [1, 3, 5, 7]:
        digitalWrite(led_pins[i], 0)
    sleep(delay)

    for i in [0, 2, 4, 6]:
        digitalWrite(led_pins[i], 1)
    sleep(delay)
    for i in [0, 2, 4, 6]:
        digitalWrite(led_pins[i], 0)
    sleep(delay)
    

def pattern3():
    steps = [
        [0, 7],
        [1, 6],
        [2, 5],
        [0, 7],
        [3, 4]
    ]

    for pair in steps:
        for pin in pair:
            digitalWrite(led_pins[pin], 1)
        sleep(delay)
        for pin in pair:
            digitalWrite(led_pins[pin], 0)

# ----------------------------
# Main Loop
# ----------------------------
try:
    while True:
        print("Pattern 1")
        pattern1()
        sleep(1)

        print("Pattern 2")
        pattern2()
        sleep(1)

        print("Pattern 3")
        pattern3()
        sleep(1)

except KeyboardInterrupt:
    print("\nProgram interrupted by user.")

finally:
    print("Shutting down LEDs...")
    turn_off_all_leds()   # <--- Ensure LEDs are off
    GPIO.cleanup()        # <--- Clean up GPIO resources
    print("GPIO cleaned up. Program exited safely.")
