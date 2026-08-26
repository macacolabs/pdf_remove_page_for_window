import re


class PageSelectionError(ValueError):
    """사용자가 입력한 페이지 범위가 올바르지 않을 때 발생합니다."""


def parse_pages(text: str, total_pages: int) -> list[int]:
    """'1, 3-5, 8' 형식을 0부터 시작하는 페이지 인덱스로 변환합니다."""
    normalized = text.strip().replace(" ", "")
    if not normalized:
        raise PageSelectionError("삭제할 페이지를 입력해 주세요.")

    if not re.fullmatch(r"[0-9,-]+", normalized):
        raise PageSelectionError("페이지는 1,3-5,8 같은 형식으로 입력해 주세요.")

    selected: set[int] = set()
    for token in normalized.split(","):
        if not token:
            raise PageSelectionError("쉼표 앞뒤의 페이지 번호를 확인해 주세요.")

        if "-" in token:
            if token.count("-") != 1:
                raise PageSelectionError(f"'{token}' 범위를 확인해 주세요.")
            start_text, end_text = token.split("-")
            if not start_text or not end_text:
                raise PageSelectionError(f"'{token}' 범위를 확인해 주세요.")
            start, end = int(start_text), int(end_text)
            if start > end:
                raise PageSelectionError(f"'{token}'의 시작 페이지가 끝 페이지보다 큽니다.")
            selected.update(range(start, end + 1))
        else:
            selected.add(int(token))

    invalid = sorted(page for page in selected if page < 1 or page > total_pages)
    if invalid:
        shown = ", ".join(map(str, invalid[:5]))
        raise PageSelectionError(
            f"페이지 번호는 1부터 {total_pages}까지만 사용할 수 있습니다: {shown}"
        )
    if len(selected) >= total_pages:
        raise PageSelectionError("모든 페이지를 삭제할 수는 없습니다.")

    return [page - 1 for page in sorted(selected)]
