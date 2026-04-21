import tkinter as tk
from tkinter import ttk, messagebox
import subprocess
import sys
from datetime import datetime
from send_line import send_line_message
from weekly_report import weekly_summary
from user_data import load_data, save_data, is_new_week

user_data = load_data()

# ================= 啟動運動 =================
def start_exercise():
    weight = entry_weight.get()
    exercise = exercise_var.get()
    goal = entry_goal.get()

    # ⭐ 新的一週才更新目標
    if is_new_week(user_data):
        if not goal:
            messagebox.showwarning("錯誤", "請輸入本週目標 kcal")
            return

        user_data["weekly_goal"] = float(goal)
        user_data["week_start"] = datetime.now().isoformat()
        user_data["current_kcal"] = 0
        save_data(user_data)
        
    if not weight:
        messagebox.showwarning("錯誤", "請輸入體重")
        return

    try:
        float(weight)
    except ValueError:
        messagebox.showwarning("錯誤", "體重請輸入數字")
        return

    files = {
        "highknees": "highknees.py",
        "pushup": "pushup.py",
        "squat": "squat.py",
        "plank": "plank.py",
        "highkneerun": "highkneerun.py"
    }

    subprocess.Popen([sys.executable, files[exercise], weight])


# ================= UI =================
root = tk.Tk()
root.title("AI Fitness Coach")
root.geometry("420x640")
root.configure(bg="#1e1e2f")
root.resizable(False, False)

# ---------- Style ----------
style = ttk.Style()
style.theme_use("clam")

style.configure(
    "TRadiobutton",
    background="#2b2b3c",
    foreground="white",
    font=("Segoe UI", 11)
)

style.map(
    "TRadiobutton",
    background=[("active", "#2b2b3c"),
                ("selected", "#2b2b3c")],
    foreground=[("active", "white"),
                ("selected", "white")]
)

# ---------- Title ----------
title_frame = tk.Frame(root, bg="#1e1e2f")
title_frame.pack(pady=20)

tk.Label(title_frame,
         text="Fitness Coach",
         font=("Segoe UI", 20, "bold"),
         fg="white",
         bg="#1e1e2f").pack()

tk.Label(title_frame,
         text="姿勢分析與卡路里計算系統",
         font=("Segoe UI", 11),
         fg="#bbbbbb",
         bg="#1e1e2f").pack()

# ---------- Card Frame ----------
card = tk.Frame(root, bg="#2b2b3c", bd=0)
card.pack(padx=25, pady=10, fill="both", expand=True)

# ---------- Weight ----------
tk.Label(card,
         text="體重 (kg)",
         font=("Segoe UI", 12, "bold"),
         fg="white",
         bg="#2b2b3c").pack(pady=(20, 5))

entry_weight = tk.Entry(card,
                        font=("Segoe UI", 12),
                        justify="center",
                        width=12)
entry_weight.pack(pady=5)

# ---------- 每週目標 ----------
frame_goal = tk.Frame(root)
frame_goal.pack(pady=5)

tk.Label(frame_goal, text="每週目標 kcal：",
         font=("Arial", 12)).pack(side=tk.LEFT)

entry_goal = tk.Entry(frame_goal, width=10, font=("Arial", 12))
entry_goal.pack(side=tk.LEFT)

# ---------- Exercise ----------
tk.Label(card,
         text="選擇運動",
         font=("Segoe UI", 12, "bold"),
         fg="white",
         bg="#2b2b3c").pack(pady=15)

exercise_var = tk.StringVar(value="highknees")

exercises = [
    ("原地高抬腿", "highknees"),
    ("伏地挺身", "pushup"),
    ("深蹲", "squat"),
    ("平板支撐", "plank"),
    ("原地高抬腿跑", "highkneerun")
]

for text, value in exercises:
    ttk.Radiobutton(card,
                    text="  " + text,
                    variable=exercise_var,
                    value=value).pack(anchor="w", padx=80, pady=3)

def show_progress():
    data = load_data()
    goal = data.get("weekly_goal", 0)

    # 從 CSV 撈取本週的真實數據
    total_kcal, counts = weekly_summary()
    percent = (total_kcal / goal * 100) if goal else 0

    # 組合訊息字串
    msg_text = (
        f"🔥 本週累積消耗：{int(total_kcal)} kcal\n"
        f"🎯 目標進度：{int(goal)} kcal\n"
        f"📊 完成度：{percent:.1f}%\n"
    )

    if counts:
        msg_text += "\n✅ 運動項目次數：\n"
        for ex, c in counts.items():
            msg_text += f" - {ex}: {c} 次\n"

    # 1. 在應用程式內彈窗顯示
    messagebox.showinfo("本週運動進度", msg_text)

    # 2. 觸發 Line 訊息發送
    line_msg = f"🏋 本週運動進度報告\n\n{msg_text}"
    send_line_message(line_msg)

ttk.Button(root, text="查看本週進度",
           command=show_progress).pack(pady=5)


ttk.Button(root,
           text="開始運動",
           command=start_exercise).pack(pady=25, ipadx=20)

root.mainloop()