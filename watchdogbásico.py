import time
import os

last_heartbeat = time.time()

while True:
    if time.time() - last_heartbeat > 30:
        print("BOT DEAD → restarting")
        os.system("python v4_async_engine.py")

    time.sleep(5)