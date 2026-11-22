"""DataMate deterministic rulebook engine over canonical tables."""
from .core import Shop
from .errors import Unanswerable, Abstain, Ambiguous
from .period import PeriodSpec, Period, Comparator, resolve, previous
from .query import QuerySpec, Result, Executor, EntityResolver, execute
from .measures import REGISTRY, evaluate

__all__ = ['Shop','Unanswerable','Abstain','Ambiguous','PeriodSpec','Period','Comparator',
           'resolve','previous','QuerySpec','Result','Executor','EntityResolver','execute','REGISTRY','evaluate']
