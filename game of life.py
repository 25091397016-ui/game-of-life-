import tkinter as tk
import random
import time

# ─── Konfigurasi ───────────────────────────────────────────────────────────────
ROWS, COLS = 60, 100
CELL_SIZE  = 10
INTERVAL   = 100          # ms antar generasi
COLOR_ALIVE = "#00FF88"
COLOR_DEAD  = "#1a1a2e"
COLOR_GRID  = "#16213e"
COLOR_BG    = "#0f3460"
COLOR_BTN   = "#e94560"

# ─── State ─────────────────────────────────────────────────────────────────────
grid      = [[0]*COLS for _ in range(ROWS)]
running   = False
gen_count = 0
after_id  = None

# ─── Fungsi Utama ───────────────────────────────────────────────────────────────
def make_empty():
    return [[0]*COLS for _ in range(ROWS)]

def random_grid(density=0.3):
    return [[1 if random.random() < density else 0 for _ in range(COLS)] for _ in range(ROWS)]

def next_generation(g):
    new = make_empty()
    for r in range(ROWS):
        for c in range(COLS):
            live = sum(
                g[(r+dr) % ROWS][(c+dc) % COLS]
                for dr in (-1,0,1) for dc in (-1,0,1)
                if (dr,dc) != (0,0)
            )
            if g[r][c]:
                new[r][c] = 1 if live in (2,3) else 0
            else:
                new[r][c] = 1 if live == 3 else 0
    return new

def draw():
    canvas.delete("all")
    for r in range(ROWS):
        for c in range(COLS):
            x1, y1 = c*CELL_SIZE, r*CELL_SIZE
            x2, y2 = x1+CELL_SIZE, y1+CELL_SIZE
            color = COLOR_ALIVE if grid[r][c] else COLOR_DEAD
            canvas.create_rectangle(x1, y1, x2, y2, fill=color, outline=COLOR_GRID, width=0.3)
    lbl_gen.config(text=f"Generasi: {gen_count}")
    alive = sum(sum(row) for row in grid)
    lbl_alive.config(text=f"Sel hidup: {alive}")

def step():
    global grid, gen_count, after_id
    if running:
        grid = next_generation(grid)
        gen_count += 1
        draw()
        after_id = root.after(INTERVAL, step)

# ─── Tombol Handler ─────────────────────────────────────────────────────────────
def btn_start():
    global running
    if not running:
        running = True
        btn_play.config(text="⏸  Pause")
        step()

def btn_pause():
    global running
    running = False
    btn_play.config(text="▶  Play")
    if after_id:
        root.after_cancel(after_id)

def toggle_play():
    if running:
        btn_pause()
    else:
        btn_start()

def btn_random():
    global grid, gen_count, running
    btn_pause()
    gen_count = 0
    density = slider_density.get() / 100
    grid = random_grid(density)
    draw()

def btn_clear():
    global grid, gen_count, running
    btn_pause()
    gen_count = 0
    grid = make_empty()
    draw()

def btn_step_once():
    global grid, gen_count
    btn_pause()
    grid = next_generation(grid)
    gen_count += 1
    draw()

def btn_glider():
    global grid, gen_count
    btn_pause()
    gen_count = 0
    grid = make_empty()
    # Tempatkan beberapa glider acak
    for _ in range(20):
        r = random.randint(0, ROWS-5)
        c = random.randint(0, COLS-5)
        pattern = [(0,1),(1,2),(2,0),(2,1),(2,2)]
        for dr,dc in pattern:
            grid[r+dr][c+dc] = 1
    draw()

def btn_pulsar():
    """Pola Pulsar (oscillator periode 3) di tengah"""
    global grid, gen_count
    btn_pause()
    gen_count = 0
    grid = make_empty()
    cr, cc = ROWS//2, COLS//2
    offsets = [
        (-6,-4),(-6,-3),(-6,-2),(-6,2),(-6,3),(-6,4),
        (-4,-6),(-4,-1),(-4,1),(-4,6),
        (-3,-6),(-3,-1),(-3,1),(-3,6),
        (-2,-6),(-2,-1),(-2,1),(-2,6),
        (-1,-4),(-1,-3),(-1,-2),(-1,2),(-1,3),(-1,4),
        (1,-4),(1,-3),(1,-2),(1,2),(1,3),(1,4),
        (2,-6),(2,-1),(2,1),(2,6),
        (3,-6),(3,-1),(3,1),(3,6),
        (4,-6),(4,-1),(4,1),(4,6),
        (6,-4),(6,-3),(6,-2),(6,2),(6,3),(6,4),
    ]
    for dr,dc in offsets:
        if 0<=cr+dr<ROWS and 0<=cc+dc<COLS:
            grid[cr+dr][cc+dc] = 1
    draw()

def on_canvas_click(event):
    r, c = event.y // CELL_SIZE, event.x // CELL_SIZE
    if 0 <= r < ROWS and 0 <= c < COLS:
        grid[r][c] = 1 - grid[r][c]
        draw()

def on_canvas_drag(event):
    r, c = event.y // CELL_SIZE, event.x // CELL_SIZE
    if 0 <= r < ROWS and 0 <= c < COLS:
        grid[r][c] = 1
        draw()

# ─── UI ────────────────────────────────────────────────────────────────────────
root = tk.Tk()
root.title("🧬 Conway's Game of Life")
root.configure(bg=COLOR_BG)
root.resizable(False, False)

# Panel kiri: canvas
canvas = tk.Canvas(root,
                   width=COLS*CELL_SIZE,
                   height=ROWS*CELL_SIZE,
                   bg=COLOR_DEAD,
                   highlightthickness=0)
canvas.grid(row=0, column=0, padx=10, pady=10)
canvas.bind("<Button-1>", on_canvas_click)
canvas.bind("<B1-Motion>", on_canvas_drag)

# Panel kanan: kontrol
panel = tk.Frame(root, bg=COLOR_BG, width=180)
panel.grid(row=0, column=1, padx=(0,10), pady=10, sticky="n")

def styled_btn(parent, text, cmd, bg=COLOR_BTN):
    return tk.Button(parent, text=text, command=cmd,
                     bg=bg, fg="white", font=("Consolas",10,"bold"),
                     relief="flat", bd=0, padx=10, pady=7,
                     activebackground="#c73652", cursor="hand2")

tk.Label(panel, text="GAME OF LIFE", bg=COLOR_BG, fg=COLOR_ALIVE,
         font=("Consolas",13,"bold")).pack(pady=(0,10))

# Info
lbl_gen   = tk.Label(panel, text="Generasi: 0", bg=COLOR_BG, fg="white", font=("Consolas",10))
lbl_gen.pack()
lbl_alive = tk.Label(panel, text="Sel hidup: 0", bg=COLOR_BG, fg="white", font=("Consolas",10))
lbl_alive.pack(pady=(0,12))

# Tombol utama
btn_play = styled_btn(panel, "▶  Play", toggle_play)
btn_play.pack(fill="x", pady=3)

styled_btn(panel, "⏭  Step", btn_step_once, bg="#533483").pack(fill="x", pady=3)
styled_btn(panel, "⬛  Bersihkan", btn_clear, bg="#444").pack(fill="x", pady=3)

tk.Label(panel, text="─── Pola Acak ───", bg=COLOR_BG, fg="#aaa",
         font=("Consolas",9)).pack(pady=(14,4))

# Slider kepadatan
tk.Label(panel, text="Kepadatan:", bg=COLOR_BG, fg="white", font=("Consolas",9)).pack(anchor="w")
slider_density = tk.Scale(panel, from_=5, to=80, orient="horizontal",
                          bg=COLOR_BG, fg="white", highlightthickness=0,
                          troughcolor="#333", length=160)
slider_density.set(30)
slider_density.pack()

styled_btn(panel, "🎲  Acak", btn_random, bg="#0a7c4b").pack(fill="x", pady=4)

tk.Label(panel, text="─── Preset ───", bg=COLOR_BG, fg="#aaa",
         font=("Consolas",9)).pack(pady=(10,4))

styled_btn(panel, "🛸  Glider Storm", btn_glider, bg="#1a6896").pack(fill="x", pady=3)
styled_btn(panel, "💫  Pulsar", btn_pulsar, bg="#6b2fa0").pack(fill="x", pady=3)

tk.Label(panel, text="\n✏️  Klik/drag canvas\nuntuk gambar manual",
         bg=COLOR_BG, fg="#aaa", font=("Consolas",8), justify="center").pack(pady=(12,0))

# Inisialisasi dengan grid acak
grid = random_grid(0.3)
draw()

root.mainloop()