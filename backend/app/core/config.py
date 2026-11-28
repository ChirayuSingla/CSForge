import os
from pathlib import Path

from dotenv import load_dotenv

ROOT = Path(__file__).resolve().parents[3]
load_dotenv(ROOT / ".env")
DATA_DIR = Path(os.environ.get("CSFORGE_DATA_DIR", str(ROOT / "data/local"))).resolve()
DATABASE_URL = os.environ.get("CSFORGE_DATABASE_URL", f"sqlite:///{DATA_DIR / 'csforge.db'}")
