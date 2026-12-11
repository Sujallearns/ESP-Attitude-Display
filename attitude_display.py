import tkinter as tk
import math
import serial
import time

# Create the application window.
window = tk.Tk()
window.title("Aircraft Attitude Display")
window.resizable(False, False)

WIDTH = 600
HEIGHT = 600
CENTER_X = WIDTH // 2
CENTER_Y = HEIGHT // 2
pitch = 0     
roll = 0  # Positive means right bank            # Positive means nose up, in degrees
pixels_per_degree = 4      # Our chosen display scale
horizon_y = CENTER_Y + pitch * pixels_per_degree

canvas = tk.Canvas(
    window,
    width=WIDTH,
    height=HEIGHT,
    highlightthickness=0,
)
canvas.pack()

# Temporary coordinates; update_display() will position these.
sky = canvas.create_polygon(
    0, 0, 1, 0, 1, 1, 0, 1,
    fill="#278AC4", outline=""
)

ground = canvas.create_polygon(
    0, 0, 1, 0, 1, 1, 0, 1,
    fill="#95633A", outline=""
)

horizon = canvas.create_line(
    0, 0, 1, 1,
    fill="white", width=3
)

# Fixed aircraft reference: two wings and a centre dot.
canvas.create_line(
    CENTER_X - 80, CENTER_Y,
    CENTER_X - 20, CENTER_Y,
    fill="yellow", width=5
)
canvas.create_line(
    CENTER_X + 20, CENTER_Y,
    CENTER_X + 80, CENTER_Y,
    fill="yellow", width=5
)
canvas.create_oval(
    CENTER_X - 5, CENTER_Y - 5,
    CENTER_X + 5, CENTER_Y + 5,
    fill="yellow", outline=""
)

readout = canvas.create_text(
    CENTER_X, 35,
    text=f"PITCH: {pitch}°     ROLL: 0°",
    fill="white", font=("Arial", 18, "bold")
)

canvas.create_text(
    CENTER_X, HEIGHT - 30,
    text="EDUCATIONAL SIMULATOR",
    fill="white", font=("Arial", 11)
)

# Keep the window open and respond to events.
def update_display():
    angle = math.radians(-roll)
    offset = pitch * pixels_per_degree

    def screen_point(x, y):
        # Shift the scene for pitch, then rotate it for roll.
        y += offset

        rotated_x = x * math.cos(angle) - y * math.sin(angle)
        rotated_y = x * math.sin(angle) + y * math.cos(angle)

        return CENTER_X + rotated_x, CENTER_Y + rotated_y

    # Oversized backgrounds keep the canvas covered during rotation.
    size = 2 * max(WIDTH, HEIGHT)

    sky_points = [
        (-size, -size),
        (size, -size),
        (size, 0),
        (-size, 0),
    ]

    ground_points = [
        (-size, 0),
        (size, 0),
        (size, size),
        (-size, size),
    ]

    def transform_points(points):
        coordinates = []
        for x, y in points:
            screen_x, screen_y = screen_point(x, y)
            coordinates.extend([screen_x, screen_y])
        return coordinates

    canvas.coords(sky, *transform_points(sky_points))
    canvas.coords(ground, *transform_points(ground_points))
    canvas.coords(
        horizon,
        *transform_points([(-size, 0), (size, 0)])
    )

    canvas.itemconfig(
    readout,
    text=f"PITCH: {pitch:.1f}°     ROLL: {roll:.1f}°"
)


def handle_key(event):
    global pitch, roll

    if event.keysym == "Up":
        pitch += 1
    elif event.keysym == "Down":
        pitch -= 1
    elif event.keysym == "Right":
        roll += 1
    elif event.keysym == "Left":
        roll -= 1
    elif event.keysym == "space":
        pitch = 0
        roll = 0

    pitch = max(-30, min(30, pitch))
    roll = max(-60, min(60, roll))

    update_display()


window.bind("<Up>", handle_key)
window.bind("<Down>", handle_key)
window.bind("<Right>", handle_key)
window.bind("<Left>", handle_key)
window.bind("<space>", handle_key)

# Position everything correctly before the window starts responding.
update_display()
arduino = serial.Serial("COM8", 115200, timeout=0)
serial_buffer = bytearray()
last_update = None


def read_joystick():
    global pitch, roll

    available = arduino.in_waiting
    if available:
        serial_buffer.extend(arduino.read(available))

    changed = False

    while b"\n" in serial_buffer:
        line, _, remaining = serial_buffer.partition(b"\n")
        serial_buffer[:] = remaining

        try:
            values = line.decode("ascii").strip().split(",")
            if len(values) != 2:
                continue

            measured_pitch = -float(values[0])
            measured_roll = float(values[1])

            if not (
                math.isfinite(measured_pitch)
                and math.isfinite(measured_roll)
            ):
                continue

            # Set angles directly—do not integrate them.
            # Retain the current display's demonstration limits.
            pitch = max(-30.0, min(30.0, measured_pitch))
            roll = max(-60.0, min(60.0, measured_roll))
            changed = True

        except (ValueError, UnicodeDecodeError):
            # Ignore startup messages and malformed lines.
            continue

    if changed:
        update_display()

    window.after(20, read_joystick)
def close_app():
    arduino.close()
    window.destroy()


window.protocol("WM_DELETE_WINDOW", close_app)

# Opening the serial port can reset the Uno.
# Schedule the first read after it has had time to restart.
window.after(2000, read_joystick)
window.mainloop()
