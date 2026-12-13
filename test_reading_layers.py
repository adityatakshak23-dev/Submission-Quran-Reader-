import ast
import json
from pathlib import Path
import re
import unittest
from unittest.mock import patch
from reading_layers import load_layer, reading_layers

ROOT = Path(__file__).resolve().parent

class ReadingTests(unittest.TestCase):
    def setUp(self):
        # Docker copies the source files into reading_sources during build.
        if (ROOT / 'arabic.txt').exists():
            self.enterContext(patch('reading_layers.DATA', ROOT))

    def test_complete_sources(self):
        arabic, latin=load_layer('arabic'),load_layer('translit')
        self.assertEqual(len(arabic),6236)
        self.assertEqual(arabic.keys(),latin.keys())
        self.assertTrue(all(arabic.values()))
        self.assertTrue(all(latin.values()))
        self.assertTrue(all('<' not in text for text in latin.values()))
        self.assertEqual(reading_layers('1:1',False,False),[])
        self.assertEqual(reading_layers('1:1',True,False)[0][0],'Arabic')

    def test_pages_without_connecting_to_discord(self):
        root=ROOT
        corpus=json.loads((root/'quran_text.json').read_text())
        refs=sorted(corpus,key=lambda r:tuple(map(int,r.split(':'))))
        tree=ast.parse((root/'bot.py').read_text())
        function=next(n for n in tree.body if isinstance(n,ast.FunctionDef) and n.name=='passage_text_pages')
        ns={'re':re,'refs':refs,'indices':{r:i for i,r in enumerate(refs)},'text_corpus':lambda:corpus,'reading_layers':reading_layers}
        exec(compile(ast.Module(body=[function],type_ignores=[]),'bot.py','exec'),ns)
        render=ns['passage_text_pages']
        for first,last in [('1:1','1:7'),('2:1','2:286'),('9:125','9:127'),('114:1','114:6')]:
            for ar,latin in [(True,True),(True,False),(False,True),(False,False)]:
                rendered=render(first,last,ar,latin)
                pages=[text for text, _ in rendered]
                stops=[stop for _, stop in rendered]
                self.assertEqual(stops[-1],last)
                self.assertEqual(stops,sorted(stops,key=ns['indices'].get))
                self.assertTrue(pages)
                self.assertTrue(all(len(p)<=3800 for p in pages))
                joined='\n'.join(pages)
                self.assertEqual('**Arabic [' in joined,ar)
                self.assertEqual('**Transliteration [' in joined,latin)
                self.assertIn('**['+first+']**',joined)
                self.assertIn('**['+last+']**',joined)

if __name__=='__main__':unittest.main()
