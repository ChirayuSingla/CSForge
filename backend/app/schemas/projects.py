from pathlib import PurePosixPath
from typing import Literal

from pydantic import BaseModel, Field, field_validator, model_validator

Language = Literal["c", "cpp", "csharp", "python", "java"]


def safe_path(path):
    path = path.replace("\\", "/")
    parsed = PurePosixPath(path)
    if not path or len(path) > 160 or parsed.is_absolute() or any(part in ("..", ".", "") for part in path.split("/")):
        raise ValueError("File paths must be relative without traversal or empty segments")
    if any(char in path for char in ":\x00\r\n,") or not all(
        part.replace("_", "").replace("-", "").replace(".", "").isalnum() for part in parsed.parts
    ):
        raise ValueError("Use letters, numbers, underscores, dashes, dots, and folders in file names")
    if parsed.suffix.lower() not in {".c", ".h", ".cpp", ".hpp", ".cs", ".py", ".java", ".txt", ".md", ".json"}:
        raise ValueError("Unsupported file extension")
    return path


class FileInput(BaseModel):
    path: str
    content: str = Field(max_length=300_000)
    _path = field_validator("path")(safe_path)


class ProjectCreate(BaseModel):
    name: str = Field(min_length=1, max_length=100)
    language: Language


class ProjectUpdate(BaseModel):
    name: str = Field(min_length=1, max_length=100)
    files: list[FileInput] = Field(min_length=1, max_length=30)

    @model_validator(mode="after")
    def validate_files(self):
        paths = [f.path.casefold() for f in self.files]
        if len(set(paths)) != len(paths):
            raise ValueError("File paths must be unique (case insensitive)")
        if sum(len(f.content.encode()) for f in self.files) > 1_000_000:
            raise ValueError("Project exceeds the 1 MB limit")
        return self


class TestCase(BaseModel):
    stdin: str = Field(default="", max_length=60_000)
    expected: str | None = Field(default=None, max_length=60_000)


class RunInput(BaseModel):
    tests: list[TestCase] = Field(default_factory=lambda: [TestCase()], min_length=1, max_length=10)
    files: list[FileInput] | None = Field(default=None, max_length=30)
    standard: Literal["default", "c++17", "c++20"] = "default"
    checker: Literal["exact", "json", "minimum-coins"] = "exact"
