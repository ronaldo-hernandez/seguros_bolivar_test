import google.generativeai as genai

analize_request_tool = genai.protos.FunctionDeclaration(
    name="analize_request",
    description="Analiza la solicitud y extrae datos estructurados",
    parameters=genai.protos.Schema(
        type=genai.protos.Type.OBJECT,
        properties={
            "context": genai.protos.Schema(type=genai.protos.Type.STRING, description="Suceso de la solicitud. Ej: Producto con fallas ; Reclamos por servicio"),
            "date_context": genai.protos.Schema(type=genai.protos.Type.STRING, description="Tiempo relacionado al suceso de la solicitud. Ej: Hacen dos semanas. ; Hace un mes."),
            "requirement": genai.protos.Schema(type=genai.protos.Type.STRING, description="Requerimiento especifico del usuario. Ej: Solicitud de revision ; Solicitud de Garantia"),
            "incidence_type": genai.protos.Schema(type=genai.protos.Type.STRING, description="Clasifica la solicitud en una categoría operativa. Ej: Incidente Tecnico."),
            "priority": genai.protos.Schema(type=genai.protos.Type.STRING, description="Asigna prioridad (Alta/Media/Baja) para definir tiempos de respuesta."),
            "justify": genai.protos.Schema(type=genai.protos.Type.STRING, description=" Redacta una breve justificación de la prioridad asignada incorporando informacion de la solitud"),
            "closed": genai.protos.Schema(type=genai.protos.Type.BOOLEAN, description="True si la solicitud no cuenta con la información mínima para ser gestionada el caso, False en caso contrario."),
            "id_type_client": genai.protos.Schema(type=genai.protos.Type.STRING, description="Identificador del cliente que realiza la solicitud. Ej: CC cedulas ; NIT empresas "),
            "id_client": genai.protos.Schema(type=genai.protos.Type.STRING, description="Número de identificación del cliente. Ej: 1234567890 ; 900123456-7"),
            "next_steps": genai.protos.Schema(type=genai.protos.Type.STRING, description="Determine el siguiente paso. - “GESTION_EXTERNA” Si el caso requiere gestión externa por parte de la empresa ; “RESPUESTA_DIRECTA” Si no requiere atención externa, no es necesario resolver el  caso. ; “CIERRE_POR_INFORMACION_INSUFICIENTE” Si no hay datos suficientes."),
        },
        required=["context", "requirement", "incidence_type", "priority", "justify", "closed", "id_type_client", "id_client", "next_steps"]
    )
)

def analize_request(
    context: str,
    requirement: str,
    incidence_type: str,
    priority: str,
    justify: str,
    closed: bool,
    date_context: str = "No especificado",
    id_type_client: str = "No especificado",
    id_client: str = "No especificado",
    next_steps: str = "No especificado"
):
    """
    Analiza una solicitud de usuario para extraer información clave y clasificarla.
    
    Args:
        context: Suceso de la solicitud. Ej: Producto con fallas.
        date_context: Tiempo relacionado al suceso. Ej: Hace dos semanas.
        requirement: Requerimiento específico. Ej: Solicitud de Garantía.
        incidence_type: Categoría operativa. Ej: Incidente Técnico.
        priority: Prioridad asignada (Alta/Media/Baja).
        justify: Justificación de la prioridad basada en la solicitud.
        closed: Indica si la solicitud carece de información mínima para ser gestionada (True/False).
        id_type_client: Tipo de identificación del cliente. Ej: CC, NIT.
        id_client: Número de identificación del cliente. Ej: 1234567890.
        next_steps: Siguiente paso recomendado (GESTION_EXTERNA, RESPUESTA_DIRECTA, CIERRE_POR_INFORMACION_INSUFICIENTE).
    """
    return {
        "context": context,
        "date_context": date_context,
        "requirement": requirement,
        "incidence_type": incidence_type,
        "priority": priority,
        "justify": justify,
        "closed": closed,
        "id_type_client": id_type_client,
        "id_client": id_client,
        "next_steps": next_steps
    }