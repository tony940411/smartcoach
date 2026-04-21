import csv
import os
from datetime import datetime, timedelta
from collections import defaultdict

def weekly_summary():
    week_ago = datetime.now() - timedelta(days=7)
    total_kcal = 0
    exercise_count = defaultdict(int)

    # 防呆機制：如果檔案不存在，直接回傳 0 與空字典
    if not os.path.exists("exercise_log.csv"):
        return total_kcal, dict(exercise_count)

    with open("exercise_log.csv", encoding="utf-8") as f:
        reader = csv.reader(f)

        for row in reader:
            # 避開空行
            if not row or len(row) < 3:
                continue
                
            date_str, exercise, kcal = row[0], row[1], row[2]
            
            try:
                d = datetime.strptime(date_str, "%Y-%m-%d")
                if d >= week_ago:
                    total_kcal += float(kcal)
                    exercise_count[exercise] += 1
            except ValueError:
                # 略過格式錯誤的行
                pass

    return total_kcal, dict(exercise_count)