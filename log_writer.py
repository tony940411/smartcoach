import csv
import os
from datetime import datetime

def save_record(exercise_name, kcal):
    file_name = "exercise_log.csv"
    # 取得當下日期，格式為 YYYY-MM-DD
    date_str = datetime.now().strftime("%Y-%m-%d")

    # 以附加模式 (a) 開啟檔案，若檔案不存在會自動建立
    with open(file_name, mode="a", newline="", encoding="utf-8") as f:
        writer = csv.writer(f)
        writer.writerow([date_str, exercise_name, kcal])