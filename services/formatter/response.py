from datetime import datetime

class response_service:
    def __init__(self):
        self.data_transfer = ''

    def condition(self, data_transfer):
        self.data_transfer = data_transfer
        return True if self.data_transfer["response"]["function_result"] else False

    def execute(self, data_transfer):
        company = self.data_transfer["request"].company
        request_id = self.data_transfer["request"].id
        date_request = datetime.now().isoformat()
        request_type = self.data_transfer["response"]["function_result"]["incidence_type"]
        request_priority = self.data_transfer["response"]["function_result"]["priority"]
        request_id_type_client = self.data_transfer["response"]["function_result"]["id_type_client"]
        request_id_client = self.data_transfer["response"]["function_result"]["id_client"]
        request_id_external_platform = self.data_transfer["response"].get("crm_id", "") or ""
        next_step = self.data_transfer["response"]["function_result"]["next_steps"]
        justification = self.data_transfer["response"]["function_result"]["justify"]
        status = self.data_transfer["response"].get("crm_result", "closed" if self.data_transfer["response"]["function_result"]['closed'] else "processed")

        return {
            "company": company,
            "request_id": request_id,
            "date_request": date_request,
            "request_type": request_type,
            "request_priority": request_priority,
            "request_id_type_client": request_id_type_client,
            "request_id_client": request_id_client,
            "request_id_external_platform": request_id_external_platform,
            "next_step": next_step,
            "justification": justification,
            "status": status
        }