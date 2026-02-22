import tkinter as tk
from tkinter import ttk
from datetime import datetime
from gtts import gTTS
import random
import time
import os
from PIL import Image, ImageTk
import matplotlib.pyplot as plt
from matplotlib.backends.backend_tkagg import FigureCanvasTkAgg

# ------------------- CONFIG -------------------
START_MINUTE = 0
END_MINUTE = 8
TARGET_PER_MINUTE = 84
TARGET_PER_SECOND = 1.4

logo_path = "C:/Users/Abhiskek/.ipython/Asti.jpeg"

# ------------------- ROOT -------------------
root = tk.Tk()
root.title("Production Monitoring Dashboard")
root.geometry("1200x700")
root.configure(bg="#0f172a")

# ------------------- TOP FRAME -------------------
top_frame = tk.Frame(root, bg="#0f172a")
top_frame.pack(fill="x")

# Logo (Top Left)
if os.path.exists(logo_path):
    img = Image.open(logo_path)
    img = img.resize((80, 80))
    logo = ImageTk.PhotoImage(img)
    logo_label = tk.Label(top_frame, image=logo, bg="#0f172a")
    logo_label.image = logo
    logo_label.pack(side="left", padx=10)

# Time (Top Right)
time_label = tk.Label(top_frame, font=("Helvetica", 18, "bold"),
                      fg="white", bg="#0f172a")
time_label.pack(side="right", padx=20)

# ------------------- PRODUCTIVITY SECTION -------------------
prod_frame = tk.Frame(root, bg="#0f172a")
prod_frame.pack(pady=10)

prod_label = tk.Label(prod_frame, text="Productivity",
                      font=("Helvetica", 20),
                      fg="white", bg="#0f172a")
prod_label.pack()

prod_value = tk.Label(prod_frame, text="0%",
                      font=("Helvetica", 40, "bold"),
                      bg="#0f172a")
prod_value.pack()

# ------------------- GRAPH FRAME -------------------
graph_frame = tk.Frame(root, bg="#0f172a")
graph_frame.pack(fill="both", expand=True)

fig, (ax1, ax2) = plt.subplots(1, 2, figsize=(10, 4))
fig.patch.set_facecolor("#0f172a")

canvas = FigureCanvasTkAgg(fig, master=graph_frame)
canvas.get_tk_widget().pack(fill="both", expand=True)

# ------------------- BOTTOM DATA -------------------
bottom_frame = tk.Frame(root, bg="#1e293b")
bottom_frame.pack(fill="x")



ok_label = tk.Label(bottom_frame, text="OK: 0",
                    font=("Helvetica", 14),
                    fg="yellow", bg="#1e293b")
ok_label.pack(side="left", padx=20)


# ------------------- DATA STORAGE -------------------
minutes = list(range(END_MINUTE - START_MINUTE + 1))
minute_actual = [0 for _ in minutes]
minute_target = [TARGET_PER_MINUTE for _ in minutes]

ok_parts = 0

current_index=1
last_minute = datetime.now().minute
shift_start_time = datetime.now()

# ------------------- UPDATE FUNCTION -------------------
def update_dashboard():
    global ok_parts, minute_actual, current_index, last_minute

    now = datetime.now()
    time_label.config(text=now.strftime("%H:%M:%S"))

   
    produced = random.randint(0, 3)
    ok_parts += produced

    
    minute_actual[current_index] += produced

    # ---------------- REAL MINUTE CHANGE CHECK ----------------
    current_real_minute = now.minute

    if current_real_minute != last_minute:
        current_index += 1

        if current_index >= len(minutes)+1:
            current_index = 1
            # optional reset per cycle
            # minute_actual = [0 for _ in minutes]
            # ok_parts = 0

        last_minute = current_real_minute

    # ---------------- CUMULATIVE CALCULATION ----------------
    cumulative_actual = []
    cumulative_target = []

    running_actual = 0

    for i in range(len(minutes)):
        running_actual += minute_actual[i]
        cumulative_actual.append(running_actual)
        cumulative_target.append((i) * TARGET_PER_MINUTE)

    # ---------------- PRODUCTIVITY ----------------
    elapsed_time = (now - shift_start_time).total_seconds()

    expected_till_now = TARGET_PER_MINUTE * (elapsed_time / 60)

    if expected_till_now > 0:
        productivity = (running_actual / expected_till_now) * 100
    else:
        productivity = 0

    prod_value.config(text=f"{productivity:.1f}%")

    if productivity >= 90:
        prod_value.config(fg="green")
    elif productivity >= 80:
        prod_value.config(fg="#9BAB11")
    else:
        prod_value.config(fg="red")

    ok_label.config(text=f"OK: {ok_parts}")

    # ---------------- BAR CHART ----------------
    ax1.clear()
    ax1.bar(minutes, minute_actual)
    ax1.set_title("Per Minute Production")
    ax1.set_facecolor("#0f172a")
    ax1.tick_params(colors='white')
    ax1.title.set_color("white")

    # ---------------- SLOP GRAPH ----------------
    ax2.clear()
    ax2.plot(minutes, cumulative_target, linestyle="--", label="Target")
    ax2.plot(minutes, cumulative_actual, label="Actual")
    ax2.set_title("Target vs Actual")
    ax2.legend()
    ax2.set_facecolor("#0f172a")
    ax2.tick_params(colors='white')
    ax2.title.set_color("white")

    canvas.draw()

    root.after(1000, update_dashboard)

update_dashboard()
root.mainloop()