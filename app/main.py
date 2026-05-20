from fastapi import FastAPI, Request
from fastapi.responses import JSONResponse
from app.exceptions import CustomExceptionA, CustomExceptionB
from app.routers import products, users
from app.schemas import ErrorResponse
from pydantic import ValidationError

app = FastAPI(title="FastAPI KR4", description="Control work #4", version="1.0.0")

# Include routers
app.include_router(products.router)
app.include_router(users.router)

# Custom exception handlers
@app.exception_handler(CustomExceptionA)
async def custom_exception_a_handler(request: Request, exc: CustomExceptionA):
    return JSONResponse(
        status_code=exc.status_code,
        content=ErrorResponse(detail=exc.detail, type="CustomExceptionA").model_dump()
    )

@app.exception_handler(CustomExceptionB)
async def custom_exception_b_handler(request: Request, exc: CustomExceptionB):
    return JSONResponse(
        status_code=exc.status_code,
        content=ErrorResponse(detail=exc.detail, type="CustomExceptionB").model_dump()
    )

@app.exception_handler(ValidationError)
async def validation_exception_handler(request: Request, exc: ValidationError):
    return JSONResponse(
        status_code=422,
        content=ErrorResponse(detail=str(exc.errors()), type="ValidationError").model_dump()
    )

@app.get("/")
def root():
    return {"message": "Welcome to FastAPI KR4", "endpoints": ["/products", "/users"]}