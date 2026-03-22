from pydantic import BaseModel,ConfigDict, Field,field_validator
import re
from utils.variables import COMPANNIES

class RequestProcessSchema(BaseModel):
    id: str
    company: str
    description: str

    model_config = ConfigDict(extra="forbid")
    
    @field_validator("id")
    @classmethod
    def validate_id(cls, value):
        if not re.match(r"^[A-Za-z]+-\d+$", value):
            raise ValueError("El id es incorrecto. Debe tener formato LETRAS-NUMEROS (ej: REQ-001)")
        return value
    
    @field_validator("company")
    @classmethod
    def validate_company(cls, value):
        if not value.strip():
            raise ValueError("El campo 'company' no puede estar vacío.")

        if COMPANNIES and COMPANNIES.split("|") and value.strip() not in COMPANNIES.split("|"):
            raise ValueError(f"Empresa no reconocida. Las empresas válidas son: {COMPANNIES}")

        return value.strip()
    
    @field_validator("description")
    @classmethod
    def validate_description(cls, value):
        if not value.strip():
            raise ValueError("El campo 'description' no puede estar vacío.")
        return value.strip()    
    
class ResponseProcessSchema(BaseModel):
    company: str
    request_id: str
    date_request: str
    request_type: str
    request_priority: str
    request_id_type_client: str
    request_id_client: str
    request_id_external_platform: str
    next_step: str
    justification: str
    status: str