import { useEffect, useState, useRef } from 'react';
import { logsAPI } from '../services/api';

function ELDLogSheets({ tripId }) {
  const [logSheets, setLogSheets] = useState([]);
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState(null);
  const [selectedLog, setSelectedLog] = useState(null);
  const canvasRef = useRef(null);

  useEffect(() => {
    fetchLogSheets();
  }, [tripId]);

  useEffect(() => {
    if (selectedLog && canvasRef.current) {
      renderLogSheet(selectedLog);
    }
  }, [selectedLog]);

  const fetchLogSheets = async () => {
    try {
      setLoading(true);
      const data = await logsAPI.getTripLogs(tripId);
      setLogSheets(data);
      if (data.length > 0) {
        setSelectedLog(data[0]);
      }
    } catch (err) {
      setError('Failed to load log sheets');
      console.error('Error fetching log sheets:', err);
    } finally {
      setLoading(false);
    }
  };

  const handleExport = async () => {
    try {
      const blob = await logsAPI.exportTripLogs(tripId);
      const url = window.URL.createObjectURL(blob);
      const a = document.createElement('a');
      a.href = url;
      a.download = `eld_log_trip_${tripId}.pdf`;
      document.body.appendChild(a);
      a.click();
      window.URL.revokeObjectURL(url);
      document.body.removeChild(a);
    } catch (err) {
      console.error('Error exporting logs:', err);
      alert('Failed to export log sheets');
    }
  };

  const renderLogSheet = (logSheet) => {
    const canvas = canvasRef.current;
    if (!canvas) return;

    const ctx = canvas.getContext('2d');
    const width = canvas.width;
    const height = canvas.height;

    // Clear canvas
    ctx.fillStyle = '#ffffff';
    ctx.fillRect(0, 0, width, height);

    // Constants
    const gridStartX = 150;
    const gridStartY = 120;
    const gridWidth = width - 200;
    const gridHeight = 300;
    const cellWidth = gridWidth / 24; // 24 hours
    const rowHeight = gridHeight / 4; // 4 duty statuses

    // Draw header
    ctx.fillStyle = '#000000';
    ctx.font = 'bold 24px Arial';
    ctx.fillText("DRIVER'S DAILY LOG", 50, 40);

    ctx.font = '16px Arial';
    ctx.fillText(`Date: ${logSheet.log_date}`, 50, 70);
    ctx.fillText(`Total Miles: ${logSheet.total_miles.toFixed(1)}`, 50, 95);

    // Draw duty status labels
    const dutyStatuses = ['Off Duty', 'Sleeper Berth', 'Driving', 'On Duty (Not Driving)'];
    ctx.font = '12px Arial';
    dutyStatuses.forEach((status, index) => {
      const y = gridStartY + (index * rowHeight) + (rowHeight / 2);
      ctx.fillText(status, 10, y + 5);
    });

    // Draw grid
    ctx.strokeStyle = '#000000';
    ctx.lineWidth = 1;

    // Vertical lines (hours)
    for (let i = 0; i <= 24; i++) {
      const x = gridStartX + (i * cellWidth);
      ctx.beginPath();
      ctx.moveTo(x, gridStartY);
      ctx.lineTo(x, gridStartY + gridHeight);
      ctx.stroke();

      // Hour labels
      if (i < 24) {
        ctx.font = '10px Arial';
        ctx.fillText(i.toString().padStart(2, '0'), x + 5, gridStartY - 5);
      }
    }

    // Horizontal lines (duty status rows)
    for (let i = 0; i <= 4; i++) {
      const y = gridStartY + (i * rowHeight);
      ctx.beginPath();
      ctx.moveTo(gridStartX, y);
      ctx.lineTo(gridStartX + gridWidth, y);
      ctx.stroke();
    }

    // Draw duty status timeline
    ctx.strokeStyle = '#2563eb';
    ctx.lineWidth = 3;

    const statusMap = {
      'OFF_DUTY': 0,
      'SLEEPER_BERTH': 1,
      'DRIVING': 2,
      'ON_DUTY_NOT_DRIVING': 3
    };

    logSheet.duty_status_timeline?.forEach((entry) => {
      const statusIndex = statusMap[entry.status] || 0;
      const startTime = entry.start_time || '00:00';
      const [startHour, startMin] = startTime.split(':').map(Number);
      const duration = entry.duration || 0;

      const startX = gridStartX + ((startHour + startMin / 60) * cellWidth);
      const endX = startX + (duration * cellWidth);
      const y = gridStartY + (statusIndex * rowHeight) + (rowHeight / 2);

      // Draw horizontal line
      ctx.beginPath();
      ctx.moveTo(startX, y);
      ctx.lineTo(endX, y);
      ctx.stroke();

      // Draw vertical drop lines
      ctx.strokeStyle = '#1e40af';
      ctx.lineWidth = 2;
      ctx.beginPath();
      ctx.moveTo(startX, gridStartY + (statusIndex * rowHeight));
      ctx.lineTo(startX, gridStartY + ((statusIndex + 1) * rowHeight));
      ctx.stroke();

      ctx.beginPath();
      ctx.moveTo(endX, gridStartY + (statusIndex * rowHeight));
      ctx.lineTo(endX, gridStartY + ((statusIndex + 1) * rowHeight));
      ctx.stroke();

      ctx.strokeStyle = '#2563eb';
      ctx.lineWidth = 3;
    });

    // Draw totals
    ctx.fillStyle = '#000000';
    ctx.font = 'bold 14px Arial';
    ctx.fillText('TOTALS', gridStartX + gridWidth + 20, gridStartY + 20);

    ctx.font = '12px Arial';
    const totals = [
      { label: 'Off Duty', value: logSheet.off_duty_hours },
      { label: 'Sleeper Berth', value: logSheet.sleeper_berth_hours },
      { label: 'Driving', value: logSheet.driving_hours },
      { label: 'On Duty (ND)', value: logSheet.on_duty_not_driving_hours }
    ];

    totals.forEach((total, index) => {
      const y = gridStartY + 45 + (index * 25);
      ctx.fillText(`${total.label}: ${total.value.toFixed(2)} hrs`, gridStartX + gridWidth + 20, y);
    });

    ctx.font = 'bold 12px Arial';
    ctx.fillText(`TOTAL: ${logSheet.total_hours.toFixed(2)} hrs`, gridStartX + gridWidth + 20, gridStartY + 170);

    // Draw remarks
    ctx.font = 'bold 14px Arial';
    ctx.fillText('REMARKS', 50, gridStartY + gridHeight + 40);

    ctx.font = '11px Arial';
    let remarkY = gridStartY + gridHeight + 65;
    logSheet.remarks?.slice(0, 5).forEach((remark) => {
      const text = `${remark.time} - ${remark.location}: ${remark.remarks}`;
      ctx.fillText(text.substring(0, 80), 50, remarkY);
      remarkY += 20;
    });
  };

  if (loading) {
    return (
      <div className="card">
        <div className="flex items-center justify-center py-12">
          <div className="animate-spin rounded-full h-12 w-12 border-b-2 border-primary-600"></div>
        </div>
      </div>
    );
  }

  if (error) {
    return (
      <div className="card">
        <div className="bg-red-50 border border-red-200 text-red-700 px-4 py-3 rounded-lg">
          <p>{error}</p>
        </div>
      </div>
    );
  }

  if (logSheets.length === 0) {
    return (
      <div className="card">
        <p className="text-gray-500">No log sheets available for this trip</p>
      </div>
    );
  }

  return (
    <div className="space-y-6">
      {/* Header with Export Button */}
      <div className="card">
        <div className="flex justify-between items-center">
          <h2 className="text-2xl font-bold text-gray-900">ELD Daily Log Sheets</h2>
          <button
            onClick={handleExport}
            className="btn-primary flex items-center"
          >
            <svg className="w-5 h-5 mr-2" fill="none" stroke="currentColor" viewBox="0 0 24 24">
              <path strokeLinecap="round" strokeLinejoin="round" strokeWidth={2} d="M12 10v6m0 0l-3-3m3 3l3-3m2 8H7a2 2 0 01-2-2V5a2 2 0 012-2h5.586a1 1 0 01.707.293l5.414 5.414a1 1 0 01.293.707V19a2 2 0 01-2 2z" />
            </svg>
            Export PDF
          </button>
        </div>
      </div>

      {/* Log Sheet Selector */}
      {logSheets.length > 1 && (
        <div className="card">
          <label className="block text-sm font-medium text-gray-700 mb-2">
            Select Log Sheet
          </label>
          <select
            value={selectedLog?.id || ''}
            onChange={(e) => {
              const log = logSheets.find(l => l.id === parseInt(e.target.value));
              setSelectedLog(log);
            }}
            className="input-field"
          >
            {logSheets.map((log) => (
              <option key={log.id} value={log.id}>
                {log.log_date} - {log.total_miles.toFixed(1)} miles
              </option>
            ))}
          </select>
        </div>
      )}

      {/* Log Sheet Summary */}
      {selectedLog && (
        <div className="card">
          <h3 className="text-xl font-bold text-gray-900 mb-4">
            Log Sheet Summary - {selectedLog.log_date}
          </h3>
          
          <div className="grid grid-cols-2 md:grid-cols-4 gap-4 mb-6">
            <div className="bg-gray-50 p-3 rounded-lg">
              <p className="text-xs font-medium text-gray-600">Off Duty</p>
              <p className="text-lg font-bold text-gray-900">{selectedLog.off_duty_hours.toFixed(2)} hrs</p>
            </div>
            <div className="bg-blue-50 p-3 rounded-lg">
              <p className="text-xs font-medium text-blue-600">Sleeper Berth</p>
              <p className="text-lg font-bold text-blue-900">{selectedLog.sleeper_berth_hours.toFixed(2)} hrs</p>
            </div>
            <div className="bg-green-50 p-3 rounded-lg">
              <p className="text-xs font-medium text-green-600">Driving</p>
              <p className="text-lg font-bold text-green-900">{selectedLog.driving_hours.toFixed(2)} hrs</p>
            </div>
            <div className="bg-purple-50 p-3 rounded-lg">
              <p className="text-xs font-medium text-purple-600">On Duty (ND)</p>
              <p className="text-lg font-bold text-purple-900">{selectedLog.on_duty_not_driving_hours.toFixed(2)} hrs</p>
            </div>
          </div>

          <div className="flex items-center justify-between p-4 bg-gray-50 rounded-lg">
            <div>
              <p className="text-sm font-medium text-gray-700">Total Hours</p>
              <p className="text-2xl font-bold text-gray-900">{selectedLog.total_hours.toFixed(2)} / 24 hrs</p>
            </div>
            <div>
              <span className={`inline-flex items-center px-3 py-1 rounded-full text-sm font-medium ${
                selectedLog.is_valid ? 'bg-green-100 text-green-800' : 'bg-red-100 text-red-800'
              }`}>
                {selectedLog.is_valid ? '✓ Valid' : '✗ Invalid'}
              </span>
            </div>
          </div>
        </div>
      )}

      {/* Canvas Log Sheet */}
      {selectedLog && (
        <div className="card">
          <h3 className="text-xl font-bold text-gray-900 mb-4">Visual Log Sheet</h3>
          <div className="border border-gray-200 rounded-lg overflow-hidden bg-white">
            <canvas
              ref={canvasRef}
              width={1200}
              height={700}
              className="w-full"
            />
          </div>
          <p className="mt-2 text-sm text-gray-500">
            This is a visual representation of the FMCSA-compliant daily log sheet. Export as PDF for official use.
          </p>
        </div>
      )}
    </div>
  );
}

export default ELDLogSheets;
