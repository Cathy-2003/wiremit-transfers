import { useEffect, useState } from 'react'
import { api, money } from '../api'
import type { Recipient } from '../api'
import { useCustomer } from '../context'

// Preview only. The server calculates the real fee.
// Integer cents avoid float errors: 3% = cents * 3 / 100, rounded half up.
function previewFee(amount: string): number | null {
  if (!/^\d+(\.\d{1,2})?$/.test(amount)) return null
  const cents = Math.round(parseFloat(amount) * 100)
  if (cents < 1000 || cents > 100000) return null
  return Math.max(Math.floor((cents * 3 + 50) / 100), 200) / 100
}

export default function NewTransfer({ onCreated }: { onCreated: () => void }) {
  const { customer } = useCustomer()
  const [recipients, setRecipients] = useState<Recipient[]>([])
  const [recipientId, setRecipientId] = useState('')
  const [amount, setAmount] = useState('')
  const [error, setError] = useState('')
  const [success, setSuccess] = useState('')
  const [busy, setBusy] = useState(false)

  useEffect(() => {
    if (!customer) return
    setError('')
    setSuccess('')
    api
      .recipients(customer.id)
      .then((r) => {
        setRecipients(r)
        setRecipientId(r[0] ? String(r[0].id) : '')
      })
      .catch((e) => setError(e.message))
  }, [customer])

  const fee = previewFee(amount)

  async function submit() {
    if (!customer) return
    setError('')
    setSuccess('')
    setBusy(true)
    try {
      const t = await api.create(customer.id, Number(recipientId), amount)
      setSuccess(`Transfer #${t.id} created (PENDING). You pay ${money(t.total)}.`)
      setAmount('')
      onCreated()
    } catch (e) {
      setError((e as Error).message)
    } finally {
      setBusy(false)
    }
  }

  return (
    <section className="rounded-lg bg-white p-5 shadow">
      <h2 className="mb-4 text-xl font-bold">Create Transfer</h2>

      <label className="mb-1 block text-sm font-medium">Recipient</label>
      <select
        value={recipientId}
        onChange={(e) => setRecipientId(e.target.value)}
        className="mb-4 w-full rounded border p-2"
      >
        {recipients.map((r) => (
          <option key={r.id} value={r.id}>
            {r.fullName}
            {r.phone ? ` (${r.phone})` : ''}
          </option>
        ))}
      </select>

      <label className="mb-1 block text-sm font-medium">Amount (USD, 10 to 1,000)</label>
      <input
        value={amount}
        onChange={(e) => setAmount(e.target.value)}
        inputMode="decimal"
        placeholder="100.00"
        className="mb-4 w-full rounded border p-2"
      />

      {fee !== null && (
        <div className="mb-4 rounded bg-blue-50 p-3 text-sm">
          <div className="font-semibold">Transfer fee: {money(fee)}</div>
          <div>
            Amount {money(amount)} + fee {money(fee)} = you pay {money(parseFloat(amount) + fee)}
          </div>
        </div>
      )}

      {error && <p className="mb-3 rounded bg-red-50 p-2 text-sm text-red-700">{error}</p>}
      {success && <p className="mb-3 rounded bg-green-50 p-2 text-sm text-green-700">{success}</p>}

      <button
        onClick={submit}
        disabled={busy || fee === null || !recipientId}
        className="rounded bg-blue-700 px-5 py-2 font-semibold text-white disabled:opacity-40"
      >
        {busy ? 'Sending...' : 'Send transfer'}
      </button>
    </section>
  )
}