from machine import SPI, Pin
from hx711_pio import *
#from picozero import pico_led 
from utime import ticks_ms, ticks_diff, sleep, sleep_ms, localtime


pin_OUT = Pin(1, Pin.IN, pull=Pin.PULL_DOWN)
pin_SCK = Pin(15, Pin.OUT)
# spi_SCK = Pin(14)

# spi = SPI(0, mode=SPI.MASTER, baudrate=1000000, polarity=0,
             # phase=0, pins=(None, pin_SCK, pin_OUT))
# spi = SPI(1, baudrate=1000000, polarity=0,
#           phase=0, sck=spi_SCK, mosi=pin_SCK, miso=pin_OUT)

# hx = HX711(pin_SCK, pin_OUT, spi)
hx = HX711(pin_SCK, pin_OUT)

led = Pin(25, Pin.OUT) 

# As from TorqueFirstCalibration.xlsx tab Set4.
m = 3.4963E-05
c = -1.7318E+01

# Create a timestamp string: YYYYMMDD_HHMMSS
t = localtime()
timestamp = "{:04d}{:02d}{:02d}_{:02d}{:02d}{:02d}".format(
    t[0], t[1], t[2], t[3], t[4], t[5]
)

FILENAME = "readings_{}.txt".format(timestamp)
print("Saving to:", FILENAME)


hx.OFFSET = 0
hx.set_gain(128)
sleep_ms(50)

# --- 1. Flash the LED for 10 seconds ---
start_time_flash = time.ticks_ms()
while time.ticks_diff(time.ticks_ms(), start_time_flash) < 10000:
    led.toggle()   # Switch LED state
    sleep(0.5)
led.value(0)   # Turn LED off

# --- 2. Record readings and write to file for 30 seconds ---
# Tare the scale (set the current reading to zero)
print("Taring the scale...")
hx.tare(times=10) # Takes 10 readings to get an average tare value
print("Tare complete.")


print("Starting Readings.")
try:
    with open(FILENAME, "w") as file:
        start_time_record = time.ticks_ms()
        while time.ticks_diff(time.ticks_ms(), start_time_record) < 30000:
            led.value(1)   # Turn LED on
            # Read the value from the scale in grams
            grams = hx.read()*m + c

            # Get the current timestamp (in milliseconds)
            timestamp = time.ticks_ms()

            # Format the data as "timestamp,value\n" and write to the file
            file.write(f"{timestamp},{grams}\n")

            # I don't think I need this, as I want to sample as fast as possible
            # Pause for 100 milliseconds to achieve a 10Hz sampling rate
            #time.sleep_ms(100)
        #pico_led.off()

except KeyboardInterrupt:
    print("Recording stopped by user. Closing file.")
    # The 'with open' block handles file closing automatically.

# --- 3. Stop reading and flash the LED again ---
print("Task 3: Flashing LED to indicate completion...")
while True:
    led.toggle()
    sleep(0.5)

