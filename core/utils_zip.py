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
            entry = zipfile.ZipInfo(filename, date_time=(1980, 1, 1, 0, 0, 0))
            zipf.writestr(entry, content, compress_type=zipfile.ZIP_DEFLATED)

    return buffer.getvalue()
