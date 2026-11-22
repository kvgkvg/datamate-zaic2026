import unittest
from datetime import date as D
from pathlib import Path
from pydantic import ValidationError
from engine.period import PeriodSpec, Period, resolve, previous, Comparator, tet_window
from engine.errors import Unanswerable


class PeriodTests(unittest.TestCase):
    def period(self,kind,**kw): return resolve(PeriodSpec(kind=kind,**kw),D(2024,3,31),D(2023,1,1),D(2025,12,31))
    def bounds(self,kind,a,b,**kw):
        p=self.period(kind,**kw); self.assertEqual((p.start,p.end),(D.fromisoformat(a),D.fromisoformat(b))); return p

    def test_days_and_ranges(self):
        self.bounds('day','2024-03-31','2024-03-31')
        self.bounds('day','2024-02-29','2024-02-29',date=D(2024,2,29))
        p=self.bounds('date_range','2024-02-28','2024-03-01',start=D(2024,2,28),end=D(2024,3,1))
        self.assertEqual(p.days,3); self.assertTrue(p.contains(D(2024,3,1)))
        self.bounds('last_n_days','2024-03-29','2024-03-31',n=3)

    def test_weeks(self):
        self.bounds('week','2024-03-25','2024-03-31')
        self.bounds('this_week','2024-03-25','2024-03-31')
        self.bounds('last_week','2024-03-18','2024-03-24')
        p=resolve({'kind':'this_week'},D(2024,4,3))
        self.assertEqual((p.start,p.end),(D(2024,4,1),D(2024,4,3)))
        self.assertEqual((previous(p).start,previous(p).end),(D(2024,3,25),D(2024,3,27)))

    def test_months_quarters(self):
        self.bounds('month','2024-02-01','2024-02-29',month=2)
        self.bounds('month','2023-04-01','2023-04-30',month=4)
        self.bounds('month','2025-04-01','2025-04-30',month=4,year=2025)
        self.bounds('last_month','2024-02-01','2024-02-29')
        p=self.bounds('this_month','2024-03-01','2024-03-31')
        self.assertEqual(previous(p).end,D(2024,2,29))
        p=resolve({'kind':'this_month'},D(2023,3,31)); self.assertEqual(previous(p).end,D(2023,2,28))
        p=resolve({'kind':'this_month'},D(2024,3,12)); self.assertEqual(previous(p).end,D(2024,2,12))
        self.bounds('quarter','2024-01-01','2024-03-31',quarter=1)
        self.bounds('quarter','2023-10-01','2023-12-31',quarter=4)
        p=self.period('quarter',quarter=1); self.assertEqual(previous(p).start,D(2023,10,1))
        p=self.period('month',month=2); self.assertEqual(previous(p).end,D(2024,1,31))

    def test_year_state_all(self):
        self.bounds('year','2024-01-01','2024-12-31')
        p=self.bounds('ytd','2024-01-01','2024-03-31'); self.assertEqual(previous(p).end,D(2023,3,31))
        self.bounds('all_data','2023-01-01','2025-12-31')
        self.bounds('until_end_of_day','2023-01-01','2024-02-03',date=D(2024,2,3))
        with self.assertRaises(Unanswerable): resolve({'kind':'all_data'},D(2024,1,1))

    def test_shift_weekday_hour(self):
        p=self.period('shift',shift='morning'); self.assertTrue(p.contains(D(2024,3,31),6)); self.assertTrue(p.contains(D(2024,3,31),13))
        self.assertFalse(p.contains(D(2024,3,31),14)); self.assertFalse(p.contains(D(2024,3,31),5))
        p=self.period('shift',shift='afternoon'); self.assertEqual(previous(p).hours,(6,13))
        p=self.period('hour',hour=23); self.assertTrue(p.contains(D(2024,3,31),23)); self.assertFalse(p.contains(D(2024,3,31),22))
        p=self.period('weekday',weekday=0,within=PeriodSpec(kind='month',month=3,year=2024))
        self.assertEqual(p.days,4); self.assertTrue(p.contains(D(2024,3,4))); self.assertFalse(p.contains(D(2024,3,5)))

    def test_tet_real_calendar(self):
        path=Path(__file__).resolve().parents[2]/'train/calendar.csv'
        self.assertEqual(tet_window(2024,path),(D(2024,2,2),D(2024,2,19)))
        for year in (2024,2025,2026):
            a,b=tet_window(year,path)
            p=resolve({'kind':'tet','lunar_year':year},D(year,12,1),calendar_path=path)
            before=resolve({'kind':'before_tet','lunar_year':year},D(year,12,1),calendar_path=path)
            self.assertEqual(p.days,before.days); self.assertEqual(before.end,a-__import__('datetime').timedelta(days=1))
            self.assertEqual(previous(p).start,before.start)
        with self.assertRaises(Unanswerable): tet_window(1900,path)

    def test_coverage_validation_comparators(self):
        with self.assertRaises(Unanswerable): self.period('day',date=D(2020,1,1))
        self.bounds('date_range','2022-12-01','2023-01-02',start=D(2022,12,1),end=D(2023,1,2))
        for spec in ({'kind':'month'},{'kind':'last_n_days','n':0},{'kind':'weekday','weekday':7},{'kind':'hour','hour':24},{'kind':'date_range','start':'2024-03-02','end':'2024-03-01'}):
            with self.assertRaises(ValidationError): PeriodSpec.model_validate(spec)
        for op,expected in [('gt',False),('ge',True),('lt',False),('le',True),('eq',True),('ne',False)]: self.assertEqual(Comparator(op).test(3,3),expected)

if __name__=='__main__': unittest.main()
