"use client"

import { useRouter } from "next/navigation"
import { useEffect, useState } from "react"
import { Button } from "@/components/ui/button"
import { Card, CardContent, CardDescription, CardHeader, CardTitle } from "@/components/ui/card"
import { Alert, AlertDescription } from "@/components/ui/alert"
import { Table, TableBody, TableCell, TableHead, TableHeader, TableRow } from "@/components/ui/table"
import { ArrowLeft, AlertCircle, CheckCircle2, DollarSign, FileText } from "lucide-react"

export default function AnalysisPage() {
  const router = useRouter()
  const [loading, setLoading] = useState(false)
  const [error, setError] = useState<string | null>(null)
  const [result, setResult] = useState<any | null>(null)
  const [payload, setPayload] = useState<any | null>(null)
  const [explanations, setExplanations] = useState<string[] | null>(null)

  const formatPlanName = (value: string) => {
    const planMap: Record<string, string> = {
      "no-insurance": "No Insurance",
      "star-health": "Star Health",
      "hdfc-ergo": "HDFC ERGO",
      "icici-lombard": "ICICI Lombard",
      "ayushman-bharat": "Government – Ayushman Bharat",
      "employer-provided": "Employer Provided",
    }
    return planMap[value] || value
  }

  const generateExplanations = (res: any): string[] => {
    if (!res) return []
    const out: string[] = []

    // Use backend billing_errors verbatim as clear explanations (make full sentences)
    if (Array.isArray(res.billing_errors) && res.billing_errors.length > 0) {
      for (const err of res.billing_errors) {
        if (typeof err === "string") {
          out.push(err.trim().endsWith(".") ? err.trim() : `${err.trim()}.`)
        }
      }
    }

    // For each item, if there is an uncovered amount, explain using only returned numeric fields
    if (Array.isArray(res.items)) {
      for (const it of res.items) {
        const amount = Number(it.amount ?? 0)
        const covered = Number(it.covered ?? 0)
        const nonCovered = Math.max(0, amount - covered)
        if (nonCovered > 0) {
          const desc = it.description || "Item"
          out.push(`${desc}: ₹${nonCovered.toLocaleString()} not covered (charged ₹${amount.toLocaleString()}, covered ₹${covered.toLocaleString()}).`)
        }
      }
    }

    // If backend returns an aggregate non_covered_amount but no itemized mentions
    if (out.length === 0 && res.non_covered_amount && Number(res.non_covered_amount) > 0) {
      out.push(`Total non-covered amount is ₹${Number(res.non_covered_amount).toLocaleString()}.`)
    }

    return out
  }

  const generateSummary = (res: any): string | null => {
    if (!res) return null
    const parts: string[] = []
    parts.push("We reviewed the analysis of your submitted bill.")

    if (res.total_bill_amount != null) {
      const total = Number(res.total_bill_amount)
      parts.push(`The total billed amount is ₹${total.toLocaleString()}.`)
    } else {
      parts.push("The total billed amount is not available from the analysis.")
    }

    if (res.covered_amount != null) {
      const covered = Number(res.covered_amount)
      parts.push(`Insurance coverage applied: ₹${covered.toLocaleString()}.`)
    } else {
      parts.push("Insurance coverage amount is not available from the analysis.")
    }

    if (res.you_pay != null) {
      const youPay = Number(res.you_pay)
      parts.push(`Your out-of-pocket responsibility is ₹${youPay.toLocaleString()}.`)
    } else {
      parts.push("Out-of-pocket responsibility is not available from the analysis.")
    }

    return parts.join(" ")
  }

  const [summaryMessage, setSummaryMessage] = useState<string | null>(null)

  useEffect(() => {
    if (result) {
      setExplanations(generateExplanations(result))
      setSummaryMessage(generateSummary(result))
    } else {
      setExplanations(null)
      setSummaryMessage(null)
    }
  }, [result])

  useEffect(() => {
    const run = async () => {
      setError(null)
      setLoading(true)

      try {
        const raw = sessionStorage.getItem("analysisPayload")
        if (!raw) {
          // No analysis started yet; show empty state
          setLoading(false)
          return
        }

        const data = JSON.parse(raw)
        setPayload(data)

        const form = new FormData()
        form.append("insurance_plan", data.insurance_plan)

        const dataUrlToFile = async (dataUrl: string, name: string, type: string) => {
          const res = await fetch(dataUrl)
          const blob = await res.blob()
          return new File([blob], name, { type })
        }

        const billFile = await dataUrlToFile(data.bill.dataUrl, data.bill.name, data.bill.type)
        form.append("bill", billFile)

        if (data.summary) {
          const summaryFile = await dataUrlToFile(data.summary.dataUrl, data.summary.name, data.summary.type)
          form.append("summary", summaryFile)
        }

        const res = await fetch("http://localhost:8000/analyze", { 
          method: "POST", 
          body: form,
          // No timeout on the fetch itself; let the backend timeout handle it
          // Increase browser timeout for long AI processing
          signal: AbortSignal.timeout(300000) // 5 minute client timeout
        })
        if (!res.ok) {
          const text = await res.text().catch(() => null)
          const errorDetail = text ? (() => { try { return JSON.parse(text).detail; } catch { return text; } })() : null
          throw new Error(errorDetail || `Server error: ${res.status}`)
        }

        const json = await res.json()
        setResult(json)
      } catch (e: any) {
        console.error(e)
        setError(typeof e === "string" ? e : e?.message || "Analysis failed")
      } finally {
        setLoading(false)
      }
    }

    run()
  }, [])

  // Full-page loading state - show only this while analyzing
  if (loading) {
    return (
      <div className="fixed inset-0 bg-gradient-to-br from-white to-gray-50 flex items-center justify-center z-50">
        <div className="flex flex-col items-center justify-center gap-8 p-4 max-w-md">
          {/* Professional animated spinner */}
          <div className="relative w-20 h-20">
            {/* Outer rotating ring */}
            <div className="absolute inset-0 border-4 border-transparent border-t-blue-600 border-r-blue-400 rounded-full animate-spin" style={{ animationDuration: "3s" }} />
            
            {/* Inner rotating ring (inverse direction) */}
            <div className="absolute inset-2 border-3 border-transparent border-b-emerald-500 rounded-full animate-spin" style={{ animationDuration: "2s", animationDirection: "reverse" }} />
            
            {/* Center dot */}
            <div className="absolute top-1/2 left-1/2 w-2 h-2 bg-blue-600 rounded-full transform -translate-x-1/2 -translate-y-1/2" />
          </div>
          
          {/* Professional messaging */}
          <div className="text-center space-y-3">
            <h2 className="text-2xl font-semibold text-gray-900">
              Analyzing Your Medical Bill
            </h2>
            <p className="text-lg text-gray-600">
              Our AI is reviewing your charges and insurance coverage
            </p>
          </div>

          {/* Process steps indicator */}
          <div className="w-full space-y-3 bg-blue-50 rounded-lg p-4 border border-blue-100">
            <p className="text-xs font-medium text-gray-500 uppercase tracking-wide">Processing Steps</p>
            <div className="space-y-2">
              <div className="flex items-center gap-3">
                <div className="w-2 h-2 bg-emerald-500 rounded-full animate-pulse" />
                <span className="text-sm text-gray-700">Extracting bill data with OCR</span>
              </div>
              <div className="flex items-center gap-3">
                <div className="w-2 h-2 bg-blue-500 rounded-full animate-pulse" style={{ animationDelay: "0.3s" }} />
                <span className="text-sm text-gray-700">Validating charges and categories</span>
              </div>
              <div className="flex items-center gap-3">
                <div className="w-2 h-2 bg-amber-500 rounded-full animate-pulse" style={{ animationDelay: "0.6s" }} />
                <span className="text-sm text-gray-700">Applying insurance rules</span>
              </div>
            </div>
          </div>

          {/* Trust indicator */}
          <p className="text-xs text-gray-500 text-center">
            Your data is processed securely and never stored without consent
          </p>
        </div>
      </div>
    )
  }

  return (
    <div className="min-h-screen bg-muted/30 p-4">
      <div className="w-full max-w-5xl mx-auto">
        {/* Back button and error - always visible */}
        <div className="mb-8">
          <Button 
            variant="ghost" 
            onClick={() => router.push("/")} 
            className="mb-6 gap-2"
            disabled={loading}
          >
            <ArrowLeft className="w-4 h-4" />
            Back
          </Button>

          {error && (
            <Alert className="border-red-200 bg-red-50">
              <AlertCircle className="h-4 w-4 text-red-600" />
              <AlertDescription className="text-red-800">{error}</AlertDescription>
            </Alert>
          )}
        </div>

        {/* Empty state: no analysis run yet */}
        {!result && !error && (
          <Card className="mb-6">
            <CardHeader>
              <CardTitle>No analysis yet</CardTitle>
              <CardDescription>Upload a hospital bill on the main page to run an analysis.</CardDescription>
            </CardHeader>
            <CardContent>
              <div className="flex flex-col gap-4">
                <p className="text-sm text-muted-foreground">You haven't run an analysis. Click below to upload a bill and start.</p>
                <div className="flex gap-2">
                  <Button onClick={() => router.push("/")} variant="outline">Upload Bill</Button>
                </div>
              </div>
            </CardContent>
          </Card>
        )}

        {/* Analysis results - ONLY shown when result exists */}
        {result && (
          <>
            {/* Header with insurance plan and summary */}
            <div className="mb-8 space-y-4">
              <div className="space-y-2">
                <h1 className="text-4xl font-bold text-foreground">Bill Analysis Results</h1>
                <p className="text-muted-foreground text-lg">
                  Insurance Plan: <span className="font-semibold text-foreground">{formatPlanName(result.insurance_plan)}</span>
                </p>
              </div>

              {summaryMessage && (
                <Card>
                  <CardContent className="pt-6">
                    <p className="text-sm text-foreground">{summaryMessage}</p>
                  </CardContent>
                </Card>
              )}
            </div>

            {/* Financial summary cards - ONLY show when values exist */}
            {(result.total_bill_amount != null || result.covered_amount != null || result.you_pay != null) && (
              <div className="grid grid-cols-1 md:grid-cols-3 gap-4 mb-8">
                {result.total_bill_amount != null && (
                  <Card>
                    <CardHeader className="pb-3">
                      <CardTitle className="text-sm font-medium text-muted-foreground">Total Bill Amount</CardTitle>
                    </CardHeader>
                    <CardContent>
                      <div className="flex items-baseline gap-2">
                        <DollarSign className="w-5 h-5 text-green-600" />
                        <p className="text-2xl font-bold">₹{Number(result.total_bill_amount).toLocaleString()}</p>
                      </div>
                    </CardContent>
                  </Card>
                )}

                {result.covered_amount != null && (
                  <Card>
                    <CardHeader className="pb-3">
                      <CardTitle className="text-sm font-medium text-muted-foreground">Insurance Coverage</CardTitle>
                    </CardHeader>
                    <CardContent>
                      <div className="flex items-baseline gap-2">
                        <CheckCircle2 className="w-5 h-5 text-blue-600" />
                        <p className="text-2xl font-bold">₹{Number(result.covered_amount).toLocaleString()}</p>
                      </div>
                    </CardContent>
                  </Card>
                )}

                {result.you_pay != null && (
                  <Card>
                    <CardHeader className="pb-3">
                      <CardTitle className="text-sm font-medium text-muted-foreground">Out of Pocket</CardTitle>
                    </CardHeader>
                    <CardContent>
                      <div className="flex items-baseline gap-2">
                        <DollarSign className="w-5 h-5 text-orange-600" />
                        <p className="text-2xl font-bold">₹{Number(result.you_pay).toLocaleString()}</p>
                      </div>
                    </CardContent>
                  </Card>
                )}
              </div>
            )}

            {/* Key Findings - ONLY show when errors or explanations exist */}
            {(Array.isArray(result.billing_errors) && result.billing_errors.length > 0 || explanations && explanations.length > 0) && (
              <Card className="mb-8">
                <CardHeader>
                  <CardTitle>Key Findings</CardTitle>
                  <CardDescription>Potential issues and recommendations</CardDescription>
                </CardHeader>
                <CardContent className="space-y-4">
                  {result.billing_errors && result.billing_errors.length > 0 ? (
                    result.billing_errors.map((err: string, idx: number) => (
                      <Alert key={idx} className="border-red-200 bg-red-50">
                        <AlertCircle className="h-4 w-4 text-red-600" />
                        <AlertDescription className="text-red-800">{err}</AlertDescription>
                      </Alert>
                    ))
                  ) : (
                    <Alert className="border-green-200 bg-green-50">
                      <CheckCircle2 className="h-4 w-4 text-green-600" />
                      <AlertDescription className="text-green-800">No billing errors detected.</AlertDescription>
                    </Alert>
                  )}

                  {explanations && explanations.length > 0 && (
                    <div className="space-y-2 mt-4">
                      <h3 className="text-lg font-semibold">Explanations</h3>
                      <ul className="list-disc pl-5 space-y-1">
                        {explanations.map((ex, i) => (
                          <li key={i} className="text-sm text-foreground">{ex}</li>
                        ))}
                      </ul>
                    </div>
                  )}
                </CardContent>
              </Card>
            )}

            {/* Itemized Charges - ONLY show when items exist */}
            {result.items && result.items.length > 0 && (
              <Card className="mb-8">
                <CardHeader>
                  <CardTitle>Itemized Charges</CardTitle>
                  <CardDescription>Breakdown of all charges</CardDescription>
                </CardHeader>
                <CardContent>
                  <div className="overflow-x-auto">
                    <Table>
                      <TableHeader>
                        <TableRow>
                          <TableHead>Description</TableHead>
                          <TableHead>Category</TableHead>
                          <TableHead className="text-right">Amount</TableHead>
                        </TableRow>
                      </TableHeader>
                      <TableBody>
                        {result.items.map((it: any, i: number) => (
                          <TableRow key={i}>
                            <TableCell>{it.description}</TableCell>
                            <TableCell className="capitalize">{it.category || '-'}</TableCell>
                            <TableCell className="text-right">
                              {it.amount != null ? `₹${Number(it.amount).toLocaleString()}` : '-'}
                            </TableCell>
                          </TableRow>
                        ))}
                        <TableRow className="font-bold border-t-2">
                          <TableCell colSpan={2}>Total</TableCell>
                          <TableCell className="text-right">
                            {result.total_bill_amount != null ? `₹${Number(result.total_bill_amount).toLocaleString()}` : '-'}
                          </TableCell>
                        </TableRow>
                      </TableBody>
                    </Table>
                  </div>
                </CardContent>
              </Card>
            )}

            {/* Alternative Insurance Plans - NEW SECTION */}
            {result.alternative_plans && result.alternative_plans.length > 0 && (
              <Card className="mb-8 border-green-200 bg-green-50">
                <CardHeader>
                  <CardTitle className="text-green-900">💰 Alternative Insurance Plans</CardTitle>
                  <CardDescription className="text-green-700">
                    We found better insurance options that could save you money
                  </CardDescription>
                </CardHeader>
                <CardContent>
                  <div className="space-y-4">
                    {result.alternative_plans.map((plan: any, idx: number) => (
                      <div key={idx} className="border border-green-200 rounded-lg p-4 bg-white">
                        <div className="flex justify-between items-start mb-3">
                          <div>
                            <h3 className="font-bold text-lg text-foreground">{plan.plan_name}</h3>
                            <p className="text-sm text-muted-foreground">{plan.provider}</p>
                          </div>
                          <span className="px-3 py-1 bg-green-100 text-green-800 rounded-full text-sm font-semibold">
                            {plan.recommendation}
                          </span>
                        </div>

                        <div className="grid grid-cols-2 md:grid-cols-3 gap-3 mb-4 text-sm">
                          <div>
                            <p className="text-muted-foreground text-xs">Your out of pocket</p>
                            <p className="font-bold text-lg">₹{Number(plan.your_out_of_pocket).toLocaleString()}</p>
                          </div>
                          <div>
                            <p className="text-muted-foreground text-xs">vs current: ₹{Number(result.you_pay).toLocaleString()}</p>
                            <p className="font-bold text-green-600">Save ₹{(Number(result.you_pay) - Number(plan.your_out_of_pocket)).toLocaleString()}</p>
                          </div>
                          <div>
                            <p className="text-muted-foreground text-xs">Annual premium</p>
                            <p className="font-bold">₹{Number(plan.annual_premium).toLocaleString()}</p>
                          </div>
                        </div>

                        <p className="text-sm text-foreground mb-3">{plan.benefit_summary}</p>

                        {plan.estimated_annual_savings > 0 && (
                          <div className="bg-green-100 border border-green-300 rounded p-2 text-sm text-green-900 mb-3">
                            <strong>Estimated annual savings:</strong> ₹{Number(plan.estimated_annual_savings).toLocaleString()}
                          </div>
                        )}
                      </div>
                    ))}
                  </div>
                </CardContent>
              </Card>
            )}

            {/* Action buttons */}
            <div className="flex gap-4">
              <Button onClick={() => router.push("/")} variant="outline" className="flex-1">
                Analyze Another Bill
              </Button>
              <Button className="flex-1 bg-blue-600 hover:bg-blue-700">
                <FileText className="w-4 h-4 mr-2" />
                Download Report
              </Button>
            </div>
          </>
        )}
      </div>
    </div>
  )
}
