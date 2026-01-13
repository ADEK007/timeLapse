import cv2
import os
import sys
import time
import tkinter as tk
from tkinter import filedialog

# --- Configuration ---
DEFAULT_DURATION = 15  # Seconds (Used if you just press Enter)
MIN_SPEED_FACTOR = 1
MAX_SPEED_FACTOR = 300

def format_time(seconds):
    """Helper to convert seconds into MM:SS format"""
    m, s = divmod(seconds, 60)
    return f"{int(m):02d}:{int(s):02d}"

def create_timelapse():
    print("--- Smart Video to Time-Lapse Converter ---")

    # 1. Open File Dialog to Select Video
    print("Please select your video file from the popup window...")
    root = tk.Tk()
    root.withdraw() 
    
    video_path = filedialog.askopenfilename(
        title="Select Input Video",
        filetypes=[("Video files", "*.mp4 *.avi *.mov *.mkv")]
    )

    if not video_path:
        print("No file selected. Exiting.")
        return

    print(f"Selected: {os.path.basename(video_path)}")

    # Open video early to get properties for calculation
    cap = cv2.VideoCapture(video_path)
    if not cap.isOpened():
        print("Error: Could not open video.")
        return

    # Get video properties
    width = int(cap.get(cv2.CAP_PROP_FRAME_WIDTH))
    height = int(cap.get(cv2.CAP_PROP_FRAME_HEIGHT))
    original_fps = cap.get(cv2.CAP_PROP_FPS)
    total_frames = int(cap.get(cv2.CAP_PROP_FRAME_COUNT))
    
    # Calculate source duration
    source_duration = total_frames / original_fps
    print(f"Original Video Length: {format_time(source_duration)} ({int(source_duration)}s)")

    # 2. Ask for Target Duration (with Default)
    user_input = input(f"Enter desired output duration in seconds [Default: {DEFAULT_DURATION}s]: ").strip()
    
    if user_input == "":
        target_duration = DEFAULT_DURATION
    else:
        try:
            target_duration = float(user_input)
        except ValueError:
            print(f"Invalid input. Using default: {DEFAULT_DURATION}s")
            target_duration = DEFAULT_DURATION

    # 3. Auto-Calculate Speed Factor
    # Formula: Speed Factor = Original Duration / Target Duration
    if target_duration > 0:
        raw_factor = source_duration / target_duration
        speed_factor = int(raw_factor)
    else:
        speed_factor = MAX_SPEED_FACTOR # Protect against divide by zero

    # 4. Clamp Speed Factor (1x to 300x)
    if speed_factor < MIN_SPEED_FACTOR:
        speed_factor = MIN_SPEED_FACTOR
    elif speed_factor > MAX_SPEED_FACTOR:
        speed_factor = MAX_SPEED_FACTOR

    # Calculate final estimated output details based on the clamped factor
    final_output_duration = source_duration / speed_factor
    
    print("-" * 30)
    print(f"Configured Speed Factor: {speed_factor}x")
    print(f"Estimated Output Length: {final_output_duration:.1f} seconds")
    print("-" * 30)

    # 5. Setup Output Filename
    folder = os.path.dirname(video_path)
    name, _ = os.path.splitext(os.path.basename(video_path))
    output_filename = os.path.join(folder, f"{name}_timelapse_{speed_factor}x.mp4")

    # Create VideoWriter
    fourcc = cv2.VideoWriter_fourcc(*'mp4v') 
    out = cv2.VideoWriter(output_filename, fourcc, original_fps, (width, height))

    print(f"\nProcessing... Total Frames: {total_frames}")
    print("Press Ctrl+C to cancel.\n")
    
    frame_index = 0
    start_time = time.time()

    while cap.isOpened():
        ret, frame = cap.read()
        
        if not ret:
            break

        # Write only the nth frame based on the calculated speed_factor
        if frame_index % speed_factor == 0:
            out.write(frame)
        
        # --- Progress and Time Estimation Logic (Unchanged) ---
        frame_index += 1
        
        if frame_index % 10 == 0 or frame_index == total_frames:
            percentage = (frame_index / total_frames) * 100
            elapsed_time = time.time() - start_time
            
            if elapsed_time > 0:
                fps_processing = frame_index / elapsed_time
                frames_left = total_frames - frame_index
                time_left = frames_left / fps_processing
                
                sys.stdout.write(
                    f"\rProgress: [{percentage:.1f}%] | "
                    f"Time Left: {format_time(time_left)} | "
                    f"Speed: {fps_processing:.1f} fps"
                )
                sys.stdout.flush()

    cap.release()
    out.release()
    cv2.destroyAllWindows()

    print(f"\n\nDone! Saved as: {os.path.basename(output_filename)}")

if __name__ == "__main__":
    create_timelapse()