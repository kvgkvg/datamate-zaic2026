"""One resident shop, one isolated question at a time, with bounded IPC waits."""
import multiprocessing as mp
from threading import Thread


def _worker(connection, task):
    from .run import load_shop, execute_shop
    try:
        shop = load_shop(task[3], task[0], task[4],
                         max(q['as_of_date'] for q in task[2].values()))
        connection.send(None)
        while True:
            row = connection.recv()
            connection.send(execute_shop((task[0], [row], *task[2:]), shop=shop)[0])
    except EOFError:
        pass
    except Exception as exc:
        connection.send(f'{type(exc).__name__}: {exc}')
    finally:
        connection.close()


def _exchange(connection, row, timeout, *, send=True):
    # poll() only bounds arrival of the first byte, not a partial recv() or a
    # blocked send(). Bound the entire exchange; killing the worker releases
    # any blocked daemon reader after a timeout.
    received = []
    def exchange():
        try:
            if send: connection.send(row)
            received.append(connection.recv())
        except Exception as exc:
            received.append(exc)
    thread = Thread(target=exchange, daemon=True)
    thread.start(); thread.join(timeout)
    if thread.is_alive(): raise TimeoutError
    if isinstance(received[0], Exception): raise received[0]
    return received[0]


def isolated_shop(task, timeout=20, load_timeout=180, *, worker_target=None):
    """Kill/reap a timed-out or dead worker, abstain, then reload the same shop.

    No executor context manager can wait forever for a dead pool task. Shops
    execute sequentially so RAM holds only one canonical shop at any time.
    """
    if timeout <= 0 or load_timeout <= 0: raise ValueError('Timeouts must be positive')
    context = mp.get_context('spawn')
    process = connection = None
    load_error = None
    def stop():
        if process is not None:
            if process.is_alive(): process.kill()
            process.join()
        if connection is not None: connection.close()
    try:
        for row in task[1]:
            error = load_error
            answer = None
            if process is None and load_error is None:
                connection, child = context.Pipe()
                # Specs travel separately, keeping spawn bootstrap bounded.
                process = context.Process(target=worker_target or _worker,
                                          args=(child, (task[0], [], *task[2:])))
                process.start(); child.close()
                try:
                    load_error = _exchange(connection, None, load_timeout, send=False)
                except TimeoutError:
                    load_error = 'Shop load timeout'
                except Exception:
                    load_error = 'Shop worker exited during load'
                error = load_error
            if not error:
                try:
                    answer = _exchange(connection, row, timeout)
                except TimeoutError:
                    error = f'Question timeout ({timeout:g}s)'
                except Exception as exc:
                    error = f'Question worker exited: {type(exc).__name__}'
            if not isinstance(answer, dict):
                error = error or str(answer) or 'Question worker failed'
                answer = dict(id=row['id'], question_id=row['question_id'], source=row['source'],
                              spec_valid=False, entity_confidence=0, profile_confidence=0,
                              measure_kind='unknown', result={'type':'abstain'}, error=error,
                              reason_code='timeout' if 'timeout' in error.lower() else 'worker_error')
                stop(); process = connection = None
            yield answer
    finally:
        stop()
