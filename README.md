# PDF 페이지 지우개

지정한 페이지만 제외한 새 PDF를 만드는 Windows용 데스크톱 프로그램입니다. 원본 PDF는 수정하지 않습니다.

## 주요 기능

- PDF 파일 선택 및 전체 페이지 수 확인
- 단일 페이지, 여러 페이지, 페이지 범위 삭제
- 암호화된 PDF의 비밀번호 입력 지원
- 원본과 다른 파일로 저장하도록 보호
- 저장 후 생성된 PDF를 다시 열어 페이지 수 검증
- Python 없이 실행할 수 있는 단일 Windows 실행 파일 생성

## 사용 방법

배포받은 `PDF_Page_Remover.exe`를 더블클릭합니다. 별도 설치는 필요하지 않습니다.

1. `파일 선택`을 눌러 PDF를 선택합니다.
2. 삭제할 페이지를 입력합니다. 예: `2,5-7`
3. `새 PDF로 저장`을 누르고 저장 위치와 파일명을 선택합니다.

페이지 번호는 1부터 시작합니다. 공백은 무시하며, 중복 페이지는 한 번만 처리됩니다. 모든 페이지를 삭제할 수는 없습니다.

암호화된 PDF를 선택하면 비밀번호 입력란이 표시됩니다. 비밀번호가 올바르지 않으면 저장되지 않습니다.

## Windows 실행 파일 만들기

Windows에서 프로젝트 폴더의 `build_windows.bat`를 관리자 권한으로 실행합니다.

- Python이 설치되어 있지 않으면 공식 Python 3.12.10을 현재 사용자 계정에 설치합니다.
- 다운로드한 Python 설치 파일의 공식 디지털 서명을 확인한 뒤 설치합니다.
- PyInstaller로 `dist\PDF_Page_Remover.exe`를 생성합니다.

Python 자동 설치와 빌드에는 인터넷 연결이 필요합니다. 빌드가 완료된 실행 파일을 사용할 때는 Python이나 인터넷 연결이 필요하지 않으며 관리자 권한도 요구하지 않습니다.

## 개발 환경에서 실행

Python과 `pip`가 설치된 Windows 환경에서 실행합니다.

```powershell
py -m pip install -r requirements.txt
py app.py
```

테스트 실행:

```powershell
py -m unittest discover -s tests
```

Windows 실행 파일을 직접 빌드하려면 다음 의존성도 설치합니다.

```powershell
py -m pip install -r requirements-build.txt
py -m PyInstaller --noconfirm --clean --onefile --windowed --name "PDF_Page_Remover" app.py
```

## 프로젝트 구조

| 파일 | 설명 |
| --- | --- |
| `app.py` | Tkinter 기반 GUI 및 사용자 흐름 |
| `page_parser.py` | 페이지 입력 형식 검증 및 페이지 인덱스 변환 |
| `pdf_service.py` | PDF 열기, 페이지 제거, 메타데이터 보존, 결과 검증 |
| `tests/test_page_parser.py` | 페이지 입력 파서 테스트 |
| `build_windows.bat` | Python 확인 및 Windows 실행 파일 빌드 |

## 제한 사항

- 전자 서명된 PDF는 페이지를 변경하면 기존 서명이 유효하지 않을 수 있습니다.
- 북마크, 첨부 파일, 대화형 양식 등 고급 PDF 기능은 새 파일에서 유지되지 않을 수 있습니다.
- 원본 파일은 변경하지 않지만, 저장 대상 경로에 같은 이름의 파일이 있으면 덮어쓸 수 있으므로 저장 위치를 확인해 주세요.
