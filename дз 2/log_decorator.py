import datetime
import functools
import time


def function_logger(path):
    def decorator(func):
        @functools.wraps(func)
        def wrapper(*args, **kwargs):
            start_time = datetime.datetime.now()
            start_perf = time.perf_counter()
            result = func(*args, **kwargs)
            duration = time.perf_counter() - start_perf
            end_time = datetime.datetime.now()

            with open(path, 'a', encoding='utf-8') as f:
                f.write(f"{func.__name__}\n")
                f.write(f"{start_time}\n")
                f.write(f"{args} {kwargs}\n")
                f.write(f"{result}\n")
                f.write(f"{end_time}\n")
                f.write(f"{duration}\n")
            return result

        return wrapper

    return decorator