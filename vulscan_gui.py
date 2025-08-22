import os
import sys
import threading
import subprocess
import shlex
import shutil
import time
from typing import Optional, List

try:
    import tkinter as tk
    from tkinter import ttk, filedialog, messagebox
except Exception as exc:
    print("Tkinter is required to run this GUI. On Windows, it ships with Python. Error:", exc)
    sys.exit(1)


class VulscanGUI(tk.Tk):
    def __init__(self) -> None:
        super().__init__()
        self.title("Vulscan Nmap Launcher")
        self.geometry("980x700")

        self.script_dir = os.path.abspath(os.path.dirname(__file__))
        self.vulscan_dir = os.path.join(self.script_dir, "vulscan")
        self.vulscan_nse = os.path.join(self.vulscan_dir, "vulscan.nse")

        self.nmap_path_var = tk.StringVar()
        self.target_var = tk.StringVar()
        self.custom_args_var = tk.StringVar()
        self.output_file_var = tk.StringVar()
        self.script_args_preview_var = tk.StringVar()

        self.use_disable_version_detection = tk.BooleanVar(value=False)
        self.use_show_all_matches = tk.BooleanVar(value=False)
        self.use_interactive_mode = tk.BooleanVar(value=False)
        self.include_sV = tk.BooleanVar(value=True)

        self.db_choice_var = tk.StringVar()

        self.process: Optional[subprocess.Popen] = None
        self.reader_thread: Optional[threading.Thread] = None
        self.stop_reading = threading.Event()

        self._ensure_environment()
        self._build_ui()
        self._refresh_script_args_preview()

    def _ensure_environment(self) -> None:
        if not os.path.isdir(self.vulscan_dir):
            messagebox.showerror(
                "Vulscan not found",
                f"Expected directory not found: {self.vulscan_dir}\nPlease place this GUI in the root folder that contains the 'vulscan' directory.")
        if not os.path.isfile(self.vulscan_nse):
            messagebox.showerror(
                "vulscan.nse missing",
                f"Expected file not found: {self.vulscan_nse}\nPlease ensure the vulscan script exists.")

        # Try to find nmap in PATH
        nmap_in_path = shutil.which("nmap")
        if nmap_in_path:
            self.nmap_path_var.set(nmap_in_path)
        else:
            self.nmap_path_var.set("")

        # Prepare DB list
        self.db_files = [
            f for f in sorted(os.listdir(self.vulscan_dir))
            if f.lower().endswith(".csv")
        ]
        # Default DB selection: All
        self.db_choice_var.set("All (use all databases)")

    def _build_ui(self) -> None:
        outer = ttk.Frame(self)
        outer.pack(fill=tk.BOTH, expand=True, padx=12, pady=10)

        # Nmap path row
        row0 = ttk.Frame(outer)
        row0.pack(fill=tk.X, pady=(0, 8))
        ttk.Label(row0, text="Nmap path (blank = use PATH):").pack(side=tk.LEFT)
        nmap_entry = ttk.Entry(row0, textvariable=self.nmap_path_var)
        nmap_entry.pack(side=tk.LEFT, fill=tk.X, expand=True, padx=8)
        ttk.Button(row0, text="Browse...", command=self._browse_nmap).pack(side=tk.LEFT)

        # Target row
        row1 = ttk.Frame(outer)
        row1.pack(fill=tk.X, pady=(0, 8))
        ttk.Label(row1, text="Target (host, IP or CIDR):").pack(side=tk.LEFT)
        target_entry = ttk.Entry(row1, textvariable=self.target_var)
        target_entry.pack(side=tk.LEFT, fill=tk.X, expand=True, padx=8)

        # DB selection row
        row2 = ttk.Frame(outer)
        row2.pack(fill=tk.X, pady=(0, 8))
        ttk.Label(row2, text="Vulscan database:").pack(side=tk.LEFT)
        db_values = ["All (use all databases)"] + self.db_files
        db_combo = ttk.Combobox(row2, textvariable=self.db_choice_var, values=db_values, state="readonly")
        db_combo.pack(side=tk.LEFT, padx=8)

        # Options row
        row3 = ttk.Frame(outer)
        row3.pack(fill=tk.X, pady=(0, 8))
        ttk.Label(row3, text="Options:").pack(side=tk.LEFT)
        ttk.Checkbutton(row3, text="Include -sV (service/version detection)", variable=self.include_sV, command=self._refresh_script_args_preview).pack(side=tk.LEFT, padx=8)
        ttk.Checkbutton(row3, text="Disable vulscan version detection (vulscanversiondetection=0)", variable=self.use_disable_version_detection, command=self._refresh_script_args_preview).pack(side=tk.LEFT, padx=8)
        ttk.Checkbutton(row3, text="Show all matches (vulscanshowall=1)", variable=self.use_show_all_matches, command=self._refresh_script_args_preview).pack(side=tk.LEFT, padx=8)
        ttk.Checkbutton(row3, text="Interactive mode (vulscaninteractive=1)", variable=self.use_interactive_mode, command=self._refresh_script_args_preview).pack(side=tk.LEFT, padx=8)

        # Custom args
        row4 = ttk.Frame(outer)
        row4.pack(fill=tk.X, pady=(0, 8))
        ttk.Label(row4, text="Additional Nmap args:").pack(side=tk.LEFT)
        custom_entry = ttk.Entry(row4, textvariable=self.custom_args_var)
        custom_entry.pack(side=tk.LEFT, fill=tk.X, expand=True, padx=8)

        # Output file
        row5 = ttk.Frame(outer)
        row5.pack(fill=tk.X, pady=(0, 8))
        ttk.Label(row5, text="Save output to file (optional):").pack(side=tk.LEFT)
        output_entry = ttk.Entry(row5, textvariable=self.output_file_var)
        output_entry.pack(side=tk.LEFT, fill=tk.X, expand=True, padx=8)
        ttk.Button(row5, text="Browse...", command=self._browse_output).pack(side=tk.LEFT)

        # Command preview
        row6 = ttk.Frame(outer)
        row6.pack(fill=tk.X, pady=(0, 8))
        ttk.Label(row6, text="Script args preview:").pack(side=tk.LEFT)
        preview_entry = ttk.Entry(row6, textvariable=self.script_args_preview_var, state="readonly")
        preview_entry.pack(side=tk.LEFT, fill=tk.X, expand=True, padx=8)

        # Buttons
        row7 = ttk.Frame(outer)
        row7.pack(fill=tk.X, pady=(0, 8))
        self.run_btn = ttk.Button(row7, text="Run Scan", command=self._on_run)
        self.run_btn.pack(side=tk.LEFT)
        self.stop_btn = ttk.Button(row7, text="Stop", command=self._on_stop, state=tk.DISABLED)
        self.stop_btn.pack(side=tk.LEFT, padx=8)

        # Output text area
        text_frame = ttk.Frame(outer)
        text_frame.pack(fill=tk.BOTH, expand=True)
        self.output_text = tk.Text(text_frame, wrap=tk.NONE, height=24)
        self.output_text.pack(side=tk.LEFT, fill=tk.BOTH, expand=True)
        yscroll = ttk.Scrollbar(text_frame, orient=tk.VERTICAL, command=self.output_text.yview)
        yscroll.pack(side=tk.RIGHT, fill=tk.Y)
        self.output_text.configure(yscrollcommand=yscroll.set)

        # Status bar
        self.status_var = tk.StringVar(value="Ready")
        status_bar = ttk.Label(self, textvariable=self.status_var, relief=tk.SUNKEN, anchor=tk.W)
        status_bar.pack(side=tk.BOTTOM, fill=tk.X)

    def _browse_nmap(self) -> None:
        initial = os.path.dirname(self.nmap_path_var.get()) if self.nmap_path_var.get() else os.getcwd()
        filetypes = [("Nmap executable", "nmap.exe"), ("All files", "*.*")]
        chosen = filedialog.askopenfilename(title="Select nmap.exe", initialdir=initial, filetypes=filetypes)
        if chosen:
            self.nmap_path_var.set(chosen)

    def _browse_output(self) -> None:
        initial = os.path.dirname(self.output_file_var.get()) if self.output_file_var.get() else os.getcwd()
        chosen = filedialog.asksaveasfilename(title="Save output to...", defaultextension=".txt", initialdir=initial)
        if chosen:
            self.output_file_var.set(chosen)

    def _collect_script_args(self) -> List[str]:
        args: List[str] = []
        # Database selection
        db_choice = self.db_choice_var.get().strip()
        if db_choice and not db_choice.lower().startswith("all "):
            db_path = os.path.join(self.vulscan_dir, db_choice)
            # Quote the DB path inside script-args to handle spaces
            args.append(f"vulscandb=\"{db_path}\"")
        if self.use_disable_version_detection.get():
            args.append("vulscanversiondetection=0")
        if self.use_show_all_matches.get():
            args.append("vulscanshowall=1")
        if self.use_interactive_mode.get():
            args.append("vulscaninteractive=1")
        return args

    def _refresh_script_args_preview(self) -> None:
        self.script_args_preview_var.set(
            ", ".join(self._collect_script_args()) or "(none)"
        )

    def _build_command(self) -> List[str]:
        # Determine nmap binary
        nmap_binary = self.nmap_path_var.get().strip() or shutil.which("nmap") or "nmap"

        cmd: list[str] = [nmap_binary]
        if self.include_sV.get():
            cmd.append("-sV")

        # Always include the vulscan script
        cmd.extend(["--script", self.vulscan_nse])

        # Script args
        script_args = self._collect_script_args()
        if script_args:
            cmd.extend(["--script-args", ",".join(script_args)])

        # Additional custom args
        extra = self.custom_args_var.get().strip()
        if extra:
            try:
                # On Windows, use posix=False for correct splitting of quotes
                extra_parts = shlex.split(extra, posix=os.name != "nt")
            except Exception:
                extra_parts = extra.split()
            cmd.extend(extra_parts)

        # Target
        target = self.target_var.get().strip()
        if target:
            cmd.append(target)

        # Output
        out_path = self.output_file_var.get().strip()
        if out_path:
            # Save normal output
            cmd.extend(["-oN", out_path])

        return cmd

    def _append_output(self, text: str) -> None:
        self.output_text.configure(state=tk.NORMAL)
        self.output_text.insert(tk.END, text)
        self.output_text.see(tk.END)
        self.output_text.configure(state=tk.NORMAL)

    def _on_run(self) -> None:
        if self.process is not None:
            messagebox.showwarning("Scan running", "A scan is already running. Stop it before starting a new one.")
            return
        if not self.target_var.get().strip():
            messagebox.showwarning("Missing target", "Please enter a target (host, IP or CIDR).")
            return

        cmd = self._build_command()
        self.output_text.delete("1.0", tk.END)
        self._append_output("Command: \n  " + self._format_command_for_display(cmd) + "\n\n")
        self.status_var.set("Running scan...")
        self.run_btn.configure(state=tk.DISABLED)
        self.stop_btn.configure(state=tk.NORMAL)

        # Launch subprocess
        try:
            # Use text mode with UTF-8; replace undecodable chars
            self.process = subprocess.Popen(
                cmd,
                stdout=subprocess.PIPE,
                stderr=subprocess.STDOUT,
                text=True,
                encoding="utf-8",
                errors="replace",
                shell=False,
            )
        except FileNotFoundError:
            messagebox.showerror("nmap not found", "Nmap executable was not found. Please install Nmap and/or set the correct path above.")
            self.status_var.set("Error: nmap not found")
            self.run_btn.configure(state=tk.NORMAL)
            self.stop_btn.configure(state=tk.DISABLED)
            self.process = None
            return
        except Exception as exc:
            messagebox.showerror("Failed to start", f"Could not start the scan. Error:\n{exc}")
            self.status_var.set("Error starting scan")
            self.run_btn.configure(state=tk.NORMAL)
            self.stop_btn.configure(state=tk.DISABLED)
            self.process = None
            return

        self.stop_reading.clear()
        self.reader_thread = threading.Thread(target=self._reader_loop, daemon=True)
        self.reader_thread.start()

    def _reader_loop(self) -> None:
        assert self.process is not None
        pipe = self.process.stdout
        if pipe is None:
            return
        try:
            for line in iter(pipe.readline, ''):
                if self.stop_reading.is_set():
                    break
                self._append_output(line)
        finally:
            pipe.close()

        # Wait for process to end
        rc = None
        try:
            rc = self.process.wait(timeout=1)
        except Exception:
            pass
        self.after(0, self._on_process_done, rc)

    def _on_process_done(self, return_code: Optional[int]) -> None:
        self.process = None
        self.reader_thread = None
        self.stop_reading.clear()
        if return_code is None:
            self.status_var.set("Scan finished")
        else:
            self.status_var.set(f"Scan finished (exit code {return_code})")
        self.run_btn.configure(state=tk.NORMAL)
        self.stop_btn.configure(state=tk.DISABLED)

    def _on_stop(self) -> None:
        if self.process is None:
            return
        self.status_var.set("Stopping scan...")
        self.stop_reading.set()
        try:
            self.process.terminate()
            # Give it a moment, then kill if needed
            for _ in range(10):
                if self.process.poll() is not None:
                    break
                time.sleep(0.1)
            if self.process.poll() is None:
                self.process.kill()
        except Exception:
            pass
        finally:
            self._append_output("\n[Stopped]\n")
            self._on_process_done(self.process.returncode if self.process else None)

    @staticmethod
    def _format_command_for_display(cmd: List[str]) -> str:
        def quote(part: str) -> str:
            if any(ch.isspace() for ch in part) or any(ch in part for ch in '"\''):
                # Prefer double quotes, escape embedded quotes
                return '"' + part.replace('"', '\\"') + '"'
            return part
        return " ".join(quote(p) for p in cmd)


def main() -> None:
    app = VulscanGUI()
    app.mainloop()


if __name__ == "__main__":
    main()


