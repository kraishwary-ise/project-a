"""
ELD Log Sheet Generator
Creates FMCSA-compliant daily log sheets
"""
from datetime import datetime, date, time, timedelta
from typing import List, Dict
from io import BytesIO

from reportlab.lib.pagesizes import letter, landscape
from reportlab.lib.units import inch
from reportlab.lib import colors
from reportlab.platypus import SimpleDocTemplate, Table, TableStyle, Paragraph, Spacer
from reportlab.lib.styles import getSampleStyleSheet, ParagraphStyle
from reportlab.pdfgen import canvas as pdf_canvas


class ELDLogGenerator:
    """
    Generate FMCSA-compliant ELD daily log sheets
    """
    
    # Grid specifications
    GRID_HOURS = 24
    GRID_MINUTES_PER_CELL = 15
    CELLS_PER_HOUR = 60 // GRID_MINUTES_PER_CELL  # 4 cells per hour
    
    # Duty status rows
    DUTY_STATUSES = [
        'OFF_DUTY',
        'SLEEPER_BERTH',
        'DRIVING',
        'ON_DUTY_NOT_DRIVING'
    ]
    
    DUTY_STATUS_LABELS = {
        'OFF_DUTY': 'Off Duty',
        'SLEEPER_BERTH': 'Sleeper Berth',
        'DRIVING': 'Driving',
        'ON_DUTY_NOT_DRIVING': 'On Duty (Not Driving)'
    }
    
    def __init__(self):
        self.page_width, self.page_height = landscape(letter)
        
    def generate_log_sheet(
        self,
        log_date: date,
        duty_timeline: List[Dict],
        trip_data: Dict,
        output_format: str = 'pdf'
    ) -> BytesIO:
        """
        Generate a single day's ELD log sheet
        
        Args:
            log_date: Date for the log sheet
            duty_timeline: List of duty status entries
            trip_data: Trip information for header
            output_format: 'pdf' or 'png'
            
        Returns:
            BytesIO buffer with the generated log sheet
        """
        buffer = BytesIO()
        
        if output_format == 'pdf':
            self._generate_pdf(buffer, log_date, duty_timeline, trip_data)
        else:
            # For PNG, we'd use PIL/Pillow to render
            self._generate_png(buffer, log_date, duty_timeline, trip_data)
        
        buffer.seek(0)
        return buffer
    
    def _generate_pdf(
        self,
        buffer: BytesIO,
        log_date: date,
        duty_timeline: List[Dict],
        trip_data: Dict
    ):
        """
        Generate PDF log sheet using ReportLab
        """
        c = pdf_canvas.Canvas(buffer, pagesize=landscape(letter))
        width, height = landscape(letter)
        
        # Title
        c.setFont("Helvetica-Bold", 16)
        c.drawString(50, height - 50, "DRIVER'S DAILY LOG")
        
        # Date
        c.setFont("Helvetica", 12)
        c.drawString(50, height - 70, f"Date: {log_date.strftime('%m/%d/%Y')}")
        
        # Header information
        y_pos = height - 100
        c.setFont("Helvetica", 10)
        
        header_info = [
            f"Carrier: {trip_data.get('carrier_name', 'N/A')}",
            f"Vehicle #: {trip_data.get('vehicle_number', 'N/A')}",
            f"Total Miles: {trip_data.get('total_miles', 0):.1f}",
        ]
        
        for info in header_info:
            c.drawString(50, y_pos, info)
            y_pos -= 15
        
        # Draw the 24-hour grid
        grid_start_y = y_pos - 30
        self._draw_grid(c, 50, grid_start_y, duty_timeline)
        
        # Draw duty status timeline
        self._draw_duty_status(c, 50, grid_start_y, duty_timeline)
        
        # Draw totals
        totals_y = grid_start_y - 200
        self._draw_totals(c, width - 150, totals_y, duty_timeline)
        
        # Draw remarks
        remarks_y = totals_y - 100
        self._draw_remarks(c, 50, remarks_y, duty_timeline)
        
        c.save()
    
    def _draw_grid(
        self,
        c: pdf_canvas.Canvas,
        x: float,
        y: float,
        duty_timeline: List[Dict]
    ):
        """
        Draw the 24-hour grid with 15-minute increments
        """
        cell_width = 25  # Width of each 15-min cell
        row_height = 30  # Height of each duty status row
        
        # Draw hour labels
        c.setFont("Helvetica", 8)
        for hour in range(self.GRID_HOURS):
            hour_x = x + (hour * cell_width * self.CELLS_PER_HOUR)
            c.drawString(hour_x, y + 10, f"{hour:02d}")
        
        # Draw grid lines
        c.setStrokeColor(colors.black)
        c.setLineWidth(0.5)
        
        # Vertical lines (hours)
        for hour in range(self.GRID_HOURS + 1):
            line_x = x + (hour * cell_width * self.CELLS_PER_HOUR)
            c.line(line_x, y, line_x, y - (row_height * len(self.DUTY_STATUSES)))
        
        # Horizontal lines (duty status rows)
        for i in range(len(self.DUTY_STATUSES) + 1):
            line_y = y - (i * row_height)
            c.line(x, line_y, x + (cell_width * self.CELLS_PER_HOUR * self.GRID_HOURS), line_y)
        
        # Draw duty status labels
        c.setFont("Helvetica", 9)
        for i, status in enumerate(self.DUTY_STATUSES):
            label_y = y - (i * row_height) - 20
            c.drawString(x - 120, label_y, self.DUTY_STATUS_LABELS[status])
    
    def _draw_duty_status(
        self,
        c: pdf_canvas.Canvas,
        x: float,
        y: float,
        duty_timeline: List[Dict]
    ):
        """
        Draw duty status lines on the grid
        """
        cell_width = 25
        row_height = 30
        
        c.setStrokeColor(colors.blue)
        c.setLineWidth(2)
        
        for entry in duty_timeline:
            status = entry.get('status', 'OFF_DUTY')
            start_time = entry.get('start_time', '00:00')
            duration = entry.get('duration', 0)
            
            # Calculate row index
            try:
                row_index = self.DUTY_STATUSES.index(status)
            except ValueError:
                continue
            
            # Parse start time
            try:
                start_hour, start_min = map(int, start_time.split(':'))
            except:
                start_hour, start_min = 0, 0
            
            # Calculate positions
            start_cell = (start_hour * self.CELLS_PER_HOUR) + (start_min // self.GRID_MINUTES_PER_CELL)
            duration_cells = int((duration * 60) / self.GRID_MINUTES_PER_CELL)
            
            line_y = y - (row_index * row_height) - (row_height / 2)
            line_start_x = x + (start_cell * cell_width)
            line_end_x = line_start_x + (duration_cells * cell_width)
            
            # Draw horizontal line
            c.line(line_start_x, line_y, line_end_x, line_y)
            
            # Draw vertical drop lines at start and end
            c.line(line_start_x, y - (row_index * row_height), line_start_x, y - ((row_index + 1) * row_height))
            c.line(line_end_x, y - (row_index * row_height), line_end_x, y - ((row_index + 1) * row_height))
    
    def _draw_totals(
        self,
        c: pdf_canvas.Canvas,
        x: float,
        y: float,
        duty_timeline: List[Dict]
    ):
        """
        Draw totals column
        """
        c.setFont("Helvetica-Bold", 10)
        c.drawString(x, y, "TOTALS")
        
        # Calculate totals by status
        totals = {status: 0.0 for status in self.DUTY_STATUSES}
        
        for entry in duty_timeline:
            status = entry.get('status', 'OFF_DUTY')
            duration = entry.get('duration', 0)
            if status in totals:
                totals[status] += duration
        
        c.setFont("Helvetica", 9)
        y_pos = y - 20
        
        for status in self.DUTY_STATUSES:
            label = self.DUTY_STATUS_LABELS[status]
            hours = totals[status]
            c.drawString(x, y_pos, f"{label}: {hours:.2f} hrs")
            y_pos -= 15
        
        # Grand total
        grand_total = sum(totals.values())
        c.setFont("Helvetica-Bold", 9)
        c.drawString(x, y_pos - 10, f"TOTAL: {grand_total:.2f} hrs")
    
    def _draw_remarks(
        self,
        c: pdf_canvas.Canvas,
        x: float,
        y: float,
        duty_timeline: List[Dict]
    ):
        """
        Draw remarks section
        """
        c.setFont("Helvetica-Bold", 10)
        c.drawString(x, y, "REMARKS")
        
        c.setFont("Helvetica", 8)
        y_pos = y - 15
        
        for entry in duty_timeline:
            remarks = entry.get('remarks', '')
            location = entry.get('location', '')
            start_time = entry.get('start_time', '')
            
            if remarks or location:
                remark_text = f"{start_time} - {location}: {remarks}"
                c.drawString(x, y_pos, remark_text[:100])  # Truncate if too long
                y_pos -= 12
                
                if y_pos < 50:  # Stop if we run out of space
                    break
    
    def _generate_png(
        self,
        buffer: BytesIO,
        log_date: date,
        duty_timeline: List[Dict],
        trip_data: Dict
    ):
        """
        Generate PNG log sheet (placeholder - would use PIL/Pillow)
        """
        # This would use PIL/Pillow to create an image
        # For now, we'll just generate a PDF
        self._generate_pdf(buffer, log_date, duty_timeline, trip_data)
