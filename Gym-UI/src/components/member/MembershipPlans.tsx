import React, { useState } from 'react';
import { Button } from '@/components/ui/button';
import { toast } from 'sonner';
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
  description: string;
  icon: React.ReactNode;
  color: string;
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
    description: 'Fitness from the comfort of your home',
    icon: <Home className="w-6 h-6" />,
    color: 'from-blue-500 to-blue-600',
    image: 'https://images.unsplash.com/photo-1571902943202-507ec2618e8f?w=800&q=80',
    features: [
      'Video workout library',
      'Personalized routines',
      'Progress tracking',
      'Community support',
      'Mobile app access',
      'No equipment needed',
    ],
  },
  {
    id: 'yoga',
    name: 'Yoga & Meditation',
    description: 'Flexibility, strength, and inner peace',
    icon: <Leaf className="w-6 h-6" />,
    color: 'from-green-500 to-green-600',
    image: 'https://images.unsplash.com/photo-1506126613408-eca07ce68773?w=800&q=80',
    features: [
      'Daily yoga sessions',
      'Meditation classes',
      'Breathing exercises',
      'Flexibility training',
      'Mind-body connection',
      'Beginner to advanced',
    ],
  },
  {
    id: 'gym',
    name: 'Offline Gym Access',
    description: 'Full access to our modern gym facility',
    icon: <Dumbbell className="w-6 h-6" />,
    color: 'from-purple-500 to-purple-600',
    image: 'https://images.unsplash.com/photo-1534438327276-14e5300c3a48?w=800&q=80',
    features: [
      '24/7 Gym access',
      'Premium equipment',
      'Personal trainer (2x/month)',
      'Locker & shower',
      'Group fitness classes',
      'Nutrition guidance',
    ],
  },
];

const PLAN_DURATIONS: PlanDuration[] = [
  { id: 'monthly', name: 'Monthly', months: 1, label: '1 Month' },
  { id: 'quarterly', name: 'Quarterly', months: 3, label: '3 Months' },
  { id: 'half_yearly', name: 'Half-Yearly', months: 6, label: '6 Months' },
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
  quarterly: 92, // 8% discount
  half_yearly: 82, // 18% discount
  yearly: 70, // 30% discount
};

export function MembershipPlans() {
  const [selectedPlanType, setSelectedPlanType] = useState<string>('home');
  const [selectedDuration, setSelectedDuration] = useState<string>('monthly');
  const [purchasing, setPurchasing] = useState<string | null>(null);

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
      const pricing = calculatePrice(planId, durationId);
      
      toast.success(`${planId.charAt(0).toUpperCase() + planId.slice(1)} - ${durationId} plan purchased!`);
      
      // Simulate purchase
      setTimeout(() => {
        toast.info('Membership activated! Check your email for details.');
        window.location.reload();
      }, 2000);
    } catch (error) {
      console.error('Purchase failed:', error);
      toast.error('Failed to purchase plan');
    } finally {
      setPurchasing(null);
    }
  };

  const currentPlanType = PLAN_TYPES.find(p => p.id === selectedPlanType);
  const currentPrice = calculatePrice(selectedPlanType, selectedDuration);

  return (
    <div className="px-4 py-6 space-y-8">
      {/* Header */}
      <div>
        <p className="text-muted-foreground text-sm">Membership</p>
        <h1 className="text-3xl font-bold text-foreground">Choose Your Plan</h1>
        <p className="text-muted-foreground mt-2">
          Select from our premium fitness plans tailored to your lifestyle
        </p>
      </div>

      {/* Plan Type Selection */}
      <div className="space-y-4">
        <h2 className="font-semibold text-foreground">1. Select Plan Type</h2>
        <div className="grid grid-cols-3 gap-4 w-full">
          {PLAN_TYPES.map((plan) => (
            <button
              key={plan.id}
              onClick={() => {
                setSelectedPlanType(plan.id);
                setSelectedDuration('monthly');
              }}
              className={`rounded-xl overflow-hidden transition-all ${
                selectedPlanType === plan.id
                  ? 'ring-2 ring-secondary shadow-xl'
                  : 'hover:shadow-lg'
              }`}
            >
              {/* Image Section */}
              <div className="relative w-full h-40 overflow-hidden bg-gray-200">
                <img
                  src={plan.image}
                  alt={plan.name}
                  className="w-full h-full object-cover hover:scale-105 transition-transform duration-300"
                />
                <div className="absolute inset-0 bg-gradient-to-b from-transparent to-black/30" />
              </div>

              {/* Content Section */}
              <div
                className={`p-3 ${
                  selectedPlanType === plan.id
                    ? `bg-gradient-to-r ${plan.color} text-white`
                    : 'bg-card text-foreground'
                }`}
              >
                <div className="flex items-start justify-between gap-2">
                  <div className="flex items-start gap-2 flex-1">
                    <div
                      className={`mt-0.5 flex-shrink-0 ${
                        selectedPlanType === plan.id ? 'text-white' : 'text-secondary'
                      }`}
                    >
                      {plan.icon}
                    </div>
                    <div className="text-left">
                      <h3 className="font-semibold text-sm">{plan.name}</h3>
                      <p className="text-xs opacity-90 line-clamp-1">{plan.description}</p>
                    </div>
                  </div>
                  {selectedPlanType === plan.id && (
                    <Check className="w-4 h-4 flex-shrink-0 mt-0.5" />
                  )}
                </div>
              </div>
            </button>
          ))}
        </div>
      </div>

      {/* Duration Selection */}
      <div className="space-y-4">
        <h2 className="font-semibold text-foreground">2. Select Duration</h2>
        <div className="grid grid-cols-2 gap-3">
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
                className={`rounded-lg p-4 transition-all text-left ${
                  selectedDuration === duration.id
                    ? 'bg-secondary text-secondary-foreground border-2 border-secondary ring-2 ring-secondary/50'
                    : 'bg-card border-2 border-border hover:border-secondary/50'
                }`}
              >
                <div className="font-semibold">{duration.label}</div>
                <div className="text-sm opacity-80">₹{pricing.price}</div>
                {savingsPercent > 0 && (
                  <div className="text-xs mt-1 flex items-center gap-1 text-green-600">
                    <TrendingDown className="w-3 h-3" />
                    Save {savingsPercent}%
                  </div>
                )}
              </button>
            );
          })}
        </div>
      </div>

      {/* Plan Features */}
      <div className="bg-card rounded-xl p-6 space-y-4">
        <h2 className="font-semibold text-foreground">Features Included</h2>
        <div className="grid grid-cols-1 md:grid-cols-2 gap-3">
          {currentPlanType?.features.map((feature, idx) => (
            <div key={idx} className="flex items-center gap-3">
              <Check className="w-5 h-5 text-green-600 flex-shrink-0" />
              <span className="text-foreground text-sm">{feature}</span>
            </div>
          ))}
        </div>
      </div>

      {/* Pricing Summary */}
      <div className="bg-gradient-to-r from-secondary to-secondary/80 rounded-xl p-6 text-secondary-foreground space-y-4">
        <h2 className="font-semibold text-lg">Order Summary</h2>

        <div className="space-y-2">
          <div className="flex justify-between items-center">
            <span>Plan:</span>
            <span className="font-medium capitalize">{selectedPlanType} ({selectedDuration})</span>
          </div>
          <div className="flex justify-between items-center">
            <span>Duration:</span>
            <span className="font-medium">
              {PLAN_DURATIONS.find(d => d.id === selectedDuration)?.label}
            </span>
          </div>

          {currentPrice.savings > 0 && (
            <div className="flex justify-between items-center text-green-100">
              <span>You Save:</span>
              <span className="font-medium">₹{currentPrice.savings}</span>
            </div>
          )}

          <div className="border-t border-secondary-foreground/20 pt-2 flex justify-between items-center text-lg">
            <span className="font-semibold">Total Price:</span>
            <span className="font-bold">₹{currentPrice.price}</span>
          </div>
        </div>

        <Button
          onClick={() => handlePurchase(selectedPlanType, selectedDuration)}
          disabled={purchasing === `${selectedPlanType}-${selectedDuration}`}
          className="w-full h-12 bg-white text-secondary font-semibold hover:bg-gray-100"
        >
          {purchasing === `${selectedPlanType}-${selectedDuration}` ? (
            <>
              <Loader2 className="w-4 h-4 mr-2 animate-spin" />
              Processing...
            </>
          ) : (
            'Continue to Payment'
          )}
        </Button>
      </div>

      {/* Information Boxes */}
      <div className="grid grid-cols-1 md:grid-cols-3 gap-4">
        <div className="bg-blue-50 border border-blue-200 rounded-lg p-4">
          <div className="flex items-start gap-3">
            <AlertCircle className="w-5 h-5 text-blue-600 flex-shrink-0 mt-0.5" />
            <div>
              <h3 className="font-semibold text-blue-900 text-sm">Auto Renewal</h3>
              <p className="text-xs text-blue-700 mt-1">
                Your plan will automatically renew at the end of each billing period.
              </p>
            </div>
          </div>
        </div>

        <div className="bg-green-50 border border-green-200 rounded-lg p-4">
          <div className="flex items-start gap-3">
            <Check className="w-5 h-5 text-green-600 flex-shrink-0 mt-0.5" />
            <div>
              <h3 className="font-semibold text-green-900 text-sm">Money-Back Guarantee</h3>
              <p className="text-xs text-green-700 mt-1">
                Not satisfied? Get a full refund within 7 days, no questions asked.
              </p>
            </div>
          </div>
        </div>

        <div className="bg-purple-50 border border-purple-200 rounded-lg p-4">
          <div className="flex items-start gap-3">
            <Dumbbell className="w-5 h-5 text-purple-600 flex-shrink-0 mt-0.5" />
            <div>
              <h3 className="font-semibold text-purple-900 text-sm">Pause Anytime</h3>
              <p className="text-xs text-purple-700 mt-1">
                Pause your membership for up to 3 months without cancelling.
              </p>
            </div>
          </div>
        </div>
      </div>

      {/* Comparison Table */}
      <div className="bg-card rounded-xl overflow-hidden">
        <div className="p-6 border-b border-border">
          <h2 className="font-semibold text-foreground">Pricing Comparison</h2>
        </div>

        <div className="overflow-x-auto">
          <table className="w-full">
            <thead className="bg-muted">
              <tr>
                <th className="px-6 py-3 text-left text-sm font-semibold text-foreground">Duration</th>
                {PLAN_TYPES.map((plan) => (
                  <th key={plan.id} className="px-6 py-3 text-center text-sm font-semibold text-foreground capitalize">
                    {plan.name}
                  </th>
                ))}
              </tr>
            </thead>
            <tbody>
              {PLAN_DURATIONS.map((duration) => (
                <tr key={duration.id} className="border-t border-border hover:bg-muted/50">
                  <td className="px-6 py-4 font-medium text-foreground">{duration.label}</td>
                  {PLAN_TYPES.map((plan) => {
                    const pricing = calculatePrice(plan.id, duration.id);
                    return (
                      <td key={`${plan.id}-${duration.id}`} className="px-6 py-4 text-center">
                        <div className="font-semibold text-foreground">₹{pricing.price}</div>
                        {pricing.savings > 0 && (
                          <div className="text-xs text-green-600">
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

      {/* FAQ */}
      <div className="bg-card rounded-xl p-6 space-y-4">
        <h2 className="font-semibold text-foreground text-lg">Frequently Asked Questions</h2>

        <div className="space-y-4">
          <details className="group">
            <summary className="cursor-pointer font-medium text-foreground hover:text-secondary flex items-center gap-2">
              <span>Can I combine multiple plans?</span>
            </summary>
            <p className="text-muted-foreground text-sm mt-3 ml-6">
              Yes! You can have multiple plans active simultaneously. For example, you could have both Home Workout and Yoga plans at the same time.
            </p>
          </details>

          <details className="group">
            <summary className="cursor-pointer font-medium text-foreground hover:text-secondary flex items-center gap-2">
              <span>What happens if I cancel mid-month?</span>
            </summary>
            <p className="text-muted-foreground text-sm mt-3 ml-6">
              You'll have access until the end of your billing period. We don't offer pro-rata refunds, but you can pause for up to 3 months instead.
            </p>
          </details>

          <details className="group">
            <summary className="cursor-pointer font-medium text-foreground hover:text-secondary flex items-center gap-2">
              <span>Can I upgrade or downgrade my plan?</span>
            </summary>
            <p className="text-muted-foreground text-sm mt-3 ml-6">
              Yes! You can change your plan type or duration anytime. If you upgrade, we'll charge the difference. If you downgrade, we'll credit your account.
            </p>
          </details>

          <details className="group">
            <summary className="cursor-pointer font-medium text-foreground hover:text-secondary flex items-center gap-2">
              <span>Is there a free trial?</span>
            </summary>
            <p className="text-muted-foreground text-sm mt-3 ml-6">
              We offer a 7-day money-back guarantee on all plans, so essentially you can try risk-free for a week.
            </p>
          </details>
        </div>
      </div>
    </div>
  );
}
