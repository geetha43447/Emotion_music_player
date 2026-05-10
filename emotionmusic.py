import cv2
import os
import random
from deepface import DeepFace
import tkinter as tk
import pygame
from tkinter import filedialog, messagebox

# ------------------- LOAD HAAR CASCADE ------------------- #
face_cascade = cv2.CascadeClassifier(
    cv2.data.haarcascades + "haarcascade_frontalface_default.xml"
)

# ------------------- SONG DATABASE ------------------- #
songs = {
    "happy": [
        r"C:\Users\HP\Music\Aadiye_Kolluthe.mp3",
        r"C:\Users\HP\Music\Katchi Sera.mp3",
        r"C:\Users\HP\Music\Arabic_Kuthu_Halamithi_Habibo_[MassWala.Com].mp3",
        r"C:\Users\HP\Music\Jalabulajangu_[MassWala.Com].mp3",
        r"C:\Users\HP\Music\Heartile_Battery_[MassWala.Com].mp3",
        r"C:\Users\HP\Music\Kutti_Story_[MassWala.Com].mp3",
        r"C:\Users\HP\Music\Paalam_[MassWala.Com].mp3",
        r"C:\Users\HP\Music\Andha_Kanna_Paathaakaa_[MassWala.Com].mp3",
        r"C:\Users\HP\Music\Arjunaru_Villu_Arichandran_Sollu_[MassWala.Com].mp3",
        r"C:\Users\HP\Music\Damak_Damakku.mp3"
    ],

    "sad": [
        r"C:\Users\HP\Music\Aava_Enna_Ena.mp3",
        r"C:\Users\HP\Music\Dhimu_Dhimu.mp3",
        r"C:\Users\HP\Music\Endhan_Kann_Munnae_[MassWala.Com].mp3",
        r"C:\Users\HP\Music\Kannadi Poove.mp3",
        r"C:\Users\HP\Music\Po_Po_Po_[MassWala.Com].mp3",
        r"C:\Users\HP\Music\Thodu_Vaanam_Thodukindra_neram_[SamaDada.Com].mp3",
        r"C:\Users\HP\Music\Anbe_Enanbe.mp3",
        r"C:\Users\HP\Music\Chinnanjiru_Nilave_[SamaDada.Com].mp3"
    ],

    "angry": [
        r"C:\Users\HP\Music\Munnal_Kadhali_[SamaDada.Com].mp3",
        r"C:\Users\HP\Music\Nan_Adicha_[MassWala.Com].mp3",
        r"C:\Users\HP\Music\Adiye_Ivale_Arakki_[SamaDada.Com].mp3",
        r"C:\Users\HP\Music\Badass_[MassWala.Com].mp3"
    ],

    "neutral": [
        r"C:\Users\HP\Music\Mun_Andhi.mp3",
        r"C:\Users\HP\Music\Pattambuchi_[MassWala.Com].mp3",
        r"C:\Users\HP\Music\Alaikadal_[SamaDada.Com].mp3",
        r"C:\Users\HP\Music\Asku_Laska_[MassWala.Com].mp3",
        r"C:\Users\HP\Music\Engeyum_Kadhal.mp3"
    ],

    "surprise": [
        r"C:\Users\HP\Music\Vazhithunaiye.mp3",
        r"C:\Users\HP\Music\Yaaradu_[MassWala.Com].mp3",
        r"C:\Users\HP\Music\Yaro_En_Nenjai.mp3",
        r"C:\Users\HP\Music\Yeppa_Maama_Treatu_[MassWala.Com].mp3"
    ],

    "fear": [
        r"C:\Users\HP\Music\fear1.mp3"
    ],

    "disgust": [
        r"C:\Users\HP\Music\disgust1.mp3"
    ]
}

# ------------------- VARIABLES ------------------- #
detected_emotion = None
current_song = None

# ------------------- INITIALIZE PYGAME ------------------- #
pygame.mixer.init()

# ------------------- PLAY SONG ------------------- #
def play_random_song():
    global current_song

    if detected_emotion is None:
        messagebox.showwarning("Warning", "Please detect emotion first!")
        return

    if detected_emotion not in songs:
        messagebox.showerror("Error", "No songs available for this emotion!")
        return

    current_song = random.choice(songs[detected_emotion])

    try:
        pygame.mixer.music.load(current_song)
        pygame.mixer.music.play()

        song_name = os.path.basename(current_song)
        song_label.config(text=f"Now Playing: {song_name}")

    except Exception as e:
        messagebox.showerror("Music Error", str(e))

# ------------------- ANALYZE EMOTION ------------------- #
def analyze_and_play(image_path):
    global detected_emotion

    try:
        result = DeepFace.analyze(
            img_path=image_path,
            actions=['emotion'],
            enforce_detection=False
        )

        detected_emotion = result[0]['dominant_emotion']

        emotion_label.config(
            text=f"Detected Emotion: {detected_emotion.upper()}"
        )

        play_random_song()

    except Exception as e:
        messagebox.showerror("Error", str(e))

# ------------------- FROM IMAGE ------------------- #
def detect_emotion_from_image():
    file_path = filedialog.askopenfilename(
        title="Select Image",
        filetypes=[("Image Files", "*.jpg *.jpeg *.png")]
    )

    if file_path:
        analyze_and_play(file_path)

# ------------------- FROM CAMERA ------------------- #
def detect_emotion_from_camera():
    cap = cv2.VideoCapture(0)

    if not cap.isOpened():
        messagebox.showerror("Error", "Camera not detected!")
        return

    while True:
        ret, frame = cap.read()

        if not ret:
            break

        gray = cv2.cvtColor(frame, cv2.COLOR_BGR2GRAY)

        faces = face_cascade.detectMultiScale(
            gray,
            scaleFactor=1.1,
            minNeighbors=4
        )

        for (x, y, w, h) in faces:
            cv2.rectangle(
                frame,
                (x, y),
                (x + w, y + h),
                (0, 255, 0),
                2
            )

        cv2.imshow("Camera - Press SPACE to Capture", frame)

        key = cv2.waitKey(1)

        if key == 32:  # SPACE key
            image_path = "captured.jpg"

            cv2.imwrite(image_path, frame)

            cap.release()
            cv2.destroyAllWindows()

            analyze_and_play(image_path)
            return

        elif key == ord('q'):
            break

    cap.release()
    cv2.destroyAllWindows()

# ------------------- PAUSE / RESUME ------------------- #
paused = False

def pause_song():
    global paused

    if pygame.mixer.music.get_busy():

        if not paused:
            pygame.mixer.music.pause()
            paused = True
        else:
            pygame.mixer.music.unpause()
            paused = False

# ------------------- STOP SONG ------------------- #
def stop_song():
    pygame.mixer.music.stop()
    song_label.config(text="No song playing")

# ------------------- VOLUME CONTROL ------------------- #
def set_volume(value):
    volume = float(value) / 100
    pygame.mixer.music.set_volume(volume)

# ------------------- UI ------------------- #
root = tk.Tk()

root.title("Emotion Based Music Player")
root.geometry("500x600")
root.configure(bg="#1e1e2f")

# ------------------- TITLE ------------------- #
title_label = tk.Label(
    root,
    text="Emotion Music Player",
    font=("Arial", 22, "bold"),
    bg="#1e1e2f",
    fg="white"
)

title_label.pack(pady=20)

# ------------------- EMOTION LABEL ------------------- #
emotion_label = tk.Label(
    root,
    text="Detected Emotion: None",
    font=("Arial", 16),
    bg="#1e1e2f",
    fg="#00ffcc"
)

emotion_label.pack(pady=10)

# ------------------- IMAGE BUTTON ------------------- #
img_btn = tk.Button(
    root,
    text="Detect Emotion from Image",
    bg="#4CAF50",
    fg="white",
    font=("Arial", 14),
    command=detect_emotion_from_image
)

img_btn.pack(pady=10)

# ------------------- CAMERA BUTTON ------------------- #
cam_btn = tk.Button(
    root,
    text="Detect Emotion from Camera",
    bg="#9b59b6",
    fg="white",
    font=("Arial", 14),
    command=detect_emotion_from_camera
)

cam_btn.pack(pady=10)

# ------------------- NEXT SONG BUTTON ------------------- #
play_btn = tk.Button(
    root,
    text="Next Song",
    bg="#3498db",
    fg="white",
    font=("Arial", 14),
    command=play_random_song
)

play_btn.pack(pady=10)

# ------------------- PLAY / PAUSE BUTTON ------------------- #
pause_btn = tk.Button(
    root,
    text="Play / Pause",
    bg="#e67e22",
    fg="white",
    font=("Arial", 14),
    command=pause_song
)

pause_btn.pack(pady=10)

# ------------------- STOP BUTTON ------------------- #
stop_btn = tk.Button(
    root,
    text="Stop Song",
    bg="#e74c3c",
    fg="white",
    font=("Arial", 14),
    command=stop_song
)

stop_btn.pack(pady=10)

# ------------------- VOLUME SLIDER ------------------- #
volume_slider = tk.Scale(
    root,
    from_=0,
    to=100,
    orient="horizontal",
    bg="#1e1e2f",
    fg="white",
    label="Volume",
    command=set_volume
)

volume_slider.set(50)
volume_slider.pack(pady=20)

# ------------------- SONG LABEL ------------------- #
song_label = tk.Label(
    root,
    text="No song playing",
    font=("Arial", 12),
    bg="#1e1e2f",
    fg="white"
)

song_label.pack(pady=10)

# ------------------- START APP ------------------- #
root.mainloop()