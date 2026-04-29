"""
Resume parser — extracts plain text from uploaded PDF or DOCX resumes.
Place this file at: users/resume_parser.py
"""

def extract_resume_text(file_field):
    """
    Accepts a Django FileField (user.resume) and returns extracted plain text.
    Supports PDF and DOCX. Falls back gracefully if libraries not installed.
    """
    if not file_field:
        return ''

    filename = file_field.name.lower()
    text = ''

    try:
        file_field.seek(0)
        content = file_field.read()
        file_field.seek(0)

        if filename.endswith('.pdf'):
            text = _extract_pdf(content)
        elif filename.endswith('.docx'):
            text = _extract_docx(content)
        elif filename.endswith('.txt'):
            text = content.decode('utf-8', errors='ignore')
        else:
            text = ''

    except Exception as e:
        print(f'[Resume Parser] Error extracting text: {e}')
        text = ''

    # Clean up whitespace
    lines = [l.strip() for l in text.splitlines() if l.strip()]
    return '\n'.join(lines)


def _extract_pdf(content):
    """Extract text from PDF bytes."""
    try:
        import pypdf
        import io
        reader = pypdf.PdfReader(io.BytesIO(content))
        pages = [page.extract_text() or '' for page in reader.pages]
        return '\n'.join(pages)
    except ImportError:
        pass

    try:
        import PyPDF2
        import io
        reader = PyPDF2.PdfReader(io.BytesIO(content))
        pages = [page.extract_text() or '' for page in reader.pages]
        return '\n'.join(pages)
    except ImportError:
        pass

    try:
        import pdfminer.high_level
        import io
        return pdfminer.high_level.extract_text(io.BytesIO(content))
    except ImportError:
        pass

    return '[PDF uploaded but text extraction library not installed. Run: pip install pypdf]'


def _extract_docx(content):
    """Extract text from DOCX bytes."""
    try:
        import docx
        import io
        doc = docx.Document(io.BytesIO(content))
        return '\n'.join([para.text for para in doc.paragraphs])
    except ImportError:
        pass

    try:
        import mammoth
        import io
        result = mammoth.extract_raw_text(io.BytesIO(content))
        return result.value
    except ImportError:
        pass

    return '[DOCX uploaded but text extraction library not installed. Run: pip install python-docx]'