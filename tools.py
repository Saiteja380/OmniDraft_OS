from crewai.tools import tool
from docx import Document
import os
import time

@tool("Document Writer Tool")
def write_word_document(title: str, content: str) -> str:
    """
    Creates and saves a Microsoft Word (.docx) document.
    ALWAYS use this tool to generate the final output file for the user.
    """
    try:
        doc = Document()
        doc.add_heading(title, 0)
        doc.add_paragraph(content)
        
        # Create a unique filename using a timestamp to avoid overwrites
        safe_title = title.replace(' ', '_').lower()[:20]
        filename = f"{safe_title}_{int(time.time())}.docx"
        
        # Save in the current working directory
        filepath = os.path.join(os.getcwd(), filename)
        doc.save(filepath)
        
        return f"SUCCESS: Document successfully saved locally at {filepath}"
    except Exception as e:
        return f"FAILED to create document. Error: {str(e)}"