import tkinter as tk
from tkinter import filedialog, messagebox
import subprocess
import threading
import os
import sys
import platform
import time

class QueensGUI:
    def __init__(self, root):
        self.root = root
        self.root.title("QueensSolverGUI")
        self.root.geometry("600x750")

        self.process = None
        self.is_running = False
        self.is_paused = False
        self.board_labels = []
        self.color_map = {}
        self.N = 0

        self.final_board_data = []
        self.final_time_str = "0ms"
        self.final_iter_str = "0"
        self.solution_found_status = False

        self.top_frame = tk.Frame(root, pady=10)
        self.top_frame.pack()

        self.btn_load = tk.Button(self.top_frame, text="Choose the testcase (.txt)", command=self.load_file, bg="#4CAF50", fg="white", font=("Arial", 10, "bold"))
        self.btn_load.pack(side=tk.LEFT, padx=10)

        self.btn_pause = tk.Button(self.top_frame, text="Pause", command=self.toggle_pause, bg="#FF9800", fg="white", font=("Arial", 10, "bold"), state=tk.DISABLED)
        self.btn_pause.pack(side=tk.LEFT, padx=10)

        self.btn_save = tk.Button(self.top_frame, text="Save solution", command=self.save_solution, bg="#2196F3", fg="white", font=("Arial", 10, "bold"), state=tk.DISABLED)
        self.btn_save.pack(side=tk.LEFT, padx=5)

        self.lbl_status = tk.Label(self.top_frame, text="Status: Waiting for file...", font=("Arial", 10))
        self.lbl_status.pack(side=tk.LEFT, padx=10)

        self.info_frame = tk.Frame(root)
        self.info_frame.pack(pady=5)

        self.lbl_iteration = tk.Label(self.info_frame, text="Iteration: 0", font=("Consolas", 12))
        self.lbl_iteration.pack(expand=True)

        self.lbl_time = tk.Label(self.info_frame, text="Time: - ms", font=("Consolas", 12), fg="blue")
        self.lbl_time.pack()

        self.canvas_container = tk.Frame(root, bd=2, relief=tk.SUNKEN)
        self.canvas_container.pack(fill=tk.BOTH, expand=True, padx=10, pady=10)

        self.v_scroll = tk.Scrollbar(self.canvas_container, orient=tk.VERTICAL)
        self.h_scroll = tk.Scrollbar(self.canvas_container, orient=tk.HORIZONTAL)

        self.canvas = tk.Canvas(self.canvas_container, yscrollcommand=self.v_scroll.set, xscrollcommand=self.h_scroll.set)

        self.v_scroll.config(command=self.canvas.yview)
        self.h_scroll.config(command=self.canvas.xview)

        self.v_scroll.pack(side=tk.RIGHT, fill=tk.Y)
        self.h_scroll.pack(side=tk.BOTTOM, fill=tk.X)
        self.canvas.pack(side=tk.LEFT, fill=tk.BOTH, expand=True)

        self.board_frame = tk.Frame(self.canvas)
        self.canvas_window = self.canvas.create_window((0, 0), window=self.board_frame, anchor="nw")

        self.board_frame.bind("<Configure>", self.on_frame_configure)
        self.canvas.bind("<Configure>", self.on_canvas_configure)

    def on_frame_configure(self, event):
        self.canvas.configure(scrollregion=self.canvas.bbox("all"))
        self.center_board()

    def on_canvas_configure(self, event):
        self.center_board()

    def center_board(self):
        self.root.update_idletasks()
        
        canvas_width = self.canvas.winfo_width()
        canvas_height = self.canvas.winfo_height()
        
        board_width = self.board_frame.winfo_reqwidth()
        board_height = self.board_frame.winfo_reqheight()

        if board_width < canvas_width:
            x_pos = (canvas_width - board_width) // 2
        else:
            x_pos = 0

        if board_height < canvas_height:
            y_pos = (canvas_height - board_height) // 2
        else:
            y_pos = 0

        self.canvas.coords(self.canvas_window, x_pos, y_pos)
    
    def generate_colors(self, unique_chars):
        colors = ['#FF9999', '#96FF99', '#9999FF', '#FFFF99', '#FF99FF', '#99FFFF', '#FFCC99', '#CCFF99', '#CCCCCC', '#E6B8B7']
        self.color_map = {}
        for i, char in enumerate(unique_chars):
            self.color_map[char] = colors[i % len(colors)]

    def load_file(self):
        was_running = self.is_running
        was_paused = self.is_paused

        if was_running and not was_paused:
            self.toggle_pause()

        file_path = filedialog.askopenfilename(initialdir="../test", filetypes=[("Text Files", "*.txt")])
        if not file_path:
            if was_running and not was_paused:
                self.toggle_pause()
            return

        self.stop_execution()

        try:
            with open(file_path, 'r') as f:
                lines = [line.strip() for line in f.readlines() if line.strip()]
                if not lines:
                    raise ValueError("File is empty.")

                temp_N = len(lines)
                for line in lines:
                    if len(line) != temp_N:
                        raise ValueError("Board must be square (rows != cols).")

                unique_chars = set("".join(lines))
                if len(unique_chars) != temp_N:
                    raise ValueError(f"Invalid region count!\nBoard size: {temp_N}\nColors Found: {len(unique_chars)}\n(They must be equal)")

                self.N = temp_N
                self.generate_colors(sorted(list(unique_chars)))

            self.lbl_status.config(text=f"File Loaded: {os.path.basename(file_path)}")
            self.lbl_time.config(text="Time: - ms")
            self.create_board_grid()

            self.btn_pause.config(state=tk.NORMAL, text="Pause", bg="#FF9800")
            self.start_solver_thread(file_path)

        except Exception as e:
            messagebox.showerror("Invalid testcase", str(e))
            self.lbl_status.config(text="Status: Error loading file", fg="red")
        
        self.btn_save.config(state=tk.DISABLED)

    def create_board_grid(self):
        for widget in self.board_frame.winfo_children():
            widget.destroy()

        self.board_labels = []
        cell_size = 30

        font_size = 10 if self.N < 20 else 8
        cell_width = 4 if self.N < 20 else 2

        for r in range(self.N):
            row_labels = []
            for c in range(self.N):
                lbl = tk.Label(self.board_frame, text=".", width=cell_width, height=1, relief="ridge", borderwidth=1, font=("Arial", font_size))
                lbl.grid(row=r, column=c, sticky="nsew")
                row_labels.append(lbl)
            self.board_labels.append(row_labels)

    def start_solver_thread(self, file_path):
        if self.is_running:
            return

        self.is_running = True
        thread = threading.Thread(target=self.run_cpp_solver, args=(file_path,))
        thread.daemon = True
        thread.start()

    def run_cpp_solver(self, file_path):
        script_dir = os.path.dirname(os.path.abspath(__file__))
        exe_name = "solver.exe" if platform.system() == "Windows" else "solver"
        exe_path = os.path.abspath(os.path.join(script_dir, "..", "bin", exe_name))

        if not os.path.exists(exe_path):
            messagebox.showerror("Error", f"Executable file can't be found at: {exe_path}")
            self.is_running = False
            return

        try:
            self.process = subprocess.Popen(
                [exe_path],
                stdin=subprocess.PIPE,
                stdout=subprocess.PIPE,
                stderr=subprocess.PIPE,
                text=True,
                bufsize=1
            )

            self.process.stdin.write(file_path + "\n")
            self.process.stdin.flush()

            buffer_board = []
            
            while True:
                while self.is_paused and self.is_running:
                    time.sleep(0.1)
                    if not self.is_running:
                        break
                
                if not self.is_running or self.process is None:
                    break

                line = self.process.stdout.readline()
                if not line:
                    if self.process is not None or self.process.poll() is not None:
                        break

                line = line.strip()

                if "FRAME_START" in line:
                    buffer_board = []
                    continue

                if "Iteration:" in line:
                    self.root.after(0, lambda t=line: self.lbl_iteration.config(text=t))
                    self.final_iter_str = line.replace("Iteration:", "").strip()

                if "Search time:" in line:
                    self.root.after(0, lambda t=line: self.lbl_time.config(text=t))
                    self.final_time_str = line.replace("Search time:", "").strip()

                clean_line = line.replace(" ", "")
                
                if len(clean_line) == self.N and all(c.isalnum() or c == '#' for c in clean_line):
                    buffer_board.append(clean_line)

                    if len(buffer_board) == self.N:
                        full_board = list(buffer_board)
                        self.root.after(0, lambda b=full_board: self.update_gui_board(b))
                        self.final_board_data = full_board
                        buffer_board = []

                if "Final Result" in line:
                    self.solution_found_status = True
                    self.root.after(0, lambda: self.lbl_status.config(text="Status: Solution found!", fg="green"))
                    self.root.after(0, lambda: self.btn_pause.config(state=tk.DISABLED))
                    self.root.after(0, lambda: self.btn_save.config(state=tk.NORMAL))
                    buffer_board = []
                elif "No solution" in line: 
                    self.solution_found_status = False
                    self.root.after(0, lambda: self.lbl_status.config(text="Status: Solution not found", fg="red"))
                    self.root.after(0, lambda: self.btn_pause.config(state=tk.DISABLED))
                    self.root.after(0, lambda: self.btn_save.config(state=tk.NORMAL))


        except Exception as e:
            if self.is_running:
                print(f"Error running solver: {e}")
                self.root.after(0, lambda err=str(e): messagebox.showerror("Error", f"Failed to run the solver.\nError message: {err}"))
            pass
        finally:
            self.is_running = False
            self.root.after(0, lambda: self.btn_pause.config(state=tk.DISABLED))

    def update_gui_board(self, board_data):
        try:
            for r in range(self.N):
                line = board_data[r]
                for c in range(self.N):
                    char = line[c]
                    lbl = self.board_labels[r][c]

                    if char == '#':
                        lbl.config(text="♛", bg="black", fg="gold", font=("Arial", 14, "bold"))    
                    else:
                        color = self.color_map.get(char, "white")
                        lbl.config(text=char, bg=color, fg="black", font=("Arial", 10))
        
        except:
            pass

    def stop_execution(self):
        self.is_running = False
        self.is_paused = False

        if self.process:
            try:
                self.process.terminate()
                self.process = None
            except Exception:
                pass

        self.btn_pause.config(text="Pause", bg="#FF9800", state=tk.DISABLED)

    def toggle_pause(self):
        if not self.is_running:
            return
        
        self.is_paused = not self.is_paused

        if self.is_paused:
            self.btn_pause.config(text="Resume", bg="#2196F3")
            self.lbl_status.config(text="Status: paused", fg="orange")
        else:
            self.btn_pause.config(text="Pause", bg="#FF9800")
            self.lbl_status.config(text="Status: running...", fg="black")

    def save_solution(self):
        file_path = filedialog.asksaveasfilename(defaultextension=".txt", filetypes=[("Text Files", "*.txt")])
        if not file_path:
            return

        try:
            with open(file_path, "w") as f:
                f.write("=== Queens Solution ===\n")

                if self.solution_found_status:
                    f.write("Status: solution found\n\n")
                    f.write("Board Configuration:\n")

                    for row_str in self.final_board_data:
                        formatted_row = "".join(list(row_str))
                        f.write(formatted_row + "\n")
                else:
                    f.write("Status: no solution found\n")

                f.write("Search statistics:\n")
                f.write(f"Iterations: {self.final_iter_str}\n")
                f.write(f"Search time: {self.final_time_str}\n")
            messagebox.showinfo("Success", f"File saved to:\n{os.path.basename(file_path)}")
            
        except Exception as e:
            messagebox.showerror("Error", f"Failed to save file: {str(e)}")

if __name__ == "__main__":
    root = tk.Tk()
    app = QueensGUI(root)
    root.mainloop()
