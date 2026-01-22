from pypdf import PdfReader
import logging

logger = logging.getLogger(__name__)

class PDFParser:
    @staticmethod
    def extract_text(file_path: str) -> str:
        try:
            reader = PdfReader(file_path)
            text = ""
            for page in reader.pages:
                text += page.extract_text() + "\n"
            return text
        except Exception as e:
            logger.error(f"Error parsing PDF {file_path}: {str(e)}")
            raise
