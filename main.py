# -*- coding: utf-8 -*-
from fastapi import FastAPI
app=FastAPI(title="我的衣橱后端")
@app.get("/api/hello")
def hello():
    return {"code": 0, "message": "ok", "data": "你好呀，我是衣橱后端！"}
@app.get("/api/version")
def version():
    return{"code": 0, "message": "ok", "data": "1.0.0"}