"""grade - weighted grade average and GPA calculator with saved terms."""
import json
import os
import sys
import tkinter as tk
from tkinter import ttk, simpledialog

NAME = "grade"
SCALE = [(93, 4.0, "A"), (90, 3.7, "A-"), (87, 3.3, "B+"), (83, 3.0, "B"), (80, 2.7, "B-"),
         (77, 2.3, "C+"), (73, 2.0, "C"), (70, 1.7, "C-"), (67, 1.3, "D+"), (60, 1.0, "D"),
         (0, 0.0, "F")]


def config_dir():
    base = os.environ.get("APPDATA") if sys.platform.startswith("win") else None
    base = base or os.path.join(os.path.expanduser("~"), ".config")
    path = os.path.join(base, NAME)
    os.makedirs(path, exist_ok=True)
    return path


def to_points(percent):
    for floor, pts, letter in SCALE:
        if percent >= floor:
            return pts, letter
    return 0.0, "F"


def parse_num(text, lo, hi, label):
    try:
        v = float(str(text).strip())
    except ValueError:
        raise ValueError("%s must be a number." % label)
    if not lo <= v <= hi:
        raise ValueError("%s must be between %g and %g." % (label, lo, hi))
    return v


def compute(courses):
    """courses: list of dicts name, score, credits. Returns (average, gpa, total_credits)."""
    total = sum(c["credits"] for c in courses)
    if total <= 0:
        return None, None, 0
    avg = sum(c["score"] * c["credits"] for c in courses) / total
    gpa = sum(to_points(c["score"])[0] * c["credits"] for c in courses) / total
    return avg, gpa, total


class App:
    def __init__(self, root):
        self.root = root
        root.title("grade")
        self.path = os.path.join(config_dir(), "terms.json")
        self.data = self.load()
        self.term = tk.StringVar(value=self.data["current"])
        self.name = tk.StringVar()
        self.score = tk.StringVar()
        self.credits = tk.StringVar(value="3")
        self.msg = tk.StringVar()
        self.result = tk.StringVar()
        self.build()
        self.refresh_terms()
        self.refresh()

    def load(self):
        data = {"current": "Term 1", "terms": {"Term 1": []}}
        try:
            with open(self.path, encoding="utf-8") as f:
                raw = json.load(f)
            terms = {}
            for k, lst in raw["terms"].items():
                terms[k] = [c for c in lst if isinstance(c.get("name"), str)
                            and isinstance(c.get("score"), (int, float))
                            and isinstance(c.get("credits"), (int, float)) and c["credits"] > 0]
            if terms:
                data["terms"] = terms
                data["current"] = raw.get("current") if raw.get("current") in terms else sorted(terms)[0]
        except (OSError, ValueError, KeyError, TypeError, AttributeError):
            pass
        return data

    def save(self):
        self.data["current"] = self.term.get()
        try:
            with open(self.path, "w", encoding="utf-8") as f:
                json.dump(self.data, f, indent=1)
        except OSError:
            self.msg.set("Could not save terms.")

    @property
    def courses(self):
        return self.data["terms"][self.term.get()]

    def build(self):
        f = ttk.Frame(self.root, padding=10)
        f.pack(fill="both", expand=True)
        top = ttk.Frame(f)
        top.pack(fill="x")
        ttk.Label(top, text="Term:").pack(side="left")
        self.combo = ttk.Combobox(top, textvariable=self.term, state="readonly", width=18)
        self.combo.pack(side="left", padx=4)
        self.combo.bind("<<ComboboxSelected>>", lambda e: (self.save(), self.refresh()))
        ttk.Button(top, text="New term (Ctrl+N)", command=self.new_term).pack(side="left")
        ttk.Button(top, text="Delete term", command=self.delete_term).pack(side="left", padx=4)
        form = ttk.Frame(f)
        form.pack(fill="x", pady=8)
        for i, (lab, var, w) in enumerate((("Course", self.name, 20), ("Score %", self.score, 7),
                                           ("Credits / weight", self.credits, 7))):
            ttk.Label(form, text=lab).grid(row=0, column=i, sticky="w")
            e = ttk.Entry(form, textvariable=var, width=w)
            e.grid(row=1, column=i, padx=2)
            if i == 0:
                self.first = e
        ttk.Button(form, text="Add (Enter)", command=self.add).grid(row=1, column=3, padx=4)
        ttk.Label(f, textvariable=self.msg, foreground="#b00020").pack(anchor="w")
        cols = ("name", "score", "credits", "letter", "points")
        self.tree = ttk.Treeview(f, columns=cols, show="headings", height=10)
        for c, w in zip(cols, (180, 70, 70, 60, 70)):
            self.tree.heading(c, text=c.capitalize())
            self.tree.column(c, width=w, anchor="w" if c == "name" else "e")
        self.tree.pack(fill="both", expand=True)
        ttk.Label(f, textvariable=self.result, font=("Helvetica", 14, "bold")).pack(anchor="w", pady=6)
        ttk.Button(f, text="Remove selected (Del)", command=self.remove).pack(anchor="w")
        r = self.root
        r.bind("<Return>", lambda e: self.add())
        r.bind("<Delete>", lambda e: self.remove() if e.widget is self.tree else None)
        r.bind("<Control-n>", lambda e: self.new_term())
        r.bind("<Command-n>", lambda e: self.new_term())
        self.first.focus_set()

    def refresh_terms(self):
        self.combo["values"] = sorted(self.data["terms"])

    def add(self):
        name = self.name.get().strip() or "Course %d" % (len(self.courses) + 1)
        try:
            score = parse_num(self.score.get(), 0, 1000, "Score")
            cr = parse_num(self.credits.get(), 0.01, 100, "Credits")
        except ValueError as exc:
            self.msg.set(str(exc))
            return
        self.courses.append({"name": name[:60], "score": score, "credits": cr})
        self.msg.set("")
        self.name.set("")
        self.score.set("")
        self.save()
        self.refresh()
        self.first.focus_set()

    def remove(self):
        for i in sorted((int(x) for x in self.tree.selection()), reverse=True):
            del self.courses[i]
        self.save()
        self.refresh()

    def new_term(self):
        name = simpledialog.askstring("New term", "Term name:", parent=self.root)
        if not name or not name.strip():
            return
        name = name.strip()[:40]
        self.data["terms"].setdefault(name, [])
        self.term.set(name)
        self.save()
        self.refresh_terms()
        self.refresh()

    def delete_term(self):
        if len(self.data["terms"]) <= 1:
            self.msg.set("Keep at least one term.")
            return
        del self.data["terms"][self.term.get()]
        self.term.set(sorted(self.data["terms"])[0])
        self.save()
        self.refresh_terms()
        self.refresh()

    def refresh(self):
        self.tree.delete(*self.tree.get_children())
        for i, c in enumerate(self.courses):
            pts, letter = to_points(c["score"])
            self.tree.insert("", "end", iid=str(i), values=(c["name"], "%.1f" % c["score"],
                                                           "%g" % c["credits"], letter, "%.1f" % pts))
        avg, gpa, total = compute(self.courses)
        if avg is None:
            self.result.set("Add a course to see your average.")
        else:
            self.result.set("Weighted average %.2f%%   GPA %.2f   (%g credits)" % (avg, gpa, total))


def main(_autoclose_ms=None):
    root = tk.Tk()
    App(root)
    if _autoclose_ms:
        root.after(_autoclose_ms, root.destroy)
    root.mainloop()


if __name__ == "__main__":
    main()
