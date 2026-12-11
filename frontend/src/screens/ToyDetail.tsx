import { useCallback, useState } from 'react'
import { useParams } from 'react-router'
import type { SignedInApi } from '../api/client'
import type { components } from '../api/schema'
import FlagDialog, { type FlaggableSupplier } from '../components/FlagDialog'
import FlagStatus from '../components/FlagStatus'
import { formatCents, formatNumber, formatText } from '../lib/format'
import { useLoad } from '../lib/useLoad'

type Toy = components['schemas']['ToyDetail']
type Part = components['schemas']['PartItem']
type Source = components['schemas']['SourceItem']
type OnFlag = (supplier: FlaggableSupplier) => void

// R30
export default function ToyDetail({ api }: { api: SignedInApi }) {
  const toyId = Number(useParams().toyId)
  const load = useCallback(
    () => api.GET('/toys/{toy_id}', { params: { path: { toy_id: toyId } } }),
    [api, toyId],
  )
  const [result, reload] = useLoad(load)
  const [flagging, setFlagging] = useState<FlaggableSupplier | null>(null) // to confirm

  if (result.status === 'loading') return <p aria-busy="true">Loading toy</p>
  if (result.status === 'failed') {
    return (
      <p role="alert">
        Could not load this toy, so we don't know if it is affected. Go back to Toys and
        try again.
      </p>
    )
  }

  const toy = result.data
  return (
    <>
      <h1>{formatText(toy.name)}</h1>
      <p>
        {toy.toy_code}. Price: {formatCents(toy.retail_price_cents)}. Units per year:{' '}
        {formatNumber(toy.units_per_year)}.
      </p>
      <p>
        {toy.affected ? (
          <>
            <mark>Affected</mark> At least one part of this toy can come from a supplier you
            flagged for child labor.
          </>
        ) : (
          'Not affected: no part of this toy comes from a supplier you flagged.'
        )}
      </p>
      <h2>Parts</h2>
      <p>When a part has two sources, we don't know which one this toy uses.</p>
      <PartsTable toy={toy} onFlag={setFlagging} />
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

function PartsTable({ toy, onFlag }: { toy: Toy; onFlag: OnFlag }) {
  return (
    <div className="overflow-auto">
      <table>
        <thead>
          <tr>
            <th>Part</th>
            <th>Quantity</th>
            <th>Factory</th>
            <th>Supplier</th>
            <th>Unit cost</th>
            <th>Child labor</th>
          </tr>
        </thead>
        {flaggedFirst(toy.parts).map((part) => (
          <PartRows key={part.part_id} part={part} onFlag={onFlag} />
        ))}
      </table>
    </div>
  )
}

// One row per source. The part itself is only in the first one, spanning them all.
function PartRows({ part, onFlag }: { part: Part; onFlag: OnFlag }) {
  const rowSpan = Math.max(part.sources.length, 1)
  const partCells = (
    <>
      <td rowSpan={rowSpan}>
        {formatText(part.name)} {hasFlaggedSource(part) && <mark>Affected</mark>}
        <br />
        <small>{part.part_id}</small>
      </td>
      <td rowSpan={rowSpan}>{formatNumber(part.quantity)}</td>
    </>
  )

  if (part.sources.length === 0) {
    return (
      <tbody>
        <tr>
          {partCells}
          <td colSpan={4}>{formatText(null)}</td>
        </tr>
      </tbody>
    )
  }

  return (
    <tbody>
      {part.sources.map((source, index) => (
        <tr key={source.factory_id}>
          {index === 0 && partCells}
          <SourceCells source={source} onFlag={onFlag} />
        </tr>
      ))}
    </tbody>
  )
}

function SourceCells({ source, onFlag }: { source: Source; onFlag: OnFlag }) {
  const supplier = {
    id: source.supplier_id,
    name: source.supplier_name,
    toy_count: source.supplier_toy_count,
  }

  return (
    <>
      <td>
        {formatText(source.factory_name)}
        <br />
        <small>
          {source.factory_id}. Address: {formatText(source.address_line)}. City:{' '}
          {formatText(source.city)}. Country: {formatText(source.country)}.
        </small>
      </td>
      <td>
        {formatText(supplier.name)}
        <br />
        <small>{supplier.id}</small>
      </td>
      <td>{formatCents(source.unit_cost_cents)}</td>
      <td>
        <FlagStatus
          supplier={supplier}
          flagged={source.flagged}
          onFlag={() => onFlag(supplier)}
        />
      </td>
    </>
  )
}

function hasFlaggedSource(part: Part) {
  return part.sources.some((source) => source.flagged)
}

function flaggedFirst(parts: Part[]) {
  return parts.toSorted(
    (a, b) => Number(hasFlaggedSource(b)) - Number(hasFlaggedSource(a)),
  )
}
