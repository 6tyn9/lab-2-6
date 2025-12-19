import RPi.GPIO as GPIO
import time

# ----------------------------
# GPIO Setup
# ----------------------------
GPIO.setmode(GPIO.BCM)
GPIO.setwarnings(False)

# Button pins
PIN_BUTTON_A = 22
PIN_BUTTON_B = 17  # Replaced GPIO 15 to avoid conflict

# LCD pins (match joystick project)
LCD_RS = 5
LCD_E  = 12
LCD_D4 = 25
LCD_D5 = 24
LCD_D6 = 23
LCD_D7 = 18

# LED pins
PIN_LED_GREEN = 15   # Correct Answer
PIN_LED_YELLOW = 14  # Time's Up
PIN_LED_RED = 16     # Wrong Answer

# Setup buttons
GPIO.setup(PIN_BUTTON_A, GPIO.IN, pull_up_down=GPIO.PUD_UP)
GPIO.setup(PIN_BUTTON_B, GPIO.IN, pull_up_down=GPIO.PUD_UP)

# Setup LCD pins
for pin in (LCD_RS, LCD_E, LCD_D4, LCD_D5, LCD_D6, LCD_D7):
    GPIO.setup(pin, GPIO.OUT, initial=GPIO.LOW)

# Setup LED pins
GPIO.setup(PIN_LED_GREEN, GPIO.OUT, initial=GPIO.LOW)
GPIO.setup(PIN_LED_YELLOW, GPIO.OUT, initial=GPIO.LOW)
GPIO.setup(PIN_LED_RED, GPIO.OUT, initial=GPIO.LOW)

# ----------------------------
# Quiz Data
# ----------------------------
questions = [
    "GPIO pins count?",
    "2 + 2 = ?",
    "Raspberry Pi is?",
    "What is integral of x?",
    "What is Orange?"
]

choices = [
    "A)40 B)42",
    "A)3  B)4",
    "A)Fruit B)Comp",
    "A)x^2 B)x^2/2+C",
    "A)Fruit B)Color"
]

correct_answers = ['A', 'B', 'B', 'B', 'A']
NUM_QUESTIONS = len(questions)
TIMER_START = 9
current_question = 0
score = 0

# ----------------------------
# LCD Helpers (4-bit mode)
# ----------------------------
LCD_CHR = True
LCD_CMD = False

LCD_CLEAR_DISPLAY = 0x01
LCD_RETURN_HOME   = 0x02
LCD_ENTRY_MODE    = 0x06
LCD_DISPLAY_ON    = 0x0C
LCD_FUNCTION_SET  = 0x28
LCD_LINE_ADDR = [0x80, 0xC0]

def lcd_toggle_enable():
    time.sleep(0.0005)
    GPIO.output(LCD_E, True)
    time.sleep(0.0005)
    GPIO.output(LCD_E, False)
    time.sleep(0.0005)

def lcd_nibble(bits, mode):
    GPIO.output(LCD_RS, mode)
    GPIO.output(LCD_D4, bool(bits & 0x10))
    GPIO.output(LCD_D5, bool(bits & 0x20))
    GPIO.output(LCD_D6, bool(bits & 0x40))
    GPIO.output(LCD_D7, bool(bits & 0x80))
    lcd_toggle_enable()

def lcd_byte(bits, mode):
    lcd_nibble(bits & 0xF0, mode)
    lcd_nibble((bits << 4) & 0xF0, mode)

def lcd_init():
    time.sleep(0.02)
    for _ in range(3):
        lcd_nibble(0x30, LCD_CMD)
        time.sleep(0.005)
    lcd_nibble(0x20, LCD_CMD)
    time.sleep(0.005)
    lcd_byte(LCD_FUNCTION_SET, LCD_CMD)
    lcd_byte(LCD_DISPLAY_ON,  LCD_CMD)
    lcd_byte(LCD_CLEAR_DISPLAY, LCD_CMD)
    time.sleep(0.002)
    lcd_byte(LCD_ENTRY_MODE, LCD_CMD)

def lcd_clear():
    lcd_byte(LCD_CLEAR_DISPLAY, LCD_CMD)
    time.sleep(0.002)

def lcd_set_cursor(col, row):
    col = max(0, min(15, col))
    row = 0 if row == 0 else 1
    lcd_byte(LCD_LINE_ADDR[row] + col, LCD_CMD)

def lcd_putstr(s):
    for ch in s[:16]:
        lcd_byte(ord(ch), LCD_CHR)

# ----------------------------
# App Helpers
# ----------------------------
def read_buttons():
    if GPIO.input(PIN_BUTTON_A) == GPIO.LOW:
        time.sleep(0.05)
        if GPIO.input(PIN_BUTTON_A) == GPIO.LOW:
            while GPIO.input(PIN_BUTTON_A) == GPIO.LOW:
                time.sleep(0.01)
            return 'A'
    if GPIO.input(PIN_BUTTON_B) == GPIO.LOW:
        time.sleep(0.05)
        if GPIO.input(PIN_BUTTON_B) == GPIO.LOW:
            while GPIO.input(PIN_BUTTON_B) == GPIO.LOW:
                time.sleep(0.01)
            return 'B'
    return None

# ----------------------------
# Main Quiz Function
# ----------------------------
def run_quiz():
    global current_question, score
    current_question = 0
    score = 0
    lcd_init()
    lcd_clear()
    lcd_putstr("Quiz Ready!")
    time.sleep(2)

    while current_question < NUM_QUESTIONS:
        # Turn off all LEDs at the start of each question
        GPIO.output(PIN_LED_GREEN, GPIO.LOW)
        GPIO.output(PIN_LED_YELLOW, GPIO.LOW)
        GPIO.output(PIN_LED_RED, GPIO.LOW)

        lcd_clear()
        lcd_set_cursor(0, 0)
        lcd_putstr(questions[current_question])
        lcd_set_cursor(0, 1)
        lcd_putstr(choices[current_question])

        answer = None
        timer = TIMER_START

        while timer >= 0:
            ans = read_buttons()
            if ans is not None:
                answer = ans
                break
            time.sleep(1)
            timer -= 1

        lcd_clear()
        if answer is None:
            lcd_putstr("Time's up!")
            GPIO.output(PIN_LED_YELLOW, GPIO.HIGH)
        elif answer == correct_answers[current_question]:
            lcd_putstr("Correct!")
            GPIO.output(PIN_LED_GREEN, GPIO.HIGH)
            score = min(score + 1, 9)
        else:
            lcd_putstr("Wrong!")
            GPIO.output(PIN_LED_RED, GPIO.HIGH)

        time.sleep(2)
        current_question += 1

        # Turn off LEDs before next question
        GPIO.output(PIN_LED_GREEN, GPIO.LOW)
        GPIO.output(PIN_LED_YELLOW, GPIO.LOW)
        GPIO.output(PIN_LED_RED, GPIO.LOW)

    # Quiz Complete
    lcd_clear()
    lcd_putstr("Quiz Finished!")
    time.sleep(2)

    lcd_clear()
    lcd_putstr("Your score:")
    lcd_set_cursor(0, 1)
    lcd_putstr(str(score))
    time.sleep(5)

# ----------------------------
# Program Entry Point
# ----------------------------
if __name__ == "__main__":
    try:
        while True:
            run_quiz()
    except KeyboardInterrupt:
        pass
    finally:
        try:
            lcd_clear()
        except:
            pass
        GPIO.cleanup()