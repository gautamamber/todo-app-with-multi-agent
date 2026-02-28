import axios from 'axios'

const api = axios.create({
  baseURL: 'http://localhost:8000/api',
  headers: {
    'Content-Type': 'application/json',
  },
  timeout: 10000,
})

// Response interceptor for error handling
api.interceptors.response.use(
  (response) => response,
  (error) => {
    const message =
      error.response?.data?.detail ||
      (Array.isArray(error.response?.data?.detail)
        ? error.response.data.detail.map((d) => d.msg).join(', ')
        : null) ||
      error.message ||
      'An unexpected error occurred'
    return Promise.reject(new Error(typeof message === 'string' ? message : JSON.stringify(message)))
  }
)

export const fetchTodos = async ({ status = 'all', priority = 'all' } = {}) => {
  const params = {}
  if (status && status !== 'all') params.status = status
  if (priority && priority !== 'all') params.priority = priority
  const response = await api.get('/todos', { params })
  return response.data
}

export const fetchSummary = async () => {
  const response = await api.get('/todos/summary')
  return response.data
}

export const fetchTodoById = async (todoId) => {
  const response = await api.get(`/todos/${todoId}`)
  return response.data
}

export const createTodo = async (todoData) => {
  const response = await api.post('/todos', todoData)
  return response.data
}

export const updateTodo = async (todoId, todoData) => {
  const response = await api.put(`/todos/${todoId}`, todoData)
  return response.data
}

export const toggleTodo = async (todoId) => {
  const response = await api.patch(`/todos/${todoId}/toggle`)
  return response.data
}

export const deleteTodo = async (todoId) => {
  const response = await api.delete(`/todos/${todoId}`)
  return response.data
}

export default api