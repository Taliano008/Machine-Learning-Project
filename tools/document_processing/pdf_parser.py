"""
PDF Parsing
"""
import PyPDF2
import pdfplumber
from pathlib import Path
from typing import Dict, Any, List
import re
from utils.logger import get_logger

logger = get_logger(__name__)


class PDFParser:
    """Parse PDF questionnaires"""
    
    def extract_text(self, pdf_path: Path, method: str = 'pdfplumber') -> str:
        """
        Extract text from PDF
        
        Args:
            pdf_path: Path to PDF
            method: Extraction method ('pdfplumber' or 'pypdf2')
            
        Returns:
            Extracted text
        """
        text_content = []
        
        try:
            if method == 'pdfplumber':
                with pdfplumber.open(pdf_path) as pdf:
                    for page in pdf.pages:
                        page_text = page.extract_text()
                        if page_text:
                            text_content.append(page_text)
            else:
                with open(pdf_path, 'rb') as file:
                    pdf_reader = PyPDF2.PdfReader(file)
                    for page in pdf_reader.pages:
                        page_text = page.extract_text()
                        if page_text:
                            text_content.append(page_text)
            
            return '\n\n'.join(text_content)
            
        except Exception as e:
            logger.error(f"Error extracting PDF text: {e}")
            raise
    
    def parse_structure(self, text_content: str) -> Dict[str, Any]:
        """
        Parse questionnaire structure
        
        Args:
            text_content: Extracted text
            
        Returns:
            Dictionary with structure
        """
        structure = {
            "sections": [],
            "questions": [],
            "metadata": {}
        }
        
        # Extract questions
        question_patterns = [
            r'(?:Question|Q)\s+(\d+)[:.)]?\s*(.+?)(?=(?:Question|Q)\s+\d+|$)',
            r'^(\d+)\.\s+(.+?)(?=^\d+\.|$)',
        ]
        
        questions_found = []
        for pattern in question_patterns:
            matches = re.finditer(pattern, text_content, re.MULTILINE | re.DOTALL)
            for match in matches:
                question_id = match.group(1)
                question_text = match.group(2).strip()
                
                if 10 < len(question_text) < 500:
                    questions_found.append({
                        "id": question_id,
                        "text": question_text,
                        "type": self._infer_question_type(question_text)
                    })
        
        # Remove duplicates
        seen = set()
        for q in questions_found:
            if q["text"] not in seen:
                structure["questions"].append(q)
                seen.add(q["text"])
        
        logger.info(f"Parsed {len(structure['questions'])} questions")
        
        return structure
    
    def _infer_question_type(self, question_text: str) -> str:
        """Infer question type from text"""
        text_lower = question_text.lower()
        
        # Likert scale
        likert_patterns = ['strongly agree', 'strongly disagree', 'scale of']
        if any(p in text_lower for p in likert_patterns):
            return 'likert_scale'
        
        # Multiple choice
        mc_patterns = ['select one', 'choose one', 'select all']
        if any(p in text_lower for p in mc_patterns):
            return 'multiple_choice'
        
        # Yes/No
        yn_patterns = ['yes/no', 'yes or no']
        if any(p in text_lower for p in yn_patterns):
            return 'yes_no'
        
        # Open-ended
        open_patterns = ['explain', 'describe', 'why', 'how']
        if any(p in text_lower for p in open_patterns):
            return 'open_ended'
        
        return 'general'