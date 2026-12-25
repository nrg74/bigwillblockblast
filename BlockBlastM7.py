import json
import math
import random
import tkinter as tk
from pathlib import Path


if "__file__" in globals():
    SAVE_FILE = Path(__file__).resolve().with_name("block_blast_save.json")
else:
    SAVE_FILE = Path.cwd() / "block_blast_save.json"


class BlockBlast:
    GRID = 8
    CELL = 66
    TILE = 60

    BOARD_X = 96
    BOARD_Y = 260

    TRAY_Y = 810
    CARD_W = 210
    CARD_H = 103
    CARD_XS = (30, 255, 480)

    CAMPAIGNS = [
        "Neon Garden",
        "Crystal Caverns",
        "Solar Foundry",
        "Moonlit Circuit",
        "Ember Archives",
        "Aurora Vault",
        "Quantum Reef",
        "Starfall Citadel",
        "Obsidian Orbit",
        "Prism Nexus",
        "Singularity Crown",
    ]

    SHAPES = [
        [(0, 0), (1, 0), (2, 0), (3, 0)],
        [(0, 0), (0, 1), (0, 2), (1, 2)],
        [(0, 0), (1, 0), (0, 1), (1, 1)],
        [(0, 0), (1, 0), (2, 0), (1, 1)],
        [(1, 0), (2, 0), (0, 1), (1, 1)],
        [(1, 0), (0, 1), (1, 1), (2, 1), (1, 2)],
        [(0, 0), (1, 0), (2, 0), (2, 1), (2, 2)],
        [(0, 0), (0, 1), (0, 2)],
        [(0, 0), (1, 0), (2, 0), (0, 1), (0, 2)],
        [(0, 0), (1, 0), (1, 1), (2, 1)],
    ]

    COLORS = [
        "#38bdf8", "#f472b6", "#a78bfa", "#34d399",
        "#fb923c", "#facc15", "#60a5fa", "#fb7185",
    ]

    OBJECTIVE_NAMES = [
        "SCORE SPRINT",
        "GEM HUNT",
        "ZONE BREAK",
        "LINE QUOTA",
        "TREASURE RUN",
        "COMBO CHALLENGE",
    ]

    ZONES = [
        (0, 4, 0, 4, "NORTHWEST"),
        (0, 4, 4, 8, "NORTHEAST"),
        (4, 8, 0, 4, "SOUTHWEST"),
        (4, 8, 4, 8, "SOUTHEAST"),
    ]

    BG = "#0b1020"
    PANEL = "#121a2c"
    MUTED = "#8b9bb4"
    TEXT = "#f1f5f9"
    ACCENT = "#38bdf8"

    def __init__(self, root):
        self.root = root
        root.title("Block Blast — 11 Campaigns")
        root.resizable(False, False)
        root.configure(bg=self.BG)

        self.canvas = tk.Canvas(
            root,
            width=720,
            height=940,
            bg=self.BG,
            highlightthickness=0,
        )
        self.canvas.pack()

        self.canvas.bind("<ButtonPress-1>", self.on_press)
        self.canvas.bind("<B1-Motion>", self.on_drag)
        self.canvas.bind("<ButtonRelease-1>", self.on_release)
        self.canvas.bind("<Motion>", self.on_motion)
        self.canvas.bind("<Leave>", self.on_leave)
        root.protocol("WM_DELETE_WINDOW", self.close_window)

        saved = self.load_save()
        self.high_score = saved["high_score"]
        self.total_gems = saved["total_gems"]
        self.unlocked_campaign = saved["unlocked_campaign"]
        self.progress_campaign = saved["progress_campaign"]
        self.progress_level = saved["progress_level"]
        self.all_campaigns_complete = saved["all_campaigns_complete"]
        self.saved_run = saved["saved_run"]

        self.screen = "menu"
        self.animating = False
        self.drag_index = None
        self.drag_origin = None
        self.drag_start = None
        self.drag_active = False
        self.draw()

    def load_save(self):
        try:
            data = json.loads(SAVE_FILE.read_text(encoding="utf-8"))
            return {
                "high_score": max(0, int(data.get("high_score", 0))),
                "total_gems": max(0, int(data.get("total_gems", 0))),
                "unlocked_campaign": min(
                    11, max(1, int(data.get("unlocked_campaign", 1)))
                ),
                "progress_campaign": min(
                    11, max(1, int(data.get("progress_campaign", 1)))
                ),
                "progress_level": min(
                    100, max(1, int(data.get("progress_level", 1)))
                ),
                "all_campaigns_complete": bool(
                    data.get("all_campaigns_complete", False)
                ),
                "saved_run": data.get("saved_run"),
            }
        except (OSError, ValueError, TypeError, AttributeError):
            return {
                "high_score": 0,
                "total_gems": 0,
                "unlocked_campaign": 1,
                "progress_campaign": 1,
                "progress_level": 1,
                "all_campaigns_complete": False,
                "saved_run": None,
            }

    def save_progress(self):
        try:
            SAVE_FILE.write_text(
                json.dumps(
                    {
                        "high_score": self.high_score,
                        "total_gems": self.total_gems,
                        "unlocked_campaign": self.unlocked_campaign,
                        "progress_campaign": self.progress_campaign,
                        "progress_level": self.progress_level,
                        "all_campaigns_complete": self.all_campaigns_complete,
                        "saved_run": self.saved_run,
                    },
                    indent=2,
                ),
                encoding="utf-8",
            )
        except OSError:
            pass

    def close_window(self):
        if (
            getattr(self, "screen", None) == "playing"
            and not getattr(self, "animating", False)
            and getattr(self, "mode", None) == "campaign"
        ):
            self.checkpoint()
        self.root.destroy()

    def rounded_rect(self, x1, y1, x2, y2, radius, fill, outline="", width=1):
        radius = min(radius, (x2 - x1) / 2, (y2 - y1) / 2)
        points = [
            x1 + radius, y1,
            x2 - radius, y1,
            x2, y1,
            x2, y1 + radius,
            x2, y2 - radius,
            x2, y2,
            x2 - radius, y2,
            x1 + radius, y2,
            x1, y2,
            x1, y2 - radius,
            x1, y1 + radius,
            x1, y1,
        ]
        self.canvas.create_polygon(
            points,
            smooth=True,
            splinesteps=16,
            fill=fill,
            outline=outline,
            width=width,
        )

    def make_level_spec(self, campaign, level):
        global_level = (campaign - 1) * 100 + level
        difficulty = global_level - 1
        objective_index = (level - 1) % len(self.OBJECTIVE_NAMES)
        kind = (
            "score", "gems", "zone", "lines", "hybrid", "combo"
        )[objective_index]

        spec = {
            "kind": kind,
            "moves": max(12, 20 - difficulty // 16),
            "objective_name": self.OBJECTIVE_NAMES[objective_index],
        }

        if kind == "score":
            spec["score_goal"] = 55 + min(145, int(difficulty * 1.15))
        elif kind == "gems":
            spec["gem_goal"] = 2 + min(6, difficulty // 18)
        elif kind == "zone":
            spec["zone_goal"] = 6 + min(22, difficulty // 5)
            spec["zone"] = self.ZONES[
                (global_level - 1) % len(self.ZONES)
            ]
        elif kind == "lines":
            spec["line_goal"] = 2 + min(8, difficulty // 14)
        elif kind == "hybrid":
            spec["score_goal"] = 35 + min(95, difficulty)
            spec["gem_goal"] = 1 + min(4, difficulty // 25)
        elif kind == "combo":
            spec["combo_goal"] = 2 + min(1, difficulty // 45)

        return spec

    def start_game(self, mode, campaign=None, level=None, resume_data=None):
        self.mode = mode
        self.screen = "playing"
        self.result_kind = None
        self.animating = False
        self.selected = None
        self.hover_cell = None

        self.board = [
            [None for _ in range(self.GRID)]
            for _ in range(self.GRID)
        ]
        self.score = 0
        self.status = "Select a piece, then place its top-left tile."

        self.lines_cleared = 0
        self.best_combo = 0
        self.gems_collected = 0
        self.zone_progress = 0

        self.break_cells = set()
        self.break_rows = []
        self.break_cols = []
        self.break_particles = []

        self.gems = set()
        self.zone = None
        self.zone_cells = set()

        if mode == "campaign":
            self.campaign = campaign or self.progress_campaign
            self.level = level or self.progress_level
            self.spec = self.make_level_spec(self.campaign, self.level)
            self.moves_total = self.spec["moves"]
            self.moves_used = 0

            if self.spec["kind"] in ("gems", "hybrid"):
                goal = self.spec["gem_goal"]
                gem_count = min(12, goal + 2)
                rng = random.Random(
                    self.campaign * 100_003 + self.level * 8_731 + 41
                )
                all_cells = [
                    (r, c)
                    for r in range(self.GRID)
                    for c in range(self.GRID)
                ]
                self.gems = set(rng.sample(all_cells, gem_count))

            if self.spec["kind"] == "zone":
                self.zone = self.spec["zone"]
                r0, r1, c0, c1, _name = self.zone
                self.zone_cells = {
                    (r, c)
                    for r in range(r0, r1)
                    for c in range(c0, c1)
                }

            if resume_data is None:
                self.progress_campaign = self.campaign
                self.progress_level = self.level
                self.saved_run = None
                self.deal_pieces()
                if self.all_campaigns_complete:
                    self.all_campaigns_complete = False
            elif not self.restore_run(resume_data):
                self.deal_pieces()
                self.saved_run = None
        else:
            self.campaign = None
            self.level = None
            self.spec = None
            self.moves_total = None
            self.moves_used = 0
            self.deal_pieces()

        if mode == "campaign":
            self.checkpoint()

        self.draw()

    def resume_campaign(self):
        if self.all_campaigns_complete:
            self.start_game("campaign", campaign=11, level=1)
            return

        snapshot = self.saved_run
        if (
            isinstance(snapshot, dict)
            and snapshot.get("campaign") == self.progress_campaign
            and snapshot.get("level") == self.progress_level
        ):
            self.start_game(
                "campaign",
                campaign=self.progress_campaign,
                level=self.progress_level,
                resume_data=snapshot,
            )
        else:
            self.start_game(
                "campaign",
                campaign=self.progress_campaign,
                level=self.progress_level,
            )

    def restore_run(self, snapshot):
        try:
            board = snapshot["board"]
            if len(board) != self.GRID or any(
                len(row) != self.GRID for row in board
            ):
                return False

            pieces = snapshot["pieces"]
            if len(pieces) != 3:
                return False

            restored_pieces = []
            for piece in pieces:
                if piece is None:
                    restored_pieces.append(None)
                else:
                    restored_pieces.append({
                        "shape": [
                            (int(x), int(y))
                            for x, y in piece["shape"]
                        ],
                        "color": str(piece["color"]),
                    })

            self.board = [list(row) for row in board]
            self.pieces = restored_pieces
            self.score = max(0, int(snapshot.get("score", 0)))
            self.moves_used = max(
                0, min(self.moves_total, int(snapshot.get("moves_used", 0)))
            )
            self.gems = {
                (int(r), int(c))
                for r, c in snapshot.get("gems", [])
                if 0 <= int(r) < self.GRID and 0 <= int(c) < self.GRID
            }
            self.gems_collected = max(
                0, int(snapshot.get("gems_collected", 0))
            )
            self.zone_progress = max(
                0, int(snapshot.get("zone_progress", 0))
            )
            self.lines_cleared = max(
                0, int(snapshot.get("lines_cleared", 0))
            )
            self.best_combo = max(0, int(snapshot.get("best_combo", 0)))

            selected = snapshot.get("selected")
            if selected in (0, 1, 2) and self.pieces[selected] is not None:
                self.selected = selected
            else:
                self.selected = None

            self.status = str(
                snapshot.get("status", "Campaign progress restored.")
            )[:120]
            return True
        except (KeyError, TypeError, ValueError, IndexError):
            return False

    def checkpoint(self):
        if (
            self.mode != "campaign"
            or self.screen != "playing"
            or self.animating
        ):
            return

        self.progress_campaign = self.campaign
        self.progress_level = self.level
        self.saved_run = {
            "campaign": self.campaign,
            "level": self.level,
            "board": self.board,
            "pieces": [
                None if piece is None else {
                    "shape": piece["shape"],
                    "color": piece["color"],
                }
                for piece in self.pieces
            ],
            "score": self.score,
            "moves_used": self.moves_used,
            "gems": sorted([list(cell) for cell in self.gems]),
            "gems_collected": self.gems_collected,
            "zone_progress": self.zone_progress,
            "lines_cleared": self.lines_cleared,
            "best_combo": self.best_combo,
            "selected": self.selected,
            "status": self.status,
        }
        self.save_progress()

    def deal_pieces(self):
        self.pieces = [
            {
                "shape": random.choice(self.SHAPES),
                "color": random.choice(self.COLORS),
            }
            for _ in range(3)
        ]

    def can_place(self, shape, row, col):
        for dx, dy in shape:
            r = row + dy
            c = col + dx
            if not (0 <= r < self.GRID and 0 <= c < self.GRID):
                return False
            if self.board[r][c] is not None:
                return False
        return True

    def has_any_move(self):
        for piece in self.pieces:
            if piece is None:
                continue
            for row in range(self.GRID):
                for col in range(self.GRID):
                    if self.can_place(piece["shape"], row, col):
                        return True
        return False

    def objective_complete(self):
        if self.mode != "campaign":
            return False

        kind = self.spec["kind"]
        if kind == "score":
            return self.score >= self.spec["score_goal"]
        if kind == "gems":
            return self.gems_collected >= self.spec["gem_goal"]
        if kind == "zone":
            return self.zone_progress >= self.spec["zone_goal"]
        if kind == "lines":
            return self.lines_cleared >= self.spec["line_goal"]
        if kind == "hybrid":
            return (
                self.score >= self.spec["score_goal"]
                and self.gems_collected >= self.spec["gem_goal"]
            )
        if kind == "combo":
            return self.best_combo >= self.spec["combo_goal"]
        return False

    def objective_detail(self):
        if self.mode == "endless":
            return f"Score {self.score}  •  No move limit"

        moves_left = self.moves_total - self.moves_used
        kind = self.spec["kind"]

        if kind == "score":
            return (
                f"Score {self.score} / {self.spec['score_goal']}  •  "
                f"Moves left: {moves_left}"
            )
        if kind == "gems":
            return (
                f"Gems {self.gems_collected} / {self.spec['gem_goal']}  •  "
                f"Clear a gem's row or column  •  Moves: {moves_left}"
            )
        if kind == "zone":
            return (
                f"{self.zone[4].title()} blocks {self.zone_progress} / "
                f"{self.spec['zone_goal']}  •  Moves left: {moves_left}"
            )
        if kind == "lines":
            return (
                f"Lines {self.lines_cleared} / {self.spec['line_goal']}  •  "
                f"Moves left: {moves_left}"
            )
        if kind == "hybrid":
            return (
                f"Score {self.score}/{self.spec['score_goal']}  •  "
                f"Gems {self.gems_collected}/{self.spec['gem_goal']}  •  "
                f"Moves: {moves_left}"
            )
        return (
            f"Best multi-line clear {self.best_combo} / "
            f"{self.spec['combo_goal']}  •  Moves left: {moves_left}"
        )

    def update_high_score(self):
        if self.score > self.high_score:
            self.high_score = self.score
            self.save_progress()

    def set_hover_from_event(self, event):
        col = (event.x - self.BOARD_X) // self.CELL
        row = (event.y - self.BOARD_Y) // self.CELL

        if 0 <= row < self.GRID and 0 <= col < self.GRID:
            new_hover = (row, col)
        else:
            new_hover = None

        if new_hover != self.hover_cell:
            self.hover_cell = new_hover
            self.draw()

    def on_press(self, event):
        self.drag_index = None
        self.drag_origin = None
        self.drag_start = (event.x, event.y)
        self.drag_active = False

        if self.screen != "playing" or self.animating:
            return

        # Pressing a tray piece selects it and can begin a drag.
        if self.TRAY_Y <= event.y <= self.TRAY_Y + self.CARD_H:
            for i, x in enumerate(self.CARD_XS):
                if x <= event.x <= x + self.CARD_W:
                    if self.pieces[i] is not None:
                        self.drag_index = i
                        self.drag_origin = "tray"
                        self.selected = i
                        self.status = "Drag onto the board, or click a board cell."
                        self.set_hover_from_event(event)
                        self.draw()
                    return

        # Pressing the board with a selected piece prepares a placement.
        if (
            self.selected is not None
            and self.BOARD_X <= event.x < self.BOARD_X + self.GRID * self.CELL
            and self.BOARD_Y <= event.y < self.BOARD_Y + self.GRID * self.CELL
        ):
            self.drag_index = self.selected
            self.drag_origin = "board"
            self.set_hover_from_event(event)

    def on_drag(self, event):
        if (
            self.screen != "playing"
            or self.animating
            or self.drag_index is None
            or self.drag_start is None
        ):
            return

        dx = event.x - self.drag_start[0]
        dy = event.y - self.drag_start[1]

        if math.hypot(dx, dy) >= 7:
            self.drag_active = True
            self.selected = self.drag_index
            self.status = "Release to place the piece."

        self.set_hover_from_event(event)

    def on_release(self, event):
        if self.screen == "playing" and self.drag_index is not None:
            piece_index = self.drag_index
            origin = self.drag_origin
            start = self.drag_start or (event.x, event.y)
            distance = math.hypot(event.x - start[0], event.y - start[1])

            col = (event.x - self.BOARD_X) // self.CELL
            row = (event.y - self.BOARD_Y) // self.CELL
            over_board = 0 <= row < self.GRID and 0 <= col < self.GRID

            if over_board and (
                origin == "board"
                or self.drag_active
                or distance >= 7
            ):
                self.selected = piece_index
                self.place_piece_at(row, col)
            elif origin == "tray" and self.drag_active:
                self.status = "Drop the piece onto the board."
            elif origin == "tray":
                self.status = "Piece selected. Click a board cell to place it."

            self.drag_index = None
            self.drag_origin = None
            self.drag_start = None
            self.drag_active = False
            self.draw()
            return

        self.drag_index = None
        self.drag_origin = None
        self.drag_start = None
        self.drag_active = False
        self.handle_click(event)

    def on_motion(self, event):
        if self.screen == "playing" and not self.animating:
            self.set_hover_from_event(event)

    def on_leave(self, _event):
        if self.hover_cell is not None:
            self.hover_cell = None
            self.draw()

    def handle_click(self, event):
        if self.screen == "menu":
            if 185 <= event.x <= 535 and 520 <= event.y <= 592:
                self.resume_campaign()
            elif 185 <= event.x <= 535 and 610 <= event.y <= 674:
                self.start_game("endless")
            return

        if self.screen == "result":
            self.handle_result_click(event)
            return

        if self.animating:
            return

        # In-game return-to-menu button.
        if 24 <= event.x <= 126 and 10 <= event.y <= 43:
            if self.mode == "campaign":
                self.checkpoint()
            self.screen = "menu"
            self.draw()
            return

        # Fallback piece selection, including used-card feedback.
        if self.TRAY_Y <= event.y <= self.TRAY_Y + self.CARD_H:
            for i, x in enumerate(self.CARD_XS):
                if x <= event.x <= x + self.CARD_W:
                    if self.pieces[i] is not None:
                        self.selected = i
                        self.status = "Click a board cell or drag the piece."
                    else:
                        self.status = "That piece has already been used."
                    self.draw()
                    return

        if self.selected is None:
            return

        col = (event.x - self.BOARD_X) // self.CELL
        row = (event.y - self.BOARD_Y) // self.CELL
        if 0 <= row < self.GRID and 0 <= col < self.GRID:
            self.place_piece_at(row, col)

    def place_piece_at(self, row, col):
        if (
            self.screen != "playing"
            or self.animating
            or self.selected is None
            or self.pieces[self.selected] is None
        ):
            return

        piece = self.pieces[self.selected]
        shape = piece["shape"]

        if not self.can_place(shape, row, col):
            self.status = "That piece doesn't fit there."
            self.draw()
            return

        for dx, dy in shape:
            self.board[row + dy][col + dx] = piece["color"]

        self.score += len(shape)
        self.pieces[self.selected] = None
        self.selected = None

        if self.mode == "campaign":
            self.moves_used += 1

        self.break_rows = [
            r for r in range(self.GRID)
            if all(self.board[r][c] is not None for c in range(self.GRID))
        ]
        self.break_cols = [
            c for c in range(self.GRID)
            if all(self.board[r][c] is not None for r in range(self.GRID))
        ]

        if self.break_rows or self.break_cols:
            self.break_cells = {
                (r, c)
                for r in self.break_rows
                for c in range(self.GRID)
            }
            self.break_cells.update({
                (r, c)
                for c in self.break_cols
                for r in range(self.GRID)
            })

            self.break_line_count = len(self.break_rows) + len(self.break_cols)
            self.break_gem_count = len(self.gems & self.break_cells)
            self.break_zone_count = len(self.zone_cells & self.break_cells)
            self.score += self.break_line_count * 10

            self.status = f"{self.break_line_count} line(s) breaking!"
            self.update_high_score()
            self.start_break_animation()
        else:
            self.status = "Piece placed. Keep building."
            self.update_high_score()
            self.advance_turn()

    def start_break_animation(self):
        self.animating = True
        self.animation_frame = 0
        self.break_particles = []

        for row, col in self.break_cells:
            color = self.board[row][col]
            center_x = self.BOARD_X + col * self.CELL + self.TILE / 2
            center_y = self.BOARD_Y + row * self.CELL + self.TILE / 2

            for index in range(3):
                angle = random.uniform(0, math.tau)
                speed = random.uniform(1.4, 3.4)
                particle_color = (
                    "#fde047"
                    if (row, col) in self.gems and index == 0
                    else color
                )
                self.break_particles.append({
                    "x": center_x,
                    "y": center_y,
                    "vx": math.cos(angle) * speed,
                    "vy": math.sin(angle) * speed,
                    "size": random.randint(4, 8),
                    "color": particle_color,
                })

        self.draw()
        self.root.after(30, self.animate_break)

    def animate_break(self):
        self.animation_frame += 1

        if self.animation_frame >= 9:
            cleared_cells = set(self.break_cells)

            for row in self.break_rows:
                for col in range(self.GRID):
                    self.board[row][col] = None

            for col in self.break_cols:
                for row in range(self.GRID):
                    self.board[row][col] = None

            self.gems.difference_update(cleared_cells)
            self.gems_collected += self.break_gem_count
            self.total_gems += self.break_gem_count
            self.zone_progress += self.break_zone_count
            self.lines_cleared += self.break_line_count
            self.best_combo = max(self.best_combo, self.break_line_count)

            if self.break_gem_count:
                self.status = f"Collected {self.break_gem_count} gem(s)!"
            else:
                self.status = "Blocks cleared. Keep going."

            self.animating = False
            self.break_cells = set()
            self.break_rows = []
            self.break_cols = []
            self.break_particles = []

            self.save_progress()
            self.advance_turn()
            return

        self.draw()
        self.root.after(30, self.animate_break)

    def advance_turn(self):
        if all(piece is None for piece in self.pieces):
            self.deal_pieces()
            self.status = "New pieces — keep going!"

        if self.mode == "campaign":
            if self.objective_complete():
                self.complete_level()
                return

            moves_left = self.moves_total - self.moves_used
            if moves_left <= 0:
                self.end_campaign_level("loss", "Out of moves.")
                return

            if not self.has_any_move():
                self.end_campaign_level("loss", "No pieces fit.")
                return

            self.checkpoint()
        elif not self.has_any_move():
            self.screen = "result"
            self.result_kind = "endless_over"
            self.status = "No pieces fit."
            self.draw()
            return

        self.draw()

    def complete_level(self):
        self.screen = "result"
        self.completed_campaign = self.campaign
        self.completed_level = self.level
        self.total_gems += 2 + self.level // 10
        self.saved_run = None

        if self.level < 100:
            self.progress_campaign = self.campaign
            self.progress_level = self.level + 1
            self.result_kind = "win"
        elif self.campaign < 11:
            self.progress_campaign = self.campaign + 1
            self.progress_level = 1
            self.unlocked_campaign = max(
                self.unlocked_campaign, self.campaign + 1
            )
            self.result_kind = "win"
        else:
            self.progress_campaign = 11
            self.progress_level = 100
            self.unlocked_campaign = 11
            self.all_campaigns_complete = True
            self.result_kind = "complete"

        self.status = "Campaign level complete!"
        self.save_progress()
        self.draw()

    def end_campaign_level(self, result, message):
        self.screen = "result"
        self.result_kind = result
        self.status = message
        self.saved_run = None
        self.save_progress()
        self.draw()

    def handle_result_click(self, event):
        inside = 220 <= event.x <= 500

        if self.result_kind == "win":
            if inside and 520 <= event.y <= 570:
                self.start_game(
                    "campaign",
                    campaign=self.progress_campaign,
                    level=self.progress_level,
                )
            elif inside and 583 <= event.y <= 633:
                self.start_game(
                    "campaign",
                    campaign=self.completed_campaign,
                    level=self.completed_level,
                )
            elif inside and 646 <= event.y <= 696:
                self.screen = "menu"
                self.draw()

        elif self.result_kind == "complete":
            if inside and 520 <= event.y <= 570:
                self.start_game("campaign", campaign=11, level=1)
            elif inside and 583 <= event.y <= 633:
                self.screen = "menu"
                self.draw()

        elif self.result_kind == "loss":
            if inside and 535 <= event.y <= 585:
                self.start_game(
                    "campaign",
                    campaign=self.campaign,
                    level=self.level,
                )
            elif inside and 598 <= event.y <= 648:
                self.screen = "menu"
                self.draw()

        elif self.result_kind == "endless_over":
            if inside and 535 <= event.y <= 585:
                self.start_game("endless")
            elif inside and 598 <= event.y <= 648:
                self.screen = "menu"
                self.draw()

    def draw_gem(self, row, col):
        x = self.BOARD_X + col * self.CELL + self.TILE / 2
        y = self.BOARD_Y + row * self.CELL + self.TILE / 2
        radius = 10 if self.board[row][col] is not None else 14

        self.canvas.create_polygon(
            x, y - radius,
            x + radius, y,
            x, y + radius,
            x - radius, y,
            fill="#facc15",
            outline="#fff7ae",
            width=2,
        )
        self.canvas.create_oval(
            x - 2, y - radius + 4,
            x + 2, y - radius + 8,
            fill="#fff7ae",
            outline="",
        )

    def draw_piece(self, shape, color, x, y, block_size):
        for dx, dy in shape:
            px = x + dx * block_size
            py = y + dy * block_size
            self.rounded_rect(
                px, py,
                px + block_size - 3, py + block_size - 3,
                5, color
            )

    def draw_menu(self):
        self.canvas.create_text(
            360, 55,
            text="ENDLESS ARCADE",
            fill=self.ACCENT,
            font=("Arial", 10, "bold"),
        )
        self.canvas.create_text(
            360, 112,
            text="BLOCK BLAST",
            fill=self.TEXT,
            font=("Arial", 34, "bold"),
        )
        self.canvas.create_text(
            360, 151,
            text="Build lines. Chase gems. Beat the campaigns.",
            fill=self.MUTED,
            font=("Arial", 12),
        )

        pattern = [
            (0, 0, "#38bdf8"), (1, 0, "#a78bfa"), (2, 0, "#34d399"),
            (0, 1, "#fb923c"),                 (2, 1, "#f472b6"),
            (0, 2, "#60a5fa"), (1, 2, "#facc15"), (2, 2, "#38bdf8"),
        ]
        for col, row, color in pattern:
            x = 252 + col * 72
            y = 235 + row * 72
            self.rounded_rect(x, y, x + 62, y + 62, 13, color)

        self.rounded_rect(185, 520, 535, 592, 18, "#2563eb")
        self.canvas.create_text(
            360, 547,
            text="CONTINUE CAMPAIGN",
            fill="white",
            font=("Arial", 14, "bold"),
        )

        if self.all_campaigns_complete:
            campaign_label = "ALL 11 CAMPAIGNS COMPLETE • REPLAY"
        else:
            campaign_name = self.CAMPAIGNS[self.progress_campaign - 1]
            campaign_label = (
                f"CAMPAIGN {self.progress_campaign}/11  •  "
                f"LEVEL {self.progress_level}/100  •  {campaign_name}"
            )

        self.canvas.create_text(
            360, 570,
            text=campaign_label,
            fill="#bfdbfe",
            font=("Arial", 8, "bold"),
        )

        self.rounded_rect(
            185, 610, 535, 674, 18,
            self.PANEL,
            outline="#34445f",
            width=2,
        )
        self.canvas.create_text(
            360, 642,
            text="ENDLESS MODE",
            fill=self.TEXT,
            font=("Arial", 12, "bold"),
        )

        self.rounded_rect(95, 713, 345, 790, 17, self.PANEL)
        self.canvas.create_text(
            220, 735,
            text="PERSONAL BEST",
            fill=self.MUTED,
            font=("Arial", 9, "bold"),
        )
        self.canvas.create_text(
            220, 766,
            text=str(self.high_score),
            fill="#a3e635",
            font=("Arial", 22, "bold"),
        )

        self.rounded_rect(375, 713, 625, 790, 17, self.PANEL)
        self.canvas.create_text(
            500, 735,
            text="GEMS BANKED",
            fill=self.MUTED,
            font=("Arial", 9, "bold"),
        )
        self.canvas.create_text(
            500, 766,
            text=f"◆  {self.total_gems}",
            fill="#facc15",
            font=("Arial", 22, "bold"),
        )

        self.canvas.create_text(
            360, 835,
            text="11 campaigns • 100 levels each • Progress saves automatically",
            fill=self.MUTED,
            font=("Arial", 10),
        )
        self.canvas.create_text(
            360, 858,
            text="Gem tiles are collected when their row or column clears.",
            fill="#64748b",
            font=("Arial", 9),
        )

    def draw_game(self):
        if self.mode == "campaign":
            campaign_name = self.CAMPAIGNS[self.campaign - 1]
            mode_label = (
                f"CAMPAIGN {self.campaign}/11  •  "
                f"{campaign_name.upper()}  •  LEVEL {self.level}/100"
            )
        else:
            mode_label = "ENDLESS MODE"

        if self.screen == "playing":
            self.rounded_rect(24, 10, 126, 43, 12, "#1c2940")
            self.canvas.create_text(
                75, 27,
                text="← MENU",
                fill=self.TEXT,
                font=("Arial", 9, "bold"),
            )

        self.canvas.create_text(
            390, 25,
            text=mode_label,
            fill=self.ACCENT,
            font=("Arial", 8, "bold"),
        )
        self.canvas.create_text(
            360, 55,
            text="BLOCK BLAST",
            fill=self.TEXT,
            font=("Arial", 27, "bold"),
        )
        self.canvas.create_text(
            360, 82,
            text="Place • Clear • Keep going",
            fill=self.MUTED,
            font=("Arial", 10),
        )

        self.rounded_rect(70, 100, 345, 176, 18, self.PANEL)
        self.rounded_rect(375, 100, 650, 176, 18, self.PANEL)

        self.canvas.create_text(
            207, 122, text="CURRENT SCORE",
            fill=self.MUTED, font=("Arial", 9, "bold")
        )
        self.canvas.create_text(
            207, 151, text=str(self.score),
            fill=self.TEXT, font=("Arial", 24, "bold")
        )
        self.canvas.create_text(
            512, 122, text="PERSONAL BEST",
            fill=self.MUTED, font=("Arial", 9, "bold")
        )
        self.canvas.create_text(
            512, 151, text=str(self.high_score),
            fill="#a3e635", font=("Arial", 24, "bold")
        )

        self.rounded_rect(
            45, 186, 675, 246, 15,
            "#111a2d",
            outline="#263650",
        )

        if self.mode == "campaign":
            objective_title = (
                f"LEVEL {self.level}  •  {self.spec['objective_name']}"
            )
        else:
            objective_title = "ENDLESS  •  SURVIVE AS LONG AS YOU CAN"

        self.canvas.create_text(
            360, 201,
            text=objective_title,
            fill=self.TEXT,
            font=("Arial", 9, "bold"),
        )
        self.canvas.create_text(
            360, 220,
            text=self.objective_detail(),
            fill="#cbd5e1",
            font=("Arial", 9),
        )
        self.canvas.create_text(
            360, 237,
            text=self.status,
            fill=self.MUTED,
            font=("Arial", 8),
        )

        board_right = self.BOARD_X + self.GRID * self.CELL
        board_bottom = self.BOARD_Y + self.GRID * self.CELL
        self.rounded_rect(
            self.BOARD_X - 11, self.BOARD_Y - 11,
            board_right + 11, board_bottom + 11,
            18, "#111a2d", outline="#263650", width=2
        )

        # Board cells and shrinking block animation.
        for row in range(self.GRID):
            for col in range(self.GRID):
                x = self.BOARD_X + col * self.CELL
                y = self.BOARD_Y + row * self.CELL
                cell = (row, col)

                if cell in self.break_cells and self.animating:
                    self.rounded_rect(
                        x + 2, y + 2,
                        x + self.TILE, y + self.TILE,
                        8, "#1a263b"
                    )

                    scale = max(0.08, 1 - self.animation_frame / 9)
                    size = self.TILE * scale
                    cx = x + self.TILE / 2
                    cy = y + self.TILE / 2
                    color = self.board[row][col]

                    if self.animation_frame in (1, 2):
                        color = "#fff3b0"

                    self.rounded_rect(
                        cx - size / 2, cy - size / 2,
                        cx + size / 2, cy + size / 2,
                        max(2, 8 * scale), color
                    )
                else:
                    color = self.board[row][col] or "#1a263b"
                    outline = (
                        "#41542e" if cell in self.zone_cells else ""
                    )
                    self.rounded_rect(
                        x + 2, y + 2,
                        x + self.TILE, y + self.TILE,
                        8, color, outline=outline
                    )

        # Highlight the target zone.
        if self.zone is not None:
            r0, r1, c0, c1, _name = self.zone
            self.canvas.create_rectangle(
                self.BOARD_X + c0 * self.CELL + 1,
                self.BOARD_Y + r0 * self.CELL + 1,
                self.BOARD_X + c1 * self.CELL - 5,
                self.BOARD_Y + r1 * self.CELL - 5,
                outline="#a3e635",
                width=2,
                dash=(5, 4),
            )

        for row, col in self.gems:
            self.draw_gem(row, col)

        # Particles from broken blocks.
        if self.animating:
            frame = self.animation_frame
            for particle in self.break_particles:
                px = particle["x"] + particle["vx"] * frame
                py = (
                    particle["y"]
                    + particle["vy"] * frame
                    + 0.16 * frame * frame
                )
                size = max(1, particle["size"] * (1 - frame / 10))
                self.canvas.create_oval(
                    px - size / 2, py - size / 2,
                    px + size / 2, py + size / 2,
                    fill=particle["color"],
                    outline="",
                )

        # Placement preview.
        if (
            self.screen == "playing"
            and not self.animating
            and self.selected is not None
            and self.hover_cell is not None
            and self.pieces[self.selected] is not None
        ):
            row, col = self.hover_cell
            piece = self.pieces[self.selected]
            valid = self.can_place(piece["shape"], row, col)
            preview_color = piece["color"] if valid else "#ef4444"

            for dx, dy in piece["shape"]:
                r = row + dy
                c = col + dx
                if 0 <= r < self.GRID and 0 <= c < self.GRID:
                    x = self.BOARD_X + c * self.CELL
                    y = self.BOARD_Y + r * self.CELL
                    self.rounded_rect(
                        x + 2, y + 2,
                        x + self.TILE, y + self.TILE,
                        8, preview_color,
                        outline="#ffffff",
                        width=2,
                    )

        # Piece tray.
        for i, x in enumerate(self.CARD_XS):
            selected = self.selected == i
            outline = self.ACCENT if selected else "#263650"
            border_width = 2 if selected else 1

            self.rounded_rect(
                x, self.TRAY_Y,
                x + self.CARD_W, self.TRAY_Y + self.CARD_H,
                15, self.PANEL,
                outline=outline,
                width=border_width,
            )
            self.canvas.create_text(
                x + self.CARD_W // 2,
                self.TRAY_Y + 17,
                text=f"BLOCK {i + 1}",
                fill=self.MUTED,
                font=("Arial", 8, "bold"),
            )

            piece = self.pieces[i]
            if piece is None:
                self.canvas.create_text(
                    x + self.CARD_W // 2,
                    self.TRAY_Y + 61,
                    text="USED",
                    fill="#64748b",
                    font=("Arial", 13, "bold"),
                )
            else:
                shape = piece["shape"]
                shape_w = max(dx for dx, _ in shape) + 1
                shape_h = max(dy for _, dy in shape) + 1
                mini = 19
                start_x = x + (self.CARD_W - shape_w * mini) // 2
                start_y = (
                    self.TRAY_Y + 34
                    + (57 - shape_h * mini) // 2
                )
                self.draw_piece(
                    shape, piece["color"], start_x, start_y, mini
                )

        if self.screen == "result":
            self.draw_result_panel()

    def draw_result_panel(self):
        self.rounded_rect(
            125, 365, 595, 710, 22,
            "#101a2e",
            outline="#3a4b68",
            width=2,
        )

        if self.result_kind == "win":
            heading = "LEVEL COMPLETE!"
            color = "#a3e635"
            detail = (
                f"Campaign {self.completed_campaign}  •  "
                f"Level {self.completed_level}  •  Score {self.score}"
            )
            buttons = [
                ("NEXT LEVEL", 520, 570, "#2563eb"),
                ("REPLAY LEVEL", 583, 633, "#1c2940"),
                ("MAIN MENU", 646, 696, "#1c2940"),
            ]
        elif self.result_kind == "complete":
            heading = "ALL CAMPAIGNS COMPLETE!"
            color = "#a3e635"
            detail = "You cleared all 1,100 campaign levels."
            buttons = [
                ("REPLAY CAMPAIGN 11", 520, 570, "#2563eb"),
                ("MAIN MENU", 583, 633, "#1c2940"),
            ]
        elif self.result_kind == "loss":
            heading = "LEVEL FAILED"
            color = "#fb7185"
            detail = (
                f"Campaign {self.campaign}  •  "
                f"Level {self.level}  •  Score {self.score}"
            )
            buttons = [
                ("TRY AGAIN", 535, 585, "#2563eb"),
                ("MAIN MENU", 598, 648, "#1c2940"),
            ]
        else:
            heading = "RUN COMPLETE"
            color = self.TEXT
            detail = f"Final score: {self.score}"
            buttons = [
                ("PLAY AGAIN", 535, 585, "#2563eb"),
                ("MAIN MENU", 598, 648, "#1c2940"),
            ]

        self.canvas.create_text(
            360, 414,
            text=heading,
            fill=color,
            font=("Arial", 19, "bold"),
        )
        self.canvas.create_text(
            360, 463,
            text=detail,
            fill=self.MUTED,
            font=("Arial", 10),
        )

        for label, y1, y2, fill in buttons:
            self.rounded_rect(220, y1, 500, y2, 13, fill)
            self.canvas.create_text(
                360, (y1 + y2) / 2,
                text=label,
                fill="white",
                font=("Arial", 10, "bold"),
            )

    def draw(self):
        self.canvas.delete("all")
        if self.screen == "menu":
            self.draw_menu()
        else:
            self.draw_game()


root = tk.Tk()
game = BlockBlast(root)
root.mainloop()
