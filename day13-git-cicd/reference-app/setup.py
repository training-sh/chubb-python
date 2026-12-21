from setuptools import setup

setup(
    name="flask-docker-ci-demo",
    version="0.1.0",
    py_modules=["app", "calculator", "routes"],
    python_requires=">=3.12",
    install_requires=["Flask>=3.1,<4"],
)
