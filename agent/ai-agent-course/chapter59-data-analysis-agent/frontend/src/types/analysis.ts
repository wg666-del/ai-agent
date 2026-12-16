export interface MetricItem {
  name: string
  value: number
  unit: string
}

export interface SalesRow {
  branch: string
  department: string
  employee_id: string
  month: string
  sales: number
  orders: number
}

export interface ChartSeries {
  name: string
  data: number[]
}

export interface ChartData {
  type: 'line'
  title: string
  x_axis: string[]
  series: ChartSeries[]
}

export interface AnalysisResponse {
  question: string
  scope_description: string
  metrics: MetricItem[]
  chart: ChartData
  rows: SalesRow[]
  report: string
  workflow: string[]
}

export interface DemoUser {
  user_id: string
  role: string
  branch: string | null
  department: string | null
}