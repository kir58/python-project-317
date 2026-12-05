from fastapi import FastAPI

from page_analyzer import app
from page_analyzer.app import app as module_app


def test_package_exports_fastapi_app():
    assert isinstance(app, FastAPI)
    assert app is module_app
