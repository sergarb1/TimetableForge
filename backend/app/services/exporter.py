import csv
import io
from datetime import datetime

from openpyxl import Workbook
from openpyxl.styles import Alignment, Border, Font, PatternFill, Side
from openpyxl.utils import get_column_letter
from reportlab.lib import colors
from reportlab.lib.pagesizes import A3, landscape
from reportlab.lib.styles import ParagraphStyle, getSampleStyleSheet
from reportlab.lib.units import cm
from reportlab.platypus import (
    PageBreak,
    SimpleDocTemplate,
    Spacer,
    Table,
    TableStyle,
    Paragraph,
)

from app.domain.entities import TimeSlot

WEEKDAYS = ["MONDAY", "TUESDAY", "WEDNESDAY", "THURSDAY", "FRIDAY"]
DAY_LABELS = {"MONDAY": "Lunes", "TUESDAY": "Martes", "WEDNESDAY": "Miércoles", "THURSDAY": "Jueves", "FRIDAY": "Viernes"}
SLOTS_PER_DAY = 6


class ScheduleExporter:

    @staticmethod
    def to_csv(assignments: list[dict], timeslots: list[TimeSlot], title: str = "Horario") -> bytes:
        ts_map = {ts.slot_index: ts for ts in timeslots}
        buf = io.StringIO()
        writer = csv.writer(buf)
        writer.writerow(["Lesson ID", "Profesor", "Asignatura", "Grupo", "Aula", "Día", "Hora inicio", "Hora fin", "Slot"])
        for a in assignments:
            ts = ts_map.get(a["slot_index"])
            writer.writerow([
                a.get("lesson_id", ""),
                a.get("teacher_name", ""),
                a.get("subject_name", ""),
                a.get("group_name", ""),
                a.get("room_name", ""),
                ts.day if ts else "",
                f"{ts.start_hour:02d}:{ts.start_minute:02d}" if ts else "",
                f"{ts.end_hour:02d}:{ts.end_minute:02d}" if ts else "",
                a.get("slot_index", ""),
            ])
        return buf.getvalue().encode("utf-8-sig")

    @staticmethod

    @staticmethod
    def _build_grid(assignments: list[dict], timeslots: list[TimeSlot]) -> dict:
        ts_map = {ts.slot_index: ts for ts in timeslots}
        grid: dict[str, dict[int, list[dict]]] = {}
        for a in assignments:
            ts = ts_map.get(a["slot_index"])
            if not ts:
                continue
            day = ts.day.name if hasattr(ts.day, "name") else str(ts.day)
            hour = ts.start_hour
            grid.setdefault(day, {}).setdefault(hour, []).append(a)
        return grid

    @staticmethod
    def to_excel(assignments: list[dict], timeslots: list[TimeSlot], title: str = "Horario") -> bytes:
        wb = Workbook()
        DAY_HOURS = list(range(8, 14))
        AFTERNOON_HOURS = list(range(15, 21))
        ALL_HOURS = DAY_HOURS + AFTERNOON_HOURS

        header_font = Font(bold=True, color="FFFFFF", size=11)
        header_fill = PatternFill(start_color="2F5496", end_color="2F5496", fill_type="solid")
        thin_border = Border(
            left=Side(style="thin"),
            right=Side(style="thin"),
            top=Side(style="thin"),
            bottom=Side(style="thin"),
        )

        for period_name, hours, time_label in [
            ("Mañana", DAY_HOURS, "8:00-14:00"),
            ("Tarde", AFTERNOON_HOURS, "15:00-21:00"),
        ]:
            ws = wb.create_sheet(period_name) if period_name == "Tarde" else wb.active
            ws.title = period_name

            ws.cell(row=1, column=1, value=f"{title} - {period_name} ({time_label})")
            ws.cell(row=1, column=1).font = Font(bold=True, size=14, color="2F5496")
            ws.merge_cells(start_row=1, start_column=1, end_row=1, end_column=len(hours) + 1)

            row = 3
            ws.cell(row=row, column=1, value="Hora")
            ws.cell(row=row, column=1).font = header_font
            ws.cell(row=row, column=1).fill = header_fill
            ws.cell(row=row, column=1).border = thin_border
            ws.cell(row=row, column=1).alignment = Alignment(horizontal="center")

            for col_idx, hour in enumerate(hours, start=2):
                cell = ws.cell(row=row, column=col_idx, value=f"{hour:02d}:00-{hour+1:02d}:00")
                cell.font = header_font
                cell.fill = header_fill
                cell.border = thin_border
                cell.alignment = Alignment(horizontal="center")

            grid = ScheduleExporter._build_grid(assignments, timeslots)

            for day_idx, day in enumerate(WEEKDAYS):
                row = 4 + day_idx
                day_cell = ws.cell(row=row, column=1, value=DAY_LABELS.get(day, day))
                day_cell.font = Font(bold=True)
                day_cell.border = thin_border
                day_cell.alignment = Alignment(horizontal="center", vertical="top")

                for col_idx, hour in enumerate(hours, start=2):
                    cell = ws.cell(row=row, column=col_idx)
                    cell.border = thin_border
                    cell.alignment = Alignment(wrap_text=True, vertical="top")

                    day_assignments = grid.get(day, {}).get(hour, [])
                    if day_assignments:
                        lines = []
                        for a in day_assignments:
                            parts = []
                            if a.get("subject_name"):
                                parts.append(a["subject_name"])
                            if a.get("teacher_name"):
                                parts.append(a["teacher_name"])
                            if a.get("group_name"):
                                parts.append(a["group_name"])
                            if a.get("room_name"):
                                parts.append(f"[{a['room_name']}]")
                            lines.append(" / ".join(parts))
                        cell.value = "\n".join(lines) if lines else f"{len(day_assignments)} clases"

                ws.row_dimensions[row].height = 60

            ws.column_dimensions["A"].width = 14
            for col_idx in range(2, len(hours) + 2):
                ws.column_dimensions[get_column_letter(col_idx)].width = 35

        if "Sheet" in wb.sheetnames:
            del wb["Sheet"]

        buf = io.BytesIO()
        wb.save(buf)
        buf.seek(0)
        return buf.getvalue()

    @staticmethod
    def to_pdf(assignments: list[dict], timeslots: list[TimeSlot], title: str = "Horario") -> bytes:
        buf = io.BytesIO()
        doc = SimpleDocTemplate(
            buf,
            pagesize=landscape(A3),
            leftMargin=1 * cm,
            rightMargin=1 * cm,
            topMargin=1.5 * cm,
            bottomMargin=1 * cm,
        )
        styles = getSampleStyleSheet()

        SCHOOL_BLUE = colors.HexColor("#1B3A5C")
        SCHOOL_ACCENT = colors.HexColor("#E8A838")
        ALT_ROW = colors.HexColor("#F8F9FA")
        HEADER_BG = SCHOOL_BLUE

        cell_style = ParagraphStyle("CellStyle", parent=styles["Normal"],
                                    fontSize=7, leading=9, alignment=0,
                                    spaceBefore=1, spaceAfter=1)

        header_style = ParagraphStyle("HeaderStyle", parent=styles["Normal"],
                                      fontSize=8, fontName="Helvetica-Bold",
                                      alignment=1, textColor=colors.white)

        day_style = ParagraphStyle("DayStyle", parent=styles["Normal"],
                                   fontSize=8, fontName="Helvetica-Bold",
                                   alignment=1, textColor=SCHOOL_BLUE)

        title_style = ParagraphStyle("TitleStyle", parent=styles["Heading4"],
                                     textColor=SCHOOL_BLUE, fontSize=12,
                                     spaceAfter=4)

        subtitle_style = ParagraphStyle("SubtitleStyle", parent=styles["Normal"],
                                        fontSize=8, textColor=colors.grey,
                                        spaceAfter=8)

        elements = []
        DAY_HOURS = list(range(8, 14))
        AFTERNOON_HOURS = list(range(15, 21))

        usable_width = landscape(A3)[0] - 2 * cm
        day_col_w = 2.8 * cm
        hour_col_w = (usable_width - day_col_w) / 6
        col_widths = [day_col_w] + [hour_col_w] * 6

        grid = ScheduleExporter._build_grid(assignments, timeslots)

        for idx, (period_name, hours) in enumerate([("MAÑANA  •  8:00–14:00", DAY_HOURS), ("TARDE  •  15:00–21:00", AFTERNOON_HOURS)]):
            if elements:
                elements.append(Spacer(1, 0.4 * cm))

            elements.append(Paragraph(f"<b>{title}</b>", title_style))
            elements.append(Paragraph(period_name, subtitle_style))

            header = [Paragraph("Día / Hora", header_style)] + [Paragraph(f"{h:02d}:00–{h+1:02d}:00", header_style) for h in hours]
            data = [header]

            for day in WEEKDAYS:
                day_cell = Paragraph(DAY_LABELS.get(day, day), day_style)
                row = [day_cell]
                for hour in hours:
                    day_assignments = grid.get(day, {}).get(hour, [])
                    if day_assignments:
                        lines = []
                        for a in day_assignments:
                            subj = a.get("subject_name", "")
                            teacher = a.get("teacher_name", "")
                            group = a.get("group_name", "")
                            room = a.get("room_name", "")
                            parts = [f"<b>{subj}</b>"]
                            if teacher:
                                parts.append(f"<i>{teacher}</i>")
                            if group:
                                parts.append(f"<font color='#E8A838'>{group}</font>")
                            if room:
                                parts.append(f"<font color='#666666'>[{room}]</font>")
                            lines.append(" &nbsp;".join(parts))
                        text = "<br/>".join(lines)
                        row.append(Paragraph(text, cell_style))
                    else:
                        row.append(Paragraph("", cell_style))
                data.append(row)

            table = Table(data, colWidths=col_widths, repeatRows=1)
            table_style = TableStyle([
                ("BACKGROUND", (0, 0), (-1, 0), HEADER_BG),
                ("TEXTCOLOR", (0, 0), (-1, 0), colors.white),
                ("FONTNAME", (0, 0), (-1, 0), "Helvetica-Bold"),
                ("FONTSIZE", (0, 0), (-1, 0), 8),
                ("ALIGN", (0, 0), (-1, 0), "CENTER"),
                ("VALIGN", (0, 0), (-1, -1), "TOP"),
                ("GRID", (0, 0), (-1, -1), 0.4, colors.HexColor("#D0D0D0")),
                ("ROWBACKGROUNDS", (0, 1), (-1, -1), [colors.white, ALT_ROW]),
                ("TOPPADDING", (0, 0), (-1, -1), 3),
                ("BOTTOMPADDING", (0, 0), (-1, -1), 3),
                ("LEFTPADDING", (0, 0), (-1, -1), 4),
                ("RIGHTPADDING", (0, 0), (-1, -1), 4),
                ("LINEBELOW", (0, 0), (-1, 0), 1, HEADER_BG),
            ])
            table.setStyle(table_style)
            elements.append(table)

        doc.build(elements)
        buf.seek(0)
        return buf.getvalue()
