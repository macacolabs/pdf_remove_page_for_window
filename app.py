import os
import sys
import tkinter as tk
from pathlib import Path
from tkinter import filedialog, messagebox, ttk

from page_parser import PageSelectionError, parse_pages
from pdf_service import PdfProcessingError, inspect_pdf, remove_pages


APP_TITLE = "PDF 페이지 지우개"


class PdfPageRemoverApp(tk.Tk):
    def __init__(self) -> None:
        super().__init__()
        self.title(APP_TITLE)
        self.geometry("620x405")
        self.minsize(560, 390)
        self.source_path = tk.StringVar()
        self.page_text = tk.StringVar()
        self.password = tk.StringVar()
        self.status = tk.StringVar(value="PDF 파일을 선택해 주세요.")
        self.total_pages = 0
        self.encrypted = False
        self._build_ui()

    def _build_ui(self) -> None:
        root = ttk.Frame(self, padding=24)
        root.pack(fill="both", expand=True)

        ttk.Label(root, text=APP_TITLE, font=("맑은 고딕", 19, "bold")).pack(anchor="w")
        ttk.Label(
            root,
            text="원본은 그대로 두고, 선택한 페이지만 제외한 새 PDF를 만듭니다.",
        ).pack(anchor="w", pady=(5, 22))

        ttk.Label(root, text="1. PDF 파일").pack(anchor="w")
        file_row = ttk.Frame(root)
        file_row.pack(fill="x", pady=(6, 16))
        ttk.Entry(file_row, textvariable=self.source_path, state="readonly").pack(
            side="left", fill="x", expand=True
        )
        ttk.Button(file_row, text="파일 선택", command=self.choose_file).pack(side="left", padx=(8, 0))

        ttk.Label(root, text="2. 삭제할 페이지").pack(anchor="w")
        ttk.Entry(root, textvariable=self.page_text, font=("맑은 고딕", 11)).pack(
            fill="x", pady=(6, 3)
        )
        ttk.Label(root, text="예: 2페이지와 5~7페이지 삭제 → 2,5-7", foreground="#555555").pack(anchor="w")

        self.password_frame = ttk.Frame(root)
        ttk.Label(self.password_frame, text="PDF 비밀번호").pack(anchor="w")
        ttk.Entry(self.password_frame, textvariable=self.password, show="●").pack(fill="x", pady=(6, 0))

        ttk.Separator(root).pack(fill="x", pady=18)
        ttk.Label(root, textvariable=self.status, foreground="#244f8f").pack(anchor="w")
        ttk.Button(root, text="새 PDF로 저장", command=self.save_pdf).pack(
            fill="x", ipady=7, pady=(14, 0)
        )

    def choose_file(self) -> None:
        selected = filedialog.askopenfilename(
            title="PDF 파일 선택", filetypes=[("PDF 파일", "*.pdf")]
        )
        if not selected:
            return
        try:
            total, encrypted = inspect_pdf(selected)
        except PdfProcessingError as exc:
            messagebox.showerror(APP_TITLE, str(exc))
            return

        self.source_path.set(selected)
        self.total_pages = total
        self.encrypted = encrypted
        self.status.set(f"총 {total}페이지" + (" · 비밀번호 필요" if encrypted else ""))
        if encrypted:
            self.password_frame.pack(fill="x", before=self.password_frame.master.winfo_children()[-2], pady=(14, 0))
        else:
            self.password_frame.pack_forget()
            self.password.set("")

    def save_pdf(self) -> None:
        source = self.source_path.get()
        if not source:
            messagebox.showwarning(APP_TITLE, "먼저 PDF 파일을 선택해 주세요.")
            return
        try:
            pages = parse_pages(self.page_text.get(), self.total_pages)
        except PageSelectionError as exc:
            messagebox.showwarning(APP_TITLE, str(exc))
            return

        source_path = Path(source)
        suggested = f"{source_path.stem}_페이지삭제.pdf"
        destination = filedialog.asksaveasfilename(
            title="새 PDF 저장",
            initialdir=source_path.parent,
            initialfile=suggested,
            defaultextension=".pdf",
            filetypes=[("PDF 파일", "*.pdf")],
        )
        if not destination:
            return
        if Path(destination).resolve() == source_path.resolve():
            messagebox.showwarning(APP_TITLE, "원본과 다른 파일 이름으로 저장해 주세요.")
            return

        self.status.set("PDF를 처리하고 있습니다...")
        self.update_idletasks()
        try:
            remaining = remove_pages(source, destination, pages, self.password.get())
        except PdfProcessingError as exc:
            self.status.set("저장하지 못했습니다.")
            messagebox.showerror(APP_TITLE, str(exc))
            return

        self.status.set(f"완료 · {remaining}페이지가 남았습니다.")
        if messagebox.askyesno(APP_TITLE, "새 PDF를 저장했습니다.\n저장된 폴더를 열까요?"):
            self._open_folder(Path(destination).parent)

    @staticmethod
    def _open_folder(path: Path) -> None:
        if sys.platform == "win32":
            os.startfile(path)  # type: ignore[attr-defined]
        elif sys.platform == "darwin":
            os.system(f'open "{path}"')


if __name__ == "__main__":
    app = PdfPageRemoverApp()
    app.mainloop()
