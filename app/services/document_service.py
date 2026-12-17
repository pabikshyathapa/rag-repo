
import pymupdf


def extract_text(file_content: bytes, file_extension: str) -> str:
    """
    Extract text from a PDF or TXT document.

    Args:
        file_content: The uploaded file's contents in bytes.
        file_extension: The uploaded file extension.

    Returns:
        Extracted text as a string.
    """

    if file_extension == ".pdf":
        # Open the PDF from its in-memory bytes
        pdf_document = pymupdf.open(
            stream=file_content,
            filetype="pdf"
        )

        extracted_text = ""

        # Extract text from every page
        for page in pdf_document:
            extracted_text += page.get_text() + "\n"

        pdf_document.close()

        return extracted_text.strip()

    elif file_extension == ".txt":
        # Convert file bytes into readable text
        return file_content.decode("utf-8", errors="replace").strip()

    else:
        raise ValueError("Only PDF and TXT files are supported.")
