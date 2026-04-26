"""
HOS (Hours of Service) Calculator
Implements FMCSA 49 CFR Part 395 rules for property-carrying CMV drivers
"""
from datetime import datetime, timedelta
from typing import Dict, List, Tuple


class HOSCalculator:
    """
    Calculate Hours of Service schedules based on FMCSA regulations
    """
    
    # FMCSA Rules for Property-Carrying CMV
    MAX_DRIVING_HOURS = 11  # Maximum driving hours in a duty period
    MAX_DUTY_WINDOW = 14  # Maximum on-duty window after 10 hours off
    MAX_WEEKLY_HOURS = 70  # Maximum hours in 8-day period
    MIN_OFF_DUTY_HOURS = 10  # Minimum consecutive off-duty hours
    BREAK_REQUIRED_AFTER = 8  # Hours of driving before 30-min break required
    MIN_BREAK_DURATION = 0.5  # 30 minutes in hours
    RESTART_HOURS = 34  # Hours for full restart
    FUEL_STOP_INTERVAL = 1000  # Miles between fuel stops
    PICKUP_DROPOFF_DURATION = 1.0  # Hours for pickup/dropoff (On Duty, Not Driving)
    
    def __init__(self, current_cycle_used: float = 0.0):
        """
        Initialize calculator with current cycle hours
        
        Args:
            current_cycle_used: Hours already used in 8-day cycle (0-70)
        """
        self.current_cycle_used = max(0, min(70, current_cycle_used))
        self.available_hours = self.MAX_WEEKLY_HOURS - self.current_cycle_used
        
    def calculate_trip_schedule(
        self,
        total_distance: float,
        segments: List[Dict],
        start_time: datetime = None
    ) -> Dict:
        """
        Calculate complete HOS schedule for a trip
        
        Args:
            total_distance: Total trip distance in miles
            segments: List of route segments with distances
            start_time: Trip start time (defaults to now)
            
        Returns:
            Dictionary with HOS schedule, duty periods, and stops
        """
        if start_time is None:
            start_time = datetime.now()
            
        schedule = {
            'start_time': start_time.isoformat(),
            'duty_periods': [],
            'total_days': 0,
            'total_driving_hours': 0,
            'total_on_duty_hours': 0,
            'fuel_stops': [],
            'rest_stops': [],
            'requires_restart': False
        }
        
        current_time = start_time
        cumulative_distance = 0
        cumulative_driving_hours = 0
        current_duty_window_start = current_time
        hours_driven_since_break = 0
        
        # Calculate average speed (assume 55 mph for highway driving)
        avg_speed = 55
        
        for segment in segments:
            segment_distance = segment.get('distance', 0)
            segment_duration = segment_distance / avg_speed
            
            # Check if fuel stop needed
            if cumulative_distance > 0 and cumulative_distance % self.FUEL_STOP_INTERVAL < segment_distance:
                fuel_stop = {
                    'type': 'FUEL',
                    'time': current_time.isoformat(),
                    'duration': 0.5,  # 30 minutes
                    'location': segment.get('start_location', 'En route')
                }
                schedule['fuel_stops'].append(fuel_stop)
                current_time += timedelta(hours=0.5)
            
            # Check if 30-min break needed
            if hours_driven_since_break >= self.BREAK_REQUIRED_AFTER:
                break_stop = {
                    'type': 'BREAK',
                    'time': current_time.isoformat(),
                    'duration': self.MIN_BREAK_DURATION,
                    'reason': '30-min break after 8 hours driving'
                }
                schedule['rest_stops'].append(break_stop)
                current_time += timedelta(hours=self.MIN_BREAK_DURATION)
                hours_driven_since_break = 0
            
            # Check if approaching 11-hour driving limit or 14-hour window
            hours_in_current_window = (current_time - current_duty_window_start).total_seconds() / 3600
            
            if (cumulative_driving_hours + segment_duration >= self.MAX_DRIVING_HOURS or
                hours_in_current_window + segment_duration >= self.MAX_DUTY_WINDOW):
                
                # Need 10-hour rest period
                rest_stop = {
                    'type': 'REST',
                    'time': current_time.isoformat(),
                    'duration': self.MIN_OFF_DUTY_HOURS,
                    'reason': '10-hour off-duty reset'
                }
                schedule['rest_stops'].append(rest_stop)
                
                # Create duty period record
                duty_period = {
                    'start': current_duty_window_start.isoformat(),
                    'end': current_time.isoformat(),
                    'driving_hours': cumulative_driving_hours,
                    'on_duty_hours': hours_in_current_window
                }
                schedule['duty_periods'].append(duty_period)
                
                # Reset for new duty period
                current_time += timedelta(hours=self.MIN_OFF_DUTY_HOURS)
                current_duty_window_start = current_time
                cumulative_driving_hours = 0
                hours_driven_since_break = 0
            
            # Add segment driving time
            current_time += timedelta(hours=segment_duration)
            cumulative_distance += segment_distance
            cumulative_driving_hours += segment_duration
            hours_driven_since_break += segment_duration
            schedule['total_driving_hours'] += segment_duration
        
        # Calculate total days
        total_duration = current_time - start_time
        schedule['total_days'] = max(1, int(total_duration.days) + 1)
        
        # Check if restart needed
        schedule['requires_restart'] = self.current_cycle_used >= self.MAX_WEEKLY_HOURS
        
        return schedule
    
    def calculate_duty_status_timeline(
        self,
        schedule: Dict,
        pickup_time: datetime,
        dropoff_time: datetime
    ) -> List[Dict]:
        """
        Generate detailed duty status timeline for ELD logs
        
        Args:
            schedule: HOS schedule from calculate_trip_schedule
            pickup_time: Pickup datetime
            dropoff_time: Dropoff datetime
            
        Returns:
            List of duty status changes with timestamps
        """
        timeline = []
        
        # Add pickup (On Duty, Not Driving)
        timeline.append({
            'time': pickup_time.isoformat(),
            'status': 'ON_DUTY_NOT_DRIVING',
            'duration': self.PICKUP_DROPOFF_DURATION,
            'location': 'Pickup Location',
            'remarks': 'Loading freight'
        })
        
        # Add driving segments from schedule
        for period in schedule.get('duty_periods', []):
            timeline.append({
                'time': period['start'],
                'status': 'DRIVING',
                'duration': period['driving_hours'],
                'remarks': 'En route'
            })
        
        # Add rest stops
        for rest in schedule.get('rest_stops', []):
            if rest['type'] == 'REST':
                timeline.append({
                    'time': rest['time'],
                    'status': 'SLEEPER_BERTH',
                    'duration': rest['duration'],
                    'remarks': rest['reason']
                })
            elif rest['type'] == 'BREAK':
                timeline.append({
                    'time': rest['time'],
                    'status': 'OFF_DUTY',
                    'duration': rest['duration'],
                    'remarks': rest['reason']
                })
        
        # Add dropoff (On Duty, Not Driving)
        timeline.append({
            'time': dropoff_time.isoformat(),
            'status': 'ON_DUTY_NOT_DRIVING',
            'duration': self.PICKUP_DROPOFF_DURATION,
            'location': 'Dropoff Location',
            'remarks': 'Unloading freight'
        })
        
        # Sort by time
        timeline.sort(key=lambda x: x['time'])
        
        return timeline
    
    def validate_hos_compliance(self, schedule: Dict) -> Tuple[bool, List[str]]:
        """
        Validate HOS schedule for compliance
        
        Args:
            schedule: HOS schedule to validate
            
        Returns:
            Tuple of (is_compliant, list of violations)
        """
        violations = []
        
        # Check 70-hour rule
        total_hours = self.current_cycle_used + schedule['total_on_duty_hours']
        if total_hours > self.MAX_WEEKLY_HOURS:
            violations.append(f"Exceeds 70-hour limit: {total_hours:.1f} hours")
        
        # Check each duty period
        for i, period in enumerate(schedule.get('duty_periods', [])):
            if period['driving_hours'] > self.MAX_DRIVING_HOURS:
                violations.append(
                    f"Period {i+1}: Exceeds 11-hour driving limit ({period['driving_hours']:.1f} hours)"
                )
            
            if period['on_duty_hours'] > self.MAX_DUTY_WINDOW:
                violations.append(
                    f"Period {i+1}: Exceeds 14-hour duty window ({period['on_duty_hours']:.1f} hours)"
                )
        
        return len(violations) == 0, violations
