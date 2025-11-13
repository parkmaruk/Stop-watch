# -*- coding: utf-8 -*-
import tkinter as tk
import time
import threading
from gpiozero import Button, Buzzer

# ------------------------
# GPIO setup (RESET, STOP, CHECK + extra STOP)
reset_button   = Button(17, pull_up=False, bounce_time=0.1)   # RESET
stop_button1   = Button(27, pull_up=False, bounce_time=0.1)   # START/STOP #1
stop_button2   = Button(23, pull_up=False, bounce_time=0.1)   # STOP only + buzzer
check_button   = Button(22, pull_up=False, bounce_time=0.1)   # CHECK

# Buzzer on GPIO18
buzzer = Buzzer(18)
# ------------------------

running = False
start_time = 0
elapsed_time = 0
checkpoint_time = "00:00:00"

def format_time(t):
    mins = int(t / 60)
    secs = int(t % 60)
    millis = int((t * 100) % 100)
    return f"{mins:02}:{secs:02}:{millis:02}"

def update_display():
    global elapsed_time
    if running:
        now = time.time() - start_time
    else:
        now = elapsed_time
    timer_label.config(text=format_time(now))
    root.after(70, update_display)

def start_stop():
    global running, start_time, elapsed_time
    if not running:
        start_time = time.time() - elapsed_time
        running = True
        print("Start timing...")
    else:
        elapsed_time = time.time() - start_time
        running = False
        print(f"Stopped: {elapsed_time:.2f} sec")

def start_stop2():
    global running, start_time, elapsed_time
    if running:
        elapsed_time = time.time() - start_time
        running = False
        print(f"[GPIO23] Stopped: {elapsed_time:.2f} sec + Buzz 2s")
        def buzz():
            buzzer.on()
            time.sleep(2)
            buzzer.off()
        threading.Thread(target=buzz, daemon=True).start()
    else:
        print("[GPIO23] Ignored (not running)")

def reset():
    global running, start_time, elapsed_time, checkpoint_time
    running = False
    start_time = 0
    elapsed_time = 0
    checkpoint_time = "00:00:00"
    timer_label.config(text="00:00:00")
    checkpoint_label.config(text=checkpoint_time)
    print("Timer reset")

def checkpoint():
    global checkpoint_time
    if running:
        now = time.time() - start_time
    else:
        now = elapsed_time
    checkpoint_time = format_time(now)
    checkpoint_label.config(text=checkpoint_time)
    print(f"Checkpoint: {checkpoint_time}")

# ------------------------
# GUI setup
root = tk.Tk()
root.title("Stopwatch + GPIO23 buzzer")

root.attributes("-fullscreen", True)
root.bind("<Escape>", lambda e: root.attributes("-fullscreen", False))
root.configure(bg="black")

# Main timer (white, seven-segment font)
timer_label = tk.Label(root, text="00:00:00",
                       font=("DSEG7 Classic", 250),
                       fg="white", bg="black")
timer_label.pack(pady=180)

# Checkpoint frame
cp_frame = tk.Frame(root, bg="black")
cp_frame.pack(pady=80)

tk.Label(cp_frame, text="CHECKPOINT",
         font=("Arial", 60, "bold"), fg="yellow", bg="black").pack()

checkpoint_label = tk.Label(cp_frame, text=checkpoint_time,
                            font=("DSEG7 Classic", 130),
                            fg="white", bg="black")
checkpoint_label.pack()
# ------------------------

reset_button.when_pressed   = reset
stop_button1.when_pressed   = start_stop
stop_button2.when_pressed   = start_stop2
check_button.when_pressed   = checkpoint

update_display()
root.mainloop()