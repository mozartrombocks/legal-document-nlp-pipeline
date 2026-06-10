import logging
from typing import Optional, Tuple
from pathlib import Path
from pdf2image import convert_from_path
from PIL import Image
import pytesseract
from src.models import Document
from src.config import settings
from src.logger import setup_logger
from datetime import datetime
import uuid

logger = setup_logger(__name__)

class OCRExtractionError(Exception):
    """Raised when OCR extraction fails."""
    pass

class OCRExtractor:
    """Extracts text from PDFs and images with error handling."""

    def __init__(self):
        self.logger = logger
        self.timeout = settings.pdf_timeout
        self.language = settings.ocr_language

    def extract_from_pdf(self, pdf_path: str) -> Document:
        """Extract text from PDF with error handling and validation."""
        pdf_path = Path(pdf_path)

        if not pdf_path.exists():
            raise OCRExtractionError(f"PDF not found: {pdf_path}")

        if not pdf_path.suffix.lower() == ".pdf":
            raise OCRExtractionError(f"File is not a PDF: {pdf_path}")

        self.logger.info(f"Starting OCR extraction for {pdf_path.name}")

        try:
            # Convert PDF to images
            images = convert_from_path(
                str(pdf_path),
                timeout=self.timeout
            )
            self.logger.info(f"Converted PDF to {len(images)} pages")

            # Extract text from all pages
            extracted_text = self._extract_from_images(images)

            if not extracted_text or len(extracted_text.strip()) < 10:
                self.logger.warning(f"PDF extraction returned minimal text: {pdf_path}")
                raise OCRExtractionError("Extracted text too short or empty")

            # Create Document object
            document = Document(
                id=str(uuid.uuid4()),
                filename=pdf_path.name,
                file_path=str(pdf_path.absolute()),
                content=extracted_text,
                page_count=len(images),
                metadata={
                    "file_size_bytes": pdf_path.stat().st_size,
                    "ocr_language": self.language
                }
            )

            self.logger.info(f"Successfully extracted {len(extracted_text)} characters")
            return document

        except OCRExtractionError as e:
            self.logger.error(f"OCR extraction failed: {e}")
            raise
        except Exception as e:
            self.logger.error(f"Unexpected error during OCR: {type(e).__name__}: {e}")
            raise OCRExtractionError(f"Failed to extract text from {pdf_path}: {e}") from e

    def extract_from_image(self, image_path: str) -> str:
        """Extract text from image file."""
        image_path = Path(image_path)

        if not image_path.exists():
            raise OCRExtractionError(f"Image not found: {image_path}")

        self.logger.info(f"Extracting text from image: {image_path.name}")

        try:
            image = Image.open(image_path)
            text = pytesseract.image_to_string(image, lang=self.language)

            if not text.strip():
                self.logger.warning(f"No text detected in image: {image_path}")

            return text

        except Exception as e:
            self.logger.error(f"Image OCR failed: {e}")
            raise OCRExtractionError(f"Failed to extract text from {image_path}: {e}") from e

    def _extract_from_images(self, images: list) -> str:
        """Extract text from list of PIL Images."""
        all_text = []

        for idx, image in enumerate(images):
            try:
                text = pytesseract.image_to_string(image, lang=self.language)
                all_text.append(f"--- Page {idx + 1} ---\n{text}")
            except Exception as e:
                self.logger.warning(f"Failed to extract text from page {idx + 1}: {e}")
                all_text.append(f"--- Page {idx + 1} [EXTRACTION FAILED] ---")

        return "\n\n".join(all_text)
