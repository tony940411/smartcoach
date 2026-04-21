from send_line import send_line_message
from weekly_report import weekly_summary

def send_weekly_report():

    total, counts = weekly_summary()

    msg = "🏋 本週運動報告\n\n"
    msg += f"🔥 總消耗：{int(total)} kcal\n\n"

    for ex, c in counts.items():
        msg += f"{ex}: {c} 次\n"

    send_line_message(msg)