import { useCallback } from 'react'
import type { SignedInApi } from '../api/client'
import { formatCents, formatNumber, formatText } from '../lib/format'
import { useLoad } from '../lib/useLoad'

type Props = { api: SignedInApi; onOpenToy: (id: number) => void }

// R29
export default function Toys({ api, onOpenToy }: Props) {
  const [result] = useLoad(useCallback(() => api.GET('/toys'), [api]))

  return (
    <>
      <h1>Toys</h1>
      {result.status === 'loading' && <p aria-busy="true">Loading toys</p>}
      {result.status === 'failed' && (
        <p role="alert">
          Could not load the toys, so we don't know which ones are affected. Refresh the
          page to try again.
        </p>
      )}
      {result.status === 'loaded' && result.data.length === 0 && <p>You have no toys.</p>}
      {result.status === 'loaded' && result.data.length > 0 && (
        <div className="overflow-auto">
          <table>
            <thead>
              <tr>
                <th>Toy</th>
                <th>Code</th>
                <th>Price</th>
                <th>Units per year</th>
                <th>Child labor exposure</th>
              </tr>
            </thead>
            <tbody>
              {affectedFirst(result.data).map((toy) => (
                <tr key={toy.id}>
                  <td>
                    <a
                      href="#"
                      onClick={(event) => {
                        event.preventDefault()
                        onOpenToy(toy.id)
                      }}
                    >
                      {formatText(toy.name)}
                    </a>
                  </td>
                  <td>{toy.toy_code}</td>
                  <td>{formatCents(toy.retail_price_cents)}</td>
                  <td>{formatNumber(toy.units_per_year)}</td>
                  <td>{toy.affected ? <mark>Affected</mark> : 'Not affected'}</td>
                </tr>
              ))}
            </tbody>
          </table>
        </div>
      )}
    </>
  )
}

// Sorting keeps the API's order, by code, among toys that are equally affected.
function affectedFirst<T extends { affected: boolean }>(toys: T[]): T[] {
  return toys.toSorted((a, b) => Number(b.affected) - Number(a.affected))
}
