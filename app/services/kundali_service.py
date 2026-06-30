import json
import re
from pathlib import Path
from typing import Any

from fastapi import HTTPException

from app.models.kundali import KundaliDetails, KundaliSaveRequest, KundaliUpdateRequest

DATA_DIR = Path(__file__).resolve().parents[2] / "data"
KUNDALIS_DIR = DATA_DIR / "kundalis"


class KundaliService:
    def __init__(self, kundalis_dir: Path = KUNDALIS_DIR) -> None:
        self.kundalis_dir = kundalis_dir

    def save_kundali(self, request: KundaliSaveRequest) -> KundaliDetails:
        self.kundalis_dir.mkdir(parents=True, exist_ok=True)
        file_name = self._file_name(request.email_id, request.name)
        value = KundaliDetails(
            **request.model_dump(),
            file_name=file_name,
        )
        with (self.kundalis_dir / file_name).open("w", encoding="utf-8") as file:
            json.dump(_json_ready(value), file, indent=2)
        return value

    def get_all_kundalis(self, email_id: str) -> list[KundaliDetails]:
        self.kundalis_dir.mkdir(parents=True, exist_ok=True)
        prefix = f"{_safe_token(email_id.split('@', 1)[0])}_"
        values: list[KundaliDetails] = []
        for path in sorted(self.kundalis_dir.glob(f"{prefix}*.json")):
            with path.open(encoding="utf-8") as file:
                data = json.load(file)
            data["file_name"] = path.name
            values.append(KundaliDetails(**data))
        return values

    def search_kundalis(self, email_id: str, query: str) -> list[KundaliDetails]:
        query_key = query.casefold()
        return [
            kundali
            for kundali in self.get_all_kundalis(email_id)
            if query_key in kundali.name.casefold()
        ]

    def update_kundali(self, request: KundaliUpdateRequest) -> KundaliDetails:
        existing_path = self._path(request.email_id, request.existing_name)
        if not existing_path.exists():
            raise HTTPException(
                status_code=404,
                detail=f"Kundali not found: {existing_path.name}",
            )
        value = self.save_kundali(
            KundaliSaveRequest(
                email_id=request.email_id,
                name=request.name,
                gender=request.gender,
                birth_date=request.birth_date,
                birth_time=request.birth_time,
                birth_place=request.birth_place,
                timezone=request.timezone,
                latitude=request.latitude,
                longitude=request.longitude,
            )
        )
        new_path = self.kundalis_dir / value.file_name
        if existing_path != new_path and existing_path.exists():
            existing_path.unlink()
        return value

    def delete_kundali(self, email_id: str, name: str) -> str:
        path = self._path(email_id, name)
        if not path.exists():
            raise HTTPException(status_code=404, detail=f"Kundali not found: {path.name}")
        path.unlink()
        return path.name

    def _file_name(self, email_id: str, native_name: str) -> str:
        email_prefix = _safe_token(email_id.split("@", 1)[0])
        name = _safe_token(native_name)
        return f"{email_prefix}_{name}.json"

    def _path(self, email_id: str, native_name: str) -> Path:
        return self.kundalis_dir / self._file_name(email_id, native_name)


def _safe_token(value: str) -> str:
    normalized = re.sub(r"[^a-zA-Z0-9-]+", "-", value.strip().lower())
    return normalized.strip("-") or "unknown"


def _json_ready(value: KundaliDetails) -> dict[str, Any]:
    data = value.model_dump()
    data["birth_date"] = value.birth_date.isoformat()
    data["birth_time"] = value.birth_time.isoformat()
    return data
