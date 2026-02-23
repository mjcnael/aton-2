import sys
from pathlib import Path

from src.generator import generate_storage
from src.crawler import Crawler
from src.database import SearchDB

STORAGE_DIR = Path("storage")
OUTPUT_DIR = Path("output")
DB_PATH = OUTPUT_DIR / "fti_search.db"
CRAWL_CSV = OUTPUT_DIR / "crawled_data.csv"
DB_EXPORT_CSV = OUTPUT_DIR / "db_export.csv"


def main():
    OUTPUT_DIR.mkdir(parents=True, exist_ok=True)

    # Generate storage with documents and archives
    generate_storage(STORAGE_DIR)

    # Crawler
    crawler = Crawler()
    crawler.crawl(STORAGE_DIR)
    crawler.save_csv(CRAWL_CSV)

    # Delete old database
    if DB_PATH.exists():
        DB_PATH.unlink()

    # Initialize database with crawled data and export csv
    db = SearchDB(DB_PATH)
    db.import_csv(CRAWL_CSV)
    stats = db.get_stats()
    print(f">> Database: {stats['total']} documents total")
    for ftype, count in stats["by_type"].items():
        print(f"   {ftype}: {count}")
    db.export_db_to_csv(DB_EXPORT_CSV)

    # Interactive search
    if sys.stdin.isatty():
        print(">> Interactive search (CTRL+C to exit)")
        while True:
            try:
                query = input("   Search: ").strip()
            except (EOFError, KeyboardInterrupt):
                break

            results = db.search(query)
            if results:
                print(f"   Matches: {len(results)}")
                for r in results:
                    print(
                        f"   - [{r['type']}] File name: {r['filename']}  Path: {STORAGE_DIR / r['path']}"
                    )
                    print(f"   Snippet:\n{r['snippet']}")
            else:
                print("   Nothing found.")

    db.close()


if __name__ == "__main__":
    main()
