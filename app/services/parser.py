import fitz
import docx
import io

def parse_document(file_content, filename):
    filename = filename.lower()

    if filename.endswith(".pdf"):
        doc = fitz.open(stream=file_content, filetype="pdf")
        text_blocks = []
        for page in doc:
            # "blocks" helps preserve some structural layout which is good for logistics docs
            blocks = page.get_text("blocks")
            for b in blocks:
                text_blocks.append(b[4]) # index 4 is the text
        return "\n".join(text_blocks)

    elif filename.endswith(".docx"):
        doc = docx.Document(io.BytesIO(file_content))
        return "\n".join([p.text for p in doc.paragraphs])

    elif filename.endswith(".txt"):
        return file_content.decode("utf-8", errors="ignore")

    return ""


