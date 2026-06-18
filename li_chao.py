
import tkinter as tk
from tkinter import messagebox
from dataclasses import dataclass
import re

from matplotlib.figure import Figure
from matplotlib.backends.backend_tkagg import FigureCanvasTkAgg


@dataclass
class Line:

    a: float
    b: float

    def value(self, x):

        return self.a * x + self.b


@dataclass
class Node:

    left_x: float
    right_x: float

    line: Line = None

    left = None
    right = None


class LiChaoTree:

    def __init__(self, left_x, right_x):

        self.root = Node(left_x, right_x)

        self.lines = []

    def insert(self, line):

        self.lines.append(line)

        self._insert(self.root, line)

    def _insert(self, node, new_line):

        l = node.left_x
        r = node.right_x
        mid = (l + r) / 2

        if node.line is None:

            node.line = new_line

            return

        low = node.line
        high = new_line

        if low.value(mid) > high.value(mid):

            low, high = high, low

        node.line = low

        if r - l < 0.0001:

            return

        if low.value(l) > high.value(l):

            if node.left is None:

                node.left = Node(l, mid)

            self._insert(node.left, high)

        elif low.value(r) > high.value(r):

            if node.right is None:

                node.right = Node(mid, r)

            self._insert(node.right, high)

    def query(self, x):

        return self._query(self.root, x)

    def _query(self, node, x):

        if node is None:

            return float("inf")

        ans = float("inf")

        if node.line is not None:

            ans = node.line.value(x)

        mid = (node.left_x + node.right_x) / 2

        if x <= mid:

            ans = min(ans, self._query(node.left, x))

        else:

            ans = min(ans, self._query(node.right, x))

        return ans

    def query_line(self, x):

        return self._query_line(self.root, x, None)

    def _query_line(self, node, x, best):

        if node is None:

            return best

        if node.line is not None:

            if best is None:

                best = node.line

            elif node.line.value(x) < best.value(x):

                best = node.line

        mid = (node.left_x + node.right_x) / 2

        if x <= mid:

            return self._query_line(node.left, x, best)

        return self._query_line(node.right, x, best)


def parse_line(text):

    text = text.replace(" ", "")

    pattern = r"^([+-]?\d*\.?\d*)x([+-]?\d*\.?\d*)?$"

    match = re.match(pattern, text)

    if match is None:

        raise ValueError

    a = match.group(1)

    b = match.group(2)

    if a == "" or a == "+":

        a = 1

    elif a == "-":

        a = -1

    else:

        a = float(a)

    if b is None or b == "":

        b = 0

    else:

        b = float(b)

    return Line(a, b)


class Graph(tk.Frame):

    def __init__(self, master):

        super().__init__(master)

        self.mouse_x = 0

        self.figure = Figure(figsize=(8, 6))

        self.ax = self.figure.add_subplot(111)

        self.canvas = FigureCanvasTkAgg(
            self.figure,
            master=self
        )

        self.canvas.get_tk_widget().pack(
            fill="both",
            expand=True
        )

        self.clear()

    def clear(self):

        self.ax.clear()

        self.ax.set_xlim(-100, 100)

        self.ax.set_ylim(-100, 100)

        self.ax.grid(True)

        self.ax.axhline(
            0,
            color="black"
        )

        self.ax.axvline(
            0,
            color="black"
        )

    def draw_gray(self, line):

        xs = []
        ys = []

        x = -100

        while x <= 100:

            xs.append(x)
            ys.append(line.value(x))

            x += 1

        self.ax.plot(
            xs,
            ys,
            color="gray",
            linewidth=1
        )

    def draw_red(self, line):

        xs = []
        ys = []

        x = -100

        while x <= 100:

            xs.append(x)
            ys.append(line.value(x))

            x += 1

        self.ax.plot(
            xs,
            ys,
            color="red",
            linewidth=3
        )

    def update_canvas(self):

        self.canvas.draw()

    def screen_to_x(self, px):

        left, right = self.ax.get_xlim()

        width = self.canvas.get_tk_widget().winfo_width()

        if width == 0:

            return 0

        return left + px * (right - left) / width


tree = LiChaoTree(-100, 100)


root = tk.Tk()

root.title("Li Chao Tree Visualizer")

root.geometry("1200x800")


top = tk.Frame(root)

top.pack(fill="x", pady=10)


label = tk.Label(
    top,
    text="y = ",
    font=("Arial", 15)
)

label.pack(side="left", padx=5)


entry = tk.Entry(
    top,
    font=("Arial", 15),
    width=20
)

entry.pack(side="left")


graph = Graph(root)

graph.pack(
    fill="both",
    expand=True
)


status = tk.Label(
    root,
    text="Ready",
    font=("Arial", 12)
)

status.pack(fill="x")


def refresh():

    graph.clear()

    for line in tree.lines:

        graph.draw_gray(line)

    x = graph.mouse_x

    best = tree.query_line(x)

    if best is not None:

        graph.draw_red(best)

        status.config(
            text=f"x = {x:.2f}    minimum = {best.value(x):.2f}"
        )

    else:

        status.config(
            text="No Line"
        )

    graph.update_canvas()


def add_line():

    text = entry.get()

    if text == "":

        return

    try:

        line = parse_line(text)

        tree.insert(line)

        entry.delete(0, tk.END)

        refresh()

    except:

        messagebox.showerror(
            "Error",
            "예시\n2x+3\n-x+4\n0.5x-2"
        )


add_button = tk.Button(
    top,
    text="Add",
    command=add_line,
    font=("Arial", 13)
)

add_button.pack(
    side="left",
    padx=10
)


def clear_all():

    tree.lines.clear()

    tree.root = Node(-100, 100)

    graph.clear()

    graph.update_canvas()

    status.config(
        text="Ready"
    )


clear_button = tk.Button(
    top,
    text="Clear",
    command=clear_all,
    font=("Arial", 13)
)

clear_button.pack(
    side="left",
    padx=10
)


def mouse_move(event):

    graph.mouse_x = graph.screen_to_x(event.x)

    refresh()


graph.canvas.mpl_connect(
    "motion_notify_event",
    mouse_move
)


refresh()

root.mainloop()


