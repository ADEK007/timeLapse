import cv2
import os
import time
import tkinter as tk
from tkinter import filedialog

# ===== PRESET DEFAULT OUTPUT DURATION (seconds) =====
DEFAULT_OUTPUT_SECONDS = 15
MAX_SPEED_FACTOR = 300


def select_input_video():
    root = tk.Tk()
    root.withdraw()
    return filedialog.askopenfilename(
        title="Select Input Video",
        filetypes=[("Video Files", "*.mp4 *.avi *.mov *.mkv")]
    )


def select_output_video():
    root = tk.Tk()
    root.withdraw()
    return filedialog.asksaveasfilename(
        title="Save Output Video As",
        defaultextension=".mp4",
        filetypes=[("MP4 Video", "*.mp4")]
    )


def create_timelapse():
    print("=== Time Lapse Video Creator ===")

    input_video = select_input_video()
    if not input_video:
        print("❌ No input video selected!")
        return

    output_video = select_output_video()
    if not output_video:
        print("❌ No output file selected!")
        return

    cap = cv2.VideoCapture(input_video)

    total_frames = int(cap.get(cv2.CAP_PROP_FRAME_COUNT))
    fps = cap.get(cv2.CAP_PROP_FPS)
    width = int(cap.get(cv2.CAP_PROP_FRAME_WIDTH))
    height = int(cap.get(cv2.CAP_PROP_FRAME_HEIGHT))

    if total_frames <= 0 or fps <= 0:
        print("❌ Invalid video file!")
        cap.release()
        return

    original_duration = total_frames / fps

    # ===== Ask for target output duration =====
    user_input = input(
        f"Enter desired output duration in seconds "
        f"(press ENTER for default {DEFAULT_OUTPUT_SECONDS}s): "
    ).strip()

    if user_input == "":
        target_seconds = DEFAULT_OUTPUT_SECONDS
    else:
        try:
            target_seconds = float(user_input)
            if target_seconds <= 0:
                raise ValueError
        except ValueError:
            print("❌ Invalid duration!")
            cap.release()
            return

    # ===== Calculate speed factor =====
    speed_factor = round(original_duration / target_seconds)

    # Clamp speed factor
    speed_factor = max(1, min(speed_factor, MAX_SPEED_FACTOR))

    print(f"\n📽 Original duration : {int(original_duration)} sec")
    print(f"🎯 Target duration   : {target_seconds} sec")
    print(f"⚡ Speed factor used : {speed_factor}x")

    fourcc = cv2.VideoWriter_fourcc(*'mp4v')
    out = cv2.VideoWriter(output_video, fourcc, fps, (width, height))

    frame_count = 0
    saved_frames = 0
    start_time = time.time()

    print("\nProcessing started...\n")

    while True:
        ret, frame = cap.read()
        if not ret:
            break

        if frame_count % speed_factor == 0:
            out.write(frame)
            saved_frames += 1

        frame_count += 1

        # ---- Progress Calculation ----
        progress = (frame_count / total_frames) * 100
        elapsed = time.time() - start_time

        eta = (elapsed / frame_count) * (total_frames - frame_count) if frame_count else 0

        print(
            f"\rProgress: {progress:.2f}% | "
            f"Processed: {frame_count}/{total_frames} frames | "
            f"ETA: {int(eta)} sec",
            end=""
        )

    cap.release()
    out.release()

    total_time = int(time.time() - start_time)

    print("\n\n✅ Time-lapse video created successfully!")
    print(f"📌 Original frames   : {frame_count}")
    print(f"📌 Time-lapse frames : {saved_frames}")
    print(f"⏱️ Processing time   : {total_time} sec")
    print(f"🎬 Output saved as   : {output_video}")


if __name__ == "__main__":
    create_timelapse()
