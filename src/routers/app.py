# src/app.py
from fastapi import FastAPI
from fastapi.staticfiles import StaticFiles

app = FastAPI(docs_url="/docs", root_path="/backend")