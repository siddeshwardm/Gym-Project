import React, { useEffect, useMemo, useState } from 'react';
import { Dialog, DialogContent, DialogHeader, DialogTitle } from '@/components/ui/dialog';
import { Button } from '@/components/ui/button';
import { Input } from '@/components/ui/input';
import { Label } from '@/components/ui/label';
import { useAuth } from '@/contexts/AuthContext';
import { weightService } from '@/api/weightService';
import { toast } from 'sonner';

export default function DailyWeightPrompt() {
  const { isAuthenticated, user } = useAuth();
  const [open, setOpen] = useState(false);
  const [weight, setWeight] = useState('');
  const [isSubmitting, setIsSubmitting] = useState(false);
  const [isLoadingStatus, setIsLoadingStatus] = useState(false);

  const shouldCheck = useMemo(() => {
    return Boolean(isAuthenticated && user && user.role === 'member');
  }, [isAuthenticated, user]);

  useEffect(() => {
    const run = async () => {
      if (!shouldCheck) return;
      setIsLoadingStatus(true);
      try {
        const status = await weightService.getDailyStatus();
        if (!status.logged) {
          setOpen(true);
        }
      } catch (err) {
        // Don’t block the app if this fails.
        console.warn('Daily weight status check failed', err);
      } finally {
        setIsLoadingStatus(false);
      }
    };

    run();
  }, [shouldCheck]);

  const submit = async () => {
    const value = Number(weight);
    if (!Number.isFinite(value) || value <= 0) {
      toast.error('Enter a valid weight');
      return;
    }

    setIsSubmitting(true);
    try {
      await weightService.upsertDaily({ weight: value, unit: 'kg' });
      toast.success('Weight saved for today');
      setOpen(false);
    } catch (err) {
      console.error('Daily weight save failed', err);
      toast.error('Failed to save weight');
    } finally {
      setIsSubmitting(false);
    }
  };

  if (!shouldCheck) return null;

  return (
    <Dialog open={open} onOpenChange={setOpen}>
      <DialogContent className="sm:max-w-md">
        <DialogHeader>
          <DialogTitle>Update today&apos;s weight</DialogTitle>
        </DialogHeader>

        <div className="space-y-4">
          <p className="text-sm text-muted-foreground">
            Log your weight once per day to track progress over time.
          </p>

          <div className="space-y-2">
            <Label htmlFor="daily-weight">Weight (kg)</Label>
            <Input
              id="daily-weight"
              inputMode="decimal"
              placeholder="e.g. 72.5"
              value={weight}
              onChange={(e) => setWeight(e.target.value)}
              disabled={isSubmitting || isLoadingStatus}
            />
          </div>

          <div className="flex gap-2 justify-end">
            <Button
              variant="outline"
              onClick={() => setOpen(false)}
              disabled={isSubmitting}
            >
              Remind me later
            </Button>
            <Button onClick={submit} disabled={isSubmitting || isLoadingStatus}>
              {isSubmitting ? 'Saving...' : 'Save'}
            </Button>
          </div>
        </div>
      </DialogContent>
    </Dialog>
  );
}

