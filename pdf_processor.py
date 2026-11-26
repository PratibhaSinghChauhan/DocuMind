
from pypdf import PdfReader


# Extract text from PDF
def extract_text_from_pdf(pdf_path):
    reader = PdfReader(pdf_path)

    print("Total Pages:", len(reader.pages))

    pages = []

    for page_number, page in enumerate(reader.pages):
        text = page.extract_text()

        if text:
            pages.append({
                "page": page_number + 1,
                "text": text
            })

    print("PDF text extracted successfully!")

    return pages


# Create chunks while preserving page numbers
def create_chunks(pages, chunk_size=500, overlap=50):
    chunks = []

    for page in pages:
        text = page["text"]
        start = 0

        while start < len(text):
            end = start + chunk_size

            chunks.append({
                "page": page["page"],
                "text": text[start:end]
            })

            start += chunk_size - overlap

    return chunks


# Test the functions
if __name__ == "__main__":

    pages = extract_text_from_pdf("sample.pdf")

    chunks = create_chunks(pages)

    print("Total Chunks:", len(chunks))

    for i, chunk in enumerate(chunks[:3]):
        print(f"\nChunk {i + 1}")
        print("Page:", chunk["page"])
        print("Text:", chunk["text"])
