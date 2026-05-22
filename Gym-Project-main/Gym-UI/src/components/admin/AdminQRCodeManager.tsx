import React, { useState, useEffect, useRef } from 'react';
import { QRCodeSVG } from 'qrcode.react';
import { Button } from '@/components/ui/button';
import { Card } from '@/components/ui/card';
import { adminService } from '@/api/adminService';
import { toast } from 'sonner';
import { Loader2, QrCode, RefreshCw, AlertCircle, Download } from 'lucide-react';
import { Alert, AlertDescription, AlertTitle } from '@/components/ui/alert';

interface QRCodeData {
  qr_code_data: string;
  qr_token: string;
  created_at: string;
  is_permanent: boolean;
}

export function AdminQRCodeManager() {
  const [qrCodeData, setQRCodeData] = useState<QRCodeData | null>(null);
  const [loading, setLoading] = useState(true);
  const [generating, setGenerating] = useState(false);
  const [error, setError] = useState<string | null>(null);
  const qrRef = useRef<SVGSVGElement>(null);

  useEffect(() => {
    fetchCurrentQR();
  }, []);

  const fetchCurrentQR = async () => {
    setLoading(true);
    setError(null);
    try {
      const data = await adminService.getCurrentQR();
      setQRCodeData(data);
    } catch (err: any) {
      if (err.response?.status === 404) {
        setError('No active QR code found. Please generate a new QR code.');
      } else {
        setError('Failed to fetch current QR code');
        console.error('Error fetching QR code:', err);
      }
    } finally {
      setLoading(false);
    }
  };

  const handleGenerateQR = async () => {
    const confirmGenerate = window.confirm(
      '⚠️ Generating a new QR code will deactivate all previous QR codes. Are you sure you want to continue?'
    );

    if (!confirmGenerate) return;

    setGenerating(true);
    try {
      const data = await adminService.generateQR();
      setQRCodeData(data);
      setError(null);
      toast.success('QR Code Generated Successfully', {
        description: 'New QR code created. Display this at gym entrance.',
      });
    } catch (err: any) {
      toast.error('Failed to generate QR code', {
        description: err.response?.data?.detail || 'Please try again',
      });
      console.error('Error generating QR code:', err);
    } finally {
      setGenerating(false);
    }
  };

  const handleDownloadQR = () => {
    const svg = qrRef.current;
    if (!svg) return;

    // Create an image from the SVG data
    const svgData = new XMLSerializer().serializeToString(svg);
    
    // CRITICAL: Ensure SVG has the correct namespace for image loaders
    if (!svgData.includes('xmlns="http://www.w3.org/2000/svg"')) {
      return toast.error("SVG generation error. Please refresh the page.");
    }

    const size = 512; // 512px is the "sweet spot" for most web-based QR decoders
    const canvas = document.createElement('canvas');
    canvas.width = size;
    canvas.height = size;
    const ctx = canvas.getContext('2d');
    if (!ctx) return;

    const img = new Image();
    const svgBlob = new Blob([svgData], { type: 'image/svg+xml;charset=utf-8' });
    const url = URL.createObjectURL(svgBlob);

    img.onload = () => {
      ctx.fillStyle = '#FFFFFF';
      ctx.fillRect(0, 0, size, size);
      ctx.drawImage(img, 0, 0, size, size);
      
      const pngUrl = canvas.toDataURL('image/png');
      // Generate a unique filename with a timestamp to avoid confusion
      const now = new Date();
      const timeStr = `${now.getHours()}-${now.getMinutes()}-${now.getSeconds()}`;
      const link = document.createElement('a');
      link.href = pngUrl;
      link.download = `gym-qr-${now.toISOString().split('T')[0]}_${timeStr}.png`;
      link.click();
      URL.revokeObjectURL(url);
      toast.success('QR Code Downloaded as PNG');
    };
    img.src = url;
  };

  const [isFresh, setIsFresh] = useState(false);

  useEffect(() => {
    const checkFreshness = () => {
      if (!qrCodeData) return;
      // Standardize to ISO format and force UTC interpretation
      const isoString = qrCodeData.created_at.replace(' ', 'T');
      const date = isoString.endsWith('Z') ? new Date(isoString) : new Date(isoString + 'Z');
      
      const ageInMs = Date.now() - date.getTime();
      setIsFresh(ageInMs < 5 * 60 * 1000);
    };

    checkFreshness();
    const interval = setInterval(checkFreshness, 5000); // Update status every 5s
    return () => clearInterval(interval);
  }, [qrCodeData]);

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
        <h1 className="text-2xl font-bold text-foreground">QR Code Management</h1>
        <p className="text-sm text-muted-foreground mt-1">
          Generate and manage gym check-in QR codes
        </p>
      </div>

      {/* QR Code Display or Error */}
      {error && !qrCodeData ? (
        <Alert variant="destructive">
          <AlertCircle className="h-4 w-4" />
          <AlertTitle>No Active QR Code</AlertTitle>
          <AlertDescription>{error}</AlertDescription>
        </Alert>
      ) : null}

      {qrCodeData ? (
        <Card className="p-6 space-y-6">
          {/* QR Code Display */}
          <div className="flex flex-col items-center justify-center space-y-4">
            <div className="p-6 bg-white rounded-2xl shadow-lg">
              <QRCodeSVG
                ref={qrRef}
                value={qrCodeData.qr_code_data}
                size={300}
                level="M" // Medium level is easier to scan than High
                marginSize={4} // Explicitly set a 4-module white border (Standard Quiet Zone)
                bgColor="#FFFFFF"
                fgColor="#000000"
              />
            </div>

            <div className="text-center space-y-2">
              <div className="flex items-center justify-center gap-2">
                <QrCode className="h-5 w-5 text-secondary" />
                <p className="font-semibold text-lg text-foreground">
                  Gym Check-In QR Code
                </p>
              </div>
              <p className="text-sm text-muted-foreground">
                Members scan this QR code to check in
              </p>
            </div>
          </div>

          {/* QR Code Info */}
          <div className="bg-muted rounded-xl p-4 space-y-2">
            <div className="flex items-center justify-between">
              <span className="text-sm text-muted-foreground">Last Generated:</span>
              <span className="text-sm font-medium text-foreground">
                {(() => {
                  const isoString = qrCodeData.created_at.replace(' ', 'T');
                  const date = isoString.endsWith('Z') ? new Date(isoString) : new Date(isoString + 'Z');
                  return date.toLocaleString();
                })()}
              </span>
            </div>
            <div className="flex items-center justify-between">
              <span className="text-sm text-muted-foreground">Status:</span>
              <span className={`text-sm font-medium ${isFresh ? 'text-green-600' : 'text-destructive'}`}>
                {isFresh ? '✓ Fresh (Active)' : '❌ Expired'}
              </span>
            </div>
            <div className="flex items-center justify-between">
              <span className="text-sm text-muted-foreground">Token:</span>
              <span className="text-xs font-mono text-foreground truncate max-w-[200px]">
                {qrCodeData.qr_token}
              </span>
            </div>
          </div>

          {/* Action Buttons */}
          <div className="flex flex-col gap-3">
            <Button
              onClick={handleDownloadQR}
              variant="outline"
              className="w-full h-12 rounded-xl"
            >
              <Download className="h-5 w-5 mr-2" />
              Download QR Code
            </Button>

            <Button
              onClick={handleGenerateQR}
              disabled={generating}
              className="w-full h-12 rounded-xl bg-secondary text-secondary-foreground"
            >
              {generating ? (
                <>
                  <Loader2 className="h-5 w-5 mr-2 animate-spin" />
                  Generating...
                </>
              ) : (
                <>
                  <RefreshCw className="h-5 w-5 mr-2" />
                  Generate New QR Code
                </>
              )}
            </Button>
            {!isFresh && qrCodeData && (
              <p className="text-[10px] text-center text-destructive font-semibold">
                This code was generated over 5 minutes ago. 
                Generate a new one if check-ins fail.
              </p>
            )}
          </div>

          {/* Warning */}
          <Alert>
            <AlertCircle className="h-4 w-4" />
            <AlertTitle>Important</AlertTitle>
            <AlertDescription>
              Generating a new QR code will <strong>deactivate</strong> this current QR
              code. Members will need to scan the new QR code to check in.
            </AlertDescription>
          </Alert>
        </Card>
      ) : (
        <Card className="p-8 text-center space-y-4">
          <div className="flex justify-center">
            <div className="p-4 rounded-full bg-muted">
              <QrCode className="h-12 w-12 text-muted-foreground" />
            </div>
          </div>

          <div>
            <h3 className="text-lg font-semibold text-foreground mb-2">
              No Active QR Code
            </h3>
            <p className="text-sm text-muted-foreground mb-6">
              Generate your first QR code to enable member check-ins
            </p>
          </div>

          <Button
            onClick={handleGenerateQR}
            disabled={generating}
            className="w-full max-w-xs mx-auto h-12 rounded-xl bg-secondary text-secondary-foreground"
          >
            {generating ? (
              <>
                <Loader2 className="h-5 w-5 mr-2 animate-spin" />
                Generating...
              </>
            ) : (
              <>
                <RefreshCw className="h-5 w-5 mr-2" />
                Generate First QR Code
              </>
            )}
          </Button>
        </Card>
      )}

      {/* Instructions Card */}
      <Card className="p-6 bg-blue-50 dark:bg-blue-950/20 border-blue-200 dark:border-blue-900">
        <h3 className="font-semibold text-foreground mb-3 flex items-center gap-2">
          <AlertCircle className="h-5 w-5 text-blue-600" />
          How to Use
        </h3>
        <ul className="text-sm text-muted-foreground space-y-2">
          <li className="flex items-start gap-2">
            <span className="font-bold text-blue-600">1.</span>
            <span>Display the QR code at your gym entrance (on a screen or printed)</span>
          </li>
          <li className="flex items-start gap-2">
            <span className="font-bold text-blue-600">2.</span>
            <span>Members scan the QR code using their mobile app to check in</span>
          </li>
          <li className="flex items-start gap-2">
            <span className="font-bold text-blue-600">3.</span>
            <span>
              The QR code remains active until you generate a new one
            </span>
          </li>
          <li className="flex items-start gap-2">
            <span className="font-bold text-blue-600">4.</span>
            <span>
              Generate a new QR code if the current one is compromised or you want to reset
            </span>
          </li>
        </ul>
      </Card>
    </div>
  );
}
