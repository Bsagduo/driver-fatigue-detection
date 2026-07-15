"""FocusGuard — profesyonel masaüstü arayüzü."""

from __future__ import annotations

import queue
from typing import Any

import cv2
import customtkinter as ctk
from PIL import Image

from core.session_engine import FrameSnapshot, SessionEngine
from ui.i18n import I18n
from ui.summary_dialog import SummaryDialog, format_duration
from ui.theme import COLORS, fatigue_color, level_color, score_color
from ui.widgets import MetricCard, PersonRow, Sparkline, StatusChip


class FocusGuardApp(ctk.CTk):
    def __init__(self):
        super().__init__()
        self.i18n = I18n("tr")
        self.frame_queue: queue.Queue[FrameSnapshot] = queue.Queue(maxsize=2)
        self.event_queue: queue.Queue[tuple[str, Any]] = queue.Queue()
        self.engine: SessionEngine | None = None
        self._photo = None
        self._running = False

        ctk.set_appearance_mode("dark")
        ctk.set_default_color_theme("dark-blue")

        self.title(self.i18n.t("window_title"))
        self.geometry("1280x820")
        self.minsize(1100, 720)
        self.configure(fg_color=COLORS["bg"])

        self._build_layout()
        self._bind_keys()
        self.after(33, self._pump_queues)
        self.protocol("WM_DELETE_WINDOW", self._on_close)

    def _build_layout(self) -> None:
        # Header
        header = ctk.CTkFrame(self, fg_color=COLORS["panel"], corner_radius=0, height=72)
        header.pack(fill="x")
        header.pack_propagate(False)

        brand = ctk.CTkFrame(header, fg_color="transparent")
        brand.pack(side="left", padx=24, pady=12)
        self.title_label = ctk.CTkLabel(
            brand,
            text=self.i18n.t("app_title"),
            font=ctk.CTkFont(family="Segoe UI", size=26, weight="bold"),
            text_color=COLORS["accent"],
        )
        self.title_label.pack(anchor="w")
        self.subtitle_label = ctk.CTkLabel(
            brand,
            text=self.i18n.t("app_subtitle"),
            font=ctk.CTkFont(family="Segoe UI", size=13),
            text_color=COLORS["muted"],
        )
        self.subtitle_label.pack(anchor="w")

        controls = ctk.CTkFrame(header, fg_color="transparent")
        controls.pack(side="right", padx=24)

        self.lang_menu = ctk.CTkSegmentedButton(
            controls,
            values=["TR", "EN"],
            command=self._on_lang,
            selected_color=COLORS["accent"],
            selected_hover_color=COLORS["accent_dim"],
            unselected_color=COLORS["card"],
            unselected_hover_color=COLORS["border"],
            text_color=COLORS["text"],
            font=ctk.CTkFont(family="Segoe UI", size=12, weight="bold"),
        )
        self.lang_menu.set("TR")
        self.lang_menu.pack(side="left", padx=(0, 16))

        self.mode_menu = ctk.CTkSegmentedButton(
            controls,
            values=[self.i18n.t("mode_single"), self.i18n.t("mode_crowd")],
            command=self._on_mode,
            selected_color=COLORS["accent"],
            selected_hover_color=COLORS["accent_dim"],
            unselected_color=COLORS["card"],
            unselected_hover_color=COLORS["border"],
            text_color=COLORS["text"],
            font=ctk.CTkFont(family="Segoe UI", size=12, weight="bold"),
        )
        self.mode_menu.set(self.i18n.t("mode_single"))
        self.mode_menu.pack(side="left", padx=(0, 16))
        self._mode = "single"

        self.camera_var = ctk.StringVar(value="0")
        self.camera_menu = ctk.CTkOptionMenu(
            controls,
            values=["0", "1", "2"],
            variable=self.camera_var,
            width=72,
            fg_color=COLORS["card"],
            button_color=COLORS["border"],
            button_hover_color=COLORS["accent_dim"],
            dropdown_fg_color=COLORS["panel"],
            font=ctk.CTkFont(family="Segoe UI", size=12),
        )
        self.camera_menu.pack(side="left", padx=(0, 16))

        self.status_chip = StatusChip(controls, text=self.i18n.t("status_idle"))
        self.status_chip.pack(side="left", padx=(0, 12))
        self.status_chip.set_state(self.i18n.t("status_idle"), COLORS["muted"])

        # Body
        body = ctk.CTkFrame(self, fg_color="transparent")
        body.pack(fill="both", expand=True, padx=20, pady=16)

        # Left: video
        left = ctk.CTkFrame(
            body,
            fg_color=COLORS["panel"],
            corner_radius=16,
            border_width=1,
            border_color=COLORS["border"],
        )
        left.pack(side="left", fill="both", expand=True, padx=(0, 12))

        self.video_title = ctk.CTkLabel(
            left,
            text=self.i18n.t("live_video"),
            text_color=COLORS["muted"],
            font=ctk.CTkFont(family="Segoe UI", size=13),
        )
        self.video_title.pack(anchor="w", padx=18, pady=(14, 6))

        self.video_label = ctk.CTkLabel(left, text=self.i18n.t("waiting_camera"), text_color=COLORS["muted"])
        self.video_label.pack(fill="both", expand=True, padx=18, pady=(0, 10))

        self.alert_banner = ctk.CTkLabel(
            left,
            text="",
            text_color=COLORS["text"],
            fg_color=COLORS["card"],
            corner_radius=10,
            font=ctk.CTkFont(family="Segoe UI", size=13, weight="bold"),
            height=36,
        )
        self.alert_banner.pack(fill="x", padx=18, pady=(0, 14))

        # Right: metrics
        right = ctk.CTkFrame(
            body,
            fg_color=COLORS["panel"],
            corner_radius=16,
            border_width=1,
            border_color=COLORS["border"],
            width=380,
        )
        right.pack(side="right", fill="y")
        right.pack_propagate(False)

        self.metrics_title = ctk.CTkLabel(
            right,
            text=self.i18n.t("metrics"),
            text_color=COLORS["muted"],
            font=ctk.CTkFont(family="Segoe UI", size=13),
        )
        self.metrics_title.pack(anchor="w", padx=18, pady=(14, 8))

        score_box = ctk.CTkFrame(
            right,
            fg_color=COLORS["card"],
            corner_radius=14,
            border_width=1,
            border_color=COLORS["border"],
        )
        score_box.pack(fill="x", padx=16, pady=(0, 10))
        self.score_caption = ctk.CTkLabel(
            score_box, text=self.i18n.t("score"), text_color=COLORS["muted"], font=ctk.CTkFont(size=12)
        )
        self.score_caption.pack(anchor="w", padx=16, pady=(14, 0))
        self.score_value = ctk.CTkLabel(
            score_box,
            text="75.0",
            text_color=COLORS["success"],
            font=ctk.CTkFont(family="Segoe UI", size=42, weight="bold"),
        )
        self.score_value.pack(anchor="w", padx=16, pady=(0, 4))
        self.score_bar = ctk.CTkProgressBar(
            score_box,
            height=10,
            progress_color=COLORS["success"],
            fg_color=COLORS["track"],
            corner_radius=8,
        )
        self.score_bar.pack(fill="x", padx=16, pady=(0, 14))
        self.score_bar.set(0.75)

        chips = ctk.CTkFrame(right, fg_color="transparent")
        chips.pack(fill="x", padx=16, pady=(0, 10))
        self.level_chip = StatusChip(chips, text="—")
        self.level_chip.pack(side="left", padx=(0, 8))
        self.fatigue_chip = StatusChip(chips, text="—")
        self.fatigue_chip.pack(side="left")

        grid = ctk.CTkFrame(right, fg_color="transparent")
        grid.pack(fill="x", padx=12)
        self.cards: dict[str, MetricCard] = {}
        keys = [
            ("status", "—"),
            ("face", "—"),
            ("eyes", "—"),
            ("closed_duration", "—"),
            ("ear", "—"),
            ("perclos", "—"),
            ("head", "—"),
            ("blink_rate", "—"),
            ("elapsed", "—"),
            ("fps", "—"),
        ]
        for i, (key, default) in enumerate(keys):
            card = MetricCard(grid, self.i18n.t(key), default)
            card.grid(row=i // 2, column=i % 2, padx=4, pady=4, sticky="nsew")
            self.cards[key] = card
        grid.grid_columnconfigure(0, weight=1)
        grid.grid_columnconfigure(1, weight=1)

        self.trend_label = ctk.CTkLabel(
            right, text=self.i18n.t("trend"), text_color=COLORS["muted"], font=ctk.CTkFont(size=12)
        )
        self.trend_label.pack(anchor="w", padx=18, pady=(10, 4))
        spark_frame = ctk.CTkFrame(
            right, fg_color=COLORS["card"], corner_radius=12, border_width=1, border_color=COLORS["border"]
        )
        spark_frame.pack(fill="x", padx=16, pady=(0, 8))
        self.sparkline = Sparkline(spark_frame, width=340, height=70)
        self.sparkline.pack(padx=8, pady=8)

        self.people_title = ctk.CTkLabel(
            right,
            text=self.i18n.t("people_list"),
            text_color=COLORS["muted"],
            font=ctk.CTkFont(size=12),
        )
        self.people_title.pack(anchor="w", padx=18, pady=(6, 4))
        self.people_scroll = ctk.CTkScrollableFrame(
            right,
            fg_color="transparent",
            height=140,
        )
        self.people_scroll.pack(fill="both", expand=True, padx=12, pady=(0, 12))
        self.person_rows: list[PersonRow] = []

        # Footer actions
        footer = ctk.CTkFrame(self, fg_color=COLORS["panel"], corner_radius=0, height=78)
        footer.pack(fill="x")
        footer.pack_propagate(False)

        self.hint_label = ctk.CTkLabel(
            footer, text=self.i18n.t("hint"), text_color=COLORS["muted"], font=ctk.CTkFont(size=12)
        )
        self.hint_label.pack(side="left", padx=24)

        btn_box = ctk.CTkFrame(footer, fg_color="transparent")
        btn_box.pack(side="right", padx=24)

        self.reset_btn = ctk.CTkButton(
            btn_box,
            text=self.i18n.t("btn_reset"),
            width=110,
            height=40,
            fg_color=COLORS["card"],
            hover_color=COLORS["border"],
            border_width=1,
            border_color=COLORS["border"],
            command=self._reset_session,
            font=ctk.CTkFont(family="Segoe UI", weight="bold"),
        )
        self.reset_btn.pack(side="left", padx=6)

        self.stop_btn = ctk.CTkButton(
            btn_box,
            text=self.i18n.t("btn_stop"),
            width=110,
            height=40,
            fg_color="#3a1f24",
            hover_color="#5a2a32",
            text_color=COLORS["danger"],
            command=self._stop_session,
            state="disabled",
            font=ctk.CTkFont(family="Segoe UI", weight="bold"),
        )
        self.stop_btn.pack(side="left", padx=6)

        self.start_btn = ctk.CTkButton(
            btn_box,
            text=self.i18n.t("btn_start"),
            width=150,
            height=40,
            fg_color=COLORS["accent"],
            hover_color=COLORS["accent_dim"],
            text_color="#0b1218",
            command=self._start_session,
            font=ctk.CTkFont(family="Segoe UI", weight="bold"),
        )
        self.start_btn.pack(side="left", padx=6)

    def _bind_keys(self) -> None:
        self.bind("<Escape>", lambda _e: self._stop_session())
        self.bind("r", lambda _e: self._reset_session())
        self.bind("R", lambda _e: self._reset_session())

    def _on_lang(self, value: str) -> None:
        self.i18n.set_lang("tr" if value == "TR" else "en")
        self._refresh_static_texts()

    def _on_mode(self, value: str) -> None:
        if self._running:
            # Oturum açıkken moda dokunma — seçimi geri al
            label = self.i18n.t("mode_crowd") if self._mode == "crowd" else self.i18n.t("mode_single")
            self.mode_menu.set(label)
            return
        self._mode = "crowd" if value in (self.i18n.t("mode_crowd"), "Crowd", "Kalabalık") else "single"
        hint = self.i18n.t("mode_hint_crowd") if self._mode == "crowd" else self.i18n.t("mode_hint_single")
        self.alert_banner.configure(text=hint, fg_color=COLORS["card"], text_color=COLORS["muted"])

    def _refresh_static_texts(self) -> None:
        self.title(self.i18n.t("window_title"))
        self.title_label.configure(text=self.i18n.t("app_title"))
        self.subtitle_label.configure(text=self.i18n.t("app_subtitle"))
        self.video_title.configure(text=self.i18n.t("live_video"))
        self.metrics_title.configure(text=self.i18n.t("metrics"))
        self.score_caption.configure(text=self.i18n.t("score"))
        self.trend_label.configure(text=self.i18n.t("trend"))
        self.people_title.configure(text=self.i18n.t("people_list"))
        self.hint_label.configure(text=self.i18n.t("hint"))
        self.start_btn.configure(text=self.i18n.t("btn_start"))
        self.stop_btn.configure(text=self.i18n.t("btn_stop"))
        self.reset_btn.configure(text=self.i18n.t("btn_reset"))
        # Mode labels
        single = self.i18n.t("mode_single")
        crowd = self.i18n.t("mode_crowd")
        self.mode_menu.configure(values=[single, crowd])
        self.mode_menu.set(crowd if self._mode == "crowd" else single)
        if not self._running:
            self.video_label.configure(image=None, text=self.i18n.t("waiting_camera"))
            self.status_chip.set_state(self.i18n.t("status_idle"), COLORS["muted"])
        for key, card in self.cards.items():
            card.set(label=self.i18n.t(key))

    def _start_session(self) -> None:
        if self._running:
            return
        self._running = True
        self.start_btn.configure(state="disabled")
        self.stop_btn.configure(state="normal")
        self.camera_menu.configure(state="disabled")
        self.mode_menu.configure(state="disabled")
        self.status_chip.set_state(self.i18n.t("status_loading_model"), COLORS["info"])
        self.alert_banner.configure(text=self.i18n.t("status_loading_model"), fg_color=COLORS["card"])
        self.video_label.configure(image=None, text=self.i18n.t("status_loading_model"))

        cam = int(self.camera_var.get())
        self.engine = SessionEngine(
            on_frame=self._on_frame_thread,
            on_finished=self._on_finished_thread,
            on_error=self._on_error_thread,
            on_status=self._on_status_thread,
            camera_index=cam,
            mode=self._mode,
        )
        self.engine.start()

    def _stop_session(self) -> None:
        if self.engine and self.engine.running:
            self.engine.stop()
        self.status_chip.set_state(self.i18n.t("status_stopped"), COLORS["warning"])

    def _reset_session(self) -> None:
        if self.engine and self.engine.running:
            self.engine.request_reset()

    def _on_frame_thread(self, snapshot: FrameSnapshot) -> None:
        try:
            if self.frame_queue.full():
                try:
                    self.frame_queue.get_nowait()
                except queue.Empty:
                    pass
            self.frame_queue.put_nowait(snapshot)
        except queue.Full:
            pass

    def _on_finished_thread(self, summary: dict) -> None:
        self.event_queue.put(("finished", summary))

    def _on_error_thread(self, message: str) -> None:
        self.event_queue.put(("error", message))

    def _on_status_thread(self, code: str) -> None:
        self.event_queue.put(("status", code))

    def _pump_queues(self) -> None:
        try:
            latest = None
            try:
                while True:
                    latest = self.frame_queue.get_nowait()
            except queue.Empty:
                pass
            if latest is not None:
                self._render_snapshot(latest)

            try:
                while True:
                    kind, payload = self.event_queue.get_nowait()
                    if kind == "finished":
                        self._handle_finished(payload)
                    elif kind == "error":
                        self._handle_error(payload)
                    elif kind == "status":
                        self._handle_status(payload)
            except queue.Empty:
                pass
        except Exception as exc:  # noqa: BLE001 — UI donmasın
            self.alert_banner.configure(text=str(exc), fg_color="#5a1f26", text_color=COLORS["danger"])
        finally:
            self.after(33, self._pump_queues)

    def _handle_status(self, code: str) -> None:
        if code == "model":
            text = self.i18n.t("status_loading_model")
            self.status_chip.set_state(text, COLORS["info"])
            self.video_label.configure(image=None, text=text)
            self.alert_banner.configure(text=text, fg_color=COLORS["card"])
        elif code == "camera":
            text = self.i18n.t("status_opening_camera")
            self.status_chip.set_state(text, COLORS["info"])
            self.video_label.configure(image=None, text=text)
            self.alert_banner.configure(text=text, fg_color=COLORS["card"])
        elif code == "running":
            self.status_chip.set_state(self.i18n.t("status_running"), COLORS["success"])
            self.alert_banner.configure(text="", fg_color=COLORS["card"])

    def _render_snapshot(self, snap: FrameSnapshot) -> None:
        score = snap.attention.score
        color = score_color(score)
        status = self.i18n.map("reasons", snap.attention.reason)
        level = self.i18n.map("levels", snap.attention.level)
        fatigue = self.i18n.map("fatigue_levels", snap.eye_metrics.fatigue_level)

        rgb = cv2.cvtColor(snap.frame_bgr, cv2.COLOR_BGR2RGB)
        image = Image.fromarray(rgb)
        image.thumbnail((820, 560))
        size = image.size
        self._photo = ctk.CTkImage(light_image=image, dark_image=image, size=size)
        self.video_label.configure(image=self._photo, text="")

        self.score_value.configure(text=f"{score:5.1f}", text_color=color)
        self.score_bar.configure(progress_color=color)
        self.score_bar.set(score / 100.0)

        self.level_chip.set_state(f"{self.i18n.t('level')} · {level}", level_color(snap.attention.level))
        self.fatigue_chip.set_state(f"{self.i18n.t('fatigue')} · {fatigue}", fatigue_color(snap.eye_metrics.fatigue_level))

        self.cards["status"].set(value=status)
        self.cards["face"].set(
            value=self.i18n.t("face_yes") if snap.face_detected else self.i18n.t("face_no"),
            color=COLORS["success"] if snap.face_detected else COLORS["danger"],
        )
        self.cards["eyes"].set(
            value=self.i18n.t("eyes_closed") if snap.eye_metrics.eyes_closed else self.i18n.t("eyes_open")
        )
        self.cards["closed_duration"].set(value=f"{snap.eye_metrics.closed_duration:.2f} s")
        self.cards["ear"].set(value=f"{snap.eye_metrics.ear:.3f}")
        self.cards["perclos"].set(value=f"{snap.eye_metrics.perclos * 100:.1f}%")
        self.cards["head"].set(value=self.i18n.map("directions", snap.head_pose.direction))
        self.cards["blink_rate"].set(value=f"{snap.blink_rate:.1f}")
        self.cards["elapsed"].set(value=format_duration(snap.elapsed))
        self.cards["fps"].set(value=f"{snap.fps:.0f}")

        if snap.mode == "crowd":
            self.cards["face"].set(
                value=f"{snap.people_count}",
                color=COLORS["success"] if snap.people_count else COLORS["danger"],
            )
            self.score_caption.configure(text=f"{self.i18n.t('score')} (ort.)")
            self._render_people(snap.people)
            if snap.fatigue_count:
                self.alert_banner.configure(
                    text=f"{self.i18n.t('fatigue_count')}: {snap.fatigue_count} / {snap.people_count}",
                    fg_color="#5a1f26",
                    text_color=COLORS["danger"],
                )
            elif snap.people_count == 0:
                self.alert_banner.configure(
                    text=self.i18n.t("no_face"),
                    fg_color=COLORS["card"],
                    text_color=COLORS["warning"],
                )
            else:
                self.alert_banner.configure(
                    text=f"{self.i18n.t('people_count')}: {snap.people_count}",
                    fg_color=COLORS["card"],
                    text_color=COLORS["muted"],
                )
        else:
            self.score_caption.configure(text=self.i18n.t("score"))
            self._render_people(snap.people[:1] if snap.people else [])
            if snap.drowsy_alarm:
                self.alert_banner.configure(text=self.i18n.t("alarm"), fg_color="#5a1f26", text_color=COLORS["danger"])
            elif not snap.face_detected:
                self.alert_banner.configure(
                    text=self.i18n.t("no_face"), fg_color=COLORS["card"], text_color=COLORS["warning"]
                )
            else:
                self.alert_banner.configure(text="", fg_color=COLORS["card"])

        self.sparkline.update_data(snap.score_history, color=COLORS["accent"])

    def _render_people(self, people) -> None:
        while len(self.person_rows) < len(people):
            row = PersonRow(self.people_scroll)
            row.pack(fill="x", pady=3)
            self.person_rows.append(row)
        for row in self.person_rows[len(people) :]:
            row.pack_forget()

        for row, person in zip(self.person_rows, people):
            if not row.winfo_ismapped():
                row.pack(fill="x", pady=3)
            fatigue = self.i18n.map("fatigue_levels", person.eye_metrics.fatigue_level)
            eyes = self.i18n.t("eyes_closed") if person.eye_metrics.eyes_closed else self.i18n.t("eyes_open")
            title = f"{self.i18n.t('person')} {person.track_id}  ·  {person.attention.score:.0f}"
            detail = f"{fatigue}  ·  {eyes}  ·  {person.blink_count} {self.i18n.t('blinks').lower()}"
            color = fatigue_color(person.eye_metrics.fatigue_level)
            row.set_person(title, detail, color)

    def _handle_finished(self, summary: dict) -> None:
        self._running = False
        self.engine = None
        self.start_btn.configure(state="normal")
        self.stop_btn.configure(state="disabled")
        self.camera_menu.configure(state="normal")
        self.mode_menu.configure(state="normal")
        self.status_chip.set_state(self.i18n.t("status_stopped"), COLORS["warning"])
        self.video_label.configure(image=None, text=self.i18n.t("waiting_camera"))
        self._photo = None
        SummaryDialog(self, self.i18n, summary)

    def _handle_error(self, message: str) -> None:
        self._running = False
        self.engine = None
        self.start_btn.configure(state="normal")
        self.stop_btn.configure(state="disabled")
        self.camera_menu.configure(state="normal")
        self.mode_menu.configure(state="normal")
        self.status_chip.set_state(self.i18n.t("status_error"), COLORS["danger"])
        self.alert_banner.configure(text=message, fg_color="#5a1f26", text_color=COLORS["danger"])

    def _on_close(self) -> None:
        if self.engine and self.engine.running:
            self.engine.stop()
            self.engine._thread.join(timeout=2.0)  # noqa: SLF001
        self.destroy()


def run_app() -> None:
    app = FocusGuardApp()
    app.mainloop()
