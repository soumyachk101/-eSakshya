// Typed fetch wrapper for the Prahari backend. See 05-API-SPEC.md §1 for the error envelope.

const API_BASE: string = import.meta.env.VITE_API_BASE ?? 'http://localhost:8000'

export interface ApiErrorBody {
  error: {
    code: string
    message: string
    field?: string
  }
}

export class ApiError extends Error {
  code: string
  field?: string

  constructor(body: ApiErrorBody) {
    super(body.error.message)
    this.name = 'ApiError'
    this.code = body.error.code
    this.field = body.error.field
  }
}

export async function apiFetch<T>(path: string, init?: RequestInit): Promise<T> {
  const headers = new Headers(init?.headers)
  if (!headers.has('Content-Type')) headers.set('Content-Type', 'application/json')

  const res = await fetch(`${API_BASE}${path}`, { ...init, headers })

  if (!res.ok) {
    const body = (await res.json()) as ApiErrorBody
    throw new ApiError(body)
  }

  return (await res.json()) as T
}
