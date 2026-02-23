import csv
import os
import shutil
import tempfile
import py7zr
import rarfile
import zipfile
from datetime import datetime
from pathlib import Path

from .extractor import TextExtractor

SUPPORTED_DOCUMENT_EXTENSIONS = {".doc", ".docx", ".xls", ".xlsx", ".pdf"}
SUPPORTED_ARCHIVE_EXTENSIONS = {".zip", ".rar", ".7z"}


class Crawler:
    def __init__(self, max_archive_depth: int = 5):
        self.results: list[dict] = []
        self.temp_dir = tempfile.mkdtemp()
        self.max_archive_depth = max_archive_depth
        self.root_path: Path | None = None

    def __del__(self):
        if os.path.exists(self.temp_dir):
            try:
                shutil.rmtree(self.temp_dir)
            except Exception:
                pass

    def crawl(self, root_path: Path) -> None:
        print(f">> Crawling {root_path}...")
        self.__del__()
        self.results.clear()
        self.root_path = root_path
        self._walk_directory(root_path, archive_context=None, depth=0)
        print(f">> Crawling complete. Found documents: {len(self.results)}")

    def _walk_directory(
        self, path: Path, archive_context: str | None, depth: int
    ) -> None:
        if depth > self.max_archive_depth:
            return

        try:
            items = sorted(path.iterdir())
        except PermissionError:
            return

        for item in items:
            if item.is_file():
                self._process_file(item, archive_context)
            elif item.is_dir() and not item.name.startswith("."):
                self._walk_directory(item, archive_context, depth + 1)

    def _process_file(self, file_path: Path, archive_context: str | None) -> None:
        ext = file_path.suffix.lower()

        # Archives
        if ext in SUPPORTED_ARCHIVE_EXTENSIONS:
            self._extract_archive(file_path, archive_context)
            return

        # Documents
        if ext in SUPPORTED_DOCUMENT_EXTENSIONS:
            content = TextExtractor.extract(file_path)
            if not content.strip():
                return  # Skip empty files

            # Calculate path
            if archive_context:
                display_path = f"{archive_context}/{file_path.name}"
            else:
                if self.root_path is not None:
                    display_path = str(file_path.relative_to(self.root_path))
                else:
                    display_path = file_path.name

            record = {
                "id": len(self.results) + 1,
                "filename": file_path.name,
                "path": display_path,
                "type": ext,
                "size": file_path.stat().st_size,
                "content": content,
                "indexed_at": datetime.now().isoformat(),
            }
            self.results.append(record)

    def _extract_archive(self, archive_path: Path, parent_context: str | None) -> None:
        ext = archive_path.suffix.lower()

        # Context for files in archive
        if parent_context:
            ctx = f"{parent_context}/{archive_path.name}"
        else:
            if self.root_path is not None:
                ctx = str(archive_path.relative_to(self.root_path))
            else:
                ctx = archive_path.name

        # Extract
        try:
            extract_to = (
                Path(self.temp_dir)
                / f"extract_{archive_path.stem}_{os.urandom(4).hex()}"
            )
            extract_to.mkdir(parents=True, exist_ok=True)

            if ext == ".zip":
                with zipfile.ZipFile(archive_path, "r") as zf:
                    zf.extractall(extract_to)
            elif ext == ".7z":
                with py7zr.SevenZipFile(archive_path, "r") as z7:
                    z7.extractall(path=extract_to)
            elif ext == ".rar":
                with rarfile.RarFile(archive_path, "r") as rf:
                    rf.extractall(path=extract_to)
            else:
                print(f"   [WARNING] Unsupported archive format: {archive_path.name}")
                return

            # Crawl through extracted files
            self._walk_directory(extract_to, archive_context=ctx, depth=1)
            # Cleanup
            shutil.rmtree(extract_to, ignore_errors=True)

        except Exception as e:
            print(f"   [ERROR] Archive {archive_path.name}: {e}")

    def save_csv(self, filepath: Path) -> None:
        if not self.results:
            print("   [WARNING] Nothing to save.")
            return

        filepath.parent.mkdir(parents=True, exist_ok=True)
        keys = list(self.results[0].keys())
        with open(filepath, "w", newline="", encoding="utf-8") as f:
            writer = csv.DictWriter(f, fieldnames=keys)
            writer.writeheader()
            writer.writerows(self.results)
        print(f">> Crawler CSV output saved: {filepath}")
