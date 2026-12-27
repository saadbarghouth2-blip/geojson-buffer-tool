# SPDX-License-Identifier: MIT
# Copyright (c) 2026 Open Tool contributors
import json,shutil,subprocess,sys,tempfile,unittest
from pathlib import Path
from geojson_buffer_tool import core
ROOT=Path(__file__).resolve().parents[1]

class CoreTests(unittest.TestCase):
    def test_metric_buffer_creates_polygon(self):
        result=core.buffer_features({'type':'Point','coordinates':[0,0]},100,'EPSG:3857')['features'][0]['geometry'];self.assertEqual(result['type'],'Polygon')
        self.assertAlmostEqual(max(p[0] for p in result['coordinates'][0]),0.000898315,places=7)
    def test_geographic_working_crs_is_rejected(self):
        with self.assertRaises(ValueError):core.buffer_features({'type':'Point','coordinates':[0,0]},100,'EPSG:4326')

class CLITests(unittest.TestCase):
    def test_help(self):
        result=subprocess.run([sys.executable,"-m",'geojson_buffer_tool',"--help"],capture_output=True,text=True)
        self.assertEqual(result.returncode,0,result.stderr)
        self.assertIn("--output",result.stdout)

    def test_documented_example(self):
        with tempfile.TemporaryDirectory() as temporary:
            directory=Path(temporary)
            for item in (ROOT/"examples").iterdir():
                if item.is_file():shutil.copy2(item,directory/item.name)
                else:shutil.copytree(item,directory/item.name)
            arguments=['points.geojson', '--distance', '100', '--working-crs', 'EPSG:3857', '--output', 'buffers.geojson']
            result=subprocess.run([sys.executable,"-m",'geojson_buffer_tool',*arguments],cwd=directory,capture_output=True,text=True,env={**__import__("os").environ,"PYTHONPATH":str(ROOT)})
            self.assertEqual(result.returncode,0,result.stderr)
            output=directory/arguments[arguments.index("--output")+1]
            self.assertTrue(output.exists())
