import math

class AnomalyDetector:
    def __init__(self, z_threshold=3.0, multiplier_threshold=5.0):
        self.z_threshold = z_threshold
        self.multiplier_threshold = multiplier_threshold

    def calculate_z_score(self, current_rate, mean, stddev):
        # Prevent division by zero if stddev is 0
        if stddev == 0:
            return 0.0
        return (current_rate - mean) / stddev

    def is_anomalous(self, current_rate, mean, stddev, error_rate=0, baseline_error_rate=0):
        # 1. Check for Error Surge (Requirement: 3x baseline error rate)
        current_z_limit = self.z_threshold
        if baseline_error_rate > 0 and error_rate >= (3 * baseline_error_rate):
            # Tighten threshold automatically (e.g., lower Z-score to 2.0)
            current_z_limit = 2.0
            print(f"DEBUG: Error surge detected. Tightening Z-threshold to {current_z_limit}")

        # 2. Calculate Z-Score
        z_score = self.calculate_z_score(current_rate, mean, stddev)

        # 3. Apply the "Whichever fires first" logic
        reasons = []
        if z_score > current_z_limit:
            reasons.append(f"Z-Score {z_score:.2f} > {current_z_limit}")
        
        if mean > 0 and current_rate > (self.multiplier_threshold * mean):
            reasons.append(f"Rate {current_rate} > 5x Mean ({mean})")

        if reasons:
            return True, " & ".join(reasons)
        
        return False, ""
