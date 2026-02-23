import shutil
import tempfile
import subprocess
from pathlib import Path

import docx
import xlrd
import openpyxl
import pdfplumber


class TextExtractor:
    @staticmethod
    def extract(path: Path) -> str:
        # Extract document content
        ext = path.suffix.lower()
        try:
            if ext == ".docx":
                return TextExtractor._read_docx(path)
            elif ext == ".doc":
                return TextExtractor._read_doc(path)
            elif ext == ".xlsx":
                return TextExtractor._read_xlsx(path)
            elif ext == ".xls":
                return TextExtractor._read_xls(path)
            elif ext == ".pdf":
                return TextExtractor._read_pdf(path)
            else:
                return ""
        except Exception as e:
            print(f"  [ERROR] Failed to read {path.name}: {e}")
            return ""

    @staticmethod
    def _read_docx(path: Path) -> str:
        doc = docx.Document(str(path))
        return "\n".join(p.text for p in doc.paragraphs if p.text.strip())

    @staticmethod
    def _read_doc(path: Path) -> str:
        lo_bin = shutil.which("soffice")
        if not lo_bin:
            print("   [WARNING] LibreOffice not found, skipping .doc extraction")
            return ""

        # 2. Convert .doc to .txt in a temporary directory
        with tempfile.TemporaryDirectory() as tmp_dir:
            result = subprocess.run(
                [
                    lo_bin,
                    "--convert-to",
                    "txt:Text",
                    "--outdir",
                    tmp_dir,
                    str(path.absolute()),
                ],
                capture_output=True,
                timeout=60,
            )

            if result.returncode != 0:
                print(
                    f"   [WARNING] LibreOffice conversion failed: {result.stderr.decode()}"
                )
                return ""

            txt_files = list(Path(tmp_dir).glob("*.txt"))
            if txt_files:
                return txt_files[0].read_text(encoding="utf-8", errors="ignore")
            else:
                print(f"   [WARNING] Converted .txt not found in {tmp_dir}")
                return ""

    @staticmethod
    def _read_xlsx(path: Path) -> str:
        wb = openpyxl.load_workbook(path, data_only=True)
        text = []
        for sheet in wb.worksheets:
            for row in sheet.iter_rows(values_only=True):
                row_text = [str(cell) for cell in row if cell is not None]
                if row_text:
                    text.append(" ".join(row_text))
        return "\n".join(text)

    @staticmethod
    def _read_xls(path: Path) -> str:
        try:
            wb = xlrd.open_workbook(str(path))
            text = []
            for sheet in wb.sheets():
                for row_idx in range(sheet.nrows):
                    row_vals = []
                    for col_idx in range(sheet.ncols):
                        cell = sheet.cell(row_idx, col_idx)
                        val = str(cell.value).strip()
                        if val and val != "empty:''":
                            row_vals.append(val)
                    if row_vals:
                        text.append(" ".join(row_vals))
            return "\n".join(text)
        except Exception as e:
            print(f"   [ERROR] xlrd failed {path.name}: {e}")
            return ""

    @staticmethod
    def _read_pdf(path: Path) -> str:
        text = []
        with pdfplumber.open(path) as pdf:
            for page in pdf.pages:
                page_text = page.extract_text()
                if page_text:
                    text.append(page_text)
        return "\n".join(text)
