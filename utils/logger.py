from pathlib import Path
from time import strftime

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt
import pandas as pd


class SessionLogger:
    def __init__(self, data_dir="data", graph_dir="graphs"):
        timestamp = strftime("%Y%m%d_%H%M%S")
        self.data_dir = Path(data_dir)
        self.graph_dir = Path(graph_dir)
        self.data_dir.mkdir(exist_ok=True)
        self.graph_dir.mkdir(exist_ok=True)
        self.csv_path = self.data_dir / f"attention_session_{timestamp}.csv"
        self.graph_path = self.graph_dir / f"attention_session_{timestamp}.png"
        self.rows = []

    def add(self, row):
        self.rows.append(row)

    def save(self):
        summary = self.save_with_summary()
        return summary.get("csv_path"), summary.get("graph_path")

    def save_with_summary(self) -> dict:
        if not self.rows:
            return {
                "csv_path": None,
                "graph_path": None,
                "sample_count": 0,
            }

        df = pd.DataFrame(self.rows)
        df.to_csv(self.csv_path, index=False, encoding="utf-8")
        self._plot(df)

        fatigue_events = int(df["fatigue"].sum()) if "fatigue" in df.columns else 0
        face_ratio = float(df["face_detected"].mean()) if "face_detected" in df.columns else 0.0

        return {
            "csv_path": self.csv_path,
            "graph_path": self.graph_path,
            "sample_count": len(df),
            "duration": float(df["elapsed_seconds"].iloc[-1]),
            "avg_score": float(df["attention_score"].mean()),
            "min_score": float(df["attention_score"].min()),
            "max_score": float(df["attention_score"].max()),
            "blink_count": int(df["blink_count"].iloc[-1]) if "blink_count" in df.columns else 0,
            "fatigue_events": fatigue_events,
            "face_detection_ratio": face_ratio,
            "avg_perclos": float(df["perclos"].mean()) if "perclos" in df.columns else 0.0,
        }

    def _plot(self, df):
        try:
            plt.style.use("seaborn-v0_8-darkgrid")
        except OSError:
            pass

        fig, ax = plt.subplots(figsize=(12, 5))
        ax.plot(
            df["elapsed_seconds"],
            df["attention_score"],
            color="#38bdf8",
            linewidth=2.2,
            label="Dikkat skoru",
        )
        ax.axhline(35, color="#f87171", linestyle="--", linewidth=1.5, label="Alarm eşiği")
        ax.axhline(75, color="#34d399", linestyle=":", linewidth=1.2, label="Yüksek dikkat")
        ax.fill_between(df["elapsed_seconds"], df["attention_score"], alpha=0.18, color="#38bdf8")
        ax.set_ylim(0, 100)
        ax.set_xlabel("Süre (saniye)")
        ax.set_ylabel("Dikkat skoru")
        ax.set_title("Oturum boyunca dikkat skoru")
        ax.legend(loc="lower right")
        fig.tight_layout()
        fig.savefig(self.graph_path, dpi=160)
        plt.close(fig)
