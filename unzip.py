import tkinter as tk
from tkinter import filedialog, messagebox, scrolledtext
import zipfile
import os

def select_file():
    """Opens a file dialog to select the zip file."""
    file_path = filedialog.askopenfilename(
        title="Select the Master Zip File",
        filetypes=[("Zip Files", "*.zip")]
    )
    if file_path:
        entry_path.delete(0, tk.END)
        entry_path.insert(0, file_path)
        log_message(f"Selected file: {file_path}")

def log_message(message):
    """Adds a message to the scrolling text area."""
    text_log.config(state=tk.NORMAL) # Enable writing
    text_log.insert(tk.END, message + "\n")
    text_log.see(tk.END) # Scroll to bottom
    text_log.config(state=tk.DISABLED) # Disable writing (read-only)
    root.update() # Force the GUI to update visually

def start_extraction():
    """Main logic to handle the extraction process."""
    master_zip_path = entry_path.get()
    
    if not master_zip_path:
        messagebox.showwarning("Warning", "Please select a file first!")
        return

    if not os.path.exists(master_zip_path):
        messagebox.showerror("Error", "File does not exist.")
        return

    # Create an output directory based on the filename
    folder_name = os.path.splitext(os.path.basename(master_zip_path))[0] + "_Extracted"
    output_dir = os.path.join(os.path.dirname(master_zip_path), folder_name)

    log_message("-" * 40)
    log_message(f"Starting extraction to:\n{output_dir}")
    log_message("-" * 40)

    # 1. Extract Master Zip
    try:
        with zipfile.ZipFile(master_zip_path, 'r') as zip_ref:
            zip_ref.extractall(output_dir)
            log_message("Master ZIP extracted successfully.")
    except Exception as e:
        messagebox.showerror("Error", f"Failed to open master zip: {e}")
        return

    # 2. Walk through folders and extract nested zips
    count = 0
    for root_dir, dirs, files in os.walk(output_dir):
        for file in files:
            if file.lower().endswith(".zip"):
                file_path = os.path.join(root_dir, file)
                
                # Get the student folder name for logging clarity
                student_folder = os.path.basename(root_dir)
                log_message(f"Processing student: {student_folder}")
                
                try:
                    with zipfile.ZipFile(file_path, 'r') as inner_zip:
                        inner_zip.extractall(root_dir)
                        log_message(f"   -> Extracted inner zip: {file}")
                        count += 1
                except zipfile.BadZipFile:
                    log_message(f"   -> ERROR: {file} is corrupted.")
                except Exception as e:
                    log_message(f"   -> ERROR: {e}")

    log_message("-" * 40)
    log_message(f"Done! Processed {count} nested zip files.")
    messagebox.showinfo("Success", "Extraction Complete!")

# ==========================================
# GUI SETUP
# ==========================================

root = tk.Tk()
root.title("Student Submission Extractor")
root.geometry("600x450")

# Top Frame for selection
frame_top = tk.Frame(root, pady=10)
frame_top.pack(fill=tk.X, padx=10)

label_instr = tk.Label(frame_top, text="Select the Master Zip File containing student folders:")
label_instr.pack(anchor="w")

entry_path = tk.Entry(frame_top, width=50)
entry_path.pack(side=tk.LEFT, expand=True, fill=tk.X, padx=(0, 10))

btn_browse = tk.Button(frame_top, text="Browse...", command=select_file)
btn_browse.pack(side=tk.LEFT)

# Button to run
btn_run = tk.Button(root, text="Start Extraction", command=start_extraction, bg="#dddddd", font=("Arial", 11, "bold"))
btn_run.pack(pady=10)

# Log Area
label_log = tk.Label(root, text="Process Log:")
label_log.pack(anchor="w", padx=10)

text_log = scrolledtext.ScrolledText(root, height=15, state=tk.DISABLED)
text_log.pack(fill=tk.BOTH, expand=True, padx=10, pady=(0, 10))

# Start the App
root.mainloop()
