import os
import re
import pandas as pd
from markitdown import MarkItDown

md = MarkItDown()


def extract_phone(text):
    patterns = [
        r'\+91[\s\-]?\d{10}',
        r'\+\d{1,3}[\s\-]?\d{8,15}',
        r'\b\d{10}\b'
    ]

    for pattern in patterns:
        match = re.search(pattern, text)
        if match:
            return match.group()

    return ""


def extract_email(text):
    match = re.search(
        r'[A-Za-z0-9._%+-]+@[A-Za-z0-9.-]+\.[A-Za-z]{2,}',
        text
    )
    return match.group() if match else ""


def extract_unformatted_name(file_path):
    import fitz

    doc = fitz.open(file_path)

    page = doc[0]

    blocks = page.get_textpage()

    return blocks.extractBLOCKS()[0][4].split("\n")[0]


def extract_name(text):
    lines = [
        line.strip()
        for line in text.splitlines()
        if line.strip()
    ]

    # Usually candidate name is in first few lines
    for line in lines[:10]:

        # Skip contact lines
        if '@' in line:
            continue

        if re.search(r'\d', line):
            continue

        words = line.split()

        if 2 <= len(words) <= 4:
            return line

    return ""


def parse_resume(file_path):
    result = md.convert(file_path)

    text = result.text_content

    os.remove(file_path + '.txt')

    name = extract_name(text)

    return {
        "name": name if name else extract_unformatted_name(file_path),
        "mobile": extract_phone(text),
        "email": extract_email(text),
        "file": os.path.basename(file_path)
    }


def process_folder(folder_path):
    records = []

    for filename in os.listdir(folder_path):

        if filename.lower().endswith(
            (".pdf", ".docx", ".doc", ".txt")
        ):
            try:
                file_path = os.path.join(folder_path, filename)

                data = parse_resume(file_path)

                records.append(data)

                print(f"Processed: {filename}")

            except Exception as e:
                print(f"Failed: {filename} -> {e}")

    df = pd.DataFrame(records)

    output_file = "candidates.xlsx"

    df.to_excel(output_file, index=False)

    print(f"Saved to {output_file}")


if __name__ == "__main__":
    process_folder("resumes")
