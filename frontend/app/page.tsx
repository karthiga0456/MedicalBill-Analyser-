"use client"

import type React from "react"

import { useState, useEffect } from "react"
import { useRouter } from "next/navigation"
import { Card, CardContent } from "@/components/ui/card"
import { Button } from "@/components/ui/button"
import { Select, SelectContent, SelectItem, SelectTrigger, SelectValue } from "@/components/ui/select"
import { FileText, Upload, Search } from "lucide-react"
import { Spinner } from "@/components/ui/spinner"

export default function MedicalBillAnalyzer() {
  const router = useRouter()
  const [selectedPlan, setSelectedPlan] = useState("")
  const [billFile, setBillFile] = useState<File | null>(null)
  const [summaryFile, setSummaryFile] = useState<File | null>(null)
  const [isLoading, setIsLoading] = useState(false)
  const [billPreviewUrl, setBillPreviewUrl] = useState<string | null>(null)

  const handleFileUpload = async (event: React.ChangeEvent<HTMLInputElement>, type: "bill" | "summary") => {
    const file = event.target.files?.[0]
    if (!file) return

    if (type === "bill") {
      // set preview immediately
      try {
        const url = URL.createObjectURL(file)
        setBillPreviewUrl(url)
      } catch (e) {
        console.warn("Could not create preview URL", e)
      }
      setBillFile(file)

      // short visual processing indicator
      setIsLoading(true)
      await new Promise((resolve) => setTimeout(resolve, 800))
      setIsLoading(false)
    } else {
      setSummaryFile(file)
    }
  }

  useEffect(() => {
    return () => {
      if (billPreviewUrl) URL.revokeObjectURL(billPreviewUrl)
    }
  }, [billPreviewUrl])

  const handleAnalyze = async () => {
    if (!selectedPlan || !billFile) return

    // convert files to data URLs and save payload in sessionStorage
    const fileToDataUrl = (file: File) => new Promise<string>((resolve, reject) => {
      const reader = new FileReader()
      reader.onload = () => resolve(String(reader.result))
      reader.onerror = (e) => reject(e)
      reader.readAsDataURL(file)
    })

    try {
      setIsLoading(true)

      const billDataUrl = await fileToDataUrl(billFile)
      const payload: any = {
        insurance_plan: selectedPlan,
        bill: {
          name: billFile.name,
          type: billFile.type || "application/octet-stream",
          dataUrl: billDataUrl,
        }
      }

      if (summaryFile) {
        const summaryDataUrl = await fileToDataUrl(summaryFile)
        payload.summary = {
          name: summaryFile.name,
          type: summaryFile.type || "application/octet-stream",
          dataUrl: summaryDataUrl,
        }
      }

      try {
        sessionStorage.setItem("analysisPayload", JSON.stringify(payload))
      } catch (e) {
        console.warn("Could not store analysis payload in sessionStorage", e)
      }

      setIsLoading(false)
      router.push(`/analysis`)
    } catch (e) {
      console.error("Failed preparing files:", e)
      setIsLoading(false)
      alert("Failed to prepare files for analysis")
    }
  }

  return (
    <div className="min-h-screen bg-muted/30 flex items-center justify-center p-4">
      <div className="w-full max-w-3xl">
        {/* Header Section */}
        <div className="text-center mb-8">
          <h1 className="text-4xl font-bold text-foreground mb-3 text-balance">Medical Bill Analyzer</h1>
          <p className="text-muted-foreground text-lg">
            Upload your hospital bill and visit summary to identify potential billing errors
          </p>
        </div>

        {/* Main Card */}
        <Card className="shadow-lg">
          <CardContent className="p-8 space-y-8">
            {/* Section 1: Select Insurance Plan */}
            <div className="space-y-3">
              <div>
                <h2 className="text-xl font-semibold text-foreground mb-1">Select Your Insurance Plan</h2>
                <p className="text-sm text-muted-foreground">
                  Choose your insurance provider to ensure accurate billing analysis
                </p>
              </div>
              <Select value={selectedPlan} onValueChange={setSelectedPlan} disabled={isLoading}>
                <SelectTrigger className="w-full">
                  <SelectValue placeholder="Select your insurance plan" />
                </SelectTrigger>
                <SelectContent>
                  <SelectItem value="no-insurance">No Insurance</SelectItem>
                  <SelectItem value="star-health">Star Health</SelectItem>
                  <SelectItem value="hdfc-ergo">HDFC ERGO</SelectItem>
                  <SelectItem value="icici-lombard">ICICI Lombard</SelectItem>
                  <SelectItem value="ayushman-bharat">Government – Ayushman Bharat</SelectItem>
                  <SelectItem value="employer-provided">Employer Provided</SelectItem>
                </SelectContent>
              </Select>
            </div>

            {/* Section 2: Upload Documents */}
            <div className="space-y-4">
              <div>
                <h2 className="text-xl font-semibold text-foreground mb-1">Upload Documents</h2>
                <p className="text-sm text-muted-foreground">
                  Upload your hospital bill and after visit summary (PDF, JPG, or PNG)
                </p>
              </div>

              <div className="grid grid-cols-1 md:grid-cols-2 gap-4">
                {/* Upload Hospital Bill */}
                <label htmlFor="bill-upload" className="cursor-pointer">
                  <div className="border-2 border-dashed border-border rounded-lg p-8 hover:border-primary hover:bg-accent/50 transition-colors flex flex-col items-center justify-center text-center h-48">
                    <FileText className="w-12 h-12 text-muted-foreground mb-3" />
                    <p className="font-medium text-foreground mb-1">
                      {billFile ? billFile.name : "Upload Hospital Bill"}
                    </p>
                    <p className="text-sm text-muted-foreground">PDF, JPG, or PNG</p>
                  </div>
                  <input
                    id="bill-upload"
                    type="file"
                    accept=".pdf,.jpg,.jpeg,.png"
                    className="sr-only"
                    onChange={(e) => handleFileUpload(e, "bill")}
                  />
                </label>

                {/* Upload Visit Summary */}
                <label htmlFor="summary-upload" className="cursor-pointer">
                  <div className="border-2 border-dashed border-border rounded-lg p-8 hover:border-primary hover:bg-accent/50 transition-colors flex flex-col items-center justify-center text-center h-48">
                    <Upload className="w-12 h-12 text-muted-foreground mb-3" />
                    <p className="font-medium text-foreground mb-1">
                      {summaryFile ? summaryFile.name : "Upload Visit Summary"}
                    </p>
                    <p className="text-sm text-muted-foreground">PDF, JPG, or PNG</p>
                  </div>
                  <input
                    id="summary-upload"
                    type="file"
                    accept=".pdf,.jpg,.jpeg,.png"
                    className="sr-only"
                    onChange={(e) => handleFileUpload(e, "summary")}
                  />
                </label>
              </div>
            </div>

            {billPreviewUrl && (
              <div className="mt-4">
                {billFile?.type === "application/pdf" ? (
                  <iframe src={billPreviewUrl} className="w-full h-64 border rounded" />
                ) : (
                  <img src={billPreviewUrl} alt="Bill preview" className="w-full h-64 object-contain border rounded" />
                )}
              </div>
            )}

            {/* Analyze Button */}
            <Button
              onClick={handleAnalyze}
              className="w-full bg-blue-600 hover:bg-blue-700 text-white h-12 text-base"
              disabled={!selectedPlan || !billFile || isLoading}
            >
              {isLoading ? (
                <>
                  <Spinner className="w-5 h-5 mr-2" />
                  Analyzing...
                </>
              ) : (
                <>
                  <Search className="w-5 h-5 mr-2" />
                  Analyze Bill
                </>
              )}
            </Button>
          </CardContent>
        </Card>
      </div>
    </div>
  )
}
