from fastapi import APIRouter, Request, status
from models.request_schema import RequestProcessSchema, ResponseProcessSchema
from services.bpo_manager import bpo_manager
from utils.logger import main_logger
from fastapi.exceptions import HTTPException
from fastapi.templating import Jinja2Templates
from fastapi.responses import HTMLResponse


router = APIRouter()
templates = Jinja2Templates(directory="templates")

@router.get("/")
async def root():
    return {"message": "Welcome to the BPO Manager API. Use the /solicitud endpoint to process your requests."}


@router.post("/solicitud", response_model=ResponseProcessSchema)
async def request_process(payload: RequestProcessSchema, request: Request):
    try:
        main_logger.info(f"Request: {request.method} {request.url}")
        instance = bpo_manager()
        response = instance.execute(payload)
        main_logger.info(f"Response: {response}")
        return response
    except Exception as e:
        main_logger.error(f"Error processing request: {str(e)}")
        raise HTTPException(status_code=status.HTTP_403_FORBIDDEN, detail={"status": status.HTTP_403_FORBIDDEN,"processed": False, "error_response": str(e)})
    
@router.get("/readme", response_class=HTMLResponse)
async def read_root(request: Request):
    return templates.TemplateResponse("README.html", {"request": request, "name": "README", "github": {}, "secrets": {}})
