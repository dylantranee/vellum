"""Runs the playground app under uvicorn, so the composition root never
imports the server."""

from __future__ import annotations

import uvicorn
from fastapi import FastAPI


def run(app: FastAPI, host: str, port: int) -> None:
    uvicorn.run(app, host=host, port=port)
