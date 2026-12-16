import axios from 'axios'

import type {
  AnalysisResponse,
  DemoUser,
} from '../types/analysis'

const api = axios.create({
  baseURL: import.meta.env.VITE_API_BASE_URL,
  timeout: 120_000,
})

export async function fetchDemoUsers(): Promise<DemoUser[]> {
  const response = await api.get<DemoUser[]>('/auth/demo-users')
  return response.data
}

export async function runAnalysis(
  question: string,
  demoUserId: string,
): Promise<AnalysisResponse> {
  const response = await api.post<AnalysisResponse>(
    '/analysis',
    { question },
    {
      headers: {
        // 仅为本地演示身份切换。
        // 生产环境应使用真实认证机制。
        'X-Demo-User': demoUserId,
      },
    },
  )

  return response.data
}