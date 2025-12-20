"""
Image analysis module for PDF converter.
Handles vision AI analysis and OCR processing of images.
"""

import io
import base64
import requests
import pytesseract
import numpy as np
from PIL import Image
from typing import Optional

from .config import (
    MIN_IMAGE_SIZE,
    MIN_IMAGE_VARIANCE,
    OPENROUTER_API_URL,
    VLM_MODEL,
    VLM_TEMPERATURE,
    VLM_MAX_TOKENS,
    VLM_TIMEOUT,
    VISION_ANALYSIS_PROMPT
)


class ImageAnalyzer:
    """
    Analyzes images using vision-language models and OCR.
    
    Attributes:
        api_key (str): OpenRouter API key for vision model access
        api_url (str): OpenRouter API endpoint
        model (str): Vision model identifier
    """
    
    def __init__(self, api_key: str):
        """
        Initialize the image analyzer.
        
        Args:
            api_key: OpenRouter API key
        """
        self.api_key = api_key
        self.api_url = OPENROUTER_API_URL
        self.model = VLM_MODEL
        
        print("✓ Image Analyzer initialized")
        print(f"  → Using model: {self.model}\n")
    
    def is_useful_image(self, image: Image.Image) -> bool:
        """
        Determine if an image is worth analyzing.
        Filters out tiny images, decorative elements, and blank images.
        
        Args:
            image: PIL Image object
            
        Returns:
            True if image should be analyzed, False otherwise
        """
        width, height = image.size
        
        # Filter tiny images (likely decorative)
        if width < MIN_IMAGE_SIZE or height < MIN_IMAGE_SIZE:
            return False
        
        # Filter blank/near-blank images
        gray_array = np.array(image.convert("L"))
        if gray_array.std() < MIN_IMAGE_VARIANCE:
            return False
        
        return True
    
    def image_to_base64(self, image: Image.Image) -> str:
        """
        Convert PIL Image to base64 string for API transmission.
        
        Args:
            image: PIL Image object
            
        Returns:
            Base64-encoded PNG string
        """
        buffer = io.BytesIO()
        image.save(buffer, format="PNG")
        return base64.b64encode(buffer.getvalue()).decode("utf-8")
    
    def analyze_with_vision_model(self, image: Image.Image) -> str:
        """
        Analyze image using vision-language model via OpenRouter.
        
        Args:
            image: PIL Image object to analyze
            
        Returns:
            Human-readable description of the image content
        """
        image_b64 = self.image_to_base64(image)
        
        payload = {
            "model": self.model,
            "messages": [
                {
                    "role": "user",
                    "content": [
                        {"type": "text", "text": VISION_ANALYSIS_PROMPT},
                        {
                            "type": "image_url",
                            "image_url": {
                                "url": f"data:image/png;base64,{image_b64}"
                            }
                        }
                    ]
                }
            ],
            "temperature": VLM_TEMPERATURE,
            "max_tokens": VLM_MAX_TOKENS
        }
        
        headers = {
            "Authorization": f"Bearer {self.api_key}",
            "Content-Type": "application/json"
        }
        
        try:
            response = requests.post(
                self.api_url,
                json=payload,
                headers=headers,
                timeout=VLM_TIMEOUT
            )
            
            if response.status_code != 200:
                error_msg = f"API error {response.status_code}"
                if response.text:
                    error_msg += f": {response.text[:200]}"
                return f"[VLM ERROR: {error_msg}]"
            
            result = response.json()
            return result["choices"][0]["message"]["content"].strip()
            
        except requests.exceptions.Timeout:
            return "[VLM ERROR: Request timeout]"
        except requests.exceptions.RequestException as e:
            return f"[VLM ERROR: {str(e)}]"
        except (KeyError, IndexError) as e:
            return f"[VLM ERROR: Invalid response format - {str(e)}]"
    
    def extract_text_with_ocr(self, image: Image.Image) -> Optional[str]:
        """
        Extract text from image using Tesseract OCR.
        
        Args:
            image: PIL Image object
            
        Returns:
            Extracted text if successful and substantial, None otherwise
        """
        try:
            text = pytesseract.image_to_string(image).strip()
            
            # Only return text if it's substantial
            if text and len(text) > 30:
                return text
            
            return None
            
        except Exception as e:
            print(f"  ⚠ OCR failed: {str(e)}")
            return None
    
    def analyze_image(self, image: Image.Image, image_number: int) -> str:
        """
        Perform complete image analysis: vision model + OCR.
        
        Args:
            image: PIL Image object to analyze
            image_number: Sequential number for this image
            
        Returns:
            Formatted analysis result including vision interpretation and OCR text
        """
        # Get vision model analysis
        vision_description = self.analyze_with_vision_model(image)
        
        # Attempt OCR extraction
        ocr_text = self.extract_text_with_ocr(image)
        
        # Format the result
        result = (
            f"\n{'=' * 60}\n"
            f"[IMAGE {image_number} – AI INTERPRETATION]\n"
            f"{'=' * 60}\n\n"
            f"{vision_description}\n"
        )
        
        if ocr_text:
            result += (
                f"\n[OCR EXTRACTED TEXT]\n"
                f"{ocr_text}\n"
            )
        
        result += f"{'=' * 60}\n"
        
        return result