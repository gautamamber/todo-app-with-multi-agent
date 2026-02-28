import React, { useState, useEffect, useCallback, useReducer } from 'react'
import { fetchTodos, fetchSummary, createTodo, updateTodo, toggleTodo, deleteTodo } from './api/todos'
import TodoForm from './components/TodoForm'
import TodoList from './components/TodoList'

// ─── Reducer ───────────────────────────────────────────────────────────────────
const initialState = {
  todos: [],
  summary: { total: 0, active: 0, completed: 0 },
  statusFilter: 'all',
  priorityFilter: 'all',
  loading: true,
  summaryLoading: true,
  error: null,
}

function reducer(state, action) {
  switch (action.type) {
    case 'SET_LOADING':
      return { ...state, loading: action.payload }
    case 'SET_SUMMARY_LOADING':
      return { ...state, summaryLoading: action.payload }
    case 'SET_TODOS':
      return { ...state, todos: action.payload, loading: false, error: null }
    case 'SET_SUMMARY':
      return { ...state, summary: action.payload, summaryLoading: false }
    case 'SET_ERROR':
      return { ...state, error: action.payload, loading: false }
    case 'SET_STATUS_FILTER':
      return { ...state, statusFilter: action.payload }
    case 'SET_PRIORITY_FILTER':
      return { ...state, priorityFilter: action.payload }
    case 'ADD_TODO':
      return { ...state, todos: [action.payload, ...state.todos] }
    case 'UPDATE_TODO':
      return {
        ...state,
        todos: state.todos.map((t) => (t.id === action.payload.id ? action.payload : t)),
      }
    case 'REMOVE_TODO':
      return { ...state, todos: state.todos.filter((t) => t.id !== action.payload) }
    case 'TOGGLE_TODO_OPTIMISTIC':
      return {
        ...state,
        todos: state.todos.map((t) =>
          t.id === action.payload ? { ...t, is_completed: !t.is_completed } : t
        ),
      }
    default:
      return state
  }
}

// ─── Toast Component ───────────────────────────────────────────────────────────
function Toast({ toasts, removeToast }) {
  return (
    <div className="fixed top-4 right-4 z-50 flex flex-col gap-2 max-w-sm w-full">
      {toasts.map((toast) => (
        <div
          key={toast.id}
          className={`animate-fade-in flex items-start gap-3 px-4 py-3 rounded-xl shadow-2xl border backdrop-blur-sm cursor-pointer transition-all duration-300
            ${toast.type === 'error'
              ? 'bg-red-950/90 border-red-500/50 text-red-200'
              : toast.type === 'success'
              ? 'bg-emerald-950/90 border-emerald-500/50 text-emerald-200'
              : 'bg-slate-900/90 border-slate-600/50 text-slate-200'
            }`}
          onClick={() => removeToast(toast.id)}
        >
          <span className="text-lg shrink-0">
            {toast.type === 'error' ? '✕' : toast.type === 'success' ? '✓' : 'ℹ'}
          </span>
          <p className="text-sm font-medium leading-relaxed">{toast.message}</p>
        </div>
      ))}
    </div>
  )
}

// ─── App ───────────────────────────────────────────────────────────────────────
export default function App() {
  const [state, dispatch] = useReducer(reducer, initialState)
  const [toasts, setToasts] = useState([])
  const [showForm, setShowForm] = useState(false)

  const addToast = useCallback((message, type = 'info') => {
    const id = Date.now() + Math.random()
    setToasts((prev) => [...prev, { id, message, type }])
    setTimeout(() => {
      setToasts((prev) => prev.filter((t) => t.id !== id))
    }, 4000)
  }, [])

  const removeToast = useCallback((id) => {
    setToasts((prev) => prev.filter((t) => t.id !== id))
  }, [])

  // Load todos based on filters
  const loadTodos = useCallback(async () => {
    dispatch({ type: 'SET_LOADING', payload: true })
    try {
      const data = await fetchTodos({
        status: state.statusFilter,
        priority: state.priorityFilter,
      })
      dispatch({ type: 'SET_TODOS', payload: data.todos || [] })
    } catch (err) {
      dispatch({ type: 'SET_ERROR', payload: err.message })
      addToast(err.message, 'error')
    }
  }, [state.statusFilter, state.priorityFilter, addToast])

  // Load summary
  const loadSummary = useCallback(async () => {
    dispatch({ type: 'SET_SUMMARY_LOADING', payload: true })
    try {
      const data = await fetchSummary()
      dispatch({ type: 'SET_SUMMARY', payload: data })
    } catch (err) {
      dispatch({ type: 'SET_SUMMARY_LOADING', payload: false })
    }
  }, [])

  useEffect(() => {
    loadTodos()
  }, [loadTodos])

  useEffect(() => {
    loadSummary()
  }, [state.todos, loadSummary])

  // Create
  const handleCreate = useCallback(
    async (formData) => {
      try {
        const newTodo = await createTodo(formData)
        // Reload list to respect filters
        await loadTodos()
        await loadSummary()
        setShowForm(false)
        addToast('Task created successfully!', 'success')
        return true
      } catch (err) {
        addToast(err.message, 'error')
        return false
      }
    },
    [loadTodos, loadSummary, addToast]
  )

  // Update
  const handleUpdate = useCallback(
    async (todoId, formData) => {
      try {
        const updated = await updateTodo(todoId, formData)
        dispatch({ type: 'UPDATE_TODO', payload: updated })
        await loadSummary()
        addToast('Task updated successfully!', 'success')
        return true
      } catch (err) {
        addToast(err.message, 'error')
        return false
      }
    },
    [loadSummary, addToast]
  )

  // Toggle
  const handleToggle = useCallback(
    async (todoId) => {
      // Optimistic update
      dispatch({ type: 'TOGGLE_TODO_OPTIMISTIC', payload: todoId })
      try {
        const updated = await toggleTodo(todoId)
        dispatch({ type: 'UPDATE_TODO', payload: updated })
        await loadSummary()
      } catch (err) {
        // Rollback
        dispatch({ type: 'TOGGLE_TODO_OPTIMISTIC', payload: todoId })
        addToast(err.message, 'error')
      }
    },
    [loadSummary, addToast]
  )

  // Delete
  const handleDelete = useCallback(
    async (todoId) => {
      try {
        await deleteTodo(todoId)
        dispatch({ type: 'REMOVE_TODO', payload: todoId })
        await loadSummary()
        addToast('Task deleted.', 'success')
      } catch (err) {
        addToast(err.message, 'error')
      }
    },
    [loadSummary, addToast]
  )

  const handleStatusFilter = (filter) => {
    dispatch({ type: 'SET_STATUS_FILTER', payload: filter })
  }

  const handlePriorityFilter = (filter) => {
    dispatch({ type: 'SET_PRIORITY_FILTER', payload: filter })
  }

  return (
    <div className="min-h-screen">
      {/* Toast Notifications */}
      <Toast toasts={toasts} removeToast={removeToast} />

      {/* Header */}
      <header className="sticky top-0 z-30 bg-slate-900/80 backdrop-blur-xl border-b border-white/10 shadow-2xl">
        <div className="max-w-4xl mx-auto px-4 sm:px-6 py-4 flex items-center justify-between">
          <div className="flex items-center gap-3">
            <div className="w-9 h-9 rounded-xl bg-gradient-to-br from-violet-500 to-purple-600 flex items-center justify-center shadow-lg">
              <span className="text-white text-lg">✓</span>
            </div>
            <div>
              <h1 className="text-xl font-bold text-white tracking-tight">TODO App</h1>
              <p className="text-xs text-slate-400 hidden sm:block">Stay organized, stay productive</p>
            </div>
          </div>
          <button
            onClick={() => setShowForm((v) => !v)}
            className="flex items-center gap-2 px-4 py-2.5 rounded-xl bg-gradient-to-r from-violet-600 to-purple-600 hover:from-violet-500 hover:to-purple-500 text-white font-semibold text-sm shadow-lg shadow-violet-900/40 transition-all duration-200 active:scale-95"
          >
            <span className="text-lg leading-none">{showForm ? '−' : '+'}</span>
            <span className="hidden sm:inline">{showForm ? 'Close' : 'New Task'}</span>
          </button>
        </div>
      </header>

      {/* Main Content */}
      <main className="max-w-4xl mx-auto px-4 sm:px-6 py-8 space-y-6">
        {/* Summary Dashboard */}
        <SummaryDashboard summary={state.summary} loading={state.summaryLoading} />

        {/* Create Form */}
        {showForm && (
          <div className="animate-fade-in">
            <TodoForm onSubmit={handleCreate} onCancel={() => setShowForm(false)} />
          </div>
        )}

        {/* Filters */}
        <FilterBar
          statusFilter={state.statusFilter}
          priorityFilter={state.priorityFilter}
          onStatusChange={handleStatusFilter}
          onPriorityChange={handlePriorityFilter}
        />

        {/* Todo List */}
        <TodoList
          todos={state.todos}
          loading={state.loading}
          onToggle={handleToggle}
          onUpdate={handleUpdate}
          onDelete={handleDelete}
          statusFilter={state.statusFilter}
          priorityFilter={state.priorityFilter}
        />
      </main>
    </div>
  )
}

// ─── Summary Dashboard ──────────────────────────────────────────────────────────
function SummaryDashboard({ summary, loading }) {
  const cards = [
    {
      label: 'Total',
      value: summary.total,
      icon: '📋',
      gradient: 'from-slate-800 to-slate-700',
      border: 'border-slate-600/40',
      text: 'text-slate-100',
      sub: 'text-slate-400',
      ring: 'ring-slate-600/30',
    },
    {
      label: 'Active',
      value: summary.active,
      icon: '⚡',
      gradient: 'from-violet-900 to-purple-900',
      border: 'border-violet-500/40',
      text: 'text-violet-100',
      sub: 'text-violet-400',
      ring: 'ring-violet-500/30',
    },
    {
      label: 'Completed',
      value: summary.completed,
      icon: '✅',
      gradient: 'from-emerald-900 to-teal-900',
      border: 'border-emerald-500/40',
      text: 'text-emerald-100',
      sub: 'text-emerald-400',
      ring: 'ring-emerald-500/30',
    },
  ]

  return (
    <div className="grid grid-cols-3 gap-3 sm:gap-4">
      {cards.map((card) => (
        <div
          key={card.label}
          className={`relative overflow-hidden rounded-2xl bg-gradient-to-br ${card.gradient} border ${card.border} ring-1 ${card.ring} p-4 sm:p-5 shadow-xl`}
        >
          <div className="flex items-start justify-between">
            <div>
              <p className={`text-xs font-semibold uppercase tracking-wider ${card.sub}`}>
                {card.label}
              </p>
              {loading ? (
                <div className="mt-2 h-8 w-12 bg-white/10 rounded-lg animate-pulse" />
              ) : (
                <p className={`mt-1 text-3xl font-bold ${card.text}`}>{card.value}</p>
              )}
            </div>
            <span className="text-2xl">{card.icon}</span>
          </div>
          {/* Decorative blob */}
          <div className="absolute -bottom-4 -right-4 w-20 h-20 rounded-full bg-white/5" />
        </div>
      ))}
    </div>
  )
}

// ─── Filter Bar ─────────────────────────────────────────────────────────────────
function FilterBar({ statusFilter, priorityFilter, onStatusChange, onPriorityChange }) {
  const statusOptions = ['all', 'active', 'completed']
  const priorityOptions = ['all', 'low', 'medium', 'high']

  const priorityColors = {
    all: 'from-slate-600 to-slate-500',
    low: 'from-emerald-600 to-green-500',
    medium: 'from-amber-600 to-yellow-500',
    high: 'from-red-600 to-rose-500',
  }

  return (
    <div className="bg-slate-900/60 backdrop-blur-sm border border-white/10 rounded-2xl p-4 shadow-xl space-y-3">
      {/* Status Filter */}
      <div className="flex items-center gap-3">
        <span className="text-xs font-semibold text-slate-400 uppercase tracking-wider w-16 shrink-0">
          Status
        </span>
        <div className="flex gap-2 flex-wrap">
          {statusOptions.map((opt) => (
            <button
              key={opt}
              onClick={() => onStatusChange(opt)}
              className={`px-3.5 py-1.5 rounded-lg text-sm font-medium capitalize transition-all duration-200 ${
                statusFilter === opt
                  ? 'bg-violet-600 text-white shadow-lg shadow-violet-900/50'
                  : 'bg-white/5 text-slate-400 hover:bg-white/10 hover:text-slate-200'
              }`}
            >
              {opt}
            </button>
          ))}
        </div>
      </div>

      {/* Priority Filter */}
      <div className="flex items-center gap-3">
        <span className="text-xs font-semibold text-slate-400 uppercase tracking-wider w-16 shrink-0">
          Priority
        </span>
        <div className="flex gap-2 flex-wrap">
          {priorityOptions.map((opt) => (
            <button
              key={opt}
              onClick={() => onPriorityChange(opt)}
              className={`px-3.5 py-1.5 rounded-lg text-sm font-medium capitalize transition-all duration-200 ${
                priorityFilter === opt
                  ? `bg-gradient-to-r ${priorityColors[opt]} text-white shadow-lg`
                  : 'bg-white/5 text-slate-400 hover:bg-white/10 hover:text-slate-200'
              }`}
            >
              {opt}
            </button>
          ))}
        </div>
      </div>
    </div>
  )
}