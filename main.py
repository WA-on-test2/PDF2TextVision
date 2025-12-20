"""
Main entry point for PDF to Text with Vision converter.
Provides command-line interface for converting PDFs.
"""

import os
import sys
import argparse
from pathlib import Path

from src.converter import PDFToTextWithVision


def get_api_key(args_api_key: str = None) -> str:
    """
    Get API key from arguments or environment variable.
    
    Args:
        args_api_key: API key passed as command-line argument
        
    Returns:
        API key string
        
    Raises:
        ValueError: If no API key is found
    """
    if args_api_key:
        return args_api_key
    
    env_key = os.getenv("OPENROUTER_API_KEY")
    if env_key:
        return env_key
    
    raise ValueError(
        "No API key provided. Please either:\n"
        "  1. Set OPENROUTER_API_KEY environment variable, or\n"
        "  2. Use --api-key argument"
    )


def validate_paths(pdf_path: str, output_path: str) -> tuple:
    """
    Validate input and output paths.
    
    Args:
        pdf_path: Path to input PDF
        output_path: Path to output text file
        
    Returns:
        Tuple of (pdf_path, output_path) as Path objects
        
    Raises:
        FileNotFoundError: If PDF doesn't exist
    """
    pdf_file = Path(pdf_path)
    
    if not pdf_file.exists():
        raise FileNotFoundError(f"PDF file not found: {pdf_path}")
    
    if not pdf_file.suffix.lower() == ".pdf":
        raise ValueError(f"Input file must be a PDF: {pdf_path}")
    
    output_file = Path(output_path)
    
    # Create output directory if it doesn't exist
    output_file.parent.mkdir(parents=True, exist_ok=True)
    
    return pdf_file, output_file


def main():
    """Main function for command-line interface."""
    parser = argparse.ArgumentParser(
        description="Convert PDF to text with AI-powered image analysis",
        formatter_class=argparse.RawDescriptionHelpFormatter,
        epilog="""
Examples:
  # Using environment variable for API key
  export OPENROUTER_API_KEY="your-api-key"
  python main.py document.pdf output.txt
  
  # Using command-line argument for API key
  python main.py document.pdf output.txt --api-key YOUR_KEY
  
  # With custom output directory
  python main.py input.pdf outputs/result.txt
        """
    )
    
    parser.add_argument(
        "pdf_path",
        help="Path to input PDF file"
    )
    
    parser.add_argument(
        "output_path",
        help="Path to output text file"
    )
    
    parser.add_argument(
        "--api-key",
        help="OpenRouter API key (or set OPENROUTER_API_KEY env variable)",
        default=None
    )
    
    args = parser.parse_args()
    
    try:
        # Get and validate API key
        api_key = get_api_key(args.api_key)
        
        # Validate paths
        pdf_file, output_file = validate_paths(args.pdf_path, args.output_path)
        
        # Create converter and process
        converter = PDFToTextWithVision(api_key=api_key)
        converter.convert(str(pdf_file), str(output_file))
        
        return 0
        
    except ValueError as e:
        print(f"\n❌ Error: {str(e)}\n", file=sys.stderr)
        return 1
    
    except FileNotFoundError as e:
        print(f"\n❌ Error: {str(e)}\n", file=sys.stderr)
        return 1
    
    except KeyboardInterrupt:
        print("\n\n⚠ Conversion interrupted by user\n", file=sys.stderr)
        return 130
    
    except Exception as e:
        print(f"\n❌ Unexpected error: {str(e)}\n", file=sys.stderr)
        import traceback
        traceback.print_exc()
        return 1


if __name__ == "__main__":
    sys.exit(main())
