"""Support for Charging Stations."""

from enum import Enum

class ChargingMode(Enum):
    NORMAL = 'NORMAL'
    SMART = 'SMART'
    PAUSED = 'PAUSED'


class SmappeeCharger:
    """Representation of a Smappee Charger."""

    def __init__(self,
                 service_location,
                 chargingStationSerialNumber,
                 position,
                 uuid,
                 serialNumber,
                 minPower=None,
                 maxPower=None,
                 minCurrent=None,
                 maxCurrent=None):
        # configuration details
        self.service_location = service_location
        self.chargingStationSerialNumber = chargingStationSerialNumber
        self.position = position
        self.uuid = uuid
        self.serialNumber = serialNumber
        self.minPower = minPower
        self.maxPower = maxPower
        self.minCurrent = minCurrent
        self.maxCurrent = maxCurrent
        self.percentageLimit = None
        self.chargingState = None
        self.chargingMode = None
        self.optimizationStrategy = None
    
    @property
    def chargingCurrent(self):
        """Get the actual current in Amperes."""
        if self.percentageLimit is not None and self.maxCurrent is not None:
            return self.minCurrent + (self.maxCurrent - self.minCurrent) * self.percentageLimit / 100.0
        return None
        
    def set_charging_mode(self, mode, percentage=None, current=None):
        """Set the charging mode of this charger."""
        # mode: "off", "min", "max", "custom"

        if mode == ChargingMode.SMART and percentage is not None:
            raise ValueError("Cannot set percentage when mode is SMART")
        if mode == ChargingMode.SMART and current is not None:
            raise ValueError("Cannot set current when mode is SMART")
        
        payload = {
            "mode": mode.value
        }
        if percentage is not None:
            payload['limit'] = {
                "unit": "PERCENTAGE",
                "value": percentage
            }
        elif current is not None:
            payload['limit'] = {
                "unit": "AMPERE",
                "value": current
            }

        self.service_location.smappee_api.set_charging_mode(
            self.chargingStationSerialNumber,
            self.position,
            payload
        )
    
    def update_from_mqtt(self, payload):
        """Update the charger state from an MQTT message payload."""
        if 'percentageLimit' in payload:
            self.percentageLimit = payload['percentageLimit']
        if 'chargingState' in payload:
            self.chargingState = payload['chargingState']
        if 'chargingMode' in payload:
            self.chargingMode = payload['chargingMode']
        if 'optimizationStrategy' in payload:
            self.optimizationStrategy = payload['optimizationStrategy']


