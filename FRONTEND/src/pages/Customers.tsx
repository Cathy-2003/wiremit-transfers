import { useEffect, useState } from 'react'
import { useNavigate } from 'react-router-dom'
import { api } from '../api'
import type { Customer } from '../api'
import { useCustomer } from '../context'

export default function Customers() {
  const [list, setList] = useState<Customer[]>([])
  const [error, setError] = useState('')
  const { customer, setCustomer } = useCustomer()
  const navigate = useNavigate()

  useEffect(() => {
    api.customers().then(setList).catch((e) => setError(e.message))
  }, [])

  return (
    <div className="rounded-lg bg-white p-5 shadow">
      <h1 className="text-2xl font-bold">Select a demo customer</h1>
      <p className="mb-4 text-sm text-slate-500">
        Demo only: this chooses whose data to show. It does not verify identity.
      </p>
      {error && <p className="text-red-600">{error}</p>}
      <ul className="divide-y rounded border">
        {list.map((c) => (
          <li key={c.id}>
            <button
              onClick={() => {
                setCustomer(c)
                navigate('/summary')
              }}
              className={
                'flex w-full justify-between px-4 py-3 text-left hover:bg-blue-50 ' +
                (customer?.id === c.id ? 'bg-blue-100 font-semibold' : '')
              }
            >
              {c.fullName} <span>›</span>
            </button>
          </li>
        ))}
      </ul>
    </div>
  )
}