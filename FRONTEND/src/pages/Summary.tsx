import { useEffect, useState } from 'react'
import { Link } from 'react-router-dom'
import { api, money } from '../api'
import type { Summary as S } from '../api'
import { useCustomer } from '../context'

export default function Summary() {
  const { customer } = useCustomer()
  const [data, setData] = useState<S | null>(null)
  const [error, setError] = useState('')

  useEffect(() => {
    if (!customer) return
    api.summary(customer.id).then(setData).catch((e) => setError(e.message))
  }, [customer])

  if (!customer)
    return <p>Please <Link className="text-blue-700 underline" to="/customers">select a customer</Link> first.</p>

  const month = new Date().toLocaleString('en-US', { month: 'long', year: 'numeric' })
  const cards: [string, string][] = data
    ? [
        ['Total transferred', money(data.totalTransferred)],
        ['Total fees', money(data.totalFees)],
        ['Transfers', String(data.transferCount)],
      ]
    : []

  return (
    <div className="rounded-lg bg-white p-5 shadow">
      <h1 className="text-2xl font-bold">Monthly Summary</h1>
      <p className="mb-4 text-sm text-slate-500">
        {month}. Counts PAID and PENDING transfers only. This is not an account balance.
      </p>
      {error && <p className="text-red-600">{error}</p>}
      <div className="grid gap-3 sm:grid-cols-3">
        {cards.map(([label, value]) => (
          <div key={label} className="rounded border bg-slate-50 p-4">
            <div className="text-sm text-slate-500">{label}</div>
            <div className="text-2xl font-bold">{value}</div>
          </div>
        ))}
      </div>
    </div>
  )
}