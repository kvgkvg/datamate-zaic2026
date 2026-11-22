"""Typed failures: missing evidence differs from uncertain interpretation."""
class Unanswerable(Exception):
    type = 'abstain'

    def __init__(self, reason, reason_code='engine_gap'):
        self.reason = str(reason)
        self.reason_code = reason_code
        if reason_code in ('period_outside_data', 'info_not_recorded'):
            self.type = 'unanswerable'
        super().__init__(self.reason)

    def to_dict(self):
        return {'type': self.type, 'reason': self.reason, 'reason_code': self.reason_code}


class Abstain(Unanswerable):
    type = 'abstain'

    def __init__(self, reason, reason_code='invalid_spec'):
        super().__init__(reason, reason_code)
        self.type = 'abstain'


class Ambiguous(Abstain):
    def __init__(self, reason, candidates=()):
        self.candidates = list(candidates)
        super().__init__(reason, 'ambiguous_entity')
