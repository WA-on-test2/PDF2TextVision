"""
Main converter module that orchestrates PDF to text conversion with vision AI.
"""

from typing import List, Dict, Any
import fitz

from .config import PAGE_SEPARATOR
from .image_analyzer import ImageAnalyzer
from .pdf_processor import PDFProcessor


class PDFToTextWithVision:
    """
    Convert PDF documents to text with AI-powered image analysis.
    
    This class coordinates the extraction of text and images from PDFs,
    analyzes visual content using vision-language models, and produces
    a comprehensive text output with inline image descriptions.
    
    Attributes:
        image_analyzer (ImageAnalyzer): Handles image analysis with VLM and OCR
        pdf_processor (PDFProcessor): Handles PDF extraction operations
    """
    
    def __init__(self, api_key: str):
        """
        Initialize the PDF to Text converter.
        
        Args:
            api_key: OpenRouter API key for vision model access
        """
        self.image_analyzer = ImageAnalyzer(api_key)
        self.pdf_processor = PDFProcessor()
        
        print("✓ PDF to Text with Vision converter ready\n")
    
    def _process_images(
        self, 
        images: List[Dict[str, Any]], 
        page_number: int
    ) -> List[Dict[str, Any]]:
        """
        Process and analyze images from a page.
        
        Args:
            images: List of image dictionaries from PDFProcessor
            page_number: Current page number for logging
            
        Returns:
            List of dictionaries with analyzed image content
        """
        analyzed_images = []
        useful_image_count = 0
        
        for img_data in images:
            image = img_data["image"]
            
            # Filter out non-useful images
            if not self.image_analyzer.is_useful_image(image):
                continue
            
            useful_image_count += 1
            print(f"  → Analyzing image {useful_image_count} on page {page_number}")
            
            # Perform vision analysis
            analysis_result = self.image_analyzer.analyze_image(
                image, 
                useful_image_count
            )
            
            analyzed_images.append({
                "type": "image",
                "content": analysis_result,
                "y": img_data["y"]
            })
        
        if useful_image_count > 0:
            print(f"  ✓ Analyzed {useful_image_count} image(s)")
        
        return analyzed_images
    
    def _merge_and_sort_content(
        self, 
        text_blocks: List[Dict[str, Any]], 
        image_blocks: List[Dict[str, Any]]
    ) -> List[Dict[str, Any]]:
        """
        Merge text and image blocks, sorted by vertical position.
        
        Args:
            text_blocks: List of text block dictionaries
            image_blocks: List of analyzed image dictionaries
            
        Returns:
            Sorted list of all content blocks
        """
        all_blocks = text_blocks + image_blocks
        all_blocks.sort(key=lambda x: x["y"])
        return all_blocks
    
    def _format_page_content(
        self, 
        blocks: List[Dict[str, Any]], 
        page_number: int
    ) -> str:
        """
        Format all blocks into final page text output.
        
        Args:
            blocks: Sorted list of content blocks
            page_number: Current page number
            
        Returns:
            Formatted text for the page
        """
        page_text = (
            f"\n\n{PAGE_SEPARATOR}\n"
            f"# PAGE {page_number}\n"
            f"{PAGE_SEPARATOR}\n\n"
        )
        
        for block in blocks:
            page_text += block["content"] + "\n"
        
        return page_text
    
    def process_page(self, page: fitz.Page, page_number: int) -> str:
        """
        Process a single PDF page: extract text and images, analyze, and format.
        
        Args:
            page: PyMuPDF page object
            page_number: Page number for display
            
        Returns:
            Formatted text content for the page
        """
        print(f"\nProcessing page {page_number}...")
        
        # Extract text and images
        text_blocks = self.pdf_processor.extract_text_blocks(page)
        raw_images = self.pdf_processor.extract_images(page)
        
        print(f"  ✓ Extracted {len(text_blocks)} text block(s)")
        print(f"  ✓ Found {len(raw_images)} image(s)")
        
        # Analyze images
        analyzed_images = self._process_images(raw_images, page_number)
        
        # Merge and sort content
        all_blocks = self._merge_and_sort_content(text_blocks, analyzed_images)
        
        # Format output
        return self._format_page_content(all_blocks, page_number)
    
    def convert(self, pdf_path: str, output_path: str) -> None:
        """
        Convert an entire PDF document to text with vision analysis.
        
        Args:
            pdf_path: Path to input PDF file
            output_path: Path to output text file
            
        Raises:
            FileNotFoundError: If PDF file doesn't exist
            Exception: If conversion fails
        """
        print(f"Starting conversion: {pdf_path}")
        print(f"Output will be saved to: {output_path}\n")
        
        # Open PDF document
        doc = self.pdf_processor.open_document(pdf_path)
        page_count = len(doc)
        
        print(f"✓ PDF opened successfully ({page_count} page(s))")
        
        # Process all pages
        final_text = ""
        
        for page_num in range(page_count):
            page = doc[page_num]
            page_text = self.process_page(page, page_num + 1)
            final_text += page_text
        
        # Close document
        doc.close()
        
        # Write output
        with open(output_path, "w", encoding="utf-8") as f:
            f.write(final_text)
        
        print(f"\n{'=' * 70}")
        print("✓ Conversion complete!")
        print(f"✓ Output saved to: {output_path}")
        print(f"{'=' * 70}\n")