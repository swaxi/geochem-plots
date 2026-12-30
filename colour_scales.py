# -*- coding: utf-8 -*-
"""Colour ramps shared by the Crustal Flow Mode, Stereoplot and Geochemistry
Plotting Tools plugins: a selection of Matplotlib ramps plus those of
colour_scales.json (Scientific Colour Maps 8 by Fabio Crameri, MIT licence -
see LICENCE_ScientificColourMaps.txt -, FreezeWarm and plasma in 20 classes),
and helpers to colour symbols by a continuous variable.

The ramps are built as Colormap objects on demand and are not registered in
Matplotlib, so other plugins sharing the interpreter are not affected."""

import json
import os

import matplotlib
import numpy as np
from matplotlib.cm import ScalarMappable
from matplotlib.colors import (LinearSegmentedColormap, ListedColormap, LogNorm, Normalize,
                               to_rgba)

from qgis.core import Qgis, QgsMessageLog
from qgis.PyQt.QtCore import Qt
from qgis.PyQt.QtGui import QColor, QIcon, QPixmap, QPainter, QLinearGradient

# Colour of symbols whose "colour by" value is missing (or <= 0 on a log scale).
MISSING_COLOUR = '#bdbdbd'

MATPLOTLIB_GROUP = 'Matplotlib'
_MATPLOTLIB_RAMPS = ('plasma', 'viridis', 'inferno', 'magma', 'cividis', 'turbo',
                     'coolwarm', 'RdYlBu_r', 'Spectral_r')
_DATA_FILE = os.path.join(os.path.dirname(__file__), 'colour_scales.json')
_custom = None  # {name: {'colors': [...], 'discrete': bool, 'group': str}}
_cache = {}


def _custom_ramps():
    global _custom
    if _custom is None:
        _custom = {}
        try:
            with open(_DATA_FILE, encoding='utf-8') as handle:
                for group, ramps in json.load(handle).items():
                    for name, ramp in ramps.items():
                        _custom[name] = dict(ramp, group=group)
        except (OSError, ValueError) as error:
            QgsMessageLog.logMessage(f'Could not load the colour ramps of {_DATA_FILE}: {error}',
                                     'Colour scales', Qgis.MessageLevel.Warning)
    return _custom


def ramp_groups():
    """[(group, [ramp names])] in display order."""
    groups = [(MATPLOTLIB_GROUP, list(_MATPLOTLIB_RAMPS))]
    for name, ramp in _custom_ramps().items():
        if not groups or groups[-1][0] != ramp['group']:
            groups.append((ramp['group'], []))
        groups[-1][1].append(name)
    return groups


def ramp_names():
    return [name for _group, names in ramp_groups() for name in names]


def get_cmap(name, reverse=False):
    """Matplotlib Colormap for a ramp name (Matplotlib or bundled); falls
    back to plasma for unknown names."""
    key = (name, bool(reverse))
    if key in _cache:
        return _cache[key]
    ramp = _custom_ramps().get(name)
    if ramp is not None:
        colours = ramp['colors']
        cmap = ListedColormap(colours, name=name) if ramp['discrete'] \
            else LinearSegmentedColormap.from_list(name, colours, N=max(256, len(colours)))
    else:
        try:
            cmap = matplotlib.colormaps[name]
        except (AttributeError, KeyError):
            import matplotlib.cm as cm
            cmap = cm.get_cmap(name if name in _MATPLOTLIB_RAMPS else 'plasma')
    if reverse:
        cmap = cmap.reversed()
    _cache[key] = cmap
    return cmap


def ramp_icon(name, width=72, height=14):
    """Gradient preview icon of a ramp, for combo boxes."""
    cmap = get_cmap(name)
    pixmap = QPixmap(width, height)
    painter = QPainter(pixmap)
    gradient = QLinearGradient(0, 0, width, 0)
    steps = 32
    for i in range(steps + 1):
        r, g, b, _a = cmap(i / steps)
        gradient.setColorAt(i / steps, QColor.fromRgbF(r, g, b))
    painter.fillRect(0, 0, width, height, gradient)
    painter.setPen(QColor(90, 90, 90))
    painter.drawRect(0, 0, width - 1, height - 1)
    painter.end()
    return QIcon(pixmap)


def populate_ramp_combo(combo, current=None, default='viridis'):
    """Fill a QComboBox with every ramp (preview icon, group as tooltip,
    separators between groups) and select `current` (else `default`)."""
    combo.setMaxVisibleItems(20)
    for group, names in ramp_groups():
        if combo.count():
            combo.insertSeparator(combo.count())
        for name in names:
            combo.addItem(ramp_icon(name), name)
            combo.setItemData(combo.count() - 1, group, Qt.ItemDataRole.ToolTipRole)
    combo.setCurrentText(current if current in ramp_names() else default)


def value_colours(values, name, reverse=False, log=False):
    """Colour symbols by a continuous variable.

    Returns (RGBA array with one row per value, ScalarMappable for the colour
    bar). Missing values - and values <= 0 on a log scale - get
    MISSING_COLOUR; the mappable is None when no value is usable."""
    data = np.array([np.nan if v is None else float(v) for v in values], dtype=float)
    usable = np.isfinite(data)
    if log:
        with np.errstate(invalid='ignore'):
            usable &= data > 0
    colours = np.tile(to_rgba(MISSING_COLOUR), (len(data), 1))
    if not usable.any():
        return colours, None
    vmin, vmax = float(data[usable].min()), float(data[usable].max())
    if vmax <= vmin:  # a single value: give the norm a non-empty range
        vmax = vmin * 1.01 if log else vmin + max(abs(vmin) * 0.01, 1e-9)
    norm = LogNorm(vmin=vmin, vmax=vmax) if log else Normalize(vmin=vmin, vmax=vmax)
    cmap = get_cmap(name, reverse)
    colours[usable] = cmap(norm(data[usable]))
    mappable = ScalarMappable(norm=norm, cmap=cmap)
    mappable.set_array([])
    return colours, mappable


def value_colour_bar(fig, mappable, label, fontsize=8, **kwargs):
    """Colour bar of a value_colours() mappable (kwargs go to fig.colorbar).
    On a log scale, five evenly spaced ticks with plain labels replace
    Matplotlib's crowded 'a x 10^b' minor-tick labels."""
    bar = fig.colorbar(mappable, **kwargs)
    if isinstance(mappable.norm, LogNorm):
        bar.minorticks_off()
        ticks = np.geomspace(mappable.norm.vmin, mappable.norm.vmax, 5)
        bar.set_ticks(ticks)
        bar.set_ticklabels(['%.3g' % tick for tick in ticks])
    bar.ax.tick_params(labelsize=fontsize - 1)
    bar.set_label(label, fontsize=fontsize)
    return bar
