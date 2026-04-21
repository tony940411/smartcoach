import json
import os
from datetime import datetime

# 設定要儲存的檔案名稱
DATA_FILE = "user_settings.json"

def load_data():
    """讀取使用者的設定資料"""
    # 如果檔案不存在，回傳預設的空資料
    if not os.path.exists(DATA_FILE):
        return {
            "weekly_goal": 0,
            "week_start": "",
            "current_kcal": 0
        }
    
    # 讀取 JSON 檔案
    try:
        with open(DATA_FILE, "r", encoding="utf-8") as f:
            return json.load(f)
    except Exception:
        # 如果檔案損壞或發生錯誤，回傳預設值以防崩潰
        return {
            "weekly_goal": 0,
            "week_start": "",
            "current_kcal": 0
        }

def save_data(data):
    """將使用者的設定資料存成 JSON 檔案"""
    with open(DATA_FILE, "w", encoding="utf-8") as f:
        json.dump(data, f, indent=4, ensure_ascii=False)

def is_new_week(data):
    """判斷目前的時間是否為新的一週"""
    week_start_str = data.get("week_start", "")
    
    # 如果從來沒有設定過日期，代表是全新的開始，視為新的一週
    if not week_start_str:
        return True
        
    try:
        # 將之前儲存的字串轉換回 datetime 物件
        last_time = datetime.fromisoformat(week_start_str)
        now = datetime.now()
        
        # isocalendar() 會回傳 (年份, 週數, 星期幾)
        last_iso = last_time.isocalendar()
        now_iso = now.isocalendar()
        
        # 如果現在的「年份」比較大，或是同一年但「週數」比較大，代表換週了
        if now_iso[0] > last_iso[0] or now_iso[1] > last_iso[1]:
            return True
            
        return False
        
    except ValueError:
        # 如果遇到奇怪的日期格式錯誤，防呆機制：直接當作新的一週
        return True