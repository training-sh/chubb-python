import azure.functions as func

app = func.FunctionApp(http_auth_level=func.AuthLevel.FUNCTION)


@app.function_name(name="Hello")
@app.route(route="hello", methods=["GET", "POST"])
def hello(req: func.HttpRequest) -> func.HttpResponse:
    name = req.params.get("name")
    if name is None and req.method == "POST":
        try:
            body = req.get_json()
        except ValueError:
            body = None
        if isinstance(body, dict):
            name = body.get("name")
    if not isinstance(name, str) or not 1 <= len(name.strip()) <= 80:
        return func.HttpResponse("Provide a name (1 to 80 characters).", status_code=400)
    return func.HttpResponse(f"Hello, {name.strip()}!")


from claims_sas import bp as sas_bp
from claims_identity import bp as identity_bp

app.register_functions(sas_bp)
app.register_functions(identity_bp)
