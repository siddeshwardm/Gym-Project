import React, { useState, useEffect } from 'react';
import { adminService } from '@/api/adminService';
import { Avatar } from '@/components/mobile/Avatar';
import { Button } from '@/components/ui/button';
import { Input } from '@/components/ui/input';
import { Card } from '@/components/ui/card';
import { toast } from 'sonner';
import {
  Loader2,
  UserCheck,
  Search,
  Calendar,
  TrendingUp,
  Users,
  Clock,
  ChevronRight,
  X,
  QrCode,
} from 'lucide-react';
import type { User } from '@/types/gym';
import { format, parseISO } from 'date-fns';

interface AttendanceRecord {
  id: string;
  member_id: string;
  timestamp: string;
}

interface TodayAttendanceResponse {
  attendances: AttendanceRecord[];
  total: number;
}

interface MemberAttendanceResponse {
  attendances: AttendanceRecord[];
  total: number;
}

export function AdminAttendance() {
  const [todayAttendance, setTodayAttendance] = useState<TodayAttendanceResponse | null>(null);
  const [allMembers, setAllMembers] = useState<User[]>([]);
  const [loading, setLoading] = useState(true);
  const [searchQuery, setSearchQuery] = useState('');
  const [selectedMember, setSelectedMember] = useState<User | null>(null);
  const [memberAttendance, setMemberAttendance] = useState<MemberAttendanceResponse | null>(null);
  const [loadingMemberAttendance, setLoadingMemberAttendance] = useState(false);

  useEffect(() => {
    fetchData();
    // Auto-refresh every 30 seconds
    const interval = setInterval(fetchData, 30000);
    return () => clearInterval(interval);
  }, []);

  const fetchData = async () => {
    setLoading(true);
    try {
      const [attendanceData, membersData] = await Promise.all([
        adminService.getTodayAttendance(),
        adminService.getAllUsers('member'),
      ]);
      setTodayAttendance(attendanceData);
      setAllMembers(membersData || []);
    } catch (err) {
      console.error('Failed to fetch attendance:', err);
      toast.error('Failed to load attendance data');
    } finally {
      setLoading(false);
    }
  };

  const handleViewMemberAttendance = async (member: User) => {
    setSelectedMember(member);
    setLoadingMemberAttendance(true);
    try {
      const data = await adminService.getMemberAttendance(member.id);
      setMemberAttendance(data);
    } catch (err: any) {
      toast.error('Failed to load member attendance', {
        description: err.response?.data?.detail || 'Please try again',
      });
      console.error('Error fetching member attendance:', err);
    } finally {
      setLoadingMemberAttendance(false);
    }
  };

  const getMemberName = (memberId: string) => {
    const member = allMembers.find((u) => u.id === memberId);
    return member?.name || 'Unknown Member';
  };

  const getMemberAvatar = (memberId: string) => {
    const member = allMembers.find((u) => u.id === memberId);
    return member?.avatar || `https://api.dicebear.com/7.x/avataaars/svg?seed=${memberId}`;
  };

  const filteredMembers = allMembers.filter(
    (member) =>
      member.name?.toLowerCase().includes(searchQuery.toLowerCase()) ||
      member.email?.toLowerCase().includes(searchQuery.toLowerCase())
  );

  if (loading) {
    return (
      <div className="flex items-center justify-center min-h-[60vh]">
        <Loader2 className="h-8 w-8 animate-spin text-secondary" />
      </div>
    );
  }

  // Member Attendance History View
  if (selectedMember && memberAttendance) {
    return (
      <div className="px-4 py-6 space-y-4">
        {/* Header */}
        <div className="flex items-center gap-3">
          <Button
            variant="ghost"
            size="sm"
            onClick={() => {
              setSelectedMember(null);
              setMemberAttendance(null);
            }}
            className="rounded-lg"
          >
            <X className="h-5 w-5" />
          </Button>
          <div className="flex-1">
            <h1 className="text-2xl font-bold text-foreground">Attendance History</h1>
            <p className="text-sm text-muted-foreground">{selectedMember.name}</p>
          </div>
        </div>

        {/* Stats */}
        <div className="grid grid-cols-2 gap-3">
          <Card className="p-4 text-center">
            <div className="text-3xl font-bold text-secondary">
              {memberAttendance.total}
            </div>
            <div className="text-sm text-muted-foreground mt-1">Total Check-Ins</div>
          </Card>
          <Card className="p-4 text-center">
            <div className="text-3xl font-bold text-green-600">
              {memberAttendance.attendances.length}
            </div>
            <div className="text-sm text-muted-foreground mt-1">This Period</div>
          </Card>
        </div>

        {/* Attendance List */}
        <div className="space-y-3">
          {loadingMemberAttendance ? (
            <div className="flex items-center justify-center py-12">
              <Loader2 className="h-8 w-8 animate-spin text-secondary" />
            </div>
          ) : memberAttendance.attendances.length > 0 ? (
            memberAttendance.attendances.map((record) => {
              const date = parseISO(record.timestamp);
              return (
                <Card key={record.id} className="p-4">
                  <div className="flex items-center gap-3">
                    <div className="p-2 rounded-full bg-green-100 dark:bg-green-900/20">
                      <UserCheck className="h-5 w-5 text-green-600" />
                    </div>
                    <div className="flex-1">
                      <p className="font-medium text-foreground">
                        {format(date, 'EEEE, MMMM d, yyyy')}
                      </p>
                      <p className="text-sm text-muted-foreground">
                        {format(date, 'h:mm a')}
                      </p>
                    </div>
                    <div className="text-xs text-muted-foreground">
                      ✓ Checked In
                    </div>
                  </div>
                </Card>
              );
            })
          ) : (
            <Card className="p-8 text-center">
              <Calendar className="h-12 w-12 text-muted-foreground mx-auto mb-3" />
              <p className="text-muted-foreground">No attendance records found</p>
            </Card>
          )}
        </div>
      </div>
    );
  }

  // Main Attendance View
  return (
    <div className="px-4 py-6 space-y-6">
      {/* Header */}
      <div className="flex items-start justify-between">
        <div>
          <h1 className="text-2xl font-bold text-foreground">Attendance</h1>
          <p className="text-sm text-muted-foreground mt-1">
            Track member check-ins and attendance
          </p>
        </div>
        <a href="/admin/qr-code">
          <Button size="sm" className="rounded-xl bg-secondary text-secondary-foreground">
            <QrCode className="h-4 w-4 mr-1" />
            QR Code
          </Button>
        </a>
      </div>

      {/* Today's Stats */}
      <div className="grid grid-cols-3 gap-3">
        <Card className="p-4 text-center">
          <UserCheck className="h-6 w-6 text-secondary mx-auto mb-2" />
          <div className="text-2xl font-bold text-foreground">
            {todayAttendance?.total || 0}
          </div>
          <div className="text-xs text-muted-foreground mt-1">Today</div>
        </Card>
        <Card className="p-4 text-center">
          <Users className="h-6 w-6 text-blue-600 mx-auto mb-2" />
          <div className="text-2xl font-bold text-foreground">{allMembers.length}</div>
          <div className="text-xs text-muted-foreground mt-1">Total Members</div>
        </Card>
        <Card className="p-4 text-center">
          <TrendingUp className="h-6 w-6 text-green-600 mx-auto mb-2" />
          <div className="text-2xl font-bold text-foreground">
            {todayAttendance?.total && allMembers.length
              ? Math.round((todayAttendance.total / allMembers.length) * 100)
              : 0}
            %
          </div>
          <div className="text-xs text-muted-foreground mt-1">Rate</div>
        </Card>
      </div>

      {/* Today's Check-Ins */}
      <div>
        <div className="flex items-center justify-between mb-3">
          <h3 className="text-lg font-semibold text-foreground">Today's Check-Ins</h3>
          <Button
            variant="ghost"
            size="sm"
            onClick={fetchData}
            className="rounded-lg"
          >
            <TrendingUp className="h-4 w-4 mr-1" />
            Refresh
          </Button>
        </div>

        <div className="space-y-3">
          {todayAttendance?.attendances && todayAttendance.attendances.length > 0 ? (
            todayAttendance.attendances.map((record) => {
              const date = parseISO(record.timestamp);
              return (
                <Card key={record.id} className="p-4">
                  <div className="flex items-center gap-3">
                    <Avatar
                      src={getMemberAvatar(record.member_id)}
                      name={getMemberName(record.member_id)}
                      size="md"
                      online={true}
                    />
                    <div className="flex-1 min-w-0">
                      <p className="font-medium text-foreground truncate">
                        {getMemberName(record.member_id)}
                      </p>
                      <div className="flex items-center gap-2 text-sm text-muted-foreground">
                        <Clock className="h-3 w-3" />
                        <span>{format(date, 'h:mm a')}</span>
                      </div>
                    </div>
                    <div className="p-2 rounded-full bg-green-100 dark:bg-green-900/20">
                      <UserCheck className="h-5 w-5 text-green-600" />
                    </div>
                  </div>
                </Card>
              );
            })
          ) : (
            <Card className="p-8 text-center">
              <UserCheck className="h-12 w-12 text-muted-foreground mx-auto mb-3" />
              <p className="text-muted-foreground">No check-ins yet today</p>
            </Card>
          )}
        </div>
      </div>

      {/* View Member History */}
      <div>
        <h3 className="text-lg font-semibold text-foreground mb-3">
          View Member History
        </h3>

        {/* Search */}
        <div className="relative mb-3">
          <Search className="absolute left-3 top-1/2 -translate-y-1/2 h-5 w-5 text-muted-foreground" />
          <Input
            type="text"
            placeholder="Search members..."
            value={searchQuery}
            onChange={(e) => setSearchQuery(e.target.value)}
            className="pl-10 h-12 rounded-xl"
          />
        </div>

        {/* Member List */}
        <div className="space-y-2 max-h-[400px] overflow-y-auto">
          {filteredMembers.length > 0 ? (
            filteredMembers.map((member) => (
              <Card
                key={member.id}
                className="p-3 cursor-pointer hover:bg-muted/50 transition-colors"
                onClick={() => handleViewMemberAttendance(member)}
              >
                <div className="flex items-center gap-3">
                  <Avatar
                    src={
                      member.avatar ||
                      `https://api.dicebear.com/7.x/avataaars/svg?seed=${member.name}`
                    }
                    name={member.name}
                    size="sm"
                  />
                  <div className="flex-1 min-w-0">
                    <p className="font-medium text-foreground text-sm truncate">
                      {member.name}
                    </p>
                    <p className="text-xs text-muted-foreground truncate">
                      {member.email}
                    </p>
                  </div>
                  <ChevronRight className="h-5 w-5 text-muted-foreground" />
                </div>
              </Card>
            ))
          ) : (
            <Card className="p-6 text-center">
              <Users className="h-8 w-8 text-muted-foreground mx-auto mb-2" />
              <p className="text-sm text-muted-foreground">No members found</p>
            </Card>
          )}
        </div>
      </div>
    </div>
  );
}

