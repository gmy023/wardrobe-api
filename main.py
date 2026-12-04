from fastapi import FastAPI, HTTPException, Request
from fastapi.exceptions import RequestValidationError
from fastapi.responses import JSONResponse
from pydantic import BaseModel, Field, field_validator

app = FastAPI(title="我的衣橱后端")

clothes = [{"id": 1, "name": "白色连衣裙", "category": "裙子", "color": "白色", "season": "四季", "price": 199.0}]
next_id = 2

categories = [
    {"id": 1, "name": "裙子", "sort": 1},
    {"id": 2, "name": "上衣", "sort": 2},
    {"id": 3, "name": "裤子", "sort": 3},
]
next_category_id = 4


class ClothIn(BaseModel):
    name: str = Field(..., min_length=1, max_length=20)
    category: str = Field(..., min_length=1, max_length=10)
    color: str = ""
    season: str = "四季"
    price: float = Field(0, ge=0, le=9999)

    @field_validator("name")
    @classmethod
    def name_not_blank(cls, v: str):
        if not v.strip():
            raise ValueError("名字不能全是空格哦")
        return v.strip()

    @field_validator("price")
    @classmethod
    def price_two_decimals(cls, v: float):
        if round(v, 2) != v:
            raise ValueError("价格最多两位小数")
        return v


class CategoryIn(BaseModel):
    name: str = Field(..., min_length=1, max_length=10)
    sort: int = 0

    @field_validator("name")
    @classmethod
    def name_not_blank(cls, v: str):
        if not v.strip():
            raise ValueError("分类名不能全是空格哦")
        return v.strip()


def find_category(category_id: int):
    for c in categories:
        if c["id"] == category_id:
            return c
    raise HTTPException(status_code=404, detail="分类不存在")


def category_name_exists(name: str, skip_id: int = 0):
    for c in categories:
        if c["name"] == name and c["id"] != skip_id:
            return True
    return False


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
    new_cloth = {"id": next_id, **cloth.model_dump()}
    clothes.append(new_cloth)
    next_id += 1
    return {"code": 0, "message": "ok", "data": new_cloth}


@app.put("/api/clothes/{cloth_id}")
def update_cloth(cloth_id: int, cloth: ClothIn):
    for c in clothes:
        if c["id"] == cloth_id:
            c.update(cloth.model_dump())
            return {"code": 0, "message": "ok", "data": c}
    raise HTTPException(status_code=404, detail="衣服不存在")


@app.delete("/api/clothes/{cloth_id}")
def delete_cloth(cloth_id: int):
    for c in clothes:
        if c["id"] == cloth_id:
            clothes.remove(c)
            return {"code": 0, "message": "ok", "data": None}
    raise HTTPException(status_code=404, detail="衣服不存在")


@app.get("/api/categories")
def list_categories():
    result = sorted(categories, key=lambda c: c["sort"])
    return {"code": 0, "message": "ok", "data": result}


@app.get("/api/categories/{category_id}")
def get_category(category_id: int):
    return {"code": 0, "message": "ok", "data": find_category(category_id)}


@app.post("/api/categories")
def create_category(category: CategoryIn):
    global next_category_id
    if category_name_exists(category.name):
        raise HTTPException(status_code=400, detail="分类名已存在")
    new_category = {"id": next_category_id, **category.model_dump()}
    categories.append(new_category)
    next_category_id += 1
    return {"code": 0, "message": "ok", "data": new_category}


@app.put("/api/categories/{category_id}")
def update_category(category_id: int, category: CategoryIn):
    target = find_category(category_id)
    if category_name_exists(category.name, category_id):
        raise HTTPException(status_code=400, detail="分类名已存在")
    old_name = target["name"]
    target.update(category.model_dump())
    for cloth in clothes:
        if cloth["category"] == old_name:
            cloth["category"] = target["name"]
    return {"code": 0, "message": "ok", "data": target}


@app.delete("/api/categories/{category_id}")
def delete_category(category_id: int):
    target = find_category(category_id)
    for cloth in clothes:
        if cloth["category"] == target["name"]:
            raise HTTPException(status_code=400, detail="该分类下还有衣服，不能删除")
    categories.remove(target)
    return {"code": 0, "message": "ok", "data": None}


@app.exception_handler(RequestValidationError)
def validation_error(request: Request, exc: RequestValidationError):
    first = exc.errors()[0]
    field = ".".join(str(x) for x in first["loc"] if x != "body")
    msg = first["msg"]
    return JSONResponse(
        status_code=422,
        content={"code": 422, "message": f"{field} 校验失败：{msg}", "data": None},
    )


@app.exception_handler(HTTPException)
def http_error(request: Request, exc: HTTPException):
    return JSONResponse(
        status_code=exc.status_code,
        content={"code": exc.status_code, "message": exc.detail, "data": None},
    )
