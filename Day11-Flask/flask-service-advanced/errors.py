from flask import g, make_response
from sqlalchemy.exc import IntegrityError
from werkzeug.exceptions import HTTPException


def invalid_input(error):
    fields = [".".join(map(str, item["loc"])) or "age range" for item in error.errors()]
    return make_response({"message": "Invalid fields: " + ", ".join(fields)}, 422)


def add_error_handlers(app):
    @app.errorhandler(HTTPException)
    def http_error(error):
        response = error.get_response()
        response.data = app.json.dumps({"message": error.description})
        response.content_type = "application/json"
        return response

    @app.errorhandler(IntegrityError)
    def duplicate(error):
        g.session.rollback()
        return {"message": "PAN or Aadhaar already registered"}, 409

    @app.errorhandler(Exception)
    def unexpected(error):
        app.logger.error("Request %s failed (%s)", g.request_id, type(error).__name__)
        return {"message": "Internal server error"}, 500
