import React, { useEffect, useMemo, useState } from 'react';
import { Button } from '@/components/ui/button';
import { toast } from 'sonner';
import { memberService } from '@/api/memberService';
import {
  Check,
  Home,
  Leaf,
  Dumbbell,
  Loader2,
  AlertCircle,
  TrendingDown,
} from 'lucide-react';

interface PlanType {
  id: string;
  name: string;
  displayName: string;
  description: string;
  icon: React.ReactNode;
  color: string;
  accentColor: string;
  image: string;
  features: string[];
}

interface PlanDuration {
  id: string;
  name: string;
  months: number;
  label: string;
}

const PLAN_TYPES: PlanType[] = [
  {
    id: 'home',
    name: 'Home Workout',
    displayName: 'ELITE',
    description: 'At-center group classes & at-home live workouts',
    icon: <Home className="w-6 h-6" />,
    color: 'from-amber-500 to-amber-600',
    accentColor: '#FBBF24',
    image: 'https://images.unsplash.com/photo-1571902943202-507ec2618e8f?w=1200&h=600&fit=crop',
    features: [
      'Video workout library',
      'At-center group classes',
      'Personalized routines',
      'Progress tracking',
      'Community support',
      'Mobile app access',
    ],
  },
  {
    id: 'yoga',
    name: 'Yoga & Meditation',
    displayName: 'PRO',
    description: 'Premium gym access with personal trainer sessions',
    icon: <Leaf className="w-6 h-6" />,
    color: 'from-slate-700 to-slate-800',
    accentColor: '#F8FAFC',
    image: 'https://images.unsplash.com/photo-1506126613408-eca07ce68773?w=1200&h=600&fit=crop',
    features: [
      'All PRO gyms access',
      '2 Sessions/month with trainer',
      'Daily yoga sessions',
      'Meditation classes',
      'At-home live workouts',
      'Flexibility training',
    ],
  },
  {
    id: 'gym',
    name: 'Offline Gym Access',
    displayName: 'SELECT',
    description: 'One center of choice with limited sessions at others',
    icon: <Dumbbell className="w-6 h-6" />,
    color: 'from-slate-600 to-slate-700',
    accentColor: '#E2E8F0',
    image: 'https://images.unsplash.com/photo-1534438327276-14e5300c3a48?w=1200&h=600&fit=crop',
    features: [
      'One center of choice',
      'Limited sessions at other centers',
      '24/7 Gym access',
      'At-home live workouts',
      'Group fitness classes',
      'Nutrition guidance',
    ],
  },
];

const PLAN_DURATIONS: PlanDuration[] = [
  { id: 'monthly', name: 'Monthly', months: 1, label: '1 Month' },
  { id: 'yearly', name: 'Yearly', months: 12, label: '12 Months' },
];

// Base prices per month for each plan
const BASE_PRICES: Record<string, number> = {
  home: 299,
  yoga: 349,
  gym: 499,
};

// Discount multipliers for longer durations (as percentage of base * months)
const DURATION_DISCOUNTS: Record<string, number> = {
  monthly: 100, // No discount
  yearly: 70, // 30% discount
};

export function MembershipPlans() {
  const [selectedPlanType, setSelectedPlanType] = useState<string>('home');
  const [selectedDuration, setSelectedDuration] = useState<string>('monthly');
  const [purchasing, setPurchasing] = useState<string | null>(null);
  const [loading, setLoading] = useState(true);
  const [currentMembership, setCurrentMembership] = useState<any>(null);
  const [loadError, setLoadError] = useState<string | null>(null);

  useEffect(() => {
    const load = async () => {
      try {
        setLoadError(null);
        const [membership, profile] = await Promise.all([
          memberService.getMembership().catch(() => null),
          memberService.getProfile().catch(() => null),
        ]);

        const planFromMembership = membership?.membership_plan ?? null;
        const planFromProfile = profile?.membership_plan ?? null;

        const pickActivePlan = (plan: any) => {
          if (!plan) return null;
          if (plan?.is_active === false) return null;
          if (!plan?.valid_till) return plan;
          const dt = new Date(plan.valid_till);
          if (!Number.isFinite(dt.getTime())) return plan;
          return dt.getTime() >= Date.now() ? plan : null;
        };

        const pickedPlan =
          pickActivePlan(planFromMembership) ?? pickActivePlan(planFromProfile) ?? null;

        if (pickedPlan) {
          setCurrentMembership({
            member_id: membership?.member_id ?? profile?.id ?? 'me',
            membership_plan: pickedPlan,
            status: 'Active',
            is_active: true,
          });
        } else {
          // Keep the membership endpoint payload if present; else fall back to profile
          setCurrentMembership(membership ?? profile ?? null);
        }
      } catch (e: any) {
        console.error('Failed to load membership:', e);
        setCurrentMembership(null);
        const message =
          e?.response?.data?.detail ||
          e?.message ||
          'Failed to load membership';
        setLoadError(String(message));
        toast.error(String(message));
      } finally {
        setLoading(false);
      }
    };
    load();
  }, []);

  const activeMembership = useMemo(() => {
    const plan = currentMembership?.membership_plan ?? currentMembership?.current_membership ?? null;
    if (!plan) return null;

    // Be permissive with backend shapes: determine activeness from plan fields first,
    // then fall back to top-level flags/status.
    const validTill = plan?.valid_till ? new Date(plan.valid_till) : null;
    const hasValidTill = !!validTill && Number.isFinite(validTill.getTime());
    const isExpired = hasValidTill ? validTill!.getTime() < Date.now() : false;

    const planIsActive = plan?.is_active !== false;
    const topLevelIsActive =
      typeof currentMembership?.is_active === 'boolean' ? currentMembership.is_active : true;
    const statusText = String(currentMembership?.status ?? '').toLowerCase();
    const statusSaysExpired = statusText.includes('expired');

    if (!planIsActive || !topLevelIsActive || statusSaysExpired || isExpired) return null;
    return plan;
  }, [currentMembership]);

  const calculatePrice = (planId: string, durationId: string) => {
    const basePrice = BASE_PRICES[planId];
    const duration = PLAN_DURATIONS.find(d => d.id === durationId);
    const discountPercent = DURATION_DISCOUNTS[durationId];

    if (!duration) return { price: 0, original: 0, savings: 0 };

    const originalPrice = basePrice * duration.months;
    const finalPrice = Math.round((originalPrice * discountPercent) / 100);
    const savings = originalPrice - finalPrice;

    return {
      price: finalPrice,
      original: originalPrice,
      savings: savings,
      savingsPercent: Math.round((savings / originalPrice) * 100),
    };
  };

  const handlePurchase = async (planId: string, durationId: string) => {
    try {
      setPurchasing(`${planId}-${durationId}`);

      if (activeMembership) {
        toast.error('You already have an active membership. You can change/renew after it expires.');
        return;
      }

      // Map UI plans to backend tiers
      const tier =
        planId === 'home' ? 'elite' : planId === 'yoga' ? 'premium' : 'standard';

      await memberService.purchaseMembership({
        tier: tier as any,
        duration: durationId as any,
      });

      toast.success('Membership purchased successfully');
      const membership = await memberService.getMembership().catch(() => null);
      setCurrentMembership(membership);
    } catch (error) {
      console.error('Purchase failed:', error);
      toast.error('Failed to purchase plan');
    } finally {
      setPurchasing(null);
    }
  };

  const currentPlanType = PLAN_TYPES.find(p => p.id === selectedPlanType);
  const currentPrice = calculatePrice(selectedPlanType, selectedDuration);

  if (loading) {
    return (
      <div className="min-h-screen bg-slate-950 text-white py-8 px-4">
        <div className="max-w-7xl mx-auto flex items-center justify-center py-24">
          <Loader2 className="h-8 w-8 animate-spin text-white" />
        </div>
      </div>
    );
  }

  if (loadError) {
    return (
      <div className="min-h-screen bg-slate-950 text-white py-8 px-4">
        <div className="max-w-7xl mx-auto mb-12">
          <p className="text-slate-400 text-sm tracking-widest uppercase mb-2">MEMBERSHIP</p>
          <h1 className="text-5xl font-bold text-white mb-4">Membership</h1>
          <p className="text-slate-300 text-lg max-w-2xl">
            We couldn&apos;t load your membership right now.
          </p>
        </div>
        <div className="max-w-7xl mx-auto border border-rose-500/30 bg-rose-500/10 rounded-2xl p-6">
          <div className="flex items-start gap-3">
            <AlertCircle className="w-5 h-5 text-rose-200 mt-0.5" />
            <div>
              <div className="font-semibold">Error</div>
              <div className="text-sm text-rose-100/80 mt-1">{loadError}</div>
            </div>
          </div>
        </div>
      </div>
    );
  }

  if (activeMembership) {
    const validTillDate = activeMembership.valid_till ? new Date(activeMembership.valid_till) : null;
    const purchasedAtDate = activeMembership.purchased_at ? new Date(activeMembership.purchased_at) : null;
    const daysRemaining =
      validTillDate && Number.isFinite(validTillDate.getTime())
        ? Math.max(Math.ceil((validTillDate.getTime() - Date.now()) / (1000 * 60 * 60 * 24)), 0)
        : null;

    const featureItems: string[] = (() => {
      const features = activeMembership.features;
      if (!features) return [];
      if (Array.isArray(features)) return features.filter((v) => typeof v === 'string') as string[];
      if (typeof features === 'object') {
        const description = (features as any).description;
        const picked = Object.entries(features as any)
          .filter(([k, v]) => k !== 'description' && (v === true || (typeof v === 'string' && v.trim())))
          .map(([k, v]) => (v === true ? k.replace(/_/g, ' ') : `${k.replace(/_/g, ' ')}: ${String(v)}`));
        return (description ? [String(description), ...picked] : picked).slice(0, 10);
      }
      return [];
    })();

    return (
      <div className="min-h-screen bg-slate-950 text-white py-8 px-4">
        <div className="max-w-7xl mx-auto mb-12">
          <p className="text-slate-400 text-sm tracking-widest uppercase mb-2">MEMBERSHIP</p>
          <h1 className="text-5xl font-bold text-white mb-4">Your Current Plan</h1>
          <p className="text-slate-300 text-lg max-w-2xl">
            Your purchased membership stays active until it expires.
          </p>
        </div>

        <div className="max-w-7xl mx-auto border border-emerald-500/30 bg-emerald-500/10 rounded-2xl p-6">
          <div className="flex items-start justify-between gap-4 flex-wrap">
            <div>
              <div className="text-sm text-emerald-100/80">Active membership</div>
              <div className="text-2xl font-bold capitalize mt-1">
                {activeMembership.tier} ({activeMembership.duration})
              </div>
              <div className="grid grid-cols-1 sm:grid-cols-2 gap-3 mt-4">
                <div className="bg-black/20 rounded-lg p-3 border border-emerald-500/20">
                  <div className="text-xs text-emerald-100/70">Valid till</div>
                  <div className="font-semibold text-emerald-50">
                    {validTillDate && Number.isFinite(validTillDate.getTime())
                      ? validTillDate.toLocaleDateString()
                      : '—'}
                  </div>
                </div>
                <div className="bg-black/20 rounded-lg p-3 border border-emerald-500/20">
                  <div className="text-xs text-emerald-100/70">Days remaining</div>
                  <div className="font-semibold text-emerald-50">
                    {typeof daysRemaining === 'number' ? daysRemaining : '—'}
                  </div>
                </div>
                <div className="bg-black/20 rounded-lg p-3 border border-emerald-500/20">
                  <div className="text-xs text-emerald-100/70">Purchased at</div>
                  <div className="font-semibold text-emerald-50">
                    {purchasedAtDate && Number.isFinite(purchasedAtDate.getTime())
                      ? purchasedAtDate.toLocaleString()
                      : '—'}
                  </div>
                </div>
                <div className="bg-black/20 rounded-lg p-3 border border-emerald-500/20">
                  <div className="text-xs text-emerald-100/70">Amount</div>
                  <div className="font-semibold text-emerald-50">
                    {typeof activeMembership.amount === 'number' ? `₹${activeMembership.amount}` : '—'}
                  </div>
                </div>
              </div>

              {featureItems.length > 0 ? (
                <div className="mt-5">
                  <div className="text-xs text-emerald-100/70 mb-2">Plan features</div>
                  <ul className="grid grid-cols-1 md:grid-cols-2 gap-2">
                    {featureItems.map((f) => (
                      <li key={f} className="text-sm text-emerald-50/90 flex items-start gap-2">
                        <Check className="w-4 h-4 text-emerald-200 mt-0.5 flex-shrink-0" />
                        <span className="capitalize">{f}</span>
                      </li>
                    ))}
                  </ul>
                </div>
              ) : null}
              {typeof activeMembership.amount === 'number' ? (
                null
              ) : null}
              <div className="text-xs text-emerald-100/60 mt-3">
                Plan purchase is disabled until expiry to prevent multiple purchases.
              </div>
            </div>

            <Button disabled className="h-12 bg-slate-900 text-emerald-200 font-bold">
              Membership Active
            </Button>
          </div>
        </div>
      </div>
    );
  }

  return (
    <div className="min-h-screen bg-slate-950 text-white py-8 px-4">
      {/* Header */}
      <div className="max-w-7xl mx-auto mb-12">
        <p className="text-slate-400 text-sm tracking-widest uppercase mb-2">CHOOSE YOUR FITNESS PLAN</p>
        <h1 className="text-5xl font-bold text-white mb-4">Unlimited Access Plans</h1>
        <p className="text-slate-300 text-lg max-w-2xl">
          Select from our premium fitness plans tailored to your lifestyle and goals
        </p>
      </div>

      {/* Main Hero Cards - Plan Selection */}
      <div className="max-w-7xl mx-auto mb-16">
        <div className="grid grid-cols-1 md:grid-cols-3 gap-6 mb-8">
          {PLAN_TYPES.map((plan) => (
            <button
              key={plan.id}
              onClick={() => {
                setSelectedPlanType(plan.id);
                setSelectedDuration('monthly');
              }}
              className={`relative group rounded-2xl overflow-hidden transition-all transform hover:scale-105 cursor-pointer h-96 ${
                selectedPlanType === plan.id
                  ? 'ring-4 ring-offset-2 ring-offset-slate-950 shadow-2xl'
                  : 'ring-2 ring-slate-700'
              } ring-yellow-400`}
            >
              {/* Background Image with Overlay */}
              <div className="absolute inset-0">
                <img
                  src={plan.image}
                  alt={plan.name}
                  className="w-full h-full object-cover"
                />
                <div className="absolute inset-0 bg-gradient-to-b from-black/20 via-black/40 to-black/70" />
              </div>

              {/* Content Overlay */}
              <div className="relative h-full flex flex-col justify-between p-8 z-10">
                {/* Top - Plan Badge */}
                <div>
                  <p className="text-sm font-semibold text-slate-300 tracking-widest uppercase mb-3 opacity-80">
                    unlimited access to
                  </p>
                </div>

                {/* Middle - Plan Name */}
                <div className="flex-1 flex items-end mb-4">
                  <h2
                    className="text-6xl font-black leading-tight"
                    style={{ color: plan.accentColor }}
                  >
                    {plan.displayName}
                  </h2>
                </div>

                {/* Bottom - Description & CTA */}
                <div>
                  <p className="text-slate-100 text-sm font-medium mb-6 line-clamp-2">
                    {plan.description}
                  </p>
                  <div className="flex items-center justify-between">
                    <div className="flex items-center gap-2">
                      <span className="text-xs text-slate-300 font-semibold">
                        {selectedPlanType === plan.id ? '✓ SELECTED' : 'TAP TO SELECT'}
                      </span>
                    </div>
                    {selectedPlanType === plan.id && (
                      <div className="w-6 h-6 bg-white rounded-full flex items-center justify-center">
                        <Check className="w-4 h-4 text-slate-950" />
                      </div>
                    )}
                  </div>
                </div>
              </div>
            </button>
          ))}
        </div>
      </div>

      {/* Duration & Pricing Section */}
      <div className="max-w-7xl mx-auto">
        <h2 className="text-2xl font-bold text-white mb-6">Select Duration & Get Started</h2>
        <div className="grid grid-cols-2 md:grid-cols-4 gap-4 mb-12">
          {PLAN_DURATIONS.map((duration) => {
            const pricing = calculatePrice(selectedPlanType, duration.id);
            const savingsPercent =
              DURATION_DISCOUNTS[duration.id] < 100
                ? Math.round(((100 - DURATION_DISCOUNTS[duration.id]) * 100) / 100)
                : 0;

            return (
              <button
                key={duration.id}
                onClick={() => setSelectedDuration(duration.id)}
                className={`rounded-xl p-6 transition-all transform hover:scale-105 ${
                  selectedDuration === duration.id
                    ? 'bg-yellow-400 text-slate-950 ring-2 ring-yellow-300 shadow-xl'
                    : 'bg-slate-800 text-white border border-slate-700 hover:border-slate-600'
                }`}
              >
                <div className={`font-bold text-lg ${selectedDuration === duration.id ? '' : ''}`}>
                  {duration.label}
                </div>
                <div className={`text-sm opacity-80 my-2 ${selectedDuration === duration.id ? '' : ''}`}>
                  {duration.months === 1 ? 'Billed Monthly' : `${duration.months}-Month Plan`}
                </div>
                <div className="text-2xl font-black">₹{pricing.price}</div>
                {savingsPercent > 0 && (
                  <div className={`text-xs mt-2 font-semibold ${
                    selectedDuration === duration.id ? 'text-slate-700' : 'text-green-400'
                  }`}>
                    Save {savingsPercent}%
                  </div>
                )}
              </button>
            );
          })}
        </div>

        {/* Plan Features */}
        <div className="bg-slate-800 rounded-xl p-8 mb-12 border border-slate-700">
          <h2 className="text-2xl font-bold text-white mb-6">What's Included in {PLAN_TYPES.find(p => p.id === selectedPlanType)?.displayName}</h2>
          <div className="grid grid-cols-1 md:grid-cols-2 gap-4">
            {currentPlanType?.features.map((feature, idx) => (
              <div key={idx} className="flex items-start gap-3">
                <Check className="w-6 h-6 text-yellow-400 flex-shrink-0 mt-0.5" />
                <span className="text-white text-sm font-medium">{feature}</span>
              </div>
            ))}
          </div>
        </div>

        {/* Order Summary Card */}
        <div className="bg-gradient-to-r from-yellow-400 to-yellow-500 rounded-xl p-8 text-slate-950 mb-12 shadow-2xl">
          <h2 className="font-bold text-2xl mb-6">Order Summary</h2>

          <div className="space-y-3 mb-6 bg-white/20 p-4 rounded-lg">
            <div className="flex justify-between items-center">
              <span className="font-semibold">Plan:</span>
              <span className="font-bold uppercase">{PLAN_TYPES.find(p => p.id === selectedPlanType)?.displayName}</span>
            </div>
            <div className="flex justify-between items-center">
              <span className="font-semibold">Duration:</span>
              <span className="font-bold">{PLAN_DURATIONS.find(d => d.id === selectedDuration)?.label}</span>
            </div>

            {currentPrice.savings > 0 && (
              <div className="flex justify-between items-center border-t border-white/30 pt-3">
                <span className="font-semibold">You Save:</span>
                <span className="font-bold text-green-700">₹{currentPrice.savings}</span>
              </div>
            )}

            <div className="flex justify-between items-center border-t border-white/30 pt-3 text-lg">
              <span className="font-black">Total Price:</span>
              <span className="font-black text-2xl">₹{currentPrice.price}</span>
            </div>
          </div>

          <Button
            onClick={() => handlePurchase(selectedPlanType, selectedDuration)}
            disabled={
              loading ||
              !!activeMembership ||
              purchasing === `${selectedPlanType}-${selectedDuration}`
            }
            className="w-full h-12 bg-slate-950 text-yellow-400 font-bold hover:bg-slate-900 transition-colors"
          >
            {purchasing === `${selectedPlanType}-${selectedDuration}` ? (
              <>
                <Loader2 className="w-4 h-4 mr-2 animate-spin" />
                Processing...
              </>
            ) : (
              activeMembership ? 'Membership Active' : 'Confirm & Continue to Payment'
            )}
          </Button>
        </div>

        {/* Trust Signals */}
        <div className="grid grid-cols-1 md:grid-cols-3 gap-6 mb-12">
          <div className="bg-slate-800 border border-slate-700 rounded-xl p-6">
            <div className="flex items-start gap-4">
              <Check className="w-6 h-6 text-yellow-400 flex-shrink-0 mt-1" />
              <div>
                <h3 className="font-bold text-white mb-2">Auto Renewal</h3>
                <p className="text-slate-300 text-sm">
                  Your plan automatically renews, giving you uninterrupted fitness access.
                </p>
              </div>
            </div>
          </div>

          <div className="bg-slate-800 border border-slate-700 rounded-xl p-6">
            <div className="flex items-start gap-4">
              <Check className="w-6 h-6 text-yellow-400 flex-shrink-0 mt-1" />
              <div>
                <h3 className="font-bold text-white mb-2">7-Day Money Back</h3>
                <p className="text-slate-300 text-sm">
                  Not satisfied? Get a full refund within 7 days, no questions asked.
                </p>
              </div>
            </div>
          </div>

          <div className="bg-slate-800 border border-slate-700 rounded-xl p-6">
            <div className="flex items-start gap-4">
              <Check className="w-6 h-6 text-yellow-400 flex-shrink-0 mt-1" />
              <div>
                <h3 className="font-bold text-white mb-2">Pause Anytime</h3>
                <p className="text-slate-300 text-sm">
                  Pause your membership for up to 3 months without losing it.
                </p>
              </div>
            </div>
          </div>
        </div>

        {/* Pricing Comparison Table */}
        <div className="bg-slate-800 rounded-xl overflow-hidden border border-slate-700 mb-12">
          <div className="p-8 border-b border-slate-700">
            <h2 className="text-2xl font-bold text-white">Complete Pricing Breakdown</h2>
          </div>

          <div className="overflow-x-auto">
            <table className="w-full">
              <thead className="bg-slate-700">
                <tr>
                  <th className="px-6 py-4 text-left font-bold text-white">Duration</th>
                  {PLAN_TYPES.map((plan) => (
                    <th key={plan.id} className="px-6 py-4 text-center font-bold text-white">
                      <div className="text-yellow-400 text-sm uppercase tracking-wide">{plan.displayName}</div>
                      <div className="text-xs text-slate-300">{plan.name}</div>
                    </th>
                  ))}
                </tr>
              </thead>
              <tbody className="divide-y divide-slate-700">
                {PLAN_DURATIONS.map((duration) => (
                  <tr key={duration.id} className="hover:bg-slate-700/50">
                    <td className="px-6 py-4 font-bold text-white">{duration.label}</td>
                    {PLAN_TYPES.map((plan) => {
                      const pricing = calculatePrice(plan.id, duration.id);
                      return (
                        <td key={`${plan.id}-${duration.id}`} className="px-6 py-4 text-center">
                          <div className="font-bold text-white text-lg">₹{pricing.price}</div>
                          {pricing.savings > 0 && (
                            <div className="text-xs text-green-400 font-semibold">
                              Save ₹{pricing.savings}
                            </div>
                          )}
                        </td>
                      );
                    })}
                  </tr>
                ))}
              </tbody>
            </table>
          </div>
        </div>

        {/* FAQ Section */}
        <div className="bg-slate-800 rounded-xl p-8 border border-slate-700">
          <h2 className="text-2xl font-bold text-white mb-6">Frequently Asked Questions</h2>

          <div className="space-y-4">
            <details className="group bg-slate-700/50 rounded-lg p-4 cursor-pointer hover:bg-slate-700 transition">
              <summary className="flex items-center justify-between font-semibold text-white">
                <span>Can I combine multiple plans?</span>
                <span className="text-yellow-400">+</span>
              </summary>
              <p className="text-slate-300 text-sm mt-4 ml-4">
                Yes! You can have multiple plans active simultaneously. For example, combine Home Workout with Yoga for maximum flexibility.
              </p>
            </details>

            <details className="group bg-slate-700/50 rounded-lg p-4 cursor-pointer hover:bg-slate-700 transition">
              <summary className="flex items-center justify-between font-semibold text-white">
                <span>What happens if I cancel mid-month?</span>
                <span className="text-yellow-400">+</span>
              </summary>
              <p className="text-slate-300 text-sm mt-4 ml-4">
                You'll have access until the end of your billing period. We recommend pausing instead to retain your membership benefits.
              </p>
            </details>

            <details className="group bg-slate-700/50 rounded-lg p-4 cursor-pointer hover:bg-slate-700 transition">
              <summary className="flex items-center justify-between font-semibold text-white">
                <span>Can I upgrade or downgrade?</span>
                <span className="text-yellow-400">+</span>
              </summary>
              <p className="text-slate-300 text-sm mt-4 ml-4">
                Yes! Change your plan anytime. Upgrading charges the difference; downgrading credits your account.
              </p>
            </details>

            <details className="group bg-slate-700/50 rounded-lg p-4 cursor-pointer hover:bg-slate-700 transition">
              <summary className="flex items-center justify-between font-semibold text-white">
                <span>Is there a free trial?</span>
                <span className="text-yellow-400">+</span>
              </summary>
              <p className="text-slate-300 text-sm mt-4 ml-4">
                We offer a 7-day money-back guarantee, so you can try any plan risk-free for a full week!
              </p>
            </details>
          </div>
        </div>
      </div>
    </div>
  );
}
