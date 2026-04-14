from __future__ import annotations

import tkinter as tk
from pathlib import Path
from tkinter import filedialog, messagebox, ttk

from .epub import EpubMetadata, EpubMetadataError, read_epub_metadata
from .markdown import default_markdown_path, write_metadata_markdown


class MetadataEditorApp:
    def __init__(self, root: tk.Tk, initial_epub: str | Path | None = None) -> None:
        self.root = root
        self.root.title("epub-editor")
        self.root.minsize(720, 420)

        self.current_metadata: EpubMetadata | None = None

        self.source_var = tk.StringVar(value="No EPUB loaded.")
        self.package_var = tk.StringVar(value="-")
        self.title_var = tk.StringVar()
        self.status_var = tk.StringVar(
            value="Open an EPUB file to read its metadata and export Markdown."
        )

        self.authors_text = tk.Text(self.root, height=8, wrap="word")
        self.export_button = ttk.Button(self.root, text="Export Markdown", command=self.export_md)

        self._build_ui()
        self._set_export_enabled(False)

        if initial_epub is not None:
            self.load_epub(Path(initial_epub))

    def _build_ui(self) -> None:
        self.root.columnconfigure(1, weight=1)
        self.root.rowconfigure(4, weight=1)

        ttk.Label(self.root, text="EPUB file:").grid(row=0, column=0, sticky="nw", padx=12, pady=8)
        ttk.Label(self.root, textvariable=self.source_var).grid(
            row=0, column=1, sticky="new", padx=12, pady=8
        )

        ttk.Button(self.root, text="Open EPUB", command=self.open_epub).grid(
            row=0, column=2, sticky="e", padx=12, pady=8
        )

        ttk.Label(self.root, text="Package document:").grid(
            row=1, column=0, sticky="nw", padx=12, pady=8
        )
        ttk.Label(self.root, textvariable=self.package_var).grid(
            row=1, column=1, columnspan=2, sticky="new", padx=12, pady=8
        )

        ttk.Label(self.root, text="Title:").grid(row=2, column=0, sticky="nw", padx=12, pady=8)
        ttk.Entry(self.root, textvariable=self.title_var).grid(
            row=2, column=1, columnspan=2, sticky="ew", padx=12, pady=8
        )

        ttk.Label(self.root, text="Authors (one per line):").grid(
            row=3, column=0, sticky="nw", padx=12, pady=8
        )
        self.authors_text.grid(row=4, column=1, columnspan=2, sticky="nsew", padx=12, pady=8)

        button_row = ttk.Frame(self.root)
        button_row.grid(row=5, column=1, columnspan=2, sticky="e", padx=12, pady=8)
        self.export_button.pack(side="right")

        ttk.Separator(self.root, orient="horizontal").grid(
            row=6, column=0, columnspan=3, sticky="ew", padx=12, pady=(4, 8)
        )
        ttk.Label(self.root, textvariable=self.status_var).grid(
            row=7, column=0, columnspan=3, sticky="ew", padx=12, pady=(0, 12)
        )

    def _set_export_enabled(self, enabled: bool) -> None:
        if enabled:
            self.export_button.state(["!disabled"])
        else:
            self.export_button.state(["disabled"])

    def open_epub(self) -> None:
        epub_path = filedialog.askopenfilename(
            title="Open EPUB",
            filetypes=[("EPUB files", "*.epub"), ("All files", "*.*")],
        )
        if not epub_path:
            return

        self.load_epub(Path(epub_path))

    def load_epub(self, epub_path: Path) -> None:
        try:
            metadata = read_epub_metadata(epub_path)
        except (FileNotFoundError, OSError, EpubMetadataError) as exc:
            messagebox.showerror("Unable to read EPUB", str(exc))
            self.status_var.set(str(exc))
            return

        self.current_metadata = metadata
        self.source_var.set(str(metadata.source_path))
        self.package_var.set(metadata.package_path.as_posix())
        self.title_var.set(metadata.title or "")
        self.authors_text.delete("1.0", tk.END)
        self.authors_text.insert("1.0", "\n".join(metadata.authors))
        self.status_var.set("Metadata loaded. You can adjust the fields before exporting.")
        self._set_export_enabled(True)

    def export_md(self) -> None:
        if self.current_metadata is None:
            messagebox.showwarning("No EPUB loaded", "Open an EPUB before exporting Markdown.")
            return

        initial_path = default_markdown_path(self.current_metadata.source_path)
        output_path = filedialog.asksaveasfilename(
            title="Save Markdown",
            initialfile=initial_path.name,
            defaultextension=".md",
            filetypes=[("Markdown files", "*.md"), ("All files", "*.*")],
        )
        if not output_path:
            return

        updated_metadata = EpubMetadata(
            source_path=self.current_metadata.source_path,
            package_path=self.current_metadata.package_path,
            title=self.title_var.get().strip() or None,
            authors=tuple(self._edited_authors()),
        )

        written_path = write_metadata_markdown(updated_metadata, output_path)
        self.status_var.set(f"Markdown exported to {written_path}")
        messagebox.showinfo("Export complete", f"Markdown exported to:\n{written_path}")

    def _edited_authors(self) -> list[str]:
        raw_lines = self.authors_text.get("1.0", tk.END).splitlines()
        return [line.strip() for line in raw_lines if line.strip()]


def launch_app(initial_epub: str | Path | None = None) -> None:
    root = tk.Tk()
    MetadataEditorApp(root, initial_epub=initial_epub)
    root.mainloop()
