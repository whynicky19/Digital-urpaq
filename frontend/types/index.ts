export type UserRole = 'guest' | 'student' | 'teacher' | 'admin'
export type CircleDirection = 'technical' | 'creative' | 'sports' | 'science' | 'languages' | 'art' | 'music' | 'other'
export type CircleStatus = 'open' | 'closed' | 'paused'
export type ApplicationStatus = 'new' | 'pending' | 'approved' | 'rejected'
export type ContentType = 'text' | 'link' | 'file' | 'homework'
export type NewsType = 'news' | 'banner' | 'announcement'

export interface User {
  id: number
  full_name: string
  email: string
  phone?: string
  age?: number
  role: UserRole
  avatar?: string
  is_active: boolean
  circles?: Circle[]
  created_at: string
}

export interface ScheduleItem {
  day: string
  time: string
}

export interface Circle {
  id: number
  name: string
  description?: string
  direction: CircleDirection
  age_min?: number
  age_max?: number
  teacher_id?: number
  teacher?: Pick<User, 'id' | 'full_name' | 'role'>
  schedule?: ScheduleItem[] | string
  room?: string
  total_slots: number
  enrolled_count: number
  status: CircleStatus
  image_url?: string
  is_active: boolean
  created_at: string
}

export interface Application {
  id: number
  user_id: number
  circle_id: number
  student_name: string
  student_age: number
  contact_phone?: string
  contact_email?: string
  comment?: string
  status: ApplicationStatus
  admin_comment?: string
  circle?: Circle
  user?: User
  created_at: string
  updated_at: string
}

export interface Content {
  id: number
  title: string
  description?: string
  content?: string
  type: ContentType
  file_url?: string
  url?: string
  circle_id?: number
  circle?: Circle
  author_id?: number
  is_public?: boolean
  created_at: string
}

export interface News {
  id: number
  title: string
  content: string
  excerpt?: string
  type: NewsType
  image_url?: string
  is_pinned: boolean
  is_published?: boolean
  published_at: string
  created_at: string
}

export interface TokenResponse {
  access_token: string
  refresh_token: string
  token_type: string
  user: User
}

export interface PaginatedResponse<T> {
  items: T[]
  total: number
  page?: number
  size?: number
  pages?: number
}

export interface ApiError {
  detail: string | { msg: string; type: string }[]
}

export interface RegisterForm {
  full_name: string
  email: string
  phone?: string
  age?: number
  password: string
}

export interface LoginForm {
  email: string
  password: string
}

export interface CircleForm {
  name: string
  description?: string
  direction: CircleDirection
  age_min?: number
  age_max?: number
  teacher_id?: number
  schedule?: ScheduleItem[]
  room?: string
  total_slots: number
  status: CircleStatus
}

export interface ApplicationForm {
  circle_id: number
  student_name: string
  student_age: number
  contact_phone?: string
  contact_email?: string
  comment?: string
}
