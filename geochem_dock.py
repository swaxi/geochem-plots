"""
Geochemistry Plotting Tools - Dock Widget
==========================================
Contains the main dockable widget with all plotting functionality.
"""

import contextlib
import html
import io
import os
import re
import json
import random
from collections import Counter
from datetime import datetime
from qgis.core import (Qgis, QgsMessageLog, QgsProject, QgsSettings, QgsVectorLayer, QgsField,
                       QgsFeatureRequest, NULL)
from qgis.PyQt.QtWidgets import (
    QDockWidget, QWidget, QVBoxLayout, QHBoxLayout, QLabel, QComboBox,
    QPushButton, QListWidget, QListWidgetItem, QCheckBox,
    QMessageBox, QGroupBox, QTabWidget,
    QGridLayout, QRadioButton, QButtonGroup, QScrollArea,
    QDialog, QFormLayout, QDoubleSpinBox, QSpinBox, QColorDialog, QInputDialog,
    QDialogButtonBox, QSizePolicy, QSplitter, QToolButton,
    QStyle, QStyleOptionComboBox, QStylePainter, QStyledItemDelegate,
    QApplication, QLineEdit, QMenu, QPlainTextEdit
)
from qgis.PyQt.QtGui import (QColor, QImage, QPainter, QPen, QBrush, QPolygonF,
                             QStandardItem, QStandardItemModel)
from qgis.PyQt import sip
from qgis.PyQt.QtCore import Qt, QVariant, pyqtSignal, QPointF, QRectF, QSize, QTimer, QEvent

from . import symbology_bridge
from . import ree_lambdas
from . import diagram_library
from . import workflows

try:
    import matplotlib
    import matplotlib.colors as mcolors
    try:
        from qgis.PyQt.QtCore import QT_VERSION_STR
        qt_major = int(QT_VERSION_STR.split('.')[0])
        
        if qt_major >= 6:
            matplotlib.use('QtAgg')  # Unified backend for Qt6+
        else:
            matplotlib.use('Qt5Agg')
    except Exception:
        matplotlib.use('Qt5Agg')  # Fallback    
    
    import matplotlib.pyplot as plt

    # Arial for all plot text, falling back to DejaVu Sans (via the
    # sans-serif family, so no "font not found" warnings when Arial is
    # missing), with ASCII minus signs. Same settings as Stereoplot and Crustal
    # Flow Mode, so the plots no longer depend on which plugin loads first.
    plt.rcParams.update({
        'font.family': 'sans-serif',
        'font.sans-serif': ['Arial', 'DejaVu Sans'],
        'axes.unicode_minus': False,
    })

    import matplotlib.ticker as ticker
    from matplotlib.patches import Polygon, Rectangle
    from matplotlib.lines import Line2D
    from matplotlib.container import ErrorbarContainer
    from matplotlib.collections import PathCollection
    from matplotlib.transforms import IdentityTransform
    from matplotlib.widgets import RectangleSelector, LassoSelector, CheckButtons, Button
    from matplotlib.path import Path
    from matplotlib.markers import MarkerStyle
    import numpy as np
    from .colour_scales import MISSING_COLOUR, populate_ramp_combo, value_colour_bar, value_colours
    MATPLOTLIB_AVAILABLE = True
except ImportError:
    MATPLOTLIB_AVAILABLE = False

# Qt5/Qt6 Compatibility Layer
# Scoped enums (e.g. Qt.DockWidgetArea.RightDockWidgetArea) work with both
# PyQt6 (QGIS 4) and the PyQt5 5.15 shipped with QGIS 3, so the unscoped
# Qt5-only forms are not needed.
RightDockWidgetArea = Qt.DockWidgetArea.RightDockWidgetArea
LeftDockWidgetArea = Qt.DockWidgetArea.LeftDockWidgetArea
TopDockWidgetArea = Qt.DockWidgetArea.TopDockWidgetArea
BottomDockWidgetArea = Qt.DockWidgetArea.BottomDockWidgetArea
Qt_Horizontal = Qt.Orientation.Horizontal
Qt_Vertical = Qt.Orientation.Vertical
Qt_SizeVerCursor = Qt.CursorShape.SizeVerCursor

# QMessageBox buttons
QMessageBox_Ok = QMessageBox.StandardButton.Ok
QMessageBox_Cancel = QMessageBox.StandardButton.Cancel
QMessageBox_Yes = QMessageBox.StandardButton.Yes
QMessageBox_No = QMessageBox.StandardButton.No

QListWidget_MultiSelection = QListWidget.SelectionMode.MultiSelection
Qt_ScrollBarAlwaysOff = Qt.ScrollBarPolicy.ScrollBarAlwaysOff
Qt_ScrollBarAsNeeded = Qt.ScrollBarPolicy.ScrollBarAsNeeded
Qt_UserRole = Qt.ItemDataRole.UserRole

# Category style panel (interactive legend) enums
Qt_NoBrush = Qt.BrushStyle.NoBrush
QDialog_Accepted = QDialog.DialogCode.Accepted
QDialogButtonBox_Ok = QDialogButtonBox.StandardButton.Ok
QDialogButtonBox_Cancel = QDialogButtonBox.StandardButton.Cancel
QSizePolicy_Fixed = QSizePolicy.Policy.Fixed
QSizePolicy_Preferred = QSizePolicy.Policy.Preferred
QSizePolicy_Ignored = QSizePolicy.Policy.Ignored
QSizePolicy_Minimum = QSizePolicy.Policy.Minimum
QSizePolicy_Maximum = QSizePolicy.Policy.Maximum
QSizePolicy_Expanding = QSizePolicy.Policy.Expanding
QDockWidget_Movable = QDockWidget.DockWidgetFeature.DockWidgetMovable
QDockWidget_Floatable = QDockWidget.DockWidgetFeature.DockWidgetFloatable
QPainter_Antialiasing = QPainter.RenderHint.Antialiasing

# Multi-select (checkable) combo box enums
Qt_Checked = Qt.CheckState.Checked
Qt_Unchecked = Qt.CheckState.Unchecked
QEvent_MouseButtonRelease = QEvent.Type.MouseButtonRelease
QStyle_CC_ComboBox = QStyle.ComplexControl.CC_ComboBox
QStyle_CE_ComboBoxLabel = QStyle.ControlElement.CE_ComboBoxLabel
QComboBox_AdjustToMinimumContents = QComboBox.SizeAdjustPolicy.AdjustToMinimumContentsLengthWithIcon
Qt_ToolTipRole = Qt.ItemDataRole.ToolTipRole
QToolButton_InstantPopup = QToolButton.ToolButtonPopupMode.InstantPopup


# =============================================================================
# CATEGORICAL COLOUR MAPPING UTILITIES
# =============================================================================

CATEGORY_MARKERS = ['o', 's', '^', 'D', 'v', '<', '>', 'p', 'h', '*', 'P', 'X', 'd', '8', 'H']

# Sentinel shown as the first entry of the "Category:" field combo, letting
# users opt out of per-category colouring/markers entirely and plot every
# selected sample with a single shared symbol.
NO_CATEGORY_OPTION = "(none) — plot all points with one symbol"
NO_CATEGORY_LABEL = "All points"

# Marker shapes offered by the interactive category style dialog, paired with
# a human-readable label. Restricted to the subset that _MarkerSymbolWidget
# knows how to draw as a crisp vector glyph.
STYLE_MARKER_OPTIONS = [
    ('Circle', 'o'), ('Square', 's'), ('Triangle up', '^'),
    ('Triangle down', 'v'), ('Diamond', 'D'), ('Plus', 'P'),
    ('Cross', 'X'), ('Star', '*'), ('Triangle left', '<'),
    ('Triangle right', '>'),
]

# Further shapes offered by the style dialog but not used by the default
# marker cycle - these match QGIS pentagon/hexagon/octagon simple markers
# imported with "Use layer symbology".
STYLE_MARKER_OPTIONS_ALL = STYLE_MARKER_OPTIONS + [
    ('Pentagon', 'p'), ('Hexagon', 'h'), ('Octagon', '8'),
]


class _SectionDragBar(QLabel):
    """Thin grab bar under a section: drag it to resize the section above,
    double-click it to reset the section to its natural size."""

    dragStarted = pyqtSignal()
    dragged = pyqtSignal(int)  # vertical distance moved since the press, in pixels
    resetRequested = pyqtSignal()

    def __init__(self, parent=None):
        super().__init__(parent)
        self.setFixedHeight(5)
        self.setCursor(Qt_SizeVerCursor)
        self.setToolTip('Drag to resize this section, double-click to reset its size')
        self.setStyleSheet(
            "QLabel { background: palette(midlight); border-radius: 2px; }"
            "QLabel:hover { background: palette(highlight); }")
        self._press_y = None

    @staticmethod
    def _global_y(event):
        try:
            return event.globalPosition().toPoint().y()  # Qt6
        except AttributeError:
            return event.globalPos().y()  # Qt5

    def mousePressEvent(self, event):
        self._press_y = self._global_y(event)
        self.dragStarted.emit()

    def mouseMoveEvent(self, event):
        if self._press_y is not None:
            self.dragged.emit(self._global_y(event) - self._press_y)

    def mouseReleaseEvent(self, event):
        self._press_y = None

    def mouseDoubleClickEvent(self, event):
        self._press_y = None
        self.resetRequested.emit()


class _CollapsibleSection(QWidget):
    """A titled section whose body can be shown/hidden by clicking its header.

    The header is a full-width flat button ("v Title" when expanded, "> Title"
    when collapsed). When collapsed the section also caps its own height at
    the header's, so a parent layout or splitter hands the freed space to its
    neighbours instead of leaving a gap.

    `main=True` gives the header a stronger look, for the window's top-level
    groups (as opposed to the sub-sections inside a tab).

    With `resizable=True` a drag bar sits under the body: dragging it changes
    the body's height (the body then scrolls if it no longer fits) and
    double-clicking it restores the natural, content-sized height. Until the
    user drags, the body is laid out normally with no scroll area at all.

    `toggling(bool)` is emitted just before the change (argument: the new
    expanded state) and `toggled(bool)` just after, so a parent splitter can
    save and restore its sizes around it.
    """

    toggling = pyqtSignal(bool)
    toggled = pyqtSignal(bool)
    resized = pyqtSignal()  # the body height was changed by dragging/resetting the bar

    _MAX_HEIGHT = 16777215  # QWIDGETSIZE_MAX
    _MIN_BODY_HEIGHT = 30

    def __init__(self, title, body, expanded=True, parent=None, resizable=False, main=False):
        super().__init__(parent)
        self._title = title
        self._content = body
        self._expanded = expanded
        self._scroll = None
        self._drag_start_height = 0

        layout = QVBoxLayout(self)
        layout.setContentsMargins(0, 0, 0, 0)
        layout.setSpacing(2)

        self._header = QPushButton(self)
        self._header.setFlat(True)
        if main:
            self._header.setStyleSheet(
                "QPushButton { text-align: left; font-weight: bold; padding: 4px 8px;"
                " border: none; border-radius: 3px; background: palette(mid); }"
                "QPushButton:hover { background: palette(highlight); color: palette(highlighted-text); }")
        else:
            self._header.setStyleSheet(
                "QPushButton { text-align: left; font-weight: bold; padding: 3px 6px;"
                " border: none; border-radius: 3px; background: palette(midlight); }"
                "QPushButton:hover { background: palette(mid); }")
        self._header.setToolTip('Click to collapse / expand this section')
        self._header.clicked.connect(self.toggle)

        # The holder is what gets shown/hidden and sized; it contains either
        # the body itself or, once the user has dragged the bar, a scroll area
        # wrapping the body.
        self._body = QWidget(self)
        self._holder_layout = QVBoxLayout(self._body)
        self._holder_layout.setContentsMargins(0, 0, 0, 0)
        self._holder_layout.addWidget(body)

        layout.addWidget(self._header)
        # A section that is only resizable by its own drag bar keeps its
        # natural height (no stretch, never grows to soak up spare space in
        # its parent layout); otherwise the body fills whatever it is given.
        layout.addWidget(self._body, 0 if resizable else 1)

        self._bar = None
        if resizable:
            self.setSizePolicy(QSizePolicy_Preferred, QSizePolicy_Maximum)
            self._bar = _SectionDragBar(self)
            self._bar.dragStarted.connect(self._on_drag_started)
            self._bar.dragged.connect(self._on_dragged)
            self._bar.resetRequested.connect(self.reset_body_height)
            layout.addWidget(self._bar)
        self._apply()

    def is_expanded(self):
        return self._expanded

    def toggle(self):
        self.set_expanded(not self._expanded)

    def set_expanded(self, expanded):
        if expanded == self._expanded:
            return
        self.toggling.emit(expanded)
        self._expanded = expanded
        self._apply()
        self.toggled.emit(expanded)

    def _apply(self):
        self._body.setVisible(self._expanded)
        if self._bar is not None:
            self._bar.setVisible(self._expanded)
        self._header.setText(('\u25bc  ' if self._expanded else '\u25b6  ') + self._title)
        if self._expanded:
            self.setMaximumHeight(self._MAX_HEIGHT)
        else:
            self.setMaximumHeight(self._header.sizeHint().height() + 2)
        self._refresh_layouts()

    def _refresh_layouts(self):
        """Invalidate the cached layout sizes of every ancestor, so size hints
        read straight after a change (e.g. by the main window's auto-fit) are
        up to date instead of waiting for Qt to process its layout requests."""
        self.updateGeometry()
        widget = self.parentWidget()
        while widget is not None:
            layout = widget.layout()
            if layout is not None:
                layout.invalidate()
            if isinstance(widget, QDockWidget):
                break
            widget = widget.parentWidget()

    # -- drag-to-resize ----------------------------------------------------

    def _use_scroll(self, scrolling):
        """Move the body into (or back out of) a scroll area inside the holder."""
        if scrolling and self._scroll is None:
            self._holder_layout.removeWidget(self._content)
            scroll = QScrollArea(self._body)
            scroll.setWidgetResizable(True)
            scroll.setStyleSheet('QScrollArea { border: none; background: transparent; }')
            scroll.setWidget(self._content)
            self._holder_layout.addWidget(scroll)
            self._scroll = scroll
        elif not scrolling and self._scroll is not None:
            scroll, self._scroll = self._scroll, None
            self._content = scroll.takeWidget()
            self._holder_layout.removeWidget(scroll)
            scroll.deleteLater()
            self._holder_layout.addWidget(self._content)
            self._content.show()

    def _on_drag_started(self):
        self._drag_start_height = self._body.height()

    def _on_dragged(self, dy):
        height = max(self._MIN_BODY_HEIGHT, self._drag_start_height + dy)
        self._use_scroll(True)
        self._body.setFixedHeight(height)
        self._refresh_layouts()
        self.resized.emit()

    def reset_body_height(self):
        """Undo any drag-resize, returning the body to its natural height."""
        self._body.setMinimumHeight(0)
        self._body.setMaximumHeight(self._MAX_HEIGHT)
        self._use_scroll(False)
        self._refresh_layouts()
        self.resized.emit()


def fit_popup_width(combo, extra=0):
    """Widen `combo`'s drop-down list to its widest entry (plus `extra`
    pixels, e.g. for a tick box) so entries are never cut to '...', even when
    the closed box is narrow. The closed box keeps its own width."""
    view = combo.view()
    metrics = view.fontMetrics()
    # horizontalAdvance (Qt >= 5.11, only option in Qt6) or the older width().
    advance = metrics.horizontalAdvance if hasattr(metrics, 'horizontalAdvance') else metrics.width
    texts = [combo.itemText(i) for i in range(combo.count())]
    widest = max((advance(text) for text in texts), default=0)
    scrollbar = view.verticalScrollBar().sizeHint().width()
    view.setMinimumWidth(widest + extra + scrollbar + 24)


def add_combo_header(combo, text):
    """Append a bold, non-selectable group title to `combo`."""
    combo.addItem(f"— {text} —")
    item = combo.model().item(combo.count() - 1)
    item.setEnabled(False)
    font = item.font()
    font.setBold(True)
    item.setFont(font)


# Item-data role of the spider normalisation dropdown holding a library
# normalisation's own element order.
SPIDER_ORDER_ROLE = Qt_UserRole + 1


class _CheckableComboBox(QComboBox):
    """Drop-down whose entries are ticked rather than picked, so several can
    be selected at once - used for the custom plots' numerators and
    denominators, where ticked entries are added together (Na2O + K2O).
    The closed box shows the ticked entries joined by ' + ', and
    currentText()/setCurrentText() use that same ' + ' form.

    `exclusive_item` (e.g. '1 (none)') cannot be combined with other
    entries: ticking it clears the others and vice versa. Nothing is ticked
    to start with, and the box can be left with nothing ticked - callers
    that need at least one entry (a plot's numerator) must check for that
    themselves and prompt the user, rather than have one silently forced on.
    """

    checkedChanged = pyqtSignal()
    SEPARATOR = ' + '
    INDICATOR_SIZE = 12

    def __init__(self, exclusive_item=None, parent=None):
        super().__init__(parent)
        self._exclusive_item = exclusive_item
        self._updating = False
        self._tick_order = []  # ticked entries in the order they were ticked
        # The click that opens the popup can land its mouse-release over the
        # popup's own viewport (typically row 0, right under the combo box),
        # which the eventFilter below would otherwise read as a deliberate
        # click and toggle. Swallow exactly one release right after opening.
        self._suppress_next_toggle = False
        self.setModel(QStandardItemModel(self))
        self.model().itemChanged.connect(self._on_item_changed)
        # Toggle on click and keep the list open, so several entries can be
        # ticked in one go.
        self.view().viewport().installEventFilter(self)
        # Draw rows as plain list items (the default combo delegate draws
        # them as menu entries, with large menu-style check marks that
        # ignore the indicator size), with compact tick boxes.
        self.setItemDelegate(QStyledItemDelegate(self))
        self.view().setStyleSheet(
            f"QAbstractItemView::indicator {{ width: {self.INDICATOR_SIZE}px; "
            f"height: {self.INDICATOR_SIZE}px; }}")

    def addItems(self, texts):
        self._updating = True
        try:
            for text in texts:
                item = QStandardItem(str(text))
                item.setCheckable(True)
                item.setEditable(False)
                item.setCheckState(Qt_Unchecked)
                self.model().appendRow(item)
        finally:
            self._updating = False
        # Room for the widest entry plus its tick box and spacing.
        fit_popup_width(self, extra=self.INDICATOR_SIZE + 12)
        self._after_change()

    def addItem(self, text, *args):
        self.addItems([text])

    def set_items(self, texts):
        """Replace the entries, keeping ticked entries that are still offered."""
        previous = self.checked_items()
        self.blockSignals(True)
        self.clear()
        self.addItems(texts)
        self.blockSignals(False)
        self.set_checked_items([text for text in previous if text in texts])

    def checked_items(self):
        """Ticked entries, in the order they were ticked (so a sum reads as
        entered, e.g. Na2O + K2O)."""
        model = self.model()
        checked = [model.item(i).text() for i in range(model.rowCount())
                   if model.item(i).checkState() == Qt_Checked]
        self._tick_order = [t for t in self._tick_order if t in checked] + \
            [t for t in checked if t not in self._tick_order]
        return list(self._tick_order)

    def set_checked_items(self, texts):
        self._tick_order = [t for t in dict.fromkeys(texts)]
        texts = set(texts)
        self._updating = True
        try:
            model = self.model()
            for i in range(model.rowCount()):
                item = model.item(i)
                item.setCheckState(Qt_Checked if item.text() in texts else Qt_Unchecked)
        finally:
            self._updating = False
        self._after_change()

    def currentText(self):
        return self.SEPARATOR.join(self.checked_items())

    def setCurrentText(self, text):
        self.set_checked_items([part.strip() for part in str(text).split(self.SEPARATOR)])

    def _on_item_changed(self, item):
        if self._updating:
            return
        if item.checkState() == Qt_Checked:
            self._tick_order = [t for t in self._tick_order if t != item.text()] + [item.text()]
        self._updating = True
        try:
            if item.checkState() == Qt_Checked and self._exclusive_item is not None:
                model = self.model()
                for i in range(model.rowCount()):
                    other = model.item(i)
                    if other is item:
                        continue
                    # The exclusive entry clears everything else; any other
                    # entry clears the exclusive one.
                    if item.text() == self._exclusive_item or other.text() == self._exclusive_item:
                        other.setCheckState(Qt_Unchecked)
        finally:
            self._updating = False
        self._after_change()

    def _after_change(self):
        checked = self.checked_items()
        self.setToolTip(
            (self.currentText() + '\n\n' if len(checked) > 1 else '') +
            'Tick several entries to add them together (e.g. Na2O + K2O).')
        self.update()
        self.checkedChanged.emit()

    def showPopup(self):
        super().showPopup()
        # The press that opens the popup is followed by a release once it's
        # already showing; if that release lands over the popup's viewport
        # (commonly row 0, right under the combo box), it must not toggle.
        self._suppress_next_toggle = True

    def hidePopup(self):
        super().hidePopup()
        # Guard against a stale flag if the opening click's release never
        # reached the viewport (e.g. the popup was opened from the keyboard),
        # so it can't wrongly swallow a real click the next time it opens.
        self._suppress_next_toggle = False

    def eventFilter(self, obj, event):
        if obj is self.view().viewport() and event.type() == QEvent_MouseButtonRelease:
            if self._suppress_next_toggle:
                self._suppress_next_toggle = False
                return True  # swallow the release that opened the popup
            pos = event.position().toPoint() if hasattr(event, 'position') else event.pos()
            index = self.view().indexAt(pos)
            if index.isValid():
                item = self.model().itemFromIndex(index)
                item.setCheckState(Qt_Unchecked if item.checkState() == Qt_Checked else Qt_Checked)
            return True  # consume the release so the list stays open
        return super().eventFilter(obj, event)

    def paintEvent(self, event):
        painter = QStylePainter(self)
        option = QStyleOptionComboBox()
        self.initStyleOption(option)
        option.currentText = self.currentText()
        painter.drawComplexControl(QStyle_CC_ComboBox, option)
        painter.drawControl(QStyle_CE_ComboBoxLabel, option)


class _MarkerSymbolWidget(QWidget):
    """Vector marker preview used by the interactive category legend.

    Painted directly with QPainter (rather than a raster pixmap) so it stays
    crisp at any size and can be restyled live via set_symbol_style().
    """

    def __init__(self, marker, colour, parent=None):
        super().__init__(parent)
        self.marker = marker or 'o'
        try:
            qcolour = QColor(mcolors.to_hex(mcolors.to_rgba(colour or '#000000')))
        except Exception:
            qcolour = QColor('#000000')
        self.colour = qcolour
        self.setMinimumSize(24, 24)
        self.setSizePolicy(QSizePolicy_Fixed, QSizePolicy_Fixed)

    def sizeHint(self):
        return QSize(24, 24)

    def set_symbol_style(self, marker, colour):
        self.marker = marker or 'o'
        try:
            self.colour = QColor(mcolors.to_hex(mcolors.to_rgba(colour or '#000000')))
        except Exception:
            self.colour = QColor('#000000')
        self.update()

    def paintEvent(self, event):
        painter = QPainter(self)
        painter.setRenderHint(QPainter_Antialiasing)

        side = min(self.width(), self.height())
        cx = self.width() / 2.0
        cy = self.height() / 2.0
        r = side * 0.30

        pen = QPen(self.colour)
        pen.setWidthF(max(1.2, side * 0.09))
        painter.setPen(pen)
        painter.setBrush(QBrush(self.colour))

        m = self.marker
        if m == 'o':
            painter.drawEllipse(QPointF(cx, cy), r, r)
        elif m == 's':
            painter.drawRect(QRectF(cx - r, cy - r, 2 * r, 2 * r))
        elif m == '^':
            painter.drawPolygon(QPolygonF([
                QPointF(cx, cy - r), QPointF(cx - r, cy + r), QPointF(cx + r, cy + r)]))
        elif m == 'v':
            painter.drawPolygon(QPolygonF([
                QPointF(cx - r, cy - r), QPointF(cx + r, cy - r), QPointF(cx, cy + r)]))
        elif m == '<':
            painter.drawPolygon(QPolygonF([
                QPointF(cx - r, cy), QPointF(cx + r, cy - r), QPointF(cx + r, cy + r)]))
        elif m == '>':
            painter.drawPolygon(QPolygonF([
                QPointF(cx + r, cy), QPointF(cx - r, cy - r), QPointF(cx - r, cy + r)]))
        elif m == 'D':
            painter.drawPolygon(QPolygonF([
                QPointF(cx, cy - r), QPointF(cx + r, cy), QPointF(cx, cy + r), QPointF(cx - r, cy)]))
        elif m in ('P', '+'):
            painter.setBrush(Qt_NoBrush)
            painter.drawLine(QPointF(cx - r, cy), QPointF(cx + r, cy))
            painter.drawLine(QPointF(cx, cy - r), QPointF(cx, cy + r))
            if m == 'P':
                painter.setBrush(QBrush(self.colour))
                painter.drawRect(QRectF(cx - r * 0.38, cy - r * 0.38, r * 0.76, r * 0.76))
        elif m in ('X', 'x'):
            painter.setBrush(Qt_NoBrush)
            painter.drawLine(QPointF(cx - r, cy - r), QPointF(cx + r, cy + r))
            painter.drawLine(QPointF(cx - r, cy + r), QPointF(cx + r, cy - r))
        elif m == '*':
            painter.setBrush(Qt_NoBrush)
            painter.drawLine(QPointF(cx - r, cy), QPointF(cx + r, cy))
            painter.drawLine(QPointF(cx, cy - r), QPointF(cx, cy + r))
            painter.drawLine(QPointF(cx - r * 0.72, cy - r * 0.72), QPointF(cx + r * 0.72, cy + r * 0.72))
            painter.drawLine(QPointF(cx - r * 0.72, cy + r * 0.72), QPointF(cx + r * 0.72, cy - r * 0.72))
        elif m in ('p', 'h', '8'):
            sides = {'p': 5, 'h': 6, '8': 8}[m]
            # Pentagon and hexagon point up (as in matplotlib); the octagon
            # has flat top/bottom edges.
            offset = -math.pi / 2 if m != '8' else math.pi / 8
            painter.drawPolygon(QPolygonF([
                QPointF(cx + r * math.cos(offset + 2 * math.pi * k / sides),
                        cy + r * math.sin(offset + 2 * math.pi * k / sides))
                for k in range(sides)]))
        else:
            painter.drawEllipse(QPointF(cx, cy), r, r)

        painter.end()


def create_categorical_color_map(sample_names):
    """Create a colour and marker map based on unique category values in sample_names."""
    unique_categories = list(dict.fromkeys(sample_names))
    n_categories = len(unique_categories)
    
    if n_categories <= 10:
        cmap = plt.cm.tab10
        colors = [cmap(i / 10) for i in range(n_categories)]
    elif n_categories <= 20:
        cmap = plt.cm.tab20
        colors = [cmap(i / 20) for i in range(n_categories)]
    else:
        cmap = plt.cm.turbo
        colors = [cmap(i / n_categories) for i in range(n_categories)]
    
    category_colors = {cat: colors[i] for i, cat in enumerate(unique_categories)}
    category_markers = {cat: CATEGORY_MARKERS[i % len(CATEGORY_MARKERS)] for i, cat in enumerate(unique_categories)}
    
    sample_colors = [category_colors[name] for name in sample_names]
    sample_markers = [category_markers[name] for name in sample_names]
    
    return category_colors, sample_colors, unique_categories, category_markers, sample_markers


# Legend/panel labels end with a " (n=x/y)" count suffix (older plots used
# " (n=x)"); this matches either, so it can be stripped or replaced.
CATEGORY_COUNT_SUFFIX_RE = re.compile(r'\s*\(n=\d+(?:/\d+)?\)$')


def category_count_pairs(selected_names, plotted_names):
    """Return {category: (plotted, selected)} sample counts.

    `selected_names` holds the category of every selected sample,
    `plotted_names` the category of every sample actually drawn (i.e. with
    all the variables the plot needs), so the two can differ.
    """
    selected = Counter(selected_names)
    plotted = Counter(plotted_names)
    return {category: (plotted.get(category, 0), n) for category, n in selected.items()}


def format_category_count(category_counts, category):
    """'n=x/y' (x plotted of y selected samples) for a category, or 'n=x'
    when only a single count is known."""
    count = category_counts.get(category, 0)
    if isinstance(count, tuple):
        return f'n={count[0]}/{count[1]}'
    return f'n={count}'


# =============================================================================
# NORMALIZATION VALUES
# =============================================================================

# Chondrite normalisation values

SUN_MCDONOUGH_1989_C1_CHONDRITE_VALUES = {
    'Li': 1.57, 'F': 60.7, 'P': 1220.0, 'K': 545.0,
    'Ti': 445.0, 'Rb': 2.32, 'Sr': 7.26, 'Y': 1.57,
    'Zr': 3.87, 'Nb': 0.246, 'Mo': 0.92, 'Sn': 1.72,
    'Sb': 0.16, 'Cs': 0.188, 'Ba': 2.41, 'La': 0.237,
    'Ce': 0.612, 'Pr': 0.095, 'Nd': 0.467, 'Sm': 0.153,
    'Eu': 0.058, 'Gd': 0.2055, 'Tb': 0.0374, 'Dy': 0.254,
    'Ho': 0.0566, 'Er': 0.1655, 'Tm': 0.0255, 'Yb': 0.17,
    'Lu': 0.0254, 'Hf': 0.1066, 'Ta': 0.014, 'W': 0.095,
    'Tl': 0.14, 'Pb': 2.47, 'Th': 0.029, 'U': 0.008,
}
MCDONOUGH_SUN_1995_C1_CHONDRITE_VALUES = {
    'Li': 1.5, 'Be': 0.025, 'B': 0.9, 'C': 35000.0,
    'N': 3180.0, 'F': 60.0, 'Na': 5100.0, 'Mg': 96500.0,
    'Al': 8600.0, 'Si': 106500.0, 'P': 1080.0, 'S': 54000.0,
    'Cl': 680.0, 'K': 550.0, 'Ca': 9250.0, 'Sc': 5.92,
    'Ti': 440.0, 'V': 56.0, 'Cr': 2650.0, 'Mn': 1920.0,
    'Fe': 181000.0, 'Co': 500.0, 'Ni': 10500.0, 'Cu': 120.0,
    'Zn': 310.0, 'Ga': 9.2, 'Ge': 31.0, 'As': 1.85,
    'Se': 21.0, 'Br': 3.57, 'Rb': 2.3, 'Sr': 7.25,
    'Y': 1.57, 'Zr': 3.82, 'Nb': 0.24, 'Mo': 0.9,
    'Ru': 0.71, 'Rh': 0.13, 'Pd': 0.55, 'Ag': 0.2,
    'Cd': 0.71, 'In': 0.08, 'Sn': 1.65, 'Sb': 0.14,
    'Te': 2.33, 'I': 0.45, 'Cs': 0.19, 'Ba': 2.41,
    'La': 0.237, 'Ce': 0.613, 'Pr': 0.0928, 'Nd': 0.457,
    'Sm': 0.148, 'Eu': 0.056299999999999996, 'Gd': 0.199, 'Tb': 0.0361,
    'Dy': 0.246, 'Ho': 0.0546, 'Er': 0.16, 'Tm': 0.0247,
    'Yb': 0.161, 'Lu': 0.0246, 'Hf': 0.103, 'Ta': 0.0136,
    'W': 0.093, 'Re': 0.04, 'Os': 0.49, 'Ir': 0.455,
    'Pt': 1.01, 'Au': 0.14, 'Hg': 0.3, 'Tl': 0.14,
    'Pb': 2.47, 'Bi': 0.11, 'Th': 0.029, 'U': 0.0074,
}
BOYNTON_1984_CHONDRITE_VALUES = {
    'La': 0.31, 'Ce': 0.808, 'Pr': 0.122, 'Nd': 0.6,
    'Sm': 0.195, 'Eu': 0.0735, 'Gd': 0.259, 'Tb': 0.0474,
    'Dy': 0.322, 'Ho': 0.0718, 'Er': 0.21, 'Tm': 0.0324,
    'Yb': 0.209, 'Lu': 0.0322,
}
NAKAMURA_1974_CHONDRITE_VALUES = {
    'La': 0.329, 'Ce': 0.865, 'Pr': 0.112, 'Nd': 0.63,
    'Sm': 0.203, 'Eu': 0.077, 'Gd': 0.276, 'Tb': 0.047,
    'Dy': 0.343, 'Ho': 0.07, 'Er': 0.225, 'Tm': 0.03,
    'Yb': 0.22, 'Lu': 0.0339,
}

# Backwards-compatible alias used by existing code paths.
CHONDRITE_VALUES = MCDONOUGH_SUN_1995_C1_CHONDRITE_VALUES

# Primitive mantle, depleted mantle and other normalisation values

PRIMITIVE_MANTLE_MCDONOUGH_SUN_1995_VALUES = {
    'Ag': 0.008, 'Al': 23500, 'As': 0.05, 'Au': 0.001, 'B': 0.3, 'Ba': 6.6, 'Be': 0.068,
    'Bi': 0.0025, 'Br': 0.05, 'C': 120, 'Ca': 25300, 'Cd': 0.04, 'Ce': 1.675, 'Cl': 17,
    'Co': 105, 'Cr': 2625, 'Cs': 0.021, 'Cu': 30, 'Dy': 0.674, 'Er': 0.438, 'Eu': 0.154,
    'F': 25, 'Fe': 62600, 'Ga': 4, 'Gd': 0.544, 'Ge': 1.1, 'Hf': 0.283, 'Hg': 0.01,
    'Ho': 0.149, 'I': 0.01, 'In': 0.011, 'Ir': 0.0032, 'K': 240, 'La': 0.648, 'Li': 1.6,
    'Lu': 0.0675, 'Mg': 228000, 'Mn': 1045, 'Mo': 0.05, 'N': 2, 'Na': 2670, 'Nb': 0.658,
    'Nd': 1.25, 'Ni': 1960, 'Os': 0.0034, 'P': 90, 'Pb': 0.15, 'Pd': 0.0039, 'Pr': 0.254,
    'Pt': 0.0071, 'Rb': 0.6, 'Re': 0.00028, 'Rh': 0.0009, 'Ru': 0.005, 'S': 250, 'Sb': 0.0055,
    'Sc': 16.2, 'Se': 0.075, 'Si': 210000, 'Sm': 0.406, 'Sn': 0.13, 'Sr': 19.9, 'Ta': 0.037,
    'Tb': 0.099, 'Te': 0.012, 'Th': 0.0795, 'Ti': 1205, 'Tl': 0.0035, 'Tm': 0.068,
    'U': 0.0203, 'V': 82, 'W': 0.029, 'Y': 4.3, 'Yb': 0.441, 'Zn': 55, 'Zr': 10.5,
}

DEPLETED_MANTLE_SALTERS_STRACKE_2004_VALUES = {
    'Ag': 0.006, 'Ar': 0.00121, 'As': 0.0074, 'Au': 0.001, 'Be': 0.025, 'Bi': 0.00039,
    'Cs': 0.00132, 'He': 0.000157, 'Hg': 0.01, 'In': 0.0122, 'Ir': 0.0029, 'La': 0.234,
    'Li': 0.7, 'Lu': 0.063, 'Mo': 0.025, 'N': 0.04, 'Nb': 0.21, 'Nd': 0.713, 'Ni': 1960,
    'Os': 0.00299, 'P': 40.7, 'Pb': 0.0232, 'Pd': 0.0052, 'Pr': 0.131, 'Pt': 0.0062,
    'Rb': 0.088, 'Re': 0.000157, 'Rh': 0.001, 'Ru': 0.0057, 'S': 119, 'Sb': 0.0026,
    'Sc': 16.3, 'Se': 0.072, 'Sm': 0.27, 'Sn': 0.1, 'Sr': 9.8, 'Ta': 0.0138, 'Tb': 0.075,
    'Te': 0.0151, 'Th': 0.0137, 'Ti': 798, 'Tl': 0.00038, 'Tm': 0.06, 'U': 0.0047, 'V': 79,
    'W': 0.0035, 'Y': 4.07, 'Yb': 0.401, 'Zn': 56, 'Zr': 7.94,
}

DEPLETED_MANTLE_WORKMAN_HART_2005_VALUES = {
    'Gd': 0.358, 'Hf': 0.157, 'Ho': 0.115, 'La': 0.192, 'Lu': 0.058, 'Nb': 0.1485,
    'Nd': 0.581, 'Pb': 0.018, 'Pr': 0.107, 'Rb': 0.05, 'Sm': 0.239, 'Sr': 7.664, 'Ta': 0.0096,
    'Tb': 0.07, 'Th': 0.0079, 'Ti': 716.3, 'U': 0.0032, 'Y': 3.328, 'Yb': 0.365, 'Zr': 5.082,
}

PRIMITIVE_MANTLE_SUN_MCDONOUGH_1989_VALUES = {
    'Cs': 0.032, 'Tl': 0.005, 'Rb': 0.635, 'Ba': 6.989, 'W': 0.020,
    'Th': 0.085, 'U': 0.021, 'Nb': 0.713, 'Ta': 0.041, 'K': 250,
    'La': 0.687, 'Ce': 1.775, 'Pb': 0.185, 'Pr': 0.276, 'Mo': 0.063,
    'Sr': 21.1, 'P': 95, 'Nd': 1.354, 'F': 26, 'Sm': 0.444,
    'Zr': 11.2, 'Hf': 0.309, 'Eu': 0.168, 'Sn': 0.170, 'Sb': 0.005,
    'Ti': 1300, 'Gd': 0.596, 'Tb': 0.108, 'Dy': 0.737, 'Li': 1.60,
    'Y': 4.55, 'Ho': 0.164, 'Er': 0.480, 'Tm': 0.074, 'Yb': 0.493,
    'Lu': 0.074,
}

N_TYPE_MORB_SUN_MCDONOUGH_1989_VALUES = {
    'Cs': 0.0070, 'Tl': 0.0014, 'Rb': 0.56, 'Ba': 6.30, 'W': 0.010,
    'Th': 0.120, 'U': 0.047, 'Nb': 2.33, 'Ta': 0.132, 'K': 600,
    'La': 2.50, 'Ce': 7.50, 'Pb': 0.30, 'Pr': 1.32, 'Mo': 0.31,
    'Sr': 90, 'P': 510, 'Nd': 7.30, 'F': 210, 'Sm': 2.63,
    'Zr': 74, 'Hf': 2.05, 'Eu': 1.02, 'Sn': 1.1, 'Sb': 0.01,
    'Ti': 7600, 'Gd': 3.680, 'Tb': 0.670, 'Dy': 4.550, 'Li': 4.3,
    'Y': 28, 'Ho': 1.01, 'Er': 2.97, 'Tm': 0.456, 'Yb': 3.05,
    'Lu': 0.455,
}

E_TYPE_MORB_SUN_MCDONOUGH_1989_VALUES = {
    'Cs': 0.063, 'Tl': 0.013, 'Rb': 5.04, 'Ba': 57, 'W': 0.092,
    'Th': 0.60, 'U': 0.18, 'Nb': 8.30, 'Ta': 0.47, 'K': 2100,
    'La': 6.30, 'Ce': 15.0, 'Pb': 0.60, 'Pr': 2.05, 'Mo': 0.47,
    'Sr': 155, 'P': 620, 'Nd': 9.00, 'F': 250, 'Sm': 2.60,
    'Zr': 73, 'Hf': 2.03, 'Eu': 0.91, 'Sn': 0.8, 'Sb': 0.01,
    'Ti': 6000, 'Gd': 2.970, 'Tb': 0.530, 'Dy': 3.550, 'Li': 3.5,
    'Y': 22, 'Ho': 0.790, 'Er': 2.31, 'Tm': 0.356, 'Yb': 2.37,
    'Lu': 0.354,
}

OIB_SUN_MCDONOUGH_1989_VALUES = {
    'Cs': 0.387, 'Tl': 0.077, 'Rb': 31.0, 'Ba': 350, 'W': 0.560,
    'Th': 4.00, 'U': 1.02, 'Nb': 48.0, 'Ta': 2.70, 'K': 12000,
    'La': 37.0, 'Ce': 80.0, 'Pb': 3.20, 'Pr': 9.70, 'Mo': 2.40,
    'Sr': 660, 'P': 2700, 'Nd': 38.5, 'F': 1150, 'Sm': 10.0,
    'Zr': 280, 'Hf': 7.80, 'Eu': 3.00, 'Sn': 2.7, 'Sb': 0.03,
    'Ti': 17200, 'Gd': 7.620, 'Tb': 1.050, 'Dy': 5.600, 'Li': 5.6,
    'Y': 29, 'Ho': 1.06, 'Er': 2.62, 'Tm': 0.350, 'Yb': 2.16,
    'Lu': 0.300,
}

# Upper continental crust normalisation values. Major-element entries are
# converted to ppm-equivalent elemental concentrations where required by the
# existing spider-diagram routines (K from K2O, Ti from TiO2, P from P2O5).

UPPER_CONTINENTAL_CRUST_RUDNICK_GAO_2003_VALUES = {
    'Li': 24, 'Be': 2.1, 'B': 17, 'N': 83, 'F': 557, 'S': 621, 'Cl': 370,
    'K': 23243, 'Sc': 14.0, 'Ti': 3837, 'V': 97, 'Cr': 92, 'Co': 17.3,
    'Ni': 47, 'Cu': 28, 'Zn': 67, 'Ga': 17.5, 'Ge': 1.4, 'As': 4.8,
    'Se': 0.09, 'Br': 1.6, 'Rb': 84, 'Sr': 320, 'Y': 21, 'Zr': 193,
    'Nb': 12, 'Mo': 1.1, 'Ag': 0.053, 'Cd': 0.09, 'In': 0.056,
    'Sn': 2.1, 'Sb': 0.4, 'I': 1.4, 'Cs': 4.9, 'Ba': 624,
    'La': 31, 'Ce': 63, 'Pr': 7.1, 'Nd': 27, 'Sm': 4.7, 'Eu': 1.0,
    'Gd': 4.0, 'Tb': 0.7, 'Dy': 3.9, 'Ho': 0.83, 'Er': 2.3,
    'Tm': 0.30, 'Yb': 2.0, 'Lu': 0.31, 'Hf': 5.3, 'Ta': 0.9,
    'W': 1.9, 'Re': 0.000198, 'Os': 0.000031, 'Ir': 0.000022,
    'Pt': 0.0005, 'Au': 0.0015, 'Hg': 0.05, 'Tl': 0.9, 'Pb': 17,
    'Bi': 0.16, 'Th': 10.5, 'U': 2.7, 'P': 655,
}

UPPER_CONTINENTAL_CRUST_TAYLOR_MCLENNAN_1985_VALUES = {
    'K': 28141, 'Ti': 2998, 'P': 873, 'Rb': 112, 'Sr': 350, 'Y': 22,
    'Zr': 190, 'Ba': 550, 'La': 30, 'Ce': 64, 'Nd': 26, 'Sm': 4.5,
    'Eu': 0.88, 'Tb': 0.64, 'Yb': 2.2, 'Lu': 0.32, 'Hf': 5.8,
    'Ta': 1.5, 'Pb': 17, 'Th': 10.7, 'U': 2.8,
}

# Backwards-compatible alias used by existing code paths.
PRIMITIVE_MANTLE_VALUES = PRIMITIVE_MANTLE_MCDONOUGH_SUN_1995_VALUES

NORMALIZATION_OPTIONS = [
    ("Chondrite - Sun and McDonough (1989) (C1 chondrite)", SUN_MCDONOUGH_1989_C1_CHONDRITE_VALUES),
    ("Chondrite - McDonough and Sun (1995) (C1 chondrite)", MCDONOUGH_SUN_1995_C1_CHONDRITE_VALUES),
    ("Chondrite - Boynton (1984)", BOYNTON_1984_CHONDRITE_VALUES),
    ("Chondrite - Nakamura (1974)", NAKAMURA_1974_CHONDRITE_VALUES),
    ("Primitive Mantle - Sun and McDonough (1989)", PRIMITIVE_MANTLE_SUN_MCDONOUGH_1989_VALUES),
    ("Primitive Mantle - McDonough and Sun (1995)", PRIMITIVE_MANTLE_MCDONOUGH_SUN_1995_VALUES),
    ("OIB - Sun and McDonough (1989)", OIB_SUN_MCDONOUGH_1989_VALUES),
    ("N-MORB - Sun and McDonough (1989)", N_TYPE_MORB_SUN_MCDONOUGH_1989_VALUES),
    ("E-MORB - Sun and McDonough (1989)", E_TYPE_MORB_SUN_MCDONOUGH_1989_VALUES),
    ("Depleted Mantle - Salters and Stracke (2004)", DEPLETED_MANTLE_SALTERS_STRACKE_2004_VALUES),
    ("Depleted Mantle - Workman and Hart (2005)", DEPLETED_MANTLE_WORKMAN_HART_2005_VALUES),
    ("Upper Continental Crust - Rudnick and Gao (2003)", UPPER_CONTINENTAL_CRUST_RUDNICK_GAO_2003_VALUES),
    ("Upper Continental Crust - Taylor and McLennan (1985)", UPPER_CONTINENTAL_CRUST_TAYLOR_MCLENNAN_1985_VALUES),
]

EXTENDED_SPIDER_ORDER = [
    'Ba', 'Rb', 'Th', 'K', 'Nb', 'Ta', 'La', 'Ce', 'Sr', 'Nd',
    'P', 'Sm', 'Zr', 'Hf', 'Ti', 'Tb', 'Y', 'Tm', 'Yb'
]

REE_ORDER = [
    'La', 'Ce', 'Pr', 'Nd', 'Sm', 'Eu', 'Gd', 'Tb', 'Dy', 'Ho', 'Er', 'Tm', 'Yb', 'Lu'
]

EXTENDED_ORDER_ALT = [
    'Cs', 'Rb', 'Ba', 'Th', 'U', 'Nb', 'Ta', 'K', 'La', 'Ce', 'Pb',
    'Pr', 'Sr', 'Nd', 'Sm', 'Zr', 'Hf', 'Eu', 'Ti', 'Gd', 'Tb',
    'Dy', 'Y', 'Ho', 'Er', 'Tm', 'Yb', 'Lu'
]

REE_ELEMENTS = ['La', 'Ce', 'Pr', 'Nd', 'Sm', 'Eu', 'Gd', 'Tb', 'Dy', 'Ho', 'Er', 'Tm', 'Yb', 'Lu']

CUSTOM_XY_ELEMENTS = [
    '1 (none)', 'Ag', 'Al', 'Al2O3', 'As', 'Au', 'B', 'Ba', 'Bi', 'Ca', 'CaO',
    'Cd', 'Ce', 'Co', 'Cr', 'Cr2O3', 'Cs', 'Cu', 'Dy', 'Er', 'Eu', 'F', 'Fe',
    'Fe2O3', 'Fe2O3-T', 'FeO', 'FeO-T', 'Ga', 'Gd', 'Ge', 'Hf', 'Ho', 'K', 'K2O', 'La', 'Lu',
    'Mg#', 'Mg', 'MgO', 'Mn', 'MnO', 'Mo', 'Na', 'Na2O', 'Nb', 'Nd', 'Ni',
    'NiO', 'P', 'P2O5', 'Pb', 'Pr', 'Rb', 'S', 'Sb', 'Sc', 'Se', 'Si', 'SiO2',
    'Sm', 'Sn', 'Sr', 'Ta', 'Tb', 'Th', 'Ti', 'TiO2', 'Tm', 'U', 'V', 'W',
    'Y', 'Yb', 'Zn', 'Zr'
]

MW_MGO = 40.304
MW_FEO = 71.844


# =============================================================================
# UNIT & OXIDE CONVERSION UTILITIES
# =============================================================================
# Molar masses (g/mol, IUPAC standard atomic weights) for elements that are
# commonly reported as an oxide wt% in whole-rock geochemistry, used to
# convert between elemental (ppm) and oxide (wt%) concentrations.
ELEMENT_MOLAR_MASS = {
    'Si': 28.085, 'Ti': 47.867, 'Al': 26.982, 'Fe': 55.845, 'Mn': 54.938,
    'Mg': 24.305, 'Ca': 40.078, 'Na': 22.990, 'K': 39.098, 'P': 30.974,
    'Cr': 51.996, 'Ni': 58.693, 'O': 15.999,
}

# oxide formula -> (element symbol, atoms of element, atoms of oxygen)
OXIDE_COMPOSITION = {
    'SiO2': ('Si', 1, 2), 'TiO2': ('Ti', 1, 2), 'Al2O3': ('Al', 2, 3),
    'Fe2O3': ('Fe', 2, 3), 'FeO': ('Fe', 1, 1), 'MnO': ('Mn', 1, 1),
    'MgO': ('Mg', 1, 1), 'CaO': ('Ca', 1, 1), 'Na2O': ('Na', 2, 1),
    'K2O': ('K', 2, 1), 'P2O5': ('P', 2, 5), 'Cr2O3': ('Cr', 2, 3),
    'NiO': ('Ni', 1, 1),
}

# Element -> its most common oxide form in whole-rock geochemistry reporting.
ELEMENT_TO_OXIDE = {element: oxide for oxide, (element, _, _) in OXIDE_COMPOSITION.items()
                    # Fe maps to Fe2O3 (total iron) by convention; FeO stays reachable via OXIDE_COMPOSITION.
                    if not (oxide == 'FeO')}

# FeO and Fe2O3 are often reported as an explicit "total" - all iron
# recalculated as that one oxide - under a field name that tags the base
# oxide name with some spelling of "total": FeOT, FeOt, FeO*, FeOtot,
# FeO-tot, FeO(T), FeO(t)... (and the same for Fe2O3). These report the same
# species as a plain 'FeO'/'Fe2O3' field, just under a different name, so
# they are recognised as if they were that oxide field - but only once a
# genuine 'FeO'/'Fe2O3' field has been ruled out (see _find_element_field_in_names).
TOTAL_IRON_OXIDES = ('FeO', 'Fe2O3')


def _total_iron_field_variants(oxide):
    """Field-name spellings for `oxide` ('FeO' or 'Fe2O3') reported as total
    iron, e.g. 'FeOT', 'FeOt', 'FeO*', 'FeOtot', 'FeO-tot', 'FeO(T)', 'FeO(t)'."""
    tags = ('T', 't', 'Tot', 'tot', 'TOT', 'Total', 'total', 'TOTAL')
    seps = ('', '_', '-', ' ')
    unit_suffixes = ('', '_pct', '_PCT', '_wt', '_WT')
    variants = [f'{oxide}*']
    for sep in seps:
        for tag in tags:
            for suffix in unit_suffixes:
                variants.append(f'{oxide}{sep}{tag}{suffix}')
    for tag in ('T', 't'):
        variants.append(f'{oxide}({tag})')
    return variants


# Explicit "total iron" entries offered in the Custom XY/Ternary and bubble
# "Size by" dropdowns, distinct from 'FeO'/'Fe2O3': those only fall back to
# a FeOT-style field when no real FeO/Fe2O3 field exists (find_element_field),
# so picking 'FeO-T'/'Fe2O3-T' explicitly always reads the total-iron field,
# even when a separate (non-total) FeO/Fe2O3 field is also present.
TOTAL_IRON_TERM_OXIDE = {'FeO-T': 'FeO', 'Fe2O3-T': 'Fe2O3'}


def find_total_iron_field(layer, oxide):
    """Field in `layer` reporting *total* iron as `oxide` ('FeO' or 'Fe2O3')
    under one of its common "total" spellings (FeOT, FeOt, FeO*, FeOtot,
    FeO-tot, FeO(T), FeO(t)...), or None if there isn't one. A plain
    'FeO'/'Fe2O3' field is a different, unlabelled quantity, not this."""
    variants = {v.upper() for v in _total_iron_field_variants(oxide)}
    for field in layer.fields():
        if field.name().upper() in variants:
            return field.name()
    return None


def _is_custom_term_available(layer, term):
    """Whether `term` (an entry from CUSTOM_XY_ELEMENTS, 'Mg#', or a plain
    field name from "show all numeric fields") has a usable field in `layer`."""
    if term in TOTAL_IRON_TERM_OXIDE:
        return find_total_iron_field(layer, TOTAL_IRON_TERM_OXIDE[term]) is not None
    return find_element_field(layer, term) is not None


def _oxide_element_mass_fraction(oxide):
    """Fraction of an oxide's molar mass contributed by its element."""
    element, n_el, n_o = OXIDE_COMPOSITION[oxide]
    element_mass = n_el * ELEMENT_MOLAR_MASS[element]
    oxide_mass = element_mass + n_o * ELEMENT_MOLAR_MASS['O']
    return element_mass / oxide_mass


def oxide_pct_to_element_ppm(oxide, wt_pct):
    """Convert oxide wt% (e.g. TiO2) to elemental ppm (e.g. Ti)."""
    return wt_pct * _oxide_element_mass_fraction(oxide) * 10000.0


def element_ppm_to_oxide_pct(oxide, ppm):
    """Convert elemental ppm (e.g. Ti) to the corresponding oxide wt% (e.g. TiO2)."""
    return (ppm / 10000.0) / _oxide_element_mass_fraction(oxide)


_PPB_UNIT_MARKERS = ('_PPB', '(PPB)', '[PPB]')
_PPM_UNIT_MARKERS = ('_PPM', '(PPM)', '[PPM]')
_PCT_UNIT_MARKERS = ('_PCT', '_WTPCT', '_WT_PCT', '_WT%', '(PCT)', '(WT%)', '%')


def _field_unit_hint(field_name):
    """Guess a field's stored unit ('ppb'/'ppm'/'pct') from its name, or
    None if the name carries no recognisable unit marker."""
    upper = field_name.upper()
    if any(marker in upper for marker in _PPB_UNIT_MARKERS):
        return 'ppb'
    if any(marker in upper for marker in _PPM_UNIT_MARKERS):
        return 'ppm'
    if any(marker in upper for marker in _PCT_UNIT_MARKERS) or upper.endswith('_WT'):
        return 'pct'
    return None


def _value_to_ppm(raw_value, field_name, default_unit='ppm'):
    """Convert a raw stored value to ppm, guessing its unit from the field name."""
    unit = _field_unit_hint(field_name) or default_unit
    if unit == 'ppb':
        return raw_value * 0.001
    if unit == 'pct':
        return raw_value * 10000.0
    return raw_value


def _value_to_pct(raw_value, field_name, default_unit='pct'):
    """Convert a raw stored value to wt%, guessing its unit from the field name."""
    unit = _field_unit_hint(field_name) or default_unit
    if unit == 'ppb':
        return raw_value * 1e-7
    if unit == 'ppm':
        return raw_value * 1e-4
    return raw_value


# =============================================================================
# FIELD NAME MATCHING UTILITIES
# =============================================================================
import re
from functools import lru_cache

# Naturally occurring isotopes of the elements that are commonly reported
# with a mass number in LA-ICP-MS / ICP-MS datasets (e.g. Sr88, Y89, La139,
# or 88Sr), most abundant first. When several isotopes of the same element
# are present in a layer, the earliest one listed here is preferred.
ELEMENT_ISOTOPE_MASSES = {
    'Li': (7, 6), 'Be': (9,), 'B': (11, 10), 'C': (12, 13), 'N': (14, 15), 'F': (19,),
    'Na': (23,), 'Mg': (24, 26, 25), 'Al': (27,), 'Si': (28, 29, 30), 'P': (31,),
    'S': (32, 34, 33, 36), 'Cl': (35, 37), 'K': (39, 41, 40),
    'Ca': (40, 44, 42, 48, 43, 46), 'Sc': (45,), 'Ti': (48, 46, 47, 49, 50),
    'V': (51, 50), 'Cr': (52, 53, 50, 54), 'Mn': (55,), 'Fe': (56, 54, 57, 58),
    'Co': (59,), 'Ni': (58, 60, 62, 61, 64), 'Cu': (63, 65),
    'Zn': (64, 66, 68, 67, 70), 'Ga': (69, 71), 'Ge': (74, 72, 70, 73, 76),
    'As': (75,), 'Se': (80, 78, 76, 82, 77, 74), 'Br': (79, 81),
    'Rb': (85, 87), 'Sr': (88, 86, 87, 84), 'Y': (89,), 'Zr': (90, 94, 92, 91, 96),
    'Nb': (93,), 'Mo': (98, 96, 95, 92, 94, 97, 100),
    'Ru': (102, 101, 104, 100, 99, 96, 98), 'Rh': (103,),
    'Pd': (106, 108, 105, 110, 104, 102), 'Ag': (107, 109),
    'Cd': (114, 112, 111, 110, 113, 116, 106, 108), 'In': (115, 113),
    'Sn': (120, 118, 116, 119, 117, 124, 122, 112, 114, 115), 'Sb': (121, 123),
    'Te': (130, 128, 126, 125, 124, 122, 123, 120), 'I': (127,), 'Cs': (133,),
    'Ba': (138, 137, 136, 135, 134, 130, 132), 'La': (139, 138),
    'Ce': (140, 142, 138, 136), 'Pr': (141,),
    'Nd': (142, 144, 146, 143, 145, 148, 150),
    'Sm': (152, 154, 147, 149, 148, 150, 144), 'Eu': (153, 151),
    'Gd': (158, 160, 156, 157, 155, 154, 152), 'Tb': (159,),
    'Dy': (164, 162, 163, 161, 160, 158, 156), 'Ho': (165,),
    'Er': (166, 168, 167, 170, 164, 162), 'Tm': (169,),
    'Yb': (174, 172, 173, 171, 176, 170, 168), 'Lu': (175, 176),
    'Hf': (180, 178, 179, 177, 176, 174), 'Ta': (181, 180),
    'W': (184, 186, 182, 183, 180), 'Re': (187, 185),
    'Os': (192, 190, 189, 188, 187, 186, 184), 'Ir': (193, 191),
    'Pt': (195, 194, 196, 198, 192, 190), 'Au': (197,),
    'Hg': (202, 200, 199, 201, 198, 204, 196), 'Tl': (205, 203),
    'Pb': (208, 206, 207, 204), 'Bi': (209,), 'Th': (232,), 'U': (238, 235, 234),
}

# Element symbol -> accepted English name(s), for "Symbol_Fullname" style
# fields (Na_Sodium, Y_Yttrium). Only a real element name counts, so fields
# like Y_UTM (a coordinate) or Sr_Anomaly are not mistaken for an element.
ELEMENT_NAMES = {
    'H': ('hydrogen',), 'Li': ('lithium',), 'Be': ('beryllium',), 'B': ('boron',),
    'C': ('carbon',), 'N': ('nitrogen',), 'O': ('oxygen',), 'F': ('fluorine',),
    'Na': ('sodium',), 'Mg': ('magnesium',), 'Al': ('aluminium', 'aluminum'),
    'Si': ('silicon',), 'P': ('phosphorus', 'phosphorous'), 'S': ('sulfur', 'sulphur'),
    'Cl': ('chlorine',), 'K': ('potassium',), 'Ca': ('calcium',), 'Sc': ('scandium',),
    'Ti': ('titanium',), 'V': ('vanadium',), 'Cr': ('chromium',), 'Mn': ('manganese',),
    'Fe': ('iron',), 'Co': ('cobalt',), 'Ni': ('nickel',), 'Cu': ('copper',),
    'Zn': ('zinc',), 'Ga': ('gallium',), 'Ge': ('germanium',), 'As': ('arsenic',),
    'Se': ('selenium',), 'Br': ('bromine',), 'Rb': ('rubidium',), 'Sr': ('strontium',),
    'Y': ('yttrium',), 'Zr': ('zirconium',), 'Nb': ('niobium',), 'Mo': ('molybdenum',),
    'Ru': ('ruthenium',), 'Rh': ('rhodium',), 'Pd': ('palladium',), 'Ag': ('silver',),
    'Cd': ('cadmium',), 'In': ('indium',), 'Sn': ('tin',), 'Sb': ('antimony',),
    'Te': ('tellurium',), 'I': ('iodine',), 'Cs': ('caesium', 'cesium'), 'Ba': ('barium',),
    'La': ('lanthanum',), 'Ce': ('cerium',), 'Pr': ('praseodymium',), 'Nd': ('neodymium',),
    'Sm': ('samarium',), 'Eu': ('europium',), 'Gd': ('gadolinium',), 'Tb': ('terbium',),
    'Dy': ('dysprosium',), 'Ho': ('holmium',), 'Er': ('erbium',), 'Tm': ('thulium',),
    'Yb': ('ytterbium',), 'Lu': ('lutetium',), 'Hf': ('hafnium',), 'Ta': ('tantalum',),
    'W': ('tungsten', 'wolfram'), 'Re': ('rhenium',), 'Os': ('osmium',), 'Ir': ('iridium',),
    'Pt': ('platinum',), 'Au': ('gold',), 'Hg': ('mercury',), 'Tl': ('thallium',),
    'Pb': ('lead',), 'Bi': ('bismuth',), 'Th': ('thorium',), 'U': ('uranium',),
}

# Optional unit suffix on an isotope-labelled field, e.g. Sr88_ppm, Y89 (ppm).
_ISOTOPE_UNIT_SUFFIX = r"(?:[_\s]?[(\[]?(?:wt_pct|wtpct|wt%|wt|ppm|ppb|pct|%)[)\]]?)?"

# Substrings / tokens marking a field that is *derived from* an element rather
# than being its raw concentration (chondrite-/mantle-normalised values,
# ratios, analytical errors, detection limits...). Such fields share the
# element's name prefix (Sr_ChondriteNorm, La_N, Y_2SE...), so without this
# they'd be picked up in place of the real concentration field.
_DERIVED_FIELD_SUBSTRINGS = ('norm', 'chond', 'primitive', 'mantle', 'ratio', 'detect')
_DERIVED_FIELD_TOKENS = frozenset({
    'n', 'cn', 'pm', 'ch', 'c1', 'dmm', 'pum', 'morb', 'nmorb', 'emorb', 'oib',
    'err', 'error', 'errors', 'sd', 'std', 'stdev', 'se', 'sem', 'rsd', 'unc',
    'uncertainty', '1s', '2s', '1sd', '2sd', '1se', '2se', 'lod', 'loq', 'dl',
    'mdl', 'bdl', 'flag', 'qual',
})


@lru_cache(maxsize=4096)
def _is_derived_field_name(field_name):
    """True if `field_name` looks like a normalised/ratio/error/detection-limit
    field derived from an element rather than its raw concentration."""
    lowered = field_name.lower()
    if any(sub in lowered for sub in _DERIVED_FIELD_SUBSTRINGS):
        return True
    tokens = [t for t in re.split(r'[^a-z0-9]+', lowered) if t]
    # The first token is the element/oxide itself (so a bare "N" or "Se" is
    # never mistaken for a qualifier); only later tokens can mark a field derived.
    if any(t in _DERIVED_FIELD_TOKENS for t in tokens[1:]):
        return True
    # A later token that is itself an element symbol (isotope mass numbers
    # ignored) marks a ratio or anomaly: Sr_Y, Sr/Y, Sm_Nd, Eu_Eu*,
    # Pb206_Pb204... Symbols are matched in their own case (or as a single
    # capital letter, e.g. SR_Y), so words such as "in"/"as" or method codes
    # like "LA" don't count.
    raw_tokens = [t for t in re.split(r'[^A-Za-z0-9]+', field_name) if t]
    for token in raw_tokens[1:]:
        symbol = re.sub(r'\d+', '', token)
        if symbol and symbol in ELEMENT_NAMES and symbol != 'O':
            return True
    return False


def _find_isotope_field(field_names, element):
    """Find a field reporting `element` by isotope mass number, e.g. Sr88,
    Y89, La139, 88Sr, Sr_88 or Sr88_ppm (mass number before or after the
    symbol, optionally followed by a unit). Returns the field for the most
    abundant isotope present, or None."""
    masses = ELEMENT_ISOTOPE_MASSES.get(element)
    if not masses:
        return None
    mass_alt = '|'.join(str(m) for m in masses)
    regex = re.compile(
        rf"(?:(?P<pre>{mass_alt})[_\-\s]?)?{re.escape(element)}"
        rf"(?:[_\-\s]?(?P<post>{mass_alt}))?{_ISOTOPE_UNIT_SUFFIX}",
        re.IGNORECASE)
    best_field, best_rank = None, len(masses)
    for field_name in field_names:
        match = regex.fullmatch(field_name)
        if not match:
            continue
        pre, post = match.group('pre'), match.group('post')
        if (pre is None) == (post is None):
            # Exactly one mass number is required - a bare symbol is handled
            # by the ordinary patterns, and two numbers is not an isotope label.
            continue
        rank = masses.index(int(pre or post))
        if rank < best_rank:
            best_field, best_rank = field_name, rank
    return best_field


def find_element_field(layer, element, allow_oxide_forms=True):
    """Find the field name in a layer that corresponds to a given element.

    `allow_oxide_forms=False` restricts the search to fields that plausibly
    report `element` itself (elemental if `element` is a plain symbol, or
    the given oxide if `element` is an oxide formula), without falling back
    to chemically-related alternate forms. This is used by the unit-aware
    value getters below, which perform their own explicit elemental<->oxide
    conversion instead of silently substituting one for the other.

    Fields named after an isotope (Sr88, Y89, 139La...) are recognised as the
    element, while normalised/ratio/error fields (Sr_ChondriteNorm, La_N,
    Y_2SE...) are never considered a raw concentration.
    """
    return _find_element_field_in_names(
        tuple(f.name() for f in layer.fields()), element, allow_oxide_forms)


@lru_cache(maxsize=4096)
def _find_element_field_in_names(all_field_names, element, allow_oxide_forms):
    """Cached worker for find_element_field(), keyed on the layer's field
    names so it isn't re-run (regexes and all) for every feature plotted."""
    field_names = [n for n in all_field_names if not _is_derived_field_name(n)]
    element_upper = element.upper()

    patterns = [
        element, element.upper(), element.lower(), element.capitalize(),
        f"{element}_ppm", f"{element.upper()}_ppm", f"{element.lower()}_ppm",
        f"{element}_PPM", f"{element.upper()}_PPM", f"{element.lower()}_PPM",
        f"{element}_ppb", f"{element.upper()}_ppb", f"{element}_PPB",
        f"{element}_pct", f"{element.upper()}_pct", f"{element}_PCT",
        f"{element}_wt", f"{element}_WT", f"{element}_wtpct", f"{element}_wt_pct",
        f"{element}(ppm)", f"{element} (ppm)", f"{element}(PPM)", f"{element}_[ppm]",
    ]

    # FeO/Fe2O3 reported as total iron (FeOT, FeOt, FeO*, FeOtot, FeO-tot,
    # FeO(T)...) name the same oxide, not a different species to convert
    # from/to, so these are recognised unconditionally - but appended after
    # the exact-name patterns above, so a genuine 'FeO'/'Fe2O3' field (see
    # the "exact pattern match" step below) always wins when both exist.
    if element in TOTAL_IRON_OXIDES:
        patterns.extend(_total_iron_field_variants(element))

    oxide_forms = {
        'Ti': ['TiO2_pct', 'TiO2_PCT', 'TiO2_wt', 'TiO2', 'tio2_pct', 'TIO2_PCT'],
        'Fe': ['Fe2O3_pct', 'FeO_pct', 'Fe2O3_PCT', 'FeO_PCT',
               *_total_iron_field_variants('FeO'), *_total_iron_field_variants('Fe2O3')],
        'Mn': ['MnO_pct', 'MnO_PCT', 'MnO_wt', 'MnO'],
        'Mg': ['MgO_pct', 'MgO_PCT', 'MgO_wt', 'MgO'],
        'Ca': ['CaO_pct', 'CaO_PCT', 'CaO_wt', 'CaO'],
        'Na': ['Na2O_pct', 'Na2O_PCT', 'Na2O_wt', 'Na2O'],
        'K': ['K2O_pct', 'K2O_PCT', 'K2O_wt', 'K2O'],
        'P': ['P2O5_pct', 'P2O5_PCT', 'P2O5_wt', 'P2O5'],
        'Si': ['SiO2_pct', 'SiO2_PCT', 'SiO2_wt', 'SiO2'],
        'Al': ['Al2O3_pct', 'Al2O3_PCT', 'Al2O3_wt', 'Al2O3'],
    }

    if allow_oxide_forms and element in oxide_forms:
        patterns.extend(oxide_forms[element])

    # Symbol_Fullname style (Na_Sodium, Y_Yttrium, CA_Calcium): the suffix
    # must be the element's actual name, so ratio/coordinate/qualifier
    # fields sharing the symbol prefix (Sr_Y, Y_UTM, Sr_Anomaly) don't match.
    element_names = ELEMENT_NAMES.get(element, ())
    fullname_regex = re.compile(rf"^{re.escape(element)}_([A-Za-z]+)$", re.IGNORECASE)

    def _fullname_field():
        for field_name in field_names:
            match = fullname_regex.match(field_name)
            if match and match.group(1).lower() in element_names:
                return field_name
        return None

    # 0. For single-character elements (Y, V, U, B, etc.), prefer Symbol_Fullname
    #    style FIRST to avoid matching bare coordinate/metadata fields like 'y' or 'v'.
    if len(element) == 1:
        fullname_field = _fullname_field()
        if fullname_field is not None:
            return fullname_field
        # Isotope-labelled (Y89, 89Y...) also beats the bare-symbol patterns
        # below, which would otherwise match e.g. a lowercase 'y' coordinate.
        isotope_field = _find_isotope_field(field_names, element)
        if isotope_field is not None:
            return isotope_field

    # 1. Exact pattern match
    for pattern in patterns:
        if pattern in field_names:
            return pattern

    # 2. Symbol_Fullname style match (e.g. Cl_Chlorine, K_Potassium, CA_Calcium)
    fullname_field = _fullname_field()
    if fullname_field is not None:
        return fullname_field

    # 2b. Isotope-labelled style match (e.g. Sr88, La139, 88Sr, Ce140_ppm)
    isotope_field = _find_isotope_field(field_names, element)
    if isotope_field is not None:
        return isotope_field

    # 3. Fallback: uppercase prefix match with known unit suffixes. The
    # oxide-composition suffixes (e.g. element='Ti' matching 'TiO2_PCT')
    # are cross-form matches, so they're gated the same as oxide_forms/
    # oxide_to_base below.
    plain_suffixes = ['', '_PPM', '_PPB', '_PCT', '_WT', '_WTPCT',
                      '_WT_PCT', '(PPM)', ' (PPM)', '_[PPM]', '_WT%', 'PPM', 'PPB']
    oxide_suffixes = ['O2_PCT', 'O_PCT', '2O3_PCT', '2O_PCT', '2O5_PCT']
    allowed_remainders = plain_suffixes + (oxide_suffixes if allow_oxide_forms else [])
    for field_name in field_names:
        field_upper = field_name.upper()
        if field_upper.startswith(element_upper):
            remainder = field_upper[len(element_upper):]
            if remainder in allowed_remainders:
                return field_name

    # 3b. Last resort for multi-letter symbols: "Symbol_word" with any word
    # (e.g. Sr_ICPMS), as accepted before element names were checked. Ratio
    # fields are already filtered out above; single-letter symbols are
    # excluded since Y_UTM, V_Coord... are far more likely to be metadata.
    if len(element) > 1:
        loose_regex = re.compile(rf"^{re.escape(element)}_[A-Za-z]+$", re.IGNORECASE)
        for field_name in field_names:
            if loose_regex.match(field_name):
                return field_name

    if not allow_oxide_forms:
        return None

    # 4. For oxide lookups, fall back to the base element ppm field.
    # e.g. looking for 'TiO2' but only 'Ti_Titanium' (ppm) exists.
    # The caller (get_element_value) skips unit conversion when the returned
    # field name doesn't contain 'TIO2'/'MNO'/'P2O5', so ppm values are used as-is.
    oxide_to_base = {
        'TiO2': 'Ti', 'FeO': 'Fe', 'Fe2O3': 'Fe', 'MnO': 'Mn',
        'MgO': 'Mg', 'CaO': 'Ca', 'Na2O': 'Na', 'K2O': 'K',
        'P2O5': 'P', 'SiO2': 'Si', 'Al2O3': 'Al',
    }
    if element in oxide_to_base:
        base = oxide_to_base[element]
        base_upper = base.upper()
        # Symbol_Fullname style (e.g. Ti_Titanium)
        base_fn_re = re.compile(rf"^{re.escape(base)}_[A-Za-z]+$", re.IGNORECASE)
        for fn in field_names:
            if base_fn_re.match(fn):
                return fn
        # Plain element name or _ppm suffix
        for fn in field_names:
            fn_upper = fn.upper()
            if fn_upper in (base_upper, f"{base_upper}_PPM", f"{base_upper}_PPB"):
                return fn

    return None

def find_element_field_old(layer, element):
    """Find the field name in a layer that corresponds to a given element."""
    field_names = [f.name() for f in layer.fields()]
    element_upper = element.upper()
    
    patterns = [
        element, element.upper(), element.lower(), element.capitalize(),
        f"{element}_ppm", f"{element.upper()}_ppm", f"{element.lower()}_ppm",
        f"{element}_PPM", f"{element.upper()}_PPM", f"{element.lower()}_PPM",
        f"{element}_ppb", f"{element.upper()}_ppb", f"{element}_PPB",
        f"{element}_pct", f"{element.upper()}_pct", f"{element}_PCT",
        f"{element}_wt", f"{element}_WT", f"{element}_wtpct", f"{element}_wt_pct",
        f"{element}(ppm)", f"{element} (ppm)", f"{element}(PPM)", f"{element}_[ppm]",
    ]
    
    oxide_forms = {
        'Ti': ['TiO2_pct', 'TiO2_PCT', 'TiO2_wt', 'TiO2', 'tio2_pct', 'TIO2_PCT'],
        'Fe': ['Fe2O3_pct', 'Fe2O3T_pct', 'FeO_pct', 'Fe2O3_PCT', 'FeOT_pct', 'FeO_PCT'],
        'Mn': ['MnO_pct', 'MnO_PCT', 'MnO_wt', 'MnO'],
        'Mg': ['MgO_pct', 'MgO_PCT', 'MgO_wt', 'MgO'],
        'Ca': ['CaO_pct', 'CaO_PCT', 'CaO_wt', 'CaO'],
        'Na': ['Na2O_pct', 'Na2O_PCT', 'Na2O_wt', 'Na2O'],
        'K': ['K2O_pct', 'K2O_PCT', 'K2O_wt', 'K2O'],
        'P': ['P2O5_pct', 'P2O5_PCT', 'P2O5_wt', 'P2O5'],
        'Si': ['SiO2_pct', 'SiO2_PCT', 'SiO2_wt', 'SiO2'],
        'Al': ['Al2O3_pct', 'Al2O3_PCT', 'Al2O3_wt', 'Al2O3'],
    }
    
    if element in oxide_forms:
        patterns.extend(oxide_forms[element])

    for pattern in patterns:
        if pattern in field_names:
            return pattern

    for field_name in field_names:
        field_upper = field_name.upper()
        if field_upper.startswith(element_upper):
            remainder = field_upper[len(element_upper):]
            if remainder in ['', '_PPM', '_PPB', '_PCT', '_WT', '_WTPCT',
                           '_WT_PCT', '(PPM)', ' (PPM)', '_[PPM]', '_WT%', 'PPM', 'PPB',
                           'O2_PCT', 'O_PCT', '2O3_PCT', '2O_PCT', '2O5_PCT']:
                return field_name
    return None


def _read_numeric_field(feature, field_name):
    """Read a field's value as a float, or None if missing/non-numeric."""
    try:
        value = feature[field_name]
        if value is None or value == NULL:
            return None
        return float(value)
    except (ValueError, TypeError):
        return None


# While a plot is being built, {element/oxide: {layer field, ...}} of the
# fields its values were actually read from, reported in the QGIS log so the
# field recognition can be checked (None when not recording).
_FIELD_USAGE = None


def _record_field_use(element, field_name):
    if _FIELD_USAGE is not None and field_name:
        _FIELD_USAGE.setdefault(element, set()).add(field_name)


def get_element_ppm(feature, layer, element):
    """Return `element`'s concentration in ppm (trace-element basis).

    Tries a field for the plain elemental symbol first (any unit - ppm,
    ppb or pct - auto-converted to ppm). If it is missing, empty or holds a
    negative code (below detection, or not analysed such as -9999) and the
    element has a common oxide form (e.g. Ti -> TiO2) with a measured value,
    that oxide is converted from wt% to elemental ppm via its molar mass.
    """
    oxide = ELEMENT_TO_OXIDE.get(element)
    field, raw, used_alternate = _read_measured_value(feature, layer, element, oxide)
    if field is None:
        return None
    if not used_alternate:
        _record_field_use(element, field)
        return _value_to_ppm(raw, field, default_unit='ppm')
    _record_field_use(element, f'{field} (as {oxide})')
    return oxide_pct_to_element_ppm(oxide, _value_to_pct(raw, field, default_unit='pct'))


def _read_measured_value(feature, layer, name, alternate):
    """(field, raw value, read from `alternate`) for `name`, falling back to
    the `alternate` form (oxide <-> element) when `name`'s field is missing,
    empty or negative-coded and the alternate holds a value - a measured
    one, or any one when `name` has none. (None, None, False) if neither."""
    field = find_element_field(layer, name, allow_oxide_forms=False)
    raw = _read_numeric_field(feature, field) if field is not None else None
    if raw is not None and raw >= 0 or alternate is None:
        return (field, raw, False) if raw is not None else (None, None, False)
    alt_field = find_element_field(layer, alternate, allow_oxide_forms=False)
    alt_raw = _read_numeric_field(feature, alt_field) if alt_field is not None else None
    if alt_raw is not None and (raw is None or alt_raw >= 0):
        return alt_field, alt_raw, True
    return (field, raw, False) if raw is not None else (None, None, False)


def get_oxide_pct(feature, layer, oxide):
    """Return `oxide`'s concentration in wt%.

    Tries a field for the oxide formula first (any unit - ppm, ppb or pct
    - auto-converted to wt%). If it is missing, empty or negative-coded,
    falls back to a measured value of the corresponding elemental field and
    converts elemental ppm/pct to oxide wt% via its molar mass.
    """
    composition = OXIDE_COMPOSITION.get(oxide)
    element = composition[0] if composition is not None else None
    field, raw, used_alternate = _read_measured_value(feature, layer, oxide, element)
    if field is None:
        return None
    if not used_alternate:
        _record_field_use(oxide, field)
        return _value_to_pct(raw, field, default_unit='pct')
    _record_field_use(oxide, f'{field} (as {element})')
    return element_ppm_to_oxide_pct(oxide, _value_to_ppm(raw, field, default_unit='ppm'))


def get_oxide_ppm(feature, layer, oxide):
    """Return `oxide`'s concentration in ppm (i.e. wt% x 10000), for ratios
    that are defined on oxide ppm such as Zr/TiO2 (Winchester & Floyd 1977).

    A measured oxide field is used when present; otherwise it is calculated
    from the elemental field (e.g. TiO2 ppm = Ti ppm x 1.6685).
    """
    pct = get_oxide_pct(feature, layer, oxide)
    return None if pct is None else pct * 10000.0


def get_element_value(feature, layer, element, convert_to_ppm=True):
    """Get the value of an element (in ppm) or a recognised oxide formula
    (in wt%) from a feature, auto-converting between ppm/ppb/pct and
    elemental/oxide forms depending on what is actually stored in the layer.

    `convert_to_ppm=False` returns the field's raw stored value unconverted.
    """
    if not convert_to_ppm:
        field_name = find_element_field(layer, element)
        if field_name is None:
            return None
        _record_field_use(element, field_name)
        return _read_numeric_field(feature, field_name)
    if element in OXIDE_COMPOSITION:
        return get_oxide_pct(feature, layer, element)
    return get_element_ppm(feature, layer, element)


def get_available_elements(layer, element_list):
    """Check which elements from a list are available in the layer."""
    found = {}
    not_found = []
    for element in element_list:
        field_name = find_element_field(layer, element)
        if field_name:
            found[element] = field_name
        else:
            not_found.append(element)
    return found, not_found


# -----------------------------------------------------------------------------
# Summed terms (custom plots: several ticked numerator/denominator entries)
# -----------------------------------------------------------------------------

# Multipliers bringing each kind of value to ppm, for sums mixing units.
_UNIT_TO_PPM = {'ppm': 1.0, 'wt%': 1e4, 'field:ppm': 1.0, 'field:ppb': 1e-3, 'field:pct': 1e4}
_UNIT_DESCRIPTIONS = {
    'ppm': 'ppm', 'wt%': 'wt%', 'normalised': 'normalised', 'Mg#': 'Mg#',
    'field:ppm': 'ppm', 'field:ppb': 'ppb', 'field:pct': 'wt%', 'field:unknown': 'unit unknown',
}


def custom_term_unit(layer, term, norm_values=None):
    """Unit of the value get_custom_element_value() returns for `term`:
    'wt%' (oxide), 'ppm' (element), 'normalised' (REE with normalisation
    on), 'Mg#', or 'field:<ppm|ppb|pct|unknown>' for a plain layer field,
    whose unit can only be guessed from a suffix in its name."""
    if term == 'Mg#':
        return 'Mg#'
    if norm_values and term in REE_ELEMENTS and norm_values.get(term):
        return 'normalised'
    if term in OXIDE_COMPOSITION or term in TOTAL_IRON_TERM_OXIDE:
        return 'wt%'
    if term in CUSTOM_XY_ELEMENTS:
        return 'ppm'
    field = find_element_field(layer, term)
    hint = _field_unit_hint(field) if field else None
    return f'field:{hint}' if hint else 'field:unknown'


def custom_sum_plan(layer, terms, norm_values=None):
    """Work out how to add `terms` together.

    Returns (factors, unit_label, problem):
      factors    {term: multiplier} bringing every term to a common unit,
      unit_label ' (wt%)' / ' (ppm)' / '' for the axis label of a sum,
      problem    None, or why the terms' units can't be reconciled (they are
                 then added as stored).
    Built-in oxides (wt%) and elements (ppm), and layer fields whose names
    carry a ppm/ppb/wt% suffix, are converted to ppm when they differ; all
    oxides stay in wt%.
    """
    units = {term: custom_term_unit(layer, term, norm_values) for term in terms}
    kinds = set(units.values())
    as_stored = {term: 1.0 for term in terms}
    if len(terms) <= 1:
        return as_stored, '', None
    if len(kinds) == 1:
        kind = next(iter(kinds))
        problem = None
        if kind == 'field:unknown':
            problem = (f"the unit of {', '.join(terms)} cannot be read from the field names, "
                       "so they are added as stored")
        return as_stored, {'wt%': ' (wt%)', 'ppm': ' (ppm)'}.get(kind, ''), problem
    if all(kind in _UNIT_TO_PPM for kind in kinds):
        return {term: _UNIT_TO_PPM[units[term]] for term in terms}, ' (ppm)', None
    return as_stored, '', 'different units that cannot be converted: ' + ', '.join(
        f'{term} ({_UNIT_DESCRIPTIONS[units[term]]})' for term in terms)


def custom_sum_value(feature, layer, terms, factors=None, norm_values=None, transform=None):
    """Sum of the (unit-converted) values of `terms` for a feature, or None
    if any term has no value. REE terms are normalised when `norm_values`
    is given; `transform` (e.g. below-detection-limit substitution) is
    applied to each raw term value first."""
    total = 0.0
    for term in terms:
        value = get_custom_element_value(
            feature, layer, term,
            normalize=(norm_values is not None and term in REE_ELEMENTS), norm_values=norm_values)
        if transform is not None:
            value = transform(value)
        if value is None:
            return None
        total += value * (factors or {}).get(term, 1.0)
    return total


def get_custom_element_value(feature, layer, element_name, normalize=False, norm_values=None):
    """Get element/oxide value for custom XY plots."""
    if element_name == '1 (none)':
        return 1.0
    
    if element_name == 'Mg#':
        mgo_field = find_element_field(layer, 'MgO')
        feo_field = find_element_field(layer, 'FeO')

        if feo_field is None:
            fe2o3_field = find_element_field(layer, 'Fe2O3')
            if fe2o3_field:
                try:
                    fe2o3_val = float(feature[fe2o3_field])
                    if fe2o3_val is None or fe2o3_val == NULL:
                        return None
                    feo_val = fe2o3_val * 0.8998
                except (ValueError, TypeError):
                    return None
            else:
                return None
        else:
            try:
                feo_val = float(feature[feo_field])
                if feo_val is None or feo_val == NULL:
                    return None
            except (ValueError, TypeError):
                return None
        
        if mgo_field is None:
            return None
            
        try:
            mgo_val = float(feature[mgo_field])
            if mgo_val is None or mgo_val == NULL:
                return None
            
            mg_molar = mgo_val / MW_MGO
            fe_molar = 0.9 * feo_val / MW_FEO
            
            if (mg_molar + fe_molar) <= 0:
                return None
            
            mg_number = 100 * mg_molar / (mg_molar + fe_molar)
            return mg_number
        except (ValueError, TypeError, ZeroDivisionError):
            return None
    
    if element_name in TOTAL_IRON_TERM_OXIDE:
        oxide = TOTAL_IRON_TERM_OXIDE[element_name]
        field_name = find_total_iron_field(layer, oxide)
        if field_name is None:
            return None
        raw = _read_numeric_field(feature, field_name)
        if raw is None:
            return None
        _record_field_use(element_name, field_name)
        value = _value_to_pct(raw, field_name, default_unit='pct')

    # Recognised element symbols are returned in ppm and recognised oxide
    # formulas in wt%, auto-converting from whichever unit/form (ppm, ppb,
    # pct, elemental or oxide) the layer actually stores. A field picked
    # directly via "show all numeric fields" isn't a known species, so it's
    # returned as stored, with no conversion.
    elif element_name in OXIDE_COMPOSITION:
        value = get_oxide_pct(feature, layer, element_name)
    elif element_name in CUSTOM_XY_ELEMENTS:
        value = get_element_ppm(feature, layer, element_name)
    else:
        field_name = find_element_field(layer, element_name)
        if field_name is None:
            return None
        _record_field_use(element_name, field_name)
        value = _read_numeric_field(feature, field_name)

    if value is None:
        return None

    if normalize and norm_values and element_name in norm_values:
        norm_val = norm_values.get(element_name)
        if norm_val and norm_val > 0:
            value = value / norm_val

    return value


# =============================================================================
# BUBBLE SIZE SCALING UTILITIES
# =============================================================================
import math

BUBBLE_SCALE_METHODS = {'Linear': 'linear', 'Log10': 'log10', 'Exponential': 'exponential'}


def bubble_size_fraction(value, vmin, vmax, method='linear'):
    """Return `value`'s position in [0, 1] between vmin and vmax, using the
    chosen scaling curve.

    'linear' interpolates in value-space; 'log10' interpolates in log-space
    (equal ratios map to equal steps, suited to data spanning orders of
    magnitude) and requires positive values; 'exponential' grows size
    increasingly fast as value approaches vmax, emphasising the largest
    values.
    """
    if vmax <= vmin:
        return 1.0
    if method == 'log10':
        if value is None or value <= 0 or vmin <= 0 or vmax <= 0:
            return 0.0
        lo, hi, v = math.log10(vmin), math.log10(vmax), math.log10(value)
        if hi <= lo:
            return 1.0
        t = (v - lo) / (hi - lo)
    elif method == 'exponential':
        linear_t = (value - vmin) / (vmax - vmin)
        k = 3.0
        t = (math.exp(k * linear_t) - 1.0) / (math.exp(k) - 1.0)
    else:
        t = (value - vmin) / (vmax - vmin)
    return max(0.0, min(1.0, t))


def bubble_symbol_size(value, vmin, vmax, min_size, max_size, method='linear'):
    """Map `value` to a marker size (matplotlib scatter `s`, in points²)
    between min_size and max_size, using the chosen scaling curve."""
    t = bubble_size_fraction(value, vmin, vmax, method)
    return min_size + t * (max_size - min_size)


# =============================================================================
# TERNARY PLOT UTILITIES
# =============================================================================

def ternary_to_cartesian(a, b, c):
    """Convert ternary coordinates (a, b, c) to Cartesian (x, y)."""
    total = a + b + c
    if total == 0:
        return np.nan, np.nan
    a, b, c = a/total, b/total, c/total
    x = 0.5 * (2 * b + c)
    y = (np.sqrt(3) / 2) * c
    return x, y


def subscript_formula(text, bold=False):
    """Return text with chemical formula digits (e.g. the 2 in TiO2) written as
    matplotlib mathtext subscripts. Only digits directly following a letter or
    ')' are converted, so 'Zr/4', 'Nb×2' and '(n=12)' are left untouched.
    Unicode subscript characters (₂) are avoided because the default plot font
    has no glyph for them and renders a square instead."""
    fmt = r'$_{\mathbf{%s}}$' if bold else r'$_{%s}$'
    return re.sub(r'(?<=[A-Za-z)])(\d+)', lambda m: fmt % m.group(1), text)


def plot_ternary_axes(ax, labels):
    """Draw ternary diagram axes with labels at apexes."""
    vertices = np.array([[0, 0], [1, 0], [0.5, np.sqrt(3)/2], [0, 0]])
    ax.plot(vertices[:, 0], vertices[:, 1], 'k-', linewidth=1.5)
    labels = [subscript_formula(label, bold=True) for label in labels]
    ax.text(0, -0.05, labels[0], ha='center', va='top', fontsize=11, fontweight='bold')
    ax.text(1, -0.05, labels[1], ha='center', va='top', fontsize=11, fontweight='bold')
    ax.text(0.5, np.sqrt(3)/2 + 0.05, labels[2], ha='center', va='bottom', fontsize=11, fontweight='bold')
    
    for i in [20, 40, 60, 80]:
        t = i / 100
        x1, y1 = ternary_to_cartesian(100-i, 0, i)
        x2, y2 = ternary_to_cartesian(0, 100-i, i)
        ax.plot([x1, x2], [y1, y2], 'gray', linewidth=0.5, alpha=0.3)
        x1, y1 = ternary_to_cartesian(100-i, i, 0)
        x2, y2 = ternary_to_cartesian(0, i, 100-i)
        ax.plot([x1, x2], [y1, y2], 'gray', linewidth=0.5, alpha=0.3)
        x1, y1 = ternary_to_cartesian(i, 100-i, 0)
        x2, y2 = ternary_to_cartesian(i, 0, 100-i)
        ax.plot([x1, x2], [y1, y2], 'gray', linewidth=0.5, alpha=0.3)

    ax.set_xlim(-0.1, 1.1)
    ax.set_ylim(-0.15, np.sqrt(3)/2 + 0.1)
    ax.set_aspect('equal')
    ax.axis('off')


def draw_ternary_line(ax, point1, point2, **kwargs):
    """Draw a line between two ternary coordinates."""
    x1, y1 = ternary_to_cartesian(*point1)
    x2, y2 = ternary_to_cartesian(*point2)
    ax.plot([x1, x2], [y1, y2], **kwargs)


def ternary_text(ax, a, b, c, text, **kwargs):
    """Place text at a ternary coordinate."""
    x, y = ternary_to_cartesian(a, b, c)
    ax.text(x, y, text, **kwargs)


# =============================================================================
# DISCRIMINATION DIAGRAMS
# =============================================================================

def _scatter_grouped(ax, data, fids, sample_names, sample_colors, sample_markers,
                     show_category_legend, category_colors, sample_sizes=None):
    """One ax.scatter() call per category group instead of one per point.

    Handles both binary (x, y) and ternary (a, b, c) coordinate tuples.
    `sample_sizes`, if given, is a per-sample list of marker areas (points^2,
    matplotlib scatter `s` units) aligned with `sample_names`/`data`, used
    for bubble-size plots; otherwise every point uses a fixed default size.
    Returns ({fid: (PathCollection, local_index)}, {category: [PathCollection, ...]})
    for use by apply_selection() and the interactive category styling panel.
    """
    default_markers = ['o', 's', '^', 'D', 'v', '<', '>', 'p', 'h', '*']
    fid_iter = iter(fids)
    cat_groups = {}

    for i, (coords, name) in enumerate(zip(data, sample_names)):
        if len(coords) == 3:
            if any(v is None for v in coords):
                continue
            x, y = ternary_to_cartesian(*coords)
        else:
            x, y = coords[0], coords[1]
            if x is None or y is None:
                continue
        fid = next(fid_iter)
        color  = sample_colors[i]  if i < len(sample_colors)  else sample_colors[i  % len(sample_colors)]
        marker = sample_markers[i] if sample_markers           else default_markers[i % len(default_markers)]
        size = sample_sizes[i] if sample_sizes and i < len(sample_sizes) else 80
        cat_key = (name, marker) if sample_markers else name
        if cat_key not in cat_groups:
            cat_groups[cat_key] = {'xs': [], 'ys': [], 'fids': [], 'colors': [], 'sizes': [],
                                   'marker': marker, 'name': name}
        g = cat_groups[cat_key]
        g['xs'].append(x);  g['ys'].append(y)
        g['fids'].append(fid);  g['colors'].append(color); g['sizes'].append(size)

    plotted_names = set()
    fid_to_scatter = {}
    category_artists = {}
    for g in cat_groups.values():
        label = None
        if show_category_legend and category_colors and g['name'] not in plotted_names:
            label = g['name']
            plotted_names.add(g['name'])
        sc = ax.scatter(g['xs'], g['ys'], marker=g['marker'], s=g['sizes'], c=g['colors'],
                        edgecolors='black', linewidths=0.5, zorder=10, label=label)
        category_artists.setdefault(g['name'], []).append(sc)
        for local_idx, fid in enumerate(g['fids']):
            fid_to_scatter[fid] = (sc, local_idx)
    return fid_to_scatter, category_artists


# =============================================================================
# CATEGORY STATISTICS OVERLAYS (MEAN +/- 2 SIGMA, MEDIAN, IQR)
# =============================================================================
# Every generate_*_plot() method draws its normal per-sample points/lines as
# before, then additionally builds one of these overlay artist sets per
# category - a mean +/- 2 sigma marker/error-bar, a median marker/line, an
# interquartile range box/band and a convex-hull/min-max envelope - all
# created hidden (visible=False). The interactive category panel
# (_open_category_panel) then reveals them and fades the raw points on its
# Statistics checkboxes, so switching modes is instant (no re-plotting) and
# still leaves the underlying points clickable for QGIS feature selection.
# stats_registry entries are {'artist': ..., 'kind': 'mean'|'median'|'iqr'}.

# The median marker is drawn this much larger than the mean marker, so its
# open ring stays visible around the mean when the two coincide.
MEDIAN_MARKER_SCALE = 1.4


def _convex_hull(points):
    """Andrew's monotone-chain convex hull, in counter-clockwise order.

    No scipy dependency (not guaranteed present alongside QGIS's Python).
    Inputs with fewer than 3 distinct points are returned as-is.
    """
    pts = sorted(set(points))
    if len(pts) < 3:
        return pts

    def cross(o, a, b):
        return (a[0] - o[0]) * (b[1] - o[1]) - (a[1] - o[1]) * (b[0] - o[0])

    lower = []
    for p in pts:
        while len(lower) >= 2 and cross(lower[-2], lower[-1], p) <= 0:
            lower.pop()
        lower.append(p)
    upper = []
    for p in reversed(pts):
        while len(upper) >= 2 and cross(upper[-2], upper[-1], p) <= 0:
            upper.pop()
        upper.append(p)
    return lower[:-1] + upper[:-1]


def _group_mean_2sigma(xs, ys):
    """Return (mean_x, mean_y, err_x, err_y), err_* being 2 standard
    deviations (0 when fewer than 2 points)."""
    xs = np.asarray(xs, dtype=float)
    ys = np.asarray(ys, dtype=float)
    mean_x, mean_y = float(np.nanmean(xs)), float(np.nanmean(ys))
    err_x = float(2 * np.nanstd(xs)) if len(xs) > 1 else 0.0
    err_y = float(2 * np.nanstd(ys)) if len(ys) > 1 else 0.0
    return mean_x, mean_y, err_x, err_y


def _group_median_iqr(xs, ys):
    """Return (median_x, median_y, q1_x, q3_x, q1_y, q3_y): the medians and
    25th/75th percentiles of a category's points."""
    q1_x, median_x, q3_x = np.nanpercentile(np.asarray(xs, dtype=float), [25, 50, 75])
    q1_y, median_y, q3_y = np.nanpercentile(np.asarray(ys, dtype=float), [25, 50, 75])
    return float(median_x), float(median_y), float(q1_x), float(q3_x), float(q1_y), float(q3_y)


def _build_cat_groups_from_points(pts_data, sample_names, category_colors, category_markers, sizes=None):
    """Group already-computed (x, y) points by category name.

    A lightweight alternative to _scatter_grouped()'s cat_groups, for plot
    types (discrimination/minerals/custom-ternary) that funnel through
    _scatter_grouped for the raw scatter and don't otherwise keep a
    per-category grouping around. Carries what _build_xy_stat_artists() needs:
    point coordinates, one representative colour/marker, and (when bubble
    sizing is active) each point's marker area, so the mean marker can be
    sized consistently with the bubble-size rule.

    `sizes`, if given, is a per-point list of marker areas (matplotlib
    scatter `s` units) aligned with `pts_data`/`sample_names`.
    """
    cat_groups = {}
    for i, ((x, y), name) in enumerate(zip(pts_data, sample_names)):
        g = cat_groups.setdefault(name, {
            'xs': [], 'ys': [], 'sizes': [],
            'color': category_colors.get(name, 'tab:blue') if category_colors else 'tab:blue',
            'marker': (category_markers.get(name, 'o') if category_markers else 'o'),
            'name': name,
        })
        g['xs'].append(x)
        g['ys'].append(y)
        g['sizes'].append(sizes[i] if sizes else 80)
    return cat_groups


def _group_color(g):
    colors = g.get('colors')
    if colors:
        return colors[0]
    return g.get('color', 'tab:blue')


def _build_xy_stat_artists(ax, cat_groups):
    """Build hidden mean +/- 2-sigma, median, IQR and convex-hull envelope
    overlays for XY-style scatter plots, one set per category.

    The median is an open ring marker, drawn slightly larger than the mean
    marker so both stay visible when they coincide; the IQR is an unfilled
    box from Q1 to Q3 on both axes, so it can't be confused with the mean's
    error-bar cross.

    `cat_groups`: {key: {'xs': [...], 'ys': [...], 'name': str, plus either
    'color'/'marker' (custom-ternary/discrimination/minerals) or
    'colors'/'marker' (custom XY/petrophysics's own cat_groups, list/scalar -
    either shape is accepted), plus optionally 'sizes': [...] (per-point
    marker areas - the mean marker is sized to their average, so it follows
    the plot's bubble-size rule when one is active)}}.
    Returns (stats_registry, envelope_registry): {category_name: [artist, ...]}.
    """
    stats_registry = {}
    envelope_registry = {}
    for g in cat_groups.values():
        xs, ys = g['xs'], g['ys']
        if not xs:
            continue
        name = g['name']
        color = _group_color(g)
        marker = g.get('marker') or 'o'
        sizes = g.get('sizes')
        mean_area = float(np.mean(sizes)) if sizes else 144.0
        ms = max(4.0, math.sqrt(mean_area))

        mean_x, mean_y, err_x, err_y = _group_mean_2sigma(xs, ys)
        err = ax.errorbar(
            mean_x, mean_y, xerr=err_x or None, yerr=err_y or None,
            fmt=marker, ms=ms, mfc=color, mec=color, mew=1.3,
            ecolor=color, elinewidth=1.8, capsize=6, capthick=1.8,
            zorder=16, visible=False)
        stats_registry.setdefault(name, []).append({'artist': err, 'kind': 'mean'})

        median_x, median_y, q1_x, q3_x, q1_y, q3_y = _group_median_iqr(xs, ys)
        median = ax.errorbar(
            median_x, median_y, fmt=marker, ms=ms * MEDIAN_MARKER_SCALE, mfc='none', mec=color,
            mew=1.8, zorder=17, visible=False)
        stats_registry[name].append({'artist': median, 'kind': 'median'})

        if q3_x > q1_x or q3_y > q1_y:
            box = Rectangle((q1_x, q1_y), q3_x - q1_x, q3_y - q1_y, fill=False, edgecolor=color,
                            linewidth=1.8, zorder=15, visible=False)
            ax.add_patch(box)
            stats_registry[name].append({'artist': box, 'kind': 'iqr'})

        if len(xs) >= 3:
            hull = _convex_hull(list(zip(xs, ys)))
            if len(hull) >= 3:
                poly = Polygon(hull, closed=True, facecolor=color, edgecolor='none',
                               linewidth=0, alpha=0.18, zorder=1, visible=False)
                ax.add_patch(poly)
                envelope_registry.setdefault(name, []).append(poly)
    return stats_registry, envelope_registry


def _restyle_stats_artist(artist, style, lock_size=False, kind='mean'):
    """Recolour/re-marker a statistics overlay (mean +/- 2-sigma or median
    errorbar, IQR box or band, or a dict/list of them) to match a category's
    current style, leaving its computed position/geometry untouched.

    `lock_size=True` (bubble sizing active) leaves the marker's size alone,
    matching how _apply_style_to_matplotlib_artist() locks raw-point sizes.
    The median keeps its open, slightly larger ring whatever the style's fill.
    """
    if artist is None:
        return
    if isinstance(artist, dict):
        return _restyle_stats_artist(artist.get('artist'), style, lock_size,
                                     artist.get('kind', kind))
    if isinstance(artist, ErrorbarContainer):
        colour = style.get('color', '#000000')
        if kind == 'median':
            face = 'none'
        else:
            face = 'white' if style.get('fill') == 'hollow' else colour
        size_scale = MEDIAN_MARKER_SCALE if kind == 'median' else 1.0
        data_line, caplines, barlinecols = artist.lines
        if data_line is not None:
            if hasattr(data_line, 'set_marker'):
                data_line.set_marker(style.get('marker', 'o'))
            if hasattr(data_line, 'set_markerfacecolor'):
                data_line.set_markerfacecolor(face)
            # Once a Line2D's markeredgecolor is explicitly set (as the mean
            # marker's is, at construction), set_color() alone no longer
            # touches it - it has to be restyled explicitly too, or the
            # marker's contour keeps whatever colour it was built with.
            if hasattr(data_line, 'set_markeredgecolor'):
                data_line.set_markeredgecolor(colour)
            if hasattr(data_line, 'set_color'):
                data_line.set_color(colour)
            if not lock_size and hasattr(data_line, 'set_markersize'):
                data_line.set_markersize(
                    max(6.0, float(style.get('markersize', 8)) * 1.5) * size_scale)
        for cap in caplines:
            cap.set_color(colour)
            # Cap "ticks" are themselves marker-based Line2D's, subject to
            # the same markeredgecolor quirk as the mean marker above.
            if hasattr(cap, 'set_markeredgecolor'):
                cap.set_markeredgecolor(colour)
        for barcol in barlinecols:
            barcol.set_color(colour)
        return
    if isinstance(artist, (list, tuple)):
        for item in artist:
            _restyle_stats_artist(item, style, lock_size, kind)
        return
    # IQR overlay: an unfilled box (Patch) or a shaded band (PolyCollection).
    colour = style.get('color', '#000000')
    if hasattr(artist, 'set_edgecolor'):
        artist.set_edgecolor(colour)
    if hasattr(artist, 'set_facecolor') and not isinstance(artist, Rectangle):
        artist.set_facecolor(colour)


def _restyle_envelope_artist(artist, style):
    """Recolour an envelope overlay (Polygon or fill_between PolyCollection,
    or a dict/list of them) to match a category's current style colour.

    Deliberately contour-less (edgecolor stays 'none') - only the fill
    follows the category colour.
    """
    if artist is None:
        return
    if isinstance(artist, dict):
        return _restyle_envelope_artist(artist.get('artist'), style)
    if isinstance(artist, (list, tuple)):
        for item in artist:
            _restyle_envelope_artist(item, style)
        return
    colour = style.get('color', '#000000')
    if hasattr(artist, 'set_facecolor'):
        artist.set_facecolor(colour)
    if hasattr(artist, 'set_edgecolor'):
        artist.set_edgecolor('none')


def _build_spider_stat_artists(ax, x_positions, plot_data, sample_names,
                               category_colors, category_markers, markers_enabled=True,
                               sample_markersizes=None):
    """Build hidden mean +/- 2-sigma, median, IQR and min/max-envelope
    overlays for a spider diagram, one set per category.

    Statistics are computed in log10 space (spider diagrams use a log
    y-axis and geochemical ratios are roughly log-normal), then mapped back
    to linear values for display. The median is a dashed line with open
    markers, the IQR a shaded band from Q1 to Q3. Returns (stats_registry,
    envelope_registry) with the same shape as _build_xy_stat_artists().

    `sample_markersizes`, if given, is a per-sample list of the markersize
    (already sqrt-of-area, matching each raw sample line's own bubble-scaled
    marker) aligned with `plot_data`/`sample_names`; the mean marker is sized
    to their per-category average, so it follows the plot's bubble-size rule
    when one is active.
    """
    import warnings

    stats_registry = {}
    envelope_registry = {}
    cat_indices = {}
    for i, name in enumerate(sample_names):
        cat_indices.setdefault(name, []).append(i)

    for name, idxs in cat_indices.items():
        color = category_colors.get(name, 'tab:blue') if category_colors else 'tab:blue'
        marker = (category_markers.get(name, 'o') if (category_markers and markers_enabled) else 'o')
        arr = np.array([plot_data[i] for i in idxs], dtype=float)  # (n_samples, n_elements)
        mean_markersize = (float(np.mean([sample_markersizes[i] for i in idxs]))
                           if sample_markersizes else 9.0)

        # Elements missing across every sample in the category leave an
        # all-NaN slice, which nanmin/nanmax/nanmean/nanstd warn about
        # (harmlessly - the resulting NaNs are filtered out via `valid` below).
        with np.errstate(all='ignore'), warnings.catch_warnings():
            warnings.simplefilter('ignore', category=RuntimeWarning)
            log_arr = np.log10(arr)
            elem_min = np.nanmin(arr, axis=0)
            elem_max = np.nanmax(arr, axis=0)
            mean_log = np.nanmean(log_arr, axis=0)
            std_log = np.nanstd(log_arr, axis=0) if arr.shape[0] > 1 else np.zeros_like(mean_log)
            q1_log, median_log, q3_log = np.nanpercentile(log_arr, [25, 50, 75], axis=0)

        valid = np.isfinite(mean_log)
        if not np.any(valid):
            continue

        mean_vals = 10 ** mean_log
        upper = 10 ** (mean_log + 2 * std_log)
        lower = 10 ** (mean_log - 2 * std_log)

        err = ax.errorbar(
            x_positions[valid], mean_vals[valid],
            yerr=[mean_vals[valid] - lower[valid], upper[valid] - mean_vals[valid]],
            fmt='-', marker=marker, markersize=mean_markersize, linewidth=2.5,
            color=color, ecolor=color, elinewidth=1.6, capsize=4, capthick=1.6,
            markerfacecolor='white', markeredgecolor=color,
            markeredgewidth=1.5, zorder=16, visible=False)
        stats_registry.setdefault(name, []).append({'artist': err, 'kind': 'mean'})

        median = ax.errorbar(
            x_positions[valid], 10 ** median_log[valid], fmt='--', marker=marker,
            markersize=mean_markersize * MEDIAN_MARKER_SCALE, linewidth=2.5, color=color,
            markerfacecolor='none', markeredgecolor=color, markeredgewidth=1.5,
            zorder=17, visible=False)
        stats_registry[name].append({'artist': median, 'kind': 'median'})

        band = ax.fill_between(
            x_positions[valid], 10 ** q1_log[valid], 10 ** q3_log[valid], facecolor=color,
            edgecolor=color, linewidth=1.8, alpha=0.3, zorder=15, visible=False)
        stats_registry[name].append({'artist': band, 'kind': 'iqr'})

        if np.any(np.isfinite(elem_min) & np.isfinite(elem_max)):
            band = ax.fill_between(x_positions, elem_min, elem_max, facecolor=color,
                                   edgecolor='none', linewidth=0, alpha=0.18, zorder=1, visible=False)
            envelope_registry.setdefault(name, []).append(band)

    return stats_registry, envelope_registry


def legend_ncol(ax, labels, fontsize, max_ncol=6):
    """Number of columns for a category legend drawn under `ax`.

    Starts from about four rows per column (at most `max_ncol` columns) and
    drops columns until the legend, measured with the figure's renderer,
    fits within the figure width - long category names (e.g. lithologies)
    would otherwise push the legend out of the figure on both sides.
    """
    n = len(labels)
    preferred = max(1, min(max_ncol, (n + 3) // 4))
    if n == 0:
        return preferred
    from matplotlib.font_manager import FontProperties
    fig = ax.figure
    try:
        renderer = fig.canvas.get_renderer()
    except Exception:
        return preferred
    rc = matplotlib.rcParams
    font_px = FontProperties(size=fontsize).get_size_in_points() * fig.dpi / 72.0
    item_extra = (rc['legend.handlelength'] + rc['legend.handletextpad']) * font_px
    widths = np.array([
        renderer.get_text_width_height_descent(str(label), FontProperties(size=fontsize), ismath=False)[0]
        + item_extra for label in labels])
    available = fig.bbox.width * 0.96
    for ncol in range(preferred, 0, -1):
        columns = [col for col in np.array_split(widths, ncol) if len(col)]
        total = (sum(col.max() for col in columns) +
                 (len(columns) - 1) * rc['legend.columnspacing'] * font_px +
                 2 * (rc['legend.borderpad'] + rc['legend.borderaxespad']) * font_px)
        if total <= available:
            return ncol
    return 1


def fit_grid_layout(fig, bottom_legend=None, top_legend=None, right=1.0):
    """Tight layout of a figure of several axes (Harker diagrams), leaving
    room for figure legends along the bottom and top edges and, right of
    `right` (a figure fraction), for a colour bar; redone whenever the
    window is resized, as a legend's height changes with the figure's width."""
    import warnings

    def height_fraction(legend):
        if legend is None or not legend.get_visible():
            return 0.0
        try:
            height = legend.get_window_extent(fig.canvas.get_renderer()).height
        except Exception:  # no renderer yet: lay out without the legend
            return 0.0
        return min(0.4, (height + 6) / fig.bbox.height)

    def fit(event=None):
        rect = (0, height_fraction(bottom_legend), right, 1 - height_fraction(top_legend))
        with warnings.catch_warnings():
            warnings.simplefilter('ignore')
            try:
                fig.tight_layout(rect=rect)
            except Exception:  # nosec B110 - a failed re-layout keeps the previous one
                pass

    fit()
    fig.canvas.mpl_connect('resize_event', fit)


def fit_figure_layout(fig, ax, pad_px=4, min_fontsize=5.0):
    """Keep the axis labels and the legend(s) under `ax` inside the figure.

    Margins are figure fractions computed once for the initial figure size,
    so once the window is resized - or narrowed by the docked Style panel -
    tick and axis labels can be cut at the edges: the tight layout is redone
    for the new size on every resize.

    A legend anchored below the axes also overflows the figure when it has
    many rows, or when the window is narrower than the figure size its
    columns were chosen for. Its entries are regrouped into fewer columns
    and/or its text shrunk until it fits the width, and the bottom margin
    is raised until it fits the height, starting again from the plot's own
    settings on every resize so they also grow back. Every legend of the
    axes is considered: with bubble sizing on, the category legend is kept
    as a plain artist next to the bubble legend.
    """
    import warnings
    from matplotlib.legend import Legend
    base_bottom = fig.subplotpars.bottom
    base_sizes = {}
    base_columns = {}   # id(legend) -> (entries in order, number of columns)
    below_axes = {}     # id(legend) -> True if the plot hung it below the axes

    def set_columns(legend, ncol=None):
        """Regroup the legend's own entries into `ncol` columns (None: the
        number the plot chose), keeping the handle/text artists the style
        panel restyles. Relies on Matplotlib's legend layout internals;
        returns the number of columns set, or 0 if they aren't there."""
        try:
            from matplotlib.offsetbox import VPacker
            box = legend._legend_handle_box
            key = id(legend)
            if key not in base_columns:
                entries = [entry for column in box.get_children() for entry in column.get_children()]
                base_columns[key] = (entries, len(box.get_children()))
            entries, base_ncol = base_columns[key]
            ncol = ncol or base_ncol
            sep = legend.labelspacing * legend._fontsize
            box._children = [
                VPacker(pad=0, sep=sep, align='baseline', children=list(column))
                for column in np.array_split(np.array(entries, dtype=object), ncol) if len(column)]
            legend.stale = True
            return ncol
        except Exception:
            return 0

    def fit(event=None):
        try:
            renderer = fig.canvas.get_renderer()
        except Exception:
            return
        legends = [child for child in ax.get_children()
                   if isinstance(child, Legend) and child.get_visible()]

        def overflows(legend):
            # Centred on the axes, not the figure: check both edges.
            extent = legend.get_window_extent(renderer)
            return extent.x0 < pad_px or extent.x1 > fig.bbox.width - pad_px

        for legend in legends:
            for text in legend.get_texts():
                text.set_fontsize(base_sizes.setdefault(id(text), text.get_fontsize()))
        bottom = base_bottom
        if event is not None:
            # The plot laid itself out for its initial size just before this
            # was first called; redo it for the window's current size. The
            # legends are left out: their room is made below.
            in_layout = [legend.get_in_layout() for legend in legends]
            for legend in legends:
                legend.set_in_layout(False)
            with warnings.catch_warnings():
                warnings.simplefilter('ignore')
                try:
                    fig.tight_layout()
                except (ValueError, RuntimeError) as error:  # the layout cannot fit: keep the current one
                    QgsMessageLog.logMessage(f'Could not tighten the plot layout: {error}',
                                             'Geochemistry Plotting Tools', Qgis.MessageLevel.Info)
            for legend, state in zip(legends, in_layout):
                legend.set_in_layout(state)
            bottom = max(base_bottom, fig.subplotpars.bottom)
        fig.subplots_adjust(bottom=bottom)
        if not legends:
            return
        def fit_text(legend, scale):
            """Text scaled by `scale` of the plot's own size, then shrunk
            until the legend fits the width (or reaches min_fontsize)."""
            texts = legend.get_texts()
            for text in texts:
                text.set_fontsize(base_sizes[id(text)] * scale)
            while texts and overflows(legend) and texts[0].get_fontsize() * 0.9 >= min_fontsize:
                for text in texts:
                    text.set_fontsize(text.get_fontsize() * 0.9)
            return texts[0].get_fontsize() / base_sizes[id(texts[0])] if texts else 1.0

        for legend in legends:
            # Try every number of columns from the plot's own choice (made
            # for its initial width) down to one, each with the largest text
            # that fits the width. Keep the one with the largest text whose
            # height leaves room for the plot, preferring more columns on a
            # tie; failing that, the shortest one.
            base_ncol = set_columns(legend)
            max_height = 0.45 * fig.bbox.height
            options = []
            for ncol in range(base_ncol, 0, -1) if base_ncol else [0]:
                if ncol:
                    set_columns(legend, ncol)
                scale = fit_text(legend, 1.0)
                # Then smaller still if it is too tall to leave room for the plot.
                texts = legend.get_texts()
                while (texts and legend.get_window_extent(renderer).height > max_height and
                       texts[0].get_fontsize() * 0.9 >= min_fontsize):
                    scale *= 0.9
                    for text in texts:
                        text.set_fontsize(text.get_fontsize() * 0.9)
                extent = legend.get_window_extent(renderer)
                options.append((ncol, scale, not overflows(legend), extent.height))
            good = [o for o in options if o[2] and o[3] <= max_height]
            if good:
                choice = max(good, key=lambda o: (round(o[1], 3), o[0]))
            else:
                choice = min(options, key=lambda o: (not o[2], o[3]))
            if choice[0]:
                set_columns(legend, choice[0])
            fit_text(legend, choice[1])
        # Legends hanging below the axes (not the bubble-size legend inside
        # them) are anchored a fixed fraction of the axes height below them,
        # which creeps up into the x-axis labels when the axes shrink: hang
        # them just under the x-axis labels instead.
        for legend in legends:
            if id(legend) not in below_axes:
                below_axes[id(legend)] = legend.get_window_extent(renderer).y1 <= ax.bbox.y0

        def hang_below_axis():
            for legend in legends:
                if not below_axes.get(id(legend)) or ax.bbox.height <= 0:
                    continue
                axis_box = ax.xaxis.get_tightbbox(renderer)
                top = (axis_box.y0 if axis_box is not None else ax.bbox.y0) - pad_px
                legend.set_bbox_to_anchor((0.5, (top - ax.bbox.y0) / ax.bbox.height),
                                          transform=ax.transAxes)

        # Raising the margin also shrinks the axes the legend hangs from:
        # converge in a few passes.
        hang_below_axis()
        for _ in range(4):
            deficit = pad_px - min(legend.get_window_extent(renderer).y0 for legend in legends)
            if deficit <= 0.5 or fig.bbox.height <= 0:
                break
            bottom = min(0.7, bottom + deficit / fig.bbox.height)
            fig.subplots_adjust(bottom=bottom)
            hang_below_axis()

    fit()
    fig.canvas.mpl_connect('resize_event', fit)


class PolygonDiagramMixin:
    """Shared classify_point and draw_fields for diagram classes that define _get_fields().

    _get_fields() must return a list of dicts, each with keys:
      'name', 'position', 'fontsize', 'ha', 'va', 'fontweight',
      'rotation', 'color', 'x', 'y'
    Polygons are open (first vertex != last vertex).
    Fields named 'void' are drawn but not labelled, and classify as ''.
    """

    @classmethod
    def classify_point(cls, x, y):
        if x is None or y is None:
            return None
        for f in cls._get_fields():
            xs = f['x'] + [f['x'][0]]
            ys = f['y'] + [f['y'][0]]
            if Path(list(zip(xs, ys))).contains_point((x, y)):
                name = f['name']
                return name if name != 'void' else ''
        return None

    @classmethod
    def draw_fields(cls, ax):
        for f in cls._get_fields():
            ax.plot(f['x'], f['y'], 'k-', linewidth=1.0)
            if f['name'] != 'void':
                pos = f['position']
                label_text = f['name'].replace('-', '\n').replace(' ', '\n')
                ax.text(pos[0], pos[1], label_text,
                        fontsize=f['fontsize'], ha=f['ha'], va=f['va'],
                        fontweight=f['fontweight'], rotation=f.get('rotation', 0),
                        color=f.get('color', 'k'))


class Pearce1996_NbY_ZrTi(PolygonDiagramMixin):
    """Nb/Y vs Zr/Ti diagram (Winchester & Floyd 1977; Pearce 1996)."""

    name = "Zr/Ti vs Nb/Y"
    reference = "Pearce (1996)"
    field_name = "Pearce96Nb"
    description = 'Immobile-element proxy for the TAS classification of altered volcanic rocks (log Zr/Ti vs log Nb/Y), modified after Winchester & Floyd (1977).'
    full_reference = "Pearce, J.A., 1996. A user's guide to basalt discrimination diagrams. In: Wyman, D.A. (Ed.), Trace Element Geochemistry of Volcanic Rocks: Applications for Massive Sulphide Exploration. Geological Association of Canada, Short Course Notes 12, 79-113."

    @classmethod
    def _get_fields(cls):
        """Return field polygon definitions with label attributes and open polygon vertices."""
        return [
            {'name': 'Basalt',
             'position': [0.1, 0.006],
             'fontsize': 12, 'ha': 'center', 'va': 'center', 'fontweight': 'normal',
             'rotation': 0, 'color': 'k',
             'x': [0.01, 0.7, 0.7, 0.01],
             'y': [0.001, 0.001, 0.03, 0.008]},
            {'name': 'Andesite Basaltic andesite',
             'position': [0.1, 0.025],
             'fontsize': 12, 'ha': 'center', 'va': 'center', 'fontweight': 'normal',
             'rotation': 0, 'color': 'k',
             'x': [0.01, 0.7, 0.7, 0.01],
             'y': [0.008, 0.03, 0.115, 0.03]},
            {'name': 'Rhyolite-Dacite',
             'position': [0.1, 0.15],
             'fontsize': 12, 'ha': 'center', 'va': 'center', 'fontweight': 'normal',
             'rotation': 0, 'color': 'k',
             'x': [0.01, 0.7, 0.7, 0.1, 0.01],
             'y': [0.03, 0.115, 0.3, 1.0, 1.0]},
            {'name': 'Trachyte',
             'position': [1.8, 0.2],
             'fontsize': 12, 'ha': 'center', 'va': 'center', 'fontweight': 'normal',
             'rotation': 0, 'color': 'k',
             'x': [0.7, 3.5, 3.5, 0.7],
             'y': [0.115, 0.195, 0.74, 0.3]},
            {'name': 'Trachy-andesite',
             'position': [1.8, 0.065],
             'fontsize': 12, 'ha': 'center', 'va': 'center', 'fontweight': 'normal',
             'rotation': 0, 'color': 'k',
             'x': [0.7, 3.5, 3.5, 0.7],
             'y': [0.03, 0.05, 0.195, 0.115]},
            {'name': 'Alkali basalt',
             'position': [1.8, 0.015],
             'fontsize': 12, 'ha': 'center', 'va': 'center', 'fontweight': 'normal',
             'rotation': 0, 'color': 'k',
             'x': [0.7, 3.5, 3.5, 0.7],
             'y': [0.001, 0.001, 0.05, 0.03]},
            {'name': 'Alkali rhyolite',
             'position': [0.7, 0.6],
             'fontsize': 12, 'ha': 'center', 'va': 'center', 'fontweight': 'normal',
             'rotation': 0, 'color': 'k',
             'x': [0.1, 0.7, 6.0],
             'y': [1.0, 0.3, 1.0]},
            {'name': 'Phonolite',
             'position': [5.0, 0.4],
             'fontsize': 12, 'ha': 'center', 'va': 'center', 'fontweight': 'normal',
             'rotation': 0, 'color': 'k',
             'x': [10, 3.5, 3.5, 6, 10],
             'y': [0.27, 0.195, 0.74, 1.0, 1.0]},
            {'name': 'Tephri-phonolite',
             'position': [5.0, 0.09],
             'fontsize': 12, 'ha': 'center', 'va': 'center', 'fontweight': 'normal',
             'rotation': 0, 'color': 'k',
             'x': [10, 3.5, 3.5, 10],
             'y': [0.07, 0.05, 0.195, 0.27]},
            {'name': 'Foidite',
             'position': [5.0, 0.02],
             'fontsize': 12, 'ha': 'center', 'va': 'center', 'fontweight': 'normal',
             'rotation': 0, 'color': 'k',
             'x': [10, 3.5, 3.5, 10],
             'y': [0.001, 0.001, 0.05, 0.07]},
        ]

    @classmethod
    def classify_point(cls, x, y):
        """Return field name for point (x=Nb/Y, y=Zr/Ti) in log space, or None if outside all fields."""
        import math
        if x is None or y is None or x <= 0 or y <= 0:
            return None
        lx, ly = math.log10(x), math.log10(y)
        for f in cls._get_fields():
            log_xs = [math.log10(v) for v in f['x']] + [math.log10(f['x'][0])]
            log_ys = [math.log10(v) for v in f['y']] + [math.log10(f['y'][0])]
            if Path(list(zip(log_xs, log_ys))).contains_point((lx, ly)):
                name = f['name']
                return name if name != 'void' else ''
        return None

    @classmethod
    def calculate_coordinates(cls, feature, layer):
        zr = get_element_value(feature, layer, 'Zr')
        ti = get_element_value(feature, layer, 'Ti')
        nb = get_element_value(feature, layer, 'Nb')
        y = get_element_value(feature, layer, 'Y')
        
        if all(v is not None and v > 0 for v in [zr, ti, nb, y]):
            return nb/y, zr/ti
        return None, None

    @classmethod
    def draw_fields(cls, ax):
        super().draw_fields(ax)
        ax.text(0.12, 0.0015, 'subalkaline', fontsize=9, ha='center', va='top')
        ax.text(1.8, 0.0015, 'alkaline', fontsize=9, ha='center', va='top')
        ax.text(6, 0.0015, 'ultra-\nalkaline', fontsize=8, ha='center', va='top')

    @classmethod
    def plot(cls, ax, data, sample_names, show_legend=True, show_category_legend=True, sample_colors=None, category_colors=None, sample_markers=None, category_markers=None, n_samples=None, fids=None, sample_sizes=None):
        ax.set_xscale('log')
        ax.set_yscale('log')
        cls.draw_fields(ax)
        
        if sample_colors is None:
            sample_colors = plt.cm.tab10(np.linspace(0, 1, min(len(data), 10)))
        fid_to_scatter, category_artists = _scatter_grouped(ax, data, fids or [], sample_names,
                                          sample_colors, sample_markers,
                                          show_category_legend, category_colors,
                                          sample_sizes=sample_sizes)
        
        ax.set_xlabel('Nb/Y', fontsize=12)
        ax.set_ylabel('Zr/Ti', fontsize=12)
        n_str = f' (n={n_samples})' if n_samples is not None else ''
        ax.set_title(f'{subscript_formula(cls.name)}{n_str}\n{cls.reference}', fontsize=11)
        ax.set_xlim(0.01, 10)
        ax.set_ylim(0.001, 1)
        
        if show_category_legend and category_colors and len(category_colors) > 0:
            ncol = legend_ncol(ax, ax.get_legend_handles_labels()[1], 8)
            ax.legend(loc='upper center', bbox_to_anchor=(0.5, -0.12), fontsize=8,
                     ncol=ncol, framealpha=0.9, borderaxespad=0.)
        return fid_to_scatter, category_artists


class Winchester_Floyd1977_NbY_ZrTi(PolygonDiagramMixin):
    """Nb/Y vs Zr/TiO2 diagram (Winchester & Floyd 1977), Zr and TiO2 both in ppm."""

    name = "Zr/TiO2 vs Nb/Y"
    reference = "Winchester & Floyd (1977)"
    field_name = "WF1977_NbY"
    description = 'Immobile-element classification of volcanic rocks (Zr/TiO2 vs Nb/Y, both ratios in ppm).'
    full_reference = 'Winchester, J.A., Floyd, P.A., 1977. Geochemical discrimination of different magma series and their differentiation products using immobile elements. Chemical Geology 20, 325-343.'

    @classmethod
    def _get_fields(cls):
        """Return field polygon definitions with label attributes and open polygon vertices."""
        return [
            {'name': 'Andesite Basalt',
            'position': [0.1, 0.007],
            'fontsize': 12, 'ha': 'center', 'va': 'center', 'fontweight': 'normal',
            'rotation': 0, 'color': 'k',
            'x': [0.029, 0.172, 0.181, 0.19, 0.211, 0.234, 0.264, 0.287, 0.344, 0.412, 0.494, 0.405, 0.332,  0.239,0.15,0.095,0.06 ], 
            'y': [0.005, 0.005, 0.005, 0.005,0.006, 0.007, 0.008, 0.009, 0.011, 0.013, 0.015,0.014, 0.013, 0.012, 0.012,0.012,0.012]},
            {'name': 'Rhyodacite-Dacite',
             'position': [0.1, 0.07],
             'fontsize': 12, 'ha': 'center', 'va': 'center', 'fontweight': 'normal',
             'rotation': 0, 'color': 'k',
             'x': [0.021, 0.311, 0.374, 0.450, 0.542, 0.652, 0.652, 0.665, 0.687, 0.027],
             'y': [0.061, 0.027, 0.026, 0.026, 0.026, 0.026, 0.069, 0.078, 0.085, 0.213]},
            {'name': 'Andesite',
             'position': [0.1, 0.02],
             'fontsize': 12, 'ha': 'center', 'va': 'center', 'fontweight': 'normal',
             'rotation': 0, 'color': 'k',
             'x': [0.06, 0.095, 0.150, 0.239,  0.332, 0.405, 0.494, 0.568, 0.652, 0.652, 0.652, 0.542, 0.450, 0.374, 0.311, 0.021],
             'y': [0.012, 0.012, 0.012, 0.012,  0.013, 0.014, 0.015, 0.017, 0.019, 0.027, 0.026, 0.026, 0.026, 0.026, 0.027, 0.061]},
            {'name': 'Rhyolite',
             'position': [0.3, 0.2],
             'fontsize': 12, 'ha': 'center', 'va': 'center', 'fontweight': 'normal',
             'rotation': 0, 'color': 'k',
             'x': [0.027, 0.687, 0.95, 0.317],
             'y': [0.213, 0.085, 0.136, 0.704]},
            {'name': 'Trachyte',
             'position': [3.5, 0.1],
             'fontsize': 12, 'ha': 'center', 'va': 'center', 'fontweight': 'normal',
             'rotation': 0, 'color': 'k',
             'x': [9.675, 7.980, 6.590, 5.440, 4.490, 3.710, 3.250, 2.790, 2.446, 2.215, 2.073, 1.979, 1.760, 1.451, 1.400, 1.318, 1.220, 5.516, 10.0],
             'y': [0.148, 0.160, 0.175, 0.196, 0.224, 0.261, 0.298, 0.359, 0.433, 0.522, 0.630, 0.760, 1.365, 0.167, 0.137, 0.113, 0.095, 0.038, 0.038]},
            {'name': 'Trachy-andesite',
             'position': [1.6, 0.04],
             'fontsize': 12, 'ha': 'center', 'va': 'center', 'fontweight': 'normal',
             'rotation': 0, 'color': 'k',
             'x': [0.652, 0.652, 0.652, 0.665, 0.687, 0.95, 1.22, 5.516, 4.962, 4.319, 3.637, 2.944, 2.579, 2.260, 1.980, 1.735, 1.520, 1.332, 1.182, 1.050, 0.932, 0.827, 0.735, 0.652],
             'y': [0.019, 0.027, 0.069, 0.078, 0.085, 0.136, 0.095, 0.038, 0.031, 0.024, 0.020, 0.016, 0.018, 0.020, 0.021, 0.023, 0.024, 0.024, 0.024, 0.023, 0.022, 0.021, 0.020, 0.019]},
            {'name': 'Alkali basalt',
             'position': [1.3, 0.007],
             'fontsize': 12, 'ha': 'center', 'va': 'center', 'fontweight': 'normal',
             'rotation': 0, 'color': 'k',
             'x': [0.652, 0.652, 0.735, 0.827, 0.932, 1.050, 1.182, 1.332, 1.520, 1.735, 1.980, 2.260, 2.579, 2.944, 2.867],
             'y': [0.002, 0.019, 0.020, 0.021, 0.022, 0.023, 0.024, 0.024, 0.024, 0.023, 0.021, 0.020, 0.018, 0.016, 0.004]},
            {'name': 'Comendite',
             'position': [0.8, 0.4],
             'fontsize': 12, 'ha': 'cente'
             'r', 'va': 'center', 'fontweight': 'normal',
             'rotation': 0, 'color': 'k',
             'x': [1.510, 1.760, 1.760, 1.451, 1.400, 1.318, 1.220, 0.950, 0.317],
             'y': [3.022, 1.365, 1.365, 0.167, 0.137, 0.113, 0.095, 0.136, 0.704]},
            {'name': 'Phonolite',
             'position': [5.0, 0.4],
             'fontsize': 12, 'ha': 'center', 'va': 'center', 'fontweight': 'normal',
             'rotation': 0, 'color': 'k',
             'x': [9.675, 7.980, 6.590, 5.440, 4.490, 3.710, 3.250, 2.790, 2.446, 2.215, 2.073, 1.979, 1.760, 1.510, 10.0],
             'y': [0.148, 0.160, 0.175, 0.196, 0.224, 0.261, 0.298, 0.359, 0.433, 0.522, 0.630, 0.760, 1.365, 1.0, 1.0]},
            {'name': 'Basanite',
             'position': [5.3, 0.007],
             'fontsize': 12, 'ha': 'center', 'va': 'center', 'fontweight': 'normal',
             'rotation': 0, 'color': 'k',
             'x': [10.0, 5.516, 4.319, 2.944, 2.867],
             'y': [0.038, 0.038, 0.024, 0.016, 0.004]},
            {'name': 'Sub-alkaline basalt',
             'position': [0.1, 0.003],
             'fontsize': 12, 'ha': 'center', 'va': 'top', 'fontweight': 'normal',
             'rotation': 0, 'color': 'k',
             'x': [0.029, 0.172, 0.172, 0.181, 0.190, 0.211, 0.234, 0.264, 0.287, 0.344, 0.412, 0.494, 0.568, 0.652, 0.652],
             'y': [0.001, 0.001, 0.005, 0.005, 0.005, 0.006, 0.007, 0.008, 0.009, 0.011, 0.013, 0.015, 0.017, 0.019, 0.002]},
        ]

    @classmethod
    def classify_point(cls, x, y):
        """Return field name for point (x=Nb/Y, y=Zr/TiO2) in log space, or None if outside all fields."""
        import math
        if x is None or y is None or x <= 0 or y <= 0:
            return None
        lx, ly = math.log10(x), math.log10(y)
        for f in cls._get_fields():
            log_xs = [math.log10(v) for v in f['x']] + [math.log10(f['x'][0])]
            log_ys = [math.log10(v) for v in f['y']] + [math.log10(f['y'][0])]
            if Path(list(zip(log_xs, log_ys))).contains_point((lx, ly)):
                name = f['name']
                return name if name != 'void' else ''
        return None

    @classmethod
    def calculate_coordinates(cls, feature, layer):
        # Winchester & Floyd (1977) ratio Zr/TiO2 with both terms in ppm, i.e.
        # TiO2 wt% x 10000. A measured TiO2 field is preferred; if the layer
        # only has Ti (ppm) it is converted (TiO2 ppm = Ti ppm x 1.6685).
        zr = get_element_value(feature, layer, 'Zr')
        tio2_ppm = get_oxide_ppm(feature, layer, 'TiO2')
        nb = get_element_value(feature, layer, 'Nb')
        y = get_element_value(feature, layer, 'Y')

        if all(v is not None and v > 0 for v in [zr, tio2_ppm, nb, y]):
            return nb/y, zr/tio2_ppm
        return None, None

    @classmethod
    def plot(cls, ax, data, sample_names, show_legend=True, show_category_legend=True, sample_colors=None, category_colors=None, sample_markers=None, category_markers=None, n_samples=None, fids=None, sample_sizes=None):
        ax.set_xscale('log')
        ax.set_yscale('log')
        cls.draw_fields(ax)

        if sample_colors is None:
            sample_colors = plt.cm.tab10(np.linspace(0, 1, min(len(data), 10)))
        fid_to_scatter, category_artists = _scatter_grouped(ax, data, fids or [], sample_names,
                                          sample_colors, sample_markers,
                                          show_category_legend, category_colors,
                                          sample_sizes=sample_sizes)

        ax.set_xlabel('Nb/Y', fontsize=12)
        ax.set_ylabel(subscript_formula('Zr/TiO2 (in ppm)'), fontsize=12)
        n_str = f' (n={n_samples})' if n_samples is not None else ''
        ax.set_title(f'{subscript_formula(cls.name)}{n_str}\n{cls.reference}', fontsize=11)
        ax.set_xlim(0.01, 10)
        ax.set_ylim(0.001, 1)
        
        if show_category_legend and category_colors and len(category_colors) > 0:
            ncol = legend_ncol(ax, ax.get_legend_handles_labels()[1], 8)
            ax.legend(loc='upper center', bbox_to_anchor=(0.5, -0.12), fontsize=8,
                     ncol=ncol, framealpha=0.9, borderaxespad=0.)
        return fid_to_scatter, category_artists


class Meschede1986_Ternary(PolygonDiagramMixin):
    """Zr/4-Nb*2-Y ternary diagram (Meschede, 1986)."""

    name = "Zr/4 - Nb×2 - Y"
    reference = "Meschede (1986)"
    field_name = "Mesch1986"
    description = 'Basalt tectonic discrimination: N-MORB, E-MORB, within-plate alkali basalts, within-plate tholeiites and volcanic-arc basalts.'
    full_reference = 'Meschede, M., 1986. A method of discriminating between different types of mid-ocean ridge basalts and continental tholeiites with the Nb-Zr-Y diagram. Chemical Geology 56, 207-218.'

    @classmethod
    def _get_fields(cls):
        return [
            {'name': 'AI',
             'position': [0.45, 0.5],
             'fontsize': 11, 'ha': 'center', 'va': 'center', 'fontweight': 'normal',
             'rotation': 0, 'color': 'k',
             'x': [0.34, 0.41, 0.56, 0.47, 0.31, 0.34],
             'y': [0.09, 0.42, 0.49, 0.68, 0.32, 0.09]
            },
            {'name': 'AII',
             'position': [0.45, 0.35],
             'fontsize': 11, 'ha': 'center', 'va': 'center', 'fontweight': 'normal',
             'rotation': 0, 'color': 'k',
             'x': [0.34, 0.46, 0.58, 0.56, 0.41, 0.34],
            'y': [0.09, 0.3, 0.43, 0.49, 0.42, 0.09]
            },
            {'name': 'B',
             'position': [0.55, 0.3],
             'fontsize': 11, 'ha': 'center', 'va': 'center', 'fontweight': 'normal',
             'rotation': 0, 'color': 'k',
             'x': [0.69, 0.51, 0.46, 0.58, 0.69],
             'y': [0.19, 0.2, 0.3, 0.43, 0.19]
            },
            {'name': 'C',
             'position': [0.42, 0.15],
             'fontsize': 11, 'ha': 'center', 'va': 'center', 'fontweight': 'normal',
             'rotation': 0, 'color': 'k',
             'x': [0.45, 0.34, 0.46, 0.51, 0.45],
             'y': [0.03, 0.09, 0.3, 0.2, 0.03]},
            {'name': 'D',
             'position': [0.6, 0.07],
             'fontsize': 11, 'ha': 'center', 'va': 'center', 'fontweight': 'normal',
             'rotation': 0, 'color': 'k',
             'x': [0.5, 0.45, 0.51, 0.69, 0.77],
             'y': [-0.0, 0.03, 0.2, 0.19, 0.0]}
        ]

    @classmethod
    def classify_point(cls, a, b, c):
        if a is None or b is None or c is None:
            return None
        if a + b + c <= 0:
            return None
        x, y = ternary_to_cartesian(a, b, c)
        for f in cls._get_fields():
            xs = f['x'] + [f['x'][0]]
            ys = f['y'] + [f['y'][0]]
            if Path(list(zip(xs, ys))).contains_point((x, y)):
                name = f['name']
                return name if name != 'void' else ''
        return None

    @classmethod
    def calculate_coordinates(cls, feature, layer):
        zr = get_element_value(feature, layer, 'Zr')
        nb = get_element_value(feature, layer, 'Nb')
        y = get_element_value(feature, layer, 'Y')

        if all(v is not None and v >= 0 for v in [zr, nb, y]):
            return zr/4, y, nb*2
        return None, None, None

    @classmethod
    def plot(cls, ax, data, sample_names, show_legend=True, show_category_legend=True, sample_colors=None, category_colors=None, sample_markers=None, category_markers=None, n_samples=None, fids=None, sample_sizes=None):
        plot_ternary_axes(ax, labels=['Zr/4', 'Y', 'Nb×2'])
        cls.draw_fields(ax)
        
        if sample_colors is None:
            sample_colors = plt.cm.tab10(np.linspace(0, 1, min(len(data), 10)))
        fid_to_scatter, category_artists = _scatter_grouped(ax, data, fids or [], sample_names,
                                          sample_colors, sample_markers,
                                          show_category_legend, category_colors,
                                          sample_sizes=sample_sizes)
        
        n_str = f' (n={n_samples})' if n_samples is not None else ''
        ax.set_title(f'{subscript_formula(cls.name)}{n_str}\n{cls.reference}', fontsize=11)
        
        if show_category_legend and category_colors and len(category_colors) > 0:
            ncol = legend_ncol(ax, ax.get_legend_handles_labels()[1], 8)
            ax.legend(loc='upper center', bbox_to_anchor=(0.5, -0.08), fontsize=8,
                     ncol=ncol, framealpha=0.9, borderaxespad=0.)
        
        if show_legend:
            legend_text = "AI, AII = WP alkali basalts\nB = P-type MORB\nC = VAB\nD = N-type MORB"
            ax.text(0.9, 0.5, legend_text, transform=ax.transAxes, fontsize=8,
                   verticalalignment='center', bbox=dict(boxstyle='round', facecolor='wheat', alpha=0.5))
        return fid_to_scatter, category_artists


class Hasterok2018_Sedimentary(PolygonDiagramMixin):
    """SiO2 - Al2O3+Fe2O3 - CaO+MgO ternary classification of sedimentary
    (and metasedimentary) rocks after Hasterok, Gard & Webb (2018), itself a
    modification of Mason (1966)'s original diagram.

    Field boundaries digitised from the XY-coordinate table published at
    https://chemostratigraphy.com/geochemical-differentiation-of-sedimentary-rocks-after-b-mason/
    (Figures 2-3), converted from that page's own X/Y convention into this
    module's (a, b, c) -> Cartesian ternary projection.

    The paper normalizes major oxides to a volatile-free basis before
    plotting, but since that normalization rescales SiO2, Al2O3, Fe2O3, CaO
    and MgO by the same common factor, it leaves their ratios - and hence
    their ternary position - unchanged, so it is not reproduced here;
    ternary_to_cartesian() already renormalizes (a, b, c) to sum to 1.
    """

    name = "SiO2 - Al2O3+Fe2O3 - CaO+MgO (Sedimentary Rocks)"
    reference = "Hasterok et al. (2018), after Mason (1966)"
    field_name = "Hastrk2018"
    description = 'Geochemical differentiation of sedimentary and metasedimentary rocks (sandstones, shales, carbonates, evaporites...).'
    full_reference = 'Hasterok, D., Gard, M., Webb, J., 2018. On the radiogenic heat production of metamorphic, igneous, and sedimentary rocks. Geoscience Frontiers 9, 1777-1794; after Mason, B., 1966. Principles of Geochemistry, 3rd ed. Wiley, New York.'

    # Oxides required to plot a point; screened for availability up front
    # (see check_data_availability) since a layer missing one of these
    # oxide groups entirely cannot plot ANY point on this diagram.
    required_oxides = ['SiO2', 'Al2O3', 'Fe2O3 (or FeO)', 'CaO', 'MgO']

    # UI-controlled (Discrimination tab checkbox): how to handle negative,
    # below-detection-limit-coded oxide values (this codebase's convention
    # for BDL is a negative value whose magnitude is the detection limit).
    # False (default) discards the point; True substitutes 0.
    bdl_as_zero = False

    @classmethod
    def check_data_availability(cls, layer):
        """Return a list of required-oxide descriptions with no usable field
        in `layer` (neither the oxide itself nor a convertible elemental/ppm
        equivalent), for a first-screening warning before plotting."""
        missing = []
        for oxide in ('SiO2', 'Al2O3', 'CaO', 'MgO'):
            if find_element_field(layer, oxide) is None:
                missing.append(oxide)
        if (find_element_field(layer, 'Fe2O3') is None
                and find_element_field(layer, 'FeO') is None
                and find_element_field(layer, 'Fe') is None):
            missing.append('Fe2O3 (or FeO / Fe)')
        return missing

    @classmethod
    def _get_fields(cls):
        return [
            {'name': 'Quartzite',
             'position': [0.5, 0.807],
             'fontsize': 9, 'ha': 'center', 'va': 'center', 'fontweight': 'normal',
             'rotation': 0, 'color': 'k',
             'x': [0.5, 0.45, 0.55],
             'y': [0.8660, 0.7794, 0.7794]
            },
            {'name': 'Psammite (Sandstones)',
             'position': [0.56, 0.615],
             'fontsize': 9, 'ha': 'center', 'va': 'center', 'fontweight': 'normal',
             'rotation': -35, 'color': 'k',
             'x': [0.45, 0.415, 0.59, 0.725, 0.55],
             'y': [0.7794, 0.7188, 0.5023, 0.4763, 0.7794]
            },
            {'name': 'Pelite (Argillaceous Rocks)',
             'position': [0.30, 0.48],
             'fontsize': 9, 'ha': 'center', 'va': 'center', 'fontweight': 'normal',
             'rotation': 0, 'color': 'k',
             'x': [0.415, 0.15, 0.25, 0.50, 0.50, 0.59],
             'y': [0.7188, 0.2598, 0.2598, 0.2598, 0.3464, 0.5023]
            },
            {'name': 'Marble (Limestones and dolomites)',
             'position': [0.77, 0.30],
             'fontsize': 8, 'ha': 'center', 'va': 'center', 'fontweight': 'normal',
             'rotation': 0, 'color': 'k',
             'x': [0.59, 0.725, 1.0, 0.9, 0.50, 0.50],
             'y': [0.5023, 0.4763, 0.0, 0.0, 0.2598, 0.3464]
            },
            {'name': 'Soil (Laterites and bauxites)',
             'position': [0.075, 0.11],
             'fontsize': 6, 'ha': 'center', 'va': 'center', 'fontweight': 'normal',
             'rotation': 0, 'color': 'k',
             'x': [0.15, 0.25, 0.05, 0.0],
             'y': [0.2598, 0.2598, 0.0, 0.0]
            },
            {'name': 'Rare/non-existent',
             'position': [0.45, 0.10],
             'fontsize': 9, 'ha': 'center', 'va': 'center', 'fontweight': 'normal',
             'rotation': 0, 'color': 'k',
             'x': [0.25, 0.50, 0.9, 0.05],
             'y': [0.2598, 0.2598, 0.0, 0.0]
            },
        ]

    @classmethod
    def classify_point(cls, a, b, c):
        if a is None or b is None or c is None:
            return None
        if a + b + c <= 0:
            return None
        x, y = ternary_to_cartesian(a, b, c)
        for f in cls._get_fields():
            xs = f['x'] + [f['x'][0]]
            ys = f['y'] + [f['y'][0]]
            if Path(list(zip(xs, ys))).contains_point((x, y)):
                name = f['name']
                return name if name != 'void' else ''
        return None

    @classmethod
    def _screen_bdl(cls, value):
        """Apply the negative-value (BDL) handling policy to one oxide value."""
        if value is None:
            return None
        if value < 0:
            return 0.0 if cls.bdl_as_zero else None
        return value

    @classmethod
    def calculate_coordinates(cls, feature, layer):
        sio2 = cls._screen_bdl(get_element_value(feature, layer, 'SiO2'))
        al2o3 = cls._screen_bdl(get_element_value(feature, layer, 'Al2O3'))
        cao = cls._screen_bdl(get_element_value(feature, layer, 'CaO'))
        mgo = cls._screen_bdl(get_element_value(feature, layer, 'MgO'))

        fe2o3 = get_element_value(feature, layer, 'Fe2O3')
        if fe2o3 is None:
            feo = get_element_value(feature, layer, 'FeO')
            fe2o3 = feo / 0.8998 if feo is not None else None
        fe2o3 = cls._screen_bdl(fe2o3)

        if any(v is None for v in (sio2, al2o3, fe2o3, cao, mgo)):
            return None, None, None
        if sio2 + al2o3 + fe2o3 + cao + mgo <= 0:
            return None, None, None

        return al2o3 + fe2o3, cao + mgo, sio2

    @classmethod
    def plot(cls, ax, data, sample_names, show_legend=True, show_category_legend=True, sample_colors=None, category_colors=None, sample_markers=None, category_markers=None, n_samples=None, fids=None, sample_sizes=None):
        plot_ternary_axes(ax, labels=['Al2O3+Fe2O3', 'CaO+MgO', 'SiO2'])
        cls.draw_fields(ax)

        if sample_colors is None:
            sample_colors = plt.cm.tab10(np.linspace(0, 1, min(len(data), 10)))
        fid_to_scatter, category_artists = _scatter_grouped(ax, data, fids or [], sample_names,
                                          sample_colors, sample_markers,
                                          show_category_legend, category_colors,
                                          sample_sizes=sample_sizes)

        n_str = f' (n={n_samples})' if n_samples is not None else ''
        ax.set_title(f'{subscript_formula(cls.name)}{n_str}\n{cls.reference}', fontsize=11)

        if show_category_legend and category_colors and len(category_colors) > 0:
            ncol = legend_ncol(ax, ax.get_legend_handles_labels()[1], 8)
            ax.legend(loc='upper center', bbox_to_anchor=(0.5, -0.08), fontsize=8,
                     ncol=ncol, framealpha=0.9, borderaxespad=0.)
        return fid_to_scatter, category_artists


class Pearce1984_YNb:
    """Nb vs Y diagram for granites (Pearce et al., 1984)."""

    name = "Nb vs Y"
    reference = "Pearce et al. (1984)"
    field_name = "Pearce84_Y"
    description = 'Granite tectonic discrimination: volcanic-arc (VAG), syn-collisional (syn-COLG), within-plate (WPG) and ocean-ridge (ORG) granites. The broken line bounds ORG from anomalous ridges.'
    full_reference = 'Pearce, J.A., Harris, N.B.W., Tindle, A.G., 1984. Trace element discrimination diagrams for the tectonic interpretation of granitic rocks. Journal of Petrology 25, 956-983.'

    @classmethod
    def classify_point(cls, x, y):
        """Return tectonic field for point (x=Y ppm, y=Nb ppm)."""
        import math
        if x is None or y is None or x <= 0 or y <= 0:
            return None
        lx, ly = math.log10(x), math.log10(y)
        # V-shaped boundary: left arm (1,2000)→(50,10), right arm (50,10)→(1000,100)
        left_slope = (math.log10(10) - math.log10(2000)) / (math.log10(50) - math.log10(1))
        right_slope = (math.log10(100) - math.log10(10)) / (math.log10(1000) - math.log10(50))
        if x <= 50:
            boundary_ly = math.log10(2000) + left_slope * (lx - math.log10(1))
            if ly > boundary_ly:
                return 'WPG'
            else:
                return 'VAG + syn-COLG'
        else:
            boundary_ly = math.log10(10) + right_slope * (lx - math.log10(50))
            if ly > boundary_ly:
                return 'WPG'
            else:
                return 'ORG'

    @classmethod
    def calculate_coordinates(cls, feature, layer):
        nb = get_element_value(feature, layer, 'Nb')
        y = get_element_value(feature, layer, 'Y')
        
        if nb is not None and y is not None and nb > 0 and y > 0:
            return y, nb
        return None, None

    @classmethod
    def draw_fields(cls, ax):
        ax.plot([1, 50], [2000, 10], 'k-', linewidth=1.5)
        ax.plot([50, 40], [10, 1], 'k-', linewidth=1.5)
        ax.plot([50, 1000], [10, 100], 'k-', linewidth=1.5)
        ax.plot([30, 1000], [20, 300], 'k--', linewidth=1.5)
        
        ax.text(6, 3, 'VAG +\nsyn-COLG', fontsize=12, ha='center', va='center')
        ax.text(200, 600, 'WPG', fontsize=12, ha='center', va='center')
        ax.text(200, 7, 'ORG', fontsize=12, ha='center', va='center')

    @classmethod
    def plot(cls, ax, data, sample_names, show_legend=True, show_category_legend=True, sample_colors=None, category_colors=None, sample_markers=None, category_markers=None, n_samples=None, fids=None, sample_sizes=None):
        ax.set_xscale('log')
        ax.set_yscale('log')
        cls.draw_fields(ax)
        
        if sample_colors is None:
            sample_colors = plt.cm.tab10(np.linspace(0, 1, min(len(data), 10)))
        fid_to_scatter, category_artists = _scatter_grouped(ax, data, fids or [], sample_names,
                                          sample_colors, sample_markers,
                                          show_category_legend, category_colors,
                                          sample_sizes=sample_sizes)
        
        ax.set_xlabel('Y (ppm)', fontsize=12)
        ax.set_ylabel('Nb (ppm)', fontsize=12)
        n_str = f' (n={n_samples})' if n_samples is not None else ''
        ax.set_title(f'{subscript_formula(cls.name)}{n_str}\n{cls.reference}', fontsize=11)
        ax.set_xlim(1, 1000)
        ax.set_ylim(1, 2000)
        
        if show_category_legend and category_colors and len(category_colors) > 0:
            ncol = legend_ncol(ax, ax.get_legend_handles_labels()[1], 8)
            ax.legend(loc='upper center', bbox_to_anchor=(0.5, -0.12), fontsize=8,
                     ncol=ncol, framealpha=0.9, borderaxespad=0.)
        
        if show_legend:
            legend_text = "VAG = Volcanic arc granites\nsyn-COLG = Syn-collision granites\nWPG = Within-plate granites\nORG = Ocean ridge granites"
            ax.text(0.98, 0.02, legend_text, transform=ax.transAxes, fontsize=8,
                   verticalalignment='bottom', horizontalalignment='right',
                   bbox=dict(boxstyle='round', facecolor='wheat', alpha=0.5))
        return fid_to_scatter, category_artists


class Pearce1984_YNbRb:
    """Rb vs (Y+Nb) diagram for granites (Pearce et al., 1984)."""

    name = "Rb vs (Y+Nb)"
    reference = "Pearce et al. (1984)"
    field_name = "Pearce84Rb"
    description = 'Granite tectonic discrimination: volcanic-arc (VAG), syn-collisional (syn-COLG), within-plate (WPG) and ocean-ridge (ORG) granites.'
    full_reference = 'Pearce, J.A., Harris, N.B.W., Tindle, A.G., 1984. Trace element discrimination diagrams for the tectonic interpretation of granitic rocks. Journal of Petrology 25, 956-983.'

    @classmethod
    def classify_point(cls, x, y):
        """Return tectonic field for point (x=Y+Nb ppm, y=Rb ppm)."""
        import math
        if x is None or y is None or x <= 0 or y <= 0:
            return None
        lx, ly = math.log10(x), math.log10(y)
        # Vertical boundary at x=50
        # Left (x<50): line (1,80)→(50,300) separates VAG (below) from syn-COLG (above)
        # Right (x>50): line (50,8)→(2000,400) separates ORG (below) from WPG (above)
        if x < 50:
            vag_slope = (math.log10(300) - math.log10(80)) / (math.log10(50) - math.log10(1))
            vag_ly = math.log10(80) + vag_slope * (lx - math.log10(1))
            return 'syn-COLG' if ly > vag_ly else 'VAG'
        else:
            wpg_slope = (math.log10(400) - math.log10(8)) / (math.log10(2000) - math.log10(50))
            wpg_ly = math.log10(8) + wpg_slope * (lx - math.log10(50))
            return 'WPG' if ly > wpg_ly else 'ORG'

    @classmethod
    def calculate_coordinates(cls, feature, layer):
        y = get_element_value(feature, layer, 'Y')
        nb = get_element_value(feature, layer, 'Nb')
        rb = get_element_value(feature, layer, 'Rb')
        
        if all(v is not None and v > 0 for v in [y, nb, rb]):
            return y + nb, rb
        return None, None

    @classmethod
    def draw_fields(cls, ax):
        ax.plot([50, 50], [1, 300], 'k-', linewidth=1.5)
        ax.plot([50, 400], [300, 2000], 'k-', linewidth=1.5)
        ax.plot([1, 50], [80, 300], 'k-', linewidth=1.5)
        ax.plot([50, 2000], [8, 400], 'k-', linewidth=1.5)
        
        ax.text(8, 30, 'VAG', fontsize=12, ha='center', va='center')
        ax.text(12, 700, 'syn-COLG', fontsize=11, ha='center', va='center')
        ax.text(400, 200, 'WPG', fontsize=12, ha='center', va='center')
        ax.text(400, 20, 'ORG', fontsize=12, ha='center', va='center')

    @classmethod
    def plot(cls, ax, data, sample_names, show_legend=True, show_category_legend=True, sample_colors=None, category_colors=None, sample_markers=None, category_markers=None, n_samples=None, fids=None, sample_sizes=None):
        ax.set_xscale('log')
        ax.set_yscale('log')
        cls.draw_fields(ax)
        
        if sample_colors is None:
            sample_colors = plt.cm.tab10(np.linspace(0, 1, min(len(data), 10)))
        fid_to_scatter, category_artists = _scatter_grouped(ax, data, fids or [], sample_names,
                                          sample_colors, sample_markers,
                                          show_category_legend, category_colors,
                                          sample_sizes=sample_sizes)
        
        ax.set_xlabel('Y + Nb (ppm)', fontsize=12)
        ax.set_ylabel('Rb (ppm)', fontsize=12)
        n_str = f' (n={n_samples})' if n_samples is not None else ''
        ax.set_title(f'{subscript_formula(cls.name)}{n_str}\n{cls.reference}', fontsize=11)
        ax.set_xlim(1, 10000)
        ax.set_ylim(1, 10000)
        
        if show_category_legend and category_colors and len(category_colors) > 0:
            ncol = legend_ncol(ax, ax.get_legend_handles_labels()[1], 8)
            ax.legend(loc='upper center', bbox_to_anchor=(0.5, -0.12), fontsize=8,
                     ncol=ncol, framealpha=0.9, borderaxespad=0.)
        
        if show_legend:
            legend_text = "VAG = Volcanic arc granites\nSyn-COLG = Syn-collision granites\nWPG = Within-plate granites\nORG = Ocean ridge granites"
            ax.text(0.98, 0.02, legend_text, transform=ax.transAxes, fontsize=8,
                   verticalalignment='bottom', horizontalalignment='right',
                   bbox=dict(boxstyle='round', facecolor='wheat', alpha=0.5))
        return fid_to_scatter, category_artists


class PearceCann1973_ZrTi(PolygonDiagramMixin):
    """Ti vs Zr diagram (Pearce & Cann, 1973)."""

    name = "Ti vs Zr"
    reference = "Pearce & Cann (1973)"
    field_name = "PC1973ZrTi"
    description = 'Basalt tectonic discrimination: island-arc tholeiites (IAT), calc-alkali basalts, MORB, and their overlap.'
    full_reference = 'Pearce, J.A., Cann, J.R., 1973. Tectonic setting of basic volcanic rocks determined using trace element analyses. Earth and Planetary Science Letters 19, 290-300.'

    @classmethod
    def _get_fields(cls):
        return [
            {'name': 'MORB',
             'position': [87, 7500],
             'fontsize': 11, 'ha': 'center', 'va': 'center', 'fontweight': 'normal',
             'rotation': 0, 'color': 'k',
             'x': [110, 87.59, 69.57, 83.68, 109.68],
             'y': [9000, 9000, 7628.23, 6244.66, 8131.34]},
            {'name': 'CAB',
             'position': [93, 3500],
             'fontsize': 11, 'ha': 'center', 'va': 'center', 'fontweight': 'normal',
             'rotation': 0, 'color': 'k',
             'x': [109.68, 83.68, 79.91, 79.77, 109.96],
             'y': [8131.34, 6244.66, 5923.22, 1856.36, 1493.0]},
            {'name': 'MORB+IAT+CAB',
             'position': [60, 5500],
             'fontsize': 11, 'ha': 'center', 'va': 'center', 'fontweight': 'normal',
             'rotation': 0, 'color': 'k',
             'x': [83.68, 79.91, 43.71, 35.89, 47.76, 69.57],
             'y': [6244.66, 5923.22, 3044.28, 3812.93, 5923.22, 7628.23]},
            {'name': 'IAT',
             'position': [22, 2700],
             'fontsize': 11, 'ha': 'center', 'va': 'center', 'fontweight': 'normal',
             'rotation': 0, 'color': 'k',
             'x': [79.91, 79.77, 4.16, 18.28, 59.08, 69.57, 47.76, 35.89, 43.71, 79.91, 83.68],
             'y': [5923.22, 1856.36, 1618.78, 4330.02, 8634.46, 7628.23, 5923.22, 3812.93, 3044.28, 5923.22, 6244.66]},
        ]

    @classmethod
    def calculate_coordinates(cls, feature, layer):
        zr = get_element_value(feature, layer, 'Zr')
        ti = get_element_value(feature, layer, 'Ti')
        if zr is not None and ti is not None and zr > 0 and ti > 0:
            return zr, ti
        return None, None

    @classmethod
    def plot(cls, ax, data, sample_names, show_legend=True, show_category_legend=True, sample_colors=None, category_colors=None, sample_markers=None, category_markers=None, n_samples=None, fids=None, sample_sizes=None):
        cls.draw_fields(ax)

        if sample_colors is None:
            sample_colors = plt.cm.tab10(np.linspace(0, 1, min(len(data), 10)))
        fid_to_scatter, category_artists = _scatter_grouped(ax, data, fids or [], sample_names,
                                          sample_colors, sample_markers,
                                          show_category_legend, category_colors,
                                          sample_sizes=sample_sizes)

        ax.set_xlabel('Zr (ppm)', fontsize=12)
        ax.set_ylabel('Ti (ppm)', fontsize=12)
        n_str = f' (n={n_samples})' if n_samples is not None else ''
        ax.set_title(f'{subscript_formula(cls.name)}{n_str}\n{cls.reference}', fontsize=11)
        ax.set_xlim(0, 110)
        ax.set_ylim(0, 9000)

        if show_category_legend and category_colors and len(category_colors) > 0:
            ncol = legend_ncol(ax, ax.get_legend_handles_labels()[1], 8)
            ax.legend(loc='upper center', bbox_to_anchor=(0.5, -0.12), fontsize=8,
                     ncol=ncol, framealpha=0.9, borderaxespad=0.)

        if show_legend:
            legend_text = "IAT = Island arc tholeiites\nMORB = Mid-ocean ridge basalts\nCAB = Calc-alkaline basalts"
            ax.text(0.02, 0.98, legend_text, transform=ax.transAxes, fontsize=8,
                   verticalalignment='top', bbox=dict(boxstyle='round', facecolor='wheat', alpha=0.5))
        return fid_to_scatter, category_artists


class Wilson1989_TAS(PolygonDiagramMixin):
    """Na2O + K2O vs SiO2 Cox et al. (1979) adapted by Wilson (1989) for plutonic rocks"""

    name = "Na2O + K2O vs SiO2"
    reference = "Wilson (1989) Plutonic Rocks"
    field_name = "Wilsn89TAS"
    description = 'Total alkali vs silica classification of plutonic rocks; the curved line separates alkaline from subalkaline rocks.'
    full_reference = 'Wilson, M., 1989. Igneous Petrogenesis. Unwin Hyman, London; after Cox, K.G., Bell, J.D., Pankhurst, R.J., 1979. The Interpretation of Igneous Rocks. George Allen & Unwin, London.'
    
    @classmethod
    def _get_fields(cls):
        """Return field polygon definitions as a list of dicts with label attributes and open polygon vertices."""
        return [
            {
                'name': 'Ijolite',
                'position': [39.0, 7.0],
                'fontsize': 11, 'ha': 'center', 'va': 'center', 'fontweight': 'normal',
                'rotation': 0, 'color': 'k',
                'x': [40.02, 42.91, 38.68, 35.29, 35.29,40.02],
                'y': [9.52, 8.41, 4.22, 6.29, 6.72, 9.52]
            },
            {
                'name': 'void',
                'position': [45.5, 11.6],
                'fontsize': 11, 'ha': 'center', 'va': 'center', 'fontweight': 'normal',
                'rotation': 0, 'color': 'k',
                'x': [48.21, 50.78, 44.93, 42.91, 40.02, 48.21],
                'y': [15.0, 13.4, 9.63, 8.41, 9.52, 15.0]
            },
            {
                'name': 'Nepheline-Syenite',
                'position': [54.6, 14.0],
                'fontsize': 11, 'ha': 'center', 'va': 'center', 'fontweight': 'normal',
                'rotation': 0, 'color': 'k',
                'x': [48.21, 51.16, 51.83, 61.44, 57.23, 54.14, 50.78],
                'y': [15.0, 16.8, 16.81, 14.11, 11.42, 11.32, 13.4]
            },
            {
                'name': 'void',
                'position': [49.6, 10.9],
                'fontsize': 11, 'ha': 'center', 'va': 'center', 'fontweight': 'normal',
                'rotation': 0, 'color': 'k',
                'x': [50.78, 54.14, 49.24, 47.54, 44.93],
                'y': [13.4, 11.32, 9.32, 8.61, 9.63]
            },
            {
                'name': 'void',
                'position': [43.0, 6.6],
                'fontsize': 11, 'ha': 'center', 'va': 'center', 'fontweight': 'normal',
                'rotation': 0, 'color': 'k',
                'x': [44.93, 47.54, 45.56, 43.99, 40.71, 38.68, 42.91, 44.93, 47.54],
                'y': [9.63, 8.61, 7.15, 5.94, 3.25, 4.22, 8.41, 9.63, 8.61]
            },
            {
                'name': 'Gabbro',
                'position': [46.8, 3.8],
                'fontsize': 11, 'ha': 'center', 'va': 'center', 'fontweight': 'normal',
                'rotation': 0, 'color': 'k',
                'x': [40.71, 43.99, 51.52, 51.39, 51.33, 43.67, 40.71],
                'y': [3.25, 5.94, 5.71, 5.16, 1.66, 1.95, 3.25]
            },
            {
                'name': 'Gabbro',
                'position': [48.5, 6.5],
                'fontsize': 11, 'ha': 'center', 'va': 'center', 'fontweight': 'normal',
                'rotation': 0, 'color': 'k',
                'x': [43.99, 45.56, 52.3, 51.52],
                'y': [5.94, 7.15, 7.21, 5.71]
            },
            {
                'name': 'Syenodiorite',
                'position': [50.6, 8.2],
                'fontsize': 11, 'ha': 'center', 'va': 'center', 'fontweight': 'normal',
                'rotation': 0, 'color': 'k',
                'x': [49.24, 55.95, 52.3, 45.56, 47.54],
                'y': [9.32, 9.16, 7.21, 7.15, 8.61]
            },
            {
                'name': 'Syenite',
                'position': [55.3, 10.2],
                'fontsize': 11, 'ha': 'center', 'va': 'center', 'fontweight': 'normal',
                'rotation': 0, 'color': 'k',
                'x': [49.24, 54.14, 57.23, 61.07, 55.95],
                'y': [9.32, 11.32, 11.42, 10.06, 9.16]
            },
            {
                'name': 'Syenite',
                'position': [63.0, 11.5],
                'fontsize': 11, 'ha': 'center', 'va': 'center', 'fontweight': 'normal',
                'rotation': 0, 'color': 'k',
                'x': [61.44, 68.74, 64.47, 61.07, 57.23],
                'y': [14.11, 11.8, 8.85, 10.06, 11.42]
            },
            {
                'name': 'Syenodiorite',
                'position': [58.1, 7.8],
                'fontsize': 11, 'ha': 'center', 'va': 'center', 'fontweight': 'normal',
                'rotation': 0, 'color': 'k',
                'x': [51.52, 52.3, 55.95, 61.07, 64.47, 62.45, 54.39],
                'y': [5.71, 7.21, 9.16, 10.06, 8.85, 6.92, 5.69]
            },
            {
                'name': 'Gabbro-Diorite',
                'position': [52.9, 3.7],
                'fontsize': 11, 'ha': 'center', 'va': 'center', 'fontweight': 'normal',
                'rotation': 0, 'color': 'k',
                'x': [51.52, 54.39, 54.57, 51.33, 51.39],
                'y': [5.71, 5.69, 1.75, 1.66, 5.16]
            },
            {
                'name': 'Diorite',
                'position': [58.4, 4.5],
                'fontsize': 11, 'ha': 'center', 'va': 'center', 'fontweight': 'normal',
                'rotation': 0, 'color': 'k',
                'x': [54.39, 62.45, 62.53, 54.57],
                'y': [5.69, 6.92, 3.53, 1.75]
            },
            {
                'name': 'Granodiorite',
                'position': [65.2, 6.1],
                'fontsize': 11, 'ha': 'center', 'va': 'center', 'fontweight': 'normal',
                'rotation': 0, 'color': 'k',
                'x': [62.45, 64.47, 66.28, 69.58, 62.53],
                'y': [6.92, 8.85, 8.03, 5.55, 3.53]
            },
            {
                'name': 'Granite',
                'position': [70.0, 8.7],
                'fontsize': 11, 'ha': 'center', 'va': 'center', 'fontweight': 'normal',
                'rotation': 0, 'color': 'k',
                'x': [64.47, 68.74, 73.72, 74.76, 74.86, 73.96, 69.58, 66.28],
                'y': [8.85, 11.8, 9.72, 8.93, 7.92, 7.15, 5.55, 8.03]
            },
        ]

    @classmethod
    def calculate_coordinates(cls, feature, layer):
        na = get_element_value(feature, layer, 'Na2O')
        k = get_element_value(feature, layer, 'K2O')
        si = get_element_value(feature, layer, 'SiO2')

        if na is not None and k is not None and si is not None and na > 0 and k > 0 and si > 0:
            return si, (na + k)
        return None, None

    @classmethod
    def plot(cls, ax, data, sample_names, show_legend=True, show_category_legend=True, sample_colors=None, category_colors=None, sample_markers=None, category_markers=None, n_samples=None, fids=None, sample_sizes=None):
        cls.draw_fields(ax)

        if sample_colors is None:
            sample_colors = plt.cm.tab10(np.linspace(0, 1, min(len(data), 10)))
        fid_to_scatter, category_artists = _scatter_grouped(ax, data, fids or [], sample_names,
                                          sample_colors, sample_markers,
                                          show_category_legend, category_colors,
                                          sample_sizes=sample_sizes)

        ax.plot([43.7, 46.9, 51.4, 53.1, 58.5, 63.3, 66.3, 71.2, 74.7],
                [1.9, 3.4, 5.2, 5.7, 7.0, 7.7, 8.0, 8.3, 8.4], 'g--', linewidth=1.)  
        ax.text(58.3, 7.3, 'Alkaline', fontsize=10, ha='center', va='center', rotation=20, color='g')
        ax.text(58.6, 6.6, 'Sub-alkaline', fontsize=10, ha='center', va='center', rotation=20, color='g')    
        ax.set_xlabel(subscript_formula('SiO2 (wt%)'), fontsize=12)
        ax.set_ylabel(subscript_formula('Na2O + K2O (wt%)'), fontsize=12)
        n_str = f' (n={n_samples})' if n_samples is not None else ''
        ax.set_title(f'{subscript_formula(cls.name)}{n_str}\n{cls.reference}', fontsize=11)
        ax.set_xlim(30, 80)
        ax.set_ylim(0, 17)
        
        if show_category_legend and category_colors and len(category_colors) > 0:
            ncol = legend_ncol(ax, ax.get_legend_handles_labels()[1], 8)
            ax.legend(loc='upper center', bbox_to_anchor=(0.5, -0.12), fontsize=8,
                     ncol=ncol, framealpha=0.9, borderaxespad=0.)
        return fid_to_scatter, category_artists


class Cox1979_TAS(PolygonDiagramMixin):
    """Na2O + K2O vs SiO2 Cox et al. (1979) for volcanic rocks"""

    name = "Na2O + K2O vs SiO2"
    reference = "Cox et al. (1979) Volcanic Rocks"
    field_name = "Cox79_TAS"
    description = 'Total alkali vs silica classification of volcanic rocks; the curved line separates alkaline from subalkaline rocks.'
    full_reference = 'Cox, K.G., Bell, J.D., Pankhurst, R.J., 1979. The Interpretation of Igneous Rocks. George Allen & Unwin, London.'
    # AKA Le Bas, 1986

    @classmethod
    def _get_fields(cls):
        """Return field polygon definitions with label attributes and open polygon vertices."""
        return [
            {'name': 'Foidite',
             'position': [43, 13],
             'fontsize': 12, 'ha': 'center', 'va': 'center', 'fontweight': 'normal',
             'rotation': 0, 'color': 'k',
             'x': [41.0, 52.5, 49.0],
             'y': [7.0, 14.0, 15.5]},
            {'name': 'Picro-basalt',
             'position': [43, 2],
             'fontsize': 12, 'ha': 'center', 'va': 'center', 'fontweight': 'normal',
             'rotation': 0, 'color': 'k',
             'x': [45, 45, 41, 41],
             'y': [0, 3, 3, 0]},
            {'name': 'Basalt',
             'position': [48, 3],
             'fontsize': 12, 'ha': 'center', 'va': 'center', 'fontweight': 'normal',
             'rotation': 0, 'color': 'k',
             'x': [52, 52, 45, 45],
             'y': [0, 5, 5, 0]},
            {'name': 'Basaltic Andesite',
             'position': [54.8, 3.5],
             'fontsize': 12, 'ha': 'center', 'va': 'center', 'fontweight': 'normal',
             'rotation': 0, 'color': 'k',
             'x': [57, 57, 52, 52],
             'y': [0, 5.9, 5, 0]},
            {'name': 'Andesite',
             'position': [60, 4],
             'fontsize': 12, 'ha': 'center', 'va': 'center', 'fontweight': 'normal',
             'rotation': 0, 'color': 'k',
             'x': [63, 63, 57, 57],
             'y': [0, 7, 5.9, 0]},
            {'name': 'Dacite',
             'position': [67, 4.5],
             'fontsize': 12, 'ha': 'center', 'va': 'center', 'fontweight': 'normal',
             'rotation': 0, 'color': 'k',
             'x': [77, 69, 63, 63],
             'y': [0, 8, 7, 0]},
            {'name': 'Rhyolite',
             'position': [73, 11],
             'fontsize': 12, 'ha': 'center', 'va': 'center', 'fontweight': 'normal',
             'rotation': 0, 'color': 'k',
             'x': [80, 80, 77, 69, 69],
             'y': [13, 0, 0, 8, 13]},
            {'name': 'Tephrite-Basanite',
             'position': [43, 5.75],
             'fontsize': 12, 'ha': 'center', 'va': 'center', 'fontweight': 'normal',
             'rotation': 0, 'color': 'k',
             'x': [45, 45, 49.4, 45, 41, 41],
             'y': [3, 5, 7.3, 9.4, 7, 3]},
            {'name': 'Trachy-basalt',
             'position': [48.8, 5.75],
             'fontsize': 12, 'ha': 'center', 'va': 'center', 'fontweight': 'normal',
             'rotation': 0, 'color': 'k',
             'x': [52, 49.4, 45],
             'y': [5, 7.3, 5]},
            {'name': 'Basaltic trachy-andesite',
             'position': [52.7, 7],
             'fontsize': 12, 'ha': 'center', 'va': 'center', 'fontweight': 'normal',
             'rotation': 0, 'color': 'k',
             'x': [52, 57, 53, 49.4],
             'y': [5, 5.9, 9.3, 7.3]},
            {'name': 'Trachy-andesite',
             'position': [58, 8],
             'fontsize': 12, 'ha': 'center', 'va': 'center', 'fontweight': 'normal',
             'rotation': 0, 'color': 'k',
             'x': [57, 63, 57.6, 53],
             'y': [5.9, 7, 11.7, 9.3]},
            {'name': 'Trachyte-Trachydacite',
             'position': [65, 10],
             'fontsize': 12, 'ha': 'center', 'va': 'center', 'fontweight': 'normal',
             'rotation': 0, 'color': 'k',
             'x': [63, 57.6, 63, 69, 69],
             'y': [14.56, 11.7, 7, 8, 13]},
            {'name': 'Phono-tephrite',
             'position': [48, 9.5],
             'fontsize': 12, 'ha': 'center', 'va': 'center', 'fontweight': 'normal',
             'rotation': 0, 'color': 'k',
             'x': [49.4, 53, 48.4, 45],
             'y': [7.3, 9.3, 11.5, 9.4]},
            {'name': 'Tephri-phonolite',
             'position': [53, 12],
             'fontsize': 12, 'ha': 'center', 'va': 'center', 'fontweight': 'normal',
             'rotation': 0, 'color': 'k',
             'x': [53, 57.6, 52.5, 48.4],
             'y': [9.3, 11.7, 14, 11.5]},
            {'name': 'Phonolite',
             'position': [56.5, 14],
             'fontsize': 12, 'ha': 'center', 'va': 'center', 'fontweight': 'normal',
             'rotation': 0, 'color': 'k',
             'x': [63, 57.6, 52.5, 49],
             'y': [14.56, 11.7, 14, 15.5]},
        ]

    @classmethod
    def calculate_coordinates(cls, feature, layer):
        na = get_element_value(feature, layer, 'Na2O')
        k = get_element_value(feature, layer, 'K2O')
        si = get_element_value(feature, layer, 'SiO2')

        if na is not None and k is not None and si is not None and na > 0 and k > 0 and si > 0:
            return si, (na + k)
        return None, None

    @classmethod
    def plot(cls, ax, data, sample_names, show_legend=True, show_category_legend=True, sample_colors=None, category_colors=None, sample_markers=None, category_markers=None, n_samples=None, fids=None, sample_sizes=None):
        cls.draw_fields(ax)
        
        if sample_colors is None:
            sample_colors = plt.cm.tab10(np.linspace(0, 1, min(len(data), 10)))
        fid_to_scatter, category_artists = _scatter_grouped(ax, data, fids or [], sample_names,
                                          sample_colors, sample_markers,
                                          show_category_legend, category_colors,
                                          sample_sizes=sample_sizes)
        
        ax.set_xlabel(subscript_formula('SiO2 (wt%)'), fontsize=12)
        ax.set_ylabel(subscript_formula('Na2O + K2O (wt%)'), fontsize=12)
        n_str = f' (n={n_samples})' if n_samples is not None else ''
        ax.set_title(f'{subscript_formula(cls.name)}{n_str}\n{cls.reference}', fontsize=11)
        ax.set_xlim(40, 80)
        ax.set_ylim(0, 17)
        
        if show_category_legend and category_colors and len(category_colors) > 0:
            ncol = legend_ncol(ax, ax.get_legend_handles_labels()[1], 8)
            ax.legend(loc='upper center', bbox_to_anchor=(0.5, -0.12), fontsize=8,
                     ncol=ncol, framealpha=0.9, borderaxespad=0.)
        return fid_to_scatter, category_artists


class ApatiteGroupPlot(PolygonDiagramMixin):
    """Sr/Y vs Sum(La+Ce+Pr+Nd) apatite group classification diagram."""

    name = "Σ(La+Ce+Pr+Nd) vs Sr/Y"
    reference = "O’Sullivan et al. (2020)"
    field_name = "Ap_Class"

    @classmethod
    def _get_fields(cls):
        return [
            {'name': 'LM',
             'position': [20, 100],
             'fontsize': 11, 'ha': 'center', 'va': 'center', 'fontweight': 'bold',
             'rotation': 0, 'color': 'k',
             'x': [0.1, 0.1, 1173.095404, 1037.528416, 987.7946432, 940.4448517,
                   895.3647655, 852.4455867, 811.5837324, 772.6805851, 895.3647655,
                   772.6805851, 811.5837324, 873.6416559, 963.8290236, 963.8290236,
                   987.7946432, 1012.356168, 1012.356168, 1063.326572, 1116.863248,
                   1173.095404, 1232.158753, 1326.376036, 1393.156803, 1575.191405,
                   1825.296131, 1870.68214, 1825.296131, 1737.800829, 1614.358557,
                   1463.299868, 1359.356391, 1262.796395, 1232.158753, 1202.264435,
                   1232.158753, 1262.796395, 1294.195841, 1232.158753, 1144.634065,
                   1063.326572, 987.7946432, 895.3647655, 811.5837324, 753.9340075,
                   717.7942913, 683.3869271, 650.6288749, 634.8434844, 634.8434844, 0.1],
             'y': [1000, 0.001, 0.001, 0.005096793, 0.005827974, 0.007007391,
                   0.008712456, 0.010652514, 0.013244524, 0.016745315, 0.017603343,
                   0.021169545, 0.027671733, 0.036780239, 0.054964518, 0.062844061,
                   0.078125049, 0.10042962, 0.12074296, 0.150095781, 0.189735187,
                   0.252200216, 0.335230118, 0.430899269, 0.535651622, 0.761224447,
                   0.89975369, 1.011610511, 1.176216514, 1.462417971, 1.78814373,
                   2.377477216, 3.214279484, 4.064058961, 5.313039324, 6.605533186,
                   8.211716348, 9.708269375, 11.09952113, 12.6918476, 15.51871501,
                   19.62149623, 24.80895577, 31.89899274, 42.41221058, 52.73446513,
                   63.40643463, 81.51978588, 113.9610294, 148.9839189, 1000, 1000]},
            {'name': 'S',
             'position': [8000, 0.005],
             'fontsize': 11, 'ha': 'center', 'va': 'center', 'fontweight': 'bold',
             'rotation': 0, 'color': 'k',
             'x': [1173.095404, 1037.528416, 987.7946432, 940.4448517, 895.3647655,
                   852.4455867, 811.5837324, 772.6805851, 895.3647655, 1089.766199,
                   1393.156803, 1781.011266, 2221.604092, 2703.958364, 3456.739614,
                   4641.588834, 5789.841391, 7585.77575, 10185.91388, 12705.74105,
                   17060.82389, 20765.06684, 22908.67653, 25902.00205, 28575.90543,
                   32309.73034, 35645.11334, 37439.7839, 39324.81305, 40302.62497,
                   40302.62497, 39324.81305, 38370.72455, 37439.7839, 1173.095404],
             'y': [0.001, 0.005096793, 0.005827974, 0.007007391, 0.008712456,
                   0.010652514, 0.013244524, 0.016745315, 0.017603343, 0.019133906,
                   0.021867116, 0.025412777, 0.02953467, 0.033756607, 0.039230098,
                   0.047935735, 0.0557108, 0.06694622, 0.081802403, 0.076471676,
                   0.069124422, 0.064622753, 0.055571655, 0.044690057, 0.036547747,
                   0.027951171, 0.021738597, 0.017193906, 0.013599332, 0.010756723,
                   0.008228418, 0.006190125, 0.004656745, 0.001, 0.001]},
            {'name': 'HM',
             'position': [3000, 0.07],
             'fontsize': 11, 'ha': 'center', 'va': 'center', 'fontweight': 'bold',
             'rotation': 0, 'color': 'k',
             'x': [1825.296131, 1575.191405, 1393.156803, 1326.376036, 1232.158753,
                   1173.095404, 1116.863248, 1063.326572, 1012.356168, 1012.356168,
                   987.7946432, 963.8290236, 963.8290236, 873.6416559, 811.5837324,
                   772.6805851, 895.3647655, 1089.766199, 1393.156803, 1781.011266,
                   2221.604092, 2703.958364, 3456.739614, 4641.588834, 5789.841391,
                   7585.77575, 10185.91388, 9008.794217, 8165.823714, 6875.95987,
                   5933.805863, 4996.508915, 4207.266284, 3542.691484, 2910.717118,
                   2511.886432, 2063.795526, 1825.296131],
             'y': [0.89975369, 0.761224447, 0.535651622, 0.430899269, 0.335230118,
                   0.252200216, 0.189735187, 0.150095781, 0.12074296, 0.10042962,
                   0.078125049, 0.062844061, 0.054964518, 0.036780239, 0.027671733,
                   0.021169545, 0.017603343, 0.019133906, 0.021867116, 0.025412777,
                   0.02953467, 0.033756607, 0.039230098, 0.047935735, 0.0557108,
                   0.06694622, 0.081802403, 0.088966533, 0.101738671, 0.133040986,
                   0.159993308, 0.209219043, 0.273590244, 0.351825467, 0.460093461,
                   0.591634285, 0.773699153, 0.89975369]},
            {'name': 'IM',
             'position': [8000, 2],
             'fontsize': 11, 'ha': 'center', 'va': 'center', 'fontweight': 'bold',
             'rotation': 0, 'color': 'k',
             'x': [1294.195841, 1262.796395, 1232.158753, 1202.264435, 1232.158753,
                   1262.796395, 1359.356391, 1463.299868, 1614.358557, 1737.800829,
                   1825.296131, 1870.68214, 1825.296131, 2063.795526, 2511.886432,
                   2910.717118, 3542.691484, 4207.266284, 4996.508915, 5933.805863,
                   6875.95987, 8165.823714, 9008.794217, 10185.91388, 12705.74105,
                   17060.82389, 20765.06684, 24062.08925, 23478.30103, 22908.67653,
                   22352.87211, 22908.67653, 23478.30103, 24062.08925, 24660.39337,
                   25902.00205, 26546.05562, 27882.60417, 27882.60417, 28575.90543,
                   27882.60417, 27206.12359, 25273.57433, 23478.30103, 20765.06684,
                   18365.38343, 15848.93192, 13677.28826, 11803.20636, 9938.785858,
                   7774.39615, 6081.350013, 4641.588834, 3372.873087, 2391.479523,
                   1825.296131, 1294.195841],
             'y': [11.09952113, 9.708269375, 8.211716348, 6.605533186, 5.313039324,
                   4.064058961, 3.214279484, 2.377477216, 1.78814373, 1.462417971,
                   1.176216514, 1.011610511, 0.89975369, 0.773699153, 0.591634285,
                   0.460093461, 0.351825467, 0.273590244, 0.209219043, 0.159993308,
                   0.133040986, 0.101738671, 0.088966533, 0.081802403, 0.076471676,
                   0.069124422, 0.064622753, 0.061439958, 0.078988017, 0.101548033,
                   0.137277702, 0.179450322, 0.226852218, 0.268195143, 0.317072654,
                   0.400809662, 0.48999485, 0.629859431, 0.757257592, 0.95728758,
                   1.131850562, 1.383825127, 1.663946636, 2.06891682, 2.660301805,
                   3.30805966, 4.183192776, 5.030651615, 6.151957596, 6.691334291,
                   7.654000475, 8.466789994, 9.210766178, 9.854595167, 10.3687997,
                   10.72722211, 11.09952113]},
            {'name': 'UM',
             'position': [20000, 40],
             'fontsize': 11, 'ha': 'center', 'va': 'center', 'fontweight': 'bold',
             'rotation': 0, 'color': 'k',
             'x': [634.8434844, 634.8434844, 650.6288749, 683.3869271, 717.7942913,
                   753.9340075, 811.5837324, 895.3647655, 987.7946432, 1063.326572,
                   1144.634065, 1232.158753, 1294.195841, 1825.296131, 2391.479523,
                   3372.873087, 4641.588834, 6081.350013, 7774.39615, 9938.785858,
                   12096.69322, 14017.37418, 16243.0158, 18822.0389, 22352.87211,
                   27206.12359, 32309.73034, 37439.7839, 44463.12675, 59703.52866,
                   74473.19739, 86297.85478, 92896.63868, 100000, 105034.8291,
                   107646.5214, 110323.1533, 110323.1533, 110323.1533, 110323.1533,
                   634.8434844],
             'y': [1000, 148.9839189, 113.9610294, 81.51978588, 63.40643463,
                   52.73446513, 42.41221058, 31.89899274, 24.80895577, 19.62149623,
                   15.51871501, 12.6918476, 11.09952113, 10.72722211, 10.3687997,
                   9.854595167, 9.210766178, 8.466789994, 7.654000475, 6.691334291,
                   8.599010611, 9.995089025, 11.61782548, 13.05923015, 14.19532874,
                   15.69013451, 17.05511081, 17.92901224, 18.8468506, 21.53713244,
                   25.03040512, 30.59315326, 36.16540503, 44.95526955, 54.95592795,
                   67.18431272, 92.34859725, 114.8089533, 142.7319543, 1000, 1000]},
            {'name': 'ALK',
             'position': [200000, 3],
             'fontsize': 11, 'ha': 'center', 'va': 'center', 'fontweight': 'bold',
             'rotation': 0, 'color': 'k',
             'x': [110323.1533, 110323.1533, 110323.1533, 110323.1533, 107646.5214,
                   105034.8291, 100000, 92896.63868, 86297.85478, 74473.19739,
                   59703.52866, 44463.12675, 37439.7839, 32309.73034, 27206.12359,
                   22352.87211, 18822.0389, 16243.0158, 14017.37418, 12096.69322,
                   9938.785858, 11803.20636, 13677.28826, 15848.93192, 18365.38343,
                   20765.06684, 23478.30103, 25273.57433, 27206.12359, 27882.60417,
                   28575.90543, 27882.60417, 27882.60417, 26546.05562, 25902.00205,
                   24660.39337, 24062.08925, 23478.30103, 22908.67653, 22352.87211,
                   22908.67653, 23478.30103, 24062.08925, 20765.06684, 22908.67653,
                   25902.00205, 28575.90543, 32309.73034, 35645.11334, 37439.7839,
                   39324.81305, 40302.62497, 40302.62497, 39324.81305, 38370.72455,
                   37439.7839, 1000000, 1000000, 110323.1533],
             'y': [1000, 142.7319543, 114.8089533, 92.34859725, 67.18431272,
                   54.95592795, 44.95526955, 36.16540503, 30.59315326, 25.03040512,
                   21.53713244, 18.8468506, 17.92901224, 17.05511081, 15.69013451,
                   14.19532874, 13.05923015, 11.61782548, 9.995089025, 8.599010611,
                   6.691334291, 6.151957596, 5.030651615, 4.183192776, 3.30805966,
                   2.660301805, 2.06891682, 1.663946636, 1.383825127, 1.131850562,
                   0.95728758, 0.757257592, 0.629859431, 0.48999485, 0.400809662,
                   0.317072654, 0.268195143, 0.226852218, 0.179450322, 0.137277702,
                   0.101548033, 0.078988017, 0.061439958, 0.064622753, 0.055571655,
                   0.044690057, 0.036547747, 0.027951171, 0.021738597, 0.017193906,
                   0.013599332, 0.010756723, 0.008228418, 0.006190125, 0.004656745,
                   0.001, 0.001, 1000, 1000]},
        ]

    @classmethod
    def classify_point(cls, x, y):
        import math
        if x is None or y is None or x <= 0 or y <= 0:
            return None
        lx, ly = math.log10(x), math.log10(y)
        for f in cls._get_fields():
            log_xs = [math.log10(v) for v in f['x']] + [math.log10(f['x'][0])]
            log_ys = [math.log10(v) for v in f['y']] + [math.log10(f['y'][0])]
            if Path(list(zip(log_xs, log_ys))).contains_point((lx, ly)):
                name = f['name']
                return name if name != 'void' else ''
        return None

    @classmethod
    def calculate_coordinates(cls, feature, layer):
        la = get_element_value(feature, layer, 'La')
        ce = get_element_value(feature, layer, 'Ce')
        pr = get_element_value(feature, layer, 'Pr')
        nd = get_element_value(feature, layer, 'Nd')
        sr = get_element_value(feature, layer, 'Sr')
        y_elem = get_element_value(feature, layer, 'Y')

        lree_vals = [v for v in [la, ce, pr, nd] if v is not None and v > 0]
        if not lree_vals:
            return None, None
        sum_lree = sum(lree_vals)

        if sr is None or y_elem is None or y_elem <= 0 or sr <= 0:
            return None, None
        return sum_lree, sr / y_elem

    @classmethod
    def plot(cls, ax, data, sample_names, show_legend=True, show_category_legend=True,
             sample_colors=None, category_colors=None, sample_markers=None,
             category_markers=None, n_samples=None, fids=None, sample_sizes=None):
        ax.set_xscale('log')
        ax.set_yscale('log')
        cls.draw_fields(ax)

        if sample_colors is None:
            sample_colors = plt.cm.tab10(np.linspace(0, 1, min(len(data), 10)))
        fid_to_scatter, category_artists = _scatter_grouped(ax, data, fids or [], sample_names,
                                          sample_colors, sample_markers,
                                          show_category_legend, category_colors,
                                          sample_sizes=sample_sizes)

        ax.set_xlabel('Σ(La+Ce+Pr+Nd) (ppm)', fontsize=12)
        ax.set_ylabel('Sr/Y', fontsize=12)
        n_str = f' (n={n_samples})' if n_samples is not None else ''
        ax.set_title(f'{subscript_formula(cls.name)}{n_str}\n{cls.reference}', fontsize=11)
        ax.set_xlim(0.1, 1e6)
        ax.set_ylim(0.001, 1000)

        if show_category_legend and category_colors and len(category_colors) > 0:
            ncol = legend_ncol(ax, ax.get_legend_handles_labels()[1], 8)
            ax.legend(loc='upper center', bbox_to_anchor=(0.5, -0.12), fontsize=8,
                      ncol=ncol, framealpha=0.9, borderaxespad=0.)
        return fid_to_scatter, category_artists


# Hand-coded classification diagrams, keyed like the diagram-library records
# ("group path/title") so they are listed among the library diagrams.
DISCRIMINATION_DIAGRAMS = {
    'Rock Classification/Major Elements/TAS Plutonic (Wilson, 1989)': Wilson1989_TAS,
    'Rock Classification/Major Elements/TAS Volcanic (Cox et al, 1979)': Cox1979_TAS,
    'Rock Classification/Major Elements/Sedimentary Rocks SiO2-Al2O3+Fe2O3-CaO+MgO (Hasterok et al, 2018)':
        Hasterok2018_Sedimentary,
    'Rock Classification/Trace Elements/Volcanic Rocks Modified (Pearce, 1996)': Pearce1996_NbY_ZrTi,
    'Rock Classification/Trace Elements/Volcanic Rocks (Winchester & Floyd, 1977)': Winchester_Floyd1977_NbY_ZrTi,
    'Rock Classification/Trace Elements/Basalt Zr-Nb-Y (Meschede, 1986)': Meschede1986_Ternary,
    'Rock Classification/Trace Elements/Granite Nb vs Y (Pearce et al, 1984)': Pearce1984_YNb,
    'Rock Classification/Trace Elements/Granite Y+Nb vs Rb (Pearce et al, 1984)': Pearce1984_YNbRb,
    'Rock Classification/Trace Elements/Basalt Ti vs Zr (Pearce & Cann, 1973)': PearceCann1973_ZrTi,
}
DEFAULT_DIAGRAM = 'Rock Classification/Major Elements/TAS Plutonic (Wilson, 1989)'

# Mineral classification plots, shown in the Minerals tab's plot-type dropdown.
# Currently a single entry; more classification schemes can be added here
# without any other code changes.
MINERALS_DIAGRAMS = {
    'Apatite – Sr/Y vs ΣLREE (La+Ce+Pr+Nd) – O’Sullivan et al. (2020)': ApatiteGroupPlot,
}


# =============================================================================
# DIAGRAM LIBRARY (diagram_library.json)
# =============================================================================
# ~250 exploration, metamorphic, mineral-chemistry, molar-ratio and rock-
# classification diagrams defined as data: each axis is a formula over
# variables (an element or oxide in a given unit, or a layer field), and the
# fields are polygons/lines in plot coordinates. LibraryDiagram turns one
# record into a class with the same interface as the hand-written diagrams
# above, so plotting and "Classify Layer" work identically.

# FeO wt% per Fe2O3 wt% for the same amount of iron (0.8998).
FEO_PER_FE2O3 = (2 * (ELEMENT_MOLAR_MASS['Fe'] + ELEMENT_MOLAR_MASS['O'])
                 / (2 * ELEMENT_MOLAR_MASS['Fe'] + 3 * ELEMENT_MOLAR_MASS['O']))
_UNIT_PER_PPM = {'ppm': 1.0, 'ppb': 1000.0, 'pct': 1e-4}


@lru_cache(maxsize=256)
def _upper_field_map(field_names):
    return {name.upper(): name for name in field_names}


@lru_cache(maxsize=256)
def _total_iron_names(oxide):
    return frozenset(v.upper() for v in _total_iron_field_variants(oxide))


def _read_pct(feature, field_name):
    raw = _read_numeric_field(feature, field_name)
    return None if raw is None else _value_to_pct(raw, field_name, default_unit='pct')


def explicit_iron_pct(feature, layer, oxide):
    """FeO or Fe2O3 wt% reported on its own (ferrous or ferric iron), never
    a total-iron field (FeOT, Fe2O3*...)."""
    field = find_element_field(layer, oxide, allow_oxide_forms=False)
    if field is None or field.upper() in _total_iron_names(oxide):
        return None
    _record_field_use(f'{oxide} (ferrous/ferric)', field)
    return _read_pct(feature, field)


def total_iron_pct(feature, layer, oxide):
    """All iron expressed as `oxide` ('FeO' or 'Fe2O3') wt%, from the best
    source available: a total-iron field (FeOT, Fe2O3T... either oxide), else
    the separately reported FeO and Fe2O3 added up (or whichever of the two
    exists, taken as total), else elemental Fe."""
    as_feo = {'FeO': 1.0, 'Fe2O3': FEO_PER_FE2O3}
    for source in TOTAL_IRON_OXIDES:
        field = find_total_iron_field(layer, source)
        pct = _read_pct(feature, field) if field else None
        if pct is not None:
            _record_field_use(f'{oxide} (total iron)', field)
            return pct * as_feo[source] / as_feo[oxide]
    feo = explicit_iron_pct(feature, layer, 'FeO')
    fe2o3 = explicit_iron_pct(feature, layer, 'Fe2O3')
    if feo is not None or fe2o3 is not None:
        return ((feo or 0.0) + (fe2o3 or 0.0) * FEO_PER_FE2O3) / as_feo[oxide]
    field = find_element_field(layer, 'Fe', allow_oxide_forms=False)
    raw = _read_numeric_field(feature, field) if field else None
    if raw is None:
        return None
    _record_field_use(f'{oxide} (total iron)', field)
    return element_ppm_to_oxide_pct(oxide, _value_to_ppm(raw, field, default_unit='ppm'))


def library_element_ppm(feature, layer, element):
    """`element` in ppm from its own field or, failing that, from its oxide
    (including oxides outside OXIDE_COMPOSITION, e.g. BaO, ZrO2, CO2)."""
    if element == 'Fe':
        field = find_element_field(layer, 'Fe', allow_oxide_forms=False)
        raw = _read_numeric_field(feature, field) if field else None
        if raw is not None:
            _record_field_use('Fe', field)
            return _value_to_ppm(raw, field, default_unit='ppm')
        pct = total_iron_pct(feature, layer, 'Fe2O3')
        return None if pct is None else oxide_pct_to_element_ppm('Fe2O3', pct)
    value = get_element_ppm(feature, layer, element)
    oxide = diagram_library.EXTRA_ELEMENT_OXIDES.get(element)
    if (value is None or value < 0) and oxide:
        field = find_element_field(layer, oxide, allow_oxide_forms=False)
        pct = _read_pct(feature, field) if field else None
        if pct is not None and (value is None or pct >= 0):
            _record_field_use(element, f'{field} (as {oxide})')
            return pct * diagram_library.oxide_element_fraction(oxide) * 1e4
    return value


def library_oxide_pct(feature, layer, oxide):
    """Any oxide in wt%: plain FeO/Fe2O3 mean total iron; other oxides come
    from their own field or are calculated from the element."""
    if oxide in TOTAL_IRON_OXIDES:
        return total_iron_pct(feature, layer, oxide)
    if oxide in OXIDE_COMPOSITION:
        return get_oxide_pct(feature, layer, oxide)
    field = find_element_field(layer, oxide, allow_oxide_forms=False)
    pct = _read_pct(feature, field) if field else None
    if pct is not None:
        _record_field_use(oxide, field)
        return pct
    parsed = diagram_library.parse_oxide(oxide)
    ppm = library_element_ppm(feature, layer, parsed[0]) if parsed else None
    return None if ppm is None else ppm / 1e4 / diagram_library.oxide_element_fraction(oxide)


def library_variable_value(feature, layer, spec):
    """Value of a diagram variable: {'column': field name} read as is, or
    {'element', 'unit'} with element an element, an oxide (FeO/Fe2O3 = total
    iron, FeO*/Fe2O3* = ferrous/ferric iron), 'X-mol' (mol/kg) or another
    component such as LOI, converted to the unit (pct, ppm, ppb, mol/kg)."""
    column = spec.get('column')
    if column is not None:
        field = _upper_field_map(tuple(f.name() for f in layer.fields())).get(column.upper())
        if field is not None:
            _record_field_use(column, field)
            return _read_numeric_field(feature, field)
        match = re.match(r'^(\w+?)_(ppm|ppb|pct)$', column)
        return library_variable_value(feature, layer, {'element': match.group(1), 'unit': match.group(2)}) \
            if match else None
    element, unit = spec['element'], spec['unit']
    if element.endswith('-mol'):
        base = element[:-4]
        ppm = library_element_ppm(feature, layer, base)
        return None if ppm is None else ppm / 1000.0 / diagram_library.ATOMIC_MASS[base]
    if element in ('FeO*', 'Fe2O3*'):
        pct = explicit_iron_pct(feature, layer, element[:-1])
    elif diagram_library.parse_oxide(element):
        pct = library_oxide_pct(feature, layer, element)
    elif element in diagram_library.ATOMIC_MASS:
        ppm = library_element_ppm(feature, layer, element)
        return None if ppm is None else ppm * _UNIT_PER_PPM[unit]
    else:  # LOI and other plain components
        field = find_element_field(layer, element, allow_oxide_forms=False)
        pct = _read_pct(feature, field) if field else None
        if field:
            _record_field_use(element, field)
    return None if pct is None else pct * 1e4 * _UNIT_PER_PPM.get(unit, 1e-4)


def _library_variable_available(layer, spec):
    """Whether the layer has some field `spec` can be read from."""
    names = tuple(f.name() for f in layer.fields())
    column = spec.get('column')
    if column is not None:
        if column.upper() in _upper_field_map(names):
            return True
        match = re.match(r'^(\w+?)_(ppm|ppb|pct)$', column)
        return bool(match) and _library_variable_available(layer, {'element': match.group(1)})
    element = spec['element']
    if element.endswith('-mol'):
        element = element[:-4]
    if element in ('FeO*', 'Fe2O3*'):
        field = _find_element_field_in_names(names, element[:-1], False)
        return field is not None and field.upper() not in _total_iron_names(element[:-1])
    if element in ('Fe', 'FeO', 'Fe2O3'):
        return any(find_total_iron_field(layer, ox) for ox in TOTAL_IRON_OXIDES) or \
            any(_find_element_field_in_names(names, e, False) for e in ('Fe', 'FeO', 'Fe2O3'))
    parsed = diagram_library.parse_oxide(element)
    candidates = [element]
    if parsed:
        candidates.append(parsed[0])
    else:
        candidates += [o for o in (ELEMENT_TO_OXIDE.get(element),
                                   diagram_library.EXTRA_ELEMENT_OXIDES.get(element)) if o]
    return any(_find_element_field_in_names(names, c, False) for c in candidates)


# =============================================================================
# HARKER DIAGRAMS
# =============================================================================
# Major oxides (wt%; Fe2O3T/FeOT = total iron), Mg# and trace elements (ppm),
# each plotted in its own panel against one common X variable (SiO2 by default).
HARKER_TOTAL_IRON = {'Fe2O3T': 'Fe2O3', 'FeOT': 'FeO'}
HARKER_OXIDES = ['SiO2', 'TiO2', 'Al2O3', 'Fe2O3T', 'FeOT', 'MnO', 'MgO', 'CaO', 'Na2O', 'K2O',
                 'P2O5', 'Cr2O3', 'NiO']
_HARKER_MAJOR_ELEMENTS = {'Si', 'Ti', 'Al', 'Fe', 'Mn', 'Mg', 'Ca', 'Na', 'K', 'P'}
HARKER_VARIABLES = HARKER_OXIDES + ['Mg#'] + [
    e for e in CUSTOM_XY_ELEMENTS
    if e[0].isupper() and e not in OXIDE_COMPOSITION and e not in TOTAL_IRON_TERM_OXIDE
    and e != 'Mg#' and e not in _HARKER_MAJOR_ELEMENTS]
HARKER_DEFAULT_Y = ['TiO2', 'Al2O3', 'Fe2O3T', 'MgO', 'CaO', 'Na2O', 'K2O', 'P2O5']
# Oxides summed for the volatile-free (anhydrous) recalculation to 100%.
ANHYDROUS_OXIDES = ('SiO2', 'TiO2', 'Al2O3', 'Fe2O3T', 'MnO', 'MgO', 'CaO', 'Na2O', 'K2O', 'P2O5')
HARKER_AUTO_COLUMNS = {1: 1, 2: 2, 3: 3, 4: 2, 5: 3, 6: 3, 9: 3}  # otherwise 4


def harker_value(feature, layer, variable):
    """Value of a Harker variable as stored (negative below-LOD codes kept):
    oxide wt% (Fe2O3T/FeOT: total iron), Mg# (molar 100·Mg/(Mg+Fe), all iron
    as FeO) or element ppm, each converted from whichever form the layer has."""
    if variable in HARKER_TOTAL_IRON:
        return total_iron_pct(feature, layer, HARKER_TOTAL_IRON[variable])
    if variable in OXIDE_COMPOSITION:
        return get_oxide_pct(feature, layer, variable)
    if variable == 'Mg#':
        mgo = get_oxide_pct(feature, layer, 'MgO')
        feot = total_iron_pct(feature, layer, 'FeO')
        if mgo is None or feot is None or mgo < 0 or feot < 0 or mgo + feot <= 0:
            return None
        mg = mgo / MW_MGO
        return 100.0 * mg / (mg + feot / MW_FEO)
    return library_element_ppm(feature, layer, variable)


def harker_available(layer, variable):
    """Whether the layer has some field `variable` can be read or calculated from."""
    if variable == 'Mg#':
        return harker_available(layer, 'MgO') and harker_available(layer, 'FeOT')
    return _library_variable_available(layer, {'element': HARKER_TOTAL_IRON.get(variable, variable)})


def harker_label(variable, anhydrous=False):
    """Axis label of a Harker variable, with its unit."""
    if variable == 'Mg#':
        return 'Mg#'
    if variable in HARKER_OXIDES:
        return subscript_formula(variable) + (' (wt%, anhydrous)' if anhydrous else ' (wt%)')
    return f'{variable} (ppm)'


def _short_citation(record):
    """'Author et al, 1999' from the diagram title, else the first line of
    its reference (shortened), for the plot title."""
    match = re.search(r'\(([^()]*\d{4}[^()]*)\)\s*$', record['title'])
    if match:
        return match.group(1)
    first = record['reference'].split('\n')[0].strip()
    return first if len(first) <= 90 else first[:87].rstrip() + '...'


class LibraryDiagram:
    """Diagram defined by a diagram_library.json record (see make_library_diagram)."""

    record = {}
    bdl_as_zero = False

    @classmethod
    def _logs(cls):
        axes = cls.record['axes']
        return (False, False) if cls.record['kind'] == 'ternary' else (axes[0]['log'], axes[1]['log'])

    @classmethod
    def _to_class_space(cls, x, y):
        """Plot coordinates -> the space fields are tested in (log10 on log axes)."""
        logx, logy = cls._logs()
        if logx:
            x = math.log10(x) if x > 0 else math.nan
        if logy:
            y = math.log10(y) if y > 0 else math.nan
        return x, y

    @classmethod
    def _from_class_space(cls, x, y):
        logx, logy = cls._logs()
        return (10 ** x if logx else x), (10 ** y if logy else y)

    @classmethod
    def _compiled(cls):
        """(expressions, axis functions, classification fields), built once.
        Fields are the named, closed, visible polygons, smallest first so
        that nested or overlapping fields resolve to the most specific one."""
        cache = cls.__dict__.get('_cache')
        if cache is None:
            rec = cls.record
            compile_expression = diagram_library.compile_expression
            exprs = [(letter, compile_expression(text)[0]) for letter, text in rec['expressions']]
            axes = [compile_expression(axis['expr'])[0] for axis in rec['axes']]
            fields = []
            for poly in rec['polys']:
                if not (poly['closed'] and poly['visible'] and poly['name']) or len(poly['pts']) < 3:
                    continue
                pts = np.array([cls._to_class_space(x, y) for x, y in poly['pts']], dtype=float)
                if not np.isfinite(pts).all():
                    continue
                xs, ys = pts[:, 0], pts[:, 1]
                area = 0.5 * abs(np.dot(xs, np.roll(ys, 1)) - np.dot(ys, np.roll(xs, 1)))
                fields.append((area, poly['name'].replace('\n', ' '), Path(np.vstack([pts, pts[:1]]))))
            fields.sort(key=lambda field: field[0])
            cache = cls._cache = (exprs, axes, fields)
        return cache

    @classmethod
    def check_data_availability(cls, layer):
        """Variables with no usable field in `layer` (none reported for
        diagrams that count missing values as 0)."""
        if cls.record['nulls_as_zero']:
            return []
        names = {'FeO*': 'FeO (ferrous iron, reported apart from total iron)',
                 'Fe2O3*': 'Fe2O3 (ferric iron, reported apart from total iron)'}
        missing = []
        for spec in cls.record['variables'].values():
            label = spec.get('column') or spec['element']
            label = names.get(label, label[:-4] if label.endswith('-mol') else label)
            if label not in missing and not _library_variable_available(layer, spec):
                missing.append(label)
        return missing

    @classmethod
    def _environment(cls, feature, layer):
        rec = cls.record
        missing = 0.0 if rec['nulls_as_zero'] else math.nan
        env = {}
        for letter, spec in rec['variables'].items():
            value = library_variable_value(feature, layer, spec)
            if value is not None and value < 0:  # below detection limit, negative-coded
                value = 0.0 if cls.bdl_as_zero else None
            env[letter] = missing if value is None else value
        for letter, fn in cls._compiled()[0]:
            env[letter] = fn(env)
        return env

    @classmethod
    def calculate_coordinates(cls, feature, layer):
        """(x, y), or (a, b, c) in this module's ternary order (bottom-left,
        bottom-right, top); Nones when the point can't be calculated."""
        axes_def = cls.record['axes']
        env = cls._environment(feature, layer)
        values = []
        for fn, axis in zip(cls._compiled()[1], axes_def):
            value = fn(env)
            if not math.isfinite(value) or (axis['log'] and value <= 0):
                return (None,) * len(axes_def)
            values.append(float(value))
        if cls.record['kind'] == 'ternary':
            top, left, right = values  # the library's A, B, C axes
            if top + left + right <= 0:
                return None, None, None
            return left, right, top
        return tuple(values)

    @classmethod
    def classify_point(cls, *coords):
        if not coords or any(c is None for c in coords):
            return None
        x, y = ternary_to_cartesian(*coords) if len(coords) == 3 else coords
        point = cls._to_class_space(x, y)
        if not all(math.isfinite(v) for v in point):
            return None
        for _, name, path in cls._compiled()[2]:
            if path.contains_point(point):
                return name
        return None

    @classmethod
    def _label_position(cls, poly):
        if poly['label']:
            return poly['label']
        pts = np.array([cls._to_class_space(x, y) for x, y in poly['pts']], dtype=float)
        pts = pts[np.isfinite(pts).all(axis=1)]
        if not len(pts):
            return None
        centre = pts.mean(axis=0) if poly['closed'] else pts[len(pts) // 2]
        return cls._from_class_space(*centre)

    @classmethod
    def _draw_geometry(cls, ax, show_labels):
        rec = cls.record
        for poly in rec['polys']:
            if not poly['visible']:
                continue
            pts = np.asarray(poly['pts'], dtype=float)
            colour = tuple(c / 255.0 for c in poly['color'])
            if poly['closed']:
                pts = np.vstack([pts, pts[:1]])
                ax.fill(pts[:, 0], pts[:, 1], color=colour, alpha=0.08, linewidth=0, zorder=1)
            ax.plot(pts[:, 0], pts[:, 1], color=colour, linewidth=1.0, zorder=2)
            if show_labels and poly['name']:
                position = cls._label_position(poly)
                if position is not None:
                    ax.text(position[0], position[1], poly['name'], fontsize=8, ha='center', va='center',
                            rotation=math.degrees(poly['angle']), color=tuple(0.6 * c for c in colour), zorder=3,
                            clip_on=True)
        if show_labels:
            for label in rec['labels']:
                ax.text(label['xy'][0], label['xy'][1], label['name'], fontsize=8, ha='center',
                        va='center', rotation=math.degrees(label['angle']),
                        color=tuple(0.6 * c / 255.0 for c in label['color']), zorder=3, clip_on=True)
        for point in rec['points']:
            colour = tuple(c / 255.0 for c in point['color'])
            ax.scatter([point['xy'][0]], [point['xy'][1]], s=25, color=colour, edgecolors='black',
                       linewidths=0.5, zorder=4)
            if show_labels:
                ax.annotate(point['name'], point['xy'], xytext=(4, 4), textcoords='offset points',
                            fontsize=7, color=tuple(0.6 * c for c in colour), zorder=4)

    @classmethod
    def _set_limits(cls, ax, data):
        """Axis limits from the diagram's view (or its geometry), widened to
        show every plotted sample."""
        rec = cls.record
        xs, ys = [], []
        if rec['bounds']:
            bx, by, bw, bh = rec['bounds']
            xs += [bx, bx + bw]
            ys += [by, by + bh]
        else:
            for poly in rec['polys']:
                if poly['visible']:
                    xs += [p[0] for p in poly['pts']]
                    ys += [p[1] for p in poly['pts']]
            for item in rec['labels'] + rec['points']:
                xs.append(item['xy'][0])
                ys.append(item['xy'][1])
        for coords in data:
            if coords[0] is not None and coords[1] is not None:
                xs.append(coords[0])
                ys.append(coords[1])
        for values, log, setter in ((xs, cls._logs()[0], ax.set_xlim), (ys, cls._logs()[1], ax.set_ylim)):
            values = np.asarray(values, dtype=float)
            values = values[np.isfinite(values) & ((values > 0) if log else True)]
            if not len(values):
                continue
            if log:
                values = np.log10(values)
            low, high = values.min(), values.max()
            pad = (high - low) * 0.04 or (0.5 if log else max(abs(low) * 0.1, 1.0))
            low, high = low - pad, high + pad
            setter(*((10 ** low, 10 ** high) if log else (low, high)))

    @classmethod
    def _draw_lines(cls, ax, show_labels):
        """y = m*x + c reference lines across the current x range."""
        x0, x1 = ax.get_xlim()
        y_limits = ax.get_ylim()
        xs = np.linspace(x0, x1, 2)
        for line in cls.record['lines']:
            colour = tuple(c / 255.0 for c in line['color'])
            ax.plot(xs, line['m'] * xs + line['c'], color=colour, linewidth=1.0, linestyle='--', zorder=2)
            if show_labels and line['name']:
                x = x0 + 0.85 * (x1 - x0)
                ax.text(x, line['m'] * x + line['c'], line['name'], fontsize=8, ha='center', va='bottom',
                        color=tuple(0.6 * c for c in colour), zorder=3, clip_on=True)
        ax.set_xlim(x0, x1)
        ax.set_ylim(*y_limits)

    @classmethod
    def plot(cls, ax, data, sample_names, show_legend=True, show_category_legend=True, sample_colors=None,
             category_colors=None, sample_markers=None, category_markers=None, n_samples=None, fids=None,
             sample_sizes=None):
        rec = cls.record
        ternary = rec['kind'] == 'ternary'
        if ternary:
            top, left, right = (axis['label'] for axis in rec['axes'])
            plot_ternary_axes(ax, labels=[left, right, top])
        else:
            logx, logy = cls._logs()
            if logx:
                ax.set_xscale('log')
            if logy:
                ax.set_yscale('log')
        cls._draw_geometry(ax, show_legend)

        if sample_colors is None:
            sample_colors = plt.cm.tab10(np.linspace(0, 1, min(len(data), 10)))
        fid_to_scatter, category_artists = _scatter_grouped(ax, data, fids or [], sample_names,
                                                            sample_colors, sample_markers,
                                                            show_category_legend, category_colors,
                                                            sample_sizes=sample_sizes)
        if not ternary:
            ax.set_xlabel(subscript_formula(rec['axes'][0]['label']), fontsize=12)
            ax.set_ylabel(subscript_formula(rec['axes'][1]['label']), fontsize=12)
            cls._set_limits(ax, data)
            cls._draw_lines(ax, show_legend)
        n_str = f' (n={n_samples})' if n_samples is not None else ''
        ax.set_title(f'{subscript_formula(rec["name"])}{n_str}\n{cls.reference}', fontsize=11)

        if show_category_legend and category_colors and len(category_colors) > 0:
            ncol = legend_ncol(ax, ax.get_legend_handles_labels()[1], 8)
            ax.legend(loc='upper center', bbox_to_anchor=(0.5, -0.08 if ternary else -0.12), fontsize=8,
                      ncol=ncol, framealpha=0.9, borderaxespad=0.)
        return fid_to_scatter, category_artists


def make_library_diagram(record):
    """A LibraryDiagram subclass for one diagram_library.json record."""
    return type(f"Library_{record['field_name']}", (LibraryDiagram,), {
        'record': record,
        'name': record['name'],
        'reference': _short_citation(record),
        'full_reference': record['reference'],
        'description': '\n'.join(record['comments']),
        'field_name': record['field_name'],
    })


LIBRARY_DIAGRAMS = {record['id']: make_library_diagram(record)
                    for record in diagram_library.load_diagram_library()}

# Every diagram of the Discrimination/Classification tab by key ("group
# path/title"), and the tab's groups, both sorted alphabetically, as
# [(group title, [(diagram title, key), ...]), ...].
ALL_DIAGRAMS = {**DISCRIMINATION_DIAGRAMS, **LIBRARY_DIAGRAMS}


def _build_diagram_groups():
    groups = {}
    for key in ALL_DIAGRAMS:
        group, title = key.rsplit('/', 1)
        groups.setdefault(group.replace('/', ' / '), []).append((title, key))
    return [(group, sorted(items, key=lambda item: item[0].lower()))
            for group, items in sorted(groups.items(), key=lambda item: item[0].lower())]


DIAGRAM_GROUPS = _build_diagram_groups()


def diagram_tooltip(diagram_class):
    """Description and full reference of a diagram, for tooltips."""
    parts = []
    description = getattr(diagram_class, 'description', '')
    if description:
        parts.append(description)
    parts.append('Reference: ' + getattr(diagram_class, 'full_reference', diagram_class.reference))
    parts.append(f"Classification field: {diagram_class.field_name}")
    return '\n\n'.join(parts)


# =============================================================================
# DOCK WIDGET CLASS
# =============================================================================

class GeochemistryDockWidget(QDockWidget):
    """Dockable widget for geochemistry plotting tools."""
    
    closingPlugin = pyqtSignal()

    def __init__(self, iface, parent=None):
        super().__init__("Geochemistry Plotting Tools", parent)
        self.iface = iface
        self.current_fig = None
        self._category_controls = None
        # Area-selection tool last chosen in a plot's style panel, for new plots.
        self._plot_selection_prefs = {'tool': 'freehand', 'add': False}
        # Style template last loaded in a plot's style panel, applied to every
        # new plot for the rest of the session: {'name': ..., 'styles': {category: style}}.
        self._session_style = None
        # {layer id: (filter set by "Filter Layer to Selected", filter it replaced)}
        self._plugin_filters = {}
        # {layer id: [selection entries]}, see _record_selection().
        self._selection_history = {}
        self._selection_watched_layer = None
        self._restoring_selection = False
        self._list_driving_selection = False
        self.setAllowedAreas(LeftDockWidgetArea | RightDockWidgetArea)
        self.setup_ui()
        self.load_layers()

        # Connect to layer registry for updates
        QgsProject.instance().layersAdded.connect(self.load_layers)
        QgsProject.instance().layersRemoved.connect(self.load_layers)
        # Follow the layer selected in the QGIS Layers panel.
        self.iface.currentLayerChanged.connect(self.on_active_layer_changed)

    def closeEvent(self, event):
        """Handle close event."""
        self.closingPlugin.emit()
        event.accept()

    def showEvent(self, event):
        super().showEvent(event)
        # (Re)opening the plugin starts from the layer selected in the QGIS
        # Layers panel, as on its first opening, not the one used last time.
        self.on_active_layer_changed(self.iface.activeLayer())
        self._schedule_splitter_fit()

    def _schedule_splitter_fit(self, *_args):
        """Fit the main splitter after a change to the groups' heights
        (deferred, and coalesced if several changes arrive together)."""
        self._fit_repeats = 0
        self._queue_splitter_fit(0)

    def _queue_splitter_fit(self, delay_ms):
        if getattr(self, '_fit_pending', True):
            return
        self._fit_pending = True
        QTimer.singleShot(delay_ms, self._fit_main_splitter)

    def _content_height(self, widget):
        """Height `widget` needs to show its current content.

        QTabWidget.sizeHint() can report the height of its tallest tab rather
        than the visible one, so for tab widgets (also when nested one level
        inside a page, as for Custom XY's sub-tabs) this measures the current
        page directly instead. Collapsed sections need just their header.
        """
        if isinstance(widget, _CollapsibleSection):
            header = widget._header.sizeHint().height() + 2
            if not widget.is_expanded():
                return header
            return header + 2 + self._content_height(widget._content)
        if isinstance(widget, QTabWidget):
            page = widget.currentWidget()
            frame = 8  # tab-pane frame and margins
            return widget.tabBar().sizeHint().height() + frame + (
                self._content_height(page) if page is not None else 0)
        nested = [child for child in widget.children() if isinstance(child, QTabWidget)]
        if nested:
            other = max(widget.sizeHint().height() - nested[0].sizeHint().height(), 0)
            return other + self._content_height(nested[0])
        return widget.sizeHint().height()

    def _fit_main_splitter(self):
        """Size the Layer Selection / Plot Options / Samples groups to use the
        available height well.

        Each expanded group gets the height its contents need and each
        collapsed group just its header. If that is more than is available,
        the Samples group gives up height first (down to a usable size), then
        the Plot Options tab (which scrolls), then Samples further, then Layer
        Selection. Any spare height goes to the Samples list (or, if Samples
        is collapsed, to the Plot Options).
        """
        self._fit_pending = False
        splitter = getattr(self, 'main_splitter', None)
        if splitter is None or splitter.height() <= 0:
            return
        available = splitter.height() - splitter.handleWidth() * (splitter.count() - 1)
        pad = 6  # pane frame/scrollbar slack
        sections = self._main_sections
        wants = [self._content_height(section) + pad for section in sections]
        expanded = [section.is_expanded() for section in sections]

        alloc = list(wants)
        excess = sum(alloc) - available
        for index, floor in ((2, 170), (1, 120), (2, 60), (0, 60)):
            if excess <= 0:
                break
            if not expanded[index]:
                continue
            take = min(excess, max(alloc[index] - min(floor, wants[index]), 0))
            alloc[index] -= take
            excess -= take
        if excess < 0:
            spare = -excess
            target = next((i for i in (2, 1, 0) if expanded[i]), 2)
            alloc[target] += spare
        splitter.setSizes(alloc)

        # Qt can still be re-laying-out nested widgets right after a change, so
        # the heights measured above may be stale. Always measure once more
        # shortly after, then keep going only while successive passes disagree
        # (bounded, so it can't loop).
        key = (tuple(wants), tuple(expanded), available)
        first_pass = self._fit_repeats == 0
        changed = key != self._fit_key
        self._fit_key = key
        if (first_pass or changed) and self._fit_repeats < 3:
            self._fit_repeats += 1
            self._queue_splitter_fit(30)

    def _add_section(self, parent_layout, title, body, expanded=True):
        """Add `body` to `parent_layout` as a collapsible, drag-resizable section."""
        section = _CollapsibleSection(title, body, expanded=expanded, resizable=True)
        parent_layout.addWidget(section)
        return section

    def _loose_section(self, parent_layout, title, expanded=True):
        """Add a new collapsible section to `parent_layout` and return the
        QVBoxLayout inside it, for controls that don't live in a QGroupBox."""
        body = QWidget()
        body_layout = QVBoxLayout(body)
        body_layout.setContentsMargins(4, 2, 4, 2)
        body_layout.setSpacing(3)
        self._add_section(parent_layout, title, body, expanded)
        return body_layout

    def _group_section(self, parent_layout, group, expanded=True):
        """Turn an existing QGroupBox into a collapsible section: the group's
        title moves to the section header so it isn't shown twice."""
        title = group.title()
        group.setTitle('')
        return self._add_section(parent_layout, title, group, expanded)

    def _label_row(self, label_text, *controls, spacing=20, trailing_stretch=False, expand_index=-1):
        """Build a QHBoxLayout: a label sized to its own text, a fixed
        `spacing`-px gap, then `controls` in order.

        The control at `expand_index` (default: the last one) is given an
        Expanding size policy and all the layout stretch, so it grows to
        fill the row's remaining width instead of leaving a gap between it
        and the label, or leaving it stranded away from the label. Other
        controls keep their natural content-sized width. Pass
        `trailing_stretch=True` instead for rows of same-sized controls
        (e.g. checkboxes) that should hug the label with unused space left
        at the row's right edge.
        """
        row = QHBoxLayout()
        row.setSpacing(spacing)
        label = QLabel(label_text)
        label.setSizePolicy(QSizePolicy_Fixed, QSizePolicy_Fixed)
        row.addWidget(label, 0)
        if expand_index < 0:
            expand_index = len(controls) + expand_index
        for i, control in enumerate(controls):
            if not trailing_stretch and i == expand_index:
                control.setSizePolicy(QSizePolicy_Expanding, QSizePolicy_Fixed)
                row.addWidget(control, 1)
            else:
                control.setSizePolicy(QSizePolicy_Minimum, QSizePolicy_Fixed)
                row.addWidget(control, 0)
        if trailing_stretch:
            row.addStretch()
        return row

    def _checkbox_row(self, *checkboxes, spacing=12):
        """Build a QHBoxLayout that packs `checkboxes` tightly on the left
        (each already carries its own text as a label), leaving unused
        space at the row's right edge instead of spreading them out."""
        row = QHBoxLayout()
        row.setSpacing(spacing)
        for checkbox in checkboxes:
            checkbox.setSizePolicy(QSizePolicy_Fixed, QSizePolicy_Fixed)
            row.addWidget(checkbox, 0)
        row.addStretch()
        return row

    def _add_num_denom_lists(self, group):
        """Build the even-width Num and Denom tick lists of a custom plot axis
        in `group`, each with its ⋮ menu. Returns (num_combo, denom_combo)."""
        grid = QGridLayout(group)
        grid.setHorizontalSpacing(8)
        grid.setVerticalSpacing(3)
        combos = []
        for offset, (label, exclusive_item, items) in enumerate((
                ("Num:", None, CUSTOM_XY_ELEMENTS[1:]),
                ("Denom:", '1 (none)', CUSTOM_XY_ELEMENTS))):
            column = offset * 3
            text = QLabel(label)
            text.setSizePolicy(QSizePolicy_Fixed, QSizePolicy_Fixed)
            grid.addWidget(text, 0, column)
            combo = _CheckableComboBox(exclusive_item=exclusive_item)
            combo.addItems(items)
            # Width independent of the content, so both stay even.
            combo.setSizeAdjustPolicy(QComboBox_AdjustToMinimumContents)
            combo.setMinimumContentsLength(6)
            combo.setSizePolicy(QSizePolicy_Expanding, QSizePolicy_Fixed)
            grid.addWidget(combo, 0, column + 1)
            grid.setColumnStretch(column + 1, 1)
            grid.addWidget(self._tick_list_menu_button(combo), 0, column + 2)
            combos.append(combo)
        return combos

    def _tick_list_menu_button(self, combo):
        """A ⋮ button clearing a tick list, or saving/applying its entries."""
        button = QToolButton()
        button.setText('⋮')
        button.setToolTip("Clear the ticked entries, or save them for later use")
        button.setPopupMode(QToolButton_InstantPopup)
        menu = QMenu(button)
        menu.aboutToShow.connect(lambda: self._fill_tick_list_menu(menu, combo))
        button.setMenu(menu)
        return button

    def _fill_tick_list_menu(self, menu, combo):
        """Rebuild a tick list's ⋮ menu, as saved selections are shared by all lists."""
        menu.clear()
        menu.addAction("Clear").triggered.connect(lambda _checked=False: combo.set_checked_items([]))
        menu.addAction("Save ticked entries as…").triggered.connect(
            lambda _checked=False: self._save_field_preset(combo))
        presets = self._load_field_presets()
        if not presets:
            return
        menu.addSeparator()
        for name, terms in presets.items():
            action = menu.addAction(f"{name}: {_CheckableComboBox.SEPARATOR.join(terms)}")
            action.triggered.connect(
                lambda _checked=False, terms=terms: self._apply_field_preset(combo, terms))
        delete_menu = menu.addMenu("Delete")
        for name in presets:
            delete_menu.addAction(name).triggered.connect(
                lambda _checked=False, name=name: self._delete_field_preset(name))

    # Saved Num/Denom selections: {name: [entries]}, in the QGIS user settings
    # so they are available in every project.
    FIELD_PRESETS_KEY = 'geochem_plotting/field_presets'

    def _load_field_presets(self):
        try:
            presets = json.loads(QgsSettings().value(self.FIELD_PRESETS_KEY, '{}'))
        except (TypeError, ValueError):
            return {}
        return presets if isinstance(presets, dict) else {}

    def _store_field_presets(self, presets):
        QgsSettings().setValue(self.FIELD_PRESETS_KEY, json.dumps(presets))

    def _save_field_preset(self, combo):
        terms = [term for term in combo.checked_items() if term != '1 (none)']
        if not terms:
            QMessageBox.warning(self, "Warning", "Please tick at least one entry first.")
            return
        name, ok = QInputDialog.getText(
            self, "Save selection", f"Name for {_CheckableComboBox.SEPARATOR.join(terms)}:")
        name = str(name).strip()
        if ok and name:
            presets = self._load_field_presets()
            presets[name] = terms
            self._store_field_presets(presets)

    def _delete_field_preset(self, name):
        presets = self._load_field_presets()
        presets.pop(name, None)
        self._store_field_presets(presets)

    def _apply_field_preset(self, combo, terms):
        """Tick a saved selection's entries, reporting any not offered by the
        list (e.g. layer fields missing from the current layer)."""
        offered = {combo.itemText(i) for i in range(combo.count())}
        combo.set_checked_items([term for term in terms if term in offered])
        missing = [term for term in terms if term not in offered]
        if missing:
            self.iface.messageBar().pushWarning(
                "Geochemistry Plotting Tools",
                f"Not available in this list, so not ticked: {', '.join(missing)}")

    def _sum_fields_hint(self, lists='a Num or Denom list'):
        """Note under tick lists (custom plots' Num/Denom, bubble "Size by")
        explaining how ticked entries are added together."""
        hint = QLabel(
            f"Tick several entries in {lists} to add them together "
            "(e.g. Na2O + K2O). Built-in elements (ppm) and oxides (wt%) are converted "
            "to a common unit automatically. For layer fields, only ppm/ppb/wt% suffixes "
            "in field names can be converted, so make sure fields added together are "
            "concentrations reported in the same unit.")
        hint.setWordWrap(True)
        hint.setStyleSheet("color: gray; font-style: italic;")
        return hint

    def _create_bubble_size_group(self, prefix, field_items, editable=False):
        """Build a reusable 'Bubble Size (optional)' control group.

        Widgets are stored as self.<prefix>_bubble_field_combo,
        self.<prefix>_bubble_scale_combo, self.<prefix>_bubble_min_size_spin,
        self.<prefix>_bubble_max_size_spin and self.<prefix>_bubble_range_label,
        so each plot tab keeps an independent set of bubble-size controls.
        Returns the QGroupBox to add to the tab's layout.

        "Size by" is a tick list: several ticked entries are added together.
        `editable=True` tabs (whose list used to accept a typed field name)
        also list the layer's own numeric fields, after the built-in ones
        (see refresh_bubble_field_lists).
        """
        group = QGroupBox("Bubble Size (optional)")
        grid = QGridLayout(group)
        grid.setHorizontalSpacing(20)
        grid.setVerticalSpacing(3)

        size_by_label = QLabel("Size by:")
        size_by_label.setSizePolicy(QSizePolicy_Fixed, QSizePolicy_Fixed)
        grid.addWidget(size_by_label, 0, 0)
        field_combo = _CheckableComboBox(exclusive_item='1 (none)')
        field_combo.addItems(field_items)
        field_combo.setSizePolicy(QSizePolicy_Expanding, QSizePolicy_Fixed)
        grid.addWidget(field_combo, 0, 1, 1, 3)
        setattr(self, f'{prefix}_bubble_field_combo', field_combo)
        if editable:
            self._bubble_lists_with_layer_fields = getattr(
                self, '_bubble_lists_with_layer_fields', {})
            self._bubble_lists_with_layer_fields[prefix] = list(field_items)

        scaling_label = QLabel("Scaling:")
        scaling_label.setSizePolicy(QSizePolicy_Fixed, QSizePolicy_Fixed)
        grid.addWidget(scaling_label, 1, 0)
        scale_combo = QComboBox()
        scale_combo.addItems(["Linear", "Log10", "Exponential"])
        scale_combo.setSizePolicy(QSizePolicy_Expanding, QSizePolicy_Fixed)
        grid.addWidget(scale_combo, 1, 1, 1, 3)
        setattr(self, f'{prefix}_bubble_scale_combo', scale_combo)

        min_label = QLabel("Min size:")
        min_label.setSizePolicy(QSizePolicy_Fixed, QSizePolicy_Fixed)
        grid.addWidget(min_label, 2, 0)
        min_spin = QDoubleSpinBox()
        min_spin.setRange(1.0, 5000.0)
        min_spin.setDecimals(0)
        min_spin.setSingleStep(10.0)
        min_spin.setValue(20.0)
        min_spin.setToolTip("Symbol area (pt²) for the smallest value in the data.")
        grid.addWidget(min_spin, 2, 1)
        setattr(self, f'{prefix}_bubble_min_size_spin', min_spin)

        max_label = QLabel("Max size:")
        max_label.setSizePolicy(QSizePolicy_Fixed, QSizePolicy_Fixed)
        grid.addWidget(max_label, 2, 2)
        max_spin = QDoubleSpinBox()
        max_spin.setRange(1.0, 5000.0)
        max_spin.setDecimals(0)
        max_spin.setSingleStep(10.0)
        max_spin.setValue(400.0)
        max_spin.setToolTip("Symbol area (pt²) for the largest value in the data.")
        grid.addWidget(max_spin, 2, 3)
        setattr(self, f'{prefix}_bubble_max_size_spin', max_spin)

        range_label = QLabel("Data range: (select a field to enable bubble sizing)")
        range_label.setWordWrap(True)
        range_label.setStyleSheet("color: gray; font-style: italic;")
        grid.addWidget(range_label, 3, 0, 1, 4)
        setattr(self, f'{prefix}_bubble_range_label', range_label)

        grid.addWidget(self._sum_fields_hint('the "Size by" list'), 4, 0, 1, 4)

        return group

    def refresh_bubble_field_lists(self):
        """On tabs whose "Size by" list used to accept a typed field name,
        offer the layer's numeric fields after the built-in entries."""
        extra_fields = self.get_numeric_field_names()
        for prefix, base_items in getattr(self, '_bubble_lists_with_layer_fields', {}).items():
            self._repopulate_combo(
                getattr(self, f'{prefix}_bubble_field_combo'),
                base_items + [f for f in extra_fields if f not in base_items])

    def _bubble_terms(self, prefix):
        """The ticked "Size by" entries of a tab ([] when bubble sizing is off)."""
        terms = getattr(self, f'{prefix}_bubble_field_combo').checked_items()
        return [] if terms in ([], ['1 (none)']) else terms

    def _bubble_value(self, feature, layer, prefix, transform=None, raw_fields=False):
        """Bubble-size value of a feature: the ticked "Size by" entries added
        together, converted to a common unit (see custom_sum_plan).
        `raw_fields=True` reads the entries as plain layer fields (Petrophysics)."""
        terms = self._bubble_terms(prefix)
        if not terms:
            return None
        factors, _unit, _problem = self._bubble_plan(layer, prefix)
        if not raw_fields:
            return custom_sum_value(feature, layer, terms, factors, transform=transform)
        total = 0.0
        for term in terms:
            try:
                value = feature[term]
                value = float(value) if value is not None and value != NULL else None
            except (KeyError, ValueError, TypeError):
                value = None
            if value is None:
                return None
            total += value * factors.get(term, 1.0)
        return total

    def _bubble_plan(self, layer, prefix):
        """custom_sum_plan() for a tab's ticked "Size by" entries (cached per plot)."""
        terms = tuple(self._bubble_terms(prefix))
        cache = getattr(self, '_bubble_plan_cache', None)
        if cache is None:
            cache = self._bubble_plan_cache = {}
        key = (layer.id(), prefix, terms)
        if key not in cache:
            cache[key] = custom_sum_plan(layer, list(terms))
        return cache[key]

    def _bubble_label(self, layer, prefix):
        """Legend title for the bubble sizes: the field (with its unit), or
        the sum of ticked entries with their common unit."""
        terms = self._bubble_terms(prefix)
        if len(terms) == 1:
            return self._field_display_label(terms[0])
        return ' + '.join(terms) + self._bubble_plan(layer, prefix)[1]

    def _confirm_bubble_units(self, layer, prefix):
        """Warn, before plotting, when the ticked "Size by" entries can't be
        brought to a common unit. Returns False if the user cancels."""
        if prefix is None or len(self._bubble_terms(prefix)) < 2:
            return True
        _factors, _unit, problem = self._bubble_plan(layer, prefix)
        if not problem:
            return True
        reply = QMessageBox.warning(
            self, "Adding fields with different units",
            "Some ticked \"Size by\" entries are added together although their units could "
            f"not be brought to a common unit:\n\n{' + '.join(self._bubble_terms(prefix))}: "
            f"{problem}\n\nMake sure that fields added together are concentrations reported "
            "in the same unit. Plot anyway?",
            QMessageBox_Ok | QMessageBox_Cancel, QMessageBox_Cancel)
        return reply == QMessageBox_Ok

    def _read_bubble_controls(self, prefix):
        """Return (size_field, bubble_active, min_size, max_size, method) for a
        tab's bubble-size controls created by _create_bubble_size_group().
        `size_field` is the ticked entries joined by ' + ' (for labels); use
        _bubble_value() to read a feature's value."""
        size_field = getattr(self, f'{prefix}_bubble_field_combo').currentText().strip()
        bubble_active = bool(self._bubble_terms(prefix))
        min_size = getattr(self, f'{prefix}_bubble_min_size_spin').value()
        max_size = getattr(self, f'{prefix}_bubble_max_size_spin').value()
        method = BUBBLE_SCALE_METHODS.get(getattr(self, f'{prefix}_bubble_scale_combo').currentText(), 'linear')
        return size_field, bubble_active, min_size, max_size, method

    def _compute_bubble_range(self, prefix, size_data, valid_mask, method):
        """Compute (vmin, vmax) from size_data at positions where valid_mask is
        True, update the tab's range label, and return (vmin, vmax, active)."""
        range_label = getattr(self, f'{prefix}_bubble_range_label')
        values = [v for v, valid in zip(size_data, valid_mask)
                 if valid and v is not None and (method != 'log10' or v > 0)]
        if not values:
            range_label.setText("Data range: (no usable values for the selected field)")
            range_label.setStyleSheet("color: gray; font-style: italic;")
            return None, None, False
        vmin, vmax = min(values), max(values)
        min_size = getattr(self, f'{prefix}_bubble_min_size_spin').value()
        max_size = getattr(self, f'{prefix}_bubble_max_size_spin').value()
        method_label = getattr(self, f'{prefix}_bubble_scale_combo').currentText()
        range_label.setText(
            f"Data range: {vmin:.4g} – {vmax:.4g}  →  size {min_size:.0f} – {max_size:.0f} pt² ({method_label})")
        range_label.setStyleSheet("color: black;")
        # Remembered for the plot's "Apply to layer…" (data-defined size).
        self._last_bubble_info = {
            'prefix': prefix, 'size_field': self._read_bubble_controls(prefix)[0],
            'vmin': vmin, 'vmax': vmax, 'min_size': min_size, 'max_size': max_size, 'method': method,
        }
        return vmin, vmax, True

    def _resize_tab_widget_to_current(self, index, tab_widget=None):
        """Shrink `tab_widget` (self.tab_widget by default) to the height of
        its currently visible tab.

        QTabWidget otherwise sizes itself to fit the tallest tab, so every
        other (shorter) tab shows a block of empty space below its content.
        Giving hidden pages an Ignored size policy excludes them from the
        stacked widget's size hint, leaving only the current page's height.
        """
        tab_widget = tab_widget or self.tab_widget
        for i in range(tab_widget.count()):
            page = tab_widget.widget(i)
            if page is None:
                continue
            if i == index:
                page.setSizePolicy(QSizePolicy_Preferred, QSizePolicy_Preferred)
            else:
                page.setSizePolicy(QSizePolicy_Ignored, QSizePolicy_Ignored)
        tab_widget.adjustSize()

    def setup_ui(self):
        """Setup the user interface."""
        # Main widget with scroll area
        main_widget = QWidget()
        main_layout = QVBoxLayout(main_widget)
        main_layout.setContentsMargins(5, 5, 5, 5)
        main_layout.setSpacing(5)

        # Layer selection
        layer_group = QGroupBox("Layer Selection")
        layer_layout = QVBoxLayout(layer_group)
        layer_layout.setSpacing(3)

        self.layer_combo = QComboBox()
        self.layer_combo.currentIndexChanged.connect(self.on_layer_changed)
        layer_layout.addLayout(self._label_row("Layer:", self.layer_combo))

        self.id_field_combo = QComboBox()
        # Long aliases mustn't widen the whole panel (the list itself opens
        # wide enough, see fit_popup_width).
        self.id_field_combo.setSizeAdjustPolicy(QComboBox_AdjustToMinimumContents)
        self.id_field_combo.setMinimumContentsLength(12)
        self.id_field_combo.currentIndexChanged.connect(self.on_id_field_changed)
        layer_layout.addLayout(self._label_row("Category:", self.id_field_combo))

        # Opt-in: take category colours/markers/sizes/labels from the layer's
        # Categorized renderer. Enabled only when that renderer classifies
        # on the selected Category field (see _update_layer_symbology_option).
        self.use_layer_symbology = QCheckBox("Use layer symbology")
        self.use_layer_symbology.setChecked(False)
        self.use_layer_symbology.setEnabled(False)
        layer_layout.addWidget(self.use_layer_symbology)
        self._symbology_watched_layer = None

        # Optional: colour the symbols by a numeric field with a continuous
        # colour ramp, whether a Category is chosen or not. Categories then
        # keep their symbol shapes, sizes and visibility.
        self.colour_by_combo = QComboBox()
        self.colour_by_combo.setSizeAdjustPolicy(QComboBox_AdjustToMinimumContents)
        self.colour_by_combo.setMinimumContentsLength(12)
        self.colour_by_combo.setToolTip(
            "Colour every plotted sample by this numeric field with a continuous colour ramp "
            "(shown as a colour bar). Samples without a value are grey.")
        layer_layout.addLayout(self._label_row("Colour by:", self.colour_by_combo))
        self.colour_ramp_combo = QComboBox()
        self.colour_ramp_combo.setSizeAdjustPolicy(QComboBox_AdjustToMinimumContents)
        self.colour_ramp_combo.setMinimumContentsLength(8)
        if MATPLOTLIB_AVAILABLE:
            populate_ramp_combo(self.colour_ramp_combo, 'viridis')
        self.colour_ramp_reverse = QCheckBox("Reverse")
        self.colour_ramp_log = QCheckBox("Log")
        self.colour_ramp_log.setToolTip("Logarithmic colour scale (values <= 0 are grey).")
        layer_layout.addLayout(self._label_row(
            "Colour ramp:", self.colour_ramp_combo, self.colour_ramp_reverse, self.colour_ramp_log,
            expand_index=0))
        self.colour_by_combo.currentIndexChanged.connect(self._sync_colour_by_widgets)
        self._sync_colour_by_widgets()

        self.label_field_combo = QComboBox()
        self.label_field_combo.setSizeAdjustPolicy(QComboBox_AdjustToMinimumContents)
        self.label_field_combo.setMinimumContentsLength(12)
        self.discrim_label = QCheckBox()
        self.discrim_label.setChecked(False)
        self.discrim_label.setToolTip("Label selected points using this field")
        layer_layout.addLayout(
            self._label_row("Add label:", self.label_field_combo, self.discrim_label, expand_index=0))

        # Kept for the session: added above the title of every new plot.
        self.title_prefix_edit = QLineEdit()
        self.title_prefix_edit.setPlaceholderText("Optional header added above every plot title")
        self.title_prefix_edit.setClearButtonEnabled(True)
        self.title_prefix_edit.setToolTip(
            "Text added above the title of every plot generated from now on "
            "(e.g. a project or area name). Type \\n to start a new line. "
            "It is kept until QGIS is closed.")
        layer_layout.addLayout(self._label_row("Title prefix:", self.title_prefix_edit))

        # Style template loaded from a plot's style panel, applied to new plots.
        self.session_style_label = QLabel()
        self.session_style_label.setWordWrap(True)
        self.session_style_clear = QToolButton()
        self.session_style_clear.setText("✕")
        self.session_style_clear.setAutoRaise(True)
        self.session_style_clear.setToolTip(
            "Stop applying this style template to new plots (they use the default palette again)")
        self.session_style_clear.clicked.connect(lambda: self._set_session_style(None))
        self.session_style_row = QWidget()
        session_style_layout = QHBoxLayout(self.session_style_row)
        session_style_layout.setContentsMargins(0, 0, 0, 0)
        session_style_layout.addWidget(self.session_style_label, 1)
        session_style_layout.addWidget(self.session_style_clear)
        layer_layout.addWidget(self.session_style_row)
        self._set_session_style(self._session_style)

        layer_container = QWidget()
        layer_container_layout = QVBoxLayout(layer_container)
        layer_container_layout.setContentsMargins(0, 0, 0, 0)
        layer_container_layout.setSpacing(5)
        layer_container_layout.addWidget(layer_group)

        style_hint = QLabel(
            "Category colours, markers and visibility can be edited from the "
            "“Style…” panel that opens alongside each generated plot."
        )
        style_hint.setWordWrap(True)
        style_hint.setStyleSheet("color: gray; font-style: italic;")
        layer_container_layout.addWidget(style_hint)

        # Tabs
        self.tab_widget = QTabWidget()

        # Tab 1: Spider Diagram
        spider_tab = QWidget()
        spider_layout = QVBoxLayout(spider_tab)
        spider_layout.setSpacing(5)

        spider_setup_layout = self._loose_section(spider_layout, "Normalization and Elements")
        self.norm_combo = QComboBox()
        self.norm_combo.setSizeAdjustPolicy(QComboBox_AdjustToMinimumContents)
        self.norm_combo.setMinimumContentsLength(16)
        add_combo_header(self.norm_combo, "Common normalisations")
        for norm_name, norm_values in NORMALIZATION_OPTIONS:
            self.norm_combo.addItem(norm_name, norm_values)
        group = None
        for record in diagram_library.load_spider_library():
            if record['group'] != group:
                group = record['group']
                add_combo_header(self.norm_combo, group)
            self.norm_combo.addItem(record['name'], record['values'])
            index = self.norm_combo.count() - 1
            self.norm_combo.setItemData(index, record['order'], SPIDER_ORDER_ROLE)
            self.norm_combo.setItemData(index, '\n'.join(
                [f"Elements: {' '.join(record['order'])}", *record['comments'],
                 f"Reference: {record['reference']}"]), Qt_ToolTipRole)
        self.norm_combo.setCurrentIndex(1)
        fit_popup_width(self.norm_combo)
        spider_setup_layout.addLayout(self._label_row("Normalize:", self.norm_combo))

        self.order_combo = QComboBox()
        self.order_combo.addItems(["REE Only (La-Lu)", "Extended (Ba-Yb)", "Extended Alt (Cs-Lu)",
                                   "As listed in the normalisation"])
        self.order_combo.setItemData(3, "The normalisation's own elements, in its own order\n"
                                        "(e.g. PGE, transition metals or a reference material).",
                                     Qt_ToolTipRole)
        spider_setup_layout.addLayout(self._label_row("Elements:", self.order_combo))
        # Library normalisations (PGE, transition metals, reference materials...)
        # rarely cover the standard element lists: show their own elements.
        self.norm_combo.currentIndexChanged.connect(
            lambda _: self.norm_combo.currentData(SPIDER_ORDER_ROLE) and self.order_combo.setCurrentIndex(3))

        spider_display_layout = self._loose_section(spider_layout, "Display")
        self.spider_legend = QCheckBox("Legend")
        self.spider_legend.setChecked(True)
        self.spider_markers = QCheckBox("Markers")
        self.spider_markers.setChecked(True)
        spider_display_layout.addLayout(self._checkbox_row(self.spider_legend, self.spider_markers))

        spider_lambda_layout = self._loose_section(spider_layout, "REE Shape Coefficients")
        lambda_btn = QPushButton("Add λ0-λ4 to Layer (selected samples)")
        lambda_btn.setToolTip(
            "Fit each selected sample's REE pattern to the orthogonal polynomials of\n"
            "O'Neill (2016, J. Petrology 57, 1463-1508) and write the shape coefficients\n"
            f"to the layer fields {', '.join(ree_lambdas.FIELD_NAMES)}:\n"
            "λ0 = average ln([REE]/[REE]CI), λ1 = slope, λ2 = curvature,\n"
            "λ3 = sigmoidal term, λ4 = W-shaped term.\n\n"
            "Uses the paper's own reference data (CI chondrite abundances and\n"
            "Shannon ionic radii, Table 1; orthogonal polynomials, Table 2), whatever\n"
            "normalisation is chosen above. Eu is excluded from the fit. A sample needs at\n"
            f"least {ree_lambdas.MIN_FIT_ELEMENTS} REE (Eu excluded), including one of La-Nd and "
            "one of Er-Lu;\notherwise its fields are left empty.")
        lambda_btn.clicked.connect(self.add_ree_lambda_fields)
        spider_lambda_layout.addWidget(lambda_btn)

        self._group_section(spider_layout, self._create_bubble_size_group('spider', CUSTOM_XY_ELEMENTS, editable=True))
        spider_layout.addStretch()

        self.tab_widget.addTab(spider_tab, "Spider")

        # Tab 2: Discrimination Diagrams
        discrim_tab = QWidget()
        discrim_layout = QVBoxLayout(discrim_tab)
        discrim_layout.setSpacing(5)

        discrim_diagram_layout = self._loose_section(discrim_layout, "Diagram")
        self.diagram_group_combo = QComboBox()
        self.diagram_combo = QComboBox()
        for combo in (self.diagram_group_combo, self.diagram_combo):
            combo.setSizeAdjustPolicy(QComboBox_AdjustToMinimumContents)
            combo.setMinimumContentsLength(16)
        for group, items in DIAGRAM_GROUPS:
            self.diagram_group_combo.addItem(f"{group} ({len(items)})", group)
        fit_popup_width(self.diagram_group_combo)
        discrim_diagram_layout.addLayout(self._label_row("Group:", self.diagram_group_combo))
        discrim_diagram_layout.addLayout(self._label_row("Diagram:", self.diagram_combo))
        self.diagram_info = QLabel()
        self.diagram_info.setWordWrap(True)
        self.diagram_info.setStyleSheet("color: gray; font-style: italic;")
        discrim_diagram_layout.addWidget(self.diagram_info)
        self.diagram_group_combo.currentIndexChanged.connect(self._populate_diagram_combo)
        self.diagram_combo.currentIndexChanged.connect(self._update_diagram_info)
        self._populate_diagram_combo()
        self.select_diagram(DEFAULT_DIAGRAM, show_tab=False)

        discrim_display_layout = self._loose_section(discrim_layout, "Display Options")
        self.discrim_legend = QCheckBox("Field Legend")
        self.discrim_legend.setChecked(True)
        self.discrim_category_legend = QCheckBox("Category Legend")
        self.discrim_category_legend.setChecked(True)
        discrim_display_layout.addLayout(self._checkbox_row(self.discrim_legend, self.discrim_category_legend))

        self.discrim_bdl_as_zero = QCheckBox("Treat below-LOD (negative-coded) values as 0")
        self.discrim_bdl_as_zero.setChecked(False)
        self.discrim_bdl_as_zero.setToolTip(
            "Applies to diagrams that support it (Hasterok et al. 2018 and the library diagrams).\n"
            "Unchecked (default): points with a negative-coded value are discarded.\n"
            "Checked: negative-coded values are substituted with 0 instead.")
        discrim_display_layout.addWidget(self.discrim_bdl_as_zero)

        discrim_workflow_layout = self._loose_section(discrim_layout, "Workflows", expanded=False)
        self.workflow_combo = QComboBox()
        self.workflow_combo.setSizeAdjustPolicy(QComboBox_AdjustToMinimumContents)
        self.workflow_combo.setMinimumContentsLength(16)
        for workflow in workflows.WORKFLOWS:
            self.workflow_combo.addItem(workflow['name'])
            self.workflow_combo.setItemData(self.workflow_combo.count() - 1,
                                            workflow['summary'], Qt_ToolTipRole)
        fit_popup_width(self.workflow_combo)
        workflow_btn = QPushButton("Open Workflow…")
        workflow_btn.setToolTip("Step-by-step guided routine: each step explains what to look for\n"
                                "and runs its plots and classifications on the current layer.")
        workflow_btn.clicked.connect(self.open_workflow)
        workflow_row = QHBoxLayout()
        workflow_row.addWidget(self.workflow_combo, 1)
        workflow_row.addWidget(workflow_btn, 0)
        discrim_workflow_layout.addLayout(workflow_row)

        self._group_section(discrim_layout, self._create_bubble_size_group('discrim', CUSTOM_XY_ELEMENTS, editable=True))
        discrim_layout.addStretch()

        self.tab_widget.addTab(discrim_tab, "Discrimination/Classification")

        # Tab 3: Custom XY Plot
        custom_xy_tab = QWidget()
        custom_xy_outer_layout = QVBoxLayout(custom_xy_tab)
        custom_xy_outer_layout.setContentsMargins(0, 0, 0, 0)
        custom_xy_subtabs = QTabWidget()

        plot_setup_tab = QWidget()
        custom_xy_layout = QVBoxLayout(plot_setup_tab)
        custom_xy_layout.setSpacing(5)

        # X-axis
        x_group = QGroupBox("X-Axis")
        self.x_num_combo, self.x_denom_combo = self._add_num_denom_lists(x_group)
        self._group_section(custom_xy_layout, x_group)

        # Y-axis
        y_group = QGroupBox("Y-Axis")
        self.y_num_combo, self.y_denom_combo = self._add_num_denom_lists(y_group)
        self._group_section(custom_xy_layout, y_group)
        custom_xy_layout.addWidget(self._sum_fields_hint())

        # Show all numeric fields checkbox
        custom_fields_layout = self._loose_section(custom_xy_layout, "Fields")
        self.custom_show_all_fields = QCheckBox("Show all numeric fields (including data different from concentrations)")
        self.custom_show_all_fields.setChecked(False)
        self.custom_show_all_fields.toggled.connect(self.refresh_custom_xy_combos)
        custom_fields_layout.addWidget(self.custom_show_all_fields)

        # Axis scales
        custom_display_layout = self._loose_section(custom_xy_layout, "Axis Scales and Display")
        scale_row = QHBoxLayout()
        scale_row.setSpacing(20)
        x_scale_label = QLabel("X:")
        x_scale_label.setSizePolicy(QSizePolicy_Fixed, QSizePolicy_Fixed)
        scale_row.addWidget(x_scale_label, 0)
        self.x_scale_combo = QComboBox()
        self.x_scale_combo.addItems(["Linear", "Log"])
        self.x_scale_combo.setSizePolicy(QSizePolicy_Minimum, QSizePolicy_Fixed)
        scale_row.addWidget(self.x_scale_combo, 0)
        y_scale_label = QLabel("Y:")
        y_scale_label.setSizePolicy(QSizePolicy_Fixed, QSizePolicy_Fixed)
        scale_row.addWidget(y_scale_label, 0)
        self.y_scale_combo = QComboBox()
        self.y_scale_combo.addItems(["Linear", "Log"])
        self.y_scale_combo.setSizePolicy(QSizePolicy_Expanding, QSizePolicy_Fixed)
        scale_row.addWidget(self.y_scale_combo, 1)
        custom_display_layout.addLayout(scale_row)

        self.custom_legend = QCheckBox("Legend")
        self.custom_legend.setChecked(True)
        self.custom_markers = QCheckBox("Markers")
        self.custom_markers.setChecked(True)
        custom_display_layout.addLayout(self._checkbox_row(self.custom_legend, self.custom_markers))

        # REE Normalization
        ree_group = QGroupBox("REE Normalization")
        ree_layout = QVBoxLayout(ree_group)
        self.ree_norm_combo = QComboBox()
        self.ree_norm_combo.addItem("None")
        for norm_name, norm_values in NORMALIZATION_OPTIONS:
            self.ree_norm_combo.addItem(norm_name)
        self.ree_norm_combo.setCurrentIndex(0)
        ree_layout.addLayout(self._label_row("Normalization:", self.ree_norm_combo))
        self._group_section(custom_xy_layout, ree_group)

        # Bubble size (optional third variable, scaled by symbol size)
        self._group_section(custom_xy_layout, self._create_bubble_size_group('custom', CUSTOM_XY_ELEMENTS))
        custom_xy_layout.addStretch()

        custom_xy_subtabs.addTab(plot_setup_tab, "Plot Setup")

        # Sub-tab: Data Preprocessing (below-detection-limit handling)
        preprocess_tab = QWidget()
        preprocess_layout = QVBoxLayout(preprocess_tab)
        preprocess_layout.setSpacing(5)

        bdl_layout = self._loose_section(preprocess_layout, "Below-Detection-Limit Handling")
        bdl_intro = QLabel(
            "Exploration datasets often code values below detection as negative "
            "numbers (e.g. -5 means “below detection limit of 5”). By "
            "default these plot as literal negative values. Enable below to "
            "substitute them with a positive proxy instead."
        )
        bdl_intro.setWordWrap(True)
        bdl_layout.addWidget(bdl_intro)

        self.custom_bdl_enabled = QCheckBox("Treat negative values as below-detection-limit codes")
        self.custom_bdl_enabled.setChecked(False)
        bdl_layout.addWidget(self.custom_bdl_enabled)

        self.custom_bdl_method_combo = QComboBox()
        self.custom_bdl_method_combo.addItems([
            "Half of detection limit",
            "Detection limit",
            "Random value (0 to detection limit)",
            "Fixed value",
        ])
        bdl_layout.addLayout(self._label_row("Substitution:", self.custom_bdl_method_combo))

        self.custom_bdl_fixed_spin = QDoubleSpinBox()
        self.custom_bdl_fixed_spin.setRange(0.0, 1e9)
        self.custom_bdl_fixed_spin.setDecimals(6)
        self.custom_bdl_fixed_spin.setSingleStep(0.001)
        self.custom_bdl_fixed_spin.setValue(0.001)
        self.custom_bdl_fixed_spin.setEnabled(False)
        bdl_layout.addLayout(self._label_row("Fixed value:", self.custom_bdl_fixed_spin))

        def _update_bdl_fixed_enabled(text):
            self.custom_bdl_fixed_spin.setEnabled(text == "Fixed value")
        self.custom_bdl_method_combo.currentTextChanged.connect(_update_bdl_fixed_enabled)

        bdl_review_layout = self._loose_section(preprocess_layout, "Review Negative Values")
        review_btn = QPushButton("Review Negative Values in Selected Fields")
        review_btn.setToolTip(
            "Scan the currently selected samples' X/Y fields for negative "
            "(below-detection) values and show their detection-limit range, "
            "plus a histogram, to help choose an appropriate substitution."
        )
        review_btn.clicked.connect(self._review_custom_xy_negatives)
        bdl_review_layout.addWidget(review_btn)

        self.custom_bdl_review_label = QLabel("No review run yet.")
        self.custom_bdl_review_label.setWordWrap(True)
        self.custom_bdl_review_label.setStyleSheet("color: gray; font-style: italic;")
        bdl_review_layout.addWidget(self.custom_bdl_review_label)

        preprocess_layout.addStretch()

        custom_xy_subtabs.addTab(preprocess_tab, "Data Preprocessing")

        custom_xy_subtabs.currentChanged.connect(
            lambda idx: self._resize_tab_widget_to_current(idx, custom_xy_subtabs))
        self._resize_tab_widget_to_current(custom_xy_subtabs.currentIndex(), custom_xy_subtabs)

        custom_xy_outer_layout.addWidget(custom_xy_subtabs)

        self.tab_widget.addTab(custom_xy_tab, "Custom XY")

        # Tab: Harker diagrams (one panel per variable against a common X)
        harker_tab = QWidget()
        harker_layout = QVBoxLayout(harker_tab)
        harker_layout.setSpacing(5)

        harker_vars_layout = self._loose_section(harker_layout, "Variables")
        self.harker_x_combo = QComboBox()
        self.harker_x_combo.addItems(HARKER_VARIABLES)
        self.harker_x_combo.setCurrentText('SiO2')
        self.harker_x_combo.setToolTip("Variable on the X axis of every panel (SiO2 for classic Harker "
                                       "diagrams, MgO for Fenner diagrams).")
        harker_vars_layout.addLayout(self._label_row("X axis:", self.harker_x_combo))
        self.harker_y_combo = _CheckableComboBox()
        self.harker_y_combo.addItems(HARKER_VARIABLES)
        self.harker_y_combo.set_checked_items(HARKER_DEFAULT_Y)
        self.harker_y_combo.setMinimumContentsLength(16)
        self.harker_y_combo.setSizeAdjustPolicy(QComboBox_AdjustToMinimumContents)
        self.harker_y_combo.checkedChanged.connect(lambda: self.harker_y_combo.setToolTip(
            "One panel per ticked variable, in the order ticked:\n" + self.harker_y_combo.currentText()))
        y_row = self._label_row("Panels (Y):", self.harker_y_combo, self._tick_list_menu_button(self.harker_y_combo),
                                expand_index=0)
        harker_vars_layout.addLayout(y_row)
        harker_hint = QLabel(
            "Oxides in wt% (Fe2O3T / FeOT: total iron), Mg# = 100·Mg/(Mg+Fe) molar with all iron as "
            "FeO, trace elements in ppm, each converted from whichever element or oxide field the "
            "layer has.")
        harker_hint.setWordWrap(True)
        harker_hint.setStyleSheet("color: gray; font-style: italic;")
        harker_vars_layout.addWidget(harker_hint)

        harker_data_layout = self._loose_section(harker_layout, "Data")
        self.harker_anhydrous = QCheckBox("Recalculate oxides to 100% volatile-free (anhydrous)")
        self.harker_anhydrous.setToolTip(
            "Scale the oxides of each sample so that " + " + ".join(ANHYDROUS_OXIDES) +
            " = 100 wt% (missing oxides count as 0), removing the dilution by LOI/volatiles. "
            "Trace elements and Mg# are left as they are.")
        harker_data_layout.addWidget(self.harker_anhydrous)
        self.harker_bdl_half = QCheckBox("Plot below-LOD (negative-coded) values at half the detection limit")
        self.harker_bdl_half.setToolTip("Otherwise a negative-coded value (e.g. -0.01 for < 0.01) is left out "
                                        "of its panel.")
        harker_data_layout.addWidget(self.harker_bdl_half)

        harker_display_layout = self._loose_section(harker_layout, "Display")
        self.harker_y_scale_combo = QComboBox()
        self.harker_y_scale_combo.addItems(["Linear", "Log"])
        self.harker_columns_spin = QSpinBox()
        self.harker_columns_spin.setRange(0, 6)
        self.harker_columns_spin.setSpecialValueText("Auto")
        self.harker_columns_spin.setToolTip("Number of panel columns (Auto: from the number of panels).")
        harker_display_layout.addLayout(self._label_row(
            "Y scale:", self.harker_y_scale_combo, QLabel("Columns:"), self.harker_columns_spin,
            trailing_stretch=True))
        self.harker_legend = QCheckBox("Legend")
        self.harker_legend.setChecked(True)
        self.harker_markers = QCheckBox("Markers")
        self.harker_markers.setChecked(True)
        harker_display_layout.addLayout(self._checkbox_row(self.harker_legend, self.harker_markers))

        self._group_section(harker_layout, self._create_bubble_size_group('harker', CUSTOM_XY_ELEMENTS,
                                                                          editable=True))
        harker_layout.addStretch()

        self.tab_widget.addTab(harker_tab, "Harker")

        # Tab 4: Custom Ternary Plot
        custom_tern_tab = QWidget()
        custom_tern_layout = QVBoxLayout(custom_tern_tab)
        custom_tern_layout.setSpacing(5)

        for apex_label, num_attr, denom_attr in [
            ("A (top apex)",   "tern_a_num_combo", "tern_a_denom_combo"),
            ("B (bottom-left apex)", "tern_b_num_combo", "tern_b_denom_combo"),
            ("C (bottom-right apex)", "tern_c_num_combo", "tern_c_denom_combo"),
        ]:
            grp = QGroupBox(apex_label)
            num_combo, denom_combo = self._add_num_denom_lists(grp)
            setattr(self, num_attr, num_combo)
            setattr(self, denom_attr, denom_combo)
            self._group_section(custom_tern_layout, grp)
        custom_tern_layout.addWidget(self._sum_fields_hint())

        tern_fields_layout = self._loose_section(custom_tern_layout, "Fields")
        self.tern_show_all_fields = QCheckBox("Show all numeric fields (including data different from concentrations)")
        self.tern_show_all_fields.setChecked(False)
        self.tern_show_all_fields.toggled.connect(self.refresh_custom_ternary_combos)
        tern_fields_layout.addWidget(self.tern_show_all_fields)

        # Axis scale, shared by all three apexes (logging only some of them
        # rarely spreads the data well).
        tern_display_layout = self._loose_section(custom_tern_layout, "Axis Scales and Display")
        self.tern_scale_combo = QComboBox()
        self.tern_scale_combo.addItems(["Linear", "Log"])
        self.tern_scale_combo.setToolTip(
            "Log plots log10(value) for all three apexes, before they are normalised to "
            "100%. If any plotted sample has a value below 1, which plain log10 would turn "
            "negative, log10(1 + value) is used for all three instead. The apex labels "
            "show which one was used.")
        tern_display_layout.addLayout(self._label_row("Scale:", self.tern_scale_combo))

        self.tern_legend = QCheckBox("Legend")
        self.tern_legend.setChecked(True)
        self.tern_markers = QCheckBox("Markers")
        self.tern_markers.setChecked(True)
        tern_display_layout.addLayout(self._checkbox_row(self.tern_legend, self.tern_markers))

        self._group_section(custom_tern_layout, self._create_bubble_size_group('tern', CUSTOM_XY_ELEMENTS))
        custom_tern_layout.addStretch()

        self.tab_widget.addTab(custom_tern_tab, "Custom Ternary")

        # Tab 5: Minerals (mineral classification plots)
        minerals_tab = QWidget()
        minerals_layout = QVBoxLayout(minerals_tab)
        minerals_layout.setSpacing(5)

        minerals_scheme_layout = self._loose_section(minerals_layout, "Classification Scheme")
        self.minerals_combo = QComboBox()
        self.minerals_combo.addItems(list(MINERALS_DIAGRAMS.keys()))
        minerals_scheme_layout.addWidget(self.minerals_combo)

        minerals_display_layout = self._loose_section(minerals_layout, "Display Options")
        self.minerals_legend = QCheckBox("Field Legend")
        self.minerals_legend.setChecked(True)
        self.minerals_category_legend = QCheckBox("Category Legend")
        self.minerals_category_legend.setChecked(True)
        minerals_display_layout.addLayout(self._checkbox_row(self.minerals_legend, self.minerals_category_legend))

        self._group_section(minerals_layout, self._create_bubble_size_group('minerals', CUSTOM_XY_ELEMENTS, editable=True))
        minerals_layout.addStretch()

        self.tab_widget.addTab(minerals_tab, "Minerals")

        # Tab 6: Petrophysics
        petro_tab = QWidget()
        petro_layout = QVBoxLayout(petro_tab)
        petro_layout.setSpacing(5)

        # X Axis (Density)
        petro_x_group = QGroupBox("X-Axis (Density)")
        petro_x_grid = QGridLayout(petro_x_group)
        petro_x_grid.setHorizontalSpacing(20)
        petro_x_grid.setVerticalSpacing(3)
        petro_x_field_label = QLabel("Field:")
        petro_x_field_label.setSizePolicy(QSizePolicy_Fixed, QSizePolicy_Fixed)
        petro_x_grid.addWidget(petro_x_field_label, 0, 0)
        self.petro_x_field_combo = QComboBox()
        self.petro_x_field_combo.setSizePolicy(QSizePolicy_Expanding, QSizePolicy_Fixed)
        petro_x_grid.addWidget(self.petro_x_field_combo, 0, 1, 1, 3)
        petro_x_units_label = QLabel("Units:")
        petro_x_units_label.setSizePolicy(QSizePolicy_Fixed, QSizePolicy_Fixed)
        petro_x_grid.addWidget(petro_x_units_label, 1, 0)
        self.petro_x_unit_combo = QComboBox()
        self.petro_x_unit_combo.addItems([
            "No Scaling",
            "CGS (no scaling)",
            "SI (÷ 1000)",
        ])
        self.petro_x_unit_combo.setSizePolicy(QSizePolicy_Expanding, QSizePolicy_Fixed)
        petro_x_grid.addWidget(self.petro_x_unit_combo, 1, 1, 1, 3)
        self._group_section(petro_layout, petro_x_group)

        # Y Axis (Magnetic Susceptibility)
        petro_y_group = QGroupBox("Y-Axis (Magnetic Susceptibility)")
        petro_y_grid = QGridLayout(petro_y_group)
        petro_y_grid.setHorizontalSpacing(20)
        petro_y_grid.setVerticalSpacing(3)
        petro_y_field_label = QLabel("Field:")
        petro_y_field_label.setSizePolicy(QSizePolicy_Fixed, QSizePolicy_Fixed)
        petro_y_grid.addWidget(petro_y_field_label, 0, 0)
        self.petro_y_field_combo = QComboBox()
        self.petro_y_field_combo.setSizePolicy(QSizePolicy_Expanding, QSizePolicy_Fixed)
        petro_y_grid.addWidget(self.petro_y_field_combo, 0, 1, 1, 3)
        petro_y_units_label = QLabel("Units:")
        petro_y_units_label.setSizePolicy(QSizePolicy_Fixed, QSizePolicy_Fixed)
        petro_y_grid.addWidget(petro_y_units_label, 1, 0)
        self.petro_y_unit_combo = QComboBox()
        self.petro_y_unit_combo.addItems([
            "No Scaling",
            "CGS (× 4π)",
            "SI (no scaling)",
            "SI ×10⁻³",
        ])
        self.petro_y_unit_combo.setSizePolicy(QSizePolicy_Expanding, QSizePolicy_Fixed)
        petro_y_grid.addWidget(self.petro_y_unit_combo, 1, 1, 1, 3)
        self._group_section(petro_layout, petro_y_group)

        petro_display_layout = self._loose_section(petro_layout, "Display")
        self.petro_legend = QCheckBox("Legend")
        self.petro_legend.setChecked(True)
        self.petro_markers = QCheckBox("Markers")
        self.petro_markers.setChecked(True)
        petro_display_layout.addLayout(self._checkbox_row(self.petro_legend, self.petro_markers))

        self._group_section(petro_layout, self._create_bubble_size_group('petro', ['1 (none)']))
        petro_layout.addStretch()

        self.tab_widget.addTab(petro_tab, "Petrophysics")

        # Shrink the tab widget to each tab's own content height instead of
        # always reserving space for the tallest tab, so short tabs don't
        # show a block of empty space above the "Samples" section below.
        self.tab_widget.currentChanged.connect(self._resize_tab_widget_to_current)
        self._resize_tab_widget_to_current(self.tab_widget.currentIndex())

        # Sample selection
        sample_group = QGroupBox("Samples")
        sample_layout = QVBoxLayout(sample_group)
        sample_layout.setSpacing(3)
        
        self.feature_list = QListWidget()
        self.feature_list.setSelectionMode(QListWidget_MultiSelection)
        self.feature_list.setMinimumHeight(60)
        self.feature_list.itemSelectionChanged.connect(self._on_list_selection_changed)
        sample_layout.addWidget(self.feature_list, 1)

        btn_row = QHBoxLayout()
        select_all_btn = QPushButton("All")
        select_all_btn.clicked.connect(self.select_all_features)
        deselect_all_btn = QPushButton("None")
        deselect_all_btn.clicked.connect(self.deselect_all_features)
        refresh_btn = QPushButton("Refresh")
        refresh_btn.clicked.connect(self.refresh_selection)
        btn_row.addWidget(refresh_btn)
        btn_row.addWidget(select_all_btn)
        btn_row.addWidget(deselect_all_btn)
        sample_layout.addLayout(btn_row)

        # Recall of earlier selections of this layer (map or plots).
        selection_row = QHBoxLayout()
        selection_row.setSpacing(3)
        self.selection_combo = QComboBox()
        self.selection_combo.setSizeAdjustPolicy(QComboBox_AdjustToMinimumContents)
        self.selection_combo.setMinimumContentsLength(12)
        self.selection_combo.setSizePolicy(QSizePolicy_Expanding, QSizePolicy_Fixed)
        self.selection_combo.setToolTip(
            "Selections made on the map or on plots while the plugin is open. "
            "Pick one to select those samples again.")
        self.selection_combo.activated.connect(self._restore_selection_at)
        previous_selection_btn = QToolButton()
        previous_selection_btn.setText('◀')
        previous_selection_btn.setToolTip("Go back to the previous selection")
        previous_selection_btn.clicked.connect(lambda: self._step_selection(-1))
        next_selection_btn = QToolButton()
        next_selection_btn.setText('▶')
        next_selection_btn.setToolTip("Go forward to the next selection")
        next_selection_btn.clicked.connect(lambda: self._step_selection(1))
        save_selection_btn = QPushButton("Save…")
        save_selection_btn.setToolTip(
            "Give the current selection a name and notes. Saved selections are kept "
            "with the layer in the QGIS project.")
        save_selection_btn.clicked.connect(self.save_current_selection)
        delete_selection_btn = QPushButton("Delete")
        delete_selection_btn.setToolTip("Remove the selection shown in the list")
        delete_selection_btn.clicked.connect(self.delete_listed_selection)
        selection_row.addWidget(QLabel("Selections:"), 0)
        selection_row.addWidget(self.selection_combo, 1)
        selection_row.addWidget(previous_selection_btn, 0)
        selection_row.addWidget(next_selection_btn, 0)
        selection_row.addWidget(save_selection_btn, 0)
        selection_row.addWidget(delete_selection_btn, 0)
        sample_layout.addLayout(selection_row)

        copy_row = QHBoxLayout()
        copy_table_btn = QPushButton("Copy Table")
        copy_table_btn.setToolTip(
            "Copy the attribute table of the samples selected in the list above to the "
            "clipboard (tab-separated, pastes into a spreadsheet).")
        copy_table_btn.clicked.connect(self.copy_selection_table)
        copy_labels_btn = QPushButton("Copy Labels")
        copy_labels_btn.setToolTip(
            "Copy the values of the \"Add label\" field for the samples selected in the "
            "list above to the clipboard, as an expression ready to paste into a filter "
            "or below a figure, e.g. \"Sample\" IN ('TAR4-S001', 'TAR4-S005').")
        copy_labels_btn.clicked.connect(self.copy_selection_labels)
        copy_row.addWidget(copy_table_btn)
        copy_row.addWidget(copy_labels_btn)
        sample_layout.addLayout(copy_row)

        classify_btn = QPushButton("Add Classification Field to Layer")
        classify_btn.setToolTip(
            "Adds (or updates) a text field in the layer with the classification\n"
            "domain for every feature based on the selected diagram."
        )
        classify_btn.clicked.connect(self.add_classification_field)
        sample_layout.addWidget(classify_btn)

        filter_row = QHBoxLayout()
        filter_to_selection_btn = QPushButton("Filter Layer to Selected")
        filter_to_selection_btn.setToolTip(
            "Restrict the layer to only the samples currently selected in QGIS\n"
            "(e.g. via lasso/rectangle-select on a plot), so the sample list,\n"
            "plots and the attribute table only see those features."
        )
        filter_to_selection_btn.clicked.connect(self.filter_layer_to_selection)
        clear_filter_btn = QPushButton("Clear Filter")
        clear_filter_btn.setToolTip(
            "Undo \"Filter Layer to Selected\", giving back the layer's previous filter (if any).\n"
            "A filter not set by this plugin is only removed after a warning.\n"
            "To plot all the samples the filter lets through, use \"All\" instead.")
        clear_filter_btn.clicked.connect(self.clear_layer_filter)
        filter_row.addWidget(filter_to_selection_btn)
        filter_row.addWidget(clear_filter_btn)
        sample_layout.addLayout(filter_row)

        # The three main groups - Layer Selection, Plot Options (the tabs) and
        # Samples - are collapsible sections stacked in a vertical splitter:
        # click a header to collapse/expand a group, drag the bars between them
        # to trade height. Each pane scrolls, so it can be made smaller than
        # its contents. The group titles move onto the section headers.
        layer_group.setTitle('')
        sample_group.setTitle('')
        layer_section = _CollapsibleSection('Layer Selection', layer_container, True, main=True)
        options_section = _CollapsibleSection('Plot Options', self.tab_widget, True, main=True)
        samples_section = _CollapsibleSection('Samples', sample_group, True, main=True)
        self._main_sections = [layer_section, options_section, samples_section]

        self.main_splitter = QSplitter(Qt_Vertical)
        self.main_splitter.setChildrenCollapsible(False)
        self.main_splitter.setHandleWidth(7)
        self.main_splitter.setStyleSheet(
            "QSplitter::handle { background: palette(mid); border-radius: 2px; margin: 1px 0px; }"
            "QSplitter::handle:hover { background: palette(highlight); }")
        for section in self._main_sections:
            pane = QScrollArea()
            pane.setWidgetResizable(True)
            pane.setStyleSheet('QScrollArea { border: none; background: transparent; }')
            # Explicit minimum: a scroll area's own minimum hint (about 70 px)
            # would stop a collapsed, header-only group shrinking to its header.
            pane.setMinimumHeight(24)
            pane.setWidget(section)
            self.main_splitter.addWidget(pane)
        for index in (1, 2):
            self.main_splitter.handle(index).setToolTip('Drag to resize the groups above and below')
        # Spare height goes to the Samples list.
        self.main_splitter.setStretchFactor(0, 0)
        self.main_splitter.setStretchFactor(1, 0)
        self.main_splitter.setStretchFactor(2, 1)
        main_layout.addWidget(self.main_splitter, 1)

        # Re-fit the splitter whenever the plot options change height (a
        # sub-section or main group collapsed/expanded/resized, or another tab
        # shown) so the space available is used well.
        self._fit_pending = False
        self._fit_key = None
        self._fit_repeats = 0
        for section in self._main_sections + self.tab_widget.findChildren(_CollapsibleSection):
            section.toggled.connect(self._schedule_splitter_fit)
            section.resized.connect(self._schedule_splitter_fit)
        self.tab_widget.currentChanged.connect(self._schedule_splitter_fit)
        custom_xy_subtabs.currentChanged.connect(self._schedule_splitter_fit)

        # "Use layer symbology" also brings in any data-defined symbol size
        # as the current tab's Bubble Size settings.
        self.use_layer_symbology.toggled.connect(
            lambda checked: checked and self._apply_layer_bubble_settings())
        self.tab_widget.currentChanged.connect(
            lambda _index: self.use_layer_symbology.isChecked() and self._apply_layer_bubble_settings())

        # Action button (plots are saved or copied from their own window's toolbar)
        plot_btn = QPushButton("Generate Plot")
        plot_btn.clicked.connect(self.generate_plot)
        main_layout.addWidget(plot_btn)

        # Wrap in scroll area
        scroll_area = QScrollArea()
        scroll_area.setWidget(main_widget)
        scroll_area.setWidgetResizable(True)
        # Horizontal scrolling was previously disabled outright, so content
        # wider than the docked panel (long layer/field names, etc.) was
        # simply clipped with no way to see the rest. A scrollbar that only
        # appears when needed fixes that without changing the normal layout.
        scroll_area.setHorizontalScrollBarPolicy(Qt_ScrollBarAsNeeded)
        self.setWidget(scroll_area)
        self.setMinimumWidth(320)

    def _all_possible_geochemical_variables(self):
        """Return all geochemical variables recognised by the plotting tool."""
        variables = set()

        for _, values in NORMALIZATION_OPTIONS:
            variables.update(values.keys())

        variables.update(EXTENDED_SPIDER_ORDER)
        variables.update(EXTENDED_ORDER_ALT)
        variables.update(REE_ORDER)
        variables.update(REE_ELEMENTS)
        variables.update([v for v in CUSTOM_XY_ELEMENTS
                         if v not in ('1 (none)', 'Mg#') and v not in TOTAL_IRON_TERM_OXIDE])

        return sorted(variables)

    def _has_petrophysical_field(self, layer):
        """Return True if the layer contains density or magnetic-susceptibility fields."""
        density_tokens = (
            'density', 'dens', 'bulk_density', 'dry_density', 'wet_density',
            'rho', 'specific_gravity', 'specificgravity', 'sg'
        )
        magnetic_susceptibility_tokens = (
            'magnetic_susceptibility', 'mag_susceptibility', 'mag_susc',
            'mag_sus', 'magsus', 'susceptibility', 'kappa'
        )
        magnetic_susceptibility_exact = {'ms', 'magsus', 'mag_sus', 'mag_susc', 'k'}

        for field in layer.fields():
            name = field.name().strip().lower()
            normalised = re.sub(r'[^a-z0-9]+', '_', name).strip('_')

            if any(token in normalised for token in density_tokens):
                return True
            if any(token in normalised for token in magnetic_susceptibility_tokens):
                return True
            if normalised in magnetic_susceptibility_exact:
                return True
            if 'mag' in normalised and 'sus' in normalised:
                return True

        return False

    def _is_candidate_data_layer(self, layer):
        """Return True for layers that can plausibly feed geochemical/petrophysical plots."""
        if not isinstance(layer, QgsVectorLayer):
            return False

        matched_variables = set()
        for variable in self._all_possible_geochemical_variables():
            if find_element_field(layer, variable):
                matched_variables.add(variable)
                if len(matched_variables) >= 2:
                    return True

        return self._has_petrophysical_field(layer)

    def load_layers(self):
        """Load vector layers containing geochemical or petrophysical data into the combo box."""
        self.layer_combo.blockSignals(True)
        current_layer_id = self.layer_combo.currentData()
        self.layer_combo.clear()
        
        layers = QgsProject.instance().mapLayers().values()
        for layer in layers:
            if self._is_candidate_data_layer(layer):
                self.layer_combo.addItem(layer.name(), layer.id())
        
        # Keep the previous selection if it's still listed, otherwise start
        # from the layer selected in the QGIS Layers panel, if it's suitable.
        index = self.layer_combo.findData(current_layer_id) if current_layer_id else -1
        if index < 0:
            index = self._active_layer_index()
        if index >= 0:
            self.layer_combo.setCurrentIndex(index)

        self.layer_combo.blockSignals(False)

        if self.layer_combo.count() > 0:
            self.on_layer_changed(self.layer_combo.currentIndex())

    def _layer_index(self, layer):
        """Position of `layer` in the layer list, or -1 if it isn't listed
        (the list only holds layers suitable for the plugin)."""
        if not isinstance(layer, QgsVectorLayer):
            return -1
        return self.layer_combo.findData(layer.id())

    def _active_layer_index(self):
        """Position in the layer list of the QGIS active layer, or -1."""
        return self._layer_index(self.iface.activeLayer())

    def on_active_layer_changed(self, layer):
        """Select the layer chosen in the QGIS Layers panel, if it's suitable."""
        index = self._layer_index(layer)
        if index >= 0:
            self.layer_combo.setCurrentIndex(index)

    @staticmethod
    def _field_list_label(field):
        """Text for a field in the Category/Add label lists: 'alias (fieldname)'
        when the layer defines an alias, else the field name."""
        alias = (field.alias() or '').strip()
        if alias and alias != field.name():
            return f"{alias} ({field.name()})"
        return field.name()

    def on_layer_changed(self, index):
        """Handle layer selection change."""
        if index < 0:
            return
        
        layer_id = self.layer_combo.itemData(index)
        if layer_id is None:
            return
        layer = QgsProject.instance().mapLayer(layer_id)
        if layer is None:
            return
        
        # The list text may show an alias; the item data is always the real
        # field name, which is what every reader of these lists uses.
        self.id_field_combo.clear()
        self.label_field_combo.clear()
        self.id_field_combo.addItem(NO_CATEGORY_OPTION, NO_CATEGORY_OPTION)
        field_names = [field.name() for field in layer.fields()]
        for field in layer.fields():
            list_label = self._field_list_label(field)
            self.id_field_combo.addItem(list_label, field.name())
            self.label_field_combo.addItem(list_label, field.name())
        fit_popup_width(self.id_field_combo)
        fit_popup_width(self.label_field_combo)

        # Auto-select ID field. Default to "no category" (single shared
        # symbol) unless a recognisable sample/category field is found.
        preferred_names = ['sample_id', 'sampleid', 'sample', 'name', 'id', 'sample_name',
                        'samplename', 'label', 'station', 'site', 'sample_no', 'samp_id',
                        'hole_id', 'holeid', 'drillhole', 'core_id', 'spec_id', 'specimen']
        best_index = 0  # NO_CATEGORY_OPTION

        for pref in preferred_names:
            for i, fn in enumerate(field_names):
                if fn.lower() == pref.lower():
                    best_index = i + 1  # +1 for the leading NO_CATEGORY_OPTION entry
                    break
            else:
                continue
            break

        self.id_field_combo.setCurrentIndex(best_index)
        self.update_feature_list(layer)
        self._watch_layer_renderer(layer)
        self._update_layer_symbology_option()
        self._watch_layer_selection(layer)
        self._refresh_selection_combo(layer)

        # Refresh custom XY dropdowns if showing all numeric fields
        self.refresh_custom_xy_combos()
        self.refresh_petrophysics_combos()
        self.refresh_bubble_field_lists()
        self._refresh_colour_by_fields(layer)


    def on_layer_changed_old(self, index):
        """Handle layer selection change."""
        if index < 0:
            return
        
        layer_id = self.layer_combo.itemData(index)
        if layer_id is None:
            return
        layer = QgsProject.instance().mapLayer(layer_id)
        if layer is None:
            return
        
        self.id_field_combo.clear()
        field_names = [field.name() for field in layer.fields()]
        for field_name in field_names:
            self.id_field_combo.addItem(field_name)
        
        # Auto-select ID field
        preferred_names = ['sample_id', 'sampleid', 'sample', 'name', 'id', 'sample_name', 
                          'samplename', 'label', 'station', 'site', 'sample_no', 'samp_id',
                          'hole_id', 'holeid', 'drillhole', 'core_id', 'spec_id', 'specimen']
        best_index = 0
        
        for pref in preferred_names:
            for i, fn in enumerate(field_names):
                if fn.lower() == pref.lower():
                    best_index = i
                    break
            else:
                continue
            break
        
        self.id_field_combo.setCurrentIndex(best_index)
        self.update_feature_list(layer)

    def on_id_field_changed(self, index):
        """Handle ID field selection change."""
        layer_id = self.layer_combo.currentData()
        layer = QgsProject.instance().mapLayer(layer_id)
        if layer:
            self.update_feature_list(layer)
        self._update_layer_symbology_option()

    # ------------------------------------------------------------------
    # Colour by value (continuous colour ramp)
    # ------------------------------------------------------------------

    COLOUR_BY_LEGEND_COLOUR = '#808080'  # category legend swatches: shape only

    def _sync_colour_by_widgets(self, _index=None):
        active = bool(self.colour_by_combo.currentData())
        for widget in (self.colour_ramp_combo, self.colour_ramp_reverse, self.colour_ramp_log):
            widget.setEnabled(active)

    def _refresh_colour_by_fields(self, layer):
        """Offer the layer's numeric fields in "Colour by", keeping the
        current choice when the new layer has it."""
        previous = self.colour_by_combo.currentData()
        self.colour_by_combo.blockSignals(True)
        self.colour_by_combo.clear()
        self.colour_by_combo.addItem("(none - category colours)", None)
        for field in layer.fields():
            if field.isNumeric():
                self.colour_by_combo.addItem(self._field_list_label(field), field.name())
        index = self.colour_by_combo.findData(previous) if previous else 0
        self.colour_by_combo.setCurrentIndex(max(0, index))
        self.colour_by_combo.blockSignals(False)
        fit_popup_width(self.colour_by_combo)
        self._sync_colour_by_widgets()

    def _apply_colour_by(self, fig, ax, layer, fid_to_scatter=None, line_to_fid=None,
                         legend_artists=None, colorbar_kwargs=None):
        """Colour a plot's samples by the "Colour by" field, if one is chosen.

        Scatter points (`fid_to_scatter`: fid -> (collection, index), or a
        list of such maps for several axes) get one colour each,
        spider-diagram lines (`line_to_fid`) one colour per sample. The
        colours are kept on the artists (`_value_colours` / `_value_colour`)
        so the style panel's category edits keep them; the category legend
        swatches turn grey (symbol shape only) and a colour bar is added,
        beside `ax` unless `colorbar_kwargs` (for fig.colorbar) place it.
        Negative values follow the Custom XY tab's below-detection-limit
        substitution when it is on. Returns whether samples were coloured."""
        field = self.colour_by_combo.currentData()
        field_index = layer.fields().lookupField(field) if field else -1
        if field_index == -1:
            return
        scatter_maps = fid_to_scatter if isinstance(fid_to_scatter, list) else [fid_to_scatter or {}]
        fids = list(dict.fromkeys(fid for scatter_map in scatter_maps for fid in scatter_map)) \
            or list((line_to_fid or {}).values())
        if not fids:
            return
        request = QgsFeatureRequest().setFilterFids(fids).setSubsetOfAttributes([field_index])
        values = {}
        for feature in layer.getFeatures(request):
            value = feature[field_index]
            try:
                values[feature.id()] = self._apply_bdl_substitution(float(value))
            except (TypeError, ValueError):
                values[feature.id()] = None  # NULL
        colours, mappable = value_colours(
            [values.get(fid) for fid in fids], self.colour_ramp_combo.currentText(),
            self.colour_ramp_reverse.isChecked(), self.colour_ramp_log.isChecked())
        if mappable is None:
            self.iface.messageBar().pushWarning(
                "Geochemistry Plotting Tools",
                f"No usable values in '{field}' for the plotted samples: category colours are used.")
            return
        colour_of = dict(zip(fids, map(tuple, colours)))

        rows_by_collection = {}
        for scatter_map in scatter_maps:
            for fid, (collection, index) in scatter_map.items():
                rows_by_collection.setdefault(collection, {})[index] = colour_of[fid]
        for collection, rows in rows_by_collection.items():
            missing = mcolors.to_rgba(MISSING_COLOUR)
            collection._value_colours = np.array(
                [rows.get(i, missing) for i in range(len(collection.get_offsets()))])
            collection.set_facecolors(collection._value_colours)

        def recolour_line(line, colour):
            # Hollow (white-filled) symbols keep their white fill.
            if mcolors.to_hex(line.get_markerfacecolor()) != '#ffffff':
                line.set_markerfacecolor(colour)
            line.set_markeredgecolor(colour)
            line.set_color(colour)

        for line, fid in (line_to_fid or {}).items():
            line._value_colour = colour_of[fid]
            recolour_line(line, line._value_colour)
        for entries in (legend_artists or {}).values():
            for entry in entries:
                swatch = entry.get('artist')
                if entry.get('role') == 'legend_label' or swatch is None:
                    continue
                swatch._value_colour = self.COLOUR_BY_LEGEND_COLOUR
                if hasattr(swatch, 'set_markeredgecolor'):
                    recolour_line(swatch, swatch._value_colour)
                elif hasattr(swatch, 'set_facecolor'):
                    swatch.set_facecolor(swatch._value_colour)

        value_colour_bar(fig, mappable, layer.attributeDisplayName(field_index), fontsize=11,
                         **(colorbar_kwargs or dict(ax=ax, fraction=0.035, pad=0.02)))
        return True

    # ------------------------------------------------------------------
    # Layer symbology bridge (map <-> plot category styles)
    # ------------------------------------------------------------------

    def _current_category_field(self):
        """The selected Category field name, or None for "no category"."""
        id_field = self.id_field_combo.currentData()
        if not id_field or id_field == NO_CATEGORY_OPTION:
            return None
        return id_field

    def _watch_layer_renderer(self, layer):
        """Re-check the "Use layer symbology" option whenever the selected
        layer's renderer changes (e.g. the user re-classifies it)."""
        previous = self._symbology_watched_layer
        if previous is layer:
            return
        if previous is not None:
            for slot in (self._update_layer_symbology_option, self._on_watched_renderer_changed):
                with contextlib.suppress(TypeError, RuntimeError):  # already disconnected or layer deleted
                    previous.rendererChanged.disconnect(slot)
        self._symbology_watched_layer = layer
        if layer is not None and hasattr(layer, 'rendererChanged'):
            layer.rendererChanged.connect(self._update_layer_symbology_option)
            layer.rendererChanged.connect(self._on_watched_renderer_changed)
        # Selected samples on top on the map, as soon as the layer is chosen.
        self._ensure_selected_on_top(layer)

    def _on_watched_renderer_changed(self):
        """A new renderer (restyled layer, "Apply to layer…") drops the
        selected-on-top rendering order, so put it back."""
        self._ensure_selected_on_top(self._symbology_watched_layer)

    def _update_layer_symbology_option(self):
        """Enable "Use layer symbology" only when the layer's renderer is
        Categorized on the selected Category field; the tooltip says why not."""
        layer = QgsProject.instance().mapLayer(self.layer_combo.currentData()) \
            if self.layer_combo.currentData() else None
        usable, reason = symbology_bridge.layer_symbology_status(layer, self._current_category_field())
        self.use_layer_symbology.setEnabled(usable)
        self.use_layer_symbology.setToolTip(reason)

    def _layer_symbology_styles(self):
        """Imported {category: partial style} for the next plot, or {} when
        the option is off or not applicable."""
        if not (self.use_layer_symbology.isEnabled() and self.use_layer_symbology.isChecked()):
            return {}
        layer = QgsProject.instance().mapLayer(self.layer_combo.currentData())
        return symbology_bridge.read_layer_category_styles(layer, self._current_category_field())

    # Plot tabs in order: each tab's key, also its bubble-size control prefix.
    BUBBLE_TAB_PREFIXES = ('spider', 'discrim', 'custom', 'harker', 'tern', 'minerals', 'petro')

    def _tab_bubble_prefix(self, index=None):
        """Bubble-size control prefix of a plot tab (current tab by default)."""
        index = self.tab_widget.currentIndex() if index is None else index
        return self.BUBBLE_TAB_PREFIXES[index] if 0 <= index < len(self.BUBBLE_TAB_PREFIXES) else None

    def _bubble_value_expression(self, layer, size_field):
        """QGIS expression computing the value bubble sizing reads for
        `size_field`: one entry, or several joined by ' + ' that are added
        together with the same unit conversion as the plot (custom_sum_plan).
        None if an entry can't be expressed."""
        terms = [t.strip() for t in size_field.split(_CheckableComboBox.SEPARATOR)] \
            if size_field else []
        if len(terms) <= 1:
            return self._bubble_term_expression(layer, size_field)
        factors, _unit, _problem = custom_sum_plan(layer, terms)
        parts = []
        for term in terms:
            expression = self._bubble_term_expression(layer, term)
            if expression is None:
                return None
            factor = factors.get(term, 1.0)
            parts.append(expression if factor == 1.0
                         else f'({expression} * {symbology_bridge.expr_number(factor)})')
        # '+' gives NULL when any entry is NULL, as the plot skips such sums.
        return f"({' + '.join(parts)})"

    def _bubble_term_expression(self, layer, size_field):
        """QGIS expression computing the value bubble sizing reads for a
        single `size_field` (as get_custom_element_value() does: the same
        source field(s) and ppm/ppb/pct and element/oxide conversions), or None."""
        from qgis.core import QgsExpression
        q = QgsExpression.quotedColumnRef
        num = symbology_bridge.expr_number

        def term(field, factor):
            return q(field) if factor == 1.0 else f'({q(field)} * {num(factor)})'

        if not size_field or size_field == '1 (none)':
            return None
        if size_field == 'Mg#':
            mgo = find_element_field(layer, 'MgO')
            feo = find_element_field(layer, 'FeO')
            fe2o3 = None if feo else find_element_field(layer, 'Fe2O3')
            feo_expr = q(feo) if feo else (f'({q(fe2o3)} * 0.8998)' if fe2o3 else None)
            if not mgo or not feo_expr:
                return None
            mg = f'({q(mgo)} / {num(MW_MGO)})'
            return f'(100 * {mg} / ({mg} + 0.9 * {feo_expr} / {num(MW_FEO)}))'
        if size_field in TOTAL_IRON_TERM_OXIDE:
            field = find_total_iron_field(layer, TOTAL_IRON_TERM_OXIDE[size_field])
            if not field:
                return None
            return term(field, _value_to_pct(1.0, field, default_unit='pct'))

        # (field, factor) candidates in the order get_*_value() tries them;
        # coalesce() reproduces its per-feature fallback.
        terms = []
        if size_field in OXIDE_COMPOSITION:
            field = find_element_field(layer, size_field, allow_oxide_forms=False)
            if field:
                terms.append(term(field, _value_to_pct(1.0, field, default_unit='pct')))
            element = OXIDE_COMPOSITION[size_field][0]
            field = find_element_field(layer, element, allow_oxide_forms=False)
            if field:
                terms.append(term(field, element_ppm_to_oxide_pct(
                    size_field, _value_to_ppm(1.0, field, default_unit='ppm'))))
        elif size_field in CUSTOM_XY_ELEMENTS:
            field = find_element_field(layer, size_field, allow_oxide_forms=False)
            if field:
                terms.append(term(field, _value_to_ppm(1.0, field, default_unit='ppm')))
            oxide = ELEMENT_TO_OXIDE.get(size_field)
            field = find_element_field(layer, oxide, allow_oxide_forms=False) if oxide else None
            if field:
                terms.append(term(field, oxide_pct_to_element_ppm(
                    oxide, _value_to_pct(1.0, field, default_unit='pct'))))
        else:
            field = find_element_field(layer, size_field)
            if field:
                terms.append(q(field))
        if not terms:
            return None
        return terms[0] if len(terms) == 1 else f"coalesce({', '.join(terms)})"

    def _apply_layer_bubble_settings(self, prefix=None):
        """Copy a data-defined symbol size from the layer's Categorized
        symbology into a tab's Bubble Size controls (current tab by default).

        Returns the settings applied (see symbology_bridge.
        bubble_settings_from_layer) or None when there was nothing to apply.
        """
        if not self.use_layer_symbology.isEnabled():
            return None
        prefix = prefix or self._tab_bubble_prefix()
        if prefix is None:
            return None
        layer = QgsProject.instance().mapLayer(self.layer_combo.currentData())
        settings = symbology_bridge.bubble_settings_from_layer(layer, self._current_category_field())
        if not settings or not settings.get('size_field'):
            if settings and settings.get('note'):
                symbology_bridge.log(settings['note'])
            return None

        field_combo = getattr(self, f'{prefix}_bubble_field_combo')
        # One entry, or several joined by ' + ' (a sum exported by this plugin).
        terms = [t.strip() for t in settings['size_field'].split(_CheckableComboBox.SEPARATOR)]
        offered = [field_combo.itemText(i) for i in range(field_combo.count())]
        for term in terms:
            if term not in offered:
                # A layer field not offered on this tab (e.g. only elements
                # are listed): add it so it can be ticked.
                field_combo.addItem(term)
        field_combo.set_checked_items(terms)
        fit_popup_width(field_combo, extra=field_combo.INDICATOR_SIZE + 12)
        if settings.get('method'):
            labels = {method: label for label, method in BUBBLE_SCALE_METHODS.items()}
            getattr(self, f'{prefix}_bubble_scale_combo').setCurrentText(labels[settings['method']])
        for key, spin_name in (('min_size', 'min_size_spin'), ('max_size', 'max_size_spin')):
            if settings.get(key):
                spin = getattr(self, f'{prefix}_bubble_{spin_name}')
                spin.setValue(max(spin.minimum(), min(spin.maximum(), float(settings[key]))))
        if settings.get('note'):
            symbology_bridge.log(settings['note'])
        return settings

    def _export_styles_to_layer(self, parent, layer_id, field_name, categories,
                                category_styles, visible_state, bubble=None):
        """Apply a plot's category styles to its layer as a Categorized
        renderer, after confirmation. The previous layer style is kept in
        the layer's style manager so it can be restored.

        `bubble` is the plot's bubble sizing (see _compute_bubble_range), if
        any; it becomes a matching data-defined symbol size."""
        layer = QgsProject.instance().mapLayer(layer_id) if layer_id else None
        if layer is None:
            QMessageBox.warning(parent, 'Apply styles to layer',
                                'The layer this plot was made from is no longer available.')
            return
        if not field_name or layer.fields().indexOf(field_name) < 0:
            QMessageBox.warning(
                parent, 'Apply styles to layer',
                'This plot has no Category field on the layer, so its styles cannot '
                'be turned into a Categorized symbology.')
            return
        size_note = ''
        bubble_export = None
        if bubble:
            value_expression = self._bubble_value_expression(layer, bubble['size_field'])
            if value_expression:
                bubble_export = dict(bubble, value_expression=value_expression)
                size_note = (f"\n\nSymbol sizes will be data-defined from '{bubble['size_field']}', "
                             "matching the plot's bubble sizing.")
            else:
                size_note = (f"\n\nNote: the plot's bubble size field '{bubble['size_field']}' "
                             "could not be expressed on the layer, so symbol sizes are fixed.")
        reply = QMessageBox.question(
            parent, 'Apply styles to layer',
            f"Replace the symbology of layer '{layer.name()}' with a Categorized "
            f"symbology on '{field_name}', using the colours, markers and sizes of the "
            f"{len(categories)} plot categories?{size_note}\n\n"
            "The current layer style will be saved first, so you can switch back to it "
            "from Layer Properties > Symbology > Style.",
            QMessageBox_Yes | QMessageBox_No, QMessageBox_No)
        if reply != QMessageBox_Yes:
            return
        try:
            backup_name = symbology_bridge.apply_plot_styles_to_layer(
                layer, field_name, categories, category_styles, visible_state,
                bubble=bubble_export)
        except Exception as exc:
            QMessageBox.critical(parent, 'Apply styles to layer',
                                 f'Could not apply the plot styles to the layer:\n{exc}')
            return
        self._ensure_selected_on_top(layer)
        try:
            self.iface.layerTreeView().refreshLayerSymbology(layer.id())
        except Exception:  # nosec B110 - legend refresh is cosmetic only
            pass
        message = f"Plot styles applied to layer '{layer.name()}'."
        if backup_name:
            message += f"\n\nThe previous style was saved as \"{backup_name}\"."
        QMessageBox.information(parent, 'Apply styles to layer', message)

    def _category_field_label(self):
        """Return a clean template-key label for the current 'Category:' selection."""
        id_field = self.id_field_combo.currentData()
        if not id_field or id_field == NO_CATEGORY_OPTION:
            return NO_CATEGORY_LABEL
        return id_field

    def update_feature_list(self, layer):
        """Update the sample list.

        With a Category field chosen, each distinct category value is listed
        once (with its sample count) and selecting that row selects every
        sample in it, which makes picking groups from large datasets easy.
        With "no category", every feature is listed individually.

        If the layer has a QGIS selection, rows containing selected samples
        are highlighted and only those selected samples are carried by the
        row (shown as "n of m samples selected"), so a subsequent plot
        contains exactly what is selected on the map. Otherwise every row
        is selected, so a plot can be generated straight away.
        """
        self.feature_list.setUpdatesEnabled(False)
        # Rebuilding must not read as the user ticking rows.
        self.feature_list.blockSignals(True)
        self.feature_list.clear()
        id_field = self.id_field_combo.currentData()

        selected_ids = set(layer.selectedFeatureIds())
        field_names = [f.name() for f in layer.fields()]
        use_id_field = bool(id_field) and id_field in field_names

        # label -> [fids], in feature order
        groups = {}
        for feature in layer.getFeatures():
            fid = feature.id()
            if use_id_field:
                value = feature[id_field]
                if value is not None and value != NULL and str(value).strip() not in ('', 'NULL', 'None'):
                    label = str(value)
                else:
                    label = "(no value)"
            else:
                label = f"Feature {fid}"
            groups.setdefault(label, []).append(fid)

        items_to_select = []
        for label in sorted(groups, key=str.lower):
            all_fids = groups[label]
            picked_fids = [fid for fid in all_fids if fid in selected_ids]
            row_fids = picked_fids or all_fids

            if len(all_fids) == 1:
                text = label
            elif picked_fids and len(picked_fids) < len(all_fids):
                text = f"{label} ({len(picked_fids)} of {len(all_fids)} samples selected)"
            else:
                text = f"{label} ({len(all_fids)} samples)"

            item = QListWidgetItem(text)
            item.setData(Qt_UserRole, list(row_fids))
            self.feature_list.addItem(item)
            if picked_fids or not selected_ids:
                items_to_select.append(item)

        for item in items_to_select:
            item.setSelected(True)

        self.feature_list.blockSignals(False)
        self.feature_list.setUpdatesEnabled(True)

    def _on_list_selection_changed(self):
        """Rows ticked by the user become the QGIS selection, so the map and
        open plots follow. Every sample ticked means no selection, as on start."""
        layer = self._current_layer()
        if layer is None:
            return
        fids = self._selected_feature_ids()
        self._list_driving_selection = True
        try:
            if not fids or len(set(fids)) >= layer.featureCount():
                layer.removeSelection()
            else:
                layer.selectByIds(fids)
        finally:
            self._list_driving_selection = False

    # ------------------------------------------------------------------
    # Selection history (recall earlier selections of a layer)
    # ------------------------------------------------------------------
    # Each layer has a list of entries {'name': str, 'notes': str, 'fids': [int],
    # 'saved': bool}. Every selection made on the map or a plot adds one for this
    # session; saved ones (named by the user) also live on the layer as a custom
    # property, so they are stored in the QGIS project.

    SAVED_SELECTIONS_PROPERTY = 'geochem_plotting/saved_selections'
    MAX_UNSAVED_SELECTIONS = 30

    def _current_layer(self):
        layer_id = self.layer_combo.currentData()
        return QgsProject.instance().mapLayer(layer_id) if layer_id else None

    def _selection_entries(self, layer):
        """The layer's selection entries, loading saved ones on first use."""
        entries = self._selection_history.get(layer.id())
        if entries is None:
            entries = []
            try:
                stored = json.loads(layer.customProperty(self.SAVED_SELECTIONS_PROPERTY) or '[]')
            except (TypeError, ValueError):
                stored = []
            for item in stored:
                entries.append({'name': str(item.get('name', '')), 'notes': str(item.get('notes', '')),
                                'fids': [int(fid) for fid in item.get('fids', [])], 'saved': True})
            self._selection_history[layer.id()] = entries
        return entries

    def _store_saved_selections(self, layer):
        """Write the layer's saved selections to the layer (and so the project)."""
        saved = [{'name': e['name'], 'notes': e['notes'], 'fids': e['fids']}
                 for e in self._selection_entries(layer) if e['saved']]
        layer.setCustomProperty(self.SAVED_SELECTIONS_PROPERTY, json.dumps(saved))
        QgsProject.instance().setDirty(True)

    def _record_selection(self, layer, fids):
        """Add `fids` to the layer's history, unless already listed. Returns its entry."""
        entries = self._selection_entries(layer)
        fid_set = set(fids)
        for entry in entries:
            if set(entry['fids']) == fid_set:
                return entry
        entry = {'name': f"{len(fids)} samples, {datetime.now().strftime('%H:%M:%S')}",
                 'notes': '', 'fids': list(fids), 'saved': False}
        entries.append(entry)
        unsaved = [e for e in entries if not e['saved']]
        if len(unsaved) > self.MAX_UNSAVED_SELECTIONS:
            entries.remove(unsaved[0])
        return entry

    def _refresh_selection_combo(self, layer, current=None):
        """List the layer's selection entries, showing `current`."""
        self.selection_combo.clear()
        if layer is None:
            return
        entries = self._selection_entries(layer)
        for i, entry in enumerate(entries):
            text = f"★ {entry['name']} ({len(entry['fids'])})" if entry['saved'] else entry['name']
            self.selection_combo.addItem(text)
            if entry['notes']:
                self.selection_combo.setItemData(i, entry['notes'], Qt_ToolTipRole)
        self.selection_combo.setCurrentIndex(entries.index(current) if current in entries else -1)
        fit_popup_width(self.selection_combo)

    def _watch_layer_selection(self, layer):
        """Follow the selection of the layer shown in the plugin."""
        previous = self._selection_watched_layer
        if previous is layer:
            return
        if previous is not None:
            with contextlib.suppress(TypeError, RuntimeError):  # already disconnected or layer deleted
                previous.selectionChanged.disconnect(self._on_watched_selection_changed)
        self._selection_watched_layer = layer
        if layer is not None:
            layer.selectionChanged.connect(self._on_watched_selection_changed)

    def _on_watched_selection_changed(self, *_args):
        """Keep the sample list current and record new selections."""
        layer = self._current_layer()
        if layer is None:
            return
        if self._list_driving_selection:
            # Keep the rows as ticked, and no history entry per ticked row.
            self.selection_combo.setCurrentIndex(-1)
            return
        self.update_feature_list(layer)
        fids = layer.selectedFeatureIds()
        if self._restoring_selection:
            return
        self._refresh_selection_combo(layer, self._record_selection(layer, fids) if fids else None)

    def _restore_selection_at(self, index):
        """Select again the samples of the entry at `index` of the list."""
        layer = self._current_layer()
        if layer is None:
            return
        entries = self._selection_entries(layer)
        if not 0 <= index < len(entries):
            return
        self._restoring_selection = True
        try:
            layer.selectByIds(entries[index]['fids'])
        finally:
            self._restoring_selection = False
        self._refresh_selection_combo(layer, entries[index])

    def _step_selection(self, step):
        """Go back (-1) or forward (+1) through the layer's selections."""
        count = self.selection_combo.count()
        if count == 0:
            return
        index = self.selection_combo.currentIndex()
        target = (count - 1 if step < 0 else 0) if index < 0 else index + step
        self._restore_selection_at(max(0, min(count - 1, target)))

    def _ask_selection_details(self, name, notes):
        """Ask for a selection's name and notes; returns (name, notes) or None."""
        dialog = QDialog(self)
        dialog.setWindowTitle("Save selection")
        layout = QVBoxLayout(dialog)
        form = QFormLayout()
        name_edit = QLineEdit(name, dialog)
        notes_edit = QPlainTextEdit(notes, dialog)
        form.addRow("Name:", name_edit)
        form.addRow("Notes:", notes_edit)
        layout.addLayout(form)
        buttons = QDialogButtonBox(QDialogButtonBox_Ok | QDialogButtonBox_Cancel, dialog)
        buttons.accepted.connect(dialog.accept)
        buttons.rejected.connect(dialog.reject)
        layout.addWidget(buttons)
        if dialog.exec() != QDialog_Accepted or not name_edit.text().strip():
            return None
        return name_edit.text().strip(), notes_edit.toPlainText().strip()

    def save_current_selection(self):
        """Name the current selection and keep it with the layer."""
        layer = self._current_layer()
        if layer is None:
            QMessageBox.warning(self, "Warning", "Please select a valid layer.")
            return
        fids = layer.selectedFeatureIds() or self._selected_feature_ids()
        if not fids:
            QMessageBox.warning(self, "Warning", "Please select at least one sample.")
            return
        entry = self._record_selection(layer, fids)
        details = self._ask_selection_details(entry['name'] if entry['saved'] else '', entry['notes'])
        if details is None:
            self._refresh_selection_combo(layer, entry)
            return
        entry['name'], entry['notes'] = details
        entry['saved'] = True
        self._store_saved_selections(layer)
        self._refresh_selection_combo(layer, entry)

    def delete_listed_selection(self):
        """Remove the selection shown in the list (the samples stay selected)."""
        layer = self._current_layer()
        index = self.selection_combo.currentIndex()
        if layer is None or index < 0:
            return
        entries = self._selection_entries(layer)
        entry = entries.pop(index)
        if entry['saved']:
            self._store_saved_selections(layer)
        self._refresh_selection_combo(layer)

    # ------------------------------------------------------------------
    # Copy the selection to the clipboard
    # ------------------------------------------------------------------

    def _selected_features_for_copy(self):
        """(layer, features) of the samples selected in the sample list, or None."""
        layer = self._current_layer()
        fids = self._selected_feature_ids()
        if layer is None or not fids:
            QMessageBox.warning(self, "Warning", "Please select at least one sample.")
            return None
        return layer, [layer.getFeature(fid) for fid in fids]

    @staticmethod
    def _clipboard_cell(value):
        """A field value as clipboard text (no tabs/line breaks, NULL as empty)."""
        if value is None or value == NULL:
            return ''
        return ' '.join(str(value).split())

    def _copy_to_clipboard(self, text, description):
        QApplication.clipboard().setText(text)
        self.iface.messageBar().pushInfo("Geochemistry Plotting Tools", f"{description} copied to the clipboard.")

    def copy_selection_table(self):
        """Copy the selected samples' attribute table as tab-separated text."""
        selection = self._selected_features_for_copy()
        if selection is None:
            return
        layer, features = selection
        names = [field.name() for field in layer.fields()]
        lines = ['\t'.join(names)]
        for feature in features:
            lines.append('\t'.join(self._clipboard_cell(feature[name]) for name in names))
        self._copy_to_clipboard('\n'.join(lines), f"Attribute table of {len(features)} sample(s)")

    def copy_selection_labels(self):
        """Copy the "Add label" field's values of the selected samples as a
        QGIS expression, e.g. "Sample" IN ('TAR4-S001', 'TAR4-S005'), ready
        to paste into a filter or below a figure."""
        from qgis.core import QgsExpression
        selection = self._selected_features_for_copy()
        if selection is None:
            return
        layer, features = selection
        label_field = self.label_field_combo.currentData()
        if not label_field or layer.fields().indexOf(label_field) < 0:
            QMessageBox.warning(self, "Warning", "Please choose a field under \"Add label\".")
            return
        values = []
        for feature in features:
            value = feature[label_field]
            if value is None or value == NULL or value == '' or value in values:
                continue
            values.append(value)
        expression = '{} IN ({})'.format(QgsExpression.quotedColumnRef(label_field),
                                         ', '.join(QgsExpression.quotedValue(v) for v in values))
        self._copy_to_clipboard(expression, f"Expression with {len(values)} '{label_field}' label(s)")

    def _selected_feature_ids(self):
        """Feature ids carried by the selected rows of the sample list, in list order."""
        fids = []
        for i in range(self.feature_list.count()):
            item = self.feature_list.item(i)
            if item.isSelected():
                fids.extend(item.data(Qt_UserRole))
        return fids

    def _set_all_rows_selected(self, selected):
        self.feature_list.blockSignals(True)
        for i in range(self.feature_list.count()):
            self.feature_list.item(i).setSelected(selected)
        self.feature_list.blockSignals(False)

    def select_all_features(self):
        """Select every sample of the layer: rows only carry their selected
        samples while a QGIS selection exists, so that is cleared first."""
        layer = self._current_layer()
        if layer is not None and layer.selectedFeatureCount():
            layer.removeSelection()  # the list then rebuilds with all rows selected
        else:
            self._set_all_rows_selected(True)

    def deselect_all_features(self):
        """Untick every row, leaving any QGIS selection as it is."""
        self._set_all_rows_selected(False)

    def refresh_selection(self):
        """Refresh feature list from QGIS selection."""
        layer_id = self.layer_combo.currentData()
        if layer_id is None:
            return
        layer = QgsProject.instance().mapLayer(layer_id)
        if layer:
            self.update_feature_list(layer)

    def _build_fid_subset_string(self, layer, feature_ids):
        """Build a data-provider WHERE clause selecting exactly `feature_ids`.

        Prefers the layer's declared primary key field (robust for PostGIS/
        Spatialite/GeoPackage layers); falls back to OGR's special FID
        pseudo-column, which file-based providers (Shapefile, GeoPackage,
        CSV, ...) accept even without a declared primary key.
        """
        try:
            pk_indexes = layer.dataProvider().pkAttributeIndexes()
        except Exception:
            pk_indexes = []

        if pk_indexes:
            pk_field = layer.fields()[pk_indexes[0]].name()
            values = []
            for fid in feature_ids:
                feature = layer.getFeature(fid)
                if not feature.isValid():
                    continue
                val = feature[pk_field]
                if isinstance(val, (int, float)):
                    values.append(str(val))
                else:
                    values.append("'{}'".format(str(val).replace("'", "''")))
            if values:
                return '"{}" IN ({})'.format(pk_field, ','.join(values))

        id_list = ','.join(str(fid) for fid in feature_ids)
        return f"FID IN ({id_list})"

    def filter_layer_to_selection(self):
        """Restrict the current layer to only its currently-selected features.

        Uses the layer's own selection (e.g. set by lasso/rectangle-select on
        a plot), so subsequent plots, the sample list and the attribute table
        only see the selected samples.
        """
        layer_id = self.layer_combo.currentData()
        layer = QgsProject.instance().mapLayer(layer_id)
        if layer is None:
            QMessageBox.warning(self, "Warning", "Please select a valid layer.")
            return

        selected_ids = layer.selectedFeatureIds()
        if not selected_ids:
            QMessageBox.warning(self, "Warning",
                "No features are selected. Select samples in QGIS first "
                "(e.g. lasso/rectangle-select on a plot), then filter.")
            return

        # The layer's own filter (if any) is remembered, so "Clear Filter"
        # gives it back instead of removing every filter. Filtering again
        # keeps the filter that was there before the first one.
        previous = layer.subsetString()
        record = self._plugin_filters.get(layer.id())
        if record and record[0] == previous:
            previous = record[1]
        subset = self._build_fid_subset_string(layer, selected_ids)
        if not layer.setSubsetString(subset):
            QMessageBox.warning(self, "Filter failed",
                "Could not filter this layer's data source to the selection.\n"
                "This can happen with some data providers. As an alternative, "
                "use QGIS's Export > Save Selected Features As... to create a "
                "new layer from the selection.")
            return
        self._plugin_filters[layer.id()] = (subset, previous)

        self.update_feature_list(layer)
        QMessageBox.information(self, "Filter applied",
            f"Layer filtered to {len(selected_ids)} selected sample(s).\n"
            "Use \"Clear Filter\" to go back to "
            + ("the layer's previous filter." if previous else "all features."))

    @staticmethod
    def _short_expression(expression, limit=600):
        return expression if len(expression) <= limit else expression[:limit] + " …"

    def clear_layer_filter(self):
        """Undo "Filter Layer to Selected", giving back the layer's previous
        filter; a filter the plugin didn't set is only removed after a warning."""
        layer_id = self.layer_combo.currentData()
        layer = QgsProject.instance().mapLayer(layer_id)
        if layer is None:
            QMessageBox.warning(self, "Warning", "Please select a valid layer.")
            return
        current = layer.subsetString()
        if not current:
            QMessageBox.information(self, "No filter", "This layer isn't currently filtered.")
            return
        record = self._plugin_filters.get(layer.id())
        if record and record[0] == current:
            target = record[1]
            if target:
                text = ("Remove the \"Filter Layer to Selected\" filter and give back the "
                        "layer's previous filter?\n\n" + self._short_expression(target))
            else:
                text = "Remove the \"Filter Layer to Selected\" filter and show all features again?"
            reply = QMessageBox.question(self, "Clear Filter", text,
                                         QMessageBox_Yes | QMessageBox_No, QMessageBox_Yes)
        else:
            # Not set by this plugin: once removed it can't be recovered.
            target = ''
            reply = QMessageBox.warning(
                self, "Clear Filter",
                "This layer has its own filter, which was not set by \"Filter Layer to "
                "Selected\":\n\n" + self._short_expression(current) +
                "\n\nClearing it removes it from the layer for good (copy it from "
                "Layer Properties > Source first if you may need it again). "
                "To plot all the samples it lets through, click \"All\" instead.\n\n"
                "Remove this filter anyway?",
                QMessageBox_Yes | QMessageBox_No, QMessageBox_No)
        if reply != QMessageBox_Yes:
            return
        if not layer.setSubsetString(target):
            QMessageBox.warning(self, "Error", "Could not clear the filter on this layer.")
            return
        self._plugin_filters.pop(layer.id(), None)
        self.update_feature_list(layer)

    def get_element_order(self):
        """Get the element order for spider diagrams."""
        index = self.order_combo.currentIndex()
        if index == 3:
            return self.norm_combo.currentData(SPIDER_ORDER_ROLE) or list(self.get_normalization_values())
        return (REE_ORDER, EXTENDED_SPIDER_ORDER, EXTENDED_ORDER_ALT)[index]

    def get_normalization_info(self):
        """Get selected normalisation label and values for spider diagrams."""
        norm_values = self.norm_combo.currentData()
        norm_name = self.norm_combo.currentText()
        if norm_values is None:
            norm_name, norm_values = NORMALIZATION_OPTIONS[0]
        return norm_name, norm_values

    def get_normalization_values(self):
        """Get selected normalisation values."""
        return self.get_normalization_info()[1]

    def generate_plot(self):
        """Generate the selected plot type."""
        if not MATPLOTLIB_AVAILABLE:
            QMessageBox.critical(self, "Error", "matplotlib is not installed.")
            return

        layer_id = self.layer_combo.currentData()
        layer = QgsProject.instance().mapLayer(layer_id)
        if layer is None:
            QMessageBox.warning(self, "Warning", "Please select a valid layer.")
            return

        selected_fids = self._selected_feature_ids()
        if not selected_fids:
            QMessageBox.warning(self, "Warning", "Please select at least one sample.")
            return

        id_field = self.id_field_combo.currentData()
        use_category_field = bool(id_field) and id_field != NO_CATEGORY_OPTION
        self._last_bubble_info = None
        features = []
        sample_names = []
        for fid in selected_fids:
            feature = layer.getFeature(fid)
            features.append(feature)
            if use_category_field:
                sample_names.append(str(feature[id_field]))
            else:
                sample_names.append(NO_CATEGORY_LABEL)

        plt.ion()

        # Several ticked "Size by" entries are added together: warn first
        # if their units can't be reconciled.
        self._bubble_plan_cache = {}
        if not self._confirm_bubble_units(layer, self._tab_bubble_prefix()):
            return

        # Record which layer fields each element/oxide is read from, and
        # report them in the QGIS log so the field recognition can be checked.
        global _FIELD_USAGE
        _FIELD_USAGE = {}
        try:
            generate = {
                'spider': self.generate_spider_diagram,
                'discrim': self.generate_discrimination_diagram,
                'custom': self.generate_custom_xy_plot,
                'harker': self.generate_harker_diagrams,
                'tern': self.generate_custom_ternary_plot,
                'minerals': self.generate_minerals_plot,
                'petro': self.generate_petrophysics_plot,
            }[self._tab_bubble_prefix()]
            generate(layer, features, sample_names)
        finally:
            usage, _FIELD_USAGE = _FIELD_USAGE, None
            if usage:
                plot_name = self.tab_widget.tabText(self.tab_widget.currentIndex())
                symbology_bridge.log(
                    f"{plot_name} plot of layer '{layer.name()}' - fields used: " +
                    ', '.join(f"{element} ← {' / '.join(sorted(fields))}"
                              for element, fields in sorted(usage.items())))

    def generate_spider_diagram(self, layer, features, sample_names):
        """Generate spider diagram."""
        element_order = self.get_element_order()
        norm_name, norm_values = self.get_normalization_info()

        size_field, bubble_active, bubble_min_size, bubble_max_size, bubble_method = \
            self._read_bubble_controls('spider')
        size_data = [self._bubble_value(feature, layer, 'spider') if bubble_active else None
                    for feature in features]
        bubble_vmin = bubble_vmax = None
        if bubble_active:
            bubble_vmin, bubble_vmax, bubble_active = self._compute_bubble_range(
                'spider', size_data, [True] * len(size_data), bubble_method)

        missing_from_normalisation = [
            element for element in element_order
            if element not in norm_values or norm_values.get(element) is None or norm_values.get(element, 0) <= 0
        ]
        missing_from_dataset = []
        no_usable_values = []

        plot_data = []
        for feature_index, feature in enumerate(features):
            normalized_values = []
            for element in element_order:
                value = np.nan
                if find_element_field(layer, element) is None:
                    if element not in missing_from_dataset:
                        missing_from_dataset.append(element)
                    normalized_values.append(value)
                    continue

                # Auto-converts ppb/pct/oxide-wt% to elemental ppm as needed,
                # regardless of which unit or elemental/oxide form is present.
                raw_value = get_element_ppm(feature, layer, element)
                if raw_value is not None and raw_value > 0 and element in norm_values and norm_values[element] > 0:
                    value = raw_value / norm_values[element]
                normalized_values.append(value)
            plot_data.append(normalized_values)

        for element_index, element in enumerate(element_order):
            if element in missing_from_dataset or element in missing_from_normalisation:
                continue
            if not any(np.isfinite(values[element_index]) for values in plot_data):
                no_usable_values.append(element)

        warning_sections = []
        if missing_from_normalisation:
            warning_sections.append(
                "Missing from the selected normalisation ({}):\n{}".format(
                    norm_name, ", ".join(missing_from_normalisation)
                )
            )
        if missing_from_dataset:
            warning_sections.append(
                "Missing from the selected dataset/layer fields:\n{}".format(
                    ", ".join(missing_from_dataset)
                )
            )
        if no_usable_values:
            warning_sections.append(
                "Present in the dataset and the normalisation option, but with no usable positive values in the selected samples:\n{}".format(
                    ", ".join(no_usable_values)
                )
            )

        if warning_sections:
            QMessageBox.warning(
                self,
                "Incomplete spider-diagram normalisation",
                "Some elements cannot be plotted for the selected spider diagram.\n\n" + "\n\n".join(warning_sections)
            )

        fig, ax = plt.subplots(figsize=(12, 8))
        x_positions = np.arange(len(element_order))

        category_styles, unique_categories = self._build_default_category_styles(sample_names, default_fill='hollow')
        category_colors, category_markers, sample_colors, sample_markers = \
            self._category_arrays_from_styles(category_styles, sample_names)

        plotted_categories = set()
        line_to_fid = {}
        artist_registry = {}
        sample_line_markersizes = []

        for i, (values, name, feature) in enumerate(zip(plot_data, sample_names, features)):
            marker = sample_markers[i] if self.spider_markers.isChecked() else None
            color = sample_colors[i]
            label = name if name not in plotted_categories else None
            plotted_categories.add(name)

            if bubble_active:
                sv = size_data[i]
                area = (bubble_symbol_size(sv, bubble_vmin, bubble_vmax, bubble_min_size,
                                           bubble_max_size, bubble_method)
                        if sv is not None else bubble_min_size)
                line_markersize = math.sqrt(area)
            else:
                # 8 unless the category's size was imported from the layer.
                line_markersize = float(category_styles[name].get('markersize', 8)) \
                    if category_styles[name].get('source') == 'layer' else 8
            sample_line_markersizes.append(line_markersize)

            # Same fill as the category's legend entry and style panel.
            face = 'white' if category_styles[name].get('fill') == 'hollow' else color
            lines = ax.plot(x_positions, values, marker=marker, markersize=line_markersize, linewidth=1.5,
                   label=label, color=color, markerfacecolor=face if marker else None,
                   markeredgecolor=color, markeredgewidth=1.5)
            line_to_fid[lines[0]] = feature.id()
            artist_registry.setdefault(name, []).append({'artist': lines[0], 'role': 'marker'})

        ax.set_yscale('log')
        ax.set_xlim(-0.5, len(element_order) - 0.5)
        # 0.1-1000 unless the data reach beyond (e.g. ore-grade samples over a
        # reference material), widened to whole decades.
        finite = np.asarray(plot_data, dtype=float)
        finite = finite[np.isfinite(finite) & (finite > 0)]
        y_low, y_high = 0.1, 1000.0
        if finite.size:
            y_low = min(y_low, 10 ** math.floor(math.log10(finite.min())))
            y_high = max(y_high, 10 ** math.ceil(math.log10(finite.max())))
        ax.set_ylim(y_low, y_high)
        ax.set_xticks(x_positions)
        many = len(element_order) > 30
        ax.set_xticklabels(element_order, fontsize=8 if many else 10, rotation=90 if many else 0)

        # Only the reservoir (e.g. "Chondrite"): the full reference is in the
        # title, and the full name is longer than the axes are tall.
        reservoir = re.sub(r'\s*\([^()]*\d{4}[^()]*\)$', '', norm_name.split(' - ')[0])
        ax.set_ylabel(f"Sample / {reservoir}", fontsize=12)
        ax.yaxis.set_major_formatter(ticker.ScalarFormatter())
        ax.yaxis.set_major_locator(ticker.LogLocator(base=10.0, numticks=10))
        ax.grid(True, which='major', axis='y', linestyle='-', alpha=0.3)
        ax.grid(True, which='minor', axis='y', linestyle=':', alpha=0.2)

        # A sample counts as plotted only if something of it is visible:
        # missing elements leave gaps in its line, so it needs one usable
        # value with markers on, or two adjacent ones (a line segment)
        # without markers.
        markers_on = self.spider_markers.isChecked()
        plotted_names = []
        for values, name in zip(plot_data, sample_names):
            finite = np.isfinite(np.asarray(values, dtype=float))
            if finite.any() if markers_on else np.any(finite[:-1] & finite[1:]):
                plotted_names.append(name)
        n_samples = len(plotted_names)
        ax.set_title(f'Multi-Element Spider Diagram (n={n_samples})\nNormalised to {norm_name}', fontsize=14)

        stats_registry, envelope_registry = _build_spider_stat_artists(
            ax, x_positions, plot_data, sample_names, category_colors, category_markers,
            markers_enabled=self.spider_markers.isChecked(),
            sample_markersizes=sample_line_markersizes if bubble_active else None)

        category_counts = category_count_pairs(sample_names, plotted_names)
        export_legend_artists = {}
        category_legend_obj = None
        if self.spider_legend.isChecked():
            export_legend_artists = self._build_category_legend(
                ax, unique_categories, category_styles, category_counts,
                bbox_to_anchor=(0.5, -0.12), fontsize=9)
            category_legend_obj = ax.get_legend()

        if bubble_active:
            self._add_bubble_size_legend(
                ax, bubble_vmin, bubble_vmax, bubble_min_size, bubble_max_size, bubble_method,
                self._bubble_label(layer, self._tab_bubble_prefix()), category_legend_obj)

        self._apply_title_prefix(ax)
        self._apply_colour_by(fig, ax, layer, line_to_fid=line_to_fid, legend_artists=export_legend_artists)
        plt.tight_layout()
        fig.subplots_adjust(bottom=0.25)
        fit_figure_layout(fig, ax)
        plt.show()
        self._attach_spider_selection(fig, line_to_fid, layer.id())
        self._open_category_panel(
            fig, artist_registry, category_counts=category_counts, category_styles=category_styles,
            style_template_key=self._category_field_label(), export_legend_artists=export_legend_artists,
            title='Spider Diagram Categories', bubble_active=bubble_active,
            stats_registry=stats_registry, envelope_registry=envelope_registry,
            restyle_layer_categories=False)
        self.current_fig = fig

    def _current_diagram_class(self):
        """Diagram class picked in the Discrimination/Classification tab."""
        return ALL_DIAGRAMS.get(self.diagram_combo.currentData()) or ALL_DIAGRAMS[DEFAULT_DIAGRAM]

    def _populate_diagram_combo(self):
        """Fill the Diagram dropdown with the diagrams of the selected group."""
        items = dict(DIAGRAM_GROUPS).get(self.diagram_group_combo.currentData(), [])
        self.diagram_combo.blockSignals(True)
        self.diagram_combo.clear()
        for display_name, key in items:
            self.diagram_combo.addItem(display_name, key)
            self.diagram_combo.setItemData(self.diagram_combo.count() - 1,
                                           diagram_tooltip(ALL_DIAGRAMS[key]), Qt_ToolTipRole)
        self.diagram_combo.blockSignals(False)
        fit_popup_width(self.diagram_combo)
        self._update_diagram_info()

    def _update_diagram_info(self):
        diagram_class = self._current_diagram_class()
        self.diagram_info.setText(f"{diagram_class.reference} · field: {diagram_class.field_name}")
        tooltip = diagram_tooltip(diagram_class)
        self.diagram_info.setToolTip(tooltip)
        self.diagram_combo.setToolTip(tooltip)

    def select_diagram(self, key, show_tab=True):
        """Select diagram `key` (see ALL_DIAGRAMS) in the Discrimination/
        Classification tab, showing the tab if `show_tab`. Returns success."""
        for group_index, (_, items) in enumerate(DIAGRAM_GROUPS):
            for item_index, (_, item_key) in enumerate(items):
                if item_key == key:
                    self.diagram_group_combo.setCurrentIndex(group_index)
                    self.diagram_combo.setCurrentIndex(item_index)
                    if show_tab:
                        self.tab_widget.setCurrentIndex(1)
                    return True
        return False

    def open_workflow(self):
        """Open the guided workflow chosen in the Workflows section."""
        workflow = workflows.WORKFLOWS[self.workflow_combo.currentIndex()]
        dialog = workflows.WorkflowDialog(self, workflow)
        dialog.show()
        # Closed dialogs are deleted (WA_DeleteOnClose): keep references to the open ones only.
        self._workflow_dialogs = [d for d in getattr(self, '_workflow_dialogs', [])
                                  if not sip.isdeleted(d) and d.isVisible()] + [dialog]

    def _prepare_diagram_for_run(self, diagram_class, layer):
        """First-screening + option wiring shared by 'Generate Diagram' and
        'Classify Layer' for discrimination-diagram classes.

        Sets `diagram_class.bdl_as_zero` from the Discrimination tab's
        checkbox for diagram classes that support it, and, for diagram
        classes that declare `check_data_availability`, warns up front if
        any required oxide has no usable field anywhere in the layer
        (as an oxide wt% field or a convertible elemental/ppm field) - such
        oxides make every point on the diagram unclassifiable, not just some.

        Returns False if the user cancels after seeing the warning (run
        should be aborted), True otherwise.
        """
        if hasattr(diagram_class, 'bdl_as_zero'):
            diagram_class.bdl_as_zero = self.discrim_bdl_as_zero.isChecked()

        if hasattr(diagram_class, 'check_data_availability'):
            missing = diagram_class.check_data_availability(layer)
            if missing:
                reply = QMessageBox.warning(
                    self, "Missing Required Geochemical Data",
                    f"Layer '{layer.name()}' has no usable field (in any unit, as element "
                    f"or oxide) for the following variable(s) "
                    f"required by '{diagram_class.name}':\n\n" + "\n".join(missing) +
                    "\n\nEvery point will be excluded from this diagram until these "
                    "are available. Continue anyway?",
                    QMessageBox_Ok | QMessageBox_Cancel, QMessageBox_Cancel)
                if reply != QMessageBox_Ok:
                    return False
        return True

    def add_classification_field(self):
        """Add or update a classification field on the layer for the current discrimination diagram."""
        layer_id = self.layer_combo.currentData()
        layer = QgsProject.instance().mapLayer(layer_id)
        if layer is None:
            QMessageBox.warning(self, "Warning", "Please select a valid layer.")
            return

        if self._tab_bubble_prefix() == 'minerals':
            diagram_class = MINERALS_DIAGRAMS[self.minerals_combo.currentText()]
        else:
            diagram_class = self._current_diagram_class()
        self.classify_layer(layer, diagram_class)

    def classify_layer(self, layer, diagram_class, show_message=True):
        """Write the field each feature of `layer` falls in on `diagram_class`
        to the diagram's classification field (NULL outside all fields), and
        pick that field as the Category. Returns the field name, or None if
        the run was cancelled or failed."""
        if not self._prepare_diagram_for_run(diagram_class, layer):
            return None
        labels = {feature.id(): diagram_class.classify_point(
                      *diagram_class.calculate_coordinates(feature, layer))
                  for feature in layer.getFeatures()}
        field_name = diagram_class.field_name
        if not self.write_text_field(layer, field_name, labels):
            return None
        if show_message:
            n_classified = sum(label is not None for label in labels.values())
            QMessageBox.information(
                self, "Classification Complete",
                f"Field '{field_name}' written to layer '{layer.name()}'.\n"
                f"{n_classified} of {len(labels)} features assigned a domain label.\n"
                f"Features outside all known fields have NULL.")
        self.use_category_field(field_name)
        return field_name

    def write_text_field(self, layer, field_name, values):
        """Write {feature id: text or None} to the text field `field_name` of
        `layer` (created if needed). Returns True on success."""
        if not layer.isEditable() and not layer.startEditing():
            QMessageBox.critical(self, "Error",
                f"Cannot edit layer '{layer.name()}'. Make sure it is not read-only.")
            return False
        if layer.fields().indexOf(field_name) < 0:
            layer.addAttribute(QgsField(field_name, QVariant.String, len=64))
            layer.updateFields()
        field_idx = layer.fields().indexOf(field_name)
        if field_idx < 0:
            QMessageBox.critical(self, "Error", f"Could not create field '{field_name}'.")
            layer.rollBack()
            return False
        for fid, value in values.items():
            layer.changeAttributeValue(fid, field_idx, NULL if value is None else value)
        if not layer.commitChanges():
            QMessageBox.critical(self, "Error",
                f"Could not save field '{field_name}':\n" + "\n".join(layer.commitErrors()))
            layer.rollBack()
            return False
        layer.updateFields()
        return True

    def use_category_field(self, field_name):
        """Add `field_name` to the Category dropdown if needed and select it."""
        if self.id_field_combo.findData(field_name) < 0:
            self.id_field_combo.addItem(field_name, field_name)
        self.id_field_combo.setCurrentIndex(self.id_field_combo.findData(field_name))

    def add_ree_lambda_fields(self):
        """Add (or update) the O'Neill (2016) REE shape coefficient fields
        lambda0-lambda4 for the samples selected in the list. Other features
        are left unchanged; selected samples whose REE can't define the
        pattern are set to NULL."""
        layer = QgsProject.instance().mapLayer(self.layer_combo.currentData())
        if layer is None:
            QMessageBox.warning(self, "Warning", "Please select a valid layer.")
            return
        selected_fids = self._selected_feature_ids()
        if not selected_fids:
            QMessageBox.warning(self, "Warning", "Please select at least one sample.")
            return

        available = [e for e in ree_lambdas.FIT_ELEMENTS if find_element_field(layer, e) is not None]
        reason = ree_lambdas.missing_data_reason(available)
        if reason is not None:
            QMessageBox.warning(
                self, "Not Enough REE Data",
                f"The REE shape coefficients can't be calculated for layer '{layer.name()}'.\n\n"
                f"REE fields found (Eu excluded): {', '.join(available) or 'none'}.\n"
                f"At least {ree_lambdas.MIN_FIT_ELEMENTS} are needed, including one of La-Nd "
                "and one of Er-Lu.")
            return

        global _FIELD_USAGE
        _FIELD_USAGE = {}
        results = {}
        skipped = Counter()
        try:
            for fid in selected_fids:
                feature = layer.getFeature(fid)
                concentrations = {e: get_element_ppm(feature, layer, e) for e in available}
                lambdas, reason = ree_lambdas.fit_lambdas(concentrations)
                results[fid] = lambdas
                if lambdas is None:
                    skipped[reason] += 1
        finally:
            usage, _FIELD_USAGE = _FIELD_USAGE, None
        if usage:
            symbology_bridge.log(
                f"REE shape coefficients of layer '{layer.name()}' - fields used: " +
                ', '.join(f"{element} ← {' / '.join(sorted(fields))}"
                          for element, fields in sorted(usage.items())))

        if not layer.isEditable():
            if not layer.startEditing():
                QMessageBox.critical(self, "Error",
                    f"Cannot edit layer '{layer.name()}'. Make sure it is not read-only.")
                return

        for field_name in ree_lambdas.FIELD_NAMES:
            if layer.fields().indexOf(field_name) < 0:
                layer.addAttribute(QgsField(field_name, QVariant.Double))
        layer.updateFields()
        field_indices = [layer.fields().indexOf(name) for name in ree_lambdas.FIELD_NAMES]
        if any(idx < 0 for idx in field_indices):
            QMessageBox.critical(self, "Error", "Could not create the λ fields on this layer.")
            layer.rollBack()
            return

        for fid, lambdas in results.items():
            values = lambdas if lambdas is not None else [NULL] * len(field_indices)
            for idx, value in zip(field_indices, values):
                layer.changeAttributeValue(fid, idx, value)

        if not layer.commitChanges():
            QMessageBox.critical(self, "Error",
                "Could not save the λ fields:\n" + "\n".join(layer.commitErrors()))
            layer.rollBack()
            return
        layer.updateFields()

        n_done = len(results) - sum(skipped.values())
        message = (f"Fields {', '.join(ree_lambdas.FIELD_NAMES)} written to layer "
                   f"'{layer.name()}' for {n_done} of {len(results)} selected samples "
                   f"({ree_lambdas.REFERENCE}, CI-normalised, Eu excluded).")
        if skipped:
            message += "\n\nLeft empty (not enough REE data):\n" + "\n".join(
                f"  {count} sample(s): {reason}" for reason, count in skipped.most_common())
        QMessageBox.information(self, "REE Shape Coefficients", message)

    def generate_discrimination_diagram(self, layer, features, sample_names):
        """Generate discrimination diagram."""
        diagram_class = self._current_diagram_class()

        if not self._prepare_diagram_for_run(diagram_class, layer):
            return

        size_field, bubble_active, bubble_min_size, bubble_max_size, bubble_method = \
            self._read_bubble_controls('discrim')

        data = []
        size_data = []
        for feature in features:
            coords = diagram_class.calculate_coordinates(feature, layer)
            data.append(coords)
            size_data.append(self._bubble_value(feature, layer, self._tab_bubble_prefix()) if bubble_active else None)

        valid_count = sum(1 for coords in data if coords[0] is not None)

        # Build pts_data and fid_list for selection (handles both binary and ternary)
        pts_data = []
        fid_list = []
        valid_mask = []
        for coords, feature in zip(data, features):
            if coords[0] is None:
                valid_mask.append(False)
                continue
            if len(coords) == 3:
                if coords[2] is None:
                    valid_mask.append(False)
                    continue
                x, y = ternary_to_cartesian(*coords)
            else:
                if coords[1] is None:
                    valid_mask.append(False)
                    continue
                x, y = coords[0], coords[1]
            valid_mask.append(True)
            pts_data.append((x, y))
            fid_list.append(feature.id())

        bubble_vmin = bubble_vmax = None
        if bubble_active:
            bubble_vmin, bubble_vmax, bubble_active = self._compute_bubble_range(
                'discrim', size_data, valid_mask, bubble_method)
        sample_sizes = None
        if bubble_active:
            sample_sizes = [
                bubble_symbol_size(v, bubble_vmin, bubble_vmax, bubble_min_size, bubble_max_size, bubble_method)
                if v is not None else bubble_min_size
                for v in size_data
            ]

        category_styles, unique_categories = self._build_default_category_styles(sample_names)
        category_colors, category_markers, sample_colors, sample_markers = \
            self._category_arrays_from_styles(category_styles, sample_names)

        fig, ax = plt.subplots(figsize=(10, 8))
        fid_to_scatter, category_artists = diagram_class.plot(ax, data, sample_names,
                          show_legend=self.discrim_legend.isChecked(),
                          show_category_legend=self.discrim_category_legend.isChecked(),
                          sample_colors=sample_colors, category_colors=category_colors,
                          sample_markers=sample_markers, category_markers=category_markers,
                          n_samples=valid_count, fids=fid_list, sample_sizes=sample_sizes)
        artist_registry = {cat: [{'artist': a, 'role': 'scatter'} for a in arts]
                           for cat, arts in category_artists.items()}
        export_legend_artists = self._extract_legend_artists(ax.get_legend())
        if bubble_active:
            self._add_bubble_size_legend(
                ax, bubble_vmin, bubble_vmax, bubble_min_size, bubble_max_size, bubble_method,
                self._bubble_label(layer, self._tab_bubble_prefix()), ax.get_legend())
        self._apply_title_prefix(ax)
        self._apply_colour_by(fig, ax, layer, fid_to_scatter=fid_to_scatter, legend_artists=export_legend_artists)
        plt.tight_layout()
        fig.subplots_adjust(bottom=0.2)
        fit_figure_layout(fig, ax)
        plt.show()
        self._attach_scatter_selection(fig, ax, pts_data, fid_list, fid_to_scatter, layer.id())
        valid_names = [name for name, valid in zip(sample_names, valid_mask) if valid]
        valid_sizes = [s for s, valid in zip(sample_sizes, valid_mask) if valid] if sample_sizes else None
        stat_groups = _build_cat_groups_from_points(
            pts_data, valid_names, category_colors, category_markers, sizes=valid_sizes)
        stats_registry, envelope_registry = _build_xy_stat_artists(ax, stat_groups)
        self._open_category_panel(
            fig, artist_registry, category_counts=category_count_pairs(sample_names, valid_names),
            category_styles=category_styles,
            style_template_key=self._category_field_label(), export_legend_artists=export_legend_artists,
            title='Discrimination Diagram Categories', bubble_active=bubble_active,
            stats_registry=stats_registry, envelope_registry=envelope_registry)
        self.current_fig = fig

    def generate_minerals_plot(self, layer, features, sample_names):
        """Generate the selected mineral classification plot."""
        minerals_name = self.minerals_combo.currentText()
        minerals_class = MINERALS_DIAGRAMS[minerals_name]

        size_field, bubble_active, bubble_min_size, bubble_max_size, bubble_method = \
            self._read_bubble_controls('minerals')

        data = []
        size_data = []
        for feature in features:
            coords = minerals_class.calculate_coordinates(feature, layer)
            data.append(coords)
            size_data.append(self._bubble_value(feature, layer, self._tab_bubble_prefix()) if bubble_active else None)

        valid_count = sum(1 for coords in data if coords[0] is not None)
        if valid_count == 0:
            QMessageBox.warning(self, "Warning",
                "No valid data points. Layer needs La, Ce, Pr, Nd, Sr and Y fields\n"
                "(element names such as Sr_Strontium, or isotope names such as Sr88, Y89, La139).")
            return

        pts_data = []
        fid_list = []
        valid_mask = []
        for coords, feature in zip(data, features):
            if coords[0] is None or coords[1] is None:
                valid_mask.append(False)
                continue
            valid_mask.append(True)
            pts_data.append((coords[0], coords[1]))
            fid_list.append(feature.id())

        bubble_vmin = bubble_vmax = None
        if bubble_active:
            bubble_vmin, bubble_vmax, bubble_active = self._compute_bubble_range(
                'minerals', size_data, valid_mask, bubble_method)
        sample_sizes = None
        if bubble_active:
            sample_sizes = [
                bubble_symbol_size(v, bubble_vmin, bubble_vmax, bubble_min_size, bubble_max_size, bubble_method)
                if v is not None else bubble_min_size
                for v in size_data
            ]

        category_styles, unique_categories = self._build_default_category_styles(sample_names)
        category_colors, category_markers, sample_colors, sample_markers = \
            self._category_arrays_from_styles(category_styles, sample_names)

        fig, ax = plt.subplots(figsize=(10, 8))
        fid_to_scatter, category_artists = minerals_class.plot(
            ax, data, sample_names,
            show_legend=self.minerals_legend.isChecked(),
            show_category_legend=self.minerals_category_legend.isChecked(),
            sample_colors=sample_colors, category_colors=category_colors,
            sample_markers=sample_markers, category_markers=category_markers,
            n_samples=valid_count, fids=fid_list, sample_sizes=sample_sizes)
        artist_registry = {cat: [{'artist': a, 'role': 'scatter'} for a in arts]
                           for cat, arts in category_artists.items()}
        export_legend_artists = self._extract_legend_artists(ax.get_legend())
        if bubble_active:
            self._add_bubble_size_legend(
                ax, bubble_vmin, bubble_vmax, bubble_min_size, bubble_max_size, bubble_method,
                self._bubble_label(layer, self._tab_bubble_prefix()), ax.get_legend())
        self._apply_title_prefix(ax)
        self._apply_colour_by(fig, ax, layer, fid_to_scatter=fid_to_scatter, legend_artists=export_legend_artists)
        plt.tight_layout()
        fig.subplots_adjust(bottom=0.2)
        fit_figure_layout(fig, ax)
        plt.show()
        self._attach_scatter_selection(fig, ax, pts_data, fid_list, fid_to_scatter, layer.id())
        valid_names = [name for name, valid in zip(sample_names, valid_mask) if valid]
        valid_sizes = [s for s, valid in zip(sample_sizes, valid_mask) if valid] if sample_sizes else None
        stat_groups = _build_cat_groups_from_points(
            pts_data, valid_names, category_colors, category_markers, sizes=valid_sizes)
        stats_registry, envelope_registry = _build_xy_stat_artists(ax, stat_groups)
        self._open_category_panel(
            fig, artist_registry, category_counts=category_count_pairs(sample_names, valid_names),
            category_styles=category_styles,
            style_template_key=self._category_field_label(), export_legend_artists=export_legend_artists,
            title='Mineral Classification Categories', bubble_active=bubble_active,
            stats_registry=stats_registry, envelope_registry=envelope_registry)
        self.current_fig = fig

    def generate_petrophysics_plot(self, layer, features, sample_names):
        """Generate petrophysics scatter plot (density vs magnetic susceptibility)."""
        import math

        x_field = self.petro_x_field_combo.currentText()
        y_field = self.petro_y_field_combo.currentText()

        if not x_field or not y_field:
            QMessageBox.warning(self, "Warning", "Please select fields for both axes.")
            return

        # Density (X) scaling
        x_unit_idx = self.petro_x_unit_combo.currentIndex()
        if x_unit_idx == 2:     # SI (÷ 1000)
            x_factor = 1.0 / 1000.0
            x_unit_label = " (SI, kg/m³)"
        else:                   # No Scaling or CGS — both use raw value
            x_factor = 1.0
            x_unit_label = " (CGS, g/cm³)" if x_unit_idx == 1 else ""

        # Magnetic susceptibility (Y) scaling
        y_unit_idx = self.petro_y_unit_combo.currentIndex()
        if y_unit_idx == 1:     # CGS (× 4π)
            y_factor = 4.0 * math.pi
            y_unit_label = " (CGS)"
        elif y_unit_idx == 3:   # SI ×10⁻³
            y_factor = 1e-3
            y_unit_label = " (SI ×10⁻³)"
        else:                   # No Scaling or SI — both use raw value
            y_factor = 1.0
            y_unit_label = " (SI)" if y_unit_idx == 2 else ""

        size_field, bubble_active, bubble_min_size, bubble_max_size, bubble_method = \
            self._read_bubble_controls('petro')

        x_data, y_data, size_data = [], [], []
        valid_count = 0
        for feature in features:
            try:
                xv = feature[x_field]
                xv = float(xv) * x_factor if xv is not None and xv != NULL else None
            except (ValueError, TypeError):
                xv = None
            try:
                yv = feature[y_field]
                yv = float(yv) * y_factor if yv is not None and yv != NULL else None
            except (ValueError, TypeError):
                yv = None
            x_data.append(xv)
            y_data.append(yv)
            sv = self._bubble_value(feature, layer, 'petro', raw_fields=True) if bubble_active else None
            size_data.append(sv)
            if xv is not None and yv is not None:
                valid_count += 1

        if valid_count == 0:
            QMessageBox.warning(self, "Warning", "No valid data points to plot.")
            return

        valid_mask = [x is not None and y is not None for x, y in zip(x_data, y_data)]
        bubble_vmin = bubble_vmax = None
        if bubble_active:
            bubble_vmin, bubble_vmax, bubble_active = self._compute_bubble_range(
                'petro', size_data, valid_mask, bubble_method)

        category_styles, unique_categories = self._build_default_category_styles(sample_names)
        category_colors, category_markers, sample_colors, sample_markers = \
            self._category_arrays_from_styles(category_styles, sample_names)

        fig, ax = plt.subplots(figsize=(12, 9))

        ax.set_yscale('log')

        default_markers = ['o', 's', '^', 'D', 'v', '<', '>', 'p', 'h', '*']
        plotted_categories = set()
        pts_data, fid_list = [], []
        fid_to_scatter = {}
        artist_registry = {}

        cat_groups = {}
        for i, (x, y, name, feature) in enumerate(zip(x_data, y_data, sample_names, features)):
            if x is None or y is None:
                continue
            color = sample_colors[i] if i < len(sample_colors) else sample_colors[i % len(sample_colors)]
            marker = sample_markers[i] if sample_markers else default_markers[i % len(default_markers)]
            cat_key = (name, marker) if self.petro_markers.isChecked() else name
            if cat_key not in cat_groups:
                cat_groups[cat_key] = {'xs': [], 'ys': [], 'fids': [], 'colors': [], 'sizes': [],
                                       'marker': marker, 'name': name}
            g = cat_groups[cat_key]
            g['xs'].append(x); g['ys'].append(y)
            g['fids'].append(feature.id()); g['colors'].append(color)
            if bubble_active:
                sv = size_data[i]
                size = (bubble_symbol_size(sv, bubble_vmin, bubble_vmax, bubble_min_size,
                                           bubble_max_size, bubble_method)
                        if sv is not None else bubble_min_size)
            else:
                size = 80
            g['sizes'].append(size)
            pts_data.append((x, y))
            fid_list.append(feature.id())

        for g in cat_groups.values():
            label = None
            if self.petro_legend.isChecked() and g['name'] not in plotted_categories:
                label = g['name']
                plotted_categories.add(g['name'])
            scatter_kw = dict(s=g['sizes'], c=g['colors'], edgecolors='black',
                              linewidths=0.5, zorder=10, label=label)
            if self.petro_markers.isChecked():
                scatter_kw['marker'] = g['marker']
            sc = ax.scatter(g['xs'], g['ys'], **scatter_kw)
            artist_registry.setdefault(g['name'], []).append({'artist': sc, 'role': 'scatter'})
            for local_idx, fid in enumerate(g['fids']):
                fid_to_scatter[fid] = (sc, local_idx)

        stats_registry, envelope_registry = _build_xy_stat_artists(ax, cat_groups)

        ax.set_xlabel(f"{x_field}{x_unit_label}", fontsize=12)
        ax.set_ylabel(f"{y_field}{y_unit_label}", fontsize=12)
        ax.set_title(f"{y_field} vs {x_field} (n={valid_count})", fontsize=14)
        ax.grid(True, alpha=0.3)

        category_counts = category_count_pairs(
            sample_names, [name for name, valid in zip(sample_names, valid_mask) if valid])
        export_legend_artists = {}
        category_legend_obj = None
        if self.petro_legend.isChecked() and unique_categories:
            export_legend_artists = self._build_category_legend(
                ax, unique_categories, category_styles, category_counts,
                bbox_to_anchor=(0.5, -0.12), fontsize=8)
            category_legend_obj = ax.get_legend()

        if bubble_active:
            self._add_bubble_size_legend(
                ax, bubble_vmin, bubble_vmax, bubble_min_size, bubble_max_size, bubble_method,
                self._bubble_label(layer, self._tab_bubble_prefix()), category_legend_obj)

        self._apply_title_prefix(ax)
        self._apply_colour_by(fig, ax, layer, fid_to_scatter=fid_to_scatter, legend_artists=export_legend_artists)
        plt.tight_layout()
        fig.subplots_adjust(bottom=0.2)
        fit_figure_layout(fig, ax)
        plt.show()
        self._attach_scatter_selection(fig, ax, pts_data, fid_list, fid_to_scatter, layer.id())
        self._open_category_panel(
            fig, artist_registry, category_counts=category_counts, category_styles=category_styles,
            style_template_key=self._category_field_label(), export_legend_artists=export_legend_artists,
            title='Petrophysics Categories', bubble_active=bubble_active,
            stats_registry=stats_registry, envelope_registry=envelope_registry)
        self.current_fig = fig

    def _apply_bdl_substitution(self, value):
        """Substitute a below-detection-limit code (a negative value) with a
        positive proxy, per the Custom XY tab's Data Preprocessing settings.

        Returns `value` unchanged if it's None, non-negative, or the
        "Treat negative values..." checkbox is off - i.e. by default
        negative values pass through untouched rather than being discarded,
        so plots can show them as literal (negative) numbers if desired.
        """
        if value is None or value >= 0:
            return value
        if not self.custom_bdl_enabled.isChecked():
            return value
        detection_limit = abs(value)
        method = self.custom_bdl_method_combo.currentText()
        if method == 'Half of detection limit':
            return detection_limit / 2.0
        if method == 'Detection limit':
            return detection_limit
        if method == 'Random value (0 to detection limit)':
            return random.uniform(0.0, detection_limit)  # nosec B311 - statistical substitution for BDL values, not security-sensitive
        if method == 'Fixed value':
            return self.custom_bdl_fixed_spin.value()
        return value

    def _review_custom_xy_negatives(self):
        """Summarise negative (below-detection-limit-coded) values found in
        the currently selected samples, for the X/Y fields chosen in the
        Plot Setup sub-tab, and plot a histogram of their magnitudes
        (i.e. the encoded detection limits) to help choose a substitution.
        """
        layer_id = self.layer_combo.currentData()
        layer = QgsProject.instance().mapLayer(layer_id)
        if layer is None:
            QMessageBox.warning(self, "Warning", "Please select a valid layer.")
            return

        selected_fids = self._selected_feature_ids()
        if not selected_fids:
            QMessageBox.warning(self, "Warning", "Please select at least one sample.")
            return
        features = [layer.getFeature(fid) for fid in selected_fids]

        fields = [f for f in dict.fromkeys(
            self.x_num_combo.checked_items() + self.x_denom_combo.checked_items() +
            self.y_num_combo.checked_items() + self.y_denom_combo.checked_items()
        ) if f not in ('1 (none)', 'Mg#')]

        if not fields:
            self.custom_bdl_review_label.setText("No fields selected to review.")
            return

        summary_lines = []
        detection_limits_by_field = {}
        for field in fields:
            values = [get_custom_element_value(feature, layer, field) for feature in features]
            negatives = [v for v in values if v is not None and v < 0]
            if negatives:
                dls = [abs(v) for v in negatives]
                summary_lines.append(
                    f"{field}: {len(negatives)} of {len(features)} sample(s) negative, "
                    f"detection limit range {min(dls):.4g}–{max(dls):.4g}")
                detection_limits_by_field[field] = dls
            else:
                summary_lines.append(f"{field}: no negative values found")

        self.custom_bdl_review_label.setText("\n".join(summary_lines))
        self.custom_bdl_review_label.setStyleSheet("color: black;")

        if detection_limits_by_field:
            fig, ax = plt.subplots(figsize=(8, 5))
            for field, dls in detection_limits_by_field.items():
                ax.hist(dls, bins=min(20, max(5, len(dls))), alpha=0.6, label=field, edgecolor='black')
            ax.set_xlabel("Detection limit (|value|)")
            ax.set_ylabel("Sample count")
            ax.set_title("Detection limits encoded by negative values")
            ax.legend()
            plt.tight_layout()
            plt.show()

    def generate_custom_xy_plot(self, layer, features, sample_names):
        """Generate custom XY plot.

        Each numerator/denominator is a list of ticked entries, added
        together (e.g. Na2O + K2O); see custom_sum_plan() for units.
        """
        x_num = self.x_num_combo.checked_items()
        x_denom = self.x_denom_combo.checked_items() or ['1 (none)']
        y_num = self.y_num_combo.checked_items()
        y_denom = self.y_denom_combo.checked_items() or ['1 (none)']

        if not x_num or not y_num:
            QMessageBox.warning(self, "Warning", "Please select X and Y fields.")
            return

        size_field, bubble_active, bubble_min_size, bubble_max_size, bubble_method = \
            self._read_bubble_controls('custom')

        ree_norm_id = self.ree_norm_combo.currentIndex()
        norm_values = None
        norm_name = ""
        if ree_norm_id > 0:
            try:
                norm_name, norm_values = NORMALIZATION_OPTIONS[ree_norm_id - 1]
            except IndexError:
                norm_values = None
                norm_name = ""
        
        # How each (possibly multi-entry) sum is added up, and whether its
        # entries' units could not be reconciled.
        sum_factors, sum_units, unit_problems = {}, {}, []
        for key, terms in (('x_num', x_num), ('x_denom', x_denom),
                           ('y_num', y_num), ('y_denom', y_denom)):
            sum_factors[key], sum_units[key], problem = custom_sum_plan(layer, terms, norm_values)
            if problem:
                unit_problems.append(f"{' + '.join(terms)}: {problem}")

        def build_label(num_terms, denom_terms, num_unit, norm_values):
            none_denom = denom_terms == ['1 (none)']
            norm_on = bool(norm_values) and any(
                t in REE_ELEMENTS for t in num_terms + ([] if none_denom else denom_terms))

            def term_str(term):
                return f"{term}ₙ" if norm_on and term in REE_ELEMENTS else term

            def sum_str(terms, bracket):
                text = ' + '.join(term_str(t) for t in terms)
                return f"({text})" if bracket and len(terms) > 1 else text

            def get_unit(elem):
                # A field picked via "show all numeric fields" isn't a
                # recognised symbol - its raw name already carries its own
                # unit (e.g. "S_ppm"), so don't add a redundant suffix.
                if elem not in CUSTOM_XY_ELEMENTS:
                    return ''
                if elem in ('1 (none)', 'Mg#'):
                    return ''
                if elem in OXIDE_COMPOSITION or elem in TOTAL_IRON_TERM_OXIDE:
                    return ' (wt%)'
                return ' (ppm)'

            if none_denom:
                unit = get_unit(num_terms[0]) if len(num_terms) == 1 else num_unit
                return f"{sum_str(num_terms, False)}{unit}"
            return f"{sum_str(num_terms, True)} / {sum_str(denom_terms, True)}"

        x_label = build_label(x_num, x_denom, sum_units['x_num'], norm_values)
        y_label = build_label(y_num, y_denom, sum_units['y_num'], norm_values)

        if unit_problems:
            reply = QMessageBox.warning(
                self, "Adding fields with different units",
                "Some ticked entries are added together although their units could not be "
                "brought to a common unit:\n\n" + "\n".join(unit_problems) +
                "\n\nMake sure that fields added together are concentrations reported in the "
                "same unit. Plot anyway?",
                QMessageBox_Ok | QMessageBox_Cancel, QMessageBox_Cancel)
            if reply != QMessageBox_Ok:
                return

        # Check required elements
        elements_needed = set()
        for elem in x_num + x_denom + y_num + y_denom + self._bubble_terms('custom'):
            if elem != '1 (none)':
                if elem == 'Mg#':
                    elements_needed.add('MgO')
                    elements_needed.add('FeO')
                else:
                    elements_needed.add(elem)
        
        missing_elements = [elem for elem in sorted(elements_needed)
                            if not _is_custom_term_available(layer, elem)]

        if missing_elements:
            QMessageBox.warning(self, "Warning", 
                f"Missing elements: {', '.join(missing_elements)}\nPlot cannot be generated.")
            return
        
        x_data = []
        y_data = []
        size_data = []
        valid_count = 0

        for feature in features:
            # Negative values (commonly used to code "below detection
            # limit" in exploration datasets) are substituted per the Data
            # Preprocessing tab if enabled, otherwise passed through as
            # literal negative numbers rather than being discarded. Several
            # ticked entries are added together (after unit conversion).
            x_num_val, x_denom_val, y_num_val, y_denom_val = (
                custom_sum_value(feature, layer, terms, sum_factors[key], norm_values,
                                 transform=self._apply_bdl_substitution)
                for key, terms in (('x_num', x_num), ('x_denom', x_denom),
                                   ('y_num', y_num), ('y_denom', y_denom)))

            x_val = None
            y_val = None

            if x_num_val is not None and x_denom_val:
                x_val = x_num_val / x_denom_val

            if y_num_val is not None and y_denom_val:
                y_val = y_num_val / y_denom_val

            x_data.append(x_val)
            y_data.append(y_val)
            size_val = self._bubble_value(
                feature, layer, 'custom',
                transform=self._apply_bdl_substitution) if bubble_active else None
            size_data.append(size_val)

            if x_val is not None and y_val is not None:
                valid_count += 1

        if valid_count == 0:
            QMessageBox.warning(self, "Warning", "No valid data points to plot.")
            return

        # Compute the data range that will drive bubble sizing, from points
        # that will actually be plotted (valid x and y). Log10 scaling needs
        # strictly positive values, so those are excluded from the range
        # (individual non-positive points still plot, at bubble_min_size).
        valid_mask = [x is not None and y is not None for x, y in zip(x_data, y_data)]
        bubble_vmin = bubble_vmax = None
        if bubble_active:
            bubble_vmin, bubble_vmax, bubble_active = self._compute_bubble_range(
                'custom', size_data, valid_mask, bubble_method)

        category_styles, unique_categories = self._build_default_category_styles(sample_names)
        category_colors, category_markers, sample_colors, sample_markers = \
            self._category_arrays_from_styles(category_styles, sample_names)

        fig, ax = plt.subplots(figsize=(12, 9))

        if self.x_scale_combo.currentIndex() == 1:
            ax.set_xscale('log')
        if self.y_scale_combo.currentIndex() == 1:
            ax.set_yscale('log')

        default_markers = ['o', 's', '^', 'D', 'v', '<', '>', 'p', 'h', '*']
        plotted_categories = set()
        pts_data = []
        fid_list = []
        fid_to_scatter = {}  # fid -> (PathCollection, local_index within that collection)
        artist_registry = {}

        # Group points by category so we make one ax.scatter() call per group instead
        # of one per point, eliminating the O(n_points) PathCollection overhead.
        cat_groups = {}
        for i, (x, y, name, feature) in enumerate(zip(x_data, y_data, sample_names, features)):
            if x is not None and y is not None:
                color = sample_colors[i] if i < len(sample_colors) else sample_colors[i % len(sample_colors)]
                marker = sample_markers[i] if sample_markers else default_markers[i % len(default_markers)]
                cat_key = (name, marker) if self.custom_markers.isChecked() else name
                if cat_key not in cat_groups:
                    cat_groups[cat_key] = {'xs': [], 'ys': [], 'fids': [], 'colors': [], 'sizes': [],
                                           'marker': marker, 'name': name}
                g = cat_groups[cat_key]
                g['xs'].append(x)
                g['ys'].append(y)
                g['fids'].append(feature.id())
                g['colors'].append(color)
                if bubble_active:
                    sv = size_data[i]
                    size = (bubble_symbol_size(sv, bubble_vmin, bubble_vmax, bubble_min_size,
                                               bubble_max_size, bubble_method)
                            if sv is not None else bubble_min_size)
                else:
                    size = 80
                g['sizes'].append(size)
                pts_data.append((x, y))
                fid_list.append(feature.id())

        for cat_key, g in cat_groups.items():
            label = None
            if self.custom_legend.isChecked() and g['name'] not in plotted_categories:
                label = g['name']
                plotted_categories.add(g['name'])
            scatter_kw = dict(s=g['sizes'], c=g['colors'], edgecolors='black',
                              linewidths=0.5, zorder=10, label=label)
            if self.custom_markers.isChecked():
                scatter_kw['marker'] = g['marker']
            sc = ax.scatter(g['xs'], g['ys'], **scatter_kw)
            artist_registry.setdefault(g['name'], []).append({'artist': sc, 'role': 'scatter'})
            for local_idx, fid in enumerate(g['fids']):
                fid_to_scatter[fid] = (sc, local_idx)

        stats_registry, envelope_registry = _build_xy_stat_artists(ax, cat_groups)

        ax.set_xlabel(x_label, fontsize=12)
        ax.set_ylabel(y_label, fontsize=12)

        title = f"{y_label} vs {x_label} (n={valid_count})"
        if norm_values:
            title += f"\nREE normalized to {norm_name}"
        ax.set_title(title, fontsize=14)

        ax.grid(True, alpha=0.3)

        category_counts = category_count_pairs(
            sample_names, [name for name, valid in zip(sample_names, valid_mask) if valid])
        export_legend_artists = {}
        category_legend_obj = None
        if self.custom_legend.isChecked() and len(unique_categories) > 0:
            export_legend_artists = self._build_category_legend(
                ax, unique_categories, category_styles, category_counts,
                bbox_to_anchor=(0.5, -0.12), fontsize=8)
            category_legend_obj = ax.get_legend()

        if bubble_active:
            self._add_bubble_size_legend(
                ax, bubble_vmin, bubble_vmax, bubble_min_size, bubble_max_size, bubble_method,
                self._bubble_label(layer, 'custom'), category_legend_obj)

        self._apply_title_prefix(ax)
        self._apply_colour_by(fig, ax, layer, fid_to_scatter=fid_to_scatter, legend_artists=export_legend_artists)
        plt.tight_layout()
        fig.subplots_adjust(bottom=0.2)
        fit_figure_layout(fig, ax)
        plt.show()
        self._attach_scatter_selection(fig, ax, pts_data, fid_list, fid_to_scatter, layer.id())
        self._open_category_panel(
            fig, artist_registry, category_counts=category_counts, category_styles=category_styles,
            style_template_key=self._category_field_label(), export_legend_artists=export_legend_artists,
            title='Custom XY Plot Categories', bubble_active=bubble_active,
            stats_registry=stats_registry, envelope_registry=envelope_registry)
        self.current_fig = fig

    def generate_harker_diagrams(self, layer, features, sample_names):
        """Harker diagrams: one panel per ticked variable against the X
        variable (SiO2 by default), sharing the X axis, the category styles
        and legend, the style panel and the selection (a sample picked in
        one panel is highlighted in all of them and on the map)."""
        x_var = self.harker_x_combo.currentText()
        y_vars = [v for v in self.harker_y_combo.checked_items() if v != x_var]
        if not y_vars:
            QMessageBox.warning(self, "Warning", "Please tick at least one panel variable other than the X axis.")
            return
        if not harker_available(layer, x_var):
            QMessageBox.warning(self, "Missing Required Geochemical Data",
                                f"Layer '{layer.name()}' has no usable field for the X axis variable {x_var}.")
            return
        missing = [v for v in y_vars if not harker_available(layer, v)]
        y_vars = [v for v in y_vars if v not in missing]
        if not y_vars:
            QMessageBox.warning(self, "Missing Required Geochemical Data",
                                f"Layer '{layer.name()}' has no usable field for {', '.join(missing)}.")
            return
        if missing:
            self.iface.messageBar().pushWarning(
                "Geochemistry Plotting Tools", f"No usable field, so no panel for: {', '.join(missing)}")

        anhydrous = self.harker_anhydrous.isChecked()
        half_bdl = self.harker_bdl_half.isChecked()
        log_y = self.harker_y_scale_combo.currentIndex() == 1
        use_markers = self.harker_markers.isChecked()
        show_legend = self.harker_legend.isChecked()

        def clean(value):
            # Negative-coded below-LOD values: half the detection limit, or left out.
            if value is None or value >= 0:
                return value
            return -value / 2.0 if half_bdl else None

        _size_field, bubble_active, bubble_min_size, bubble_max_size, bubble_method = \
            self._read_bubble_controls('harker')
        variables = [x_var] + y_vars
        columns = {v: [] for v in variables}
        size_data = []
        for feature in features:
            row = {v: clean(harker_value(feature, layer, v)) for v in variables}
            if anhydrous:
                total = sum((row[ox] if ox in row else clean(harker_value(feature, layer, ox))) or 0.0
                            for ox in ANHYDROUS_OXIDES)
                for v in variables:
                    if v in HARKER_OXIDES and row[v] is not None:
                        row[v] = row[v] * 100.0 / total if total > 0 else None
            for v in variables:
                columns[v].append(row[v])
            size_data.append(self._bubble_value(feature, layer, 'harker') if bubble_active else None)

        xs = columns[x_var]
        panel_masks = [[x is not None and y is not None and (y > 0 or not log_y)
                        for x, y in zip(xs, columns[v])] for v in y_vars]
        plotted = [any(flags) for flags in zip(*panel_masks)]
        n_plotted = sum(plotted)
        if not n_plotted:
            QMessageBox.warning(self, "Warning", "No valid data points to plot.")
            return

        bubble_vmin = bubble_vmax = None
        if bubble_active:
            bubble_vmin, bubble_vmax, bubble_active = self._compute_bubble_range(
                'harker', size_data, plotted, bubble_method)
        sizes = [bubble_symbol_size(sv, bubble_vmin, bubble_vmax, bubble_min_size, bubble_max_size,
                                    bubble_method) if sv is not None else bubble_min_size
                 for sv in size_data] if bubble_active else [40] * len(features)

        category_styles, unique_categories = self._build_default_category_styles(sample_names)
        _colors, _markers, sample_colors, sample_markers = \
            self._category_arrays_from_styles(category_styles, sample_names)

        n_panels = len(y_vars)
        ncols = min(n_panels, self.harker_columns_spin.value() or HARKER_AUTO_COLUMNS.get(n_panels, 4))
        nrows = math.ceil(n_panels / ncols)
        fig, axes = plt.subplots(nrows, ncols, sharex=True, squeeze=False,
                                 figsize=(min(4.3 * ncols, 18), min(3.4 * nrows + 1.8, 13)))
        axes = list(axes.flat)
        for spare in axes[n_panels:]:
            spare.remove()
        axes = axes[:n_panels]
        x_label = harker_label(x_var, anhydrous)
        for column in range(ncols):
            # Lowest panel of each column (the row above any removed panel).
            bottom_ax = axes[max(i for i in range(column, n_panels, ncols))]
            bottom_ax.xaxis.set_tick_params(labelbottom=True)
            bottom_ax.set_xlabel(x_label, fontsize=10)

        artist_registry, stats_registry, envelope_registry = {}, {}, {}
        panels = []  # (ax, points, fids, fid_to_scatter) for the selection
        for ax, var, mask in zip(axes, y_vars, panel_masks):
            cat_groups = {}
            for i, valid in enumerate(mask):
                if not valid:
                    continue
                name = sample_names[i]
                marker = sample_markers[i] if use_markers else 'o'
                g = cat_groups.setdefault((name, marker), {
                    'xs': [], 'ys': [], 'fids': [], 'colors': [], 'sizes': [], 'marker': marker, 'name': name})
                g['xs'].append(xs[i])
                g['ys'].append(columns[var][i])
                g['fids'].append(features[i].id())
                g['colors'].append(sample_colors[i])
                g['sizes'].append(sizes[i])
            fid_to_scatter, points, fids = {}, [], []
            for g in cat_groups.values():
                sc = ax.scatter(g['xs'], g['ys'], s=g['sizes'], c=g['colors'], marker=g['marker'],
                                edgecolors='black', linewidths=0.5, zorder=10)
                artist_registry.setdefault(g['name'], []).append({'artist': sc, 'role': 'scatter'})
                for local_idx, fid in enumerate(g['fids']):
                    fid_to_scatter[fid] = (sc, local_idx)
                points.extend(zip(g['xs'], g['ys']))
                fids.extend(g['fids'])
            for registry, panel_registry in zip((stats_registry, envelope_registry),
                                                _build_xy_stat_artists(ax, cat_groups)):
                for name, artists in panel_registry.items():
                    registry.setdefault(name, []).extend(artists)
            if log_y:
                ax.set_yscale('log')
                # Plain numbers (20, 50, 100) rather than 2×10¹ over short ranges.
                ax.yaxis.set_major_formatter(ticker.FuncFormatter(lambda value, _pos: f'{value:g}'))
                ax.yaxis.set_minor_formatter(ticker.LogFormatter(labelOnlyBase=False))
            else:
                ax.ticklabel_format(axis='y', useOffset=False)
            ax.set_ylabel(harker_label(var, anhydrous), fontsize=10)
            ax.tick_params(labelsize=8)
            ax.grid(True, alpha=0.3)
            ax.text(0.98, 0.96, f'n={len(fids)}', transform=ax.transAxes, ha='right', va='top',
                    fontsize=8, color='gray', zorder=15)
            panels.append((ax, points, fids, fid_to_scatter))

        title = f"Harker diagrams (n={n_plotted})"
        if anhydrous:
            title += "\nOxides recalculated to 100% volatile-free"
        fig.suptitle(self._title_with_prefix(title), fontsize=13)

        category_counts = category_count_pairs(
            sample_names, [name for name, flag in zip(sample_names, plotted) if flag])
        export_legend_artists = {}
        legend = None
        if show_legend and unique_categories:
            export_legend_artists = self._build_category_legend(
                axes[0], unique_categories, category_styles, category_counts,
                bbox_to_anchor=(0.5, 0.005), fontsize=8, owner=fig, loc='lower center')
            legend = fig.legends[-1]
        bubble_legend = self._add_bubble_size_legend(
            axes[0], bubble_vmin, bubble_vmax, bubble_min_size, bubble_max_size, bubble_method,
            self._bubble_label(layer, 'harker'),
            figure_kwargs=dict(loc='upper right', bbox_to_anchor=(0.995, 0.995))) if bubble_active else None

        # One colour bar for all panels, at the right edge.
        right = 1.0
        if self.colour_by_combo.currentData():
            cax = fig.add_axes([0.935, 0.3, 0.012, 0.45])
            if self._apply_colour_by(fig, axes, layer, fid_to_scatter=[p[3] for p in panels],
                                     legend_artists=export_legend_artists,
                                     colorbar_kwargs={'cax': cax}):
                right = 0.9
            else:
                cax.remove()
        fit_grid_layout(fig, legend, bubble_legend, right)
        plt.show()
        for ax, points, fids, fid_to_scatter in panels:
            self._attach_scatter_selection(fig, ax, points, fids, fid_to_scatter, layer.id())
        self._open_category_panel(
            fig, artist_registry, category_counts=category_counts, category_styles=category_styles,
            style_template_key=self._category_field_label(), export_legend_artists=export_legend_artists,
            title='Harker Diagram Categories', bubble_active=bubble_active,
            stats_registry=stats_registry, envelope_registry=envelope_registry)
        self.current_fig = fig

    def _ensure_selected_on_top(self, layer_id):
        """Make selected features draw above unselected ones on the QGIS map.

        Sets the layer renderer's "Control feature rendering order" to
        is_selected() ascending (0 = unselected drawn first, 1 = selected
        drawn last, i.e. on top), so points picked on a plot are never hidden
        under overlapping unselected points.

        Applied whenever a layer is chosen in the plugin, a plot is made, or
        the layer's symbology is replaced (which resets the order). Any
        ordering the user already set is kept as secondary sort keys.
        """
        layer = QgsProject.instance().mapLayer(layer_id) if isinstance(layer_id, str) else layer_id
        if layer is None or not hasattr(layer, 'renderer'):
            return
        try:
            renderer = layer.renderer()
            if renderer is None:
                return
            existing = renderer.orderBy().list() if renderer.orderByEnabled() else []
            if existing and existing[0].expression().expression().strip() == 'is_selected()' \
                    and existing[0].ascending():
                return  # already in place
            others = [clause for clause in existing
                      if clause.expression().expression().strip() != 'is_selected()']
            # Positional (expression, ascending, nullsFirst): the keyword
            # spelling differs between QGIS versions and fails silently here.
            renderer.setOrderBy(QgsFeatureRequest.OrderBy(
                [QgsFeatureRequest.OrderByClause('is_selected()', True, False)] + others))
            renderer.setOrderByEnabled(True)
            layer.triggerRepaint()
        except Exception as exc:  # best-effort draw-order tweak, must not block selection/plotting
            symbology_bridge.log(f'Could not set the selected-on-top rendering order: {exc}', warning=True)

    def _attach_area_selectors(self, fig, ax, select_area, clear_selection):
        """Add the freehand and rectangle area-selection tools to a plot.

        `select_area(path, additive)` gets the drawn area as a matplotlib Path
        in display coordinates (so it also holds on log axes), and whether to
        add to the current selection (Shift held, or "Add to selection" on).
        `clear_selection()` runs on Escape and from the style panel.

        Returns the state dict, also stored as fig._geochem_selection_state:
        'tool' ('freehand'/'rectangle'), 'add', 'sync()' (apply the tool),
        'additive(key)' and 'was_drag(event)' for the plot's click handlers.
        """
        state = dict(self._plot_selection_prefs, press=None, press_key='', dragged=False,
                     clear=clear_selection)

        def on_press(event):
            inside = event.button == 1 and event.inaxes is ax
            state['press'] = (event.x, event.y) if inside else None
            state['press_key'] = (event.key or '') if inside else ''
            state['dragged'] = False

        def on_motion(event):
            # Tracked during the drag, as a freehand loop can end where it began.
            press = state['press']
            if press is not None and max(abs(event.x - press[0]), abs(event.y - press[1])) > 5:
                state['dragged'] = True

        def additive(key=None):
            return state['add'] or 'shift' in (state['press_key'] if key is None else key or '').lower()

        def was_drag(event):
            on_motion(event)
            return state['dragged']

        def finish(vertices):
            vertices = np.asarray(vertices, dtype=float)
            if len(vertices) < 3 or not np.isfinite(vertices).all() or np.ptp(vertices, axis=0).max() <= 5:
                return
            select_area(Path(vertices), additive())
            fig.canvas.draw_idle()

        def on_rectangle(eclick, erelease):
            x0, y0, x1, y1 = eclick.x, eclick.y, erelease.x, erelease.y
            finish([(x0, y0), (x1, y0), (x1, y1), (x0, y1)])

        def on_lasso(vertices):
            finish(ax.transData.transform(vertices))

        def on_key(event):
            if event.key == 'escape':
                clear_selection()

        # useblit=False: blitting caches a snapshot of the canvas at drag-start
        # and restores it instead of a full redraw. Our own selection overlay
        # (_draw_selection_overlay/show_selection) mutates artists and redraws
        # independently (via draw_idle()); if that redraw hasn't been flushed
        # yet when a drag starts, the selector's cached background goes stale
        # and gets blitted back over the current frame, leaving a "ghost" of
        # an earlier overlay frozen on the plot until something forces a full
        # redraw (e.g. a resize).
        rectangle = RectangleSelector(ax, on_rectangle, useblit=False, button=[1],
                                      props=dict(edgecolor='steelblue', facecolor='lightsteelblue',
                                                 alpha=0.3, linewidth=1.5))
        lasso = LassoSelector(ax, on_lasso, useblit=False, button=1,
                              props=dict(color='steelblue', linewidth=1.5))
        # Keep references from being garbage-collected (one pair per axes).
        fig._geochem_selectors = getattr(fig, '_geochem_selectors', ()) + (rectangle, lasso)

        def sync_own():
            rectangle.set_active(state['tool'] == 'rectangle')
            lasso.set_active(state['tool'] == 'freehand')

        state.update(sync_own=sync_own, additive=additive, was_drag=was_drag)
        sync_own()
        fig.canvas.mpl_connect('button_press_event', on_press)
        fig.canvas.mpl_connect('motion_notify_event', on_motion)

        # Figures with several axes (Harker diagrams) get one state per axes;
        # the first is the figure's, and the style panel's tool/add options
        # set on it are passed on to the others by its sync().
        states = getattr(fig, '_geochem_selection_states', [])
        states.append(state)
        fig._geochem_selection_states = states
        if len(states) == 1:
            fig.canvas.mpl_connect('key_press_event', on_key)
            fig._geochem_selection_state = state

            def sync():
                for other in states:
                    other['tool'], other['add'] = state['tool'], state['add']
                    other['sync_own']()
            state['sync'] = sync
        return state

    def _link_layer_selection(self, fig, layer_id, on_map_selection_changed):
        """Wire a plot to its layer's selection, in both directions.

        Applies the selected-on-top rendering order, and connects the layer's
        selectionChanged signal to `on_map_selection_changed` so features
        selected on the QGIS map (or via the attribute table) are highlighted
        on the plot. The connection is dropped when the figure is closed.
        """
        self._ensure_selected_on_top(layer_id)

        layer = QgsProject.instance().mapLayer(layer_id)
        if layer is None:
            return

        state = {'closed': False}

        def handler(selected, deselected, clear_and_select):
            if state['closed']:
                return
            try:
                on_map_selection_changed(selected, deselected, clear_and_select)
            except Exception:  # nosec B110 - a stale/closing figure must never break QGIS selection
                pass

        def on_close(event):
            state['closed'] = True
            # Already disconnected, or the layer was removed from the project.
            with contextlib.suppress(TypeError, RuntimeError):
                layer.selectionChanged.disconnect(handler)

        layer.selectionChanged.connect(handler)
        fig.canvas.mpl_connect('close_event', on_close)

    def _attach_scatter_selection(self, fig, ax, pts_data, fid_list, fid_to_scatter, layer_id):
        """Wire up point selection on scatter-based plots.

        Left-click (no toolbar mode): select nearest point in QGIS.
        Shift+left-click: toggle that point in the QGIS selection.
        Left-click on empty space: clear QGIS selection.
        Left-drag: freehand or rectangle area selects all enclosed points.
        Shift+left-drag: adds enclosed points to the current selection.
        Selected points are highlighted with a red edge on the plot.
        """
        if not pts_data or not fid_list:
            return

        pts_array = np.array(pts_data, dtype=float)
        fid_to_pt = dict(zip(fid_list, pts_data))
        current_labels = []

        def visible_mask():
            """Which points are shown: points of a category hidden in the
            style panel can't be hovered, clicked or area-selected."""
            return np.array([fid_to_scatter[fid][0].get_visible() if fid in fid_to_scatter else True
                             for fid in fid_list], dtype=bool)

        # Hover tooltip annotation (hidden until mouse is near a point)
        hover_ann = ax.annotate(
            '', xy=(0, 0), xytext=(10, 10), textcoords='offset points',
            bbox=dict(boxstyle='round,pad=0.3', fc='lightyellow', ec='gray', alpha=0.9),
            fontsize=8, visible=False, zorder=20
        )

        # Points are drawn one collection per category, so a selected point
        # keeps its category's depth and can be hidden under unselected
        # points of categories drawn later. Copies of the selected points
        # are therefore redrawn in overlay collections above every category
        # (below labels/tooltips at zorder 20).
        overlay_artists = []
        overlay_selection = [set()]

        def _draw_selection_overlay(selected_set):
            overlay_selection[0] = set(selected_set)
            for artist in overlay_artists:
                try:
                    artist.remove()
                except Exception:  # nosec B110 - already removed with its axes
                    pass
            overlay_artists.clear()
            by_collection = {}
            for fid in selected_set:
                entry = fid_to_scatter.get(fid)
                if entry is not None:
                    by_collection.setdefault(entry[0], []).append(entry[1])
            for sc, indices in by_collection.items():
                if not sc.get_visible():
                    continue  # category hidden in the style panel
                indices = sorted(indices)
                offsets = sc.get_offsets()
                faces, sizes = sc.get_facecolors(), sc.get_sizes()
                pick = lambda values: [values[i if len(values) > 1 else 0] for i in indices]
                overlay_kwargs = dict(
                    sizes=pick(sizes) if len(sizes) else None,
                    offsets=[offsets[i] for i in indices],
                    facecolors=pick(faces) if len(faces) else 'none',
                    edgecolors='red', linewidths=2.0, alpha=sc.get_alpha(), zorder=12,
                    # ax.scatter() marks its PathCollection's own transform as
                    # already "set" (to IdentityTransform, since its per-path
                    # unit-marker shape is scaled/placed via sizes+offsets, not
                    # this transform). Without this, add_collection() below
                    # treats the transform as unset and defaults it to
                    # ax.transData - which then wrongly re-maps the marker's
                    # tiny unit-shape vertices as if they were data
                    # coordinates, rendering it as a giant, mispositioned blob.
                    transform=IdentityTransform())
                try:
                    overlay = PathCollection(sc.get_paths(), offset_transform=ax.transData,
                                             **overlay_kwargs)
                except (TypeError, AttributeError):
                    # matplotlib < 3.6 spells the offsets' transform transOffset.
                    overlay = PathCollection(sc.get_paths(), transOffset=ax.transData,
                                             **overlay_kwargs)
                ax.add_collection(overlay, autolim=False)
                overlay_artists.append(overlay)

        # The style panel calls this after visibility/style edits, so the
        # overlay follows hidden categories and new colours/markers/sizes.
        # Chained with the overlays of the figure's other axes, if any.
        refresh_other_axes = getattr(fig, '_geochem_refresh_selection_overlay', None)

        def refresh_overlay():
            if refresh_other_axes is not None:
                refresh_other_axes()
            _draw_selection_overlay(overlay_selection[0])
        fig._geochem_refresh_selection_overlay = refresh_overlay

        def show_selection(selected_fids):
            """Highlight (and optionally label) `selected_fids` on the plot only."""
            layer = QgsProject.instance().mapLayer(layer_id)
            if layer is None:
                return
            selected_set = set(selected_fids)

            for ann in current_labels:
                try:
                    ann.remove()
                except Exception:  # nosec B110 - best-effort label cleanup, must never block reselection
                    pass
            current_labels.clear()

            # Batch colour update — one set_edgecolors() call per collection, not per point.
            coll_edge = {}
            coll_lw   = {}
            for fid, (sc, local_idx) in fid_to_scatter.items():
                if sc not in coll_edge:
                    n = len(sc.get_offsets())
                    # Hollow-styled categories have a coloured (not black)
                    # outline - _apply_style_to_matplotlib_artist() stashes
                    # that as _geochem_base_edgecolor so it survives being
                    # the "not selected" baseline here.
                    base_edge = getattr(sc, '_geochem_base_edgecolor', 'black')
                    coll_edge[sc] = (list(base_edge) if isinstance(base_edge, np.ndarray)
                                     else [base_edge] * n)
                    coll_lw[sc]   = [0.5] * n
                if fid in selected_set:
                    coll_edge[sc][local_idx] = 'red'
                    coll_lw[sc][local_idx]   = 2.0
            for sc in coll_edge:
                sc.set_edgecolors(coll_edge[sc])
                sc.set_linewidths(coll_lw[sc])
            _draw_selection_overlay(selected_set)

            if self.discrim_label.isChecked() and selected_fids:
                label_field = self.label_field_combo.currentData()
                layer_field_names = [f.name() for f in layer.fields()]
                if label_field in layer_field_names:
                    for fid in selected_fids:
                        if fid not in fid_to_pt:
                            continue
                        x, y = fid_to_pt[fid]
                        feature = layer.getFeature(fid)
                        if not feature.isValid():
                            continue
                        val = feature[label_field]
                        if val is not None and val != NULL:
                            # zorder=20 matches the hover tooltip so labels
                            # always render above the scatter points (zorder=10)
                            # instead of being hidden behind them. The white
                            # bbox masks whatever is underneath so the text
                            # stays legible over busy plot areas.
                            ann = ax.annotate(
                                str(val), xy=(x, y),
                                xytext=(6, 0), textcoords='offset points',
                                fontsize=8, va='center', zorder=20,
                                bbox=dict(boxstyle='round,pad=0.15', fc='white',
                                         ec='none', alpha=0.75)
                            )
                            current_labels.append(ann)

            fig.canvas.draw_idle()

        _syncing = [False]

        def apply_selection(selected_fids):
            """Plot -> map: select `selected_fids` in QGIS and highlight them here."""
            layer = QgsProject.instance().mapLayer(layer_id)
            if layer is None:
                return
            _syncing[0] = True
            try:
                layer.selectByIds(selected_fids)
            finally:
                _syncing[0] = False
            show_selection(selected_fids)
            self.refresh_selection()

        def on_map_selection_changed(selected, deselected, clear_and_select):
            """Map -> plot: mirror a selection made in QGIS onto this plot."""
            if _syncing[0]:
                return
            layer = QgsProject.instance().mapLayer(layer_id)
            if layer is None:
                return
            show_selection(layer.selectedFeatureIds())

        self._link_layer_selection(fig, layer_id, on_map_selection_changed)

        def select_area(path, additive):
            inside = path.contains_points(ax.transData.transform(pts_array)) & visible_mask()
            new_fids = [fid_list[i] for i, flag in enumerate(inside) if flag]
            if additive:
                layer = QgsProject.instance().mapLayer(layer_id)
                if layer is not None:
                    new_fids = list(set(layer.selectedFeatureIds()) | set(new_fids))
            apply_selection(new_fids)

        selection = self._attach_area_selectors(fig, ax, select_area, lambda: apply_selection([]))

        def on_click(event):
            if event.button != 1:
                return
            # A drag belongs to the area-selection tools, not the single-point logic.
            if selection['was_drag'](event):
                return
            if getattr(getattr(fig.canvas, 'toolbar', None), 'mode', '') != '':
                return
            # Clicks on other axes (colour bar, other panels) are not for this one.
            if event.inaxes is not ax or event.xdata is None or event.ydata is None:
                return

            layer = QgsProject.instance().mapLayer(layer_id)
            if layer is None:
                return

            try:
                pts_disp = ax.transData.transform(pts_array)
                click_disp = ax.transData.transform([[event.xdata, event.ydata]])[0]
            except Exception:
                return

            dists = np.sqrt(np.sum((pts_disp - click_disp) ** 2, axis=1))
            dists[~visible_mask()] = np.inf
            nearest_idx = int(np.argmin(dists))
            additive = selection['additive'](event.key)

            if dists[nearest_idx] > 10:
                if not additive:
                    apply_selection([])
                return

            fid = fid_list[nearest_idx]
            if additive:
                current = set(layer.selectedFeatureIds())
                current.symmetric_difference_update({fid})
                apply_selection(list(current))
            else:
                apply_selection([fid])

        _hover_cache = {}   # (fid, field_name) → label string
        _last_hover_fid = [None]

        def on_hover(event):
            if event.inaxes != ax or event.xdata is None:
                if hover_ann.get_visible():
                    hover_ann.set_visible(False)
                    fig.canvas.draw_idle()
                _last_hover_fid[0] = None
                return
            try:
                pts_disp = ax.transData.transform(pts_array)
                cur_disp = ax.transData.transform([[event.xdata, event.ydata]])[0]
            except Exception:
                return
            dists = np.sqrt(np.sum((pts_disp - cur_disp) ** 2, axis=1))
            dists[~visible_mask()] = np.inf
            nearest_idx = int(np.argmin(dists))
            if dists[nearest_idx] <= 10:
                fid = fid_list[nearest_idx]
                label_field = self.label_field_combo.currentData()
                cache_key = (fid, label_field)
                if cache_key not in _hover_cache:
                    layer = QgsProject.instance().mapLayer(layer_id)
                    val = ''
                    if layer and label_field in [f.name() for f in layer.fields()]:
                        feat = layer.getFeature(fid)
                        if feat.isValid():
                            v = feat[label_field]
                            val = str(v) if v is not None and v != NULL else ''
                    _hover_cache[cache_key] = val
                label = _hover_cache[cache_key]
                if fid != _last_hover_fid[0]:
                    _last_hover_fid[0] = fid
                    if label:
                        hover_ann.set_text(label)
                        hover_ann.xy = pts_data[nearest_idx]
                        hover_ann.set_visible(True)
                    else:
                        hover_ann.set_visible(False)
                    fig.canvas.draw_idle()
            else:
                if _last_hover_fid[0] is not None:
                    _last_hover_fid[0] = None
                    hover_ann.set_visible(False)
                    fig.canvas.draw_idle()

        fig.canvas.mpl_connect('button_release_event', on_click)
        fig.canvas.mpl_connect('motion_notify_event', on_hover)

    def _attach_spider_selection(self, fig, line_to_fid, layer_id):
        """Wire up selection on spider diagram lines.

        Click on a line: select that sample in QGIS.
        Shift+click: toggle that sample in the QGIS selection.
        Left-drag: freehand or rectangle area selects every sample with a
        data point inside it (Shift+left-drag adds them to the selection).
        Selected lines are drawn bold; unselected lines are dimmed.
        """
        if not line_to_fid:
            return

        fid_to_line = {fid: line for line, fid in line_to_fid.items()}

        for line in line_to_fid:
            line.set_picker(5)

        # Remember each line's own look so an empty selection (e.g. cleared
        # on the map) restores it instead of leaving every line dimmed.
        original_look = {line: (line.get_linewidth(), line.get_alpha(), line.get_zorder())
                         for line in line_to_fid}

        def show_selection(selected_fids):
            """Emphasise the lines of `selected_fids` on the plot only."""
            selected_set = set(selected_fids)
            if not selected_set:
                for line, (linewidth, alpha, zorder) in original_look.items():
                    line.set_linewidth(linewidth)
                    line.set_alpha(alpha)
                    line.set_zorder(zorder)
                fig.canvas.draw_idle()
                return
            for fid, line in fid_to_line.items():
                if fid in selected_set:
                    line.set_linewidth(3.0)
                    line.set_alpha(1.0)
                    line.set_zorder(10)
                else:
                    line.set_linewidth(1.5)
                    line.set_alpha(0.35)
                    line.set_zorder(5)
            fig.canvas.draw_idle()

        _syncing = [False]

        def apply_selection(selected_fids):
            """Plot -> map: select `selected_fids` in QGIS and emphasise them here."""
            layer = QgsProject.instance().mapLayer(layer_id)
            if layer is None:
                return
            _syncing[0] = True
            try:
                layer.selectByIds(selected_fids)
            finally:
                _syncing[0] = False
            show_selection(selected_fids)
            self.refresh_selection()

        def on_map_selection_changed(selected, deselected, clear_and_select):
            """Map -> plot: mirror a selection made in QGIS onto this plot."""
            if _syncing[0]:
                return
            layer = QgsProject.instance().mapLayer(layer_id)
            if layer is None:
                return
            show_selection(layer.selectedFeatureIds())

        self._link_layer_selection(fig, layer_id, on_map_selection_changed)

        # A pick fires on mouse press, which also starts any area-selection
        # drag, so it only takes effect on release if the mouse didn't move.
        pending_pick = [None]

        def on_pick(event):
            if not isinstance(event.artist, Line2D):
                return
            if event.artist not in line_to_fid or not event.artist.get_visible():
                return
            if getattr(getattr(fig.canvas, 'toolbar', None), 'mode', '') != '':
                return
            pending_pick[0] = line_to_fid[event.artist]

        def on_pick_release(event):
            fid, pending_pick[0] = pending_pick[0], None
            if fid is None or selection['was_drag'](event):
                return
            layer = QgsProject.instance().mapLayer(layer_id)
            if layer is None:
                return
            if selection['additive'](event.key):
                current = set(layer.selectedFeatureIds())
                current.symmetric_difference_update({fid})
                apply_selection(list(current))
            else:
                apply_selection([fid])

        ax = next(iter(line_to_fid)).axes

        def select_area(path, additive):
            fids = set()
            for line, fid in line_to_fid.items():
                if not line.get_visible():
                    continue  # category hidden in the style panel
                points = np.column_stack(line.get_data()).astype(float)
                points = points[np.isfinite(points).all(axis=1)]
                if len(points) and path.contains_points(ax.transData.transform(points)).any():
                    fids.add(fid)
            layer = QgsProject.instance().mapLayer(layer_id)
            if additive and layer is not None:
                fids |= set(layer.selectedFeatureIds())
            apply_selection(list(fids))

        selection = self._attach_area_selectors(fig, ax, select_area, lambda: apply_selection([]))

        hover_ann = ax.annotate(
            '', xy=(0, 0), xytext=(10, 10), textcoords='offset points',
            bbox=dict(boxstyle='round,pad=0.3', fc='lightyellow', ec='gray', alpha=0.9),
            fontsize=8, visible=False, zorder=20
        )
        _hover_cache = {}   # (fid, field_name) → label string
        _last_hover_fid = [None]

        def on_hover(event):
            if event.inaxes != ax or event.xdata is None:
                if hover_ann.get_visible():
                    hover_ann.set_visible(False)
                    fig.canvas.draw_idle()
                _last_hover_fid[0] = None
                return
            hit_fid = None
            for line, fid in line_to_fid.items():
                if not line.get_visible():
                    continue  # category hidden in the style panel
                contains, _ = line.contains(event)
                if contains:
                    hit_fid = fid
                    break
            if hit_fid is not None:
                label_field = self.label_field_combo.currentData()
                cache_key = (hit_fid, label_field)
                if cache_key not in _hover_cache:
                    layer = QgsProject.instance().mapLayer(layer_id)
                    val = ''
                    if layer and label_field in [f.name() for f in layer.fields()]:
                        feat = layer.getFeature(hit_fid)
                        if feat.isValid():
                            v = feat[label_field]
                            val = str(v) if v is not None and v != NULL else ''
                    _hover_cache[cache_key] = val
                label = _hover_cache[cache_key]
                if hit_fid != _last_hover_fid[0]:
                    _last_hover_fid[0] = hit_fid
                    if label:
                        hover_ann.set_text(label)
                        hover_ann.xy = (event.xdata, event.ydata)
                        hover_ann.set_visible(True)
                    else:
                        hover_ann.set_visible(False)
                    fig.canvas.draw_idle()
            else:
                if _last_hover_fid[0] is not None:
                    _last_hover_fid[0] = None
                    hover_ann.set_visible(False)
                    fig.canvas.draw_idle()

        fig.canvas.mpl_connect('pick_event', on_pick)
        fig.canvas.mpl_connect('button_release_event', on_pick_release)
        fig.canvas.mpl_connect('motion_notify_event', on_hover)

    # ------------------------------------------------------------------
    # Interactive category styling (colour / marker / size / legend panel)
    # ------------------------------------------------------------------

    def _default_category_style(self, index, color=None, marker=None):
        """Return a default style dict for a category.

        When color/marker are supplied (typically from the auto colour map)
        they are used as-is; otherwise a fixed fallback palette is used, e.g.
        when resetting a category style back to its default.
        """
        palette = ['tab:blue', 'tab:orange', 'tab:green', 'tab:red', 'tab:purple',
                   'tab:brown', 'tab:pink', 'tab:gray', 'tab:olive', 'tab:cyan']
        markers = [m for _, m in STYLE_MARKER_OPTIONS]
        if color is None:
            color = palette[index % len(palette)]
        if marker is None:
            marker = markers[index % len(markers)]
        return {
            'color': mcolors.to_hex(color),
            'marker': marker,
            'markersize': 8.0,
            'linewidth': 1.5,
            'alpha': 1.0,
            'fill': 'full',
        }

    def _set_session_style(self, session_style):
        """Make a loaded style template the default of every new plot for the
        rest of the session (None: back to the default palette), and show it
        under Layer Selection."""
        self._session_style = session_style
        if session_style:
            self.session_style_label.setText(
                f"Session style: <b>{html.escape(session_style['name'])}</b> "
                "(applied to new plots)")
        self.session_style_row.setVisible(bool(session_style))
        self._schedule_splitter_fit()

    def _apply_title_prefix(self, ax):
        """Add the session's title prefix (Layer Selection) as a first line of
        the plot title; call before the plot's tight layout so it makes room."""
        title = self._title_with_prefix(ax.title.get_text())
        if title:
            ax.title.set_text(title)

    def _title_with_prefix(self, title):
        """`title` under the session's title prefix (a typed "\\n" starts a
        new line, for a header of several lines)."""
        prefix = self.title_prefix_edit.text().strip().replace('\\n', '\n')
        return f"{prefix}\n{title}" if prefix and title else prefix or title

    def _style_templates_path(self):
        """Return the project-level JSON file used for category style templates."""
        project_file = QgsProject.instance().fileName()
        if project_file:
            config_dir = os.path.join(
                os.path.dirname(os.path.abspath(project_file)), '99_COMMAND_FILES_PLUGIN')
            return os.path.join(config_dir, 'geochem_plot_styles.json')
        return os.path.join(os.path.expanduser('~'), 'geochem_plot_styles.json')

    def _load_style_templates(self):
        """Load saved category style templates from JSON."""
        path = self._style_templates_path()
        if not path or not os.path.exists(path):
            return {'version': 1, 'templates': {}}
        try:
            with open(path, 'r') as f:
                data = json.load(f)
        except Exception:
            return {'version': 1, 'templates': {}}
        if not isinstance(data, dict):
            return {'version': 1, 'templates': {}}
        data.setdefault('version', 1)
        data.setdefault('templates', {})
        if not isinstance(data['templates'], dict):
            data['templates'] = {}
        return data

    def _save_style_templates(self, data):
        """Persist category style templates to JSON."""
        path = self._style_templates_path()
        os.makedirs(os.path.dirname(path), exist_ok=True)
        with open(path, 'w') as f:
            json.dump(data, f, indent=4)
        return path

    def _normalise_category_style(self, style, fallback_index=0):
        """Return a complete, JSON-safe category style dictionary."""
        fallback = self._default_category_style(fallback_index)
        if not isinstance(style, dict):
            style = {}
        result = dict(fallback)
        result.update({k: v for k, v in style.items() if k in result})
        for key in ('markersize', 'linewidth', 'alpha'):
            try:
                result[key] = float(result.get(key, fallback[key]))
            except Exception:
                result[key] = float(fallback[key])
        result['alpha'] = max(0.05, min(1.0, result['alpha']))
        for key in ('color', 'marker'):
            result[key] = str(result.get(key, fallback[key]))
        if result.get('fill') not in ('full', 'hollow'):
            result['fill'] = fallback['fill']
        return result

    def _set_artist_visible(self, artist, visible):
        """Set visibility on a Matplotlib artist, or a dict/list of artists."""
        if artist is None:
            return
        if isinstance(artist, dict):
            return self._set_artist_visible(artist.get('artist'), visible)
        if isinstance(artist, (list, tuple)):
            for item in artist:
                self._set_artist_visible(item, visible)
            return
        if hasattr(artist, 'set_visible'):
            artist.set_visible(visible)

    def _set_artist_alpha(self, artist, alpha):
        """Set alpha on a Matplotlib artist, or a dict/list of artists.

        Used to fade a category's raw points/lines when the interactive
        panel's "Show mean +/- 2 sigma" overlay is active, independently of
        the artist's stored category-style alpha (which _apply_category_style
        restores whenever a style is (re)applied).
        """
        if artist is None:
            return
        if isinstance(artist, dict):
            return self._set_artist_alpha(artist.get('artist'), alpha)
        if isinstance(artist, (list, tuple)):
            for item in artist:
                self._set_artist_alpha(item, alpha)
            return
        if hasattr(artist, 'set_alpha'):
            artist.set_alpha(alpha)

    def _set_artist_linewidth(self, artist, linewidth):
        """Set linewidth on a Matplotlib artist, or a dict/list/tuple of
        artists - including an ErrorbarContainer, whose nested data
        line/caplines/error-bar LineCollections this recurses into (it is
        itself tuple-like: `tuple(container) == container.lines`).

        Used by the interactive panel's "Error bar thickness" control.
        Error-bar caps render via their marker glyph (linestyle='None',
        marker='_'/'|'), not an actual line, so their visible stroke width
        comes from markeredgewidth, not linewidth - set both so the caps
        thicken along with the whiskers and the mean marker's own outline.
        """
        if artist is None:
            return
        if isinstance(artist, dict):
            return self._set_artist_linewidth(artist.get('artist'), linewidth)
        if isinstance(artist, (list, tuple)):
            for item in artist:
                self._set_artist_linewidth(item, linewidth)
            return
        if hasattr(artist, 'set_linewidth'):
            artist.set_linewidth(linewidth)
        if hasattr(artist, 'set_markeredgewidth'):
            artist.set_markeredgewidth(linewidth)

    def _bump_artist_zorder(self, artist, base_cache, bonus):
        """Offset a Matplotlib artist's (or dict/list/tuple's) z-order by
        `bonus`, relative to its own original z-order at construction time.

        The original z-order is cached in `base_cache` (keyed by id(artist))
        the first time each leaf artist is seen, so repeated calls with a
        different `bonus` always offset from the same baseline instead of
        compounding. This lets the interactive panel's category ordering
        control reorder which category's points/lines/mean-marker/envelope
        draw on top of another's, while preserving each layer's own
        raw/stats/envelope stacking tier (they get different base z-orders
        to begin with).
        """
        if artist is None:
            return
        if isinstance(artist, dict):
            return self._bump_artist_zorder(artist.get('artist'), base_cache, bonus)
        if isinstance(artist, (list, tuple)):
            for item in artist:
                self._bump_artist_zorder(item, base_cache, bonus)
            return
        if not hasattr(artist, 'set_zorder'):
            return
        key = id(artist)
        if key not in base_cache:
            base_cache[key] = artist.get_zorder() if hasattr(artist, 'get_zorder') else 1.0
        artist.set_zorder(base_cache[key] + bonus)

    def _build_default_category_styles(self, sample_names, default_fill='full'):
        """Build fresh default per-category styles seeded from the auto colour map.

        `default_fill` is the palette's symbol fill ('hollow' on spider
        diagrams, whose sample lines use open symbols). With "Use layer
        symbology" on, categories found in the layer's Categorized renderer
        take its colour/marker/size/label/visibility instead (marked
        'source': 'layer'); the rest keep these defaults.
        """
        category_colors, _, unique_categories, category_markers, _ = create_categorical_color_map(sample_names)
        category_styles = {
            cat: dict(self._default_category_style(i, color=category_colors[cat], marker=category_markers[cat]),
                      fill=default_fill)
            for i, cat in enumerate(unique_categories)
        }
        # A style template loaded earlier in the session replaces the palette
        # for every category it has a style for.
        session_styles = self._session_style['styles'] if self._session_style else {}
        for i, cat in enumerate(unique_categories):
            if str(cat) in session_styles:
                category_styles[cat] = self._normalise_category_style(session_styles[str(cat)], i)
        # Kept for the plot panel's own "Use layer symbology" toggle, which
        # restores these defaults when switched off.
        self._last_default_category_styles = {cat: dict(style) for cat, style in category_styles.items()}
        layer_styles = self._layer_symbology_styles()
        if layer_styles:
            category_styles = symbology_bridge.merge_layer_styles(category_styles, layer_styles)
        return category_styles, unique_categories

    def _category_arrays_from_styles(self, category_styles, sample_names):
        """Expand a {category: style} dict into the flat colour/marker arrays plotting code expects."""
        category_colors = {cat: mcolors.to_rgba(style['color']) for cat, style in category_styles.items()}
        category_markers = {cat: style['marker'] for cat, style in category_styles.items()}
        sample_colors = [category_colors[n] for n in sample_names]
        sample_markers = [category_markers[n] for n in sample_names]
        return category_colors, category_markers, sample_colors, sample_markers

    def _extract_legend_artists(self, legend):
        """Return {category: [{'artist':handle,'role':...}, {'artist':text,'role':'legend_label'}]}
        for an existing Matplotlib legend, so it can be kept in sync with live style edits.
        """
        export_legend_artists = {}
        if legend is None:
            return export_legend_artists
        handles = getattr(legend, 'legend_handles', None)
        if handles is None:
            handles = getattr(legend, 'legendHandles', [])
        for handle, text in zip(handles, legend.get_texts()):
            # Legend labels may carry a " (n=123)" count suffix; strip it to
            # recover the raw category name used as the artist_registry key.
            category = CATEGORY_COUNT_SUFFIX_RE.sub('', text.get_text())
            text.set_color('black')
            role = 'scatter' if hasattr(handle, 'set_paths') else 'marker'
            export_legend_artists.setdefault(category, []).extend([
                {'artist': handle, 'role': role},
                {'artist': text, 'role': 'legend_label'},
            ])
        return export_legend_artists

    def _build_category_legend(self, ax, category_values, category_styles, category_counts,
                               bbox_to_anchor=(0.5, -0.12), fontsize=8, owner=None, loc='upper center'):
        """Draw an explicit per-category legend and return its restylable artists.

        Building the legend from category_styles directly (rather than letting
        Matplotlib auto-generate it from plotted artists) means every category
        gets exactly one legend entry, styled consistently, even when a
        category is split across several point groups (e.g. mixed markers).
        The legend belongs to `ax`, or to `owner` (e.g. the figure, for a
        legend shared by several axes).
        """
        if not category_values:
            return {}
        legend_handles = []
        legend_labels = []
        for cat in category_values:
            style = category_styles.get(cat, self._default_category_style(0))
            legend_handles.append(Line2D(
                [0], [0], linestyle='none',
                marker=style.get('marker', 'o'),
                # Hollow categories (e.g. spider-diagram open symbols) look the same in the legend.
                markerfacecolor='white' if style.get('fill') == 'hollow' else style.get('color', '#000000'),
                markeredgecolor=style.get('color', '#000000'),
                markeredgewidth=1.5 if style.get('fill') == 'hollow' else 1.0,
                markersize=max(4.0, float(style.get('markersize', 8)) * 0.7),
                alpha=float(style.get('alpha', 1.0))))
            legend_labels.append(f"{cat} ({format_category_count(category_counts, cat)})")
        ncol = legend_ncol(ax, legend_labels, fontsize)
        legend = (owner or ax).legend(legend_handles, legend_labels, loc=loc,
                                      bbox_to_anchor=bbox_to_anchor, fontsize=fontsize,
                                      ncol=ncol, framealpha=0.9, borderaxespad=0.)
        return self._extract_legend_artists(legend)

    def _field_display_label(self, field):
        """Human-readable label for a single element/oxide field, with unit."""
        if field in OXIDE_COMPOSITION or field in TOTAL_IRON_TERM_OXIDE:
            return f"{field} (wt%)"
        if field in CUSTOM_XY_ELEMENTS and field not in ('1 (none)', 'Mg#'):
            return f"{field} (ppm)"
        return field

    def _add_bubble_size_legend(self, ax, vmin, vmax, min_size, max_size, method, label,
                                category_legend_obj=None, figure_kwargs=None):
        """Draw a small reference-bubble legend (min/mid/max value -> size) on
        `ax`, so the size-to-value mapping is readable directly off the plot.

        Building a legend replaces any legend already on the axes, so a
        previously-built category legend must be passed in as
        `category_legend_obj` (its `ax.get_legend()` return value) to be
        re-added via `ax.add_artist()` and shown alongside this one.

        With `figure_kwargs` (placement, e.g. loc/bbox_to_anchor), the legend
        is laid out in one row on the figure instead, and returned.
        """
        mid_value = math.sqrt(vmin * vmax) if vmin > 0 and vmax > 0 else (vmin + vmax) / 2.0
        legend_values = sorted(set([vmin, mid_value, vmax]))
        size_handles = [
            ax.scatter([], [], s=bubble_symbol_size(v, vmin, vmax, min_size, max_size, method),
                      facecolors='none', edgecolors='black', linewidths=1.0)
            for v in legend_values
        ]
        size_labels = [f'{v:.3g}' for v in legend_values]
        if figure_kwargs is not None:
            return ax.figure.legend(size_handles, size_labels, title=label, fontsize=8, title_fontsize=9,
                                    framealpha=0.9, ncol=len(size_handles), borderpad=0.8,
                                    handletextpad=0.8, columnspacing=1.5, **figure_kwargs)
        ax.legend(size_handles, size_labels, title=label, loc='upper left', fontsize=8,
                 title_fontsize=9, framealpha=0.9, labelspacing=1.4, borderpad=1.1,
                 handletextpad=1.2)
        if category_legend_obj is not None:
            ax.add_artist(category_legend_obj)

    def _apply_style_to_matplotlib_artist(self, artist, role, style, lock_size=False):
        """Push a category style dict onto a single plotted or legend artist.

        `lock_size=True` leaves marker/point sizes untouched - used when a
        plot has bubble sizing active, so restyling a category's colour,
        marker shape or transparency never flattens its per-point sizes.
        """
        if artist is None:
            return
        if isinstance(artist, dict):
            return self._apply_style_to_matplotlib_artist(
                artist.get('artist'), artist.get('role', role), style, lock_size=lock_size)
        if isinstance(artist, (list, tuple)):
            for item in artist:
                self._apply_style_to_matplotlib_artist(item, role, style, lock_size=lock_size)
            return

        alpha = float(style.get('alpha', 1.0))
        # "Colour by" artists keep their own colour(s) (see _apply_colour_by).
        colour = getattr(artist, '_value_colours', None)
        if colour is None:
            colour = getattr(artist, '_value_colour', None) or style.get('color', '#000000')
        line_width = float(style.get('linewidth', 1.0))
        hollow = style.get('fill') == 'hollow'
        face = 'white' if hollow else colour

        if role == 'legend_label':
            # Legend text stays plain black; only the marker swatch restyles.
            return
        if role == 'scatter':
            # PathCollection (ax.scatter and its legend handle). Edge colour
            # follows the category colour only in hollow mode - full mode
            # keeps the original black outline, since that colour also
            # doubles as the QGIS-selection highlight baseline (see
            # apply_selection() in _attach_scatter_selection, which reads
            # the same _geochem_base_edgecolor stashed here).
            edge = colour if hollow else 'black'
            if hasattr(artist, 'set_facecolor'):
                artist.set_facecolor(face)
            if hasattr(artist, 'set_edgecolor'):
                n = max(1, len(artist.get_offsets())) if hasattr(artist, 'get_offsets') else 1
                # Per-point colours (colour by value) are already one per point.
                artist.set_edgecolor(edge if isinstance(edge, np.ndarray) else [edge] * n)
                artist._geochem_base_edgecolor = edge
            if not lock_size and hasattr(artist, 'set_sizes'):
                n = max(1, len(artist.get_offsets()))
                artist.set_sizes([float(style.get('markersize', 8)) ** 2] * n)
            if hasattr(artist, 'set_paths'):
                try:
                    ms = MarkerStyle(style.get('marker', 'o'))
                    artist.set_paths([ms.get_path().transformed(ms.get_transform())])
                except Exception:  # nosec B110 - best-effort marker restyle, must not block the rest of the legend update
                    pass
            if hasattr(artist, 'set_alpha'):
                artist.set_alpha(alpha)
        else:
            # Line2D (spider-diagram sample lines and their legend handles).
            if hasattr(artist, 'set_marker'):
                artist.set_marker(style.get('marker', 'o'))
            if not lock_size and hasattr(artist, 'set_markersize'):
                artist.set_markersize(float(style.get('markersize', 8)))
            if hasattr(artist, 'set_markerfacecolor'):
                artist.set_markerfacecolor(face)
            if hasattr(artist, 'set_markeredgecolor'):
                artist.set_markeredgecolor(colour)
            if hasattr(artist, 'set_color'):
                artist.set_color(colour)
            if hasattr(artist, 'set_linewidth'):
                artist.set_linewidth(line_width)
            if hasattr(artist, 'set_alpha'):
                artist.set_alpha(alpha)

    COPIED_PLOT_DPI = 300

    def _copy_plot_to_clipboard(self, fig):
        """Copy the figure to the clipboard as an image, cropped to its
        contents so legends outside the axes are kept."""
        buffer = io.BytesIO()
        fig.savefig(buffer, format='png', dpi=self.COPIED_PLOT_DPI, bbox_inches='tight')
        QApplication.clipboard().setImage(QImage.fromData(buffer.getvalue(), 'PNG'))
        self.iface.messageBar().pushInfo("Geochemistry Plotting Tools", "Plot copied to the clipboard.")

    def _add_copy_plot_button(self, fig):
        """Add a "Copy PNG" button to the plot window's toolbar, after Save."""
        toolbar = getattr(getattr(fig.canvas, 'manager', None), 'toolbar', None)
        if toolbar is None or not hasattr(toolbar, 'addAction'):
            return
        action = toolbar.addAction('Copy PNG')
        action.setToolTip('Copy the plot to the clipboard as a PNG image')
        action.triggered.connect(lambda _checked=False: self._copy_plot_to_clipboard(fig))
        actions = toolbar.actions()
        save_action = getattr(toolbar, '_actions', {}).get('save_figure')
        if save_action in actions:
            toolbar.insertAction(actions[actions.index(save_action) + 1], action)

    def _open_category_panel(self, fig, artist_registry, category_counts=None,
                             category_styles=None, title='Plot Categories',
                             style_template_key=None, export_legend_artists=None,
                             bubble_active=False, stats_registry=None, envelope_registry=None,
                             restyle_layer_categories=True):
        """Embed category visibility/style controls in a right-hand Qt panel.

        The panel is attached to the Matplotlib figure's own Qt window as a
        dock, so it never overlaps the plot axes and keeps working when the
        plot window is resized. Falls back to on-axes CheckButtons/Button
        widgets for non-Qt Matplotlib backends.

        `bubble_active=True` disables per-category symbol-size editing here,
        since the plot's marker sizes are already driven by its bubble-size
        scaling and would otherwise be silently flattened by this panel.

        `stats_registry`/`envelope_registry` are the hidden per-category mean
        +/- 2-sigma and envelope artists built by _build_xy_stat_artists() /
        _build_spider_stat_artists(). When either is non-empty, a
        "Statistics" control is added that reveals them and fades the raw
        points/lines, without needing to re-plot (Qt dock path only).

        Styles imported from the layer ('source': 'layer', see
        _build_default_category_styles) start hidden when their renderer
        category is unchecked, show their renderer label, and - when
        `restyle_layer_categories` is True - have their full style (incl.
        size) pushed onto the plotted artists on open. Plots that already
        draw with the imported size (spider diagram) pass False.
        """
        self._add_copy_plot_button(fig)
        if not artist_registry:
            return

        category_counts = category_counts or {}
        category_styles = category_styles or {}
        export_legend_artists = export_legend_artists or {}
        stats_registry = stats_registry or {}
        envelope_registry = envelope_registry or {}
        categories = sorted(artist_registry.keys(), key=lambda x: str(x))
        visible_state = {category: bool(category_styles.get(category, {}).get('visible', True))
                         for category in categories}
        layer_categories = [category for category in categories
                            if category_styles.get(category, {}).get('source') == 'layer']
        # The plot was generated from the dock's current layer/Category
        # selection, so capture them now for "Apply to layer" later on.
        plot_layer_id = self.layer_combo.currentData()
        plot_category_field = self._current_category_field()
        plot_bubble_prefix = self._tab_bubble_prefix()
        plot_bubble = dict(self._last_bubble_info) \
            if bubble_active and getattr(self, '_last_bubble_info', None) else None

        def _display_label(category):
            return category_styles.get(category, {}).get('label') or str(category)

        # Plugin default styles for this plot (before any layer styles were
        # merged in), restored when the panel's "Use layer symbology" is unticked.
        default_styles = {cat: dict(style) for cat, style in
                          getattr(self, '_last_default_category_styles', {}).items()}

        def _leaf_artists(entries):
            for entry in entries:
                artist = entry.get('artist') if isinstance(entry, dict) else entry
                if isinstance(artist, (list, tuple)):
                    yield from _leaf_artists(artist)
                elif artist is not None:
                    yield artist

        # How each artist was first drawn, for the panel's "Use layer
        # symbology" toggle: scatter sizes are restored when it is switched
        # off (the default style's markersize is not the initial scatter
        # size), and lines drawn without markers (spider diagram with
        # markers off) stay marker-less either way.
        drawn_state = {}
        for category in categories:
            for artist in _leaf_artists(artist_registry.get(category, []) +
                                        export_legend_artists.get(category, [])):
                if hasattr(artist, 'get_sizes'):
                    drawn_state[id(artist)] = ('sizes', artist.get_sizes().copy())
                elif hasattr(artist, 'get_marker') and artist.get_marker() in (None, 'None', '', ' '):
                    drawn_state[id(artist)] = ('no_marker',)

        def _restore_drawn_state(category, restore_sizes):
            for artist in _leaf_artists(artist_registry.get(category, []) +
                                        export_legend_artists.get(category, [])):
                saved = drawn_state.get(id(artist))
                if saved is None:
                    continue
                if saved[0] == 'no_marker':
                    artist.set_marker('None')
                elif restore_sizes:
                    artist.set_sizes(saved[1])

        def _count_label(category):
            # "<label> (n=plotted/selected)" for the panel and plot legend.
            return f'{_display_label(category)} ({format_category_count(category_counts, category)})'

        def _apply_legend_labels():
            # Every plot-legend entry reads "<label> (n=plotted/selected)":
            # imported renderer labels replace the raw category value (which
            # comes back when they are removed), and diagram legends that
            # Matplotlib built from the scatter labels gain the counts.
            for category in categories:
                for entry in export_legend_artists.get(category, []):
                    if entry.get('role') == 'legend_label':
                        entry['artist'].set_text(
                            _count_label(category) if category in category_counts
                            else _display_label(category))

        _apply_legend_labels()
        fig.canvas.draw_idle()

        _stats_display_ref = [lambda: None]
        category_order = list(categories)
        zorder_base_cache = {}
        order_spin_by_category = {}

        def _apply_category_order():
            for rank, category in enumerate(category_order):
                bonus = rank * 0.001
                for entry in artist_registry.get(category, []):
                    self._bump_artist_zorder(entry, zorder_base_cache, bonus)
                for entry in stats_registry.get(category, []):
                    self._bump_artist_zorder(entry, zorder_base_cache, bonus)
                for entry in envelope_registry.get(category, []):
                    self._bump_artist_zorder(entry, zorder_base_cache, bonus)
                for entry in export_legend_artists.get(category, []):
                    self._bump_artist_zorder(entry, zorder_base_cache, bonus)
            fig.canvas.draw_idle()

        def _reorder_category(category, new_rank_1indexed):
            new_index = max(0, min(len(category_order) - 1, new_rank_1indexed - 1))
            old_index = category_order.index(category)
            if new_index == old_index:
                return
            category_order.pop(old_index)
            category_order.insert(new_index, category)
            for cat in categories:
                spin = order_spin_by_category.get(cat)
                if spin is None:
                    continue
                spin.blockSignals(True)
                spin.setValue(category_order.index(cat) + 1)
                spin.blockSignals(False)
            _apply_category_order()

        def _apply_category_style(category):
            style = category_styles.get(category, self._default_category_style(0))
            for entry in artist_registry.get(category, []):
                self._apply_style_to_matplotlib_artist(entry, 'marker', style, lock_size=bubble_active)
            for legend_artist in export_legend_artists.get(category, []):
                self._apply_style_to_matplotlib_artist(legend_artist, 'marker', style, lock_size=bubble_active)
            # Keep the mean +/- 2 sigma overlay's colour/marker/size in sync
            # with the individual points' style.
            for stat_artist in stats_registry.get(category, []):
                _restyle_stats_artist(stat_artist, style, lock_size=bubble_active)
            for env_artist in envelope_registry.get(category, []):
                _restyle_envelope_artist(env_artist, style)
            # Re-applying a style resets the raw artist's alpha to the style's
            # own value, which would undo any "Show mean +/- 2 sigma" fade -
            # so reapply that fade on top, if the Statistics toggle is on.
            _stats_display_ref[0]()
            _refresh_selection_overlay()
            fig.canvas.draw_idle()

        def _refresh_selection_overlay():
            # Selected points are redrawn on top (see _attach_scatter_selection);
            # keep those copies in step with visibility, style and fading.
            refresh = getattr(fig, '_geochem_refresh_selection_overlay', None)
            if refresh is not None:
                refresh()

        def _sync_legend_symbols():
            for category in categories:
                style = category_styles.get(category, self._default_category_style(0))
                if category in legend_symbol_by_category:
                    legend_symbol_by_category[category].set_symbol_style(
                        style.get('marker', 'o'), style.get('color', '#000000'))
                    legend_symbol_by_category[category].setToolTip(
                        f"{style.get('marker', 'o')} / {style.get('color', '#000000')}")

        def _refresh_category_visibility():
            for category, visible in visible_state.items():
                for artist in artist_registry.get(category, []):
                    self._set_artist_visible(artist, visible)
                for legend_artist in export_legend_artists.get(category, []):
                    self._set_artist_visible(legend_artist, visible)
            # The Statistics overlay's own visibility/fade also depends on
            # which categories are shown/hidden here.
            _stats_display_ref[0]()
            _refresh_selection_overlay()
            fig.canvas.draw_idle()

        def _apply_all_category_styles():
            for category in categories:
                _apply_category_style(category)
            _sync_legend_symbols()
            _refresh_category_visibility()

        def _apply_initial_layer_styles():
            # No-op for default-styled plots, so their behaviour is unchanged.
            if not layer_categories:
                return
            _apply_legend_labels()
            if restyle_layer_categories:
                for category in layer_categories:
                    _apply_category_style(category)
            _refresh_category_visibility()

        manager = getattr(fig.canvas, 'manager', None)
        window = getattr(manager, 'window', None)

        # Preferred path: a native Qt dock on the right of the Matplotlib window.
        if window is not None and hasattr(window, 'addDockWidget'):
            dock = QDockWidget(title, window)
            dock.setObjectName('GeochemCategoryDock')
            dock.setAllowedAreas(
                LeftDockWidgetArea | RightDockWidgetArea | TopDockWidgetArea | BottomDockWidgetArea)

            panel = QWidget(dock)
            panel_layout = QVBoxLayout(panel)
            panel_layout.setContentsMargins(8, 8, 8, 8)
            panel_layout.setSpacing(6)

            if stats_registry or envelope_registry:
                stats_group = QGroupBox('Statistics', panel)
                stats_layout = QVBoxLayout(stats_group)
                stats_caption = QLabel(
                    "Show each category's statistics, with individual samples "
                    "faded behind them (or replaced by a shaded envelope).", stats_group)
                stats_caption.setWordWrap(True)
                stats_layout.addWidget(stats_caption)

                stats_checkbox = QCheckBox('Show mean ± 2σ', stats_group)
                median_checkbox = QCheckBox('Show median', stats_group)
                median_checkbox.setToolTip(
                    "Open ring around the category's symbol (dashed line on spider diagrams).")
                iqr_checkbox = QCheckBox('Show interquartile range (IQR)', stats_group)
                iqr_checkbox.setToolTip(
                    "25th to 75th percentile, as an unfilled box covering both axes "
                    "(shaded band on spider diagrams).")
                faded_data_checkbox = QCheckBox('Show faded individual data', stats_group)
                faded_data_checkbox.setChecked(True)
                faded_data_checkbox.setEnabled(False)
                faded_data_checkbox.setToolTip(
                    "Keep the individual points/lines, faint and transparent, behind the "
                    "statistics. Untick to show the statistics alone.")
                envelope_checkbox = QCheckBox(
                    'Individual data as envelope (instead of faint points/lines)', stats_group)
                envelope_checkbox.setEnabled(False)
                stats_layout.addWidget(stats_checkbox)
                stats_layout.addWidget(median_checkbox)
                stats_layout.addWidget(iqr_checkbox)
                stats_layout.addWidget(faded_data_checkbox)
                stats_layout.addWidget(envelope_checkbox)

                opacity_row = QHBoxLayout()
                opacity_label = QLabel('Background opacity:', stats_group)
                opacity_spin = QDoubleSpinBox(stats_group)
                opacity_spin.setRange(0.05, 1.0)
                opacity_spin.setDecimals(2)
                opacity_spin.setSingleStep(0.05)
                opacity_spin.setValue(0.30)
                opacity_spin.setEnabled(False)
                opacity_spin.setToolTip(
                    "Opacity of the individual points/lines (or envelope fill) shown "
                    "behind the statistics overlays.")
                opacity_row.addWidget(opacity_label)
                opacity_row.addWidget(opacity_spin)
                stats_layout.addLayout(opacity_row)

                width_row = QHBoxLayout()
                width_label = QLabel('Line thickness:', stats_group)
                width_spin = QDoubleSpinBox(stats_group)
                width_spin.setRange(0.5, 6.0)
                width_spin.setDecimals(1)
                width_spin.setSingleStep(0.2)
                width_spin.setValue(1.8)
                width_spin.setEnabled(False)
                width_spin.setToolTip("Line width of the statistics markers, error bars and boxes.")
                width_row.addWidget(width_label)
                width_row.addWidget(width_spin)
                stats_layout.addLayout(width_row)

                stats_group.setTitle('')
                panel_layout.addWidget(_CollapsibleSection('Statistics', stats_group, True, panel), 0)

                def _apply_stats_display():
                    shown_kinds = {kind for kind, checkbox in (
                        ('mean', stats_checkbox), ('median', median_checkbox),
                        ('iqr', iqr_checkbox)) if checkbox.isChecked()}
                    enabled = bool(shown_kinds)
                    envelope = envelope_checkbox.isChecked()
                    show_faded_data = faded_data_checkbox.isChecked()
                    opacity = opacity_spin.value()
                    line_width = width_spin.value()
                    envelope_checkbox.setEnabled(enabled)
                    # The envelope replaces the faint points/lines, so this
                    # choice only applies without it.
                    faded_data_checkbox.setEnabled(enabled and not envelope)
                    opacity_spin.setEnabled(enabled and (envelope or show_faded_data))
                    width_spin.setEnabled(enabled)
                    for category in categories:
                        cat_visible = visible_state.get(category, True)
                        for entry in stats_registry.get(category, []):
                            self._set_artist_visible(entry, entry['kind'] in shown_kinds and cat_visible)
                        self._set_artist_visible(
                            envelope_registry.get(category, []), enabled and envelope and cat_visible)
                        self._set_artist_linewidth(stats_registry.get(category, []), line_width)
                        for env_artist in envelope_registry.get(category, []):
                            self._set_artist_alpha(env_artist, opacity)
                        style = category_styles.get(category, self._default_category_style(0))
                        base_alpha = float(style.get('alpha', 1.0))
                        if enabled:
                            effective_alpha = opacity if show_faded_data and not envelope else 0.0
                        else:
                            effective_alpha = base_alpha
                        for entry in artist_registry.get(category, []):
                            self._set_artist_alpha(entry, effective_alpha)
                    _refresh_selection_overlay()
                    fig.canvas.draw_idle()

                _stats_display_ref[0] = _apply_stats_display
                for checkbox in (stats_checkbox, median_checkbox, iqr_checkbox,
                                 faded_data_checkbox, envelope_checkbox):
                    checkbox.stateChanged.connect(lambda _state: _apply_stats_display())
                opacity_spin.valueChanged.connect(lambda _val: _apply_stats_display())
                width_spin.valueChanged.connect(lambda _val: _apply_stats_display())

            selection_state = getattr(fig, '_geochem_selection_state', None)
            if selection_state is not None:
                selection_group = QGroupBox('Selection', panel)
                selection_layout = QVBoxLayout(selection_group)
                selection_caption = QLabel(
                    "Drag on the plot to select the samples in an area. Hold Shift, or tick "
                    "\"Add to selection\", to combine several areas. Esc clears the selection.",
                    selection_group)
                selection_caption.setWordWrap(True)
                selection_layout.addWidget(selection_caption)

                tool_row = QHBoxLayout()
                tool_row.addWidget(QLabel('Tool:', selection_group))
                tool_combo = QComboBox(selection_group)
                tool_combo.addItem('Freehand', 'freehand')
                tool_combo.addItem('Rectangle', 'rectangle')
                tool_combo.setCurrentIndex(tool_combo.findData(selection_state['tool']))
                tool_row.addWidget(tool_combo, 1)
                selection_layout.addLayout(tool_row)

                add_checkbox = QCheckBox('Add to selection', selection_group)
                add_checkbox.setChecked(selection_state['add'])
                add_checkbox.setToolTip(
                    "Each new area or clicked sample adds to the current selection "
                    "(union), as when holding Shift.")
                selection_layout.addWidget(add_checkbox)

                clear_selection_btn = QPushButton('Clear selection', selection_group)
                clear_selection_btn.clicked.connect(lambda: selection_state['clear']())
                selection_layout.addWidget(clear_selection_btn)

                def _on_selection_options_changed(*_args):
                    selection_state['tool'] = tool_combo.currentData()
                    selection_state['add'] = add_checkbox.isChecked()
                    selection_state['sync']()
                    # New plots start with the same options.
                    self._plot_selection_prefs.update(
                        tool=selection_state['tool'], add=selection_state['add'])

                tool_combo.currentIndexChanged.connect(_on_selection_options_changed)
                add_checkbox.stateChanged.connect(_on_selection_options_changed)

                selection_group.setTitle('')
                panel_layout.addWidget(_CollapsibleSection('Selection', selection_group, True, panel), 0)

            style_mgmt_group = QGroupBox('Style Management', panel)
            style_mgmt_layout = QVBoxLayout(style_mgmt_group)
            style_mgmt_caption = QLabel(
                'Save, load, reset or delete reusable category style templates.', style_mgmt_group)
            style_mgmt_caption.setWordWrap(True)
            style_mgmt_layout.addWidget(style_mgmt_caption)

            template_row = QHBoxLayout()
            save_template_btn = QPushButton('Save')
            load_template_btn = QPushButton('Load')
            reset_styles_btn = QPushButton('Reset')
            delete_template_btn = QPushButton('Delete')
            save_template_btn.setToolTip('Save the current category styles as a reusable template.')
            load_template_btn.setToolTip('Load a previously saved category style template.')
            reset_styles_btn.setToolTip('Reset category styles to the default palette and markers.')
            delete_template_btn.setToolTip('Delete an existing saved category style template.')
            for btn in (save_template_btn, load_template_btn, reset_styles_btn, delete_template_btn):
                template_row.addWidget(btn)
            style_mgmt_layout.addLayout(template_row)

            # Same option as the dock's "Use layer symbology", but applied
            # live to this plot (and mirrored back to the dock for new plots).
            plot_layer = QgsProject.instance().mapLayer(plot_layer_id) if plot_layer_id else None
            symbology_usable, symbology_reason = symbology_bridge.layer_symbology_status(
                plot_layer, plot_category_field)
            # A toggle button (stays pressed while on), styled like "Apply to layer…".
            layer_symbology_cb = QPushButton('Use layer symbology', style_mgmt_group)
            layer_symbology_cb.setCheckable(True)
            layer_symbology_cb.setChecked(bool(layer_categories))
            layer_symbology_cb.setEnabled(symbology_usable or bool(layer_categories))
            layer_symbology_cb.setToolTip(
                symbology_reason + ' Click again to go back to the default plot styles.'
                if symbology_usable else symbology_reason)
            style_mgmt_layout.addWidget(layer_symbology_cb)

            export_layer_btn = QPushButton('Apply to layer…')
            if plot_category_field:
                export_layer_btn.setToolTip(
                    "Set the map layer's symbology to a Categorized renderer on "
                    f"'{plot_category_field}' using these category colours, markers, sizes "
                    "and visibility (asks for confirmation; the current layer style is kept "
                    "so it can be restored).")
            else:
                export_layer_btn.setEnabled(False)
                export_layer_btn.setToolTip(
                    'This plot has no Category field, so there are no categories to '
                    'apply to the layer.')
            style_mgmt_layout.addWidget(export_layer_btn)
            style_mgmt_group.setTitle('')
            panel_layout.addWidget(_CollapsibleSection('Style Management', style_mgmt_group, False, panel), 0)

            class_group = QGroupBox('Categories', panel)
            class_layout = QVBoxLayout(class_group)
            caption = QLabel(
                'Toggle category visibility, edit its colour, marker, size and transparency, '
                'or set its drawing order (higher number = drawn on top).')
            caption.setWordWrap(True)
            class_layout.addWidget(caption)

            button_row = QHBoxLayout()
            show_btn = QPushButton('All')
            hide_btn = QPushButton('None')
            invert_btn = QPushButton('Invert')
            for btn in (show_btn, hide_btn, invert_btn):
                button_row.addWidget(btn)
            class_layout.addLayout(button_row)

            checkbox_by_category = {}
            controls_widget = QWidget(panel)
            controls_layout = QVBoxLayout(controls_widget)
            controls_layout.setContentsMargins(0, 0, 0, 0)
            controls_layout.setSpacing(4)

            style_button_by_category = {}

            def _style_dialog(category):
                style = category_styles.setdefault(category, self._default_category_style(0)).copy()
                dlg = QDialog(panel)
                dlg.setWindowTitle(f'Category style: {category}')
                layout = QVBoxLayout(dlg)

                form = QFormLayout()
                marker_cb = QComboBox(dlg)
                for label, marker in STYLE_MARKER_OPTIONS_ALL:
                    marker_cb.addItem(label, marker)
                marker_index = marker_cb.findData(style.get('marker', 'o'))
                if marker_index >= 0:
                    marker_cb.setCurrentIndex(marker_index)

                marker_size = QDoubleSpinBox(dlg)
                marker_size.setRange(1.0, 25.0)
                marker_size.setDecimals(1)
                marker_size.setSingleStep(0.5)
                marker_size.setValue(float(style.get('markersize', 8)))
                if bubble_active:
                    marker_size.setEnabled(False)
                    marker_size.setToolTip(
                        "Size is controlled by this plot's bubble scaling and can't be overridden here.")

                line_width = QDoubleSpinBox(dlg)
                line_width.setRange(0.1, 10.0)
                line_width.setDecimals(1)
                line_width.setSingleStep(0.2)
                line_width.setValue(float(style.get('linewidth', 1.5)))

                alpha = QDoubleSpinBox(dlg)
                alpha.setRange(0.05, 1.0)
                alpha.setDecimals(2)
                alpha.setSingleStep(0.05)
                alpha.setValue(float(style.get('alpha', 1.0)))

                colour_value = [mcolors.to_hex(style.get('color', '#000000'))]
                colour_btn = QPushButton('Symbol colour', dlg)
                colour_btn.setStyleSheet(f'background-color: {colour_value[0]};')

                def _choose_colour():
                    colour = QColorDialog.getColor(QColor(colour_value[0]), dlg, 'Symbol colour')
                    if colour.isValid():
                        colour_value[0] = colour.name()
                        colour_btn.setStyleSheet(f'background-color: {colour_value[0]};')
                colour_btn.clicked.connect(_choose_colour)

                hollow_checkbox = QCheckBox('Hollow (white fill, coloured outline)', dlg)
                hollow_checkbox.setChecked(style.get('fill') == 'hollow')

                form.addRow('Symbol shape:', marker_cb)
                form.addRow('Symbol size:', marker_size)
                form.addRow('Symbol colour:', colour_btn)
                form.addRow('Symbol fill:', hollow_checkbox)
                form.addRow('Line width:', line_width)
                form.addRow('Transparency:', alpha)
                layout.addLayout(form)

                buttons = QDialogButtonBox(QDialogButtonBox_Ok | QDialogButtonBox_Cancel, dlg)
                layout.addWidget(buttons)
                buttons.accepted.connect(dlg.accept)
                buttons.rejected.connect(dlg.reject)

                if dlg.exec() == QDialog_Accepted:
                    style.update({
                        'marker': marker_cb.currentData(),
                        'markersize': float(marker_size.value()),
                        'color': colour_value[0],
                        'linewidth': float(line_width.value()),
                        'alpha': float(alpha.value()),
                        'fill': 'hollow' if hollow_checkbox.isChecked() else 'full',
                    })
                    category_styles[category] = style
                    _apply_category_style(category)
                    _sync_legend_symbols()

            for category in categories:
                row_widget = QWidget(controls_widget)
                row_layout = QHBoxLayout(row_widget)
                row_layout.setContentsMargins(0, 0, 0, 0)
                row_layout.setSpacing(4)

                checkbox = QCheckBox(_count_label(category), row_widget)
                checkbox.setChecked(visible_state[category])
                checkbox_by_category[category] = checkbox

                order_spin = QSpinBox(row_widget)
                order_spin.setRange(1, len(categories))
                order_spin.setValue(category_order.index(category) + 1)
                order_spin.setToolTip(
                    'Drawing (z-stack) order: higher numbers draw on top of lower ones.')
                order_spin.setFixedWidth(44)
                order_spin_by_category[category] = order_spin

                style_btn = QPushButton('Style…', row_widget)
                style_btn.setToolTip(f'Edit plotting style for {category}')
                style_button_by_category[category] = style_btn

                def _make_state_callback(cat, cb):
                    def _on_state_changed(state):
                        visible_state[cat] = cb.isChecked()
                        _refresh_category_visibility()
                    return _on_state_changed

                def _make_style_callback(cat):
                    return lambda: _style_dialog(cat)

                def _make_order_callback(cat):
                    return lambda value: _reorder_category(cat, value)

                checkbox.stateChanged.connect(_make_state_callback(category, checkbox))
                style_btn.clicked.connect(_make_style_callback(category))
                order_spin.valueChanged.connect(_make_order_callback(category))
                row_layout.addWidget(checkbox, 1)
                row_layout.addWidget(order_spin, 0)
                row_layout.addWidget(style_btn, 0)
                controls_layout.addWidget(row_widget)

            controls_layout.addStretch(1)

            scroll = QScrollArea(dock)
            scroll.setWidgetResizable(True)
            scroll.setWidget(controls_widget)
            scroll.setMinimumHeight(120)
            class_layout.addWidget(scroll, 1)

            # Categories and Legend sit in a vertical splitter: drag the bar
            # between them to give either more room.
            section_splitter = QSplitter(Qt_Vertical, panel)
            section_splitter.setChildrenCollapsible(False)
            section_splitter.setHandleWidth(6)
            section_splitter.setStyleSheet(
                "QSplitter::handle { background: palette(mid); }"
                "QSplitter::handle:hover { background: palette(highlight); }")
            class_group.setTitle('')
            class_section = _CollapsibleSection('Categories', class_group, True, panel)
            section_splitter.addWidget(class_section)
            panel_layout.addWidget(section_splitter, 1)

            legend_group = QGroupBox('', panel)
            legend_symbol_by_category = {}
            legend_text_by_category = {}
            legend_layout = QVBoxLayout(legend_group)
            legend_layout.setSpacing(4)

            for category in categories:
                style = category_styles.get(category, self._default_category_style(0))
                row_widget = QWidget(legend_group)
                row_layout = QHBoxLayout(row_widget)
                row_layout.setContentsMargins(0, 0, 0, 0)
                row_layout.setSpacing(6)

                marker = style.get('marker', 'o')
                colour = style.get('color', '#000000')
                marker_label = _MarkerSymbolWidget(marker, colour, row_widget)
                marker_label.setToolTip(f'{marker} / {colour}')

                category_label = QLabel(_count_label(category), row_widget)
                category_label.setWordWrap(True)

                row_layout.addWidget(marker_label)
                row_layout.addWidget(category_label, 1)
                legend_layout.addWidget(row_widget)
                legend_symbol_by_category[category] = marker_label
                legend_text_by_category[category] = category_label

            legend_scroll = QScrollArea(dock)
            legend_scroll.setWidgetResizable(True)
            legend_scroll.setWidget(legend_group)
            legend_scroll.setMinimumHeight(60)
            legend_section = _CollapsibleSection('Legend', legend_scroll, True, panel)
            section_splitter.addWidget(legend_section)
            section_splitter.setStretchFactor(0, 3)
            section_splitter.setStretchFactor(1, 1)
            section_splitter.setSizes([420, 150])

            # Collapsing one of the two splitter sections gives its space to the
            # other; remember the split so expanding restores it.
            splitter_memory = {'sizes': None}

            def _remember_splitter_sizes(_expanded):
                # Only worth keeping while both sections are open.
                if class_section.is_expanded() and legend_section.is_expanded():
                    splitter_memory['sizes'] = section_splitter.sizes()

            def _restore_splitter_sizes(expanded):
                saved = splitter_memory['sizes']
                if expanded and saved and class_section.is_expanded() and legend_section.is_expanded():
                    section_splitter.setSizes(saved)

            for section in (class_section, legend_section):
                section.toggling.connect(_remember_splitter_sizes)
                section.toggled.connect(_restore_splitter_sizes)

            # The whole panel scrolls, so the dock can be dragged much smaller
            # (in either direction) without clipping its controls.
            body = QScrollArea(dock)
            body.setWidgetResizable(True)
            body.setWidget(panel)

            # Custom title bar: collapse/expand button, title, float button.
            dock_min_width, dock_min_height, strip_size, size_max = 180, 120, 28, 16777215
            title_bar = QWidget(dock)
            title_layout = QHBoxLayout(title_bar)
            title_layout.setContentsMargins(2, 2, 4, 2)
            title_layout.setSpacing(4)
            collapse_btn = QToolButton(title_bar)
            collapse_btn.setAutoRaise(True)
            collapse_btn.setFixedSize(22, 22)
            title_label = QLabel(title, title_bar)
            title_label.setStyleSheet('font-weight: bold;')
            float_btn = QToolButton(title_bar)
            float_btn.setAutoRaise(True)
            float_btn.setFixedSize(22, 22)
            float_btn.setText('\u29c9')
            float_btn.setToolTip('Float this panel in its own window / dock it back')
            title_layout.addWidget(collapse_btn)
            title_layout.addWidget(title_label, 1)
            title_layout.addWidget(float_btn)
            bar_height = title_bar.sizeHint().height() + 4

            dock.setTitleBarWidget(title_bar)
            dock.setWidget(body)
            dock.setFeatures(QDockWidget_Movable | QDockWidget_Floatable)
            window.addDockWidget(RightDockWidgetArea, dock)

            # Visible, hover-highlighted drag bars between the plot and the panel.
            if not window.property('geochemSeparatorStyled'):
                window.setStyleSheet(
                    window.styleSheet() +
                    " QMainWindow::separator { background: palette(mid); width: 6px; height: 6px; }"
                    " QMainWindow::separator:hover { background: palette(highlight); }")
                window.setProperty('geochemSeparatorStyled', True)

            collapse_state = {'collapsed': False, 'area': RightDockWidgetArea, 'size': None}

            def _dock_side():
                """'left'/'right'/'top'/'bottom' when docked, None when floating."""
                if dock.isFloating():
                    return None
                area = collapse_state['area']
                if area == LeftDockWidgetArea:
                    return 'left'
                if area == TopDockWidgetArea:
                    return 'top'
                if area == BottomDockWidgetArea:
                    return 'bottom'
                return 'right'

            def _relayout_collapse():
                """Re-apply size limits, visibility and arrow for the current
                side and collapsed/expanded state."""
                side = _dock_side()
                collapsed = collapse_state['collapsed']
                sideways = side in ('left', 'right')
                body.setVisible(not collapsed)
                # A collapsed side dock is a slim strip that only has room for the button.
                title_label.setVisible(not (collapsed and sideways))
                float_btn.setVisible(not (collapsed and sideways))
                if collapsed and sideways:
                    dock.setMinimumSize(strip_size, 0)
                    dock.setMaximumSize(strip_size, size_max)
                elif collapsed:
                    dock.setMinimumSize(0, bar_height)
                    dock.setMaximumSize(size_max, bar_height)
                else:
                    dock.setMinimumSize(dock_min_width, dock_min_height)
                    dock.setMaximumSize(size_max, size_max)

                # The arrow points to where the panel goes when collapsing,
                # and back towards the plot when expanding.
                collapse_arrows = {'right': '\u25b6', 'left': '\u25c0', 'top': '\u25b2',
                                   'bottom': '\u25bc', None: '\u25b2'}
                expand_arrows = {'right': '\u25c0', 'left': '\u25b6', 'top': '\u25bc',
                                 'bottom': '\u25b2', None: '\u25bc'}
                arrows = expand_arrows if collapsed else collapse_arrows
                collapse_btn.setText(arrows[side])
                collapse_btn.setToolTip(
                    'Expand the panel' if collapsed else 'Collapse the panel to give the plot more room')

            def _orientation():
                """'h' for a left/right dock, 'v' for top/bottom, 'f' when floating."""
                side = _dock_side()
                return 'f' if side is None else ('h' if side in ('left', 'right') else 'v')

            def _set_collapsed(collapsed):
                if collapsed == collapse_state['collapsed']:
                    return
                if collapsed:
                    collapse_state['size'] = (dock.width(), dock.height(), _orientation())
                collapse_state['collapsed'] = collapsed
                _relayout_collapse()
                if collapsed:
                    return
                # Restore the size from before collapsing, unless the panel was
                # moved to a different kind of place meanwhile (e.g. from the
                # right edge to the bottom), where that size would be wrong.
                width, height, orientation = collapse_state['size'] or (None, None, None)
                if orientation != _orientation():
                    width = max(300, dock_min_width)
                    height = min(260, max(dock_min_height, int(window.height() * 0.4)))
                try:
                    orientation = _orientation()
                    if orientation == 'h':
                        window.resizeDocks([dock], [width], Qt_Horizontal)
                    elif orientation == 'v':
                        window.resizeDocks([dock], [height], Qt_Vertical)
                    else:
                        dock.resize(width, 480 if height is None else height)
                except Exception:  # nosec B110 - restoring the old size is cosmetic only
                    pass

            def _on_dock_location_changed(area):
                collapse_state['area'] = area
                _relayout_collapse()

            collapse_btn.clicked.connect(lambda: _set_collapsed(not collapse_state['collapsed']))
            float_btn.clicked.connect(lambda: dock.setFloating(not dock.isFloating()))
            dock.dockLocationChanged.connect(_on_dock_location_changed)
            dock.topLevelChanged.connect(lambda floating: _relayout_collapse())
            _relayout_collapse()
            try:
                initial_width = min(max(300, panel.sizeHint().width() + 24), int(window.width() * 0.4))
                window.resizeDocks([dock], [max(initial_width, dock_min_width)], Qt_Horizontal)
            except Exception:  # nosec B110 - initial width is cosmetic only
                pass

            def _set_checkbox_state(category, state):
                checkbox = checkbox_by_category[category]
                if checkbox.isChecked() != state:
                    checkbox.blockSignals(True)
                    checkbox.setChecked(state)
                    checkbox.blockSignals(False)

            def _show_all():
                for category in categories:
                    visible_state[category] = True
                    _set_checkbox_state(category, True)
                _refresh_category_visibility()

            def _hide_all():
                for category in categories:
                    visible_state[category] = False
                    _set_checkbox_state(category, False)
                _refresh_category_visibility()

            def _invert():
                for category in categories:
                    visible_state[category] = not visible_state[category]
                    _set_checkbox_state(category, visible_state[category])
                _refresh_category_visibility()

            def _template_key():
                key = style_template_key or 'default'
                return str(key) if str(key).strip() else 'default'

            def _template_name(default_name=None):
                default_name = default_name or _template_key()
                name, ok = QInputDialog.getText(
                    panel, 'Category style template', 'Template name:', text=str(default_name))
                if not ok:
                    return None
                name = str(name).strip()
                return name or None

            def _save_template():
                name = _template_name(_template_key())
                if not name:
                    return
                data = self._load_style_templates()
                templates = data.setdefault('templates', {})
                templates[name] = {
                    'categoryField': _template_key(),
                    'styles': {
                        str(category): self._normalise_category_style(
                            category_styles.get(category, self._default_category_style(i)), i)
                        for i, category in enumerate(categories)
                    }
                }
                try:
                    path = self._save_style_templates(data)
                except Exception as exc:
                    QMessageBox.critical(panel, 'Save styles', f'Could not save style template:\n{exc}')
                    return
                QMessageBox.information(panel, 'Save styles', f'Style template "{name}" saved to:\n{path}')

            def _load_template():
                data = self._load_style_templates()
                templates = data.get('templates', {}) if isinstance(data, dict) else {}
                if not templates:
                    QMessageBox.information(panel, 'Load styles', 'No saved category style templates were found.')
                    return
                names = sorted(templates.keys(), key=lambda x: str(x).lower())
                preferred = _template_key()
                current_index = names.index(preferred) if preferred in names else 0
                name, ok = QInputDialog.getItem(
                    panel, 'Load styles', 'Select a style template:', names, current_index, False)
                if not ok or not name:
                    return
                template = templates.get(str(name), {})
                styles = template.get('styles', {}) if isinstance(template, dict) else {}
                if not isinstance(styles, dict) or not styles:
                    QMessageBox.warning(panel, 'Load styles',
                                        'The selected style template does not contain any category styles.')
                    return
                for i, category in enumerate(categories):
                    if str(category) in styles:
                        category_styles[category] = self._normalise_category_style(styles[str(category)], i)
                _apply_all_category_styles()
                # New and regenerated plots use it too, until Reset or another Load.
                self._set_session_style({'name': str(name), 'styles': dict(styles)})

            def _reset_styles():
                question = 'Reset all category styles to the default palette?'
                if self._session_style:
                    question += (f'\n\nNew plots will also stop using the style template '
                                 f'"{self._session_style["name"]}" loaded for this session.')
                reply = QMessageBox.question(
                    panel, 'Reset styles', question,
                    QMessageBox_Yes | QMessageBox_No, QMessageBox_No)
                if reply != QMessageBox_Yes:
                    return
                for i, category in enumerate(categories):
                    category_styles[category] = self._default_category_style(i)
                _apply_all_category_styles()
                self._set_session_style(None)

            def _delete_template():
                data = self._load_style_templates()
                templates = data.get('templates', {}) if isinstance(data, dict) else {}
                if not templates:
                    QMessageBox.information(panel, 'Delete styles', 'No saved category style templates were found.')
                    return
                names = sorted(templates.keys(), key=lambda x: str(x).lower())
                preferred = _template_key()
                current_index = names.index(preferred) if preferred in names else 0
                name, ok = QInputDialog.getItem(
                    panel, 'Delete styles', 'Select a style template to delete:', names, current_index, False)
                if not ok or not name:
                    return
                reply = QMessageBox.question(
                    panel, 'Delete styles', f'Delete style template "{name}" permanently?',
                    QMessageBox_Yes | QMessageBox_No, QMessageBox_No)
                if reply != QMessageBox_Yes:
                    return
                templates.pop(str(name), None)
                data['templates'] = templates
                try:
                    path = self._save_style_templates(data)
                except Exception as exc:
                    QMessageBox.critical(panel, 'Delete styles', f'Could not delete style template:\n{exc}')
                    return
                QMessageBox.information(panel, 'Delete styles', f'Style template "{name}" deleted from:\n{path}')

            show_btn.clicked.connect(_show_all)
            hide_btn.clicked.connect(_hide_all)
            invert_btn.clicked.connect(_invert)
            save_template_btn.clicked.connect(_save_template)
            load_template_btn.clicked.connect(_load_template)
            reset_styles_btn.clicked.connect(_reset_styles)
            delete_template_btn.clicked.connect(_delete_template)
            def _toggle_layer_symbology(_state):
                use = layer_symbology_cb.isChecked()
                changed = set(layer_categories)
                if use:
                    layer = QgsProject.instance().mapLayer(plot_layer_id) if plot_layer_id else None
                    usable, reason = symbology_bridge.layer_symbology_status(layer, plot_category_field)
                    if not usable:
                        QMessageBox.information(panel, 'Use layer symbology', reason)
                        layer_symbology_cb.blockSignals(True)
                        layer_symbology_cb.setChecked(False)
                        layer_symbology_cb.blockSignals(False)
                        layer_symbology_cb.setToolTip(reason)
                        return
                    # Re-read the renderer, in case the map was restyled since plotting.
                    imported = symbology_bridge.read_layer_category_styles(layer, plot_category_field)
                    new_layer_categories = []
                    for category in categories:
                        style = imported.get(str(category))
                        if not style:
                            continue
                        merged = dict(category_styles.get(category) or default_styles.get(category)
                                      or self._default_category_style(0))
                        merged.update(style)
                        category_styles[category] = merged
                        visible_state[category] = bool(merged.get('visible', True))
                        new_layer_categories.append(category)
                else:
                    # Back to the plugin defaults for every layer-styled category.
                    for i, category in enumerate(categories):
                        if category in changed:
                            category_styles[category] = dict(
                                default_styles.get(category) or self._default_category_style(i))
                            visible_state[category] = True
                    new_layer_categories = []
                layer_categories[:] = new_layer_categories
                changed.update(new_layer_categories)

                for category in categories:
                    text = _count_label(category)
                    checkbox_by_category[category].setText(text)
                    _set_checkbox_state(category, visible_state[category])
                    if category in legend_text_by_category:
                        legend_text_by_category[category].setText(text)
                _apply_legend_labels()
                for category in categories:
                    if category in changed:
                        _apply_category_style(category)
                        _restore_drawn_state(category, restore_sizes=not use)
                _sync_legend_symbols()
                _refresh_category_visibility()

                # Keep the dock's option in step, so the next plot matches.
                if self.use_layer_symbology.isEnabled():
                    self.use_layer_symbology.blockSignals(True)
                    self.use_layer_symbology.setChecked(use)
                    self.use_layer_symbology.blockSignals(False)
                    # A data-defined symbol size on the layer becomes this
                    # plot tab's Bubble Size setting; bubble sizes need the
                    # plot to be regenerated.
                    bubble_settings = self._apply_layer_bubble_settings(plot_bubble_prefix) if use else None
                    if bubble_settings:
                        method_labels = {m: label for label, m in BUBBLE_SCALE_METHODS.items()}
                        details = [f"Size by: {bubble_settings['size_field']}"]
                        if bubble_settings.get('method'):
                            details.append(f"Scaling: {method_labels[bubble_settings['method']]}")
                        if bubble_settings.get('min_size') and bubble_settings.get('max_size'):
                            details.append(f"Size: {bubble_settings['min_size']:.0f} – "
                                           f"{bubble_settings['max_size']:.0f} pt²")
                        message = ("The layer's symbology also sizes symbols by a field. Its "
                                   "Bubble Size settings have been set in the plugin window:\n\n  " +
                                   "\n  ".join(details) +
                                   "\n\nGenerate the plot again to apply them.")
                        if bubble_settings.get('note'):
                            message += f"\n\n{bubble_settings['note']}"
                        QMessageBox.information(panel, 'Use layer symbology', message)

            layer_symbology_cb.toggled.connect(_toggle_layer_symbology)
            export_layer_btn.clicked.connect(lambda: self._export_styles_to_layer(
                panel, plot_layer_id, plot_category_field, categories,
                category_styles, visible_state, bubble=plot_bubble))

            _apply_initial_layer_styles()

            self._category_controls = {
                'dock': dock, 'panel': panel, 'checkboxes': checkbox_by_category,
                'style_buttons': style_button_by_category, 'styles': category_styles,
                'visible_state': visible_state, 'layer_symbology': layer_symbology_cb,
            }
            return

        # Fallback for non-Qt Matplotlib backends: on-axes CheckButtons/Button,
        # visibility toggling only (no per-category style editing).
        labels = [_count_label(category) for category in categories]
        label_to_category = dict(zip(labels, categories))
        try:
            fig.subplots_adjust(right=0.68)
        except Exception:  # nosec B110 - best-effort layout tweak, must not block the fallback legend controls
            pass

        check_ax = fig.add_axes([0.72, 0.42, 0.25, 0.45])
        check_ax.set_title('Categories', fontsize=9)
        checks = CheckButtons(check_ax, labels, [visible_state[c] for c in categories])
        _apply_initial_layer_styles()

        def _set_button_state(index, state):
            if checks.get_status()[index] != state:
                checks.set_active(index)

        def _on_clicked(label):
            category = label_to_category.get(label)
            if category is None:
                return
            index = categories.index(category)
            visible_state[category] = checks.get_status()[index]
            _refresh_category_visibility()

        checks.on_clicked(_on_clicked)
        show_ax = fig.add_axes([0.72, 0.32, 0.075, 0.05])
        hide_ax = fig.add_axes([0.81, 0.32, 0.075, 0.05])
        invert_ax = fig.add_axes([0.90, 0.32, 0.075, 0.05])
        show_btn = Button(show_ax, 'All')
        hide_btn = Button(hide_ax, 'None')
        invert_btn = Button(invert_ax, 'Invert')

        def _show_all(event=None):
            for i, category in enumerate(categories):
                visible_state[category] = True
                _set_button_state(i, True)
            _refresh_category_visibility()

        def _hide_all(event=None):
            for i, category in enumerate(categories):
                visible_state[category] = False
                _set_button_state(i, False)
            _refresh_category_visibility()

        def _invert(event=None):
            for i, category in enumerate(categories):
                visible_state[category] = not visible_state[category]
                _set_button_state(i, visible_state[category])
            _refresh_category_visibility()

        show_btn.on_clicked(_show_all)
        hide_btn.on_clicked(_hide_all)
        invert_btn.on_clicked(_invert)
        self._category_controls = {
            'checkbuttons': checks, 'buttons': (show_btn, hide_btn, invert_btn),
            'visible_state': visible_state, 'axes': (check_ax, show_ax, hide_ax, invert_ax),
        }

    def get_numeric_field_names(self):
        """Get numeric field names from the current layer."""
        layer_id = self.layer_combo.currentData()
        if layer_id is None:
            return []
        layer = QgsProject.instance().mapLayer(layer_id)
        if layer is None:
            return []

        numeric_types = {QVariant.Int, QVariant.LongLong, QVariant.Double,
                        QVariant.UInt, QVariant.ULongLong}
        return [f.name() for f in layer.fields() if f.type() in numeric_types]
    

    def refresh_custom_xy_combos(self):
        """Refresh custom XY combo boxes based on the show-all-fields checkbox."""
        if self.custom_show_all_fields.isChecked():
            field_names = self.get_numeric_field_names()
            num_items = field_names                   # numerator: no '1 (none)'
            denom_items = ['1 (none)'] + field_names  # denominator: '1 (none)' at top
        else:
            # Restore predefined lists
            num_items = CUSTOM_XY_ELEMENTS[1:]
            denom_items = CUSTOM_XY_ELEMENTS
        for combo in [self.x_num_combo, self.y_num_combo]:
            self._repopulate_combo(combo, num_items)
        for combo in [self.x_denom_combo, self.y_denom_combo, self.custom_bubble_field_combo]:
            self._repopulate_combo(combo, denom_items)

    def refresh_custom_ternary_combos(self):
        """Refresh ternary apex combo boxes based on the show-all-fields checkbox."""
        num_combos   = [self.tern_a_num_combo,   self.tern_b_num_combo,   self.tern_c_num_combo]
        denom_combos = [self.tern_a_denom_combo, self.tern_b_denom_combo, self.tern_c_denom_combo]
        if self.tern_show_all_fields.isChecked():
            field_names = self.get_numeric_field_names()
            num_items   = field_names
            denom_items = ['1 (none)'] + field_names
        else:
            num_items   = CUSTOM_XY_ELEMENTS[1:]
            denom_items = CUSTOM_XY_ELEMENTS
        for combo in num_combos:
            self._repopulate_combo(combo, num_items)
        for combo in denom_combos + [self.tern_bubble_field_combo]:
            self._repopulate_combo(combo, denom_items)

    @staticmethod
    def _repopulate_combo(combo, items):
        """Replace a combo's entries, keeping the current selection (all
        ticked entries for a tickable list) where still offered, else the
        first entry."""
        if isinstance(combo, _CheckableComboBox):
            combo.set_items(items)
            return
        prev = combo.currentText()
        combo.blockSignals(True)
        combo.clear()
        combo.addItems(items)
        idx = combo.findText(prev)
        combo.setCurrentIndex(idx if idx >= 0 else 0)
        combo.blockSignals(False)
        fit_popup_width(combo)

    def refresh_petrophysics_combos(self):
        """Populate petrophysics field dropdowns with all fields from the current layer."""
        layer_id = self.layer_combo.currentData()
        layer = QgsProject.instance().mapLayer(layer_id)
        field_names = [f.name() for f in layer.fields()] if layer else []
        for combo in [self.petro_x_field_combo, self.petro_y_field_combo]:
            prev = combo.currentText()
            combo.blockSignals(True)
            combo.clear()
            combo.addItems(field_names)
            idx = combo.findText(prev)
            combo.setCurrentIndex(idx if idx >= 0 else 0)
            combo.blockSignals(False)

        self._repopulate_combo(self.petro_bubble_field_combo, ['1 (none)'] + field_names)

    def generate_custom_ternary_plot(self, layer, features, sample_names):
        """Generate a custom ternary (triangle) diagram.

        Each apex numerator/denominator is a list of ticked entries, added
        together (e.g. Na2O + K2O); see custom_sum_plan() for units. The Log
        scale plots log10(value) on all three apexes, or log10(1 + value) if
        any plotted sample has a value below 1, which plain log10 would turn
        negative (ternary positions need non-negative values).
        """
        log_scale = self.tern_scale_combo.currentIndex() == 1

        def apex_label(num, denom, log_prefix):
            def sum_str(terms, bracket):
                text = ' + '.join(terms)
                return f"({text})" if bracket and len(terms) > 1 else text
            if denom == ['1 (none)']:
                label = sum_str(num, False)
            else:
                label = f"{sum_str(num, True)} / {sum_str(denom, True)}"
            return f"{log_prefix}{label})" if log_prefix else label

        a_num   = self.tern_a_num_combo.checked_items()
        a_denom = self.tern_a_denom_combo.checked_items() or ['1 (none)']
        b_num   = self.tern_b_num_combo.checked_items()
        b_denom = self.tern_b_denom_combo.checked_items() or ['1 (none)']
        c_num   = self.tern_c_num_combo.checked_items()
        c_denom = self.tern_c_denom_combo.checked_items() or ['1 (none)']

        if not a_num or not b_num or not c_num:
            QMessageBox.warning(self, "Warning", "Please select A, B and C fields.")
            return

        size_field, bubble_active, bubble_min_size, bubble_max_size, bubble_method = \
            self._read_bubble_controls('tern')

        # How each (possibly multi-entry) sum is added up.
        sum_factors, unit_problems = {}, []
        for terms in (a_num, a_denom, b_num, b_denom, c_num, c_denom):
            factors, _unit, problem = custom_sum_plan(layer, terms)
            sum_factors[tuple(terms)] = factors
            if problem:
                unit_problems.append(f"{' + '.join(terms)}: {problem}")
        if unit_problems:
            reply = QMessageBox.warning(
                self, "Adding fields with different units",
                "Some ticked entries are added together although their units could not be "
                "brought to a common unit:\n\n" + "\n".join(unit_problems) +
                "\n\nMake sure that fields added together are concentrations reported in the "
                "same unit. Plot anyway?",
                QMessageBox_Ok | QMessageBox_Cancel, QMessageBox_Cancel)
            if reply != QMessageBox_Ok:
                return

        # Check that all required fields exist in the layer
        elements_needed = set()
        for elem in a_num + a_denom + b_num + b_denom + c_num + c_denom + \
                self._bubble_terms('tern'):
            if elem != '1 (none)':
                elements_needed.add(elem)
        missing = [e for e in sorted(elements_needed) if not _is_custom_term_available(layer, e)]
        if missing:
            QMessageBox.warning(self, "Warning",
                f"Missing elements: {', '.join(missing)}\nPlot cannot be generated.")
            return

        # Compute raw A, B, C values per sample
        candidates = []
        for feature, name in zip(features, sample_names):
            def val(num, denom):
                n = custom_sum_value(feature, layer, num, sum_factors[tuple(num)])
                if num == denom:
                    return 1.0 if n is not None and n > 0 else None
                if denom == ['1 (none)']:
                    return n if (n is not None and n > 0) else None
                d = custom_sum_value(feature, layer, denom, sum_factors[tuple(denom)])
                if n is None or d is None or d == 0:
                    return None
                return n / d

            a = val(a_num, a_denom)
            b = val(b_num, b_denom)
            c = val(c_num, c_denom)

            if a is None or b is None or c is None:
                continue
            if log_scale and min(a, b, c) < 0:
                continue  # no logarithm, whichever form is used
            candidates.append(((a, b, c), feature, name))

        # Log scale: plain log10 unless a plotted value below 1 requires the
        # +1 offset, applied to all three apexes so they stay comparable.
        log_offset = 1.0 if log_scale and any(min(v) < 1 for v, _f, _n in candidates) else 0.0
        log_prefix = ''
        if log_scale:
            log_prefix = 'log10(1 + ' if log_offset else 'log10('

        a_label = apex_label(a_num, a_denom, log_prefix)
        b_label = apex_label(b_num, b_denom, log_prefix)
        c_label = apex_label(c_num, c_denom, log_prefix)

        raw_data = []
        valid_features = []
        valid_names = []
        fid_list = []
        size_data = []

        for values, feature, name in candidates:
            a, b, c = (math.log10(log_offset + v) for v in values) if log_scale else values

            if (a + b + c) == 0:
                continue

            raw_data.append((a, b, c))
            valid_features.append(feature)
            valid_names.append(name)
            fid_list.append(feature.id())
            size_data.append(self._bubble_value(feature, layer, self._tab_bubble_prefix()) if bubble_active else None)

        if not raw_data:
            QMessageBox.warning(self, "Warning", "No valid data points to plot.")
            return

        bubble_vmin = bubble_vmax = None
        if bubble_active:
            bubble_vmin, bubble_vmax, bubble_active = self._compute_bubble_range(
                'tern', size_data, [True] * len(size_data), bubble_method)
        sample_sizes = None
        if bubble_active:
            sample_sizes = [
                bubble_symbol_size(v, bubble_vmin, bubble_vmax, bubble_min_size, bubble_max_size, bubble_method)
                if v is not None else bubble_min_size
                for v in size_data
            ]

        category_styles, unique_categories = self._build_default_category_styles(valid_names)
        category_colors, category_markers, sample_colors, sample_markers = \
            self._category_arrays_from_styles(category_styles, valid_names)

        fig, ax = plt.subplots(figsize=(10, 9))
        # The UI defines A = top apex, B = bottom-left, C = bottom-right, but
        # plot_ternary_axes() takes labels in (bottom-left, bottom-right, top)
        # order and ternary_to_cartesian() puts its 1st/2nd/3rd values at
        # bottom-left/bottom-right/top. Labels and data must use the same
        # order, so both are given as (B, C, A).
        plot_ternary_axes(ax, [b_label, c_label, a_label])
        plot_triples = [(b, c, a) for a, b, c in raw_data]

        # Build pts_data (cartesian) and fid_to_scatter via _scatter_grouped
        # Pass ternary coords as 3-tuples: _scatter_grouped normalises internally
        fid_to_scatter, category_artists = _scatter_grouped(
            ax, plot_triples, fid_list, valid_names, sample_colors,
            sample_markers if self.tern_markers.isChecked() else [],
            show_category_legend=self.tern_legend.isChecked(),
            category_colors=category_colors, sample_sizes=sample_sizes,
        )
        artist_registry = {cat: [{'artist': a, 'role': 'scatter'} for a in arts]
                           for cat, arts in category_artists.items()}

        # Build pts_data list in the same fid order for _attach_scatter_selection
        pts_data = []
        ordered_fids = []
        for (bl, br, top), fid in zip(plot_triples, fid_list):
            if fid in fid_to_scatter:
                x, y = ternary_to_cartesian(bl, br, top)
                pts_data.append((x, y))
                ordered_fids.append(fid)

        fid_to_name = dict(zip(fid_list, valid_names))
        fid_to_size = dict(zip(fid_list, sample_sizes)) if sample_sizes else None
        stat_groups = _build_cat_groups_from_points(
            pts_data, [fid_to_name[f] for f in ordered_fids], category_colors, category_markers,
            sizes=([fid_to_size[f] for f in ordered_fids] if fid_to_size else None))
        stats_registry, envelope_registry = _build_xy_stat_artists(ax, stat_groups)

        title = f"{a_label}  –  {b_label}  –  {c_label}  (n={len(raw_data)})"
        ax.set_title(title, fontsize=11, pad=12)

        category_counts = category_count_pairs(sample_names, valid_names)
        export_legend_artists = {}
        category_legend_obj = None
        if self.tern_legend.isChecked() and len(unique_categories) > 0:
            export_legend_artists = self._build_category_legend(
                ax, unique_categories, category_styles, category_counts,
                bbox_to_anchor=(0.5, -0.05), fontsize=8)
            category_legend_obj = ax.get_legend()

        if bubble_active:
            self._add_bubble_size_legend(
                ax, bubble_vmin, bubble_vmax, bubble_min_size, bubble_max_size, bubble_method,
                self._bubble_label(layer, self._tab_bubble_prefix()), category_legend_obj)

        self._apply_title_prefix(ax)
        self._apply_colour_by(fig, ax, layer, fid_to_scatter=fid_to_scatter, legend_artists=export_legend_artists)
        plt.tight_layout()
        fit_figure_layout(fig, ax)
        plt.show()
        self._attach_scatter_selection(fig, ax, pts_data, ordered_fids, fid_to_scatter, layer.id())
        self._open_category_panel(
            fig, artist_registry, category_counts=category_counts, category_styles=category_styles,
            style_template_key=self._category_field_label(), export_legend_artists=export_legend_artists,
            title='Ternary Plot Categories', bubble_active=bubble_active,
            stats_registry=stats_registry, envelope_registry=envelope_registry)
        self.current_fig = fig
