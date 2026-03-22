from fastapi.exceptions import RequestValidationError
from .exceptions import validation_exception_handler, general_exception_handler

exception_handlers = {
    RequestValidationError: validation_exception_handler,
    Exception: general_exception_handler,
}

__all__ = ["exception_handlers"]
