"""
Tests for the diagram/spider library and the workflows.

The expression compiler and the JSON libraries are tested without QGIS. The
layer tests need QGIS's Python (e.g. the python-qgis launcher) and are
skipped when qgis cannot be imported:

    python -m unittest discover -s tests
"""

import math
import os
import sys
import unittest

PLUGIN_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, PLUGIN_DIR)

import diagram_library as dl  # noqa: E402

try:
    from qgis.core import QgsApplication, QgsFeature, QgsField, QgsGeometry, QgsPointXY, QgsVectorLayer
    from qgis.PyQt.QtCore import QVariant
    QGIS_AVAILABLE = True
except ImportError:
    QGIS_AVAILABLE = False


def evaluate(text, **env):
    fn, _ = dl.compile_expression(text)
    return fn({k.upper(): float(v) for k, v in env.items()})


class ExpressionTests(unittest.TestCase):

    def test_arithmetic_and_precedence(self):
        self.assertAlmostEqual(evaluate('100*(m+k)/(m+n+c+k)', m=2, k=1, n=3, c=4), 30.0)
        self.assertAlmostEqual(evaluate('-A^2', A=3), -9.0)
        self.assertAlmostEqual(evaluate('2^3^2'), 512.0)
        self.assertAlmostEqual(evaluate('[A+B]/{C}', A=1, B=2, C=3), 1.0)

    def test_functions_and_conditions(self):
        self.assertAlmostEqual(evaluate('LOG(A)', A=1000), 3.0)
        self.assertAlmostEqual(evaluate('Log(A/B)', A=10, B=1), 1.0)
        self.assertEqual(evaluate('IF(A>B,1,0)', A=2, B=1), 1.0)
        self.assertEqual(evaluate('IF(A=1,B,C)', A=0, B=5, C=7), 7.0)
        # IF is lazy: the unused branch's division by zero doesn't matter.
        self.assertEqual(evaluate('IF(A>0,1/A,0)', A=0), 0.0)

    def test_invalid_operations_give_nan(self):
        self.assertTrue(math.isnan(evaluate('A/B', A=1, B=0)))
        self.assertTrue(math.isnan(evaluate('LOG(A)', A=-1)))

    def test_variable_names(self):
        self.assertEqual(dl.compile_expression('Nb/ti + AB')[1], frozenset({'NB', 'TI', 'AB'}))

    def test_syntax_errors(self):
        for text in ('A+', '(A', 'FOO(A)', 'A $ B', 'IF(A,B)'):
            with self.assertRaises(dl.ExpressionError, msg=text):
                dl.compile_expression(text)

    def test_oxides(self):
        self.assertEqual(dl.parse_oxide('Al2O3'), ('Al', 2, 3))
        self.assertEqual(dl.parse_oxide('CO2'), ('C', 1, 2))
        self.assertIsNone(dl.parse_oxide('LOI'))
        self.assertAlmostEqual(dl.oxide_element_fraction('TiO2'), 0.5993, places=3)


class LibraryTests(unittest.TestCase):

    def test_every_diagram_compiles(self):
        diagrams = dl.load_diagram_library()
        self.assertGreater(len(diagrams), 200)
        field_names = set()
        for record in diagrams:
            known = set(record['variables'])
            for letter, text in record['expressions']:
                known |= {letter}
                self.assertLessEqual(dl.compile_expression(text)[1], known, record['id'])
            for axis in record['axes']:
                self.assertLessEqual(dl.compile_expression(axis['expr'])[1], known, record['id'])
            self.assertEqual(len(record['axes']), 3 if record['kind'] == 'ternary' else 2)
            self.assertLessEqual(len(record['field_name']), 10)
            field_names.add(record['field_name'])
            self.assertTrue(record['reference'], record['id'])
        self.assertEqual(len(field_names), len(diagrams))

    def test_spider_normalisations(self):
        spiders = dl.load_spider_library()
        self.assertGreater(len(spiders), 100)
        for record in spiders:
            self.assertEqual(record['order'], list(record['values']), record['id'])
            self.assertTrue(all(v > 0 for v in record['values'].values()), record['id'])
            self.assertTrue(record['reference'], record['id'])
        thompson = next(r for r in spiders if r['name'] == 'Chondrite (Thompson, 1982)')
        self.assertTrue(thompson['reference'].startswith('Thompson, 1982'))

    def test_no_branding(self):
        for path in (dl.DIAGRAM_LIBRARY_FILE, dl.SPIDER_LIBRARY_FILE):
            with open(path, encoding='utf-8') as f:
                text = f.read().lower()
            for word in ('iogas', 'imdex', 'reflex'):
                self.assertNotIn(word, text)


class BarcodeTests(unittest.TestCase):

    @unittest.skipUnless(QGIS_AVAILABLE, 'needs qgis.PyQt')
    def test_rules(self):
        _load_package()
        from GeochemistryPlottingTools_test_pkg import workflows
        base = {'SiO2': 50, 'MgO': 7, 'Al2O3': 14, 'TiO2': 1.0}
        self.assertEqual(workflows.barcode_class({'SiO2': 65}), 'Dacitic')
        self.assertEqual(workflows.barcode_class({'SiO2': 80}), 'Felsic (SiO2 > 77)')
        self.assertEqual(workflows.barcode_class({**base, 'MgO': 25, 'Al2O3': 0.65 * 22.14, 'TiO2': 1.0}),
                         'Low Al Komatiite')
        self.assertEqual(workflows.barcode_class({**base, 'Th': 0.5, 'Nb': 2, 'Zr': 50, 'La': 3}), 'LTB')
        self.assertEqual(workflows.barcode_class({**base, 'Th': 10, 'Nb': 10, 'Zr': 200, 'La': 40}), 'EMI')
        self.assertEqual(workflows.barcode_class({**base, 'Th': 0.5, 'Nb': 10, 'Zr': 50, 'La': 3}),
                         'Mafic (unassigned)')
        self.assertIsNone(workflows.barcode_class({'MgO': 10}))


def _load_package():
    """Import the plugin as a package (its modules use relative imports)."""
    import importlib.util
    name = 'GeochemistryPlottingTools_test_pkg'
    if name in sys.modules:
        return sys.modules[name]
    spec = importlib.util.spec_from_file_location(name, os.path.join(PLUGIN_DIR, '__init__.py'),
                                                  submodule_search_locations=[PLUGIN_DIR])
    package = importlib.util.module_from_spec(spec)
    sys.modules[name] = package
    spec.loader.exec_module(package)
    return package


@unittest.skipUnless(QGIS_AVAILABLE, 'needs QGIS')
class LayerTests(unittest.TestCase):

    @classmethod
    def setUpClass(cls):
        cls.app = QgsApplication.instance() or QgsApplication([], False)
        _load_package()
        from GeochemistryPlottingTools_test_pkg import geochem_dock
        cls.gd = geochem_dock

    def _layer(self, rows):
        names = sorted({k for row in rows for k in row})
        layer = QgsVectorLayer('Point?crs=EPSG:4326', 'test', 'memory')
        layer.dataProvider().addAttributes([QgsField(n, QVariant.Double) for n in names])
        layer.updateFields()
        features = []
        for i, row in enumerate(rows):
            feature = QgsFeature(layer.fields())
            feature.setGeometry(QgsGeometry.fromPointXY(QgsPointXY(i, i)))
            for n in names:
                feature[n] = row.get(n)
            features.append(feature)
        layer.dataProvider().addFeatures(features)
        return layer

    def test_iron_and_units(self):
        gd = self.gd
        layer = self._layer([{'FeOT': 9.0, 'Fe2O3': 2.0, 'FeO': 7.0, 'Ba': 500.0, 'CO2': 4.4}])
        feature = next(layer.getFeatures())
        self.assertAlmostEqual(gd.total_iron_pct(feature, layer, 'FeO'), 9.0)
        self.assertAlmostEqual(gd.total_iron_pct(feature, layer, 'Fe2O3'), 9.0 / gd.FEO_PER_FE2O3)
        self.assertAlmostEqual(gd.explicit_iron_pct(feature, layer, 'FeO'), 7.0)
        value = gd.library_variable_value
        self.assertAlmostEqual(value(feature, layer, {'element': 'FeO*', 'unit': 'pct'}), 7.0)
        self.assertAlmostEqual(value(feature, layer, {'element': 'Ba', 'unit': 'pct'}), 0.05)
        self.assertAlmostEqual(value(feature, layer, {'element': 'BaO', 'unit': 'pct'}), 0.05584, places=4)
        # C from CO2 (mol/kg): 4.4 wt% CO2 = 1 mol/kg of C
        self.assertAlmostEqual(value(feature, layer, {'element': 'C-mol', 'unit': 'mol/kg'}), 1.0, places=2)
        # separate FeO + Fe2O3 only: added up as total iron
        layer2 = self._layer([{'Fe2O3': 2.0, 'FeO': 7.0}])
        f2 = next(layer2.getFeatures())
        self.assertAlmostEqual(gd.total_iron_pct(f2, layer2, 'FeO'), 7.0 + 2.0 * gd.FEO_PER_FE2O3)

    def test_hallberg_and_box_plot(self):
        gd = self.gd
        hallberg = gd.ALL_DIAGRAMS['Rock Classification/Regolith/Classification/Ti vs Zr (Hallberg, 1984)']
        layer = self._layer([{'TiO2': 1.2, 'Zr': 60.0}, {'TiO2': 0.1, 'Zr': 300.0}])  # Ti/Zr 120, 2
        labels = [hallberg.classify_point(*hallberg.calculate_coordinates(f, layer)) for f in layer.getFeatures()]
        self.assertEqual(labels[0], 'Basalt')
        self.assertEqual(labels[1], 'Rhyolite')
        box_plot = gd.ALL_DIAGRAMS['Exploration/Alteration Vectoring/Alteration Box Plot (Total Fe)']
        layer = self._layer([{'MgO': 2.0, 'K2O': 2.0, 'Na2O': 4.0, 'CaO': 2.0, 'FeOT': 3.0}])
        ai, ccpi = box_plot.calculate_coordinates(next(layer.getFeatures()), layer)
        self.assertAlmostEqual(ai, 40.0)
        self.assertAlmostEqual(ccpi, 500 / 11)
        self.assertEqual(box_plot.classify_point(ai, ccpi), 'Least altered Dacite')

    def test_harker_values(self):
        gd = self.gd
        layer = self._layer([{'SiO2': 50.0, 'FeOT': 9.0, 'MgO': 6.0, 'Ti': 6000.0, 'Zr': 120.0}])
        feature = next(layer.getFeatures())
        value = gd.harker_value
        self.assertAlmostEqual(value(feature, layer, 'FeOT'), 9.0)
        self.assertAlmostEqual(value(feature, layer, 'Fe2O3T'), 9.0 / gd.FEO_PER_FE2O3)
        self.assertAlmostEqual(value(feature, layer, 'TiO2'), 1.0, places=2)  # from Ti ppm
        self.assertAlmostEqual(value(feature, layer, 'Zr'), 120.0)
        mg, fe = 6.0 / gd.MW_MGO, 9.0 / gd.MW_FEO
        self.assertAlmostEqual(value(feature, layer, 'Mg#'), 100 * mg / (mg + fe))
        self.assertTrue(gd.harker_available(layer, 'Mg#'))
        self.assertTrue(gd.harker_available(layer, 'TiO2'))
        self.assertFalse(gd.harker_available(layer, 'Cs'))
        self.assertFalse(gd.harker_available(layer, 'K2O'))
        self.assertIn('SiO2', gd.HARKER_VARIABLES)
        self.assertTrue(set(gd.HARKER_DEFAULT_Y) <= set(gd.HARKER_VARIABLES))
        self.assertNotIn('Si', gd.HARKER_VARIABLES)
        self.assertEqual(gd.harker_label('Zr'), 'Zr (ppm)')
        self.assertEqual(gd.harker_label('K2O', anhydrous=True), 'K$_{2}$O (wt%, anhydrous)')

    def test_censored_value_falls_back_to_other_form(self):
        gd = self.gd
        layer = self._layer([{'Ti_ppm': -9999.0, 'TiO2_pct': 0.5, 'Al_ppm': -9999.0, 'Al2O3_pct': 15.0,
                              'Zr_ppm': -5.0, 'Nb_ppm': -9999.0, 'Nb2O5_pct': -0.01}])
        feature = next(layer.getFeatures())
        self.assertAlmostEqual(gd.get_element_ppm(feature, layer, 'Ti'), 0.5 * 5995.0, delta=5)
        self.assertAlmostEqual(gd.get_element_ppm(feature, layer, 'Al'), 15.0 * 5293.0, delta=20)
        self.assertEqual(gd.get_element_ppm(feature, layer, 'Zr'), -5.0)  # censored, nothing else
        self.assertAlmostEqual(gd.get_oxide_pct(feature, layer, 'TiO2'), 0.5)
        self.assertGreater(gd.library_variable_value(feature, layer, {'element': 'Al', 'unit': 'pct'}), 7.9)

    def test_diagram_groups(self):
        gd = self.gd
        groups = [group for group, _ in gd.DIAGRAM_GROUPS]
        self.assertEqual(groups, sorted(groups, key=str.lower))
        keys = [key for _, items in gd.DIAGRAM_GROUPS for _, key in items]
        self.assertEqual(sorted(keys), sorted(gd.ALL_DIAGRAMS))
        for group, items in gd.DIAGRAM_GROUPS:
            titles = [title for title, _ in items]
            self.assertEqual(titles, sorted(titles, key=str.lower), group)
        major = dict(gd.DIAGRAM_GROUPS)['Rock Classification / Major Elements']
        self.assertIn(gd.DEFAULT_DIAGRAM, [key for _, key in major])
        field_names = [cls.field_name for cls in gd.ALL_DIAGRAMS.values()]
        self.assertEqual(len(field_names), len(set(field_names)))
        from GeochemistryPlottingTools_test_pkg import workflows
        for key in (workflows.HALLBERG_1984, workflows.PEARCE_1996, workflows.BOX_PLOT_TOTAL_FE,
                    workflows.V_SC_VS_SC):
            self.assertIn(key, gd.ALL_DIAGRAMS)

    def test_every_diagram_runs(self):
        gd = self.gd
        row = {ox: 5.0 for ox in ('SiO2', 'TiO2', 'Al2O3', 'FeOT', 'FeO', 'Fe2O3', 'MnO', 'MgO', 'CaO',
                                   'Na2O', 'K2O', 'P2O5', 'Cr2O3', 'LOI', 'CO2')}
        row.update({el: 20.0 for el in ('Sc', 'V', 'Cr', 'Co', 'Ni', 'Cu', 'Zn', 'Ga', 'Rb', 'Sr', 'Y', 'Zr',
                                         'Nb', 'Ba', 'La', 'Ce', 'Sm', 'Eu', 'Gd', 'Dy', 'Yb', 'Hf', 'Ta',
                                         'Th', 'Pb', 'S', 'As', 'Au', 'Pd', 'Pt', 'Ir', 'Rh', 'Li', 'W')})
        row['SiO2'] = 55.0
        layer = self._layer([row])
        feature = next(layer.getFeatures())
        n_points = 0
        for key, cls in gd.LIBRARY_DIAGRAMS.items():
            coords = cls.calculate_coordinates(feature, layer)
            self.assertIn(len(coords), (2, 3), key)
            cls.classify_point(*coords)
            n_points += coords[0] is not None
            self.assertIsInstance(cls.check_data_availability(layer), list)
        self.assertGreater(n_points, 150)


if __name__ == '__main__':
    unittest.main()
