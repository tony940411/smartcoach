import cv2
import time
import mediapipe as mp
import math
import sys
from send_line import send_line_message
from log_writer import save_record

WEIGHT = float(sys.argv[1]) if len(sys.argv) > 1 else 70

button_x1, button_y1 = 10, 120
button_x2, button_y2 = 160, 170
stop_system = False

def mouse_event(event, x, y, flags, param):
    global stop_system
    if event == cv2.EVENT_LBUTTONDOWN:
        if button_x1 <= x <= button_x2 and button_y1 <= y <= button_y2:
            stop_system = True

cv2.namedWindow('Pose Tracker')
cv2.setMouseCallback('Pose Tracker', mouse_event)

mp_pose = mp.solutions.pose
mp_drawing = mp.solutions.drawing_utils

def calculate_angle(a, b, c):
    ba = [a[0]-b[0], a[1]-b[1]]
    bc = [c[0]-b[0], c[1]-b[1]]
    cosine = sum(i*j for i,j in zip(ba, bc)) / (math.hypot(*ba)*math.hypot(*bc))
    cosine = max(min(cosine, 1), -1)  
    return round(math.degrees(math.acos(cosine)), 2)

def analyze_plank_pose(landmarks):
    shoulder = (landmarks[12].x, landmarks[12].y)
    hip = (landmarks[24].x, landmarks[24].y)
    ankle = (landmarks[28].x, landmarks[28].y)
    angle = calculate_angle(shoulder, hip, ankle)

    if angle > 160:
        return "Correct Plank", angle, True
    elif angle < 150:
        return "Keep body straight (Lower your hips)", angle, False
    else:
        return "Almost there, hold it", angle, False

def estimate_calories(met, weight, sec):
    hr = sec / 3600
    return round(met * weight * hr, 2)

extime = 0.0
kcal = 0

# ⭐ 倒數計時變數
is_counting_down = True
app_start_time = time.time()
start_time = time.time() # 稍後倒數完會重設

cap = cv2.VideoCapture(0)

with mp_pose.Pose(min_detection_confidence=0.5, min_tracking_confidence=0.5) as pose:
    while cap.isOpened() and not stop_system:
        ret, frame = cap.read()
        if not ret: break

        image = cv2.cvtColor(frame, cv2.COLOR_BGR2RGB)
        result = pose.process(image)
        
        if result.pose_landmarks:
            mp_drawing.draw_landmarks(
                frame, result.pose_landmarks, mp_pose.POSE_CONNECTIONS,
                mp_drawing.DrawingSpec(color=(0,255,0), thickness=2, circle_radius=2),
                mp_drawing.DrawingSpec(color=(0,0,255), thickness=2)
            )

        current_time = time.time()

        # ⭐ 倒數邏輯
        if is_counting_down:
            elapsed = current_time - app_start_time
            if elapsed < 10.0:
                remain = 10 - int(elapsed)
                font = cv2.FONT_HERSHEY_SIMPLEX
                
                text_size = cv2.getTextSize(str(remain), font, 7, 15)[0]
                text_x = (frame.shape[1] - text_size[0]) // 2
                text_y = (frame.shape[0] + text_size[1]) // 2
                cv2.putText(frame, str(remain), (text_x+5, text_y+5), font, 7, (0, 0, 0), 15, cv2.LINE_AA)
                cv2.putText(frame, str(remain), (text_x, text_y), font, 7, (0, 255, 255), 10, cv2.LINE_AA)
                
                ready_text = "GET READY!"
                ready_size = cv2.getTextSize(ready_text, font, 2, 5)[0]
                ready_x = (frame.shape[1] - ready_size[0]) // 2
                ready_y = text_y - 120
                cv2.putText(frame, ready_text, (ready_x+3, ready_y+3), font, 2, (0,0,0), 7, cv2.LINE_AA)
                cv2.putText(frame, ready_text, (ready_x, ready_y), font, 2, (0,255,255), 5, cv2.LINE_AA)
            else:
                is_counting_down = False
                start_time = time.time() # 倒數結束，重設平板起算時間
        else:
            if result.pose_landmarks:
                landmarks = result.pose_landmarks.landmark
                msg, angle, is_plank = analyze_plank_pose(landmarks)
                color = (0, 255, 0) if is_plank else (0, 0, 255)
                
                cv2.putText(frame, f"{msg} (angle: {angle})", (10, 30),
                            cv2.FONT_HERSHEY_SIMPLEX, 0.7, color, 2)

                if is_plank:
                    current_time = time.time()
                    extime += current_time - start_time
                    start_time = current_time
                else:
                    start_time = time.time()

            cv2.putText(frame, f"Plank Time: {int(extime)} sec", (10, 70), cv2.FONT_HERSHEY_SIMPLEX, 0.7, (255,255,0), 2)
            kcal = estimate_calories(4.0, WEIGHT, extime)
            cv2.putText(frame, f"kcal: {kcal} kcal", (10, 100), cv2.FONT_HERSHEY_SIMPLEX, 0.7, (0,100,255), 2)

        cv2.rectangle(frame, (button_x1, button_y1), (button_x2, button_y2), (0,0,255), -1)
        cv2.putText(frame, "STOP", (40, 155), cv2.FONT_HERSHEY_SIMPLEX, 0.8, (255,255,255), 2)

        cv2.imshow('Pose Tracker', frame)
        if cv2.waitKey(1) & 0xFF == ord('q'): break

send_line_message(f"平板支撐完成！\n時間:{int(extime)}秒\n消耗:{kcal:.2f} kcal")
save_record("plank", kcal)
cap.release()
cv2.destroyAllWindows()