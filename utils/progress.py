import threading


def run_in_thread(fn, *args, on_done=None, on_error=None, **kwargs):
    """Run fn(*args, **kwargs) in a background thread.
    Calls on_done(result) or on_error(exception) on the main thread via after()."""
    def _target():
        try:
            result = fn(*args, **kwargs)
            if on_done:
                on_done(result)
        except Exception as e:
            if on_error:
                on_error(e)
    t = threading.Thread(target=_target, daemon=True)
    t.start()
    return t
