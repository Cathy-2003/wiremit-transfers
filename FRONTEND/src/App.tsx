import { useEffect, useState } from 'react'
import { api } from './api'
import type { Customer } from './api'
import { CustomerCtx } from './context'
import Summary from './pages/Summary'
import NewTransfer from './pages/NewTransfer'
import History from './pages/History'

export default function App() {
  const [customers, setCustomers] = useState<Customer[]>([])
  const [customer, setCustomer] = useState<Customer | null>(null)
  const [error, setError] = useState('')
  // Bumped after a transfer is created or cancelled, so Summary and History reload
  const [version, setVersion] = useState(0)
  const refresh = () => setVersion((v) => v + 1)

  useEffect(() => {
    api
      .customers()
      .then((list) => {
        setCustomers(list)
        setCustomer(list[0] ?? null)
      })
      .catch((e) => setError(e.message))
  }, [])

  return (
    <CustomerCtx.Provider value={{ customer, setCustomer }}>
      <header className="bg-blue-900 text-white">
        <div className="mx-auto max-w-3xl px-4 py-3 text-lg font-bold">Money Transfer</div>
      </header>

      <main className="mx-auto max-w-3xl space-y-4 p-4">
        <section className="rounded-lg bg-white p-5 shadow">
          <label className="mb-1 block text-sm font-medium">Select a demo customer</label>
          <select
            value={customer?.id ?? ''}
            onChange={(e) =>
              setCustomer(customers.find((c) => c.id === Number(e.target.value)) ?? null)
            }
            className="w-full rounded border p-2"
          >
            {customers.map((c) => (
              <option key={c.id} value={c.id}>
                {c.fullName}
              </option>
            ))}
          </select>
          <p className="mt-2 text-xs text-slate-500">
            Demo only: this chooses whose data to show. It does not verify identity.
          </p>
          {error && <p className="mt-2 rounded bg-red-50 p-2 text-sm text-red-700">{error}</p>}
        </section>

        {customer ? (
          <>
            <Summary refreshKey={version} />
            <NewTransfer onCreated={refresh} />
            <History refreshKey={version} onChange={refresh} />
          </>
        ) : (
          !error && <p className="text-slate-500">Loading customers...</p>
        )}
      </main>
    </CustomerCtx.Provider>
  )
}