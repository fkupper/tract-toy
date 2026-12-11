import { useCallback, useState } from 'react'
import type { SignedInApi } from '../api/client'
import type { components } from '../api/schema'
import { formatNumber, formatText } from '../lib/format'
import { useLoad } from '../lib/useLoad'
import FlagDialog from '../components/FlagDialog'

type Supplier = components['schemas']['SupplierItem']

// R31
export default function Suppliers({ api }: { api: SignedInApi }) {
  const [flagging, setFlagging] = useState<Supplier | null>(null) // waiting for confirmation
  const [result, reload] = useLoad(useCallback(() => api.GET('/suppliers'), [api]))

  return (
    <>
      <h1>Suppliers</h1>
      {result.status === 'loading' && <p aria-busy="true">Loading suppliers</p>}
      {result.status === 'failed' && (
        <p role="alert">Could not load the suppliers. Refresh the page to try again.</p>
      )}
      {result.status === 'loaded' && result.data.length === 0 && (
        <p>There are no suppliers.</p>
      )}
      {result.status === 'loaded' && result.data.length > 0 && (
        <div className="overflow-auto">
          <table>
            <thead>
              <tr>
                <th>Supplier</th>
                <th>ID</th>
                <th>Country</th>
                <th>Your toys using it</th>
                <th>Child labor</th>
              </tr>
            </thead>
            <tbody>
              {result.data.map((supplier) => (
                <tr key={supplier.id}>
                  <td>{formatText(supplier.name)}</td>
                  <td>{supplier.id}</td>
                  <td>{formatText(supplier.hq_country)}</td>
                  <td>{formatNumber(supplier.toy_count)}</td>
                  <td>
                    {supplier.flagged ? (
                      <mark>Flagged</mark>
                    ) : (
                      <button
                        aria-label={`Flag ${formatText(supplier.name)} (${supplier.id})`}
                        onClick={() => setFlagging(supplier)}
                      >
                        Flag
                      </button>
                    )}
                  </td>
                </tr>
              ))}
            </tbody>
          </table>
        </div>
      )}
      {flagging && (
        <FlagDialog
          api={api}
          supplier={flagging}
          onCancel={() => setFlagging(null)}
          onFlagged={() => {
            setFlagging(null)
            reload()
          }}
        />
      )}
    </>
  )
}
