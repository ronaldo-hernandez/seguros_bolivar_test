from services.reader_agent.reader_service import reader_agent
from services.crm.crm_service import crm_service
from services.formatter.response import response_service
from common.orchestrator_class import main_orchestrator

class bpo_manager:
    def __init__(self):
        self.reader_agent = reader_agent()
        self.crm_service = crm_service()
        self.formatter_response = response_service()
        self.main_orchestrator = main_orchestrator()

    def execute(self, data_transfer):
        self.main_orchestrator.charge_chain(self.reader_agent)
        self.main_orchestrator.charge_chain(self.crm_service)
        self.main_orchestrator.charge_chain(self.formatter_response)
        try:
            return self.main_orchestrator.execute(data_transfer)
        except Exception as e:
            raise e