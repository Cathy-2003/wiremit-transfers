export type Customer = { id: number; fullName: string }
export type Recipient = { id: number; fullName: string; phone: string | null }
export type Transfer = {
  id: number
  customerId: number
  recipientId: number
  amount: string
  fee: string
  total: string
  status: 'PENDING' | 'PAID' | 'FAILED' | 'CANCELLED'
  createdAt: string
}
export type Summary = { totalTransferred: string; totalFees: string; transferCount: number }

async function req<T>(path: string, init?: RequestInit): Promise<T> {
  const r = await fetch('/api' + path, {
    headers: { 'Content-Type': 'application/json' },
    ...init,
  })
  const data = await r.json().catch(() => null)
  if (!r.ok) throw new Error(typeof data?.detail === 'string' ? data.detail : `Request failed (${r.status})`)
  return data as T
}

export const api = {
  customers: () => req<Customer[]>('/customers'),
  recipients: (id: number) => req<Recipient[]>(`/customers/${id}/recipients`),
  summary: (id: number) => req<Summary>(`/customers/${id}/summary`),
  transfers: (id: number, status: string) =>
    req<Transfer[]>(`/customers/${id}/transfers${status ? `?status=${status}` : ''}`),
  create: (customerId: number, recipientId: number, amount: string) =>
    req<Transfer>('/transfers', {
      method: 'POST',
      body: JSON.stringify({ customerId, recipientId, amount }),
    }),
  cancel: (id: number) => req<Transfer>(`/transfers/${id}/cancel`, { method: 'PATCH' }),
}

export const money = (v: string | number) =>
  '$' + Number(v).toLocaleString('en-US', { minimumFractionDigits: 2, maximumFractionDigits: 2 })