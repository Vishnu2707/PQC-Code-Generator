import io
import zipfile


def make_zip_from_files(files_dict: dict) -> bytes:
    """
    Creates a ZIP archive (in memory) from a dict:
        { "filename": "content", ... }

    Returns raw ZIP bytes.
    """
    buffer = io.BytesIO()

    with zipfile.ZipFile(buffer, "w", zipfile.ZIP_DEFLATED) as zipf:
        for filename, content in files_dict.items():
            zipf.writestr(filename, content)

    return buffer.getvalue()
