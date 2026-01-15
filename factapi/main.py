from fastapi import FastAPI
from fastapi.responses import HTMLResponse
from fastapi.staticfiles import StaticFiles
from pydantic import BaseModel
from pathlib import Path

app = FastAPI()

BASE_DIR = Path(__file__).resolve().parent
FRONTEND_DIR = BASE_DIR / "frontend"

app.mount("/static", StaticFiles(directory=FRONTEND_DIR), name="static")


@app.get("/", response_class=HTMLResponse)
def read_index():
    html = """
    <!DOCTYPE html>
    <html lang="ru">
    <head>
        <meta charset="UTF-8">
        <title>Deepfake Trainer</title>
    </head>
    <body>
        <h1>Deepfake Audio Trainer (MVP)</h1>

        <button id="load-btn">Получить вопрос</button>

        <p><b>ID:</b> <span id="q-id">-</span></p>
        <p><b>Файл:</b> <span id="q-filename">-</span></p>
        <p><b>Подсказка:</b> <span id="q-hint">-</span></p>

        <audio id="audio-player" controls>
            Ваш браузер не поддерживает аудио.
        </audio>

        <p>
            <button id="btn-real">Real</button>
            <button id="btn-fake">Fake</button>
        </p>

        <p id="answer-result"></p>

        <script>
            let currentQuestion = null;

            const loadBtn = document.getElementById('load-btn');
            const btnReal = document.getElementById('btn-real');
            const btnFake = document.getElementById('btn-fake');
            const audioPlayer = document.getElementById('audio-player');
            const resultEl = document.getElementById('answer-result');

            loadBtn.addEventListener('click', async () => {
                const res = await fetch('/question');
                const data = await res.json();
                currentQuestion = data;
                resultEl.textContent = '';

                document.getElementById('q-id').textContent = data.id;
                document.getElementById('q-filename').textContent = data.filename;
                document.getElementById('q-hint').textContent = data.text_hint;

                audioPlayer.src = `/static/audio/${data.filename}`;
                audioPlayer.load();
            });

            async function sendAnswer(userAnswer) {
                if (!currentQuestion) {
                    resultEl.textContent = 'Сначала загрузите вопрос.';
                    return;
                }

                const res = await fetch('/answer', {
                    method: 'POST',
                    headers: { 'Content-Type': 'application/json' },
                    body: JSON.stringify({
                        question_id: currentQuestion.id,
                        user_answer: userAnswer
                    })
                });

                const data = await res.json();
                resultEl.textContent = data.message;
            }

            btnReal.addEventListener('click', () => sendAnswer('real'));
            btnFake.addEventListener('click', () => sendAnswer('fake'));
        </script>
    </body>
    </html>
    """
    return html


@app.get("/question")
def get_question():
    question = {
        "id": 1,
        "filename": "example1.wav",
        "label": "real",
        "text_hint": "Запись без сильных искажений, естественная интонация."
    }
    return question


class AnswerRequest(BaseModel):
    question_id: int
    user_answer: str


@app.post("/answer")
def check_answer(payload: AnswerRequest):
    correct_label = "real"

    if payload.user_answer == correct_label:
        return {"correct": True, "message": "Верно: это real-аудио."}
    else:
        return {"correct": False, "message": "Неверно: это была real-запись."}





