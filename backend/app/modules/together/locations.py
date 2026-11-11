"""Bounded ephemeral GPS receipts. No coordinates in DB, responses or logs."""
import math
import threading

from fastapi import HTTPException


def distance_m(latitude_a, longitude_a, latitude_b, longitude_b):
    lat_a, lat_b = math.radians(latitude_a), math.radians(latitude_b)
    h = (math.sin((lat_b - lat_a) / 2) ** 2 + math.cos(lat_a) * math.cos(lat_b)
         * math.sin(math.radians(longitude_b - longitude_a) / 2) ** 2)
    return 6_371_000 * 2 * math.asin(math.sqrt(min(1, h)))


def verify_venue(session, location):
    if (location is None or session.venue_latitude is None
            or session.venue_longitude is None or session.venue_radius_m is None):
        raise HTTPException(409, "This meal needs a configured canteen GPS area")
    if distance_m(location.latitude, location.longitude,
                  session.venue_latitude, session.venue_longitude) > session.venue_radius_m:
        raise HTTPException(409, "You are outside the selected canteen. Move closer and retry GPS")


class LocationReceipts:
    def __init__(self):
        self.values = {}
        self.lock = threading.Lock()

    def expire(self, now):
        with self.lock:
            self.values = {key: value for key, value in self.values.items()
                           if now - value[0] <= 120}

    def put(self, session_id, user_id, location, now, *, test=False):
        with self.lock:
            self.values = {key: value for key, value in self.values.items()
                           if now - value[0] <= 120}
            key = (session_id, user_id)
            if location is None and not test:
                self.values.pop(key, None)
            else:
                if len(self.values) >= 5000 and key not in self.values:
                    raise HTTPException(503, "Confirmation is busy. Try again")
                self.values[key] = (now, location)

    def verify(self, session, now):
        with self.lock:
            entries = [self.values.get((session.id, user_id))
                       for user_id in (session.inviter_id, session.invitee_id)]
        if any(entry is None or now - entry[0] > 120 for entry in entries):
            raise HTTPException(
                409, "Both people must refresh confirmation within two minutes",
            )
        if session.confirmation_mode == "test":
            return
        a, b = [entry[1] for entry in entries]
        lat_a, lat_b = math.radians(a.latitude), math.radians(b.latitude)
        h = (math.sin((lat_b - lat_a) / 2) ** 2 + math.cos(lat_a) * math.cos(lat_b)
             * math.sin(math.radians(b.longitude - a.longitude) / 2) ** 2)
        distance = 6_371_000 * 2 * math.asin(math.sqrt(min(1, h)))
        if distance > 100:
            raise HTTPException(
                409, "GPS readings are over 100 metres apart. Refresh GPS",
            )

    def clear(self, session):
        with self.lock:
            for user_id in (session.inviter_id, session.invitee_id):
                self.values.pop((session.id, user_id), None)


receipts = LocationReceipts()
