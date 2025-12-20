"""
PDF processing module for extracting text and images.
Handles low-level PDF operations using PyMuPDF (fitz).
"""

import io
import fitz  # PyMuPDF
from PIL import Image
from typing import List, Dict, Any


class PDFProcessor:
    """
    Handles extraction of text blocks and images from PDF documents.
    """
    
    def __init__(self):
        """Initialize the PDF processor."""
        pass
    
    def extract_text_blocks(self, page: fitz.Page) -> List[Dict[str, Any]]:
        """
        Extract text blocks from a PDF page with position information.
        
        Args:
            page: PyMuPDF page object
            
        Returns:
            List of dictionaries containing text content and vertical position
        """
        blocks = []
        
        try:
            page_dict = page.get_text("dict")
            
            for block in page_dict.get("blocks", []):
                # Type 0 = text block, Type 1 = image block
                if block.get("type") == 0:
                    # Extract text from all lines and spans in the block
                    text_lines = []
                    
                    for line in block.get("lines", []):
                        line_text = "".join(
                            span.get("text", "") 
                            for span in line.get("spans", [])
                        )
                        if line_text.strip():
                            text_lines.append(line_text)
                    
                    # Combine lines into block text
                    full_text = "\n".join(text_lines).strip()
                    
                    if full_text:
                        blocks.append({
                            "type": "text",
                            "content": full_text,
                            "y": block["bbox"][1]  # Top y-coordinate for sorting
                        })
        
        except Exception as e:
            print(f"  ⚠ Error extracting text: {str(e)}")
        
        return blocks
    
    def extract_images(self, page: fitz.Page) -> List[Dict[str, Any]]:
        """
        Extract images from a PDF page with position information.
        
        Args:
            page: PyMuPDF page object
            
        Returns:
            List of dictionaries containing PIL Image objects and positions
        """
        images = []
        
        try:
            image_list = page.get_images(full=True)
            
            for idx, img_info in enumerate(image_list):
                xref = img_info[0]
                
                try:
                    # Extract the image data
                    base_image = page.parent.extract_image(xref)
                    image_data = base_image["image"]
                    
                    # Convert to PIL Image
                    pil_image = Image.open(io.BytesIO(image_data)).convert("RGB")
                    
                    # Get position information
                    rects = page.get_image_rects(xref)
                    
                    # Use first rectangle's y-coordinate, or fallback to index
                    y_position = rects[0].y0 if rects else idx * 1000
                    
                    images.append({
                        "type": "image",
                        "image": pil_image,
                        "y": y_position
                    })
                
                except Exception as e:
                    print(f"  ⚠ Could not extract image {idx + 1}: {str(e)}")
                    continue
        
        except Exception as e:
            print(f"  ⚠ Error processing images: {str(e)}")
        
        return images
    
    def open_document(self, pdf_path: str) -> fitz.Document:
        """
        Open a PDF document.
        
        Args:
            pdf_path: Path to the PDF file
            
        Returns:
            PyMuPDF document object
            
        Raises:
            FileNotFoundError: If PDF file doesn't exist
            Exception: If PDF cannot be opened
        """
        try:
            doc = fitz.open(pdf_path)
            return doc
        except FileNotFoundError:
            raise FileNotFoundError(f"PDF file not found: {pdf_path}")
        except Exception as e:
            raise Exception(f"Could not open PDF: {str(e)}")