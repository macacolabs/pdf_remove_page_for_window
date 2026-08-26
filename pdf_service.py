from pathlib import Path
from tempfile import NamedTemporaryFile

from pypdf import PdfReader, PdfWriter
from pypdf.errors import PdfReadError


class PdfProcessingError(Exception):
    """사용자에게 보여 줄 수 있는 PDF 처리 오류입니다."""


def inspect_pdf(path: str) -> tuple[int, bool]:
    try:
        reader = PdfReader(path)
        return len(reader.pages), reader.is_encrypted
    except (PdfReadError, OSError, ValueError) as exc:
        raise PdfProcessingError("PDF 파일을 열 수 없습니다. 손상된 파일인지 확인해 주세요.") from exc


def remove_pages(
    source: str,
    destination: str,
    pages_to_remove: list[int],
    password: str = "",
) -> int:
    source_path = Path(source)
    destination_path = Path(destination)

    try:
        reader = PdfReader(source_path)
        if reader.is_encrypted:
            if not password or reader.decrypt(password) == 0:
                raise PdfProcessingError("PDF 비밀번호가 올바르지 않습니다.")

        removed = set(pages_to_remove)
        if len(removed) >= len(reader.pages):
            raise PdfProcessingError("모든 페이지를 삭제할 수는 없습니다.")

        writer = PdfWriter()
        for index, page in enumerate(reader.pages):
            if index not in removed:
                writer.add_page(page)

        if reader.metadata:
            metadata = {
                key: str(value)
                for key, value in reader.metadata.items()
                if key and value is not None
            }
            writer.add_metadata(metadata)

        destination_path.parent.mkdir(parents=True, exist_ok=True)
        with NamedTemporaryFile(
            mode="wb", suffix=".pdf", prefix="pdf_page_remover_",
            dir=destination_path.parent, delete=False
        ) as temp_file:
            temp_path = Path(temp_file.name)
            writer.write(temp_file)

        # 저장된 파일을 다시 열어 페이지 수를 확인한 뒤 최종 파일로 이동합니다.
        expected_pages = len(reader.pages) - len(removed)
        verified = PdfReader(temp_path)
        if len(verified.pages) != expected_pages:
            temp_path.unlink(missing_ok=True)
            raise PdfProcessingError("저장된 PDF를 검증하지 못했습니다.")

        temp_path.replace(destination_path)
        return expected_pages
    except PdfProcessingError:
        raise
    except (PdfReadError, OSError, ValueError) as exc:
        raise PdfProcessingError("PDF를 처리하는 중 오류가 발생했습니다.") from exc
