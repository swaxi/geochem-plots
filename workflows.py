"""
Guided geochemical workflows (Discrimination/Classification tab >
Workflows): step-by-step routines whose steps explain what to look for and
run the matching plots and classifications on the current layer.

- Barcode classification of Eastern Goldfields greenstone volcanics
  (Lowrey et al. 2021; Barnes et al. 2012), written to the field "Barcode".
- Porphyry Cu rock classification from immobile elements (after S. Halley's
  porphyry rock classification workflow).
- VMS rock classification and alteration (Hallberg 1984; Pearce 1996;
  Large et al. 2001), merged into the field "VMS_Class".
"""

from statistics import NormalDist

from qgis.PyQt.QtCore import Qt
from qgis.PyQt.QtWidgets import (QDialog, QGroupBox, QHBoxLayout, QLabel, QMessageBox,
                                 QPushButton, QScrollArea, QVBoxLayout, QWidget)

# Diagram keys (see geochem_dock.ALL_DIAGRAMS).
HALLBERG_1984 = 'Rock Classification/Regolith/Classification/Ti vs Zr (Hallberg, 1984)'
PEARCE_1996 = 'Rock Classification/Trace Elements/Volcanic Rocks Modified (Pearce, 1996)'
BOX_PLOT_TOTAL_FE = 'Exploration/Alteration Vectoring/Alteration Box Plot (Total Fe)'
V_SC_VS_SC = 'Exploration/Porphyry Cu Exploration/Scott Halley/VSc vs Sc'

HALLBERG_FELSIC = ('Andesite', 'Dacite', 'Rhyolite')
BARCODE_FIELD = 'Barcode'
VMS_FIELD = 'VMS_Class'

# Immobile elements of the porphyry workflow, with the unit they are shown in.
PORPHYRY_ELEMENTS = [('Sc', 'ppm'), ('Ti', 'pct'), ('Th', 'ppm'), ('V', 'ppm'), ('Zr', 'ppm'),
                     ('Nb', 'ppm'), ('P', 'ppm'), ('Al', 'pct'), ('Cr', 'ppm')]
CENSORED_LIMIT = 70.0  # % of censored values beyond which an element is unreliable

# ---------------------------------------------------------------------------
# Barcode classification (Lowrey et al. 2021)
# ---------------------------------------------------------------------------

# Primitive-mantle Al2O3/TiO2 (McDonough & Sun 1995: 4.45 / 0.201 wt%), used
# to normalise the komatiite [Al/Ti]N ratio.
AL_TI_PRIMITIVE_MANTLE = 4.45 / 0.201

# Mafic "barcodes": every ratio (element ppm / TiO2 wt%) within its range.
BARCODE_BASALTS = [
    ('LTB', {'Th': (0.001, 0.83), 'Nb': (1.25, 2.77), 'Zr': (40, 75), 'La': (0.001, 5.55)}),
    ('ITB', {'Th': (0.83, 2.86), 'Nb': (2.77, 4.44), 'Zr': (75, 92), 'La': (5.55, 11.11)}),
    ('HTSB', {'Th': (2.86, 6.66), 'Nb': (4.44, 7), 'Zr': (92, 133.3), 'La': (11.11, 28.57)}),
    ('EMI', {'Th': (6.66, None), 'Nb': (7, None), 'Zr': (133.3, None), 'La': (28.57, None)}),
]
BARCODE_FELSIC = [('Andesitic', 58, 63), ('Dacitic', 63, 68), ('Rhyolitic', 68, 77)]


def _within(value, low, high):
    if value is None:
        return False
    return value > low if high is None else low <= value <= high


def barcode_class(v):
    """Barcode class from a dict of SiO2, MgO, Al2O3, TiO2 (wt%) and Th, Nb,
    Zr, La (ppm), None values meaning missing; None if SiO2 is missing."""
    sio2, mgo, tio2 = v.get('SiO2'), v.get('MgO'), v.get('TiO2')
    if sio2 is None:
        return None
    if sio2 > 58:
        for name, low, high in BARCODE_FELSIC:
            if _within(sio2, low, high):
                return name
        return 'Felsic (SiO2 > 77)'
    al_ti_n = None
    if v.get('Al2O3') is not None and tio2:
        al_ti_n = v['Al2O3'] / tio2 / AL_TI_PRIMITIVE_MANTLE
    if mgo is not None and mgo > 18:
        if _within(al_ti_n, 0.58, 0.7):
            return 'Low Al Komatiite'
        if al_ti_n is not None and 0.7 < al_ti_n <= 1.0:
            return 'High Al Komatiite'
        return 'Komatiite'
    if _within(al_ti_n, 0.75, 1.1) and _within(mgo, 10, 18):
        return 'Komatiitic basalt HTSB'
    if tio2:
        ratios = {el: (v[el] / tio2 if v.get(el) is not None else None) for el in ('Th', 'Nb', 'Zr', 'La')}
        for name, ranges in BARCODE_BASALTS:
            if all(_within(ratios[el], *bounds) for el, bounds in ranges.items()):
                return name
    return 'Mafic (unassigned)'


BARCODE_VARIABLES = {'SiO2': 'pct', 'MgO': 'pct', 'Al2O3': 'pct', 'TiO2': 'pct',
                     'Th': 'ppm', 'Nb': 'ppm', 'Zr': 'ppm', 'La': 'ppm'}

# ---------------------------------------------------------------------------
# Workflow definitions
# ---------------------------------------------------------------------------
# Each step: title, text, and optional actions [(button label, action, argument)].

WORKFLOWS = [
    {
        'name': 'Barcode classification of greenstone volcanics (Lowrey et al. 2021)',
        'summary': 'Classifies mafic-ultramafic and felsic volcanic rocks from SiO2, MgO, [Al/Ti]N '
                   'and immobile trace-element / TiO2 ratios, as in the Eastern Goldfields '
                   'greenstone geochemical barcoding project.',
        'references': [
            'Lowrey, J.R., Smithies, R.H. and Grech, L.L. 2021, Eastern Goldfields greenstone geochemical '
            'barcoding project - notes to accompany 2021 data release: Geological Survey of Western '
            'Australia, Record 2021/5, 4p.',
            'Barnes, S.J., Van Kranendonk, M.J. and Sonntag, I. 2012, Geochemistry and tectonic setting of '
            'basalts from the Eastern Goldfields Superterrane: Australian Journal of Earth Sciences, v. 59, '
            'p. 707-735.',
        ],
        'steps': [
            {'title': 'Data',
             'text': 'Needs SiO2, MgO, Al2O3 and TiO2 (wt%) and Th, Nb, Zr and La (ppm), as oxide or '
                     'element fields in any unit. Below-detection values coded as negative numbers are '
                     'treated as missing.'},
            {'title': 'Felsic / mafic split',
             'text': 'SiO2 > 58 wt%: felsic, subdivided by SiO2 into Andesitic (58-63), Dacitic (63-68) '
                     'and Rhyolitic (68-77 wt%). SiO2 ≤ 58 wt%: mafic-ultramafic.'},
            {'title': 'Komatiites',
             'text': 'Mafic samples with MgO > 18 wt% are komatiites: Low Al ([Al/Ti]N 0.58-0.70) or '
                     'High Al ([Al/Ti]N 0.70-1.0). Samples with MgO 10-18 wt% and [Al/Ti]N 0.75-1.1 '
                     'are komatiitic basalts (HTSB).\n[Al/Ti]N is Al2O3/TiO2 normalised to the primitive '
                     'mantle of McDonough & Sun (1995) (Al2O3/TiO2 = 22.1).'},
            {'title': 'Basalt barcodes',
             'text': 'The other mafic samples are assigned when all four ratios (element ppm / TiO2 wt%) '
                     'fall in the ranges of one barcode:\n'
                     'LTB: Th 0.001-0.83, Nb 1.25-2.77, Zr 40-75, La 0.001-5.55\n'
                     'ITB: Th 0.83-2.86, Nb 2.77-4.44, Zr 75-92, La 5.55-11.11\n'
                     'HTSB: Th 2.86-6.66, Nb 4.44-7, Zr 92-133.3, La 11.11-28.57\n'
                     'EMI: Th > 6.66, Nb > 7, Zr > 133.3, La > 28.57\n'
                     'Mafic samples matching none are "Mafic (unassigned)".'},
            {'title': 'Classify',
             'text': f'Writes the class of every feature of the layer to the field "{BARCODE_FIELD}" '
                     'and uses it as the Category, so the map and every plot are coloured by it.',
             'actions': [(f'Classify Layer → {BARCODE_FIELD}', 'barcode', None)]},
        ],
    },
    {
        'name': 'Porphyry Cu rock classification from immobile elements',
        'summary': 'YX plots of immobile elements (Sc, Ti vs Th, V, Zr, Nb, P, Al, Cr) to group '
                   'igneous rocks of a porphyry setting from mafic to felsic, then the V/Sc vs Sc '
                   'diagram.',
        'references': [
            'Inspired by Scott Halley\'s porphyry rock classification workflow: '
            'https://www.scotthalley.com.au/tutorials',
            'Halley, S. 2020, Mapping magmatic and hydrothermal processes from routine exploration '
            'geochemical analyses. Economic Geology, v. 115(3).',
        ],
        'steps': [
            {'title': 'Distributions',
             'text': 'Assess the distribution of Sc, Ti, Th, V, Zr, Nb, P, Al and Cr in the selected '
                     f'samples: censored values (below detection, zero or missing) should not exceed '
                     f'{CENSORED_LIMIT:.0f}% of the data for each element.',
             'actions': [('Probability Plots', 'probability', None)]},
            {'title': 'Sc vs immobile elements',
             'text': 'Sc (y) against the other immobile elements characterises the igneous rocks from '
                     'mafic to felsic; Sc substitutes for Fe in silicate minerals. Samples with high Sc '
                     'and low Th are mafic; low Sc and high Th correspond to intermediate to felsic '
                     'compositions.',
             'actions': [('YX Plots: Sc vs Others', 'yx', 'Sc')]},
            {'title': 'Group the samples',
             'text': 'Create as many groups as clusters seen in the YX plots: e.g. add a text field to '
                     'the layer, select each cluster on the plots (lasso/box selection selects the '
                     'samples on the map) and fill the field for the selection, then choose that field '
                     'as the Category.'},
            {'title': 'Ti vs immobile elements',
             'text': 'Ti (y) against the other immobile elements refines the characterisation of the '
                     'mafic rocks. Review and refine the groups as required.',
             'actions': [('YX Plots: Ti vs Others', 'yx', 'Ti')]},
            {'title': 'V/Sc vs Sc',
             'text': 'Picks signatures of high-pressure melting of an amphibole-bearing source, or of '
                     'magnetite fractional crystallisation (decreasing V/Sc with decreasing Sc). Compare '
                     'your groups with the fields of this diagram.',
             'actions': [('Plot V/Sc vs Sc', 'diagram', V_SC_VS_SC)]},
        ],
    },
    {
        'name': 'VMS rock classification and alteration (Hallberg 1984; Large et al. 2001)',
        'summary': 'Classifies volcanic rocks of a VMS setting on the Hallberg (1984) Ti vs Zr '
                   'diagram, compares with Pearce (1996), and characterises the alteration of the '
                   'felsic-intermediate rocks with the alteration box plot.',
        'references': [
            'Hallberg, J.A. 1984, A geochemical aid to igneous rock type identification in deeply '
            'weathered terrain. Journal of Geochemical Exploration, 20: 1-8.',
            'Pearce, J.A. 1996, A user\'s guide to basalt discrimination diagrams. In: Wyman, D.A. (ed.) '
            'Trace Element Geochemistry of Volcanic Rocks: Applications for Massive Sulphide Exploration. '
            'Geological Association of Canada, Short Course Notes 12, 79-113.',
            'Large, R.R. et al. 2001, The alteration box plot: A simple approach to understanding the '
            'relationships between alteration mineralogy and lithogeochemistry associated with VHMS '
            'deposits. Economic Geology, vol. 96, pp. 957-971.',
        ],
        'steps': [
            {'title': 'Ti vs Zr (Hallberg 1984)',
             'text': 'Characterises the igneous rocks from mafic to felsic provenance; proven in the '
                     'Yilgarn and Abitibi greenstone belts for weathered and heavily altered rocks.',
             'actions': [('Plot', 'diagram', HALLBERG_1984), ('Classify Layer', 'classify', HALLBERG_1984)]},
            {'title': 'Volcanic rocks (Pearce 1996)',
             'text': 'An alternative to the Hallberg diagram: Nb/Y adds the sub-alkaline to '
                     'ultra-alkaline magmatic affinity.',
             'actions': [('Plot', 'diagram', PEARCE_1996), ('Classify Layer', 'classify', PEARCE_1996)]},
            {'title': 'Alteration box plot (Large et al. 2001)',
             'text': 'Meant for rocks of felsic to intermediate origin: selects the samples classified '
                     'as Andesite, Dacite or Rhyolite on the Hallberg diagram and plots them. Its fields '
                     'characterise the hydrothermal alteration of volcanic rocks in a VMS setting.',
             'actions': [('Select Felsic-Intermediate & Plot', 'felsic_box_plot', None)]},
            {'title': 'Merge',
             'text': f'Writes "Hallberg class | box-plot field" to the field "{VMS_FIELD}" (Basalt '
                     'samples keep their Hallberg class only; felsic-intermediate samples outside the '
                     'least-altered boxes are "Altered"), and uses it as the Category: rock type and '
                     'alteration in one field.',
             'actions': [(f'Classify Layer → {VMS_FIELD}', 'vms_merge', None)]},
        ],
    },
]


# ---------------------------------------------------------------------------
# Dialog
# ---------------------------------------------------------------------------

class WorkflowDialog(QDialog):
    """Non-modal guide for one workflow, driving the dock `dock`."""

    def __init__(self, dock, workflow):
        super().__init__(dock)
        self.dock = dock
        self.workflow = workflow
        self.setWindowTitle(workflow['name'])
        self.setAttribute(Qt.WidgetAttribute.WA_DeleteOnClose)
        self.resize(560, 640)

        layout = QVBoxLayout(self)
        summary = QLabel(workflow['summary'])
        summary.setWordWrap(True)
        layout.addWidget(summary)

        body = QWidget()
        body_layout = QVBoxLayout(body)
        for number, step in enumerate(workflow['steps'], 1):
            box = QGroupBox(f"{number}. {step['title']}")
            box_layout = QVBoxLayout(box)
            text = QLabel(step['text'])
            text.setWordWrap(True)
            text.setTextInteractionFlags(Qt.TextInteractionFlag.TextSelectableByMouse)
            box_layout.addWidget(text)
            if step.get('actions'):
                row = QHBoxLayout()
                for label, action, argument in step['actions']:
                    button = QPushButton(label)
                    button.clicked.connect(lambda _=False, a=action, arg=argument: self.run(a, arg))
                    row.addWidget(button)
                row.addStretch()
                box_layout.addLayout(row)
            body_layout.addWidget(box)
        references = QLabel('<b>References</b><br>' + '<br>'.join(workflow['references']))
        references.setWordWrap(True)
        references.setTextInteractionFlags(Qt.TextInteractionFlag.TextBrowserInteraction)
        references.setOpenExternalLinks(True)
        body_layout.addWidget(references)
        body_layout.addStretch()

        scroll = QScrollArea()
        scroll.setWidgetResizable(True)
        scroll.setWidget(body)
        layout.addWidget(scroll, 1)
        close = QPushButton("Close")
        close.clicked.connect(self.close)
        close_row = QHBoxLayout()
        close_row.addStretch()
        close_row.addWidget(close)
        layout.addLayout(close_row)

    # -- helpers -------------------------------------------------------------

    def _layer(self):
        layer = self.dock._current_layer()
        if layer is None:
            QMessageBox.warning(self, "Warning", "Please select a valid layer.")
        return layer

    def _selected_features(self, layer):
        fids = self.dock._selected_feature_ids()
        if not fids:
            QMessageBox.warning(self, "Warning", "Please select at least one sample.")
        return [layer.getFeature(fid) for fid in fids]

    def run(self, action, argument):
        getattr(self, f'_run_{action}')(argument)

    # -- actions -------------------------------------------------------------

    def _run_diagram(self, key):
        if self.dock.select_diagram(key):
            self.dock.generate_plot()

    def _run_classify(self, key):
        layer = self._layer()
        if layer is not None and self.dock.select_diagram(key):
            self.dock.classify_layer(layer, self.dock._current_diagram_class())

    def _run_barcode(self, _):
        from . import geochem_dock as gd
        layer = self._layer()
        if layer is None:
            return
        labels = {}
        for feature in layer.getFeatures():
            values = {}
            for name, unit in BARCODE_VARIABLES.items():
                value = gd.library_variable_value(feature, layer, {'element': name, 'unit': unit})
                values[name] = value if value is not None and value >= 0 else None
            labels[feature.id()] = barcode_class(values)
        self._write(layer, BARCODE_FIELD, labels)

    def _run_vms_merge(self, _):
        from . import geochem_dock as gd
        layer = self._layer()
        if layer is None:
            return
        hallberg = gd.ALL_DIAGRAMS[HALLBERG_1984]
        box_plot = gd.ALL_DIAGRAMS[BOX_PLOT_TOTAL_FE]
        labels = {}
        for feature in layer.getFeatures():
            rock = hallberg.classify_point(*hallberg.calculate_coordinates(feature, layer))
            if rock in HALLBERG_FELSIC:
                coords = box_plot.calculate_coordinates(feature, layer)
                alteration = box_plot.classify_point(*coords) if coords[0] is not None else None
                rock = f"{rock} | {alteration or ('Altered' if coords[0] is not None else 'no box-plot data')}"
            labels[feature.id()] = rock
        self._write(layer, VMS_FIELD, labels)

    def _write(self, layer, field_name, labels):
        if not self.dock.write_text_field(layer, field_name, labels):
            return
        self.dock.use_category_field(field_name)
        counts = {}
        for label in labels.values():
            counts[label or 'NULL (not classified)'] = counts.get(label or 'NULL (not classified)', 0) + 1
        QMessageBox.information(
            self, "Classification Complete",
            f"Field '{field_name}' written to layer '{layer.name()}' ({len(labels)} features):\n\n" +
            '\n'.join(f"{label}: {count}" for label, count in sorted(counts.items(), key=lambda kv: -kv[1])))

    def _run_felsic_box_plot(self, _):
        from . import geochem_dock as gd
        layer = self._layer()
        if layer is None:
            return
        hallberg = gd.ALL_DIAGRAMS[HALLBERG_1984]
        fids = [feature.id() for feature in layer.getFeatures()
                if hallberg.classify_point(*hallberg.calculate_coordinates(feature, layer)) in HALLBERG_FELSIC]
        if not fids:
            QMessageBox.warning(self, "Warning", "No sample of this layer plots as Andesite, Dacite or "
                                                 "Rhyolite on the Hallberg (1984) diagram.")
            return
        layer.selectByIds(fids)
        self._run_diagram(BOX_PLOT_TOTAL_FE)

    def _element_values(self, layer, features, element, unit):
        from . import geochem_dock as gd
        spec = {'element': element, 'unit': unit}
        return [gd.library_variable_value(feature, layer, spec) for feature in features]

    def _run_probability(self, _):
        from . import geochem_dock as gd
        layer = self._layer()
        features = self._selected_features(layer) if layer is not None else []
        if not features:
            return
        plt = gd.plt
        plt.ion()
        fig, axes = plt.subplots(3, 3, figsize=(12, 10))
        normal = NormalDist()
        ticks = [1, 5, 10, 25, 50, 75, 90, 95, 99]
        n = len(features)
        for ax, (element, unit) in zip(axes.flat, PORPHYRY_ELEMENTS):
            values = sorted(v for v in self._element_values(layer, features, element, unit)
                            if v is not None and v > 0)
            censored = 100.0 * (n - len(values)) / n
            unit_label = 'wt%' if unit == 'pct' else unit
            ax.set_title(f"{element} ({unit_label}) - {censored:.0f}% censored", fontsize=10,
                         color='red' if censored > CENSORED_LIMIT else 'black')
            if values:
                first_rank = n - len(values)  # censored values are the lowest ranks
                z = [normal.inv_cdf((first_rank + i + 0.5) / n) for i in range(len(values))]
                ax.scatter(z, values, s=10, color='tab:blue', edgecolors='none')
                ax.set_yscale('log')
            ax.set_xticks([normal.inv_cdf(t / 100.0) for t in ticks])
            ax.set_xticklabels([str(t) for t in ticks], fontsize=7)
            ax.set_xlim(normal.inv_cdf(0.5 / n) - 0.2, normal.inv_cdf(1 - 0.5 / n) + 0.2)
            ax.grid(True, alpha=0.3)
        for ax in axes[-1]:
            ax.set_xlabel('Cumulative probability (%)', fontsize=9)
        fig.suptitle(f'Probability plots of immobile elements (n={n})\n'
                     f'Censored = below detection, zero or missing; more than {CENSORED_LIMIT:.0f}% '
                     'is shown in red', fontsize=11)
        fig.tight_layout()
        plt.show()

    def _run_yx(self, y_element):
        from . import geochem_dock as gd
        layer = self._layer()
        features = self._selected_features(layer) if layer is not None else []
        if not features:
            return
        plt = gd.plt
        plt.ion()
        units = dict(PORPHYRY_ELEMENTS)
        id_field = self.dock.id_field_combo.currentData()
        use_category = bool(id_field) and id_field != gd.NO_CATEGORY_OPTION
        names = [str(f[id_field]) if use_category else gd.NO_CATEGORY_LABEL for f in features]
        category_colors, sample_colors, categories, _, _ = gd.create_categorical_color_map(names)
        y_values = self._element_values(layer, features, y_element, units[y_element])
        others = [(el, unit) for el, unit in PORPHYRY_ELEMENTS if el != y_element]
        fig, axes = plt.subplots(2, 4, figsize=(15, 8))

        def label(element, unit):
            return f"{element} ({'wt%' if unit == 'pct' else unit})"

        for ax, (element, unit) in zip(axes.flat, others):
            x_values = self._element_values(layer, features, element, unit)
            pts = [(x, y, c) for x, y, c in zip(x_values, y_values, sample_colors)
                   if x is not None and y is not None and x > 0 and y > 0]
            if pts:
                xs, ys, cs = zip(*pts)
                ax.scatter(xs, ys, s=14, c=list(cs), edgecolors='black', linewidths=0.3, alpha=0.8)
            ax.set_xlabel(label(element, unit), fontsize=9)
            ax.set_ylabel(label(y_element, units[y_element]), fontsize=9)
            ax.set_title(f'n={len(pts)}', fontsize=9)
            ax.grid(True, alpha=0.3)
        if use_category and len(categories) > 1:
            handles = [gd.Line2D([], [], marker='o', linestyle='', color=category_colors[c], label=c)
                       for c in categories]
            fig.legend(handles=handles, loc='lower center', ncol=min(len(categories), 8), fontsize=8)
        fig.suptitle(f'{y_element} vs immobile elements (n={len(features)})', fontsize=12)
        fig.tight_layout(rect=(0, 0.06 if use_category and len(categories) > 1 else 0, 1, 0.96))
        plt.show()
