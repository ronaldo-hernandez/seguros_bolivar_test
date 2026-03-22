from providers.gemini_llm.api import gemini_model
from services.logger.logger_service import logger_class

class reader_agent:
    def __init__(self):
        self.data_transfer = ''
        self.agent = gemini_model()
        self.logger = logger_class()

    def condition(self, data_transfer):
        self.data_transfer = data_transfer
        return True if self.data_transfer.description else False

    def execute(self, data_transfer):
        new_chat = self.agent.start_new_chat()
        try:
            response = self.agent.send_message_to_chat(new_chat, data_transfer.description)
            final_response = {"status": 200, "processed": True, "response": response, "request": data_transfer}
            self.logger.log(str(final_response), level="INFO")
        except Exception as e:
            final_response = {"status": 500, "processed": False, "response_error": str(e), "request": data_transfer}
            self.logger.log(str(final_response), level="ERROR")
            raise e
        return final_response