import tkinter as tk
import pygame
import time
import json
import os
from tkinter import messagebox, simpledialog
from datetime import datetime

# Initialize pygame mixer
pygame.mixer.init()

# Dictionary to store loaded sounds so they aren't reloaded repeatedly
sounds = {}

def load_sound(filename):
    if filename not in sounds:
        sounds[filename] = pygame.mixer.Sound(filename)
    return sounds[filename]

def play_sound(filename):
    sound = load_sound(filename)
    sound.play()

# ---------- Setup folders ----------
# base "pl" folder and records subfolder
BASE_FOLDER = "pl"
RECORDS_FOLDER = os.path.join(BASE_FOLDER, "records")

os.makedirs(RECORDS_FOLDER, exist_ok=True)

# ---------- UI helpers ----------
def on_enter(e):
    e.widget.config(bg="#dcdde1")

def on_leave(e):
    e.widget.config(bg="white")

# ---------- Main app ----------
root = tk.Tk()
root.title("Piano + Drum + Recorder + Manager")
root.geometry("1000x600")
root.configure(bg="#2f3640")

# ----- Recording Variables -----
is_recording = False
recorded_notes = []
start_time = 0

# ----- DISPLAY SCREEN (Big top screen to show current key/status) -----
display_frame = tk.Frame(root, bg="#2f3640")
display_frame.pack(pady=10, fill="x")

display_label = tk.Label(
    display_frame,
    text="Press a key...",
    font=("Segoe UI", 22, "bold"),
    bg="#34495e",
    fg="#ecf0f1",
    width=60,
    height=2,
    relief="sunken",
    borderwidth=2
)
display_label.pack(padx=10, pady=6)

# ----- Piano Notes -----
# Update filenames to match your actual files
notes = [
    ("Do1", "do_C4.wav", "1"),
    ("Re2", "re_D4.wav", "2"),
    ("Mi3", "mi_E4.wav", "3"),
    ("Fa4", "fa_F4.wav", "4"),
    ("So5", "so_G4.wav", "5"),
    ("La6", "la_A4.wav", "6"),
    ("Ti7", "ti_B4.wav", "7"),
    ("Do8", "do_C5.wav", "8"),
]

frame = tk.Frame(root, bg="#2f3640")
frame.pack(pady=8)

buttons = {}

# ----- Create Piano Keys -----
for i, (text, sound, key) in enumerate(notes):
    btn = tk.Button(
        frame,
        text=f"{text}\n({key.upper()})",
        font=("Segoe UI", 14, "bold"),
        bg="white",
        fg="black",
        width=9,
        height=5,
        relief="raised",
        command=lambda s=sound: play_sound(s)
    )
    btn.grid(row=0, column=i, padx=4)

    btn.bind("<Enter>", on_enter)
    btn.bind("<Leave>", on_leave)

    buttons[key] = btn

# ----- DRUM BUTTON -----
drum_frame = tk.Frame(root, bg="#2f3640")
drum_frame.pack(pady=6)

drum_btn = tk.Button(
    drum_frame,
    text="DRUM\n(L)",
    font=("Segoe UI", 16, "bold"),
    bg="#e84118",
    fg="white",
    width=14,
    height=3,
    relief="raised",
    command=lambda: play_sound("drum.mp3")
)
drum_btn.pack()

buttons["l"] = drum_btn

# ----- Controls (Record / Stop / Play last / Manager) -----
control_frame = tk.Frame(root, bg="#2f3640")
control_frame.pack(pady=10)

def start_recording():
    global is_recording, recorded_notes, start_time
    is_recording = True
    recorded_notes = []
    start_time = time.time()
    display_label.config(text="🔴 Recording...")
    record_btn.config(bg="#c23616")
    stop_btn.config(bg="white")

def stop_recording():
    global is_recording
    if not is_recording:
        return
    is_recording = False
    display_label.config(text="⏹️ Recording Stopped")
    record_btn.config(bg="white")
    stop_btn.config(bg="#c23616")
    save_recording_auto()

def save_recording_auto():
    """Save current recorded_notes to a new file inside pl/records/ with timestamped name."""
    if not recorded_notes:
        messagebox.showinfo("Info", "No notes recorded!")
        return

    timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
    filename = f"record_{timestamp}.json"
    path = os.path.join(RECORDS_FOLDER, filename)

    with open(path, "w") as f:
        json.dump(recorded_notes, f, indent=4)

    messagebox.showinfo("Saved", f"Recording saved to {path}")
    display_label.config(text=f"💾 Saved: {filename}")

def play_last_recording():
    """Play last saved recording file (based on modified time)."""
    try:
        files = [f for f in os.listdir(RECORDS_FOLDER) if f.endswith(".json")]
        if not files:
            messagebox.showinfo("No recordings", "No recordings found in records folder.")
            return
        # pick most recent
        files = sorted(files, key=lambda n: os.path.getmtime(os.path.join(RECORDS_FOLDER, n)), reverse=True)
        last = files[0]
        play_record_file(os.path.join(RECORDS_FOLDER, last))
    except Exception as e:
        messagebox.showerror("Error", f"Playback failed: {e}")

record_btn = tk.Button(
    control_frame,
    text="REC",
    font=("Segoe UI", 16, "bold"),
    bg="white",
    fg="black",
    width=12,
    height=2,
    command=start_recording
)
record_btn.grid(row=0, column=0, padx=8)

stop_btn = tk.Button(
    control_frame,
    text="STOP",
    font=("Segoe UI", 16, "bold"),
    bg="white",
    fg="black",
    width=12,
    height=2,
    command=stop_recording
)
stop_btn.grid(row=0, column=1, padx=8)

play_last_btn = tk.Button(
    control_frame,
    text="PLAY LAST",
    font=("Segoe UI", 16, "bold"),
    bg="white",
    fg="black",
    width=12,
    height=2,
    command=play_last_recording
)
play_last_btn.grid(row=0, column=2, padx=8)

# Manager button (open big screen)
def open_record_manager():
    RecordManager(root)

manager_btn = tk.Button(
    control_frame,
    text="Record Manager",
    font=("Segoe UI", 14, "bold"),
    bg="#40739e",
    fg="white",
    width=14,
    height=2,
    command=open_record_manager
)
manager_btn.grid(row=0, column=3, padx=8)

# ----- Playback helper (used by manager and play_last) -----
def play_record_file(path):
    """
    Load a JSON record file that contains [{"key": "a", "time": 0.0}, ...]
    and play it following the timestamps.
    This function blocks while playing; disable UI interactions as needed.
    """
    try:
        with open(path, "r") as f:
            data = json.load(f)
    except Exception as e:
        messagebox.showerror("Error", f"Cannot open recording: {e}")
        return

    if not data:
        messagebox.showinfo("Empty", "Recording file is empty!")
        return

    # Disable main buttons while playing
    record_btn.config(state="disabled")
    stop_btn.config(state="disabled")
    play_last_btn.config(state="disabled")
    manager_btn.config(state="disabled")

    display_label.config(text=f"🎼 Playing: {os.path.basename(path)}")

    last_time = 0
    for note in data:
        key = note.get("key")
        current_time = note.get("time", 0)
        delay = current_time - last_time
        # allow tkinter to update UI and keep app responsive
        root.update()
        if delay > 0:
            time.sleep(delay)
        last_time = current_time

        # Play sound (safe mapping)
        if key == "l":
            try:
                play_sound("drum.mp3")
            except:
                pass
        else:
            try:
                filename = [n[1] for n in notes if n[2] == key][0]
                play_sound(filename)
            except:
                pass

    display_label.config(text="✔ Playback Finished")
    # Re-enable buttons
    record_btn.config(state="normal")
    stop_btn.config(state="normal")
    play_last_btn.config(state="normal")
    manager_btn.config(state="normal")

# ----- Key press binding (plays sounds & records) -----
def key_press(event):
    global is_recording, recorded_notes, start_time
    key = event.char.lower()

    if key in buttons:
        if is_recording:
            timestamp = time.time() - start_time
            recorded_notes.append({
                "key": key,
                "time": round(timestamp, 3)
            })

        # Update display
        if key == "l":
            display_label.config(text="🥁 DRUM (L)")
        else:
            note_name = [n[0] for n in notes if n[2] == key][0]
            display_label.config(text=f"🎹 {note_name} ({key.upper()})")

        # Visual press
        btn = buttons[key]
        original_color = btn.cget("bg")
        btn.config(bg="#718093")
        btn.after(150, lambda b=btn, c=original_color: b.config(bg=c))

        # Play sound
        if key == "l":
            play_sound("drum.mp3")
        else:
            filename = [n[1] for n in notes if n[2] == key][0]
            play_sound(filename)

root.bind("<Key>", key_press)

# ---------------- Record Manager Class (Big Screen) ----------------
class RecordManager:
    def __init__(self, parent):
        # Toplevel window (big screen)
        self.win = tk.Toplevel(parent)
        self.win.title("Record Manager")
        self.win.geometry("800x520")
        self.win.configure(bg="#2f3640")

        top_label = tk.Label(self.win, text="Saved Recordings", font=("Segoe UI", 20, "bold"),
                             bg="#34495e", fg="#ecf0f1", width=60, height=2, relief="sunken")
        top_label.pack(pady=8)

        # Frame for list and controls
        body = tk.Frame(self.win, bg="#2f3640")
        body.pack(fill="both", expand=True, padx=10, pady=6)

        # Listbox to show files
        left = tk.Frame(body, bg="#2f3640")
        left.pack(side="left", fill="both", expand=True)

        self.listbox = tk.Listbox(left, font=("Segoe UI", 12), selectmode="browse")
        self.listbox.pack(side="left", fill="both", expand=True, padx=(0,4), pady=6)

        scrollbar = tk.Scrollbar(left, command=self.listbox.yview)
        scrollbar.pack(side="right", fill="y")
        self.listbox.config(yscrollcommand=scrollbar.set)

        # Right side controls (Play / Delete / Refresh / Rename)
        right = tk.Frame(body, bg="#2f3640")
        right.pack(side="right", fill="y", padx=8)

        self.play_btn = tk.Button(right, text="▶ Play", font=("Segoe UI", 14, "bold"),
                                  bg="#44bd32", fg="white", width=12, command=self.play_selected)
        self.play_btn.pack(pady=(20,8))

        self.delete_btn = tk.Button(right, text="🗑 Delete", font=("Segoe UI", 14, "bold"),
                                    bg="#e84118", fg="white", width=12, command=self.delete_selected)
        self.delete_btn.pack(pady=8)

        self.rename_btn = tk.Button(right, text="✏ Rename", font=("Segoe UI", 12),
                                    bg="#f39c12", fg="white", width=12, command=self.rename_selected)
        self.rename_btn.pack(pady=8)

        self.refresh_btn = tk.Button(right, text="🔄 Refresh", font=("Segoe UI", 12),
                                     bg="#40739e", fg="white", width=12, command=self.refresh_list)
        self.refresh_btn.pack(pady=8)

        self.preview_label = tk.Label(self.win, text="Preview (first few notes):", font=("Segoe UI", 12),
                                      bg="#2f3640", fg="#ecf0f1")
        self.preview_label.pack(anchor="w", padx=12, pady=(4,0))

        self.preview_text = tk.Text(self.win, height=6, font=("Segoe UI", 12), bg="#ffffff")
        self.preview_text.pack(fill="x", padx=12, pady=(2,12))

        # Populate list initially
        self.refresh_list()

        # Bind double click playback
        self.listbox.bind("<Double-Button-1>", lambda e: self.play_selected())

    def refresh_list(self):
        self.listbox.delete(0, tk.END)
        files = [f for f in os.listdir(RECORDS_FOLDER) if f.endswith(".json")]
        # sort by modified time, newest first
        files = sorted(files, key=lambda n: os.path.getmtime(os.path.join(RECORDS_FOLDER, n)), reverse=True)
        for f in files:
            self.listbox.insert(tk.END, f)
        self.preview_text.delete(1.0, tk.END)
        if files:
            self.listbox.select_set(0)
            self.show_preview(files[0])

    def get_selected_file(self):
        sel = self.listbox.curselection()
        if not sel:
            messagebox.showinfo("Select", "Please select a recording first.")
            return None
        filename = self.listbox.get(sel[0])
        return os.path.join(RECORDS_FOLDER, filename)

    def play_selected(self):
        path = self.get_selected_file()
        if not path:
            return
        # Play in the same thread (blocks UI) but we disable manager controls
        self.set_controls_state("disabled")
        play_record_file(path)
        self.set_controls_state("normal")

    def delete_selected(self):
        path = self.get_selected_file()
        if not path:
            return
        confirm = messagebox.askyesno("Delete", f"Delete {os.path.basename(path)} ?")
        if not confirm:
            return
        try:
            os.remove(path)
        except Exception as e:
            messagebox.showerror("Error", f"Could not delete file: {e}")
            return
        messagebox.showinfo("Deleted", f"{os.path.basename(path)} deleted.")
        self.refresh_list()

    def rename_selected(self):
        path = self.get_selected_file()
        if not path:
            return
        base = os.path.basename(path)
        new_name = simpledialog.askstring("Rename", "Enter new name (without extension):", initialvalue=base.replace(".json",""))
        if not new_name:
            return
        safe = new_name.strip().replace(" ", "_")
        new_path = os.path.join(RECORDS_FOLDER, safe + ".json")
        try:
            os.rename(path, new_path)
        except Exception as e:
            messagebox.showerror("Error", f"Rename failed: {e}")
            return
        messagebox.showinfo("Renamed", f"{base} -> {os.path.basename(new_path)}")
        self.refresh_list()

    def show_preview(self, filename):
        path = os.path.join(RECORDS_FOLDER, filename)
        try:
            with open(path, "r") as f:
                data = json.load(f)
        except:
            self.preview_text.delete(1.0, tk.END)
            return
        # show first 10 notes
        preview = []
        for i, n in enumerate(data[:20]):
            preview.append(f"{i+1}. key={n.get('key')} time={n.get('time')}")
        self.preview_text.delete(1.0, tk.END)
        self.preview_text.insert(tk.END, "\n".join(preview))

    def set_controls_state(self, state):
        self.play_btn.config(state=state)
        self.delete_btn.config(state=state)
        self.rename_btn.config(state=state)
        self.refresh_btn.config(state=state)
        self.listbox.config(state=state)

# Update preview when selection changes
def on_manager_selection_change(event):
    widget = event.widget
    selection = widget.curselection()
    if not selection:
        return
    index = selection[0]
    filename = widget.get(index)
    # Try to find any open RecordManager instance and update preview (iterate all to be safe)
    # Simpler approach: if only one open, it is fine since each manager populates own list.
    # We do nothing extra here.

# ------------- Finalize mainloop -------------
root.mainloop()
