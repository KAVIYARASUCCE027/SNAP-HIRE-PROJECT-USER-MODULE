import fitz  # PyMuPDF
import docx
import re
import os

class ResumeParser:
    @staticmethod
    def extract_text(file_path):
        """Extract text from PDF or DOCX file."""
        extension = os.path.splitext(file_path)[1].lower()
        if extension == '.pdf':
            return ResumeParser._extract_from_pdf(file_path)
        elif extension == '.docx':
            return ResumeParser._extract_from_docx(file_path)
        else:
            raise ValueError(f"Unsupported file format: {extension}")

    @staticmethod
    def _extract_from_pdf(file_path):
        """Extract text from PDF using PyMuPDF."""
        text = ""
        with fitz.open(file_path) as doc:
            for page in doc:
                text += page.get_text()
        return ResumeParser.clean_text(text)

    @staticmethod
    def _extract_from_docx(file_path):
        """Extract text from DOCX using python-docx."""
        doc = docx.Document(file_path)
        text = "\n".join([para.text for para in doc.paragraphs])
        return ResumeParser.clean_text(text)

    @staticmethod
    def clean_text(text):
        """Clean and normalize extracted text."""
        # Remove extra whitespace
        text = re.sub(r'\s+', ' ', text)
        # Remove non-ASCII characters
        text = text.encode('ascii', 'ignore').decode('ascii')
        return text.strip()

    @staticmethod
    def get_sections(text):
        """Identify key sections in the resume."""
        sections = {
            "education": False,
            "experience": False,
            "projects": False,
            "skills": False
        }
        
        # Section keyword patterns
        patterns = {
            "education": r'(education|academic|qualification|university|college|school)',
            "experience": r'(experience|work|employment|history|professional|career)',
            "projects": r'(projects|personal projects|technical projects|portfolio)',
            "skills": r'(skills|technical skills|key skills|competencies|expertise|tools)'
        }
        
        for section, pattern in patterns.items():
            if re.search(pattern, text, re.IGNORECASE):
                sections[section] = True
                
        return sections
