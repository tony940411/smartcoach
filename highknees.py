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
    if mag_ba * mag_bc == 0: return 0
    cosine = dot / (mag_ba * mag_bc)
    cosine = max(min(cosine, 1), -1)
    return round(math.degrees(math.acos(cosine)), 2)

def analyze_highknees_pose(landmarks):
    r_hip = (landmarks[24].x, landmarks[24].y)
    r_knee = (landmarks[26].x, landmarks[26].y)
    r_ankle = (landmarks[28].x, landmarks[28].y)
    l_hip = (landmarks[23].x, landmarks[23].y)
    l_knee = (landmarks[25].x, landmarks[25].y)
    l_ankle = (landmarks[27].x, landmarks[27].y)

    r_angle = calculate_angle(r_hip, r_knee, r_ankle)
    l_angle = calculate_angle(l_hip, l_knee, l_ankle)
    active_angle = min(r_angle, l_angle)

    if active_angle < 100:
        return "Good knee height!", active_angle
    elif active_angle < 140:
        return "Lift your knees higher", active_angle
    else:
        return "Ready / Keep going", active_angle

mp_drawing = mp.solutions.drawing_utils
mp_pose = mp.solutions.pose

class HighKneesCounter:
    def __init__(self):
        self.count = 0
        self.stage_left = "down"
        self.stage_right = "down"
    def update(self, left_knee_y, right_knee_y, left_hip_y, right_hip_y):
        if left_knee_y < left_hip_y and self.stage_left == "down":
            self.stage_left = "up"
            self.count += 1
        elif left_knee_y > left_hip_y:
            self.stage_left = "down"
            
        if right_knee_y < right_hip_y and self.stage_right == "down":
            self.stage_right = "up"
            self.count += 1
        elif right_knee_y > right_hip_y:
            self.stage_right = "down"
        return self.count

counter = HighKneesCounter()
cap = cv2.VideoCapture(0)
cv2.namedWindow("High Knees Counter")
cv2.setMouseCallback("High Knees Counter", mouse_event)

count = 0
kcal = 0

# ⭐ 倒數計時變數
is_counting_down = True
app_start_time = time.time()

with mp_pose.Pose(min_detection_confidence=0.5, min_tracking_confidence=0.5) as pose:
    while cap.isOpened() and not stop_system:
        ret, frame = cap.read()
        if not ret: break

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
                left_knee = lm[mp_pose.PoseLandmark.LEFT_KNEE].y
                right_knee = lm[mp_pose.PoseLandmark.RIGHT_KNEE].y
                left_hip = lm[mp_pose.PoseLandmark.LEFT_HIP].y
                right_hip = lm[mp_pose.PoseLandmark.RIGHT_HIP].y

                count = counter.update(left_knee, right_knee, left_hip, right_hip)
                kcal = 0.3 * count

                msg, disp_angle = analyze_highknees_pose(lm)
                color = (0, 255, 0) if "Good" in msg else (0, 255, 255)
                cv2.putText(image, f"{msg} (angle: {disp_angle})", (10, 30),
                            cv2.FONT_HERSHEY_SIMPLEX, 0.7, color, 2)

                cv2.putText(image, f"High Knees: {count}", (20, 80), cv2.FONT_HERSHEY_SIMPLEX, 1.2, (0,255,0), 3)
                cv2.putText(image, f"kcal: {kcal:.1f}", (20,130), cv2.FONT_HERSHEY_SIMPLEX, 1.2, (0,200,255),3)

        cv2.rectangle(image, (button_x1, button_y1), (button_x2, button_y2), (0,0,255), -1)
        cv2.putText(image, "STOP", (40,235), cv2.FONT_HERSHEY_SIMPLEX, 0.8, (255,255,255), 2)

        cv2.imshow("High Knees Counter", image)
        if cv2.waitKey(1) & 0xFF == ord('q'): break

send_line_message(f"高抬腿完成！\n次數:{count}\n消耗:{kcal:.2f} kcal")
save_record("highknee", kcal)
cap.release()
cv2.destroyAllWindows()