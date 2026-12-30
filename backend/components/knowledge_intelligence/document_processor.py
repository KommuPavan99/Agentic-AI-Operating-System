
from pathlib import Path

from pypdf import PdfReader
from docx import Document


class DocumentProcessor:

    SUPPORTED_EXTENSIONS = {".txt", ".pdf", ".docx"}

    def clean_text(self, text: str) -> str:

        if not isinstance(text, str):
            raise TypeError("Document content must be a string")

        lines = [
            " ".join(line.split())
            for line in text.splitlines()
        ]

        return "\n".join(
            line for line in lines if line
        ).strip()

    def extract_text(self, file_path: str) -> str:

        path = Path(file_path)

        if not path.exists():
            raise FileNotFoundError(
                f"Document not found: {path}"
            )

        if path.suffix.lower() not in self.SUPPORTED_EXTENSIONS:
            raise ValueError(
                f"Unsupported document format: {path.suffix}"
            )

        extension = path.suffix.lower()

        if extension == ".txt":
            text = path.read_text(encoding="utf-8")

        elif extension == ".pdf":
            reader = PdfReader(str(path))

            text = "\n".join(
                page.extract_text() or ""
                for page in reader.pages
            )

        elif extension == ".docx":
            document = Document(str(path))

            text = "\n".join(
                paragraph.text
                for paragraph in document.paragraphs
            )

        else:
            raise ValueError("Unsupported document format")

        cleaned_text = self.clean_text(text)

        if not cleaned_text:
            raise ValueError(
                "No readable text found in the document"
            )

        return cleaned_text
