import apiClient from './client';

export interface QRCodeResponse {
  qr_code_data: string;
  qr_token: string;
  created_at: string;
  is_permanent: boolean;
}

export interface AttendanceRecord {
  id: string;
  member_id: string;
  timestamp: string;
}

export interface TodayAttendanceResponse {
  attendances: AttendanceRecord[];
  total: number;
}

export interface MemberAttendanceResponse {
  attendances: AttendanceRecord[];
  total: number;
}

export interface ScanQRRequest {
  qr_token: string;
}

export interface ScanQRResponse {
  message: string;
  attendance_id: string;
  member_id: string;
  timestamp: string;
}

export const attendanceService = {
  // Admin: Generate new QR code
  generateQRCode: (): Promise<QRCodeResponse> =>
    apiClient.post('/qr-code/generate', {}),

  // Admin: Get current active QR code
  getCurrentQRCode: (): Promise<QRCodeResponse> =>
    apiClient.get('/qr-code/current'),

  // Admin & Trainer: Get today's attendance
  getTodayAttendance: (): Promise<TodayAttendanceResponse> =>
    apiClient.get('/attendance/today'),

  // Admin, Trainer, Member: Get member attendance history
  getMemberAttendance: (memberId: string): Promise<MemberAttendanceResponse> =>
    apiClient.get(`/attendance/member/${memberId}`),

  // Member: Scan QR code to check in
  scanQRCheckIn: (qrToken: string): Promise<ScanQRResponse> =>
    apiClient.post('/attendance/scan-qr', { qr_token: qrToken }),
};

