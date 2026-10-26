const QUINTAL_KG = 100

export function kgToQuintals(quantityKg: number) {
  return quantityKg / QUINTAL_KG
}

export function quintalToKgPerQuintal(pricePerQuintal: number) {
  return pricePerQuintal / QUINTAL_KG
}

export function grossRevenue(quantityKg: number, pricePerQuintal: number) {
  return kgToQuintals(quantityKg) * pricePerQuintal
}

export function netRevenue(gross: number, transportCost: number) {
  return gross - transportCost
}

export function percentChange(current: number, predicted: number) {
  if (current === 0) return 0
  return ((predicted - current) / current) * 100
}

export function scaleTransportCost(baseTransport: number, quantityKg: number, baseQuantityKg: number) {
  return Math.round(baseTransport * (quantityKg / baseQuantityKg))
}
