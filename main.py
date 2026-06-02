from fastapi import FastAPI, Depends, Request, HTTPException
from fastapi.staticfiles import StaticFiles
from sqlalchemy.orm import Session
from starlette.templating import Jinja2Templates
from fastapi.responses import HTMLResponse

import models, schemas
from database import engine, SessionLocal

app = FastAPI(debug=True)
app.mount("/static", StaticFiles(directory="static"), name="static")

models.Base.metadata.create_all(bind=engine)

templates = Jinja2Templates(directory="templates")
templates.env.cache = None

def get_db():
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()


@app.get("/", response_class=HTMLResponse)
def home(request: Request):
    return templates.TemplateResponse(request, name="index.html", context={"request": request})


@app.post("/create-blog")
def create_blog(blog: schemas.BlogCreate, db: Session = Depends(get_db)):
    new_blog = models.Blog(
        title=blog.title,
        content=blog.content
    )

    db.add(new_blog)
    db.commit()
    db.refresh(new_blog)

    return {"message": "Blog created successfully", "blog": {
        "id": new_blog.id,
        "title": new_blog.title,
        "content": new_blog.content
    }}

@app.put("/blogs/{blog_id}")
def update_blog(blog_id: int, blog: schemas.BlogCreate, db: Session = Depends(get_db)):
    existing_blog = db.query(models.Blog).filter(models.Blog.id == blog_id).first()
    if not existing_blog:
        raise HTTPException(status_code=404, detail="Blog not found")

    existing_blog.title = blog.title
    existing_blog.content = blog.content
    db.commit()
    db.refresh(existing_blog)

    return {"message": "Blog updated successfully", "blog": {
        "id": existing_blog.id,
        "title": existing_blog.title,
        "content": existing_blog.content
    }}

@app.delete("/blogs/{blog_id}")
def delete_blog(blog_id: int, db: Session = Depends(get_db)):
    blog = db.query(models.Blog).filter(models.Blog.id == blog_id).first()
    if not blog:
        raise HTTPException(status_code=404, detail="Blog not found")

    db.delete(blog)
    db.commit()

    return {"message": "Blog deleted successfully"}

@app.get("/blogs")
def get_blogs(db: Session = Depends(get_db)):
    return db.query(models.Blog).all()