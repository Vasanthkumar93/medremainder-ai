import os


def extract_text(path):
    try:
        import easyocr
        reader = easyocr.Reader(['en'], gpu=False, verbose=False)
        results = reader.readtext(path, detail=0)
        return '\n'.join(results).strip()
    except Exception as exc:
        raise RuntimeError(f'OCR processing failed: {exc}')
