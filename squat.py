import sys
import math
import cv2
import time
import mediapipe as mp
from send_line import send_line_message
from log_writer import save_record

WEIGHT = float(sys.argv[1]) if len(sys.argv) > 1 else 70

button_x1, button_y1 = 10, 200
button_x2, button_y2 = 160, 250
stop_system = False

def mouse_event(event, x, y, flags, param):
    global stop_system
    if event == cv2.EVENT_LBUTTONDOWN:
        if button_x1 <= x <= button_x2 and button_y1 <= y <= button_y2:
            stop_system = True

def calculate_angle(a, b, c):
    ba = (a[0] - b[0], a[1] - b[1])
    bc = (c[0] - b[0], c[1] - b[1])
    dot = ba[0]*bc[0] + ba[1]*bc[1]
    mag_ba = math.hypot(*ba)
    mag_bc = math.hypot(*bc)
    if mag_ba * mag_bc == 0:
        return 0
    cosine = dot / (mag_ba * mag_bc)
    cosine = max(min(cosine, 1), -1)
    return round(math.degrees(math.acos(cosine)), 2)

def analyze_squat_pose(landmarks):
    hip = (landmarks[24].x, landmarks[24].y)
    knee = (landmarks[26].x, landmarks[26].y)
    ankle = (landmarks[28].x, landmarks[28].y)

    angle = calculate_angle(hip, knee, ankle)

    if angle < 70:
        return "Squat too low (Watch your knees!)", angle
    elif angle < 120:
        return "Good depth! Push up now", angle
    elif angle < 150:
        return "Go lower", angle
    else:
        return "Starting position", angle

class SquatCounter:
    def __init__(self):
        self.count = 0
        self.stage = "up"
        
    def update(self, angle):
        if angle < 120 and self.stage == "up":
            self.stage = "down"
        elif angle > 150 and self.stage == "down":
            self.stage = "up"
            self.count += 1
        return self.count

mp_drawing = mp.solutions.drawing_utils
mp_pose = mp.solutions.pose

counter = SquatCounter()
cap = cv2.VideoCapture(0)
cv2.namedWindow('Squat Counter')
cv2.setMouseCallback('Squat Counter', mouse_event)

count = 0
kcal = 0

# ⭐ 倒數計時變數
is_counting_down = True
app_start_time = time.time()

with mp_pose.Pose(min_detection_confidence=0.5, min_tracking_confidence=0.5) as pose:
    while cap.isOpened() and not stop_system:
        ret, frame = cap.read()
        if not ret: 
            break

        image = cv2.cvtColor(frame, cv2.COLOR_BGR2RGB)
        result = pose.process(image)
        image = cv2.cvtColor(image, cv2.COLOR_RGB2BGR)

        if result.pose_landmarks:
            mp_drawing.draw_landmarks(image, result.pose_landmarks, mp_pose.POSE_CONNECTIONS)

        current_time = time.time()

        # ⭐ 倒數邏輯
        if is_counting_down:
            elapsed = current_time - app_start_time
            if elapsed < 10.0:
                remain = 10 - int(elapsed)
                font = cv2.FONT_HERSHEY_SIMPLEX
                
                text_size = cv2.getTextSize(str(remain), font, 7, 15)[0]
                text_x = (image.shape[1] - text_size[0]) // 2
                text_y = (image.shape[0] + text_size[1]) // 2
                cv2.putText(image, str(remain), (text_x+5, text_y+5), font, 7, (0, 0, 0), 15, cv2.LINE_AA)
                cv2.putText(image, str(remain), (text_x, text_y), font, 7, (0, 255, 255), 10, cv2.LINE_AA)
                
                ready_text = "GET READY!"
                ready_size = cv2.getTextSize(ready_text, font, 2, 5)[0]
                ready_x = (image.shape[1] - ready_size[0]) // 2
                ready_y = text_y - 120
                cv2.putText(image, ready_text, (ready_x+3, ready_y+3), font, 2, (0,0,0), 7, cv2.LINE_AA)
                cv2.putText(image, ready_text, (ready_x, ready_y), font, 2, (0,255,255), 5, cv2.LINE_AA)
            else:
                is_counting_down = False
        else:
            if result.pose_landmarks:
                lm = result.pose_landmarks.landmark
                hip = (lm[mp_pose.PoseLandmark.RIGHT_HIP].x, lm[mp_pose.PoseLandmark.RIGHT_HIP].y)
                knee = (lm[mp_pose.PoseLandmark.RIGHT_KNEE].x, lm[mp_pose.PoseLandmark.RIGHT_KNEE].y)
                ankle = (lm[mp_pose.PoseLandmark.RIGHT_ANKLE].x, lm[mp_pose.PoseLandmark.RIGHT_ANKLE].y)
                
                angle = calculate_angle(hip, knee, ankle)
                count = counter.update(angle)
                kcal = 0.4 * count  

                msg, disp_angle = analyze_squat_pose(lm)
                
                color = (0, 255, 0) if "Good" in msg or "Starting" in msg else (0, 255, 255)
                if "too low" in msg: 
                    color = (0, 0, 255) 

                cv2.putText(image, f"{msg} (angle: {disp_angle})", (10, 30),
                            cv2.FONT_HERSHEY_SIMPLEX, 0.7, color, 2)

                cv2.putText(image, f"Angle: {int(angle)}", (20, 70), cv2.FONT_HERSHEY_SIMPLEX, 1, (255, 255, 255), 2)
                cv2.putText(image, f"Squats: {count}", (20, 110), cv2.FONT_HERSHEY_SIMPLEX, 1.2, (0, 255, 0), 3)
                cv2.putText(image, f"kcal: {kcal:.1f}", (20, 150), cv2.FONT_HERSHEY_SIMPLEX, 1.2, (0,200,255), 3)

        cv2.rectangle(image, (button_x1, button_y1), (button_x2, button_y2), (0,0,255), -1)
        cv2.putText(image, "STOP", (40,235), cv2.FONT_HERSHEY_SIMPLEX, 0.8, (255,255,255), 2)

        cv2.imshow('Squat Counter', image)
        
        if cv2.waitKey(1) & 0xFF == ord('q'): 
            break

save_record("squat", kcal)
send_line_message(f"深蹲完成！\n次數:{count}\n消耗:{kcal:.2f} kcal")
cap.release()
cv2.destroyAllWindows()