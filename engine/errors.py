"""Typed failures: missing evidence differs from uncertain interpretation."""
class Unanswerable(Exception):
    type = 'unanswerable'

    def __init__(self, reason):
        self.reason = str(reason)
        super().__init__(self.reason)

    def to_dict(self):
        return {'type': self.type, 'reason': self.reason}


class Abstain(Unanswerable):
    type = 'abstain'


class Ambiguous(Abstain):
    def __init__(self, reason, candidates=()):
        self.candidates = list(candidates)
        super().__init__(reason)
