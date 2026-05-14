"use client"

import Link from "next/link"
import { useQuery } from "@tanstack/react-query"
import apiClient from "@/lib/api-client"
import { Button } from "@/components/ui/button"
import { 
  Table, 
  TableBody, 
  TableCell, 
  TableHead, 
  TableHeader, 
  TableRow 
} from "@/components/ui/table"
import { Badge } from "@/components/ui/badge"
import { Card, CardContent, CardHeader, CardTitle } from "@/components/ui/card"
import { Receipt, Plus, Download, ExternalLink, MoreVertical, Loader2 } from "lucide-react"

export default function InvoicesPage() {
  const { data: invoices, isLoading } = useQuery({
    queryKey: ["invoices"],
    queryFn: async () => {
      const response = await apiClient.get("/invoices/")
      return response.data
    }
  })

  return (
    <div className="space-y-8">
      <div className="flex justify-between items-end">
        <div>
          <h1 className="text-3xl font-bold  tracking-tight">Invoices</h1>
          <p className="text-muted-foreground mt-2">Manage your billings and track payment statuses.</p>
        </div>
        <Button asChild className="rounded-xl h-11 px-6 group">
          <Link href="/dashboard/invoices/new">
            <Plus className="mr-2 h-4 w-4 group-hover:rotate-90 transition-transform" />
            Create Invoice
          </Link>
        </Button>
      </div>

      <Card className="border-none shadow-sm overflow-hidden">
        <CardContent className="p-0">
          {isLoading ? (
            <div className="h-64 flex items-center justify-center">
              <Loader2 className="h-8 w-8 animate-spin text-primary/40" />
            </div>
          ) : !invoices || invoices.length === 0 ? (
            <div className="h-96 flex flex-col items-center justify-center text-center p-12">
              <div className="h-20 w-20 bg-primary/5 rounded-3xl flex items-center justify-center mb-6">
                <Receipt className="h-10 w-10 text-primary/40" />
              </div>
              <h3 className="text-xl font-bold  mb-2">No invoices found</h3>
              <p className="text-sm text-muted-foreground max-w-xs mb-8">
                Create your first invoice to get paid for your amazing work.
              </p>
              <Button asChild variant="outline" className="rounded-full">
                <Link href="/dashboard/invoices/new">Get Started</Link>
              </Button>
            </div>
          ) : (
            <Table>
              <TableHeader className="bg-slate-50 dark:bg-slate-900/50">
                <TableRow>
                  <TableHead className="font-bold">Invoice #</TableHead>
                  <TableHead className="font-bold">Client</TableHead>
                  <TableHead className="font-bold">Amount</TableHead>
                  <TableHead className="font-bold">Status</TableHead>
                  <TableHead className="font-bold">Due Date</TableHead>
                  <TableHead className="text-right font-bold">Actions</TableHead>
                </TableRow>
              </TableHeader>
              <TableBody>
                {invoices.map((invoice: any) => (
                  <TableRow key={invoice.id} className="group">
                    <TableCell className="font-medium font-mono text-xs">{invoice.invoice_number}</TableCell>
                    <TableCell>
                      <div>
                        <p className="font-semibold text-sm">{invoice.client_name}</p>
                        <p className="text-[10px] text-muted-foreground">{invoice.client_email}</p>
                      </div>
                    </TableCell>
                    <TableCell>
                      <span className="font-bold">{invoice.currency} {parseFloat(invoice.total_amount).toLocaleString()}</span>
                    </TableCell>
                    <TableCell>
                      <Badge variant="outline" className={`rounded-full capitalize ${
                        invoice.status === 'paid' ? 'bg-emerald-50 text-emerald-600 border-emerald-200' :
                        invoice.status === 'overdue' ? 'bg-rose-50 text-rose-600 border-rose-200' :
                        'bg-slate-50 text-slate-600 border-slate-200'
                      }`}>
                        {invoice.status}
                      </Badge>
                    </TableCell>
                    <TableCell className="text-sm text-muted-foreground">
                      {invoice.due_date ? new Date(invoice.due_date).toLocaleDateString() : 'No date'}
                    </TableCell>
                    <TableCell className="text-right">
                      <div className="flex justify-end space-x-2">
                        <Button variant="ghost" size="icon" className="h-8 w-8 rounded-full">
                          <Download className="h-4 w-4" />
                        </Button>
                        <Button variant="ghost" size="icon" className="h-8 w-8 rounded-full">
                          <ExternalLink className="h-4 w-4" />
                        </Button>
                        <Button variant="ghost" size="icon" className="h-8 w-8 rounded-full">
                          <MoreVertical className="h-4 w-4" />
                        </Button>
                      </div>
                    </TableCell>
                  </TableRow>
                ))}
              </TableBody>
            </Table>
          )}
        </CardContent>
      </Card>
    </div>
  )
}
