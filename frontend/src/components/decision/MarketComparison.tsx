import { Badge } from "@/components/ui/badge"
import { Card, CardContent, CardDescription, CardHeader, CardTitle } from "@/components/ui/card"
import {
  Table,
  TableBody,
  TableCell,
  TableHead,
  TableHeader,
  TableRow,
} from "@/components/ui/table"
import { formatInr, formatPricePerQuintal } from "@/lib/format"
import type { MarketOption } from "@/types/decision"

type MarketComparisonProps = {
  markets: MarketOption[]
}

export function MarketComparison({ markets }: MarketComparisonProps) {
  return (
    <Card>
      <CardHeader>
        <CardTitle>Where Should I Sell?</CardTitle>
        <CardDescription>
          The recommended market balances expected price, logistics, market conditions and spoilage
          risk. Highest price is not always the best choice.
        </CardDescription>
      </CardHeader>
      <CardContent>
        <Table>
          <TableHeader>
            <TableRow>
              <TableHead>Market</TableHead>
              <TableHead>Status</TableHead>
              <TableHead>Price</TableHead>
              <TableHead>Expected revenue</TableHead>
              <TableHead>Travel</TableHead>
              <TableHead>Risk</TableHead>
            </TableRow>
          </TableHeader>
          <TableBody>
            {markets.map((market) => (
              <TableRow key={market.id}>
                <TableCell className="font-medium">{market.name}</TableCell>
                <TableCell>
                  <Badge variant={market.status === "recommended" ? "default" : "secondary"}>
                    {market.status === "recommended" ? "Recommended" : "Alternative"}
                  </Badge>
                </TableCell>
                <TableCell className="tabular-nums">
                  {formatPricePerQuintal(market.pricePerQuintal)}
                </TableCell>
                <TableCell className="tabular-nums">{formatInr(market.expectedRevenue)}</TableCell>
                <TableCell className="tabular-nums">{market.distanceKm} km</TableCell>
                <TableCell>{market.riskLevel}</TableCell>
              </TableRow>
            ))}
          </TableBody>
        </Table>
      </CardContent>
    </Card>
  )
}
