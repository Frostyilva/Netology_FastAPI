from fastapi import FastAPI, HTTPException
from pydantic import BaseModel, Field

app = FastAPI(
    title="Task Manager API",
    description="API для управления задачами: создание задач и получение их по идентификатору.",
    version="1.0.0",
)


class TaskCreate(BaseModel):
    title: str = Field(
        ...,
        min_length=3,
        max_length=100,
        description="Обязательная строка, от 3 до 100 символов; краткое название задачи.",
        examples=["Купить продукты"],
    )
    description: str | None = Field(
        None,
        description="Необязательная строка; произвольное текстовое описание задачи.",
    )
    priority: int = Field(
        ...,
        ge=1,
        le=5,
        description="Обязательное целое число от 1 до 5; чем больше число, тем выше приоритет задачи.",
    )


class Task(TaskCreate):
    id: int = Field(
        ...,
        description="Уникальный идентификатор задачи, генерируется сервером",
    )


tasks: dict[int, Task] = {}
next_id: int = 1


@app.post(
    "/tasks",
    response_model=Task,
    status_code=201,
    summary="Создание новой задачи",
    description="Принимает JSON-тело с полями title (от 3 до 100 символов), description "
                "(необязательно) и priority (от 1 до 5). Сервер генерирует уникальный id, "
                "сохраняет задачу в памяти и возвращает объект Task со статусом 201. "
                "При нарушении ограничений валидации возвращается 422 с описанием ошибок.",
    responses={
        201: {"description": "Задача успешно создана"},
        422: {"description": "Тело запроса не прошло валидацию: отсутствует обязательное поле "
                             "title или priority, длина title меньше 3 символов или priority "
                             "вне диапазона от 1 до 5. Проверьте тело запроса на соответствие "
                             "схеме TaskCreate."},
    },
)
def create_task(task: TaskCreate) -> Task:
    global next_id
    new_task = Task(id=next_id, **task.model_dump())
    tasks[next_id] = new_task
    next_id += 1
    return new_task


@app.get(
    "/tasks/{task_id}",
    response_model=Task,
    summary="Получение задачи по ID",
    description="Извлекает задачу из хранилища по целочисленному task_id из пути. Возвращает "
                "объект Task со статусом 200, если запись найдена, либо 404 Not Found с "
                "сообщением об ошибке, если задачи с таким идентификатором нет.",
    responses={
        200: {"description": "Задача найдена и возвращена в ответе"},
        404: {"description": "Задача с указанным id не найдена. Убедитесь, что идентификатор "
                             "указан верно и что задача ранее была создана через POST /tasks."},
    },
)
def get_task(task_id: int) -> Task:
    if task_id not in tasks:
        raise HTTPException(
            status_code=404,
            detail=f"Задача с id={task_id} не найдена",
        )
    return tasks[task_id]
