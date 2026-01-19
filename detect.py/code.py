import cv2
import face_recognition
import os
from twilio.rest import Client

# -------------------------
# 1. Twilio Credentials
# -------------------------
TWILIO_SID = "YOUR_TWILIO_ACCOUNT_SID"
TWILIO_AUTH = "UDAYKIRAN"
TWILIO_NUM = "+1234567890"  # Twilio number
TARGET_NUM = "+919705928032"  # Your verified mobile number

client = Client(TWILIO_SID, TWILIO_AUTH)

# -------------------------
# 2. Load Known Faces
# -------------------------
known_encodings = []
known_names = []

for filename in os.listdir("known_faces"):
    if filename.endswith(".jpg") or filename.endswith(".png"):
        img = face_recognition.load_image_file(f"known_faces/{filename}")
        encode = face_recognition.face_encodings(img)[0]

        known_encodings.append(encode)
        known_names.append(filename.split(".")[0])

print("Known faces loaded:", known_names)

# -------------------------
# 3. Start webcam
# -------------------------
video = cv2.VideoCapture(0)
alert_sent = False

while True:
    ret, frame = video.read()
    small = cv2.resize(frame, (0, 0), fx=0.25, fy=0.25)
    rgb_small = cv2.cvtColor(small, cv2.COLOR_BGR2RGB)

    face_locations = face_recognition.face_locations(rgb_small)
    face_encodes = face_recognition.face_encodings(rgb_small, face_locations)

    for encode in face_encodes:
        matches = face_recognition.compare_faces(known_encodings, encode)
        name = "Unknown"

        if True in matches:
            idx = matches.index(True)
            name = known_names[idx]

        # ----------------------------
        # NEW / UNKNOWN FACE DETECTED
        # ----------------------------
        if name == "Unknown" and not alert_sent:
            print("Unknown face detected! Sending alert...")

            message = client.messages.create(
                body="ALERT! Unknown person detected on camera.",
                from_=TWILIO_NUM,
                to=TARGET_NUM
            )
            print("Alert SMS Sent:", message.sid)
            alert_sent = True

        print("Detected:", name)

    # Show camera window
    cv2.imshow("Camera", frame)

    # Quit pressing 'q'
    if cv2.waitKey(1) & 0xFF == ord('q'):
        break

video.release()
cv2.destroyAllWindows()
