from decimal import Decimal
import unittest
from exposure import compare, example, Segment


class ExposureTests(unittest.TestCase):
    def test_volume_changes_priority(self):
        rows=compare(example())
        self.assertEqual(max(rows,key=lambda r:r[1])[0],'G')
        self.assertEqual(max(rows,key=lambda r:r[3])[0],'D')
        self.assertLess(abs(sum(r[3] for r in rows)),Decimal('0.01'))

    def test_sensitivity(self):
        self.assertTrue(all(r[2]==r[3]==0 for r in compare(example(),0)))
        self.assertEqual(compare([Segment("A",10,2,10000)],0.5)[0][2],1000)

    def test_invalid_totals(self):
        for inputs in [[],[Segment('A',1,2,100)],example()*2]:
            with self.assertRaises(ValueError):
                compare(inputs)
