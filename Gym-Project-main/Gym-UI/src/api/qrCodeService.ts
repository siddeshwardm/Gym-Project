import apiClient from './client';

export interface QRCode {
  _id: string;
  code: string;
  type: string;
  data: Record<string, any>;
  member_id?: string;
  created_at: string;
  expires_at?: string;
  is_used: boolean;
}

export interface QRCodeResponse {
  qr_code: string;
  code_id: string;
  code: string;
  type: string;
}

export const qrCodeService = {
  // Generate QR code
  generateQRCode: (data: { type: string; data: Record<string, any> }): Promise<QRCodeResponse> =>
    apiClient.post('/qr-code/generate', data),

  // Get current member QR code
  getCurrentQRCode: (): Promise<QRCodeResponse> =>
    apiClient.get('/qr-code/current'),

  // Scan QR code (check-in)
  scanQRCode: (code: string): Promise<{ status: string; message: string; data: Record<string, any> }> =>
    apiClient.post('/qr-code/scan', { code }),

  // Get QR code history
  getQRCodeHistory: (limit = 20): Promise<{ codes: QRCode[]; total: number }> =>
    apiClient.get('/qr-code/history', { params: { limit } }),
};
