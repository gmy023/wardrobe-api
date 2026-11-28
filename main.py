from fastapi import FastAPI, HTTPException
from pydantic import BaseModel

app = FastAPI(title="我的衣橱后端")

clothes = [{"id": 1, "name": "白色连衣裙", "category": "裙子", "color": "白色", "season": "四季"}]
next_id = 2


class ClothIn(BaseModel):
    name: str
    category: str
    color: str = ""
    season: str = "四季"


@app.get("/api/hello")
def hello():
    return {"code": 0, "message": "ok", "data": "你好呀，我是衣橱后端！"}


@app.get("/api/version")
def version():
    return {"code": 0, "message": "ok", "data": "1.0.0"}


@app.get("/api/clothes")
def list_clothes(category: str = ""):
    result = clothes
    if category:
        result = [c for c in clothes if c["category"] == category]
    return {"code": 0, "message": "ok", "data": result}


@app.get("/api/clothes/{cloth_id}")
def get_cloth(cloth_id: int):
    for c in clothes:
        if c["id"] == cloth_id:
            return {"code": 0, "message": "ok", "data": c}
    raise HTTPException(status_code=404, detail="衣服不存在")


@app.post("/api/clothes")
def create_cloth(cloth: ClothIn):
    global next_id
    new_cloth = {"id": next_id, **cloth.dict()}
    clothes.append(new_cloth)
    next_id += 1
    return {"code": 0, "message": "ok", "data": new_cloth}


@app.put("/api/clothes/{cloth_id}")
def update_cloth(cloth_id: int, cloth: ClothIn):
    for c in clothes:
        if c["id"] == cloth_id:
            c.update(cloth.dict())
            return {"code": 0, "message": "ok", "data": c}
    raise HTTPException(status_code=404, detail="衣服不存在")


@app.delete("/api/clothes/{cloth_id}")
def delete_cloth(cloth_id: int):
    for c in clothes:
        if c["id"] == cloth_id:
            clothes.remove(c)
            return {"code": 0, "message": "ok", "data": None}
    raise HTTPException(status_code=404, detail="衣服不存在")
