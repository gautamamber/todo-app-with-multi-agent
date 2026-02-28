from fastapi import APIRouter, HTTPException, Query, status
from typing import Optional
from datetime import datetime, timezone
import uuid

from database import get_todos_collection
from models import (
    TodoCreateRequest,
    TodoUpdateRequest,
    TodoResponse,
    TodoListResponse,
    SummaryResponse,
    PriorityFilterEnum,
    StatusEnum,
)

router = APIRouter(prefix="/api/todos", tags=["todos"])


# ──────────────────────────────────────────────
# Helper: MongoDB doc → TodoResponse
# ──────────────────────────────────────────────

def doc_to_response(doc: dict) -> TodoResponse:
    return TodoResponse(
        id=doc["_id"],
        title=doc["title"],
        description=doc.get("description", ""),
        priority=doc["priority"],
        due_date=doc.get("due_date"),
        is_completed=doc["is_completed"],
        created_at=doc["created_at"],
        updated_at=doc["updated_at"],
    )


# ──────────────────────────────────────────────
# POST /api/todos — Create
# ──────────────────────────────────────────────

@router.post("", response_model=TodoResponse, status_code=status.HTTP_201_CREATED)
async def create_todo(payload: TodoCreateRequest):
    collection = get_todos_collection()
    now = datetime.now(timezone.utc)
    todo_id = str(uuid.uuid4())

    document = {
        "_id": todo_id,
        "title": payload.title,
        "description": payload.description or "",
        "priority": payload.priority.value,
        "due_date": payload.due_date,
        "is_completed": False,
        "created_at": now,
        "updated_at": now,
    }

    try:
        await collection.insert_one(document)
    except Exception as exc:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Failed to create todo: {str(exc)}",
        )

    return doc_to_response(document)


# ──────────────────────────────────────────────
# GET /api/todos/summary — Summary  (MUST be before /{todo_id})
# ──────────────────────────────────────────────

@router.get("/summary", response_model=SummaryResponse, status_code=status.HTTP_200_OK)
async def get_summary():
    collection = get_todos_collection()

    try:
        total = await collection.count_documents({})
        completed = await collection.count_documents({"is_completed": True})
        active = total - completed
    except Exception as exc:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Failed to fetch summary: {str(exc)}",
        )

    return SummaryResponse(total=total, active=active, completed=completed)


# ──────────────────────────────────────────────
# GET /api/todos — List with optional filters
# ──────────────────────────────────────────────

@router.get("", response_model=TodoListResponse, status_code=status.HTTP_200_OK)
async def get_todos(
    status: Optional[StatusEnum] = Query(default=StatusEnum.all),
    priority: Optional[PriorityFilterEnum] = Query(default=PriorityFilterEnum.all),
):
    collection = get_todos_collection()
    query: dict = {}

    # Status filter
    if status and status != StatusEnum.all:
        query["is_completed"] = status == StatusEnum.completed

    # Priority filter
    if priority and priority != PriorityFilterEnum.all:
        query["priority"] = priority.value

    try:
        cursor = collection.find(query).sort("created_at", -1)
        docs = await cursor.to_list(length=None)
    except Exception as exc:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Failed to fetch todos: {str(exc)}",
        )

    todos = [doc_to_response(doc) for doc in docs]
    return TodoListResponse(todos=todos, count=len(todos))


# ──────────────────────────────────────────────
# GET /api/todos/{todo_id} — Single todo
# ──────────────────────────────────────────────

@router.get("/{todo_id}", response_model=TodoResponse, status_code=status.HTTP_200_OK)
async def get_todo(todo_id: str):
    collection = get_todos_collection()

    try:
        doc = await collection.find_one({"_id": todo_id})
    except Exception as exc:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Failed to fetch todo: {str(exc)}",
        )

    if doc is None:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Todo not found")

    return doc_to_response(doc)


# ──────────────────────────────────────────────
# PUT /api/todos/{todo_id} — Full / partial update
# ──────────────────────────────────────────────

@router.put("/{todo_id}", response_model=TodoResponse, status_code=status.HTTP_200_OK)
async def update_todo(todo_id: str, payload: TodoUpdateRequest):
    collection = get_todos_collection()

    # Build update dict from non-None fields only
    update_fields: dict = {"updated_at": datetime.now(timezone.utc)}

    if payload.title is not None:
        update_fields["title"] = payload.title
    if payload.description is not None:
        update_fields["description"] = payload.description
    if payload.priority is not None:
        update_fields["priority"] = payload.priority.value
    if payload.due_date is not None or "due_date" in payload.model_fields_set:
        update_fields["due_date"] = payload.due_date  # allows explicit null to clear

    try:
        result = await collection.find_one_and_update(
            {"_id": todo_id},
            {"$set": update_fields},
            return_document=True,
        )
    except Exception as exc:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Failed to update todo: {str(exc)}",
        )

    if result is None:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Todo not found")

    return doc_to_response(result)


# ──────────────────────────────────────────────
# PATCH /api/todos/{todo_id}/toggle — Toggle completion
# ──────────────────────────────────────────────

@router.patch("/{todo_id}/toggle", response_model=TodoResponse, status_code=status.HTTP_200_OK)
async def toggle_todo(todo_id: str):
    collection = get_todos_collection()

    # Fetch current state first
    try:
        doc = await collection.find_one({"_id": todo_id})
    except Exception as exc:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Failed to fetch todo: {str(exc)}",
        )

    if doc is None:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Todo not found")

    new_completed = not doc["is_completed"]
    now = datetime.now(timezone.utc)

    try:
        updated_doc = await collection.find_one_and_update(
            {"_id": todo_id},
            {"$set": {"is_completed": new_completed, "updated_at": now}},
            return_document=True,
        )
    except Exception as exc:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Failed to toggle todo: {str(exc)}",
        )

    return doc_to_response(updated_doc)


# ──────────────────────────────────────────────
# DELETE /api/todos/{todo_id} — Delete
# ──────────────────────────────────────────────

@router.delete("/{todo_id}", status_code=status.HTTP_204_NO_CONTENT)
async def delete_todo(todo_id: str):
    collection = get_todos_collection()

    try:
        result = await collection.delete_one({"_id": todo_id})
    except Exception as exc:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Failed to delete todo: {str(exc)}",
        )

    if result.deleted_count == 0:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Todo not found")

    return None