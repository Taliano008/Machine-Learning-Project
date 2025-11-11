"""
File Validation
"""
import os
from pathlib import Path
from typing import Tuple, Optional, Dict, Any
import pandas as pd
import PyPDF2
from config.settings import settings
from utils.logger import get_logger

logger = get_logger(__name__)


class FileValidator:
    """Validate uploaded files"""
    
    @staticmethod
    def validate_file_size(file_path: Path) -> Tuple[bool, Optional[str]]:
        """Validate file size"""
        try:
            file_size = os.path.getsize(file_path)
            
            if file_size > settings.max_file_size_bytes:
                size_mb = file_size / (1024 * 1024)
                return False, f"File size ({size_mb:.2f} MB) exceeds maximum ({settings.MAX_FILE_SIZE_MB} MB)"
            
            if file_size == 0:
                return False, "File is empty"
            
            return True, None
            
        except Exception as e:
            return False, f"Error checking file size: {str(e)}"
    
    @staticmethod
    def validate_pdf(file) -> Tuple[bool, Optional[str], Optional[Dict[str, Any]]]:
        """
        Validate PDF file
        
        Args:
            file: Uploaded file object
            
        Returns:
            (is_valid, error_message, metadata)
        """
        try:
            # Read PDF
            pdf_reader = PyPDF2.PdfReader(file)
            
            # Check if encrypted
            if pdf_reader.is_encrypted:
                return False, "PDF is encrypted", None
            
            num_pages = len(pdf_reader.pages)
            
            if num_pages == 0:
                return False, "PDF has no pages", None
            
            # Try to extract text from first page
            first_page_text = pdf_reader.pages[0].extract_text()
            
            if not first_page_text or len(first_page_text.strip()) < 10:
                return False, "PDF appears to be empty or image-only", None
            
            metadata = {
                "num_pages": num_pages,
                "file_size_mb": len(file.getvalue()) / (1024 * 1024),
                "has_text": True
            }
            
            return True, None, metadata
            
        except Exception as e:
            logger.error(f"PDF validation error: {e}")
            return False, f"Error reading PDF: {str(e)}", None
    
    @staticmethod
    def validate_csv(file) -> Tuple[bool, Optional[str], Optional[Dict[str, Any]]]:
        """
        Validate CSV/Excel file
        
        Args:
            file: Uploaded file object
            
        Returns:
            (is_valid, error_message, metadata)
        """
        try:
            # Determine file type
            filename = file.name
            extension = Path(filename).suffix.lower()
            
            # Read file
            if extension == '.csv':
                for encoding in ['utf-8', 'latin-1', 'iso-8859-1', 'cp1252']:
                    try:
                        df = pd.read_csv(file, encoding=encoding, nrows=5)
                        break
                    except UnicodeDecodeError:
                        continue
                else:
                    return False, "Unable to read CSV with common encodings", None
            
            elif extension in ['.xlsx', '.xls']:
                df = pd.read_excel(file, nrows=5)
            
            else:
                return False, f"Unsupported file extension: {extension}", None
            
            # Validate data structure
            if df.empty:
                return False, "File is empty", None
            
            if len(df.columns) == 0:
                return False, "File has no columns", None
            
            # Read full file for metadata
            file.seek(0)  # Reset file pointer
            if extension == '.csv':
                df_full = pd.read_csv(file, encoding=encoding)
            else:
                df_full = pd.read_excel(file)
            
            metadata = {
                "num_rows": len(df_full),
                "num_columns": len(df_full.columns),
                "columns": df_full.columns.tolist(),
                "file_size_mb": len(file.getvalue()) / (1024 * 1024)
            }
            
            return True, None, metadata
            
        except Exception as e:
            logger.error(f"CSV validation error: {e}")
            return False, f"Error reading file: {str(e)}", None