"""PySide6 desktop application for checking Smilei namelists."""
from __future__ import annotations

import json
import keyword
import os
import sys
import tempfile
import time
from pathlib import Path
from typing import Any, Optional, Sequence


def _run_worker(argv: Sequence[str]) -> int:
    from .app_worker import main as worker_main

    return worker_main(argv)


if "--worker" in sys.argv:
    worker_args = list(sys.argv[1:])
    worker_args.remove("--worker")
    raise SystemExit(_run_worker(worker_args))


from PySide6.QtCore import QProcess, QRect, QSettings, QSize, QStandardPaths, Qt, QUrl, Signal  # noqa: E402
from PySide6.QtGui import (  # noqa: E402
    QAction,
    QActionGroup,
    QColor,
    QCloseEvent,
    QDesktopServices,
    QFont,
    QIcon,
    QKeySequence,
    QPainter,
    QPixmap,
    QSyntaxHighlighter,
    QTextCharFormat,
    QTextCursor,
    QTextFormat,
)
from PySide6.QtWidgets import (  # noqa: E402
    QApplication,
    QCheckBox,
    QComboBox,
    QDialog,
    QDialogButtonBox,
    QDockWidget,
    QDoubleSpinBox,
    QFileDialog,
    QFontComboBox,
    QFormLayout,
    QGraphicsScene,
    QGraphicsView,
    QGridLayout,
    QGroupBox,
    QHBoxLayout,
    QInputDialog,
    QLabel,
    QLineEdit,
    QListWidget,
    QListWidgetItem,
    QMainWindow,
    QMessageBox,
    QPlainTextEdit,
    QPushButton,
    QScrollArea,
    QSplitter,
    QSpinBox,
    QStackedWidget,
    QStatusBar,
    QTabWidget,
    QTextEdit,
    QToolBar,
    QTreeWidget,
    QTreeWidgetItem,
    QVBoxLayout,
    QWidget,
)


APP_NAME = "Smilei Inspector"


def resource_path(relative: str) -> Path:
    base = Path(getattr(sys, "_MEIPASS", Path(__file__).resolve().parents[1]))
    return base / relative

_TEXTS = {
    "zh": {
        "file_menu": "文件(&F)", "run_menu": "运行(&R)", "view_menu": "视图(&V)",
        "package_menu": "Python 包(&P)", "settings_menu": "设置(&S)", "language_menu": "语言",
        "open_file": "打开 namelist…", "open_folder": "打开文件夹…", "save": "保存", "exit": "退出",
        "run_check": "运行检查", "stop": "停止", "open_output": "打开输出目录",
        "install_pypi": "从 PyPI 安装包…", "import_package": "导入本地 wheel / zip…",
        "open_package_dir": "打开外部包目录", "chinese": "中文", "english": "English",
        "toolbar": "主工具栏", "explorer_dock": "工作区 / 已识别块", "viz_dock": "靶材设置（仅 2D）",
        "output_dock": "检查结果", "target_tab": "靶材可视化", "output_tab": "输出", "problems_tab": "问题",
        "empty_preview": "运行检查后，可在右侧选择物种并生成二维靶材图",
        "editor_placeholder": "通过 文件 → 打开，或把 Smilei namelist.py 拖到这里",
        "species_label": "选择 number_density 物种", "overlay": "叠加所选物种",
        "full_box": "显示完整模拟区域", "coordinate_unit": "坐标单位", "generate_viz": "生成二维靶材图",
        "workspace": "工作区", "detected_blocks": "已识别块", "line": "行", "ready": "就绪",
        "view_panels": "面板与工具栏", "language_changed": "界面语言已切换为中文",
        "mode_visualize": "可视化", "mode_code": "代码区", "appearance": "外观",
        "font_settings": "字体设置…", "zoom_in": "增大字体", "zoom_out": "减小字体",
        "font_shortcut_hint": "快捷键：Ctrl + Shift + + 放大，Ctrl + Shift + - 缩小；macOS 使用 Command + Shift + +/-。",
        "plot_options": "图像设置", "plot_title": "图名", "custom_range": "自定义坐标范围",
        "output_path": "PNG 保存位置", "browse": "浏览…", "output_placeholder": "未设置时保存到临时预览目录",
        "interaction_hint": "鼠标拖动：平移　滚轮：缩放　双击：适应窗口", "reset_view": "重置显示区域",
    },
    "en": {
        "file_menu": "&File", "run_menu": "&Run", "view_menu": "&View",
        "package_menu": "&Python Packages", "settings_menu": "&Settings", "language_menu": "Language",
        "open_file": "Open namelist…", "open_folder": "Open Folder…", "save": "Save", "exit": "Exit",
        "run_check": "Run Check", "stop": "Stop", "open_output": "Open Output Folder",
        "install_pypi": "Install from PyPI…", "import_package": "Import Local wheel / zip…",
        "open_package_dir": "Open External Package Folder", "chinese": "中文", "english": "English",
        "toolbar": "Main Toolbar", "explorer_dock": "Workspace / Detected Blocks", "viz_dock": "Target Settings (2D only)",
        "output_dock": "Check Results", "target_tab": "Target Visualization", "output_tab": "Output", "problems_tab": "Problems",
        "empty_preview": "Run a check, then select species on the right to generate a 2D target image",
        "editor_placeholder": "Use File → Open, or drop a Smilei namelist.py here",
        "species_label": "Select number_density species", "overlay": "Overlay selected species",
        "full_box": "Show full simulation domain", "coordinate_unit": "Coordinate unit", "generate_viz": "Generate 2D Target Image",
        "workspace": "Workspace", "detected_blocks": "Detected Blocks", "line": "line", "ready": "Ready",
        "view_panels": "Panels and Toolbar", "language_changed": "Interface language changed to English",
        "mode_visualize": "Visualization", "mode_code": "Code", "appearance": "Appearance",
        "font_settings": "Font Settings…", "zoom_in": "Increase Font Size", "zoom_out": "Decrease Font Size",
        "font_shortcut_hint": "Shortcuts: Ctrl + Shift + + to zoom in, Ctrl + Shift + - to zoom out; use Command + Shift + +/- on macOS.",
        "plot_options": "Plot Settings", "plot_title": "Plot title", "custom_range": "Custom axis ranges",
        "output_path": "PNG output path", "browse": "Browse…", "output_placeholder": "Leave empty to use the temporary preview folder",
        "interaction_hint": "Drag: pan　Wheel: zoom　Double-click: fit to window", "reset_view": "Reset View",
    },
}


class PythonHighlighter(QSyntaxHighlighter):
    """Small dependency-free Python syntax highlighter."""

    def __init__(self, document: Any) -> None:
        super().__init__(document)
        self.keyword_format = QTextCharFormat()
        self.keyword_format.setForeground(QColor("#c586c0"))
        self.keyword_format.setFontWeight(QFont.Weight.Bold)
        self.string_format = QTextCharFormat()
        self.string_format.setForeground(QColor("#ce9178"))
        self.comment_format = QTextCharFormat()
        self.comment_format.setForeground(QColor("#6a9955"))
        self.number_format = QTextCharFormat()
        self.number_format.setForeground(QColor("#b5cea8"))
        self.call_format = QTextCharFormat()
        self.call_format.setForeground(QColor("#dcdcaa"))

    def highlightBlock(self, text: str) -> None:  # noqa: N802 - Qt API
        import re

        for match in re.finditer(r"\b[A-Za-z_]\w*\b", text):
            token = match.group(0)
            if token in keyword.kwlist:
                self.setFormat(match.start(), len(token), self.keyword_format)
            elif re.match(r"\s*\(", text[match.end() :]):
                self.setFormat(match.start(), len(token), self.call_format)
        for match in re.finditer(r"\b(?:\d+(?:\.\d*)?|\.\d+)(?:[eE][+-]?\d+)?\b", text):
            self.setFormat(match.start(), len(match.group(0)), self.number_format)
        for match in re.finditer(r"(['\"])(?:\\.|(?!\1).)*\1", text):
            self.setFormat(match.start(), len(match.group(0)), self.string_format)
        comment = text.find("#")
        if comment >= 0:
            self.setFormat(comment, len(text) - comment, self.comment_format)


class LineNumberArea(QWidget):
    def __init__(self, editor: "CodeEditor") -> None:
        super().__init__(editor)
        self.editor = editor

    def sizeHint(self) -> QSize:  # noqa: N802 - Qt API
        return QSize(self.editor.line_number_area_width(), 0)

    def paintEvent(self, event: Any) -> None:  # noqa: N802 - Qt API
        self.editor.paint_line_numbers(event)


class CodeEditor(QPlainTextEdit):
    zoomRequested = Signal(int)

    def __init__(self, family: str = "Cascadia Code", size: int = 11) -> None:
        super().__init__()
        self.line_number_area = LineNumberArea(self)
        self.set_editor_font(family, size)
        self.setLineWrapMode(QPlainTextEdit.LineWrapMode.NoWrap)
        self.setPlaceholderText("通过 文件 → 打开，或把 Smilei namelist.py 拖到这里")
        self.setAcceptDrops(False)
        self.highlighter = PythonHighlighter(self.document())
        self.blockCountChanged.connect(self.update_line_number_area_width)
        self.updateRequest.connect(self.update_line_number_area)
        self.cursorPositionChanged.connect(self.highlight_current_line)
        self.update_line_number_area_width()
        self.highlight_current_line()

    def set_editor_font(self, family: str, size: int) -> None:
        font = QFont()
        families = [family]
        for candidate in ("Cascadia Code", "Consolas", "Courier New", "Microsoft YaHei UI", "PingFang SC"):
            if candidate not in families:
                families.append(candidate)
        if hasattr(font, "setFamilies"):
            font.setFamilies(families)
        else:
            font.setFamily(family)
        font.setStyleHint(QFont.StyleHint.Monospace)
        font.setPointSize(max(7, min(36, int(size))))
        self.setFont(font)
        self.setTabStopDistance(self.fontMetrics().horizontalAdvance(" ") * 4)
        if hasattr(self, "line_number_area"):
            self.update_line_number_area_width()

    def line_number_area_width(self) -> int:
        digits = max(2, len(str(max(1, self.blockCount()))))
        return 14 + self.fontMetrics().horizontalAdvance("9") * digits

    def update_line_number_area_width(self, _count: int = 0) -> None:
        self.setViewportMargins(self.line_number_area_width(), 0, 0, 0)

    def update_line_number_area(self, rect: QRect, dy: int) -> None:
        if dy:
            self.line_number_area.scroll(0, dy)
        else:
            self.line_number_area.update(0, rect.y(), self.line_number_area.width(), rect.height())
        if rect.contains(self.viewport().rect()):
            self.update_line_number_area_width()

    def resizeEvent(self, event: Any) -> None:  # noqa: N802 - Qt API
        super().resizeEvent(event)
        contents = self.contentsRect()
        self.line_number_area.setGeometry(
            QRect(contents.left(), contents.top(), self.line_number_area_width(), contents.height())
        )

    def paint_line_numbers(self, event: Any) -> None:
        painter = QPainter(self.line_number_area)
        painter.fillRect(event.rect(), QColor("#181818"))
        block = self.firstVisibleBlock()
        block_number = block.blockNumber()
        top = int(self.blockBoundingGeometry(block).translated(self.contentOffset()).top())
        bottom = top + int(self.blockBoundingRect(block).height())
        while block.isValid() and top <= event.rect().bottom():
            if block.isVisible() and bottom >= event.rect().top():
                painter.setPen(QColor("#858585") if block_number != self.textCursor().blockNumber() else QColor("#c6c6c6"))
                painter.drawText(
                    0,
                    top,
                    self.line_number_area.width() - 6,
                    self.fontMetrics().height(),
                    Qt.AlignmentFlag.AlignRight,
                    str(block_number + 1),
                )
            block = block.next()
            top = bottom
            bottom = top + int(self.blockBoundingRect(block).height())
            block_number += 1

    def highlight_current_line(self) -> None:
        selection = QTextEdit.ExtraSelection()
        selection.format.setBackground(QColor("#252526"))
        selection.format.setProperty(QTextFormat.Property.FullWidthSelection, True)
        selection.cursor = self.textCursor()
        selection.cursor.clearSelection()
        self.setExtraSelections([selection])
        self.line_number_area.update()

    def keyPressEvent(self, event: Any) -> None:  # noqa: N802 - Qt API
        modifiers = event.modifiers()
        is_zoom_shortcut = bool(
            modifiers
            & (
                Qt.KeyboardModifier.ControlModifier
                | Qt.KeyboardModifier.MetaModifier
            )
        )
        key = event.key()
        if is_zoom_shortcut and key in (
            Qt.Key.Key_Plus,
            Qt.Key.Key_Equal,
        ):
            self.zoomRequested.emit(1)
            event.accept()
            return
        if is_zoom_shortcut and key in (
            Qt.Key.Key_Minus,
            Qt.Key.Key_Underscore,
        ):
            self.zoomRequested.emit(-1)
            event.accept()
            return
        super().keyPressEvent(event)


class CodeMinimap(QWidget):
    """Compact full-document overview with click-to-jump navigation."""

    def __init__(self, editor: CodeEditor) -> None:
        super().__init__()
        self.editor = editor
        self.setFixedWidth(118)
        self.setCursor(Qt.CursorShape.PointingHandCursor)
        editor.textChanged.connect(self.update)
        editor.verticalScrollBar().valueChanged.connect(self.update)

    def paintEvent(self, event: Any) -> None:  # noqa: N802 - Qt API
        painter = QPainter(self)
        painter.fillRect(self.rect(), QColor("#181818"))
        lines = self.editor.toPlainText().splitlines() or [""]
        height = max(1, self.height())
        width = self.width() - 8
        sample_step = max(1, len(lines) // max(1, height * 2))
        for index in range(0, len(lines), sample_step):
            text = lines[index].strip()
            y = int(index / max(1, len(lines) - 1) * (height - 1))
            if text.startswith("#"):
                color = QColor("#4f7f45")
            elif any(token in text for token in ("def ", "class ", "Main(", "Species(", "Diag")):
                color = QColor("#78a9d1")
            else:
                color = QColor("#5f5f5f")
            painter.setPen(color)
            length = min(width, max(3, int(len(text) * 0.7)))
            painter.drawLine(4, y, 4 + length, y)

        scroll = self.editor.verticalScrollBar()
        total = max(1, scroll.maximum() + scroll.pageStep())
        y = int(scroll.value() / total * height)
        viewport_height = max(12, int(scroll.pageStep() / total * height))
        painter.fillRect(0, y, self.width(), viewport_height, QColor(0, 122, 204, 45))
        painter.setPen(QColor(0, 122, 204, 150))
        painter.drawRect(0, y, self.width() - 1, max(1, viewport_height - 1))

    def mousePressEvent(self, event: Any) -> None:  # noqa: N802 - Qt API
        ratio = max(0.0, min(1.0, event.position().y() / max(1, self.height())))
        line = int(ratio * max(0, self.editor.blockCount() - 1))
        block = self.editor.document().findBlockByLineNumber(line)
        if block.isValid():
            cursor = QTextCursor(block)
            self.editor.setTextCursor(cursor)
            self.editor.centerCursor()
            self.editor.setFocus()


class InteractiveImageView(QGraphicsView):
    """PNG viewer with hand-drag panning and wheel zoom."""

    def __init__(self) -> None:
        super().__init__()
        self._scene = QGraphicsScene(self)
        self.setScene(self._scene)
        self._pixmap_item = None
        self.setDragMode(QGraphicsView.DragMode.ScrollHandDrag)
        self.setTransformationAnchor(QGraphicsView.ViewportAnchor.AnchorUnderMouse)
        self.setResizeAnchor(QGraphicsView.ViewportAnchor.AnchorViewCenter)
        self.setBackgroundBrush(QColor("#151515"))

    def set_image(self, path: Path) -> bool:
        pixmap = QPixmap(str(path))
        if pixmap.isNull():
            return False
        self._scene.clear()
        self._pixmap_item = self._scene.addPixmap(pixmap)
        self._scene.setSceneRect(self._pixmap_item.boundingRect())
        self.reset_view()
        return True

    def reset_view(self) -> None:
        if self._pixmap_item is not None:
            self.resetTransform()
            self.fitInView(self._pixmap_item, Qt.AspectRatioMode.KeepAspectRatio)

    def wheelEvent(self, event: Any) -> None:  # noqa: N802 - Qt API
        if self._pixmap_item is None:
            return
        factor = 1.18 if event.angleDelta().y() > 0 else 1 / 1.18
        current = self.transform().m11()
        if (factor > 1 and current < 20) or (factor < 1 and current > 0.03):
            self.scale(factor, factor)

    def mouseDoubleClickEvent(self, event: Any) -> None:  # noqa: N802 - Qt API
        self.reset_view()


class MainWindow(QMainWindow):
    def __init__(self, initial_file: Optional[str] = None) -> None:
        super().__init__()
        self.current_path: Optional[Path] = None
        self.current_folder: Optional[Path] = None
        self.block_counts: dict[str, int] = {}
        self.block_locations: list[dict[str, Any]] = []
        self.current_encoding = "utf-8"
        self.current_newline = os.linesep
        self.process: Optional[QProcess] = None
        self.process_mode = ""
        self.result_file: Optional[Path] = None
        self.settings = QSettings("elyann368", "SmileiInspector")
        self.language = str(self.settings.value("language", "zh"))
        if self.language not in _TEXTS:
            self.language = "zh"
        self.editor_font_family = str(self.settings.value("editorFontFamily", "Cascadia Code"))
        self.editor_font_size = int(self.settings.value("editorFontSize", 11))
        self.visualization_grid_length: Optional[list[float]] = None
        self.visualization_length_scales: dict[str, float] = {"normalized": 1.0}
        self.package_directory = (
            Path(QStandardPaths.writableLocation(QStandardPaths.StandardLocation.AppLocalDataLocation))
            / "python-packages"
        )
        self.package_directory.mkdir(parents=True, exist_ok=True)
        os.environ["SMILEI_INSPECTOR_PACKAGES"] = str(self.package_directory)
        icon_path = resource_path("assets/smilei_inspector_icon.png")
        if icon_path.exists():
            self.setWindowIcon(QIcon(str(icon_path)))
        self.setAcceptDrops(True)
        self.resize(1440, 900)
        self.setMinimumSize(980, 650)
        self._build_ui()
        self._build_actions()
        self._apply_theme()
        self._retranslate_ui()
        self._restore_state()
        if initial_file:
            self.open_path(Path(initial_file))

    def _t(self, key: str) -> str:
        return _TEXTS[self.language].get(key, key)

    def _m(self, zh: str, en: str) -> str:
        return zh if self.language == "zh" else en

    def _build_ui(self) -> None:
        self.editor = CodeEditor(self.editor_font_family, self.editor_font_size)
        self.editor.zoomRequested.connect(self.adjust_font_size)
        self.minimap = CodeMinimap(self.editor)
        code_splitter = QSplitter(Qt.Orientation.Horizontal)
        code_splitter.addWidget(self.editor)
        code_splitter.addWidget(self.minimap)
        code_splitter.setSizes([1100, 118])
        code_splitter.setStretchFactor(0, 1)
        code_splitter.setStretchFactor(1, 0)
        self.code_page = QWidget()
        code_layout = QVBoxLayout(self.code_page)
        code_layout.setContentsMargins(0, 0, 0, 0)
        code_layout.addWidget(code_splitter)

        self.preview_tabs = QTabWidget()
        self.preview_tabs.setDocumentMode(True)
        self.empty_preview = QLabel(self._t("empty_preview"))
        self.empty_preview.setAlignment(Qt.AlignmentFlag.AlignCenter)
        self.empty_preview.setStyleSheet("color: #8b949e; padding: 40px;")
        self.preview_tabs.addTab(self.empty_preview, self._t("target_tab"))

        self.explorer = QTreeWidget()
        self.explorer.setHeaderHidden(True)
        self.explorer.setIndentation(16)
        self.explorer.itemClicked.connect(self._activate_explorer_item)
        self.explorer_dock = QDockWidget(self._t("explorer_dock"), self)
        self.explorer_dock.setObjectName("ExplorerDock")
        self.explorer_dock.setWidget(self.explorer)
        self.addDockWidget(Qt.DockWidgetArea.LeftDockWidgetArea, self.explorer_dock)

        self.viz_widget = QWidget()
        viz_layout = QVBoxLayout(self.viz_widget)
        viz_layout.setContentsMargins(10, 10, 10, 10)
        self.species_label = QLabel(self._t("species_label"))
        viz_layout.addWidget(self.species_label)
        self.species_list = QListWidget()
        viz_layout.addWidget(self.species_list, 1)
        self.overlay_check = QCheckBox(self._t("overlay"))
        self.overlay_check.setChecked(True)
        self.full_box_check = QCheckBox(self._t("full_box"))
        self.full_box_check.setChecked(True)
        viz_layout.addWidget(self.overlay_check)
        viz_layout.addWidget(self.full_box_check)
        unit_row = QHBoxLayout()
        self.coordinate_unit_label = QLabel(self._t("coordinate_unit"))
        unit_row.addWidget(self.coordinate_unit_label)
        self.unit_combo = QComboBox()
        self.unit_combo.addItem("归一化", "normalized")
        self.unit_combo.addItem("μm", "um")
        self.unit_combo.addItem("nm", "nm")
        self.unit_combo.addItem("mm", "mm")
        self.unit_combo.addItem("m", "m")
        self.unit_combo.currentIndexChanged.connect(self._update_range_defaults_from_domain)
        unit_row.addWidget(self.unit_combo, 1)
        viz_layout.addLayout(unit_row)

        self.plot_options_group = QGroupBox("图像设置")
        options_form = QFormLayout(self.plot_options_group)
        self.plot_title_edit = QLineEdit(str(self.settings.value("plotTitle", "Species number_density geometry")))
        self.dpi_spin = QSpinBox()
        self.dpi_spin.setRange(72, 600)
        self.dpi_spin.setValue(int(self.settings.value("plotDpi", 150)))
        options_form.addRow("图名", self.plot_title_edit)
        options_form.addRow("DPI", self.dpi_spin)
        viz_layout.addWidget(self.plot_options_group)

        self.custom_range_check = QCheckBox("自定义坐标范围")
        self.custom_range_check.toggled.connect(self._set_range_controls_enabled)
        viz_layout.addWidget(self.custom_range_check)
        self.range_widget = QWidget()
        range_layout = QGridLayout(self.range_widget)
        range_layout.setContentsMargins(0, 0, 0, 0)
        self.xmin_spin = self._make_range_spinbox()
        self.xmax_spin = self._make_range_spinbox()
        self.ymin_spin = self._make_range_spinbox()
        self.ymax_spin = self._make_range_spinbox()
        range_layout.addWidget(QLabel("X min"), 0, 0)
        range_layout.addWidget(self.xmin_spin, 0, 1)
        range_layout.addWidget(QLabel("X max"), 0, 2)
        range_layout.addWidget(self.xmax_spin, 0, 3)
        range_layout.addWidget(QLabel("Y min"), 1, 0)
        range_layout.addWidget(self.ymin_spin, 1, 1)
        range_layout.addWidget(QLabel("Y max"), 1, 2)
        range_layout.addWidget(self.ymax_spin, 1, 3)
        self.range_widget.setEnabled(False)
        viz_layout.addWidget(self.range_widget)

        self.output_path_label = QLabel("PNG 保存位置")
        viz_layout.addWidget(self.output_path_label)
        output_row = QHBoxLayout()
        self.output_path_edit = QLineEdit()
        self.output_path_edit.setPlaceholderText("未设置时保存到临时预览目录")
        self.browse_output_button = QPushButton("浏览…")
        self.browse_output_button.clicked.connect(self.choose_visualization_output)
        output_row.addWidget(self.output_path_edit, 1)
        output_row.addWidget(self.browse_output_button)
        viz_layout.addLayout(output_row)

        self.interaction_hint = QLabel("鼠标拖动：平移　滚轮：缩放　双击：适应窗口")
        self.interaction_hint.setStyleSheet("color: #8b949e;")
        self.interaction_hint.setWordWrap(True)
        viz_layout.addWidget(self.interaction_hint)
        self.reset_view_button = QPushButton("重置显示区域")
        self.reset_view_button.clicked.connect(self.reset_visualization_views)
        viz_layout.addWidget(self.reset_view_button)
        self.visualize_button = QPushButton(self._t("generate_viz"))
        self.visualize_button.setEnabled(False)
        self.visualize_button.clicked.connect(self.visualize)
        viz_layout.addWidget(self.visualize_button)

        visualization_splitter = QSplitter(Qt.Orientation.Horizontal)
        visualization_splitter.addWidget(self.preview_tabs)
        visualization_splitter.addWidget(self.viz_widget)
        visualization_splitter.setSizes([1020, 360])
        visualization_splitter.setStretchFactor(0, 1)
        visualization_splitter.setStretchFactor(1, 0)
        self.visualization_page = QWidget()
        visualization_layout = QVBoxLayout(self.visualization_page)
        visualization_layout.setContentsMargins(0, 0, 0, 0)
        visualization_layout.addWidget(visualization_splitter)

        self.workspace_stack = QStackedWidget()
        self.workspace_stack.addWidget(self.code_page)
        self.workspace_stack.addWidget(self.visualization_page)
        self.workspace_stack.setCurrentWidget(self.code_page)
        self.setCentralWidget(self.workspace_stack)

        self.output = QTextEdit()
        self.output.setReadOnly(True)
        self.output.setFont(QFont("Cascadia Mono", 9))
        self.problems = QListWidget()
        self.bottom_tabs = QTabWidget()
        self.bottom_tabs.addTab(self.output, self._t("output_tab"))
        self.bottom_tabs.addTab(self.problems, self._t("problems_tab"))
        self.output_dock = QDockWidget(self._t("output_dock"), self)
        self.output_dock.setObjectName("OutputDock")
        self.output_dock.setWidget(self.bottom_tabs)
        self.addDockWidget(Qt.DockWidgetArea.BottomDockWidgetArea, self.output_dock)

        self.setStatusBar(QStatusBar())
        self.statusBar().showMessage(self._t("ready"))

    def _build_actions(self) -> None:
        self.file_menu = self.menuBar().addMenu(self._t("file_menu"))
        self.run_menu = self.menuBar().addMenu(self._t("run_menu"))
        self.view_menu = self.menuBar().addMenu(self._t("view_menu"))
        self.package_menu = self.menuBar().addMenu(self._t("package_menu"))
        self.settings_menu = self.menuBar().addMenu(self._t("settings_menu"))

        self.open_action = QAction(self._t("open_file"), self)
        self.open_action.setShortcut(QKeySequence.StandardKey.Open)
        self.open_action.triggered.connect(self.open_dialog)
        self.file_menu.addAction(self.open_action)

        self.open_folder_action = QAction(self._t("open_folder"), self)
        self.open_folder_action.setShortcut(QKeySequence("Ctrl+K, Ctrl+O"))
        self.open_folder_action.triggered.connect(self.open_folder_dialog)
        self.file_menu.addAction(self.open_folder_action)

        self.save_action = QAction(self._t("save"), self)
        self.save_action.setShortcut(QKeySequence.StandardKey.Save)
        self.save_action.triggered.connect(self.save)
        self.file_menu.addAction(self.save_action)
        self.file_menu.addSeparator()
        self.exit_action = self.file_menu.addAction(self._t("exit"), self.close)

        self.run_action = QAction(self._t("run_check"), self)
        self.run_action.setShortcut(QKeySequence("F5"))
        self.run_action.triggered.connect(self.run_check)
        self.run_menu.addAction(self.run_action)

        self.stop_action = QAction(self._t("stop"), self)
        self.stop_action.setEnabled(False)
        self.stop_action.triggered.connect(self.stop_worker)
        self.run_menu.addAction(self.stop_action)
        self.open_output_action = self.view_menu.addAction(self._t("open_output"), self.open_output_directory)
        self.view_menu.addSeparator()
        self.view_section_action = self.view_menu.addSection(self._t("view_panels"))
        for dock in (self.explorer_dock, self.output_dock):
            self.view_menu.addAction(dock.toggleViewAction())

        self.install_pypi_action = QAction(self._t("install_pypi"), self)
        self.install_pypi_action.triggered.connect(self.install_package_from_pypi)
        self.package_menu.addAction(self.install_pypi_action)
        self.import_package_action = QAction(self._t("import_package"), self)
        self.import_package_action.triggered.connect(self.import_local_package)
        self.package_menu.addAction(self.import_package_action)
        self.package_menu.addSeparator()
        self.open_package_action = self.package_menu.addAction(self._t("open_package_dir"), self.open_package_directory)

        self.appearance_menu = self.settings_menu.addMenu("外观")
        self.appearance_action = QAction("字体设置…", self)
        self.appearance_action.triggered.connect(self.show_appearance_dialog)
        self.appearance_menu.addAction(self.appearance_action)
        self.zoom_in_action = QAction("增大字体", self)
        self.zoom_in_action.setShortcuts(
            QKeySequence.keyBindings(QKeySequence.StandardKey.ZoomIn)
            + [
                QKeySequence("Ctrl+="),
                QKeySequence("Ctrl+Shift+="),
                QKeySequence("Ctrl+Shift++"),
                QKeySequence("Meta+="),
                QKeySequence("Meta++"),
                QKeySequence("Meta+Shift+="),
                QKeySequence("Meta+Shift++"),
            ]
        )
        self.zoom_in_action.triggered.connect(lambda: self.adjust_font_size(1))
        self.appearance_menu.addAction(self.zoom_in_action)
        self.zoom_out_action = QAction("减小字体", self)
        self.zoom_out_action.setShortcuts(
            QKeySequence.keyBindings(QKeySequence.StandardKey.ZoomOut)
            + [
                QKeySequence("Ctrl+-"),
                QKeySequence("Ctrl+Shift+-"),
                QKeySequence("Meta+-"),
                QKeySequence("Meta+Shift+-"),
            ]
        )
        self.zoom_out_action.triggered.connect(lambda: self.adjust_font_size(-1))
        self.appearance_menu.addAction(self.zoom_out_action)

        self.language_menu = self.settings_menu.addMenu(self._t("language_menu"))
        language_group = QActionGroup(self)
        language_group.setExclusive(True)
        self.zh_action = QAction(self._t("chinese"), self, checkable=True)
        self.en_action = QAction(self._t("english"), self, checkable=True)
        self.zh_action.setChecked(self.language == "zh")
        self.en_action.setChecked(self.language == "en")
        self.zh_action.triggered.connect(lambda: self.switch_language("zh"))
        self.en_action.triggered.connect(lambda: self.switch_language("en"))
        language_group.addAction(self.zh_action)
        language_group.addAction(self.en_action)
        self.language_menu.addActions(language_group.actions())

        self.main_toolbar = QToolBar(self._t("toolbar"))
        self.main_toolbar.setObjectName("MainToolbar")
        self.main_toolbar.setIconSize(QSize(18, 18))
        self.main_toolbar.addAction(self.open_action)
        self.main_toolbar.addAction(self.open_folder_action)
        self.main_toolbar.addAction(self.save_action)
        self.main_toolbar.addSeparator()
        self.main_toolbar.addAction(self.run_action)
        self.mode_action = QAction("可视化", self)
        self.mode_action.setShortcut(QKeySequence("Ctrl+Shift+V"))
        self.mode_action.triggered.connect(self.toggle_workspace_mode)
        self.main_toolbar.addAction(self.mode_action)
        self.main_toolbar.addAction(self.stop_action)
        self.addToolBar(self.main_toolbar)
        self.view_menu.addAction(self.main_toolbar.toggleViewAction())

    def _apply_theme(self) -> None:
        self.setStyleSheet(
            """
            QMainWindow, QWidget { background: #1e1e1e; color: #d4d4d4; }
            QMenuBar, QMenu, QToolBar { background: #252526; color: #cccccc; }
            QMenuBar::item:selected, QMenu::item:selected { background: #094771; }
            QPlainTextEdit, QTextEdit, QListWidget, QTreeWidget, QTabWidget::pane {
                background: #1e1e1e; color: #d4d4d4; border: 1px solid #333333;
                selection-background-color: #264f78;
            }
            QListWidget::item { background: #1e1e1e; color: #d4d4d4; padding: 2px; }
            QListWidget::item:selected { background: #094771; color: #ffffff; }
            QTreeWidget::item { background: #1e1e1e; color: #d4d4d4; padding: 2px; }
            QTreeWidget::item:selected { background: #094771; color: #ffffff; }
            QDockWidget::title { background: #252526; padding: 6px; }
            QTabBar::tab { background: #2d2d2d; color: #aaaaaa; padding: 7px 14px; }
            QTabBar::tab:selected { background: #1e1e1e; color: #ffffff; border-top: 1px solid #007acc; }
            QPushButton { background: #0e639c; color: white; border: 0; padding: 7px 12px; }
            QPushButton:hover { background: #1177bb; }
            QPushButton:disabled { background: #3c3c3c; color: #777777; }
            QComboBox { background: #3c3c3c; border: 1px solid #555555; padding: 4px; }
            QStatusBar { background: #007acc; color: white; }
            QSplitter::handle { background: #333333; }
            """
        )

    def _restore_state(self) -> None:
        geometry = self.settings.value("geometry")
        state = self.settings.value("windowState")
        if geometry:
            self.restoreGeometry(geometry)
        if state:
            self.restoreState(state)

    def switch_language(self, language: str) -> None:
        if language not in _TEXTS or language == self.language:
            return
        self.language = language
        self.settings.setValue("language", language)
        self.zh_action.setChecked(language == "zh")
        self.en_action.setChecked(language == "en")
        self._retranslate_ui()
        self.statusBar().showMessage(self._t("language_changed"), 5000)

    def _retranslate_ui(self) -> None:
        self.file_menu.setTitle(self._t("file_menu"))
        self.run_menu.setTitle(self._t("run_menu"))
        self.view_menu.setTitle(self._t("view_menu"))
        self.package_menu.setTitle(self._t("package_menu"))
        self.settings_menu.setTitle(self._t("settings_menu"))
        self.language_menu.setTitle(self._t("language_menu"))
        self.open_action.setText(self._t("open_file"))
        self.open_folder_action.setText(self._t("open_folder"))
        self.save_action.setText(self._t("save"))
        self.exit_action.setText(self._t("exit"))
        self.run_action.setText(self._t("run_check"))
        self.stop_action.setText(self._t("stop"))
        self.open_output_action.setText(self._t("open_output"))
        self.install_pypi_action.setText(self._t("install_pypi"))
        self.import_package_action.setText(self._t("import_package"))
        self.open_package_action.setText(self._t("open_package_dir"))
        self.zh_action.setText(self._t("chinese"))
        self.en_action.setText(self._t("english"))
        self.view_section_action.setText(self._t("view_panels"))
        self.main_toolbar.setWindowTitle(self._t("toolbar"))
        self.explorer_dock.setWindowTitle(self._t("explorer_dock"))
        self.output_dock.setWindowTitle(self._t("output_dock"))
        self.editor.setPlaceholderText(self._t("editor_placeholder"))
        self.species_label.setText(self._t("species_label"))
        self.overlay_check.setText(self._t("overlay"))
        self.full_box_check.setText(self._t("full_box"))
        self.coordinate_unit_label.setText(self._t("coordinate_unit"))
        self.visualize_button.setText(self._t("generate_viz"))
        self.mode_action.setText(
            self._t("mode_code") if self.workspace_stack.currentWidget() is self.visualization_page else self._t("mode_visualize")
        )
        self.appearance_menu.setTitle(self._t("appearance"))
        self.appearance_action.setText(self._t("font_settings"))
        self.zoom_in_action.setText(self._t("zoom_in"))
        self.zoom_out_action.setText(self._t("zoom_out"))
        self.zoom_in_action.setToolTip(self._t("font_shortcut_hint"))
        self.zoom_in_action.setStatusTip(self._t("font_shortcut_hint"))
        self.zoom_out_action.setToolTip(self._t("font_shortcut_hint"))
        self.zoom_out_action.setStatusTip(self._t("font_shortcut_hint"))
        self.plot_options_group.setTitle(self._t("plot_options"))
        self.plot_options_group.layout().labelForField(self.plot_title_edit).setText(self._t("plot_title"))
        self.custom_range_check.setText(self._t("custom_range"))
        self.output_path_label.setText(self._t("output_path"))
        self.browse_output_button.setText(self._t("browse"))
        self.output_path_edit.setPlaceholderText(self._t("output_placeholder"))
        self.interaction_hint.setText(self._t("interaction_hint"))
        self.reset_view_button.setText(self._t("reset_view"))
        self.bottom_tabs.setTabText(0, self._t("output_tab"))
        self.bottom_tabs.setTabText(1, self._t("problems_tab"))
        empty_index = self.preview_tabs.indexOf(self.empty_preview)
        if empty_index >= 0:
            self.empty_preview.setText(self._t("empty_preview"))
            self.preview_tabs.setTabText(empty_index, self._t("target_tab"))
        self.unit_combo.setItemText(0, "归一化" if self.language == "zh" else "Normalized")
        self._populate_explorer()
        self.setWindowTitle(f"{self.current_path.name} — {APP_NAME}" if self.current_path else APP_NAME)

    def _make_range_spinbox(self) -> QDoubleSpinBox:
        spin = QDoubleSpinBox()
        spin.setRange(-1.0e12, 1.0e12)
        spin.setDecimals(6)
        spin.setSingleStep(0.1)
        return spin

    def _set_range_controls_enabled(self, enabled: bool) -> None:
        self.range_widget.setEnabled(enabled)

    def _update_range_defaults_from_domain(self, *_args: Any) -> None:
        if not self.visualization_grid_length or len(self.visualization_grid_length) < 2:
            return
        unit = str(self.unit_combo.currentData() or "normalized")
        scale = self.visualization_length_scales.get(unit)
        if scale is None:
            scale = 1.0
            if self.unit_combo.currentData() != "normalized":
                normalized_index = self.unit_combo.findData("normalized")
                if normalized_index >= 0:
                    self.unit_combo.blockSignals(True)
                    self.unit_combo.setCurrentIndex(normalized_index)
                    self.unit_combo.blockSignals(False)
        xmax = float(self.visualization_grid_length[0]) * float(scale)
        ymax = float(self.visualization_grid_length[1]) * float(scale)
        for spin, value in (
            (self.xmin_spin, 0.0),
            (self.xmax_spin, xmax),
            (self.ymin_spin, 0.0),
            (self.ymax_spin, ymax),
        ):
            spin.blockSignals(True)
            spin.setValue(value)
            spin.blockSignals(False)

    def toggle_workspace_mode(self) -> None:
        if self.workspace_stack.currentWidget() is self.code_page:
            self.workspace_stack.setCurrentWidget(self.visualization_page)
            self.mode_action.setText(self._t("mode_code"))
        else:
            self.workspace_stack.setCurrentWidget(self.code_page)
            self.mode_action.setText(self._t("mode_visualize"))

    def choose_visualization_output(self) -> None:
        initial = self.output_path_edit.text().strip()
        if not initial and self.current_path:
            initial = str(self.current_path.with_name(f"{self.current_path.stem}_target.png"))
        filename, _ = QFileDialog.getSaveFileName(
            self,
            self._m("保存二维靶材图", "Save 2D Target Image"),
            initial,
            "PNG (*.png)",
        )
        if filename:
            path = Path(filename)
            if path.suffix.lower() != ".png":
                path = path.with_suffix(".png")
            self.output_path_edit.setText(str(path))

    def reset_visualization_views(self) -> None:
        for index in range(self.preview_tabs.count()):
            widget = self.preview_tabs.widget(index)
            if isinstance(widget, InteractiveImageView):
                widget.reset_view()

    def adjust_font_size(self, delta: int) -> None:
        self.editor_font_size = max(7, min(36, self.editor_font_size + int(delta)))
        self._apply_editor_appearance()

    def _apply_editor_appearance(self) -> None:
        self.settings.setValue("editorFontFamily", self.editor_font_family)
        self.settings.setValue("editorFontSize", self.editor_font_size)
        self.editor.set_editor_font(self.editor_font_family, self.editor_font_size)
        self.minimap.update()
        self.statusBar().showMessage(
            self._m(
                f"字体：{self.editor_font_family} {self.editor_font_size} pt",
                f"Font: {self.editor_font_family} {self.editor_font_size} pt",
            ),
            3000,
        )

    def show_appearance_dialog(self) -> None:
        dialog = QDialog(self)
        dialog.setWindowTitle(self._m("外观设置", "Appearance Settings"))
        layout = QFormLayout(dialog)
        font_combo = QFontComboBox()
        font_combo.setCurrentFont(QFont(self.editor_font_family))
        size_spin = QSpinBox()
        size_spin.setRange(7, 36)
        size_spin.setValue(self.editor_font_size)
        layout.addRow(self._m("代码字体", "Code font"), font_combo)
        layout.addRow(self._m("字体大小", "Font size"), size_spin)
        shortcut_hint = QLabel(self._t("font_shortcut_hint"))
        shortcut_hint.setWordWrap(True)
        shortcut_hint.setStyleSheet("color: #8b949e;")
        layout.addRow(self._m("快捷键", "Shortcuts"), shortcut_hint)
        buttons = QDialogButtonBox(
            QDialogButtonBox.StandardButton.Ok | QDialogButtonBox.StandardButton.Cancel
        )
        buttons.accepted.connect(dialog.accept)
        buttons.rejected.connect(dialog.reject)
        layout.addRow(buttons)
        if dialog.exec() == QDialog.DialogCode.Accepted:
            self.editor_font_family = font_combo.currentFont().family()
            self.editor_font_size = size_spin.value()
            self._apply_editor_appearance()

    def open_dialog(self) -> None:
        filename, _ = QFileDialog.getOpenFileName(
            self,
            self._m("打开 Smilei namelist", "Open Smilei namelist"),
            "",
            self._m("Python 文件 (*.py);;所有文件 (*)", "Python files (*.py);;All files (*)"),
        )
        if filename:
            self.open_path(Path(filename))

    def open_folder_dialog(self) -> None:
        folder = QFileDialog.getExistingDirectory(
            self, self._m("打开包含 Smilei namelist 的文件夹", "Open a folder containing Smilei namelists")
        )
        if folder:
            self.open_folder(Path(folder))

    def open_folder(self, folder: Path) -> None:
        folder = folder.expanduser().resolve()
        if not folder.is_dir():
            QMessageBox.warning(self, APP_NAME, self._m(f"文件夹不存在：\n{folder}", f"Folder does not exist:\n{folder}"))
            return
        self.current_folder = folder
        self.block_counts = {}
        self.block_locations = []
        self._populate_explorer()
        self.statusBar().showMessage(self._m(f"已打开文件夹 {folder}", f"Opened folder {folder}"), 5000)

    def _populate_explorer(self) -> None:
        self.explorer.clear()
        path_role = int(Qt.ItemDataRole.UserRole)
        line_role = path_role + 1
        if self.current_folder and self.current_folder.is_dir():
            root_item = QTreeWidgetItem([self.current_folder.name])
            root_item.setToolTip(0, str(self.current_folder))
            root_font = root_item.font(0)
            root_font.setBold(True)
            root_item.setFont(0, root_font)
            self.explorer.addTopLevelItem(root_item)
            directory_items: dict[tuple[str, ...], QTreeWidgetItem] = {(): root_item}
            files = []
            for path in self.current_folder.rglob("*.py"):
                relative_parts = path.relative_to(self.current_folder).parts
                if any(part.startswith(".") or part in {"__pycache__", "build", "dist"} for part in relative_parts):
                    continue
                files.append(path)
                if len(files) >= 500:
                    break
            for path in sorted(files, key=lambda value: str(value).lower()):
                relative = path.relative_to(self.current_folder)
                parent = root_item
                for depth, part in enumerate(relative.parts[:-1], 1):
                    key = tuple(relative.parts[:depth])
                    if key not in directory_items:
                        directory_items[key] = QTreeWidgetItem(parent, [part])
                    parent = directory_items[key]
                item = QTreeWidgetItem(parent, [relative.name])
                item.setData(0, path_role, str(path))
                item.setToolTip(0, str(path))
                if self.current_path == path:
                    font = item.font(0)
                    font.setBold(True)
                    item.setFont(0, font)
            root_item.setExpanded(True)
        elif self.current_path:
            item = QTreeWidgetItem([self.current_path.name])
            item.setData(0, path_role, str(self.current_path))
            item.setToolTip(0, str(self.current_path))
            self.explorer.addTopLevelItem(item)

        if self.block_counts:
            heading = QTreeWidgetItem([self._t("detected_blocks")])
            heading_font = heading.font(0)
            heading_font.setBold(True)
            heading.setFont(0, heading_font)
            self.explorer.addTopLevelItem(heading)
            for name, count in sorted(self.block_counts.items()):
                type_item = QTreeWidgetItem(heading, [f"{name}  × {count}"])
                locations = [item for item in self.block_locations if item.get("type") == name]
                for index, location in enumerate(locations, 1):
                    block_name = location.get("name") or (name if count == 1 else f"{name} {index}")
                    line = location.get("line")
                    suffix = f"  ({self._t('line')} {line})" if line else ""
                    block_item = QTreeWidgetItem(type_item, [f"{block_name}{suffix}"])
                    block_item.setData(0, path_role, location.get("file"))
                    block_item.setData(0, line_role, line)
                    if location.get("file") and line:
                        block_item.setToolTip(0, f"{location['file']}:{line}")
                type_item.setExpanded(True)
            heading.setExpanded(True)

    def _activate_explorer_item(self, item: QTreeWidgetItem) -> None:
        path_role = int(Qt.ItemDataRole.UserRole)
        path = item.data(0, path_role)
        line = item.data(0, path_role + 1)
        if line:
            if path and (self.current_path is None or Path(str(path)).resolve() != self.current_path):
                self.open_path(Path(str(path)))
            self._jump_to_line(int(line))
        elif path:
            self.open_path(Path(str(path)))

    def _jump_to_line(self, line: int) -> None:
        block = self.editor.document().findBlockByLineNumber(max(0, line - 1))
        if not block.isValid():
            return
        cursor = QTextCursor(block)
        cursor.select(QTextCursor.SelectionType.LineUnderCursor)
        self.editor.setTextCursor(cursor)
        self.editor.setFocus()
        self.editor.centerCursor()

    def open_path(self, path: Path) -> None:
        path = path.expanduser().resolve()
        if path.suffix.lower() != ".py" or not path.is_file():
            QMessageBox.warning(
                self, APP_NAME, self._m(f"请选择存在的 Python 文件：\n{path}", f"Select an existing Python file:\n{path}")
            )
            return
        if not self._confirm_discard_changes():
            return
        try:
            raw = path.read_bytes()
            self.current_encoding = "utf-8-sig" if raw.startswith(b"\xef\xbb\xbf") else "utf-8"
            self.current_newline = "\r\n" if b"\r\n" in raw else "\n"
            text = raw.decode(self.current_encoding)
        except OSError as exc:
            QMessageBox.critical(self, APP_NAME, str(exc))
            return
        self.current_path = path
        if self.current_folder is None:
            self.current_folder = path.parent
        else:
            try:
                path.relative_to(self.current_folder)
            except ValueError:
                self.current_folder = path.parent
        self.editor.setPlainText(text)
        self.editor.document().setModified(False)
        self.setWindowTitle(f"{path.name} — {APP_NAME}")
        self.block_counts = {}
        self.block_locations = []
        self.visualization_grid_length = None
        self.visualization_length_scales = {"normalized": 1.0}
        self._populate_explorer()
        self.species_list.clear()
        self.visualize_button.setEnabled(False)
        self.full_box_check.setChecked(True)
        self.statusBar().showMessage(self._m(f"已打开 {path}", f"Opened {path}"), 5000)

    def save(self) -> bool:
        if self.current_path is None:
            return False
        try:
            text = self.editor.toPlainText().replace("\n", self.current_newline)
            self.current_path.write_bytes(text.encode(self.current_encoding))
        except OSError as exc:
            QMessageBox.critical(self, APP_NAME, self._m(f"保存失败：{exc}", f"Save failed: {exc}"))
            return False
        self.editor.document().setModified(False)
        self.statusBar().showMessage(self._m("已保存", "Saved"), 2500)
        return True

    def run_check(self) -> None:
        if self.current_path is None:
            self.open_dialog()
            if self.current_path is None:
                return
        if not self.save():
            return
        self.output.clear()
        self.problems.clear()
        self.output.append(self._m(f"正在检查：{self.current_path}\n", f"Checking: {self.current_path}\n"))
        self._start_worker("check", ["check", str(self.current_path)])

    def visualize(self) -> None:
        if self.current_path is None or not self.save():
            return
        selected = []
        for index in range(self.species_list.count()):
            item = self.species_list.item(index)
            if item.checkState() == Qt.CheckState.Checked:
                selected.append(item.text())
        if not selected:
            QMessageBox.information(self, APP_NAME, self._m("请至少选择一个物种。", "Select at least one species."))
            return
        output_text = self.output_path_edit.text().strip()
        if output_text:
            output_file = Path(output_text).expanduser()
            if output_file.suffix.lower() != ".png":
                output_file = output_file.with_suffix(".png")
            output_file = output_file.resolve()
            output_dir = output_file.parent
            self.output_path_edit.setText(str(output_file))
        else:
            output_file = None
            output_dir = self._new_output_directory()
        title = self.plot_title_edit.text().strip()
        self.settings.setValue("plotTitle", title)
        self.settings.setValue("plotDpi", self.dpi_spin.value())
        args = [
            "visualize",
            str(self.current_path),
            "--output-dir",
            str(output_dir),
            "--unit",
            str(self.unit_combo.currentData()),
            "--dpi",
            str(self.dpi_spin.value()),
        ]
        if title:
            args.extend(["--title", title])
        if output_file is not None:
            args.extend(["--output-file", str(output_file)])
        if self.custom_range_check.isChecked():
            xlim = (self.xmin_spin.value(), self.xmax_spin.value())
            ylim = (self.ymin_spin.value(), self.ymax_spin.value())
            if xlim[1] <= xlim[0] or ylim[1] <= ylim[0]:
                QMessageBox.warning(
                    self,
                    APP_NAME,
                    self._m("坐标最大值必须大于最小值。", "Axis maximum values must be greater than minimum values."),
                )
                return
            args.extend(["--xlim", str(xlim[0]), str(xlim[1]), "--ylim", str(ylim[0]), str(ylim[1])])
        for name in selected:
            args.extend(["--species", name])
        if self.overlay_check.isChecked():
            args.append("--overlay")
        if self.full_box_check.isChecked():
            args.append("--full-box")
        self.workspace_stack.setCurrentWidget(self.visualization_page)
        self.mode_action.setText(self._t("mode_code"))
        self.output.append(self._m("\n正在生成二维靶材图…", "\nGenerating 2D target image…"))
        self._start_worker("visualize", args)

    def _start_worker(self, mode: str, worker_args: list[str]) -> None:
        if self.process is not None:
            QMessageBox.information(self, APP_NAME, self._m("已有任务正在运行。", "A task is already running."))
            return
        fd, result_name = tempfile.mkstemp(prefix="smilei_result_", suffix=".json")
        os.close(fd)
        self.result_file = Path(result_name)
        worker_args = ["--result-file", result_name, "--language", self.language, *worker_args]
        self.process_mode = mode
        process = QProcess(self)
        process.setProcessChannelMode(QProcess.ProcessChannelMode.SeparateChannels)
        process.finished.connect(self._worker_finished)
        process.errorOccurred.connect(self._worker_error)
        if getattr(sys, "frozen", False):
            program = sys.executable
            arguments = ["--worker", *worker_args]
        else:
            program = sys.executable
            arguments = ["-m", "smilei_typing.app", "--worker", *worker_args]
        process.setWorkingDirectory(str(Path(__file__).resolve().parents[1]))
        self.process = process
        self.run_action.setEnabled(False)
        self.stop_action.setEnabled(True)
        self.visualize_button.setEnabled(False)
        self.statusBar().showMessage(self._m("正在运行…", "Running…"))
        process.start(program, arguments)

    def _worker_finished(self, exit_code: int, _status: QProcess.ExitStatus) -> None:
        process = self.process
        stderr = bytes(process.readAllStandardError()).decode("utf-8", errors="replace") if process else ""
        result: dict[str, Any]
        try:
            if self.result_file is None:
                raise FileNotFoundError(self._m("工作进程未提供结果文件", "Worker did not provide a result file"))
            result = json.loads(self.result_file.read_text(encoding="utf-8"))
        except Exception as exc:
            result = {
                "ok": False,
                "message": self._m(f"无法读取检查结果：{exc}", f"Could not read worker result: {exc}"),
                "traceback": stderr,
            }
        finally:
            if self.result_file:
                self.result_file.unlink(missing_ok=True)
            self.result_file = None
        mode = self.process_mode
        self.process = None
        self.run_action.setEnabled(True)
        self.stop_action.setEnabled(False)
        self._handle_result(mode, result, exit_code, stderr)

    def _worker_error(self, error: QProcess.ProcessError) -> None:
        if error == QProcess.ProcessError.FailedToStart:
            self.output.append(
                self._m("工作进程启动失败。请确认应用安装完整。", "Worker failed to start. Check the app installation.")
            )
            self.process = None
            self.run_action.setEnabled(True)
            self.stop_action.setEnabled(False)
            self.visualize_button.setEnabled(self.species_list.count() > 0)
            self.statusBar().showMessage(self._m("工作进程启动失败", "Worker failed to start"))

    def _handle_result(self, mode: str, result: dict[str, Any], exit_code: int, stderr: str) -> None:
        if mode == "check" and "summary" in result:
            self._show_check_result(result)
        elif mode == "visualize" and result.get("ok"):
            self._show_images([Path(path) for path in result.get("images", [])])
            for warning in result.get("warnings", []):
                self.output.append(f"\n⚠ {warning}")
            self.output.append(
                self._m("\n可视化完成：\n", "\nVisualization complete:\n") + "\n".join(result.get("images", []))
            )
            self.statusBar().showMessage(self._m("二维靶材图已生成", "2D target image generated"), 5000)
        elif mode == "install" and result.get("ok"):
            self.output.setPlainText(
                self._m(
                    f"✓ Python 包安装完成\n\n目标目录：{result.get('target', self.package_directory)}\n\n",
                    f"✓ Python package installed\n\nTarget: {result.get('target', self.package_directory)}\n\n",
                )
                + result.get("console", "")
            )
            self.statusBar().showMessage(self._m("Python 包安装完成", "Python package installed"), 5000)
            QMessageBox.information(
                self,
                APP_NAME,
                self._m("Python 包安装完成，后续检查会自动加载。", "Package installed and will load in future checks."),
            )
        else:
            message = result.get(
                "message", self._m(f"工作进程退出码：{exit_code}", f"Worker exit code: {exit_code}")
            )
            details = result.get("traceback", "")
            action_name = (
                {"visualize": "可视化", "install": "Python 包安装"}.get(mode, "检查")
                if self.language == "zh"
                else {"visualize": "Visualization", "install": "Package installation"}.get(mode, "Check")
            )
            failure = "失败" if self.language == "zh" else "failed"
            self.output.append(f"\n{action_name} {failure}: {message}\n{details}\n{stderr}")
            self.problems.addItem(str(message))
            self.statusBar().showMessage(f"{action_name} {failure}")
        self.visualize_button.setEnabled(self.species_list.count() > 0)

    def _show_check_result(self, result: dict[str, Any]) -> None:
        errors = result.get("validation_errors", [])
        ok = bool(result.get("ok"))
        heading = (
            ("✓ 检查通过" if ok else "✗ 发现验证问题")
            if self.language == "zh"
            else ("✓ Check passed" if ok else "✗ Validation issues found")
        )
        self.output.setPlainText(
            heading
            + "\n\n"
            + result.get("summary", "")
            + (
                self._m("\n\n脚本输出：\n", "\n\nScript output:\n") + result.get("console", "")
                if result.get("console")
                else ""
            )
            + (self._m("\n\n验证问题：\n- ", "\n\nValidation issues:\n- ") + "\n- ".join(errors) if errors else "")
        )
        self.problems.clear()
        for error in errors:
            self.problems.addItem(error)
        self.block_counts = result.get("block_counts", {})
        self.block_locations = result.get("block_locations", [])
        grid_length = result.get("grid_length")
        self.visualization_grid_length = (
            [float(grid_length[0]), float(grid_length[1])]
            if isinstance(grid_length, list) and len(grid_length) >= 2
            else None
        )
        scales = result.get("length_scales", {})
        self.visualization_length_scales = {
            str(key): float(value)
            for key, value in scales.items()
            if isinstance(value, (int, float))
        } or {"normalized": 1.0}
        self.full_box_check.setChecked(True)
        self._update_range_defaults_from_domain()
        self._populate_explorer()
        self.species_list.clear()
        for name in result.get("species", []):
            item = QListWidgetItem(name)
            item.setFlags(item.flags() | Qt.ItemFlag.ItemIsUserCheckable)
            item.setCheckState(Qt.CheckState.Checked)
            self.species_list.addItem(item)
        geometry = result.get("geometry", "")
        self.visualize_button.setEnabled(geometry == "2Dcartesian" and self.species_list.count() > 0)
        self.statusBar().showMessage(
            self._m("检查通过", "Check passed")
            if ok
            else self._m(f"发现 {len(errors)} 个问题", f"Found {len(errors)} issue(s)")
        )

    def _show_images(self, image_paths: list[Path]) -> None:
        self.preview_tabs.clear()
        for path in image_paths:
            view = InteractiveImageView()
            if view.set_image(path):
                self.preview_tabs.addTab(view, path.stem)
        self.workspace_stack.setCurrentWidget(self.visualization_page)
        self.mode_action.setText(self._t("mode_code"))

    def stop_worker(self) -> None:
        if self.process is not None:
            self.process.kill()
            self.output.append(self._m("\n任务已停止。", "\nTask stopped."))

    def _new_output_directory(self) -> Path:
        base = Path(tempfile.gettempdir()) / "SmileiInspector" / "visualizations"
        output = base / time.strftime("%Y%m%d-%H%M%S")
        output.mkdir(parents=True, exist_ok=True)
        self.settings.setValue("lastOutputDirectory", str(output))
        return output

    def open_output_directory(self) -> None:
        directory = self.settings.value("lastOutputDirectory")
        if directory and Path(str(directory)).exists():
            QDesktopServices.openUrl(QUrl.fromLocalFile(str(directory)))
        else:
            QMessageBox.information(
                self, APP_NAME, self._m("尚未生成可视化文件。", "No visualization has been generated yet.")
            )

    def install_package_from_pypi(self) -> None:
        requirement, accepted = QInputDialog.getText(
            self,
            self._m("从 PyPI 安装 Python 包", "Install Python Package from PyPI"),
            self._m(
                "包名或版本约束（例如 pandas 或 pandas==2.3.0）：",
                "Package name or version constraint (for example pandas or pandas==2.3.0):",
            ),
        )
        if accepted and requirement.strip():
            self._start_package_install(requirement.strip())

    def import_local_package(self) -> None:
        filename, _ = QFileDialog.getOpenFileName(
            self,
            self._m("导入本地 Python 包", "Import Local Python Package"),
            "",
            self._m(
                "Python 包 (*.whl *.zip *.tar.gz);;所有文件 (*)",
                "Python packages (*.whl *.zip *.tar.gz);;All files (*)",
            ),
        )
        if filename:
            self._start_package_install(str(Path(filename).resolve()))

    def _start_package_install(self, requirement: str) -> None:
        self.output.clear()
        self.problems.clear()
        self.output.append(
            self._m(f"正在安装 Python 包：{requirement}\n", f"Installing Python package: {requirement}\n")
        )
        self._start_worker(
            "install",
            ["install-package", "--target", str(self.package_directory), requirement],
        )

    def open_package_directory(self) -> None:
        self.package_directory.mkdir(parents=True, exist_ok=True)
        QDesktopServices.openUrl(QUrl.fromLocalFile(str(self.package_directory)))

    def _confirm_discard_changes(self) -> bool:
        if not self.editor.document().isModified():
            return True
        answer = QMessageBox.question(
            self,
            APP_NAME,
            self._m(
                "当前文件有未保存更改，是否先保存？",
                "The current file has unsaved changes. Save before continuing?",
            ),
            QMessageBox.StandardButton.Save | QMessageBox.StandardButton.Discard | QMessageBox.StandardButton.Cancel,
        )
        if answer == QMessageBox.StandardButton.Save:
            return self.save()
        return answer == QMessageBox.StandardButton.Discard

    def dragEnterEvent(self, event: Any) -> None:  # noqa: N802 - Qt API
        urls = event.mimeData().urls()
        if any(
            url.isLocalFile()
            and (Path(url.toLocalFile()).is_dir() or Path(url.toLocalFile()).suffix.lower() == ".py")
            for url in urls
        ):
            event.acceptProposedAction()

    def dropEvent(self, event: Any) -> None:  # noqa: N802 - Qt API
        for url in event.mimeData().urls():
            path = Path(url.toLocalFile())
            if path.is_dir():
                self.open_folder(path)
                event.acceptProposedAction()
                return
            if path.suffix.lower() == ".py":
                self.open_path(path)
                event.acceptProposedAction()
                return

    def closeEvent(self, event: QCloseEvent) -> None:  # noqa: N802 - Qt API
        if not self._confirm_discard_changes():
            event.ignore()
            return
        if self.process is not None:
            self.process.kill()
        self.settings.setValue("geometry", self.saveGeometry())
        self.settings.setValue("windowState", self.saveState())
        event.accept()


def main(argv: Optional[Sequence[str]] = None) -> int:
    args = list(argv if argv is not None else sys.argv[1:])
    app = QApplication([sys.argv[0], *args])
    app.setApplicationName(APP_NAME)
    app.setOrganizationName("elyann368")
    if sys.platform == "win32":
        app.setFont(QFont("Microsoft YaHei UI", 9))
    elif sys.platform == "darwin":
        app.setFont(QFont("PingFang SC", 13))
    icon_path = resource_path("assets/smilei_inspector_icon.png")
    if icon_path.exists():
        app.setWindowIcon(QIcon(str(icon_path)))
    app.setStyle("Fusion")
    initial_file = next((arg for arg in args if not arg.startswith("-") and Path(arg).suffix.lower() == ".py"), None)
    window = MainWindow(initial_file)
    window.show()
    return app.exec()


if __name__ == "__main__":
    raise SystemExit(main())
