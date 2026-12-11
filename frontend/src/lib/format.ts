// The import stores missing and invalid values as null (R25, R33).
const NOT_PROVIDED = 'Not provided'

const dollars = new Intl.NumberFormat('en-US', { style: 'currency', currency: 'USD' })
const wholeNumber = new Intl.NumberFormat('en-US')

export function formatText(value: string | null) {
  return value ?? NOT_PROVIDED
}

export function formatCents(cents: number | null) {
  return cents === null ? NOT_PROVIDED : dollars.format(cents / 100)
}

export function formatNumber(value: number | null) {
  return value === null ? NOT_PROVIDED : wholeNumber.format(value)
}

export function formatToys(count: number) {
  return count === 1 ? '1 toy' : `${wholeNumber.format(count)} toys`
}
