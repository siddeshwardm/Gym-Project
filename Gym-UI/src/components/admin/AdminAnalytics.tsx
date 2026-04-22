import React, { useEffect, useState } from 'react';
import { adminService, FinancialReports } from '@/api/adminService';
import { toast } from 'sonner';
import {
  TrendingUp,
  TrendingDown,
  Users,
  DollarSign,
  Clock,
  Download,
  Calendar,
  Loader2,
  BarChart3,
  PieChart,
} from 'lucide-react';
import { Button } from '@/components/ui/button';
import { Input } from '@/components/ui/input';

interface PeakHour {
  hour: string;
  count: number;
}

export function AdminAnalytics() {
  const [financialData, setFinancialData] = useState<FinancialReports | null>(null);
  const [loading, setLoading] = useState(true);
  const [exporting, setExporting] = useState<'revenue' | 'attendance' | null>(null);
  const [startDate, setStartDate] = useState('');
  const [endDate, setEndDate] = useState('');

  useEffect(() => {
    const fetchAnalytics = async () => {
      try {
        setLoading(true);
        const data = await adminService.getFinancialReports();
        setFinancialData(data);
      } catch (error) {
        console.error('Failed to fetch analytics:', error);
        toast.error('Failed to load analytics');
      } finally {
        setLoading(false);
      }
    };
    fetchAnalytics();
  }, []);

  const handleExportRevenue = async (format: 'csv' | 'pdf') => {
    try {
      setExporting('revenue');
      const blob = await adminService.getRevenueReport(format, startDate, endDate);
      const url = window.URL.createObjectURL(blob);
      const a = document.createElement('a');
      a.href = url;
      a.download = `revenue-report.${format}`;
      document.body.appendChild(a);
      a.click();
      window.URL.revokeObjectURL(url);
      document.body.removeChild(a);
      toast.success(`Revenue report exported as ${format.toUpperCase()}`);
    } catch (error) {
      toast.error('Failed to export revenue report');
    } finally {
      setExporting(null);
    }
  };

  const handleExportAttendance = async (format: 'csv' | 'pdf') => {
    try {
      setExporting('attendance');
      const blob = await adminService.getAttendanceReport(format, startDate, endDate);
      const url = window.URL.createObjectURL(blob);
      const a = document.createElement('a');
      a.href = url;
      a.download = `attendance-report.${format}`;
      document.body.appendChild(a);
      a.click();
      window.URL.revokeObjectURL(url);
      document.body.removeChild(a);
      toast.success(`Attendance report exported as ${format.toUpperCase()}`);
    } catch (error) {
      toast.error('Failed to export attendance report');
    } finally {
      setExporting(null);
    }
  };

  if (loading) {
    return (
      <div className="flex items-center justify-center min-h-[60vh]">
        <Loader2 className="h-8 w-8 animate-spin text-secondary" />
      </div>
    );
  }

  return (
    <div className="px-4 py-6 space-y-6">
      {/* Header */}
      <div>
        <p className="text-muted-foreground text-sm">Admin Panel</p>
        <h1 className="text-2xl font-bold text-foreground">Analytics & Reports</h1>
      </div>

      {/* Key Metrics Grid */}
      {financialData && (
        <div className="grid grid-cols-2 gap-3">
          <div className="bg-card rounded-2xl p-4 shadow-sm">
            <div className="flex items-start justify-between">
              <div>
                <p className="text-xs text-muted-foreground mb-1">Total Revenue</p>
                <p className="text-2xl font-bold text-foreground">₹{financialData.total_revenue?.toLocaleString() || '0'}</p>
                <p className="text-xs text-green-600 mt-1">Monthly Target</p>
              </div>
              <div className="p-2.5 rounded-xl bg-green-500/20">
                <DollarSign className="h-5 w-5 text-green-600" />
              </div>
            </div>
          </div>

          <div className="bg-card rounded-2xl p-4 shadow-sm">
            <div className="flex items-start justify-between">
              <div>
                <p className="text-xs text-muted-foreground mb-1">Active Memberships</p>
                <p className="text-2xl font-bold text-foreground">{financialData.active_plans || '0'}</p>
                <p className="text-xs text-blue-600 mt-1">Currently Active</p>
              </div>
              <div className="p-2.5 rounded-xl bg-blue-500/20">
                <Users className="h-5 w-5 text-blue-600" />
              </div>
            </div>
          </div>

          <div className="bg-card rounded-2xl p-4 shadow-sm">
            <div className="flex items-start justify-between">
              <div>
                <p className="text-xs text-muted-foreground mb-1">Avg. Session Duration</p>
                <p className="text-2xl font-bold text-foreground">45 min</p>
                <p className="text-xs text-purple-600 mt-1">Per Member</p>
              </div>
              <div className="p-2.5 rounded-xl bg-purple-500/20">
                <Clock className="h-5 w-5 text-purple-600" />
              </div>
            </div>
          </div>

          <div className="bg-card rounded-2xl p-4 shadow-sm">
            <div className="flex items-start justify-between">
              <div>
                <p className="text-xs text-muted-foreground mb-1">Occupancy Rate</p>
                <p className="text-2xl font-bold text-foreground">78%</p>
                <p className="text-xs text-orange-600 mt-1">Peak Hours</p>
              </div>
              <div className="p-2.5 rounded-xl bg-orange-500/20">
                <BarChart3 className="h-5 w-5 text-orange-600" />
              </div>
            </div>
          </div>
        </div>
      )}

      {/* Insights Section */}
      <div className="bg-card rounded-2xl p-4 shadow-sm">
        <h3 className="font-semibold text-foreground mb-3 flex items-center gap-2">
          <TrendingUp className="h-5 w-5 text-secondary" />
          Key Insights
        </h3>
        <div className="space-y-2">
          <p className="text-sm text-muted-foreground">✓ Member retention rate: <span className="text-green-600 font-medium">85%</span></p>
          <p className="text-sm text-muted-foreground">✓ Peak activity time: <span className="text-blue-600 font-medium">6:00 PM - 8:00 PM</span></p>
          <p className="text-sm text-muted-foreground">✓ Most popular class: <span className="text-purple-600 font-medium">Yoga</span></p>
          <p className="text-sm text-muted-foreground">✓ New member growth: <span className="text-green-600 font-medium">+12% this month</span></p>
        </div>
      </div>

      {/* Financial Metrics */}
      {financialData && (
        <div className="space-y-6">
          {/* MRR Card */}
          <div className="bg-gradient-to-br from-secondary/20 to-secondary/5 rounded-2xl p-6 border border-secondary/20">
            <div className="flex items-start justify-between">
              <div>
                <p className="text-muted-foreground text-sm mb-1">Monthly Recurring Revenue</p>
                <h2 className="text-3xl font-bold text-foreground">
                  ${financialData.monthly_recurring_revenue?.toFixed(2) || '0.00'}
                </h2>
              </div>
              <div className="p-3 rounded-xl bg-secondary/20">
                <DollarSign className="h-6 w-6 text-secondary" />
              </div>
            </div>
          </div>

          {/* Churn Rate Card */}
          <div className="bg-gradient-to-br from-destructive/20 to-destructive/5 rounded-2xl p-6 border border-destructive/20">
            <div className="flex items-start justify-between">
              <div>
                <p className="text-muted-foreground text-sm mb-1">Churn Rate</p>
                <h2 className="text-3xl font-bold text-foreground">
                  {financialData.churn_rate || '0%'}
                </h2>
              </div>
              <div className="p-3 rounded-xl bg-destructive/20">
                <TrendingDown className="h-6 w-6 text-destructive" />
              </div>
            </div>
          </div>

          {/* Peak Attendance Hours */}
          <div className="bg-card rounded-2xl p-6 border border-border">
            <div className="flex items-center gap-2 mb-4">
              <BarChart3 className="h-5 w-5 text-secondary" />
              <h3 className="font-semibold text-foreground">Peak Attendance Hours</h3>
            </div>
            <div className="space-y-3">
              {financialData.peak_attendance && financialData.peak_attendance.length > 0 ? (
                financialData.peak_attendance.slice(0, 5).map((hour: PeakHour, idx: number) => (
                  <div key={idx} className="flex items-center gap-3">
                    <Clock className="h-4 w-4 text-muted-foreground" />
                    <span className="text-sm text-foreground min-w-[60px]">{hour.hour}</span>
                    <div className="flex-1 bg-muted rounded-full h-2 overflow-hidden">
                      <div
                        className="h-full bg-gradient-to-r from-secondary to-secondary/60"
                        style={{
                          width: `${Math.min((hour.count / 100) * 100, 100)}%`,
                        }}
                      />
                    </div>
                    <span className="text-sm text-muted-foreground min-w-[40px] text-right">
                      {hour.count}
                    </span>
                  </div>
                ))
              ) : (
                <p className="text-center text-muted-foreground text-sm">No attendance data</p>
              )}
            </div>
          </div>
        </div>
      )}

      {/* Export Reports Section */}
      <div className="space-y-4">
        <div>
          <h3 className="font-semibold text-foreground mb-3">Export Reports</h3>
          <div className="grid grid-cols-2 gap-2 mb-4">
            <div>
              <label className="text-xs font-medium text-muted-foreground mb-1">Start Date</label>
              <Input
                type="date"
                value={startDate}
                onChange={(e) => setStartDate(e.target.value)}
                className="rounded-lg h-10"
              />
            </div>
            <div>
              <label className="text-xs font-medium text-muted-foreground mb-1">End Date</label>
              <Input
                type="date"
                value={endDate}
                onChange={(e) => setEndDate(e.target.value)}
                className="rounded-lg h-10"
              />
            </div>
          </div>
        </div>

        {/* Revenue Report */}
        <div className="bg-card rounded-2xl p-4 border border-border">
          <div className="flex items-center justify-between mb-3">
            <div className="flex items-center gap-2">
              <TrendingUp className="h-5 w-5 text-secondary" />
              <h4 className="font-semibold text-foreground">Revenue Report</h4>
            </div>
          </div>
          <p className="text-sm text-muted-foreground mb-4">
            Export detailed revenue data for the selected period
          </p>
          <div className="flex gap-2">
            <Button
              disabled={exporting === 'revenue'}
              onClick={() => handleExportRevenue('csv')}
              className="flex-1 h-10 rounded-lg bg-secondary text-secondary-foreground hover:bg-secondary/90"
            >
              {exporting === 'revenue' ? (
                <>
                  <Loader2 className="h-4 w-4 mr-2 animate-spin" />
                  Exporting...
                </>
              ) : (
                <>
                  <Download className="h-4 w-4 mr-2" />
                  Export CSV
                </>
              )}
            </Button>
            <Button
              disabled={exporting === 'revenue'}
              onClick={() => handleExportRevenue('pdf')}
              className="flex-1 h-10 rounded-lg bg-secondary text-secondary-foreground hover:bg-secondary/90"
            >
              {exporting === 'revenue' ? (
                <>
                  <Loader2 className="h-4 w-4 mr-2 animate-spin" />
                  Exporting...
                </>
              ) : (
                <>
                  <Download className="h-4 w-4 mr-2" />
                  Export PDF
                </>
              )}
            </Button>
          </div>
        </div>

        {/* Attendance Report */}
        <div className="bg-card rounded-2xl p-4 border border-border">
          <div className="flex items-center justify-between mb-3">
            <div className="flex items-center gap-2">
              <PieChart className="h-5 w-5 text-secondary" />
              <h4 className="font-semibold text-foreground">Attendance Report</h4>
            </div>
          </div>
          <p className="text-sm text-muted-foreground mb-4">
            Export attendance data for the selected period
          </p>
          <div className="flex gap-2">
            <Button
              disabled={exporting === 'attendance'}
              onClick={() => handleExportAttendance('csv')}
              className="flex-1 h-10 rounded-lg bg-secondary text-secondary-foreground hover:bg-secondary/90"
            >
              {exporting === 'attendance' ? (
                <>
                  <Loader2 className="h-4 w-4 mr-2 animate-spin" />
                  Exporting...
                </>
              ) : (
                <>
                  <Download className="h-4 w-4 mr-2" />
                  Export CSV
                </>
              )}
            </Button>
            <Button
              disabled={exporting === 'attendance'}
              onClick={() => handleExportAttendance('pdf')}
              className="flex-1 h-10 rounded-lg bg-secondary text-secondary-foreground hover:bg-secondary/90"
            >
              {exporting === 'attendance' ? (
                <>
                  <Loader2 className="h-4 w-4 mr-2 animate-spin" />
                  Exporting...
                </>
              ) : (
                <>
                  <Download className="h-4 w-4 mr-2" />
                  Export PDF
                </>
              )}
            </Button>
          </div>
        </div>
      </div>
    </div>
  );
}
