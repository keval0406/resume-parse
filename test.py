import re

import fitz

doc = fitz.open("resumes/Purv Sinojiya.pdf")

page = doc[0]

blocks = page.get_textpage()


def extract_phone(text):
    # Normalize whitespace/newlines
    text = re.sub(r'\s+', ' ', text)

    patterns = [
        # Indian numbers with country code
        r'\+91[\s\-]?\d{5}[\s\-]?\d{5}',

        # Generic international numbers
        r'\+\d{1,3}[\s\-]?(?:\d[\s\-]?){8,15}',

        # Indian mobile with space/hyphen in middle
        r'\b[6-9]\d{4}[\s\-]?\d{5}\b',

        # Plain 10-digit mobile
        r'\b[6-9]\d{9}\b'
    ]

    for pattern in patterns:
        match = re.search(pattern, text)

        if match:
            phone = match.group().strip()

            # Normalize to digits only
            digits = re.sub(r'\D', '', phone)

            # Remove Indian country code if present
            if digits.startswith('91') and len(digits) == 12:
                digits = digits[2:]

            return digits

    return ""


def extract_email(text):
    match = re.search(
        r'[A-Za-z0-9._%+-]+@[A-Za-z0-9.-]+\.[A-Za-z]{2,}',
        text
    )
    return match.group() if match else ""


for i in range(len(blocks.extractBLOCKS())):
    if extract_phone(blocks.extractBLOCKS()[i][4]):
        print(extract_phone(blocks.extractBLOCKS()[i][4]))

    if extract_email(blocks.extractBLOCKS()[i][4]):
        print(extract_email(blocks.extractBLOCKS()[i][4]))
