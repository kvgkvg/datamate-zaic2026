"""Conservative, compositional Vietnamese temporal rules over normalized text."""
from dataclasses import dataclass
from datetime import date, timedelta
import re
from engine.period import PeriodSpec, resolve, previous, shift_month
from .normalize import normalize, fold


@dataclass(frozen=True)
class Match:
    span: tuple[int, int]
    period: PeriodSpec
    confidence: float = .99
    role: str = 'main'

    def to_dict(self, as_of=None, calendar_path=None, data_start=None, data_end=None):
        row = dict(span=list(self.span), period=self.period.model_dump(mode='json', exclude_none=True),
                   confidence=self.confidence, role=self.role)
        if as_of:
            try:
                p = resolve(self.period, as_of, data_start, data_end, calendar_path)
                row['resolved'] = dict(start=str(p.start), end=str(p.end), hours=p.hours, weekday=p.weekday)
            except Exception:
                row['resolved'] = None  # Missing lunar calendar is never guessed.
        return row


def tag(text, as_of):
    """Return non-overlapping matches; offsets refer to normalized NFC text.

    Modifiers wrap their base period, yielding one main for 'last week afternoon'.
    Multiple independent main periods remain multiple: the caller must abstain
    from automatic replacement in that case.
    """
    text = fold(normalize(text))
    today = date.fromisoformat(as_of) if isinstance(as_of, str) else as_of
    candidates = []
    def add(pattern, make):
        for m in re.finditer(r'(?<!\w)(?:'+pattern+r')(?!\w)', text):
            try:
                p = make(m)
                if p is not None: candidates.append(Match(m.span(), p))
            except (ValueError, OverflowError):
                continue  # Invalid dates/units are not high-confidence matches.
    def ps(kind, **kw): return PeriodSpec(kind=kind, **kw)
    def day_value(d, month, year=None):
        return date(int(year or today.year), int(month), int(d))
    def explicit(m):
        return ps('day', date=day_value(m['d'], m['m'], m['y']))

    # Long expressions take precedence over contained words or component dates.
    endpoint = r'(?:ngay\s+)?(?P<{p}d>\d{{1,2}})(?:/|\s+thang\s+)(?P<{p}m>\d{{1,2}})(?:(?:/|\s+nam\s+)(?P<{p}y>\d{{4}}))?'
    def interval(m):
        end = today if m['now'] else day_value(m['bd'], m['bm'], m['by'] or m['ay'])
        start = day_value(m['ad'], m['am'], m['ay'] or (m['by'] if not m['now'] else None))
        return ps('date_range', start=start, end=end)
    add(r'(?:tinh\s+)?tu\s+'+endpoint.format(p='a')+r'\s+(?:den|toi)(?:\s+het)?\s+(?:(?P<now>hom nay)|'+endpoint.format(p='b')+')', interval)
    relative_endpoint = (r'(?:hom (?:nay|qua|kia)|(?:thang|quy)\s+(?:nay|truoc|roi|\d{1,2})'
                         r'(?:(?:/|\s+nam\s+)\d{4})?|nam\s+(?:nay|ngoai|\d{4}))')
    def relative_interval(m):
        left = tag(m['left'], today)
        right = tag(m['right'], today)
        if len(left)!=1 or len(right)!=1: return None
        a, b = left[0].period, right[0].period
        if a.year is None and b.year is not None and a.kind in ('month','quarter'):
            a = a.model_copy(update={'year':b.year})
        return ps('date_range', start=resolve(a,today).start, end=resolve(b,today).end)
    add(r'tu\s+(?P<left>'+relative_endpoint+r')\s+(?:den|toi)(?:\s+het)?\s+(?P<right>'+relative_endpoint+r')', relative_interval)
    add(r'(?:tinh\s+)?(?:den|toi)\s+het\s+ngay\s+'+endpoint.format(p='a'),
        lambda m: ps('until_end_of_day', date=day_value(m['ad'], m['am'], m['ay'])))
    add(r'tinh\s+den\s+hom nay', lambda m: ps('until_end_of_day', date=today))
    add(r'tu dau nam(?:\s+(?:den|toi)\s+(?:hom\s+)?nay)?', lambda m: ps('ytd'))
    add(r'tu dau thang(?:\s+(?:den|toi)\s+(?:hom\s+)?nay)?', lambda m: ps('this_month'))
    add(r'(?P<n>\d+)\s+(?P<u>ngay|tuan|thang)\s+(?:gan nhat|vua qua|qua)',
        lambda m: ps('last_n_days', n=int(m['n'])*(7 if m['u']=='tuan' else 1)) if m['u']!='thang'
        else ps('date_range', start=shift_month(today, -int(m['n']))+timedelta(days=1), end=today))
    add(r'(?:ngay\s+)?(?P<d>\d{1,2})(?:/|\s+thang\s+)(?P<m>\d{1,2})(?:(?:/|\s+nam\s+)(?P<y>\d{4}))?', explicit)
    for expression, offset in [('hom nay',0), ('hom qua',1), ('hom kia',2)]:
        add(expression, lambda m, n=offset: ps('day', date=today-timedelta(days=n)))
    for expression, kind in [('tuan nay','this_week'), ('tuan truoc|tuan roi','last_week'),
                             ('thang nay','this_month'), ('thang truoc|thang roi','last_month')]:
        add(expression, lambda m, k=kind: ps(k))
    add(r'thang\s+(?P<m>\d{1,2})(?:(?:/|\s+(?:nam\s+)?)(?P<y>\d{4}))?',
        lambda m: ps('month', month=int(m['m']), year=int(m['y']) if m['y'] else None))
    add(r'quy\s+(?P<q>[1-4]|iv|iii|ii|i)(?:(?:/|\s+(?:nam\s+)?)(?P<y>\d{4}))?',
        lambda m: ps('quarter', quarter=int(m['q']) if m['q'].isdigit() else {'i':1,'ii':2,'iii':3,'iv':4}[m['q']], year=int(m['y']) if m['y'] else None))
    add(r'nam\s+(?P<y>\d{4})', lambda m: ps('year', year=int(m['y'])))
    add(r'nam nay', lambda m: ps('year', year=today.year))
    add(r'nam ngoai|nam truoc', lambda m: ps('year', year=today.year-1))
    add(r'(?:truoc\s+)?tet(?:\s+(?:nam\s+)?(?P<y>\d{4}))?',
        lambda m: ps('before_tet' if m.group().startswith('truoc') else 'tet', lunar_year=int(m['y'] or today.year)))
    add(r'ca\s+(?P<s>sang|chieu)', lambda m: ps('shift', shift='morning' if m['s']=='sang' else 'afternoon'))
    add(r'thu\s+(?P<w>hai|ba|tu|nam|sau|bay|[2-7])|chu nhat',
        lambda m: None if re.search(r'doanh\s+$',text[:m.start()]) else
        ps('weekday', weekday=6 if not m['w'] else int(m['w'])-2 if m['w'].isdigit() else ['hai','ba','tu','nam','sau','bay'].index(m['w'])))
    add(r'(?:luc\s+)?(?P<h>\d{1,2})\s*(?:gio|h)', lambda m: ps('hour', hour=int(m['h'])))
    add(r'gio\s+(?P<h>\d{1,2})', lambda m: ps('hour', hour=int(m['h'])))

    chosen = []
    for match in sorted(candidates, key=lambda x: (-(x.span[1]-x.span[0]), x.span[0])):
        if not any(match.span[0] < c.span[1] and c.span[0] < match.span[1] for c in chosen): chosen.append(match)
    chosen.sort(key=lambda x: x.span)
    cues = list(re.finditer(r'\bso voi\b|\bso\s+(?=thang|tuan|ky|hom|ca|truoc tet)|\bvoi\s+(?=ky truoc|cung ky)', text))
    cue = cues[0] if len(cues)==1 else None
    result = []
    # Prefix comparisons do not turn the later explicit target into baseline:
    # 'So với tháng liền trước, doanh thu tháng 3/2026 ...'.
    relative_head = re.match(r'(?:(?:cung ky)\s+)?(?:thang|tuan|quy|nam)\s+(?:lien\s+)?(?:truoc|roi|ngoai)\b', text[cue.end():].lstrip()) if cue else None
    head_end = cue.end() + len(text[cue.end():]) - len(text[cue.end():].lstrip()) + relative_head.end() if relative_head else None
    for m in chosen:
        role = 'cutoff' if m.period.kind=='until_end_of_day' else 'compare' if cue and m.span[0]>=cue.end() else 'main'
        if head_end is not None and m.span[0] >= head_end: role = 'main'
        result.append(Match(m.span, m.period, m.confidence, role))
    # Compose a unique base with shift/weekday/hour constraints on each side.
    for role in ('main','compare'):
        rows = [m for m in result if m.role==role]
        modifiers = [m for m in rows if m.period.kind in ('shift','weekday','hour')]
        bases = [m for m in rows if m not in modifiers]
        if len(bases)<=1 and modifiers and len({m.period.kind for m in modifiers})==len(modifiers):
            base = bases[0].period if bases else None
            if base is None and role=='compare':
                mains = [m for m in result if m.role=='main']
                if len(mains)==1:
                    base = mains[0].period
                    while base is not None and base.kind in ('shift','weekday','hour'): base = base.within
            for modifier in modifiers:
                base = modifier.period.model_copy(update={'within':base})
            result = [m for m in result if m not in rows]+[Match((min(m.span[0] for m in rows),max(m.span[1] for m in rows)),base, .99, role)]
    mains = [m for m in result if m.role=='main']
    if cue and len(mains)==1:
        base = mains[0].period
        # Relative comparisons need the main period's window (MTD and YoY).
        tail = text[cue.end():].strip()
        try:
            p = resolve(base, today)
            cp = None
            if re.match(r'ky truoc', tail) or base.kind in ('month','this_month','last_month') and re.match(r'(?:cung ky )?thang (?:lien )?(?:truoc|roi)',tail):
                q = previous(p); cp = ps('date_range', start=q.start, end=q.end)
            elif re.match(r'cung ky nam (?:truoc|ngoai)', tail):
                cp = ps('date_range', start=shift_month(p.start,-12), end=shift_month(p.end,-12))
            elif base.kind=='tet' and re.fullmatch(r'truoc tet[?.!\s]*',tail):
                cp = ps('before_tet', lunar_year=base.lunar_year or base.year or today.year)
            if cp:
                result = [m for m in result if m.role!='compare']+[Match((cue.end(),len(text)),cp,.99,'compare')]
        except Exception:
            pass
    return sorted(result, key=lambda x:x.span)
