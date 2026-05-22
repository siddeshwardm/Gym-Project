import React, { useEffect, useState } from 'react';
import { attendanceService, AttendanceRecord } from '@/api/attendanceService';
import { 
  Table, 
  TableBody, 
  TableCell, 
  TableHead, 
  TableHeader, 
  TableRow 
} from '@/components/ui/table';
import { format } from 'date-fns';

export default function AttendanceHistory() {
  const [history, setHistory] = useState<AttendanceRecord[]>([]);

  useEffect(() => {
    attendanceService.getHistory().then((data) => {
      setHistory(data.records || []);
    });
  }, []);

  return (
    <div className="container mx-auto p-6 space-y-6">
      <h1 className="text-3xl font-bold">Attendance History</h1>
      <div className="border rounded-md">
        <Table>
          <TableHeader>
            <TableRow>
              <TableHead>Date</TableHead>
              <TableHead>Time</TableHead>
              <TableHead>Status</TableHead>
            </TableRow>
          </TableHeader>
          <TableBody>
            {history.map((record) => (
              <TableRow key={record.id}>
                <TableCell>{format(new Date(record.check_in_time), 'PPP')}</TableCell>
                <TableCell>{format(new Date(record.check_in_time), 'p')}</TableCell>
                <TableCell>
                  <span className="inline-flex items-center px-2 py-1 rounded-full text-xs font-medium bg-green-100 text-green-800 uppercase">
                    {record.status}
                  </span>
                </TableCell>
              </TableRow>
            ))}
            {history.length === 0 && (
              <TableRow><TableCell colSpan={3} className="text-center">No check-ins found.</TableCell></TableRow>
            )}
          </TableBody>
        </Table>
      </div>
    </div>
  );
}