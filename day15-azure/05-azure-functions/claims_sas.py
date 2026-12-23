import os

import azure.functions as func
from azure.core.credentials import AzureSasCredential

from pipeline import process

bp = func.Blueprint()


def sas_credentials():
    def token(key):
        value = os.environ[key].strip().lstrip("?")
        if not value or "://" in value or "sig=" not in value:
            raise KeyError(key)
        return AzureSasCredential(value)

    return token("BRONZE_SAS"), token("SILVER_SAS")


@bp.function_name(name="ClaimsSas")
@bp.route(route="claims/sas", methods=["POST"], auth_level=func.AuthLevel.FUNCTION)
def claims_sas(req: func.HttpRequest) -> func.HttpResponse:
    return process("sas", sas_credentials)
