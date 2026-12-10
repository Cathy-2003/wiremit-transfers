import { useCallback, useEffect, useState } from 'react'
import { api, money } from '../api'
import type { Transfer } from '../api'
import { useCustomer } from '../context'

const badge: Record<string, string> = {
  PAID: 'bg-green-100 text-green-800',
  PENDING: 'bg-yellow-100 text-yellow-800',
  CANCELLED: 'bg-red-100 text-red-800',
  FAILED: 'bg-slate-200 text-slate-700',
}

export default function History({
  refreshKey,
  onChange,
}: {
  refreshKey: number
  onChange: () => void
}) {
  const { customer } = useCustomer()
  const [status, setStatus] = useState('')
  const [rows, setRows] = useState<Transfer[]>([])
  const [error, setError] = useState('')

  const load = useCallback(() => {
    if (!customer) return
    api.transfers(customer.id, status).then(setRows).catch((e) => setError(e.message))
  }, [customer, status, refreshKey])

  useEffect(load, [load])

  async function cancel(id: number) {
    setError('')
    try {
      await api.cancel(id)
    } catch (e) {
      setError((e as Error).message)
    }
    onChange() // reloads this table and the summary
  }

  return (
    <section className="rounded-lg bg-white p-5 shadow">
      <h2 className="mb-3 text-xl font-bold">Transfer History</h2>
      <select
        value={status}
        onChange={(e) => setStatus(e.target.value)}
        className="mb-4 rounded border p-2"
      >
        <option value="">All statuses</option>
        {['PENDING', 'PAID', 'FAILED', 'CANCELLED'].map((s) => (
          <option key={s}>{s}</option>
        ))}
      </select>

      {error && <p className="mb-3 rounded bg-red-50 p-2 text-sm text-red-700">{error}</p>}

      <div className="overflow-x-auto">
        <table className="w-full text-left text-sm">
          <thead className="bg-slate-100">
            <tr>
              <th className="p-2">Date</th>
              <th className="p-2">Amount</th>
              <th className="p-2">Fee</th>
              <th className="p-2">Total</th>
              <th className="p-2">Status</th>
              <th className="p-2">Action</th>
            </tr>
          </thead>
          <tbody>
            {rows.map((t) => (
              <tr key={t.id} className="border-t">
                <td className="p-2">{new Date(t.createdAt).toLocaleString()}</td>
                <td className="p-2">{money(t.amount)}</td>
                <td className="p-2">{money(t.fee)}</td>
                <td className="p-2">{money(t.total)}</td>
                <td className="p-2">
                  <span className={'rounded px-2 py-0.5 text-xs font-semibold ' + badge[t.status]}>
                    {t.status}
                  </span>
                </td>
                <td className="p-2">
                  {t.status === 'PENDING' ? (
                    <button
                      onClick={() => cancel(t.id)}
                      className="rounded border border-blue-700 px-2 py-0.5 text-blue-700"
                    >
                      Cancel
                    </button>
                  ) : (
                    '-'
                  )}
                </td>
              </tr>
            ))}
          </tbody>
        </table>
        {rows.length === 0 && <p className="p-3 text-slate-500">No transfers.</p>}
      </div>
    </section>
  )
}