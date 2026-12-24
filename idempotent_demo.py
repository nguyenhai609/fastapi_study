from typing import Annotated

from fastapi import FastAPI, Header

app = FastAPI()

# Remember previously processed requests (Ghi nho cac yeu cau da xu ly truoc do)

# Production systems should use
# Shared/durable storage
imdempotency_store = {}

