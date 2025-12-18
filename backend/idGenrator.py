import secrets

class GenerateIds:
    def employeeId(self):
        return f"{str(secrets.randbelow(100000)).zfill(5)}" 