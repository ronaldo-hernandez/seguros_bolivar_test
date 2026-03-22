from functools import reduce

class main_orchestrator:
    def __init__(self):
        self.chain_charge = []

    def charge_chain(self, instance: any):
        self.chain_charge.append(instance)

    def apply(self, acc: any, step: any):
        if step.condition(acc):
            return step.execute(acc)
        return acc


    def execute(self, data_transfer):
        if (len(self.chain_charge) > 0):
            result = reduce(
                self.apply,
                self.chain_charge,
                data_transfer
            )
            return result
        raise Exception('Declaration Error: chain is empty')

