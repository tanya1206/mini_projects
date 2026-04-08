import tkinter as tk
from tkinter import colorchooser
import math

# ---------------- GUI ----------------
root = tk.Tk()
root.title("Mini Paint Tool - Ultimate")

# ---------------- GLOBAL VARIABLES ----------------
start = None
mode = "dda"
color = "black"
curve_points = []
last_point = None

clip_window = (100, 100, 500, 350)

# ---------------- REGION CODES ----------------
INSIDE = 0
LEFT = 1
RIGHT = 2
BOTTOM = 4
TOP = 8

def compute_code(x, y):
    xmin, ymin, xmax, ymax = clip_window
    code = INSIDE
    if x < xmin: code |= LEFT
    elif x > xmax: code |= RIGHT
    if y < ymin: code |= BOTTOM
    elif y > ymax: code |= TOP
    return code

# ---------------- CLIPPING ----------------
def cohen_sutherland(x1, y1, x2, y2):
    xmin, ymin, xmax, ymax = clip_window
    code1 = compute_code(x1, y1)
    code2 = compute_code(x2, y2)

    while True:
        if code1 == 0 and code2 == 0:
            return (x1, y1, x2, y2)
        if code1 & code2:
            return None

        code_out = code1 if code1 != 0 else code2

        if code_out & TOP:
            x = x1 + (x2-x1)*(ymax-y1)/(y2-y1)
            y = ymax
        elif code_out & BOTTOM:
            x = x1 + (x2-x1)*(ymin-y1)/(y2-y1)
            y = ymin
        elif code_out & RIGHT:
            y = y1 + (y2-y1)*(xmax-x1)/(x2-x1)
            x = xmax
        elif code_out & LEFT:
            y = y1 + (y2-y1)*(xmin-x1)/(x2-x1)
            x = xmin

        if code_out == code1:
            x1, y1 = int(x), int(y)
            code1 = compute_code(x1, y1)
        else:
            x2, y2 = int(x), int(y)
            code2 = compute_code(x2, y2)

# ---------------- ALGORITHMS ----------------
def dda(x1, y1, x2, y2):
    points = []
    dx = x2 - x1
    dy = y2 - y1

    steps = int(max(abs(dx), abs(dy)))
    if steps == 0:
        return [(x1, y1)]

    x_inc = dx / steps
    y_inc = dy / steps

    x, y = float(x1), float(y1)

    for _ in range(steps + 1):
        points.append((round(x), round(y)))
        x += x_inc
        y += y_inc

    return points


def bresenham(x1, y1, x2, y2):
    points = []
    dx = abs(x2 - x1)
    dy = abs(y2 - y1)

    x, y = x1, y1
    sx = 1 if x2 > x1 else -1
    sy = 1 if y2 > y1 else -1

    if dx > dy:
        p = 2*dy - dx
        for _ in range(dx + 1):
            points.append((x, y))
            x += sx
            if p >= 0:
                y += sy
                p += 2*(dy - dx)
            else:
                p += 2*dy
    else:
        p = 2*dx - dy
        for _ in range(dy + 1):
            points.append((x, y))
            y += sy
            if p >= 0:
                x += sx
                p += 2*(dx - dy)
            else:
                p += 2*dx

    return points


def midpoint_circle(cx, cy, r):
    points = []
    x = 0
    y = r
    p = 1 - r

    while x <= y:
        points.extend([
            (cx + x, cy + y), (cx - x, cy + y),
            (cx + x, cy - y), (cx - x, cy - y),
            (cx + y, cy + x), (cx - y, cy + x),
            (cx + y, cy - x), (cx - y, cy - x)
        ])

        x += 1
        if p < 0:
            p += 2*x + 1
        else:
            y -= 1
            p += 2*(x - y) + 1

    return points

# ---------------- BEZIER CURVE ----------------
def bezier_curve(p0, p1, p2):
    points = []
    for i in range(200):
        t = i / 199
        x = (1-t)**2 * p0[0] + 2*(1-t)*t*p1[0] + t**2*p2[0]
        y = (1-t)**2 * p0[1] + 2*(1-t)*t*p1[1] + t**2*p2[1]
        points.append((int(x), int(y)))
    return points

# ---------------- DRAW ----------------
def draw_points(points, shape):
    if shape == "circle":
        for x, y in points:
            canvas.create_oval(x, y, x+2, y+2, fill=color, outline=color)
    else:
        for i in range(len(points) - 1):
            x1, y1 = points[i]
            x2, y2 = points[i + 1]
            canvas.create_line(x1, y1, x2, y2, fill=color, width=2)

def draw_clip_window():
    xmin, ymin, xmax, ymax = clip_window
    canvas.create_rectangle(xmin, ymin, xmax, ymax, outline="red", width=2)

# ---------------- MOUSE ----------------
def on_click(event):
    global start, curve_points, last_point

    if mode == "curve":
        curve_points.append((event.x, event.y))
        if len(curve_points) == 3:
            p0, p1, p2 = curve_points
            points = bezier_curve(p0, p1, p2)
            draw_points(points, "line")
            curve_points = []
    elif mode == "free":
        last_point = (event.x, event.y)
    else:
        start = (event.x, event.y)

def on_drag(event):
    global last_point

    if mode == "free" and last_point:
        x1, y1 = last_point
        x2, y2 = event.x, event.y
        canvas.create_line(x1, y1, x2, y2, fill=color, width=3)
        last_point = (x2, y2)

def on_release(event):
    global start, last_point

    last_point = None

    if start is None:
        return

    end = (event.x, event.y)

    if mode == "clip":
        result = cohen_sutherland(start[0], start[1], end[0], end[1])
        if result:
            x1, y1, x2, y2 = result
            canvas.create_line(x1, y1, x2, y2, fill=color, width=3)

    elif mode == "circle":
        r = int(math.sqrt((end[0]-start[0])**2 + (end[1]-start[1])**2))
        points = midpoint_circle(start[0], start[1], r)
        draw_points(points, "circle")

    elif mode == "dda":
        points = dda(start[0], start[1], end[0], end[1])
        draw_points(points, "line")

    elif mode == "bresenham":
        points = bresenham(start[0], start[1], end[0], end[1])
        draw_points(points, "line")

    start = None

# ---------------- BUTTONS ----------------
def set_dda(): global mode; mode = "dda"
def set_bresenham(): global mode; mode = "bresenham"
def set_circle(): global mode; mode = "circle"
def set_clip(): global mode; mode = "clip"
def set_curve(): global mode, curve_points; mode = "curve"; curve_points = []
def set_free(): global mode; mode = "free"

def clear_canvas():
    canvas.delete("all")
    draw_clip_window()

def choose_color():
    global color
    c = colorchooser.askcolor()[1]
    if c:
        color = c

# ---------------- UI ----------------
frame = tk.Frame(root)
frame.pack()

tk.Button(frame, text="DDA", command=set_dda).pack(side="left")
tk.Button(frame, text="Bresenham", command=set_bresenham).pack(side="left")
tk.Button(frame, text="Circle", command=set_circle).pack(side="left")
tk.Button(frame, text="Curve", command=set_curve).pack(side="left")
tk.Button(frame, text="Free Draw", command=set_free).pack(side="left")
tk.Button(frame, text="Clip", command=set_clip).pack(side="left")
tk.Button(frame, text="Color", command=choose_color).pack(side="left")
tk.Button(frame, text="Clear", command=clear_canvas).pack(side="left")

canvas = tk.Canvas(root, width=600, height=400, bg="white")
canvas.pack()

canvas.bind("<Button-1>", on_click)
canvas.bind("<B1-Motion>", on_drag)
canvas.bind("<ButtonRelease-1>", on_release)

draw_clip_window()

root.mainloop()