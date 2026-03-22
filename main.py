from fastapi import FastAPI
import uvicorn
from routes import router
from handlers import exception_handlers
from services.crm import crm_service
from services.logger import logger_service

# Create the FastAPI app
app = FastAPI(title="BPO Manager API")

# Register the handlers of exceptions
for exc_class, handler in exception_handlers.items():
    app.add_exception_handler(exc_class, handler)

# Register the routes
app.include_router(router)

# Execute CRM service initialization on startup
@app.on_event("startup")
async def startup():
    crm_service.crm_service()
    logger_service.logger_class()
    

if __name__ == '__main__':
    uvicorn.run(app, host="0.0.0.0", port=8000)