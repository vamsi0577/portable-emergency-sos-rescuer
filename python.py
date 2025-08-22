# device/main.rb
require "serialport"
require "json"
require "time"

ACCEL_IMPACT_G = 3.5   # threshold you’ll tune
NO_MOTION_SEC  = 15

last_motion_at = Time.now

def read_accel_g # <- replace with actual I2C read from your IMU
  # return [ax_g, ay_g, az_g]
  [0.1, 0.2, 1.0]
end

def severe_impact(ax, ay, az)
  ax.abs > ACCEL_IMPACT_G || ay.abs > ACCEL_IMPACT_G || az.abs > ACCEL_IMPACT_G
end

def driver_unresponsive
  # wire a button/voice wake word; return true if no response
  false
end

def gps_fix
  # read NMEA from /dev/ttyUSB1 and parse to {lat:, lon:, speed:, time:}
  { lat: 17.3850, lon: 78.4867, speed: 0.0, time: Time.now.utc.iso8601 }
end

def send_sos(payload)
  # Option A: call your cloud API (Net::HTTP)
  # Option B: SMS via modem/Twilio
  File.write("/tmp/last_sos.json", JSON.pretty_generate(payload))
end

loop do
  ax, ay, az = read_accel_g
  if [ax.abs, ay.abs, az.abs].max > 0.2
    last_motion_at = Time.now
  end

  if severe_impact(ax, ay, az)
    sleep 8 # grace period for false positives
    if driver_unresponsive
      loc = gps_fix
      send_sos({
        type: "auto_crash",
        severity: "high",
        accel_g: {ax: ax, ay: ay, az: az},
        location: loc,
        device_id: "veh-1234",
        occurred_at: Time.now.utc.iso8601
      })
    end
  end

  # rollover/no‑motion fall‑back
  if Time.now - last_motion_at > NO_MOTION_SEC
    # combine with tilt sensor or gyro to confirm rollover
  end

  sleep 0.1
end