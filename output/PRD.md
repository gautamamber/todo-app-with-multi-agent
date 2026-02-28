

# Product Requirement Document (PRD)

## TODO Application — Full-Featured Task Management App

---

**Version:** 1.0
**Last Updated:** 2025-01-15
**Author:** Senior Product Manager
**Status:** Ready for Development

---

## Table of Contents

1. [Project Overview](#1-project-overview)
2. [Goals & Success Metrics](#2-goals--success-metrics)
3. [User Personas](#3-user-personas)
4. [User Stories](#4-user-stories)
5. [Functional Requirements](#5-functional-requirements)
6. [API Endpoints](#6-api-endpoints)
7. [Database Schema](#7-database-schema)
8. [Frontend Components](#8-frontend-components)
9. [Non-Functional Requirements](#9-non-functional-requirements)
10. [Out of Scope](#10-out-of-scope)

---

## 1. Project Overview

### What We Are Building

A full-featured, single-user TODO application that enables users to create, manage, organize, and track tasks through an intuitive web interface. The application provides CRUD operations on todos, filtering by status and priority, and a real-time summary dashboard of task counts.

### Why We Are Building It

Users need a lightweight, fast, and self-hosted task management tool that runs entirely on their local machine without dependency on third-party SaaS platforms. This application provides a clean, responsive UI backed by a performant async API and a local MongoDB database.

### Tech Stack

| Layer | Technology |
|-------|-----------|
| **Backend Framework** | Python FastAPI |
| **Frontend Framework** | React JS (v18+) with Vite |
| **CSS Framework** | Tailwind CSS (v3+) |
| **Database** | MongoDB (local instance) |
| **DB Connection String** | `mongodb://localhost:27017` |
| **DB Name** | `todo_app` |
| **Async DB Driver** | Motor (v3+) |
| **State Management** | React Context API + useReducer |
| **HTTP Client** | Axios |

---

## 2. Goals & Success Metrics

### Primary Goals

| # | Goal | Description |
|---|------|-------------|
| G1 | Full CRUD functionality | Users can create, read, update, and delete todos without errors |
| G2 | Filtering & organization | Users can filter todos by status and priority simultaneously |
| G3 | Real-time summary | Users always see an accurate count of total, active, and completed tasks |
| G4 | Sub-200ms API response | All API calls return within 200ms on local network |
| G5 | Responsive UI | Application is fully usable on screens from 375px to 1920px wide |

### Success Metrics

| Metric | Target |
|--------|--------|
| API response time (p95) | < 200ms |
| Frontend initial load time | < 2 seconds |
| Zero data loss on CRUD operations | 100% consistency |
| UI renders correctly on Chrome, Firefox, Safari, Edge | Full cross-browser support |
| All API endpoints return proper HTTP status codes | 100% REST compliance |

---

## 3. User Personas

### Persona 1: Individual Task Manager — "Alex"

| Attribute | Detail |
|-----------|--------|
| **Age** | 25–45 |
| **Role** | Developer, student, or freelancer |
| **Tech Comfort** | High |
| **Goal** | Quickly capture and organize daily tasks |
| **Pain Point** | Existing tools are bloated, require sign-up, or send data to the cloud |
| **Usage Pattern** | Opens the app multiple times daily; creates 5–20 tasks per day; completes tasks throughout the day |

### Persona 2: Project-Oriented Planner — "Jordan"

| Attribute | Detail |
|-----------|--------|
| **Age** | 30–50 |
| **Role** | Team lead or project coordinator |
| **Tech Comfort** | Medium-High |
| **Goal** | Track priority tasks with due dates and filter by urgency |
| **Pain Point** | Needs priority-based filtering and due-date visibility at a glance |
| **Usage Pattern** | Reviews tasks each morning; uses priority filters extensively; checks completed tasks weekly |

---

## 4. User Stories

### Core CRUD

| ID | User Story | Acceptance Criteria | Priority |
|----|-----------|---------------------|----------|
| US-01 | As a user, I want to create a new todo with a title, description, priority, and due date so that I can capture a task. | - Title is required (1–150 chars). Description is optional (0–1000 chars). Priority must be one of `low`, `medium`, `high`. Due date is optional and must be a valid future or today date. - On success, the new todo appears at the top of the list. | P0 |
| US-02 | As a user, I want to view all my todos in a list so that I can see everything I need to do. | - All todos load on initial page load. Each todo displays title, priority badge, due date, and completion status. - Empty state shown when no todos exist. | P0 |
| US-03 | As a user, I want to mark a todo as complete or incomplete by toggling a checkbox so that I can track progress. | - Single click toggles status. UI updates immediately (optimistic update). Database is updated via API. | P0 |
| US-04 | As a user, I want to edit an existing todo's title, description, priority, and due date so that I can correct or update tasks. | - Clicking edit opens an inline form or modal pre-filled with current values. Same validations as create apply. On save, the list reflects the update. | P0 |
| US-05 | As a user, I want to delete a todo so that I can remove tasks I no longer need. | - Clicking delete shows a confirmation dialog. On confirm, the todo is removed from both the UI and database. | P0 |

### Filtering

| ID | User Story | Acceptance Criteria | Priority |
|----|-----------|---------------------|----------|
| US-06 | As a user, I want to filter todos by status (All / Active / Completed) so that I can focus on relevant tasks. | - Three filter buttons/tabs: All, Active, Completed. `All` shows every todo. `Active` shows only `is_completed: false`. `Completed` shows only `is_completed: true`. Active filter is visually highlighted. | P0 |
| US-07 | As a user, I want to filter todos by priority (All / Low / Medium / High) so that I can see urgent tasks first. | - Four filter options: All, Low, Medium, High. Filters work in combination with status filters (AND logic). | P0 |

### Summary

| ID | User Story | Acceptance Criteria | Priority |
|----|-----------|---------------------|----------|
| US-08 | As a user, I want to see a summary showing total, active, and completed todo counts so that I have a quick overview. | - Summary section displays three counts. Counts update in real-time as todos are added, deleted, toggled, or filtered. | P0 |

---

## 5. Functional Requirements

### 5.1 Backend (Python FastAPI + Motor)

| ID | Requirement | Details |
|----|------------|---------|
| BE-01 | **FastAPI Application Setup** | Single `main.py` entry point. CORS middleware enabled for `http://localhost:5173` (Vite default). Lifespan event handler to initialize and close Motor client. |
| BE-02 | **Motor MongoDB Connection** | Async connection using `motor.motor_asyncio.AsyncIOMotorClient`. Connection string: `mongodb://localhost:27017`. Database: `todo_app`. Collection: `todos`. |
| BE-03 | **Create Todo Endpoint** | `POST /api/todos` — Accepts title, description, priority, due_date. Auto-generates `id`, `created_at`, `updated_at`, `is_completed: false`. |
| BE-04 | **Get All Todos Endpoint** | `GET /api/todos` — Returns all todos. Supports optional query params: `status` (all/active/completed), `priority` (all/low/medium/high). Sorted by `created_at` descending (newest first). |
| BE-05 | **Get Single Todo Endpoint** | `GET /api/todos/{todo_id}` — Returns a single todo by its ID. |
| BE-06 | **Update Todo Endpoint** | `PUT /api/todos/{todo_id}` — Accepts partial or full update payload. Updates `updated_at` automatically. |
| BE-07 | **Toggle Todo Completion** | `PATCH /api/todos/{todo_id}/toggle` — Toggles `is_completed` between `true` and `false`. Updates `updated_at`. |
| BE-08 | **Delete Todo Endpoint** | `DELETE /api/todos/{todo_id}` — Permanently removes the todo. |
| BE-09 | **Get Summary Endpoint** | `GET /api/todos/summary` — Returns `{ total, active, completed }` counts. |
| BE-10 | **Input Validation** | Use Pydantic models for all request/response schemas. Return 422 for validation errors with descriptive messages. |
| BE-11 | **Error Handling** | Return 404 for non-existent todo IDs. Return 400 for malformed requests. Return 500 with generic message for server errors. Global exception handler. |
| BE-12 | **ID Strategy** | Use Python `uuid4()` to generate string-based IDs stored as `_id` in MongoDB (not ObjectId). This simplifies frontend handling. |

### 5.2 Frontend (React JS + Tailwind CSS)

| ID | Requirement | Details |
|----|------------|---------|
| FE-01 | **App Shell** | Fixed header with app title "TODO App". Main content area centered with max-width 800px. Responsive padding. |
| FE-02 | **Todo Creation Form** | Inline form at the top of the page. Fields: Title (text input, required), Description (textarea, optional), Priority (dropdown: Low/Medium/High, default: Medium), Due Date (date picker, optional). Submit button with loading state. Form resets after successful creation. |
| FE-03 | **Todo List** | Renders filtered list of todos. Each todo is a card showing: checkbox (toggle completion), title (strikethrough if completed), priority badge (color-coded), due date (with overdue indicator in red), edit button, delete button. Empty state illustration/message when no todos match filters. |
| FE-04 | **Todo Edit** | Clicking edit on a todo opens an edit modal/inline form pre-populated with the todo's current data. Save and Cancel buttons. Same validations as creation form. |
| FE-05 | **Delete Confirmation** | Clicking delete triggers a confirmation modal: "Are you sure you want to delete this todo?" with Confirm and Cancel buttons. |
| FE-06 | **Status Filter Bar** | Three buttons: All, Active, Completed. Visually indicates active filter (e.g., solid background vs outline). Default: All. |
| FE-07 | **Priority Filter Bar** | Four buttons/pills: All, Low, Medium, High. Works in combination with status filter. Default: All. |
| FE-08 | **Summary Dashboard** | Displays three stat cards/badges: Total (count), Active (count), Completed (count). Always visible at the top or near the filter bar. Updates reactively. |
| FE-09 | **Loading States** | Skeleton loaders or spinners during initial data fetch and API calls. |
| FE-10 | **Error Handling** | Toast notifications for API errors. Inline validation messages on form fields. |
| FE-11 | **Optimistic Updates** | Toggle completion updates UI immediately, rolls back on API failure. |
| FE-12 | **Priority Color Coding** | Low: `bg-green-100 text-green-800`. Medium: `bg-yellow-100 text-yellow-800`. High: `bg-red-100 text-red-800`. |
| FE-13 | **Overdue Indicator** | If `due_date` is in the past and todo is not completed, show due date in red with "Overdue" label. |

---

## 6. API Endpoints

### Base URL: `http://localhost:8000`

---

### 6.1 `POST /api/todos` — Create a New Todo

**Description:** Creates a new todo item.

**Request:**

```http
POST /api/todos
Content-Type: application/json
```

**Request Body:**

```json
{
  "title": "Buy groceries",
  "description": "Milk, eggs, bread, and butter from the store",
  "priority": "high",
  "due_date": "2025-01-20"
}
```

**Request Body Schema:**

| Field | Type | Required | Constraints |
|-------|------|----------|-------------|
| `title` | `string` | Yes | Min 1 char, Max 150 chars, trimmed |
| `description` | `string` | No | Max 1000 chars, defaults to `""` |
| `priority` | `string` | Yes | Enum: `"low"`, `"medium"`, `"high"` |
| `due_date` | `string \| null` | No | ISO 8601 date format `YYYY-MM-DD`, defaults to `null` |

**Response — `201 Created`:**

```json
{
  "id": "a1b2c3d4-e5f6-7890-abcd-ef1234567890",
  "title": "Buy groceries",
  "description": "Milk, eggs, bread, and butter from the store",
  "priority": "high",
  "due_date": "2025-01-20",
  "is_completed": false,
  "created_at": "2025-01-15T10:30:00.000Z",
  "updated_at": "2025-01-15T10:30:00.000Z"
}
```

**Error Responses:**

| Status | Condition | Body |
|--------|-----------|------|
| `422` | Validation error (e.g., missing title, invalid priority) | `{ "detail": [{ "loc": ["body", "title"], "msg": "field required", "type": "value_error.missing" }] }` |

---

### 6.2 `GET /api/todos` — Get All Todos (with optional filters)

**Description:** Retrieves all todos, optionally filtered by status and/or priority.

**Request:**

```http
GET /api/todos?status=active&priority=high
```

**Query Parameters:**

| Parameter | Type | Required | Default | Valid Values |
|-----------|------|----------|---------|-------------|
| `status` | `string` | No | `"all"` | `"all"`, `"active"`, `"completed"` |
| `priority` | `string` | No | `"all"` | `"all"`, `"low"`, `"medium"`, `"high"` |

**Response — `200 OK`:**

```json
{
  "todos": [
    {
      "id": "a1b2c3d4-e5f6-7890-abcd-ef1234567890",
      "title": "Buy groceries",
      "description": "Milk, eggs, bread, and butter from the store",
      "priority": "high",
      "due_date": "2025-01-20",
      "is_completed": false,
      "created_at": "2025-01-15T10:30:00.000Z",
      "updated_at": "2025-01-15T10:30:00.000Z"
    },
    {
      "id": "b2c3d4e5-f6a7-8901-bcde-f12345678901",
      "title": "Read a book",
      "description": "",
      "priority": "low",
      "due_date": null,
      "is_completed": true,
      "created_at": "2025-01-14T08:00:00.000Z",
      "updated_at": "2025-01-15T09:00:00.000Z"
    }
  ],
  "count": 2
}
```

---

### 6.3 `GET /api/todos/summary` — Get Summary Counts

**Description:** Returns aggregate counts of todos by status.

> **⚠️ Important Route Ordering:** This endpoint MUST be registered BEFORE `GET /api/todos/{todo_id}` in the FastAPI router to avoid `"summary"` being interpreted as a `todo_id`.

**Request:**

```http
GET /api/todos/summary
```

**Response — `200 OK`:**

```json
{
  "total": 15,
  "active": 10,
  "completed": 5
}
```

---

### 6.4 `GET /api/todos/{todo_id}` — Get a Single Todo

**Description:** Retrieves a single todo by its ID.

**Request:**

```http
GET /api/todos/a1b2c3d4-e5f6-7890-abcd-ef1234567890
```

**Path Parameters:**

| Parameter | Type | Description |
|-----------|------|-------------|
| `todo_id` | `string (UUID)` | The unique ID of the todo |

**Response — `200 OK`:**

```json
{
  "id": "a1b2c3d4-e5f6-7890-abcd-ef1234567890",
  "title": "Buy groceries",
  "description": "Milk, eggs, bread, and butter from the store",
  "priority": "high",
  "due_date": "2025-01-20",
  "is_completed": false,
  "created_at": "2025-01-15T10:30:00.000Z",
  "updated_at": "2025-01-15T10:30:00.000Z"
}
```

**Error Responses:**

| Status | Condition | Body |
|--------|-----------|------|
| `404` | Todo with given ID not found | `{ "detail": "Todo not found" }` |

---

### 6.5 `PUT /api/todos/{todo_id}` — Update a Todo

**Description:** Updates one or more fields of an existing todo.

**Request:**

```http
PUT /api/todos/a1b2c3d4-e5f6-7890-abcd-ef1234567890
Content-Type: application/json
```

**Request Body (all fields optional, at least one required):**

```json
{
  "title": "Buy groceries and snacks",
  "description": "Milk, eggs, bread, butter, and chips",
  "priority": "medium",
  "due_date": "2025-01-22"
}
```

**Request Body Schema:**

| Field | Type | Required | Constraints |
|-------|------|----------|-------------|
| `title` | `string` | No | Min 1 char, Max 150 chars |
| `description` | `string` | No | Max 1000 chars |
| `priority` | `string` | No | Enum: `"low"`, `"medium"`, `"high"` |
| `due_date` | `string \| null` | No | ISO 8601 date `YYYY-MM-DD` or `null` to clear |

**Response — `200 OK`:**

```json
{
  "id": "a1b2c3d4-e5f6-7890-abcd-ef1234567890",
  "title": "Buy groceries and snacks",
  "description": "Milk, eggs, bread, butter, and chips",
  "priority": "medium",
  "due_date": "2025-01-22",
  "is_completed": false,
  "created_at": "2025-01-15T10:30:00.000Z",
  "updated_at": "2025-01-15T14:45:00.000Z"
}
```

**Error Responses:**

| Status | Condition | Body |
|--------|-----------|------|
| `404` | Todo not found | `{ "detail": "Todo not found" }` |
| `422` | Validation error | Standard Pydantic error response |

---