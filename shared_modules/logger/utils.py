from functools import wraps
import inspect
import logging


def log_on_exception(logger_name: str):
    def decorator(func):
        if inspect.iscoroutinefunction(func):
            @wraps(func)
            async def wrapper(*args, **kwargs):
                try:
                    return await func(*args, **kwargs)
                except Exception as e:
                    logging.getLogger(logger_name).exception("Exception in {}: {}", func.__name__, e, exc_info=True)
                    raise e
            return wrapper
        else:
            @wraps(func)
            def wrapper(*args, **kwargs):
                try:
                    return func(*args, **kwargs)
                except Exception as e:
                    logging.getLogger(logger_name).exception("Exception in {}: {}", func.__name__, e, exc_info=True)
                    raise e
            return wrapper
    return decorator
    