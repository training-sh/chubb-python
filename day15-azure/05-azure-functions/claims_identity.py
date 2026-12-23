import azure.functions as func
from azure.identity import ManagedIdentityCredential

from pipeline import process

bp = func.Blueprint()
_identity = ManagedIdentityCredential()


def identity_credentials():
    return _identity, _identity


@bp.function_name(name="ClaimsIdentity")
@bp.route(route="claims/identity", methods=["POST"], auth_level=func.AuthLevel.FUNCTION)
def claims_identity(req: func.HttpRequest) -> func.HttpResponse:
    return process("identity", identity_credentials)
