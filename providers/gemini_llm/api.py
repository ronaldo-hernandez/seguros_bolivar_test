from providers.gemini_llm.utils.functions import analize_request
import google.generativeai as genai
from utils.variables import GEMINI_API_KEY
from utils.logger import main_logger

genai.configure(api_key=GEMINI_API_KEY)
class gemini_model:
    def __init__(self):
        self.api_key = GEMINI_API_KEY
        self.model = genai.GenerativeModel(
            model_name= "gemini-3-flash-preview", 
            tools=[analize_request],
        )
        self.available_tools = {
            "analize_request": analize_request,
        }

    def start_new_chat(self):
        """Inicia una nueva sesión de chat con el modelo."""
        return self.model.start_chat()

    def send_message_to_chat(self, chat_session, user_prompt):
        """
        Envía un mensaje a la sesión de chat, maneja las llamadas a funciones
        y devuelve la respuesta final en texto.
        """
        try:
            response = chat_session.send_message(
                f"""
                Por favor, analiza la siguiente solicitud y usa la función 'analize_request' 
                para proporcionar la clasificación estructurada.
                Solicitud: {user_prompt}
                IMPORTANTE: Debes llamar a la función analize_request con todos los parámetros requeridos.
                """
            )

            function_result = None

            for part in response.candidates[0].content.parts:
                if part.function_call:
                    function_call = part.function_call
                    function_name = function_call.name
                    
                    main_logger.info(f"--- Gemini quiere ejecutar: {function_name} ---")
                    if function_name not in self.available_tools:
                        raise ValueError(f"La función {function_name} no está implementada.")

                    function_to_call = self.available_tools[function_name]
                    function_args = {key: value for key, value in function_call.args.items()}
                    
                    function_response_data = function_to_call(**function_args)
                    function_result = function_response_data 
                    response = chat_session.send_message(
                        genai.protos.Part(
                            function_response={
                                "name": function_name,
                                "response": {"result": function_response_data} 
                            }
                        )
                    )
            
            return {
                "final_response": response.text,
                "function_result": function_result
            }

        except Exception as e:
            main_logger.debug(f"Lo siento, ocurrió un error: {str(e)}")
            raise e
