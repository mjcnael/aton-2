import zipfile
import tempfile
import subprocess
import shutil
from pathlib import Path

from docx import Document as DocxDocument
import py7zr
import xlwt
from openpyxl import Workbook as XlsxWorkbook
from reportlab.lib.pagesizes import A4
from reportlab.pdfgen import canvas
from reportlab.pdfbase import pdfmetrics
from reportlab.pdfbase.ttfonts import TTFont

CONTENT_MAP = {
    "secret_project": (
        "Проект Аврора — план развития нового продукта.\n"
        "Цель: запуск MVP к третьему кварталу 2026 года.\n"
        "Бюджет: 1 200 000 рублей. Команда: 8 человек.\n"
        "Ключевые технологии: Python, PostgreSQL, Docker."
    ),
    "finance_report": (
        "Финансовый отчёт за 2025 год.\n"
        "Выручка: 45 000 000 руб.\n"
        "Чистая прибыль: 12 300 000 руб.\n"
        "Рост по сравнению с предыдущим годом: 18%.\n"
        "Основные статьи расходов: ФОТ, аренда, маркетинг."
    ),
    "employee_list": (
        "Список сотрудников отдела разработки.\n"
        "1. Иванов Алексей — ведущий разработчик, Python\n"
        "2. Петрова Мария — аналитик данных, SQL\n"
        "3. Сидоров Дмитрий — DevOps-инженер, Kubernetes\n"
        "4. Козлова Анна — тестировщик, автотесты Selenium"
    ),
    "meeting_notes": (
        "Протокол совещания от 15 января 2026.\n"
        "Участники: Иванов, Петрова, Сидоров.\n"
        "Повестка: обсуждение архитектуры микросервисов.\n"
        "Решение: перейти на событийную модель с Kafka.\n"
        "Срок реализации: 1 марта 2026."
    ),
}


def create_docx(path: Path, content: str) -> None:
    doc = DocxDocument()
    for paragraph in content.split("\n"):
        doc.add_paragraph(paragraph)
    doc.save(str(path))


def create_xlsx(path: Path, content: str) -> None:
    wb = XlsxWorkbook()
    ws = wb.active
    if ws is None:
        return
    for i, line in enumerate(content.split("\n"), start=1):
        ws.cell(row=i, column=1, value=line)
    wb.save(path)


def create_doc(path: Path, content: str) -> None:
    lo_bin = shutil.which("soffice")
    if not lo_bin:
        print("   [WARNING] LibreOffice not found, skipping .doc generation")
        return

    # Create .docx
    with tempfile.TemporaryDirectory() as tmp_dir:
        tmp_docx = Path(tmp_dir) / "source.docx"
        create_docx(tmp_docx, content)

        # Convert .docx to .doc via LibreOffice
        result = subprocess.run(
            [
                lo_bin,
                "--convert-to",
                "doc",
                "--outdir",
                tmp_dir,
                str(tmp_docx),
            ],
            capture_output=True,
            timeout=60,
        )

        if result.returncode != 0:
            print(
                f"   [WARNING] LibreOffice conversion failed: {result.stderr.decode()}"
            )
            return

        converted = Path(tmp_dir) / "source.doc"
        if converted.exists():
            shutil.copy2(converted, path)
        else:
            print(f"   [WARNING] Converted .doc not found in {tmp_dir}")


def create_xls(path: Path, content: str) -> None:
    wb = xlwt.Workbook(encoding="utf-8")
    ws = wb.add_sheet("Sheet1")
    for i, line in enumerate(content.split("\n")):
        ws.write(i, 0, line)
    wb.save(str(path))


def create_pdf(path: Path, content: str) -> None:
    c = canvas.Canvas(str(path), pagesize=A4)
    _, height = A4

    font_path = Path("assets") / "fonts" / "DejaVuSans.ttf"
    font_name = "DejaVuSans"
    pdfmetrics.registerFont(TTFont(font_name, font_path))

    c.setFont(font_name, 12)
    y = height - 50
    for line in content.split("\n"):
        if y < 50:
            c.showPage()
            c.setFont(font_name, 12)
            y = height - 50
        c.drawString(50, y, line)
        y -= 18
    c.save()


def create_zip_archive(archive_path: Path, files: list[Path]) -> None:
    with zipfile.ZipFile(archive_path, "w", zipfile.ZIP_DEFLATED) as zf:
        for f in files:
            zf.write(f, arcname=f.name)


def create_7z_archive(archive_path: Path, files: list[Path]) -> None:
    with py7zr.SevenZipFile(archive_path, "w") as z7:
        for f in files:
            z7.write(f, arcname=f.name)


def create_rar_archive(archive_path: Path, files: list[Path]) -> None:
    rar_bin = shutil.which("rar")
    if rar_bin:
        with tempfile.TemporaryDirectory() as tmp_dir:
            for f in files:
                shutil.copy2(f, Path(tmp_dir) / f.name)
            file_names = [f.name for f in files]
            cmd = [rar_bin, "a", str(archive_path.resolve())] + file_names
            subprocess.run(cmd, capture_output=True, timeout=60, cwd=tmp_dir)
    else:
        print("  [WARNING] RAR util not found, skipping RAR archive generation")
        return


def generate_storage(storage_dir: Path) -> None:
    print(">> Generating file storage...")
    storage_dir.mkdir(parents=True, exist_ok=True)

    created_files: list[Path] = []

    document_formats = [
        ("docx", create_docx),
        ("xlsx", create_xlsx),
        ("doc", create_doc),
        ("xls", create_xls),
        ("pdf", create_pdf),
    ]

    # Create documents
    for i, (keyword, text) in enumerate(CONTENT_MAP.items()):
        for ext, func in document_formats:
            fname = f"file_{i}_{keyword}.{ext}"
            path = storage_dir / fname
            func(path, text)
            created_files.append(path)

    # ZIP
    zip_files = [f for f in created_files if f.suffix in {".docx", ".pdf"}][:4]
    if zip_files:
        zip_path = storage_dir / "archive_documents.zip"
        create_zip_archive(zip_path, zip_files)

    # 7z
    sevenz_files = [f for f in created_files if f.suffix in {".xls", ".xlsx"}][:4]
    if sevenz_files:
        sevenz_path = storage_dir / "archive_spreadsheets.7z"
        create_7z_archive(sevenz_path, sevenz_files)

    # RAR
    rar_files = [f for f in created_files if f.suffix == ".doc"][:3]
    if rar_files:
        rar_path = storage_dir / "archive_legacy.rar"
        create_rar_archive(rar_path, rar_files)

    # ZIP in 7z
    nested_inner_files = [f for f in created_files if f.suffix == ".pdf"][:2]
    if nested_inner_files:
        with tempfile.TemporaryDirectory() as tmp:
            inner_zip = Path(tmp) / "inner_documents.zip"
            create_zip_archive(inner_zip, nested_inner_files)

            nested_7z = storage_dir / "nested_archive.7z"
            with py7zr.SevenZipFile(nested_7z, "w") as z7:
                z7.write(inner_zip, arcname="inner_documents.zip")

    print(f">> Generated {len(created_files)} documents + archived")
