"""
Document Processing Service
"""
import os
from typing import List, Dict, Any
import pypdf
from docx import Document as DocxDocument


class DocumentProcessor:
    def extract_text(self, file_path: str, file_type: str) -> str:
        if file_type == ".pdf":
            return self._extract_pdf(file_path)
        elif file_type == ".docx":
            return self._extract_docx(file_path)
        elif file_type in [".txt", ".md"]:
            return self._extract_text(file_path)
        else:
            raise ValueError(f"Unsupported file type: {file_type}")
    
    def _extract_pdf(self, file_path: str) -> str:
        text = ""
        with open(file_path, "rb") as file:
            pdf = pypdf.PdfReader(file)
            for page in pdf.pages:
                text += page.extract_text() + "\n"
        return text
    
    def _extract_docx(self, file_path: str) -> str:
        doc = DocxDocument(file_path)
        return "\n".join([para.text for para in doc.paragraphs])
    
    def _extract_text(self, file_path: str) -> str:
        with open(file_path, "r", encoding="utf-8") as file:
            return file.read()
    
    def chunk_text(self, text: str, chunk_size: int = 1000, overlap: int = 200) -> List[Dict[str, Any]]:
        chunks = []
        start = 0
        index = 0
        
        while start < len(text):
            end = start + chunk_size
            chunk_text = text[start:end]
            
            if chunk_text.strip():
                chunks.append({
                    "index": index,
                    "content": chunk_text,
                    "start": start,
                    "end": end
                })
                index += 1
            
            start = end - overlap
        
        return chunks


document_processor = DocumentProcessor()
