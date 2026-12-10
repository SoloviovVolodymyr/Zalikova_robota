from datetime import datetime
from pathlib import Path
import tempfile

from fpdf import FPDF
import pandas as pd
import qrcode


class TodoPDF(FPDF):
    def __init__(self, title: str = "TaskHub — Список завдань"):
        super().__init__(orientation="P", unit="mm", format="A4")
        self.doc_title = title
        self.set_auto_page_break(auto=True, margin=15)
        self._font_family = self._setup_font()

    def _setup_font(self) -> str:
        candidate_fonts = [
            Path("C:/Windows/Fonts/arial.ttf"),
            Path("C:/Windows/Fonts/DejaVuSans.ttf"),
            Path("/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf"),
            Path("/System/Library/Fonts/Supplemental/Arial.ttf"),
        ]
        for font_path in candidate_fonts:
            if font_path.exists():
                self.add_font("AppFont", "", str(font_path))
                self.add_font("AppFont", "B", str(font_path))
                return "AppFont"
        return "Helvetica"

    def header(self):
        self.set_font(self._font_family, "B", 15)
        self.set_text_color(30, 41, 59)
        self.cell(0, 10, self.doc_title, ln=True, align="L")

        self.set_font(self._font_family, "", 9)
        self.set_text_color(100, 116, 139)
        generated_at = datetime.now().strftime("%d.%m.%Y %H:%M:%S")
        self.cell(0, 6, f"Дата формування: {generated_at}", ln=True, align="L")

        self.set_draw_color(203, 213, 225)
        self.line(10, self.get_y() + 2, self.w - 10, self.get_y() + 2)
        self.ln(6)

    def footer(self):
        self.set_y(-12)
        self.set_font(self._font_family, "", 8)
        self.set_text_color(120, 120, 120)
        self.cell(0, 8, f"Сторінка {self.page_no()}", align="C")


class Printer:
    def __init__(self, output_dir: str = "data/exports"):
        self.output_dir = Path(output_dir)
        self.output_dir.mkdir(parents=True, exist_ok=True)

    @staticmethod
    def _normalize_todos(todos: list) -> pd.DataFrame:
        rows = []
        for idx, item in enumerate(todos, start=1):
            if isinstance(item, dict):
                task_text = str(item.get("title") or item.get("text") or item.get("todo") or "").strip()
                is_done = bool(item.get("done") or item.get("completed") or item.get("status") == "done")
                status_label = "Виконано" if is_done else "У роботі"
            else:
                raw = str(item).strip()
                if raw.startswith("[x]") or raw.startswith("[X]") or raw.startswith("✔"):
                    status_label = "Виконано"
                    task_text = raw.lstrip("[xX]✔ ").strip()
                else:
                    status_label = "У роботі"
                    task_text = raw

            rows.append({
                "#": idx,
                "Завдання": task_text if task_text else "(порожній запис)",
                "Статус": status_label,
            })

        if not rows:
            return pd.DataFrame(columns=["#", "Завдання", "Статус"])
        return pd.DataFrame(rows)

    @staticmethod
    def _build_qr_payload(df: pd.DataFrame) -> str:
        if df.empty:
            return "TaskHub: список завдань порожній"
        done_count = int((df["Статус"] == "Виконано").sum())
        total_count = len(df)
        lines = [f"TaskHub | Виконано: {done_count}/{total_count}"]
        for _, row in df.iterrows():
            mark = "DONE" if row["Статус"] == "Виконано" else "TODO"
            lines.append(f"{row['#']}. [{mark}] {row['Завдання']}")
        return "\n".join(lines)

    def _generate_qr_image(self, payload: str, tmp_dir: Path) -> Path:
        qr = qrcode.QRCode(
            version=None,
            error_correction=qrcode.constants.ERROR_CORRECT_M,
            box_size=6,
            border=2,
        )
        qr.add_data(payload)
        qr.make(fit=True)
        img = qr.make_image(fill_color="black", back_color="white")
        qr_path = tmp_dir / "todos_qr.png"
        img.save(qr_path)
        return qr_path

    def export_to_pdf(self, todos: list, filename: str | None = None) -> Path:
        df = self._normalize_todos(todos)

        if not filename:
            timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
            filename = f"todos_{timestamp}.pdf"
        if not filename.lower().endswith(".pdf"):
            filename = f"{filename}.pdf"

        pdf_path = self.output_dir / Path(filename).name
        pdf = TodoPDF()
        pdf.add_page()
        font = pdf._font_family

        total = len(df)
        done = int((df["Статус"] == "Виконано").sum()) if total else 0
        pending = total - done

        pdf.set_font(font, "B", 11)
        pdf.set_text_color(15, 23, 42)
        pdf.cell(0, 8, f"Усього завдань: {total}   |   Виконано: {done}   |   У роботі: {pending}", ln=True)
        pdf.ln(3)

        col_no_w = 14
        col_status_w = 34
        col_task_w = pdf.w - 20 - col_no_w - col_status_w

        pdf.set_fill_color(226, 232, 240)
        pdf.set_text_color(15, 23, 42)
        pdf.set_font(font, "B", 10)
        pdf.cell(col_no_w, 9, "#", border=1, fill=True, align="C")
        pdf.cell(col_task_w, 9, "Завдання", border=1, fill=True, align="L")
        pdf.cell(col_status_w, 9, "Статус", border=1, fill=True, align="C", ln=True)

        pdf.set_font(font, "", 10)
        if df.empty:
            pdf.set_text_color(100, 116, 139)
            pdf.cell(col_no_w + col_task_w + col_status_w, 10, "Список завдань порожній", border=1, align="C", ln=True)
        else:
            for _, row in df.iterrows():
                is_done = row["Статус"] == "Виконано"
                if is_done:
                    pdf.set_text_color(21, 128, 61)
                else:
                    pdf.set_text_color(30, 41, 59)

                pdf.cell(col_no_w, 9, str(row["#"]), border=1, align="C")
                pdf.cell(col_task_w, 9, str(row["Завдання"]), border=1, align="L")
                pdf.cell(col_status_w, 9, str(row["Статус"]), border=1, align="C", ln=True)

        payload = self._build_qr_payload(df)
        with tempfile.TemporaryDirectory() as tmp_str:
            qr_path = self._generate_qr_image(payload, Path(tmp_str))
            pdf.ln(8)
            if pdf.get_y() + 48 > pdf.h - 15:
                pdf.add_page()
            pdf.set_text_color(30, 41, 59)
            pdf.set_font(font, "B", 10)
            pdf.cell(0, 7, "QR-код зі зведенням списку:", ln=True)
            pdf.image(str(qr_path), x=10, y=pdf.get_y() + 1, w=36, h=36)

        pdf.output(str(pdf_path))
        return pdf_path