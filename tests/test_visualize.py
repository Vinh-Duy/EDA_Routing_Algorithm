import importlib.util
import tempfile
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
try:
    import matplotlib  # noqa: F401
    HAS_MATPLOTLIB = True
except ImportError:
    HAS_MATPLOTLIB = False


@unittest.skipUnless(HAS_MATPLOTLIB, 'Matplotlib optional')
class VisualizationTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        (ROOT/'build').mkdir(exist_ok=True)
        spec = importlib.util.spec_from_file_location('eda_visualize', ROOT/'visualization/visualize.py')
        cls.module = importlib.util.module_from_spec(spec)
        spec.loader.exec_module(cls.module)

    def test_static_visualization_maps_multiple_nets_vias_and_obstacles(self):
        with tempfile.TemporaryDirectory(dir=str(ROOT/'build')) as td:
            d = Path(td)
            layout = d/'layout.txt'
            layout.write_text('2 3 4\nS1 . # T1\nP2 . . T2\n. S2 . .\n. . . .\n. . . .\n. . . .\n')
            data = {
                'success': True,
                'dimensions': [2, 3, 4],
                'algorithm': 'dijkstra',
                'metrics': {'wirelength': 4, 'via_count': 1, 'objective': 10, 'total_overflow': 0, 'unrouted_nets': 0},
                'nets': [
                    {'name': 'Net1', 'routed': True, 'edges': [[{'z': 0, 'x': 0, 'y': 0}, {'z': 1, 'x': 0, 'y': 0}]]},
                    {'name': 'Net2', 'routed': True, 'edges': [[{'z': 0, 'x': 1, 'y': 0}, {'z': 0, 'x': 1, 'y': 1}]]},
                ],
            }
            png = d/'route.png'
            fig = self.module.build_static_figure(data, layout, None, None, png)
            self.assertTrue(png.is_file())
            self.assertGreater(png.stat().st_size, 1000)
            self.assertEqual(len(fig.axes), 2)

    def test_layout_parser_rejects_malformed_shape(self):
        with tempfile.TemporaryDirectory(dir=str(ROOT/'build')) as td:
            layout = Path(td)/'bad.txt'
            layout.write_text('2 3 4\n. .\n')
            with self.assertRaises(ValueError):
                self.module.read_layout(layout)


if __name__ == '__main__':
    unittest.main()
