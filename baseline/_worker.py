"""Subprocess entry point. Communicates results via a file, separately from stdout."""
import json
from pathlib import Path
import pickle
import sys
import traceback

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from baseline.pot import valid_answer


def main():
    frames_path, code_path, as_of, result_path = sys.argv[1:]
    result = dict(error_category=None, exception=None, exception_type=None, raw_answer=None)
    try:
        with open(frames_path, 'rb') as stream:
            frames = pickle.load(stream)
        namespace = {'__name__': '__pot_solve__'}
        exec(compile(Path(code_path).read_text(encoding='utf-8'), code_path, 'exec'), namespace)
        answer = namespace['solve'](frames, as_of)
        if valid_answer(answer):
            result['raw_answer'] = answer
        else:
            try:
                json.dumps(answer, allow_nan=False)
                result['raw_answer'] = answer
            except (TypeError, ValueError, OverflowError):
                result['raw_answer'] = repr(answer)
            result.update(error_category='invalid_format', exception_type='InvalidAnswer',
                          exception='solve must return the exact JSON submission format')
    except BaseException as exc:
        result.update(error_category='execution_error', exception_type=type(exc).__name__,
                      exception=traceback.format_exc())
    Path(result_path).write_text(json.dumps(result, ensure_ascii=False, allow_nan=False), encoding='utf-8')


if __name__ == '__main__':
    main()
