import unittest
import pymupdf
from PIL import Image, ImageDraw
from pfizer_di.contracts import Evidence, document_id
from pfizer_di.layout import extract_layout
from pfizer_di.scanned_table import reconstruct_grid


class ExtendedLayoutTests(unittest.TestCase):
    def test_borderless(self):
        with pymupdf.open() as doc:
            p = doc.new_page(width=300,height=400)
            for y,row in [(70,('Group','Count')),(100,('Alpha','42')),(130,('Beta','17')),(160,('Gamma','10'))]:
                for x,t in zip((30,150),row):
                    p.insert_text((x,y),t)
            items = extract_layout(doc.tobytes(),borderless=True)
        self.assertEqual({i.evidence.text for i in items if i.kind=='cell'},
                         {'Group','Count','Alpha','42','Beta','17','Gamma','10'})

    def test_ruled_scan_grid(self):
        image = Image.new('L',(300,300),255)
        draw = ImageDraw.Draw(image)
        for x in (30,150,270):
            draw.line((x,30,x,270),fill=0,width=3)
        for y in (30,150,270):
            draw.line((30,y,270,y),fill=0,width=3)
        digest = document_id(b'synthetic grid')
        words = (Evidence(digest,1,'Group',(.15,.15,.3,.2)),Evidence(digest,1,'42',(.6,.6,.7,.7)))
        cells = reconstruct_grid(image,words)
        self.assertEqual({(c.row,c.column):c.evidence.text for c in cells},{(0,0):'Group',(1,1):'42'})
        self.assertEqual(reconstruct_grid(Image.new('L',(300,300),255),words),())
