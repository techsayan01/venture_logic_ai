import os
from typing import Optional
import mimetypes
from .pdf_parser import PDFParser
from .docx_parser import DocxParser

class DocumentParser:
    @staticmethod
    def parse_file(file_path: str) -> str:
        """
        Parses a file and returns its text content.
        Supports .pdf and .docx
        """
        if not os.path.exists(file_path):
            raise FileNotFoundError(f"File not found: {file_path}")

        _, ext = os.path.splitext(file_path)
        ext = ext.lower()

        if ext == '.pdf':
            return PDFParser.extract_text(file_path)
        elif ext in ['.docx', '.doc']:
            return DocxParser.extract_text(file_path)
        elif ext == '.txt':
             with open(file_path, 'r', encoding='utf-8') as f:
                return f.read()
        else:
            raise ValueError(f"Unsupported file format: {ext}")
