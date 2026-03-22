import uuid
import os
from utils.logger import main_logger

class crm_service:
    def __init__(self, register_file="crm_register.txt"):
        self.data_transfer = ''
        self.register_file = register_file
        if not os.path.exists(self.register_file):
            with open(self.register_file, 'w') as f:
                f.write("request_id_crm,company,priority,id_client,id_type_client,incidence_type,requirement,context\n")

    def condition(self, data_transfer):
        self.data_transfer = data_transfer
        if self.data_transfer["response"]:
            return True if self.data_transfer["response"]["function_result"]["next_steps"] == 'GESTION_EXTERNA' else False
        return False

    def execute(self, data_transfer):
        function_result = self.data_transfer["response"]["function_result"]
        context, requirement, incidence_type, id_client, id_type_client, priority = (function_result[k] for k in (
            "context", "requirement", "incidence_type", "id_client", "id_type_client", "priority"
        ))
        company = self.data_transfer["request"].company
        request_id_crm = str(uuid.uuid4())
        payload = {
            "request_id_crm": request_id_crm,
            "company": company,
            "priority": priority,
            "id_client": id_client,
            "id_type_client": id_type_client,
            "incidence_type": incidence_type,
            "requirement": requirement,
            "context": context,
        }
        with open(self.register_file, 'a') as f:
            f.write(",".join(payload.values()) + "\n")
        
        main_logger.info({"status": "CRM service executed", "payload": payload})
        data_transfer["response"]["crm_id"] = request_id_crm
        data_transfer["response"]["crm_result"] = "pending"
        return data_transfer