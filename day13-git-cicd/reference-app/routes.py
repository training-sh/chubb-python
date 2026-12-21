from flask import Blueprint, request

import calculator

router = Blueprint("calculator", __name__)


@router.get("/add")
def addition():
    a = int(request.args["a"])
    b = int(request.args["b"])
    return {"result": calculator.add(a, b)}


@router.get("/subtract")
def subtraction():
    a = int(request.args["a"])
    b = int(request.args["b"])
    return {"result": calculator.subtract(a, b)}


@router.get("/divide")
def division():
    a = int(request.args["a"])
    b = int(request.args["b"])
    if b == 0:
        return {"error": "Division by zero is not allowed"}, 400
    return {"result": calculator.divide(a, b)}
