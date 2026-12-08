import importlib.util
import io
from pathlib import Path
import tempfile
import unittest
import zipfile

spec=importlib.util.spec_from_file_location('clocklineage',Path(__file__).parents[1]/'scripts/research/ncaafb_week13_clock_lineage.py')
m=importlib.util.module_from_spec(spec);spec.loader.exec_module(m)
NS=m.S['s']


def book(clock_type='n',value='46353.041666666664',formula=False,count=10,date1904=False,relative=False):
    prefix='http://schemas.openxmlformats.org/officeDocument/2006/relationships'
    pr='<workbookPr date1904="true"/>' if date1904 else ''
    wb=f'<workbook xmlns="{NS}" xmlns:r="{prefix}">{pr}<sheets><sheet name="All Model Sides" sheetId="1" r:id="one"/></sheets></workbook>'
    target='worksheets/sheet1.xml' if relative else '/xl/worksheets/sheet1.xml'
    rel=f'<Relationships xmlns="http://schemas.openxmlformats.org/package/2006/relationships"><Relationship Id="one" Target="{target}"/></Relationships>'
    rows=['<row r="1"><c r="A1" t="str"><v>Kickoff CT / ISO</v></c></row>']
    for i in range(2,count+2):
        f='<f>NOW()</f>' if formula and i==2 else ''
        rows.append(f'<row r="{i}"><c r="A{i}" t="{clock_type}">{f}<v>{value}</v></c><c r="B{i}" t="str"><v>A @ B</v></c><c r="C{i}" t="str"><v>1</v></c></row>')
    buf=io.BytesIO()
    with zipfile.ZipFile(buf,'w') as z:
        z.writestr('xl/workbook.xml',wb);z.writestr('xl/_rels/workbook.xml.rels',rel)
        z.writestr('xl/styles.xml',f'<styleSheet xmlns="{NS}"><cellXfs count="1"><xf numFmtId="0"/></cellXfs></styleSheet>')
        z.writestr('xl/worksheets/sheet1.xml',f'<worksheet xmlns="{NS}"><sheetData>'+''.join(rows)+'</sheetData></worksheet>')
    return buf.getvalue()


class ClockLineageTests(unittest.TestCase):
    def test_raw_numeric_cell_has_no_timezone_or_date_style(self):
        groups,meta=m.raw_book(book())
        c=groups['A @ B'][0]['clock']
        self.assertEqual(c['raw_value'],'46353.041666666664');self.assertEqual(c['number_format_id'],0)
        self.assertEqual(meta['clock_cell_types'],{'n':10});self.assertFalse(meta['workbookPr_present'])

    def test_text_clock_is_not_coerced_to_numeric(self):
        groups,meta=m.raw_book(book('str','2026-11-28 05:00 PM'))
        self.assertEqual(groups['A @ B'][0]['clock']['type'],'str')
        self.assertEqual(meta['clock_cell_types'],{'str':10})

    def test_relationship_target_can_be_relative(self):
        self.assertEqual(m.raw_book(book(relative=True))[1]['worksheet_part'],'xl/worksheets/sheet1.xml')

    def test_formula_or_incomplete_game_clock_rows_rejected(self):
        with self.assertRaisesRegex(ValueError,'FORMULA'):m.raw_book(book(formula=True))
        with self.assertRaisesRegex(ValueError,'ROSTER_CLOCK'):m.raw_book(book(count=9))

    def test_nondefault_date_epoch_requires_review(self):
        with self.assertRaisesRegex(ValueError,'1904'):m.raw_book(book(date1904=True))

    def test_known_excel_serial_matches_utc_only(self):
        n=m.serial_naive('46353.041666666664')
        self.assertEqual(n.isoformat(),'2026-11-27T01:00:00')
        board=m.utc('2026-11-26T19:00:00-06:00')
        self.assertEqual(n.replace(tzinfo=m.timezone.utc),board)
        self.assertEqual((n.replace(tzinfo=m.ZoneInfo('America/Chicago')).astimezone(m.timezone.utc)-board).total_seconds(),21600)

    def test_tbd_and_non_tbd_conflicts_remain_distinct(self):
        f='2026-11-28T05:00:00.000Z';s=dict(start_date=f,start_time_tbd='True');q='2026-11-28T17:45:00+00:00'
        self.assertEqual(m.classify_feature_clock(f,s,q),'TBD_SCHEDULE_VALUE_DIFFERS')
        s['start_time_tbd']='False'
        self.assertEqual(m.classify_feature_clock(f,s,q),'NON_TBD_SCHEDULE_CONFLICT_UNRESOLVED')

    def test_agreement_and_absent_quote_do_not_manufacture_capture_time(self):
        f='2026-11-28T17:00:00.000Z';s=dict(start_date=f,start_time_tbd='False')
        self.assertEqual(m.classify_feature_clock(f,s,'2026-11-28T11:00:00-06:00'),'AGREES_WITH_QUOTE')
        self.assertEqual(m.classify_feature_clock(f,s,None),'NO_QUOTE_COMPARISON')

    def test_lineage_conflict_or_naive_timestamp_rejected(self):
        s=dict(start_date='different',start_time_tbd='True')
        with self.assertRaisesRegex(ValueError,'LINEAGE'):m.classify_feature_clock('2026-11-28T05:00:00Z',s,None)
        with self.assertRaisesRegex(ValueError,'NAIVE'):m.utc('2026-11-28T05:00:00')

    def test_checksum_before_xml_parse(self):
        with tempfile.TemporaryDirectory() as d:
            (Path(d)/m.BOOK).write_text('not a zip')
            with self.assertRaisesRegex(ValueError,'SOURCE_HASH_MISMATCH'):m.audit(d)


if __name__=='__main__':unittest.main()
