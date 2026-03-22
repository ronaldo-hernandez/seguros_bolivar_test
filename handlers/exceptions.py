from fastapi import Request
from fastapi.exceptions import RequestValidationError
from fastapi.responses import JSONResponse
from utils.logger import main_logger


async def validation_exception_handler(request: Request, exc: RequestValidationError):
    """Maneja errores de validación de request"""
    errores = []
    for err in exc.errors():
        field = err["loc"][-1]
        if err["type"] == "missing":
            errores.append(f"Variable {field} faltante en el request")
        else:
            errores.append(err["msg"])
    
    main_logger.warning(f"Validation error: {errores}")
    return JSONResponse(status_code=422, content={"errors": errores})


async def general_exception_handler(request: Request, exc: Exception):
    """Maneja excepciones generales"""
    main_logger.error(f"Unexpected error: {str(exc)}", exc_info=True)
    return JSONResponse(
        status_code=500,
        content={"error": "Internal server error"}
    )
