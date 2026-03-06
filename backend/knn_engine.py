import numpy as np
from math import radians, cos, sin, asin, sqrt


def haversine(lat1, lng1, lat2, lng2):
    """Calculate the great-circle distance in meters between two points."""
    lat1, lng1, lat2, lng2 = map(radians, [lat1, lng1, lat2, lng2])
    dlat = lat2 - lat1
    dlng = lng2 - lng1
    a = sin(dlat / 2) ** 2 + cos(lat1) * cos(lat2) * sin(dlng / 2) ** 2
    c = 2 * asin(sqrt(a))
    r = 6371000  # Earth radius in meters
    return c * r


def knn_predict_presence(student_lat, student_lng, center_lat, center_lng, radius_m, existing_locations=None):
    """
    Use KNN-style proximity analysis to determine if a student is present.

    Strategy:
    1. First check: Is the student within the defined radius of the session center?
    2. If there are existing present students, use KNN clustering:
       - Compute distances from the new student to all present students
       - If the average distance to the K nearest present students is within
         a reasonable threshold, mark present
    3. Outlier detection: If a student is far from both center and cluster, mark absent

    Returns: ("present" | "absent", distance_to_center_m)
    """
    # Distance from student to session center
    dist_to_center = haversine(student_lat, student_lng, center_lat, center_lng)

    # Simple radius check first
    if dist_to_center > radius_m * 2:
        # Way too far — definitely absent (likely spoofing)
        return "absent", round(dist_to_center, 2)

    if dist_to_center <= radius_m:
        # Within defined radius — present
        return "present", round(dist_to_center, 2)

    # Between radius and 2x radius — use KNN with existing students
    if existing_locations and len(existing_locations) >= 2:
        k = min(3, len(existing_locations))
        distances = []
        for loc in existing_locations:
            d = haversine(student_lat, student_lng, loc[0], loc[1])
            distances.append(d)

        distances.sort()
        avg_k_dist = np.mean(distances[:k])

        # If average distance to K nearest present students is within radius, mark present
        if avg_k_dist <= radius_m:
            return "present", round(dist_to_center, 2)

    # Edge case — slightly outside but no cluster support
    if dist_to_center <= radius_m * 1.2:
        return "present", round(dist_to_center, 2)

    return "absent", round(dist_to_center, 2)
