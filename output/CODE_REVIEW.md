

# Full-Stack TODO Application — Code Review

---

## ✅ Strengths

1. **Clean architecture** — Good separation of concerns: `database.py`, `models.py`, `routers/`, and a clear API client on the frontend.
2. **Pydantic validation is thorough** — Field validators for title stripping, due_date format, and the `at_least_one_field` model validator on updates are well done.
3. **Optimistic UI updates** — The toggle operation uses optimistic dispatch with rollback, which is excellent UX.
4. **Lifespan context manager** — Proper use of FastAPI's modern `lifespan` pattern instead of deprecated `on_event`.
5. **UUID as `_id`** — Avoids ObjectId serialization headaches entirely; smart choice for a Mongo + REST stack.
6. **Global exception handler** — Prevents stack traces from leaking to clients.
7. **Route ordering** — `/summary` is correctly placed before `/{todo_id}` to avoid route shadowing.
8. **Reducer pattern** — Well-structured state management using `useReducer` instead of scattered `useState` calls.
9. **API interceptor** — Centralized error normalization in the Axios interceptor.

---

## 🐛 Bugs

### **BUG-1: `status` parameter shadows FastAPI's `status` module — WILL CRASH** (HIGH)

```python
# routers/todos.py — get_todos()
@router.get("", response_model=TodoListResponse, status_code=status.HTTP_200_OK)
async def get_todos(
    status: Optional[StatusEnum] = Query(default=StatusEnum.all),  # ← shadows the import!
    priority: Optional[PriorityFilterEnum] = Query(default=PriorityFilterEnum.all),
):
    ...
    except Exception as exc:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,  # ← this is now StatusEnum, not the module!
            detail=f"Failed to fetch todos: {str(exc)}",
        )
```

When the `except` block is hit, `status` refers to the query parameter (a `StatusEnum` value), **not** `fastapi.status`. This will raise an `AttributeError: 'StatusEnum' object has no attribute 'HTTP_500_INTERNAL_SERVER_ERROR'`, masking the real error with a 500 from the global handler.

**Fix:**
```python
from fastapi import status as http_status
# or rename the parameter:
async def get_todos(
    status_filter: Optional[StatusEnum] = Query(default=StatusEnum.all, alias="status"),
    ...
):
```

---

### **BUG-2: `TodoUpdateRequest` validator blocks clearing `description` to empty string** (MEDIUM)

The `at_least_one_field` validator checks if all fields are `None`. But `description` has `default=None`, and sending `{"description": ""}` would pass as non-None (it's `""`). However, if a user sends `{"description": null}` intending to check if they set something else — that's counted as "not provided." The real issue is more subtle:

The `due_date` clearing logic is broken in the update handler:

```python
# routers/todos.py
if payload.due_date is not None or "due_date" in payload.model_fields_set:
    update_fields["due_date"] = payload.due_date
```

If the client sends `{"due_date": null}` (to clear it), the `field_validator` for `due_date` will **never fire** because Pydantic doesn't run validators on `None` when the field type is `Optional` with `default=None`. But `"due_date"` WILL be in `model_fields_set`. So the clearing works. However, the `at_least_one_field` validator checks `getattr(self, "due_date") is None`, which would be `True` — so sending `{"due_date": null}` alone **raises a validation error** ("At least one field must be provided") because all fields appear `None`.

**Fix:**
```python
@model_validator(mode="after")
def at_least_one_field(self) -> "TodoUpdateRequest":
    if not self.model_fields_set:
        raise ValueError("At least one field must be provided for update.")
    return self
```

---

### **BUG-3: `deleteTodo` frontend reads `response.data` from a 204 No Content** (LOW)

```javascript
// src/api/todos.js
export const deleteTodo = async (todoId) => {
  const response = await api.delete(`/todos/${todoId}`)
  return response.data  // ← 204 has no body; response.data will be ""
}
```

This doesn't crash (Axios handles it gracefully — `response.data` is `""`), but it's misleading. Should explicitly return nothing:

```javascript
export const deleteTodo = async (todoId) => {
  await api.delete(`/todos/${todoId}`)
}
```

---

### **BUG-4: `loadSummary` fires on every `state.todos` change — infinite loop risk** (MEDIUM)

```javascript
useEffect(() => {
  loadSummary()
}, [state.todos, loadSummary])
```

`state.todos` is an array reference that changes on every dispatch (`SET_TODOS`, `ADD_TODO`, `UPDATE_TODO`, `REMOVE_TODO`, `TOGGLE_TODO_OPTIMISTIC`). Meanwhile, `handleToggle` does:
1. `TOGGLE_TODO_OPTIMISTIC` → `state.todos` changes → `loadSummary()` fires
2. `UPDATE_TODO` → `state.todos` changes → `loadSummary()` fires  
3. Explicit `await loadSummary()` call

This causes **triple** summary fetches for a single toggle. More critically, `handleCreate` calls `loadTodos()` which sets `state.todos`, triggering `loadSummary` from the effect, PLUS calls `loadSummary()` explicitly — doubling it.

**Fix:** Remove the `useEffect` dependency on `state.todos` and rely only on explicit `loadSummary()` calls already present in handlers:

```javascript
useEffect(() => {
  loadSummary()
}, [loadSummary])  // only on mount
```

---

### **BUG-5: Error interceptor logic is flawed for array-type `detail`** (LOW)

```javascript
const message =
  error.response?.data?.detail ||
  (Array.isArray(error.response?.data?.detail)
    ? error.response.data.detail.map((d) => d.msg).join(', ')
    : null) ||
  ...
```

The first check `error.response?.data?.detail` is truthy for **both** strings and arrays. If `detail` is an array (Pydantic validation errors), it's truthy and gets used directly — the `Array.isArray` branch is **never reached**.

**Fix:**
```javascript
const rawDetail = error.response?.data?.detail
const message =
  (Array.isArray(rawDetail)
    ? rawDetail.map((d) => d.msg).join(', ')
    : typeof rawDetail === 'string' ? rawDetail : null) ||
  error.message ||
  'An unexpected error occurred'
```

---

## 🔒 Security Issues

### **SEC-1: No input length limit on `todo_id` path parameter** (MEDIUM)

```python
async def get_todo(todo_id: str):
    doc = await collection.find_one({"_id": todo_id})
```

An attacker could send extremely long strings as `todo_id`. While MongoDB handles this gracefully, adding a `Path` constraint is cheap defense:

```python
from fastapi import Path

async def get_todo(todo_id: str = Path(..., max_length=36, pattern=r'^[0-9a-f\-]{36}$')):
```

### **SEC-2: CORS allows only localhost:5173** ✅

This is correct for development. Just ensure it's configurable via environment variable for production.

### **SEC-3: No rate limiting** (LOW)

No rate limiting on create/delete endpoints. Consider adding `slowapi` or similar for production.

### **SEC-4: Exception messages leak to client in route handlers** (LOW)

```python
detail=f"Failed to create todo: {str(exc)}"
```

The raw exception string could contain internal MongoDB details (connection strings, collection names). The global handler catches unhandled exceptions properly, but these explicit `HTTPException` raises bypass it.

**Fix:** Log the full error server-side; return generic messages to client.

---

## ⚡ Performance

### **PERF-1: No MongoDB indexes** (MEDIUM)

```python
cursor = collection.find(query).sort("created_at", -1)
```

Filtering by `is_completed`, `priority`, and sorting by `created_at` without indexes means full collection scans. Add indexes at startup:

```python
async def connect_db():
    global client
    client = AsyncIOMotorClient(MONGO_URI)
    await client.admin.command("ping")
    db = client[DB_NAME]
    await db["todos"].create_index([("created_at", -1)])
    await db["todos"].create_index("is_completed")
    await db["todos"].create_index("priority")
```

### **PERF-2: `to_list(length=None)` loads entire collection into memory** (MEDIUM)

```python
docs = await cursor.to_list(length=None)
```

No pagination. With thousands of todos, this will consume significant memory and slow responses.

**Fix:** Add `skip`/`limit` query parameters:
```python
@router.get("", response_model=TodoListResponse)
async def get_todos(
    ...,
    skip: int = Query(default=0, ge=0),
    limit: int = Query(default=50, ge=1, le=200),
):
    cursor = collection.find(query).sort("created_at", -1).skip(skip).limit(limit)
```

### **PERF-3: Toggle has a race condition** (LOW)

```python
doc = await collection.find_one({"_id": todo_id})
new_completed = not doc["is_completed"]
await collection.find_one_and_update(...)
```

Two concurrent toggle requests could both read the same state and apply the same flip. Use an atomic bitwise toggle or a conditional update:

```python
# Atomic approach using aggregation pipeline update (MongoDB 4.2+)
result = await collection.find_one_and_update(
    {"_id": todo_id},
    [{"$set": {
        "is_completed": {"$not": "$is_completed"},
        "updated_at": datetime.now(timezone.utc)
    }}],
    return_document=True,
)
```

### **PERF-4: Summary triggers excessive re-fetches** (see BUG-4 above)

Each user action causes 2-3 summary API calls due to the effect dependency.

---

## 🔗 API Contract Consistency

| Frontend Call | Backend Route | Match? |
|---|---|---|
| `GET /api/todos?status=...&priority=...` | `GET /api/todos` with Query params | ✅ |
| `GET /api/todos/summary` | `GET /api/todos/summary` | ✅ |
| `GET /api/todos/:id` | `GET /api/todos/{todo_id}` | ✅ |
| `POST /api/todos` (body) | `POST /api/todos` (body) | ✅ |
| `PUT /api/todos/:id` (body) | `PUT /api/todos/{todo_id}` (body) | ✅ |
| `PATCH /api/todos/:id/toggle` | `PATCH /api/todos/{todo_id}/toggle` | ✅ |
| `DELETE /api/todos/:id` | `DELETE /api/todos/{todo_id}` | ✅ |

**All endpoints match.** Base URL `http://localhost:8000