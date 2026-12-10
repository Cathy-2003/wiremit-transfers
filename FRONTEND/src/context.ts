import { createContext, useContext } from 'react'
import type { Customer } from './api'

type Ctx = { customer: Customer | null; setCustomer: (c: Customer | null) => void }

export const CustomerCtx = createContext<Ctx>({ customer: null, setCustomer: () => {} })
export const useCustomer = () => useContext(CustomerCtx)