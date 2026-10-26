export function formatInr(amount: number) {
  return `₹${amount.toLocaleString("en-IN")}`
}

export function formatPricePerKg(amount: number) {
  return `₹${amount.toLocaleString("en-IN")} / kg`
}

export function formatPricePerQuintal(amount: number) {
  return `₹${amount.toLocaleString("en-IN")} / quintal`
}

export function formatQuantity(quantity: number, unit = "kg") {
  return `${quantity.toLocaleString("en-IN")} ${unit}`
}

export function formatTonnes(tonnes: number) {
  return `${tonnes.toLocaleString("en-IN")} tonnes`
}

export function formatPercent(value: number, digits = 1) {
  const sign = value > 0 ? "+" : ""
  return `${sign}${value.toFixed(digits)}%`
}

export function kgToQuintals(quantityKg: number) {
  return quantityKg / 100
}
