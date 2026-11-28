from pathlib import Path

from dotenv import load_dotenv

ROOT = Path(__file__).resolve().parents[1]
if not load_dotenv(ROOT / ".env"):
    raise SystemExit("Нет файла lab/.env. Выполните: cp .env.example .env")

from publish import DAY_A, publish_day


def main() -> None:
    publish_day(
        DAY_A,
        Path("data/shifts.csv"),
        Path("data/shifts.parquet"),
        Path("data/metadata.json"),
    )


if __name__ == "__main__":
    main()
