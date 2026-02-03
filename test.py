import signal
import time

def handle_interrupt(signum, frame):
    print("CTRL+C detected. Saving and exiting...")
    exit(0)

# register the handler
signal.signal(signal.SIGINT, handle_interrupt)

# main loop
while True:
    time.sleep(1)
