"""
PDF to Text with Vision AI Converter

A modular Python application for converting PDF documents to text
with AI-powered analysis of images, charts, tables, and diagrams.
"""

from .converter import PDFToTextWithVision
from .image_analyzer import ImageAnalyzer
from .pdf_processor import PDFProcessor

__version__ = "1.0.0"
__author__ = "Your Name"

__all__ = [
    "PDFToTextWithVision",
    "ImageAnalyzer",
    "PDFProcessor",
]