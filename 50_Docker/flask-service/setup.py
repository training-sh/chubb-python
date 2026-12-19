from pathlib import Path

from setuptools import find_packages, setup

setup(
    name="course-customer-api",
    version="1.0.0",
    python_requires=">=3.12",
    packages=find_packages(),
    py_modules=["app", "schemas"],
    install_requires=Path(__file__).with_name("requirements.txt").read_text().splitlines(),
)
