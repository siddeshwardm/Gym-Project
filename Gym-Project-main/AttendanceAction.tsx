import React, { useState } from 'react';
import { Button } from '@/components/ui/button';
import { Card, CardContent, CardDescription, CardHeader, CardTitle } from '@/components/ui/card';
import { attendanceService } from '@/api/attendanceService';
import { MapPin, CheckCircle2 } from 'lucide-react';
import { useToast } from '@/hooks/use-toast';

export const AttendanceAction = () => {
  const [loading, setLoading] = useState(false);
  const [checkedIn, setCheckedIn] = useState(false);
  const { toast } = useToast();

  const handleCheckIn = async () => {
    setLoading(true);
    try {
      await attendanceService.checkIn();
      setCheckedIn(true);
      toast({
        title: "Check-in Successful",
        description: "Your attendance has been recorded for today.",
      });
    } catch (error) {
      toast({
        title: "Check-in Failed",
        description: "We couldn't record your check-in. Please try again.",
        variant: "destructive",
      });
    } finally {
      setLoading(false);
    }
  };

  return (
    <Card className="w-full max-w-sm">
      <CardHeader>
        <CardTitle>Gym Check-in</CardTitle>
        <CardDescription>
          Record your visit to the facility.
        </CardDescription>
      </CardHeader>
      <CardContent>
        {checkedIn ? (
          <div className="flex items-center justify-center p-4 bg-green-50 text-green-700 rounded-lg gap-2">
            <CheckCircle2 className="h-5 w-5" />
            <span className="font-medium">You are checked in</span>
          </div>
        ) : (
          <Button 
            className="w-full" 
            onClick={handleCheckIn} 
            disabled={loading}
          >
            <MapPin className="mr-2 h-4 w-4" />
            {loading ? "Processing..." : "Check In Now"}
          </Button>
        )}
      </CardContent>
    </Card>
  );
};