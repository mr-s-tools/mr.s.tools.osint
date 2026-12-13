import json, queue, re, threading, webbrowser
from pathlib import Path
import tkinter as tk
from tkinter import ttk, filedialog, messagebox

from . import consent, email as email_mod, domain as domain_mod, phone as phone_mod
from . import username as username_mod, report
from .sites import SITES

BG, PANEL, FG, GREEN, MUTED = "#000000", "#0d160f", "#c8f5d0", "#39ff6a", "#6f8a75"
FONT = ("Consolas", 11)
ASSETS = Path(__file__).parent / "assets"
MODES = {"username": "Handle", "email": "Email address",
         "phone": "Phone number with country code (+964…)", "domain": "Domain"}


class App(tk.Tk):
    def __init__(self):
        super().__init__()
        self.title("Mr.S Intelligence")
        self.geometry("900x600")
        self.minsize(700, 450)
        self.configure(bg=BG)
        self.q, self.payload, self.busy = queue.Queue(), None, False
        self.mode = tk.StringVar(value="username")
        self.extra = tk.BooleanVar()

        st = ttk.Style(self)
        st.theme_use("clam")
        st.configure("Treeview", background=PANEL, fieldbackground=PANEL, foreground=FG,
                     font=FONT, rowheight=26, borderwidth=0)
        st.configure("Treeview.Heading", background=BG, foreground=GREEN, font=FONT)
        st.map("Treeview", background=[("selected", "#1f5c30")])
        st.configure("TProgressbar", background=GREEN, troughcolor=PANEL, borderwidth=0)

        self.icon = tk.PhotoImage(file=ASSETS / "icon.png")
        self.iconphoto(True, self.icon)
        self.logo = tk.PhotoImage(file=ASSETS / "header.png")
        head = tk.Frame(self, bg=BG)
        head.pack(fill="x", padx=16, pady=(14, 10))
        tk.Label(head, image=self.logo, bg=BG, bd=0).pack(side="left")
        self._label(head, ">_ intelligence", GREEN, ("Consolas", 18)).pack(side="left", padx=14)

        tabs = tk.Frame(self, bg=BG)
        tabs.pack(fill="x", padx=16)
        for m in MODES:
            tk.Radiobutton(tabs, text=m, value=m, variable=self.mode, command=self.switch,
                           indicatoron=False, bg=PANEL, fg=FG, selectcolor="#1f5c30",
                           activebackground="#1f5c30", activeforeground=GREEN,
                           font=FONT, bd=0, padx=18, pady=6).pack(side="left", padx=(0, 4))

        self.hint = self._label(self, "", MUTED)
        self.hint.pack(anchor="w", padx=16, pady=(10, 2))
        row = tk.Frame(self, bg=BG)
        row.pack(fill="x", padx=16)
        self.entry = tk.Entry(row, bg=PANEL, fg=GREEN, insertbackground=GREEN, font=("Consolas", 14),
                              relief="flat", highlightthickness=1, highlightcolor=GREEN,
                              highlightbackground=PANEL)
        self.entry.pack(side="left", fill="x", expand=True, ipady=6)
        self.entry.bind("<Return>", lambda _: self.run())
        self.run_btn = self._button(row, "Run lookup", self.run)
        self.run_btn.pack(side="left", padx=(8, 0))

        self.check = tk.Checkbutton(self, variable=self.extra, bg=BG, fg=FG, selectcolor=PANEL,
                                    activebackground=BG, activeforeground=GREEN, font=FONT)
        self.check.pack(anchor="w", padx=12)

        bottom = tk.Frame(self, bg=BG)
        bottom.pack(side="bottom", fill="x", padx=16, pady=10)
        self.status = self._label(bottom, "Ready", MUTED)
        self.status.pack(side="left")
        self._button(bottom, "Save report", self.save).pack(side="right")
        self.bar = ttk.Progressbar(self, maximum=len(SITES))
        self.bar.pack(side="bottom", fill="x", padx=16)

        body = tk.Frame(self, bg=PANEL)
        body.pack(fill="both", expand=True, padx=16, pady=8)
        self.tree = ttk.Treeview(body, columns=("site", "status", "url"), show="headings")
        for c, w in (("site", 160), ("status", 110), ("url", 500)):
            self.tree.heading(c, text=c)
            self.tree.column(c, width=w, stretch=c == "url")
        self.tree.tag_configure("found", foreground=GREEN)
        self.tree.tag_configure("blocked", foreground="#ffd84d")
        self.tree.tag_configure("error", foreground="#ff6b6b")
        self.tree.bind("<Double-1>", self.open_link)
        self.text = tk.Text(body, bg=PANEL, fg=FG, font=FONT, relief="flat", state="disabled")
        self.switch()
        self.after(100, self.poll)

    def _label(self, parent, text, color, font=FONT):
        return tk.Label(parent, text=text, bg=BG, fg=color, font=font)

    def _button(self, parent, text, cmd):
        return tk.Button(parent, text=text, command=cmd, bg=GREEN, fg=BG, font=FONT,
                         activebackground=FG, relief="flat", padx=14)

    def switch(self):
        m = self.mode.get()
        self.hint.config(text=MODES[m])
        label = {"username": "Show not-found sites", "email": "Also check the mail domain"}.get(m)
        self.extra.set(False)
        self.check.config(text=label or "", state="normal" if label else "disabled")

    def show(self, widget):
        self.tree.pack_forget()
        self.text.pack_forget()
        widget.pack(fill="both", expand=True)

    def run(self):
        target = self.entry.get().strip()
        if self.busy or not target:
            return
        self.busy = True
        self.run_btn.config(state="disabled")
        self.bar["value"] = 0
        self.status.config(text="Working…")
        threading.Thread(target=self.work, args=(self.mode.get(), target, self.extra.get()), daemon=True).start()

    def work(self, mode, target, extra):
        # runs off the UI thread: only talk to the window through the queue
        try:
            if mode == "username":
                data = username_mod.scan(target, progress=lambda _: self.q.put(("step", None)))
            elif mode == "email":
                data = email_mod.run(target, deep=extra)
            elif mode == "phone":
                data = phone_mod.run(target)
            else:
                data = domain_mod.run(target)
            self.q.put(("done", (mode, data, extra)))
        except Exception as e:
            self.q.put(("fail", str(e)))

    def poll(self):
        while not self.q.empty():
            kind, value = self.q.get()
            if kind == "step":
                self.bar["value"] += 1
                continue
            self.busy = False
            self.run_btn.config(state="normal")
            if kind == "fail":
                self.status.config(text=f"Lookup failed: {value}")
                continue
            mode, data, extra = value
            self.payload = {mode: data}
            self.bar["value"] = len(SITES)
            if mode == "username":
                self.tree.delete(*self.tree.get_children())
                for r in data:
                    if extra or r["status"] != "not_found":
                        self.tree.insert("", "end", values=(r["site"], r["status"], r["url"]), tags=(r["status"],))
                self.show(self.tree)
                hits = sum(r["status"] == "found" for r in data)
                self.status.config(text=f"{hits} found of {len(data)}. Double-click a row to open it.")
            else:
                self.text.config(state="normal")
                self.text.delete("1.0", "end")
                self.text.insert("1.0", json.dumps(data, indent=2, default=str, ensure_ascii=False))
                self.text.config(state="disabled")
                self.show(self.text)
                self.status.config(text="Done")
        self.after(100, self.poll)

    def open_link(self, event):
        row = self.tree.identify_row(event.y)
        if row:
            webbrowser.open(self.tree.item(row, "values")[2])

    def save(self):
        if not self.payload:
            self.status.config(text="Run a lookup first, then save.")
            return
        path = filedialog.asksaveasfilename(defaultextension=".html",
                                            filetypes=[("HTML", "*.html"), ("JSON", "*.json")])
        if not path:
            return
        try:
            (report.write_json if path.lower().endswith(".json") else report.write_html)(path, self.payload)
            self.status.config(text=f"Saved {path}")
        except OSError as e:
            self.status.config(text=f"Could not save: {e}")


def main():
    app = App()
    if not consent.already_accepted():
        terms = re.sub(r"\[/?\w*\]", "", consent.AGREEMENT_TEXT).split("Type I AGREE")[0]
        if not messagebox.askyesno("Ethical use agreement", terms + "Do you agree?"):
            app.destroy()
            return
        consent.record_acceptance()
    app.mainloop()
