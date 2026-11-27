from fastapi import FastAPI
from fastapi.responses import HTMLResponse
from pydantic import BaseModel

app = FastAPI()

posts_db = [
    {"id": 1, "title": "Первый пост", "content": "Привет, мир!", "likes": 0}
]


class PostCreate(BaseModel):
    title: str
    content: str


@app.get("/posts")
def get_posts():
    return posts_db


@app.post("/posts")
def create_post(post_data: PostCreate):
    new_post = post_data.dict()
    new_post["id"] = len(posts_db) + 1
    new_post["likes"] = 0
    posts_db.append(new_post)
    return new_post


@app.post("/posts/{post_id}/like")
def like_post(post_id: int):
    for post in posts_db:
        if post["id"] == post_id:
            post["likes"] += 1
            return post


@app.get("/", response_class=HTMLResponse)
def index():
    return """
    <!DOCTYPE html>
    <html>
    <head>
        <meta charset="utf-8">
        <title>Posts</title>
    </head>
    <body>
        <h3>Создать пост</h3>
        <input id="title" placeholder="Заголовок"><br><br>
        <textarea id="content" placeholder="Текст"></textarea><br><br>
        <button onclick="createPost()">Пост</button>

        <hr>

        <h3>Посты</h3>
        <div id="feed"></div>

        <script>
            async function loadPosts() {
                let res = await fetch('/posts')
                let posts = await res.json()
                let feed = document.getElementById('feed')
                feed.innerHTML = ''

                for (let post of posts) {
                    let div = document.createElement('div')
                    div.innerHTML = `
                        <h4>${post.title}</h4>
                        <p>${post.content}</p>
                        <button onclick="likePost(${post.id})">Лайк (${post.likes})</button>
                        <hr>
                    `
                    feed.appendChild(div)
                }
            }

            async function createPost() {
                let titleInput = document.getElementById('title')
                let contentInput = document.getElementById('content')
                await fetch('/posts', {
                    method: 'POST',
                    headers: {'Content-Type': 'application/json'},
                    body: JSON.stringify({title: titleInput.value, content: contentInput.value})
                })
                titleInput.value = ''
                contentInput.value = ''
                loadPosts()
            }

            async function likePost(id) {
                await fetch('/posts/' + id + '/like', {
                    method: 'POST'
                })
                loadPosts()
            }

            loadPosts()
        </script>
    </body>
    </html>
    """
