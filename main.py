#!/usr/bin/env python3
"""批量 PDF 转 Word（.docx）桌面工具。"""

from __future__ import annotations

import queue
import threading
import tkinter as tk
import tkinter.font as tkfont
from pathlib import Path
from tkinter import filedialog, messagebox, ttk

try:
    from pdf2docx import Converter
except ImportError:
    Converter = None  # type: ignore[misc, assignment]


# 配色
BG = "#eef2f7"
CARD = "#ffffff"
ACCENT = "#2563eb"
ACCENT_HOVER = "#1d4ed8"
TEXT = "#1e293b"
MUTED = "#64748b"
BORDER = "#e2e8f0"
SUCCESS = "#16a34a"
DANGER = "#dc2626"
STEP_BG = "#dbeafe"


class Pdf2WordApp(tk.Tk):
    def __init__(self) -> None:
        super().__init__()
        self.title("批量 PDF 转 Word")
        self.minsize(720, 720)
        self.geometry("800x820")
        self.configure(bg=BG)
        self.columnconfigure(0, weight=1)
        self.rowconfigure(0, weight=1)

        self.pdf_paths: list[Path] = []
        self.output_dir = tk.StringVar(value=str(Path.home() / "Documents"))
        self.status_text = tk.StringVar(value="就绪，请按下方步骤操作")
        self.file_count_text = tk.StringVar(value="0 个文件")
        self._worker: threading.Thread | None = None
        self._ui_queue: queue.Queue[tuple[str, object]] = queue.Queue()

        self._setup_fonts()
        self._setup_styles()
        self._build_ui()
        self._poll_queue()

    def _setup_fonts(self) -> None:
        self.font_title = tkfont.Font(family="PingFang SC", size=20, weight="bold")
        self.font_sub = tkfont.Font(family="PingFang SC", size=11)
        self.font_step = tkfont.Font(family="PingFang SC", size=12, weight="bold")
        self.font_body = tkfont.Font(family="PingFang SC", size=11)
        self.font_small = tkfont.Font(family="PingFang SC", size=10)
        self.font_btn = tkfont.Font(family="PingFang SC", size=11, weight="bold")
        self.font_badge = tkfont.Font(family="PingFang SC", size=10, weight="bold")

    def _setup_styles(self) -> None:
        style = ttk.Style(self)
        try:
            style.theme_use("clam")
        except tk.TclError:
            pass
        style.configure("TFrame", background=BG)
        style.configure("Card.TFrame", background=CARD)
        style.configure(
            "Accent.TButton",
            font=self.font_btn,
            padding=(14, 8),
            background=ACCENT,
            foreground="white",
            borderwidth=0,
        )
        style.map(
            "Accent.TButton",
            background=[("active", ACCENT_HOVER), ("disabled", "#94a3b8")],
            foreground=[("disabled", "#f8fafc")],
        )
        style.configure(
            "Ghost.TButton",
            font=self.font_body,
            padding=(10, 6),
            background=CARD,
            foreground=TEXT,
        )
        style.map("Ghost.TButton", background=[("active", "#f1f5f9")])
        style.configure(
            "TProgressbar",
            thickness=10,
            troughcolor=BORDER,
            background=ACCENT,
            borderwidth=0,
        )
        style.configure("TEntry", padding=6, fieldbackground="#f8fafc")

    def _build_ui(self) -> None:
        root = tk.Frame(self, bg=BG)
        root.grid(row=0, column=0, sticky="nsew", padx=20, pady=16)
        root.columnconfigure(0, weight=1)
        root.rowconfigure(1, weight=1)

        top = tk.Frame(root, bg=BG)
        top.grid(row=0, column=0, sticky="ew")
        self._build_header(top)
        self._build_steps_guide(top)
        self._build_step1_card(top)
        self._build_step2_card(top)

        bottom = tk.Frame(root, bg=BG)
        bottom.grid(row=1, column=0, sticky="nsew", pady=(4, 0))
        bottom.columnconfigure(0, weight=1)
        bottom.rowconfigure(0, weight=1)
        self._build_step3_card(bottom)

    def _build_header(self, parent: tk.Frame) -> None:
        header = tk.Frame(parent, bg=BG)
        header.pack(fill=tk.X, pady=(0, 12))

        title_row = tk.Frame(header, bg=BG)
        title_row.pack(fill=tk.X)
        tk.Label(
            title_row,
            text="批量 PDF 转 Word",
            font=self.font_title,
            fg=TEXT,
            bg=BG,
        ).pack(side=tk.LEFT)
        tk.Label(
            title_row,
            text=".docx",
            font=self.font_sub,
            fg=ACCENT,
            bg=STEP_BG,
            padx=8,
            pady=2,
        ).pack(side=tk.LEFT, padx=(10, 0))

        tk.Label(
            header,
            text="支持多文件 / 文件夹批量转换，转换过程在后台进行，界面不会卡顿。",
            font=self.font_sub,
            fg=MUTED,
            bg=BG,
            anchor=tk.W,
        ).pack(fill=tk.X, pady=(4, 0))

    def _build_steps_guide(self, parent: tk.Frame) -> None:
        guide = tk.Frame(parent, bg=CARD, highlightbackground=BORDER, highlightthickness=1)
        guide.pack(fill=tk.X, pady=(0, 14))

        inner = tk.Frame(guide, bg=CARD, padx=16, pady=12)
        inner.pack(fill=tk.X)

        tk.Label(
            inner,
            text="操作步骤",
            font=self.font_step,
            fg=TEXT,
            bg=CARD,
        ).pack(anchor=tk.W)

        steps_row = tk.Frame(inner, bg=CARD)
        steps_row.pack(fill=tk.X, pady=(10, 0))

        steps = [
            ("1", "添加 PDF 文件到列表"),
            ("2", "选择 Word 输出目录"),
            ("3", "点击开始转换"),
        ]
        for i, (num, desc) in enumerate(steps):
            if i > 0:
                tk.Label(steps_row, text="→", font=self.font_body, fg=MUTED, bg=CARD).pack(
                    side=tk.LEFT, padx=6
                )
            cell = tk.Frame(steps_row, bg=CARD)
            cell.pack(side=tk.LEFT)
            badge = tk.Label(
                cell,
                text=num,
                font=self.font_badge,
                fg="white",
                bg=ACCENT,
                width=2,
                height=1,
            )
            badge.pack(side=tk.LEFT, padx=(0, 6))
            tk.Label(cell, text=desc, font=self.font_body, fg=TEXT, bg=CARD).pack(
                side=tk.LEFT
            )

    def _step_header(self, parent: tk.Frame, num: str, title: str, hint: str = "") -> tk.Frame:
        head = tk.Frame(parent, bg=CARD)
        head.pack(fill=tk.X, padx=16, pady=(14, 8))

        badge = tk.Label(
            head,
            text=num,
            font=self.font_badge,
            fg=ACCENT,
            bg=STEP_BG,
            width=3,
            pady=2,
        )
        badge.pack(side=tk.LEFT)

        text_col = tk.Frame(head, bg=CARD)
        text_col.pack(side=tk.LEFT, fill=tk.X, expand=True, padx=(10, 0))
        tk.Label(text_col, text=title, font=self.font_step, fg=TEXT, bg=CARD, anchor=tk.W).pack(
            fill=tk.X
        )
        if hint:
            tk.Label(
                text_col, text=hint, font=self.font_small, fg=MUTED, bg=CARD, anchor=tk.W
            ).pack(fill=tk.X, pady=(2, 0))
        return head

    def _card(self, parent: tk.Frame, *, expand: bool = False) -> tk.Frame:
        card = tk.Frame(
            parent,
            bg=CARD,
            highlightbackground=BORDER,
            highlightthickness=1,
        )
        card.pack(fill=tk.BOTH, expand=expand, pady=(0, 10))
        if expand:
            parent.columnconfigure(0, weight=1)
            parent.rowconfigure(0, weight=1)
        return card

    def _build_step1_card(self, parent: tk.Frame) -> None:
        card = self._card(parent)
        self._step_header(
            card,
            "①",
            "添加待转换的 PDF",
            "可一次选择多个文件，或导入整个文件夹（含子目录）",
        )

        btn_row = tk.Frame(card, bg=CARD, padx=16)
        btn_row.pack(fill=tk.X, pady=(0, 8))
        ttk.Button(btn_row, text="添加 PDF 文件", style="Ghost.TButton", command=self._add_files).pack(
            side=tk.LEFT, padx=(0, 8)
        )
        ttk.Button(btn_row, text="添加文件夹", style="Ghost.TButton", command=self._add_folder).pack(
            side=tk.LEFT, padx=(0, 8)
        )
        ttk.Button(btn_row, text="移除选中", style="Ghost.TButton", command=self._remove_selected).pack(
            side=tk.LEFT, padx=(0, 8)
        )
        ttk.Button(btn_row, text="清空列表", style="Ghost.TButton", command=self._clear_list).pack(
            side=tk.LEFT
        )
        tk.Label(
            btn_row,
            textvariable=self.file_count_text,
            font=self.font_small,
            fg=ACCENT,
            bg=CARD,
        ).pack(side=tk.RIGHT)

        list_wrap = tk.Frame(card, bg=CARD)
        list_wrap.pack(fill=tk.BOTH, expand=True, padx=16, pady=(0, 14))
        list_inner = tk.Frame(
            list_wrap,
            bg="#f8fafc",
            highlightbackground=BORDER,
            highlightthickness=1,
        )
        list_inner.pack(fill=tk.BOTH, expand=True)

        self.file_list = tk.Listbox(
            list_inner,
            height=4,
            selectmode=tk.EXTENDED,
            activestyle="none",
            font=self.font_body,
            fg=TEXT,
            bg="#f8fafc",
            relief=tk.FLAT,
            highlightthickness=0,
            selectbackground=STEP_BG,
            selectforeground=ACCENT,
        )
        scroll = ttk.Scrollbar(list_inner, orient=tk.VERTICAL, command=self.file_list.yview)
        self.file_list.configure(yscrollcommand=scroll.set)
        self.file_list.pack(side=tk.LEFT, fill=tk.BOTH, expand=True, padx=6, pady=6)
        scroll.pack(side=tk.RIGHT, fill=tk.Y, pady=6)

    def _build_step2_card(self, parent: tk.Frame) -> None:
        card = self._card(parent)
        self._step_header(
            card,
            "②",
            "选择输出目录",
            "转换后的 .docx 文件将保存到此文件夹",
        )

        row = tk.Frame(card, bg=CARD)
        row.pack(fill=tk.X, padx=16, pady=(0, 14))
        entry = ttk.Entry(row, textvariable=self.output_dir, font=self.font_body)
        entry.pack(side=tk.LEFT, fill=tk.X, expand=True, padx=(0, 10))
        ttk.Button(row, text="浏览…", style="Ghost.TButton", command=self._pick_output_dir).pack(
            side=tk.LEFT
        )

    def _build_step3_card(self, parent: tk.Frame) -> None:
        card = self._card(parent, expand=True)
        card.pack_configure(fill=tk.BOTH, expand=True, pady=0)

        self._step_header(card, "③", "开始转换并查看进度")

        body = tk.Frame(card, bg=CARD)
        body.pack(fill=tk.BOTH, expand=True, padx=16, pady=(0, 14))

        self.convert_btn = ttk.Button(
            body,
            text="开始转换",
            style="Accent.TButton",
            command=self._start_conversion,
        )
        self.convert_btn.pack(anchor=tk.W, pady=(0, 8))

        self.status_label = tk.Label(
            body,
            textvariable=self.status_text,
            font=self.font_small,
            fg=MUTED,
            bg=CARD,
            anchor=tk.W,
            justify=tk.LEFT,
            wraplength=720,
        )
        self.status_label.pack(fill=tk.X, pady=(0, 8))
        body.bind("<Configure>", self._on_step3_resize)

        self.progress = ttk.Progressbar(body, mode="determinate")
        self.progress.pack(fill=tk.X, pady=(0, 8))

        tk.Label(body, text="转换日志", font=self.font_small, fg=MUTED, bg=CARD).pack(
            anchor=tk.W, pady=(0, 4)
        )

        log_wrap = tk.Frame(
            body,
            bg="#f8fafc",
            highlightbackground=BORDER,
            highlightthickness=1,
        )
        log_wrap.pack(fill=tk.BOTH, expand=True)

        self.log = tk.Text(
            log_wrap,
            height=8,
            state=tk.DISABLED,
            wrap=tk.WORD,
            font=self.font_small,
            fg=TEXT,
            bg="#f8fafc",
            relief=tk.FLAT,
            highlightthickness=0,
            padx=8,
            pady=6,
        )
        self.log.tag_configure("ok", foreground=SUCCESS)
        self.log.tag_configure("fail", foreground=DANGER)
        log_scroll = ttk.Scrollbar(log_wrap, command=self.log.yview)
        self.log.configure(yscrollcommand=log_scroll.set)
        self.log.pack(side=tk.LEFT, fill=tk.BOTH, expand=True, padx=6, pady=6)
        log_scroll.pack(side=tk.RIGHT, fill=tk.Y, pady=6)

    def _on_step3_resize(self, event: tk.Event) -> None:
        wrap = max(event.width - 8, 200)
        self.status_label.configure(wraplength=wrap)

    def _update_file_count(self) -> None:
        n = len(self.pdf_paths)
        self.file_count_text.set(f"{n} 个文件")

    def _pick_output_dir(self) -> None:
        path = filedialog.askdirectory(initialdir=self.output_dir.get())
        if path:
            self.output_dir.set(path)

    def _add_files(self) -> None:
        paths = filedialog.askopenfilenames(
            title="① 选择 PDF 文件",
            filetypes=[("PDF 文件", "*.pdf"), ("所有文件", "*.*")],
        )
        self._merge_paths(Path(p) for p in paths)

    def _add_folder(self) -> None:
        folder = filedialog.askdirectory(title="① 选择包含 PDF 的文件夹")
        if not folder:
            return
        root = Path(folder)
        pdfs = sorted(root.rglob("*.pdf")) if root.is_dir() else []
        self._merge_paths(pdfs)

    def _merge_paths(self, paths: object) -> None:
        existing = {p.resolve() for p in self.pdf_paths}
        added = 0
        for raw in paths:
            path = Path(raw).resolve()
            if path.suffix.lower() != ".pdf" or not path.is_file():
                continue
            if path in existing:
                continue
            self.pdf_paths.append(path)
            existing.add(path)
            self.file_list.insert(tk.END, str(path))
            added += 1
        if added:
            self._update_file_count()
            self._log(f"已添加 {added} 个文件，共 {len(self.pdf_paths)} 个。")

    def _remove_selected(self) -> None:
        indices = list(self.file_list.curselection())
        if not indices:
            return
        for idx in reversed(indices):
            self.file_list.delete(idx)
            del self.pdf_paths[idx]
        self._update_file_count()

    def _clear_list(self) -> None:
        self.pdf_paths.clear()
        self.file_list.delete(0, tk.END)
        self._update_file_count()

    def _log(self, message: str) -> None:
        self.log.configure(state=tk.NORMAL)
        tag = None
        if message.startswith("[成功]"):
            tag = "ok"
        elif message.startswith("[失败]"):
            tag = "fail"
        if tag:
            self.log.insert(tk.END, message + "\n", tag)
        else:
            self.log.insert(tk.END, message + "\n")
        self.log.see(tk.END)
        self.log.configure(state=tk.DISABLED)

    def _set_busy(self, busy: bool) -> None:
        state = tk.DISABLED if busy else tk.NORMAL
        self.convert_btn.configure(state=state)

    def _poll_queue(self) -> None:
        try:
            while True:
                kind, payload = self._ui_queue.get_nowait()
                if kind == "progress":
                    current, total, name = payload  # type: ignore[misc]
                    self.progress["maximum"] = total
                    self.progress["value"] = current
                    self.status_text.set(f"正在转换 ({current}/{total})：{name}")
                elif kind == "log":
                    self._log(str(payload))
                elif kind == "done":
                    ok, fail = payload  # type: ignore[misc]
                    self._set_busy(False)
                    self.status_text.set(f"完成：成功 {ok} 个，失败 {fail} 个")
                    messagebox.showinfo(
                        "转换完成",
                        f"③ 转换已完成\n\n成功：{ok} 个\n失败：{fail} 个\n\n输出目录：\n{self.output_dir.get()}",
                    )
                elif kind == "error":
                    self._set_busy(False)
                    self.status_text.set("出错")
                    messagebox.showerror("错误", str(payload))
        except queue.Empty:
            pass
        self.after(100, self._poll_queue)

    def _start_conversion(self) -> None:
        if Converter is None:
            messagebox.showerror(
                "缺少依赖",
                "请先安装依赖：\npip install -r requirements.txt",
            )
            return
        if not self.pdf_paths:
            messagebox.showwarning("提示", "请先完成 ①：添加至少一个 PDF 文件。")
            return

        out = Path(self.output_dir.get().strip())
        if not out.exists():
            try:
                out.mkdir(parents=True, exist_ok=True)
            except OSError as exc:
                messagebox.showerror("错误", f"无法创建输出目录：{exc}")
                return

        if self._worker and self._worker.is_alive():
            messagebox.showinfo("提示", "转换任务正在进行中，请稍候。")
            return

        self.progress["value"] = 0
        self.progress["maximum"] = len(self.pdf_paths)
        self._set_busy(True)
        self.status_text.set("③ 正在批量转换…")
        self._log("—— 开始批量转换 ——")

        paths = list(self.pdf_paths)
        self._worker = threading.Thread(
            target=self._convert_worker,
            args=(paths, out),
            daemon=True,
        )
        self._worker.start()

    @staticmethod
    def _convert_one(pdf_path: Path, docx_path: Path) -> None:
        converter = Converter(str(pdf_path))
        try:
            converter.convert(str(docx_path))
        finally:
            converter.close()

    def _convert_worker(self, paths: list[Path], out_dir: Path) -> None:
        total = len(paths)
        ok = 0
        fail = 0

        for index, pdf_path in enumerate(paths, start=1):
            docx_name = pdf_path.stem + ".docx"
            docx_path = out_dir / docx_name

            self._ui_queue.put(("progress", (index, total, pdf_path.name)))

            try:
                self._convert_one(pdf_path, docx_path)
                ok += 1
                self._ui_queue.put(
                    ("log", f"[成功] {pdf_path.name} → {docx_path.name}")
                )
            except Exception as exc:  # noqa: BLE001
                fail += 1
                self._ui_queue.put(
                    ("log", f"[失败] {pdf_path.name}: {exc}")
                )

        self._ui_queue.put(("done", (ok, fail)))


def main() -> None:
    app = Pdf2WordApp()
    app.mainloop()


if __name__ == "__main__":
    main()
