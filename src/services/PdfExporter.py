"""Xuất báo cáo định dạng PDF có hỗ trợ tiếng Việt."""
from pathlib import Path
from .BoXuatFile import BoXuatFile, NhaMayTaoBaoCao, xuat_nguyen_tu


class PdfExporter(BoXuatFile):
    def xuat(self, du_lieu, duong_dan):
        def ghi(tep):
            from xml.sax.saxutils import escape
            from reportlab.lib import colors
            from reportlab.lib.pagesizes import A4, landscape
            from reportlab.lib.styles import ParagraphStyle
            from reportlab.pdfbase import pdfmetrics
            from reportlab.pdfbase.ttfonts import TTFont
            from reportlab.platypus import Paragraph, SimpleDocTemplate, Spacer, Table, TableStyle

            tep_font = Path(__file__).resolve().parents[2] / "assets/DejaVuSans.ttf"
            pdfmetrics.registerFont(TTFont("Vietnamese", str(tep_font)))
            chu_thuong = ParagraphStyle("cell", fontName="Vietnamese", fontSize=9, leading=13)
            tieu_de_cot = ParagraphStyle("header", parent=chu_thuong, textColor=colors.white)
            tieu_de = ParagraphStyle("title", parent=chu_thuong, fontSize=20, leading=25, textColor=colors.HexColor("#133d51"))
            cac_dong = [[Paragraph(escape(str(v)), tieu_de_cot) for v in du_lieu[0]]] + [
                [Paragraph(escape(str(v)), chu_thuong) for v in dong] for dong in du_lieu[1]
            ]
            bang = Table(cac_dong, colWidths=[70, 185, 80, 75, 70, 65, 65, 60], repeatRows=1)
            bang.setStyle(
                TableStyle([
                    ("BACKGROUND", (0, 0), (-1, 0), colors.HexColor("#133d51")),
                    ("ROWBACKGROUNDS", (0, 1), (-1, -1), [colors.white, colors.HexColor("#eef4f5")]),
                    ("VALIGN", (0, 0), (-1, -1), "TOP"),
                    ("BOTTOMPADDING", (0, 0), (-1, -1), 8),
                    ("TOPPADDING", (0, 0), (-1, -1), 8),
                ])
            )
            tai_lieu = SimpleDocTemplate(str(tep), pagesize=landscape(A4), leftMargin=35, rightMargin=35)
            tai_lieu.build([Paragraph("Báo cáo học vụ - Quản lý sinh viên", tieu_de), Spacer(1, 18), bang])

        return xuat_nguyen_tu(duong_dan, ghi)


class NhaMayPdf(NhaMayTaoBaoCao):
    def tao_bo_xuat(self) -> BoXuatFile:
        return PdfExporter()
