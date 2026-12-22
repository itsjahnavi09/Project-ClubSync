
from collections import defaultdict

import numpy as np
import joblib

from sklearn.ensemble import IsolationForest
from django.conf import settings
from django.utils import timezone

from .models import ActivityLog, SecurityAlert
import json
from datetime import timedelta


MODEL_PATH = (
    settings.BASE_DIR
    / 'ml_models'
    / 'activity_model.joblib'
)

MODEL_INFO_PATH = MODEL_PATH.with_name(
    'activity_model_info.json'
)

def train_demo_model():
    # Simulated examples of ordinary user activity
    rng = np.random.default_rng(42)

    normal_data = np.column_stack([
        rng.poisson(1, 400),     # Successful logins
        rng.poisson(0.3, 400),   # Failed logins
        rng.poisson(0.1, 400),   # Access denied
        rng.poisson(5, 400),     # Other actions
    ])

    model = IsolationForest(
        n_estimators=100,
        contamination=0.04,
        random_state=42
    )

    model.fit(normal_data)

    MODEL_PATH.parent.mkdir(
        parents=True,
        exist_ok=True
    )

    joblib.dump(model, MODEL_PATH)
    MODEL_INFO_PATH.unlink(missing_ok=True)


def scan_activity():
    if not MODEL_PATH.exists():
        return None

    model = joblib.load(MODEL_PATH)

    # Beginning of the current hour
    start = timezone.now().replace(
        minute=0,
        second=0,
        microsecond=0
    )

    logs = ActivityLog.objects.filter(
        timestamp__gte=start
    )

    activity = defaultdict(lambda: [0, 0, 0, 0])

    event_positions = {
        'LOGIN_SUCCESS': 0,
        'LOGIN_FAILED': 1,
        'ACCESS_DENIED': 2,
        'ACTION': 3
    }

    for log in logs:
        username = log.username.strip().lower()

        if not username:
            continue

        position = event_positions.get(log.event_type)

        if position is not None:
            activity[username][position] += 1

    new_alerts = 0
    detected = 0

    for username, values in activity.items():

        prediction = model.predict([values])[0]

        score = float(
            model.decision_function([values])[0]
        )

        logins, failed, denied, actions = values

        reasons = []

        if prediction == -1:
            reasons.append('ML anomaly')

        # Simple security rules supplement the ML model
        if failed >= 5:
            reasons.append('Repeated failed logins')

        if denied >= 3:
            reasons.append('Repeated access denial')

        if not reasons:
            continue

        detected += 1

        reason = ', '.join(reasons)

        alert, created = SecurityAlert.objects.get_or_create(
            username=username,
            window_start=start,
            defaults={
                'reason': reason,
                'failed_logins': failed,
                'denied_access': denied,
                'actions': actions,
                'anomaly_score': score
            }
        )

        if created:
            new_alerts += 1

        elif not alert.reviewed:
            alert.reason = reason
            alert.failed_logins = failed
            alert.denied_access = denied
            alert.actions = actions
            alert.anomaly_score = score
            alert.save()

    return new_alerts, detected


def train_real_activity_model(
    preview=False,
    min_samples=100,
    min_days=3
):
    """
    Train Isolation Forest from real ClubSync activity.

    Uses complete hourly windows only.
    Excludes known suspicious activity from training.
    """

    end = timezone.now().replace(
        minute=0,
        second=0,
        microsecond=0
    )

    start = end - timedelta(days=60)

    event_positions = {
        'LOGIN_SUCCESS': 0,
        'LOGIN_FAILED': 1,
        'ACCESS_DENIED': 2,
        'ACTION': 3,
    }

    # Store four feature counts for each username/hour.
    hourly_data = defaultdict(lambda: [0, 0, 0, 0])

    logs = ActivityLog.objects.filter(
        timestamp__gte=start,
        timestamp__lt=end
    ).values_list(
        'username',
        'event_type',
        'timestamp'
    )

    for username, event_type, timestamp in logs.iterator():

        username = (username or '').strip().lower()
        position = event_positions.get(event_type)

        if not username or position is None:
            continue

        hour = timestamp.replace(
            minute=0,
            second=0,
            microsecond=0
        )

        hourly_data[(username, hour)][position] += 1

    # Exclude hours that already produced alerts.
    flagged_windows = {
        (username.strip().lower(), window_start)
        for username, window_start in (
            SecurityAlert.objects.filter(
                window_start__gte=start,
                window_start__lt=end
            ).values_list('username', 'window_start')
        )
    }

    eligible = []

    for (username, hour), features in hourly_data.items():
        successful, failed, denied, actions = features

        # Avoid teaching known suspicious patterns as normal.
        if (username, hour) in flagged_windows:
            continue

        if failed > 1 or denied > 0:
            continue

        if successful == 0 and actions == 0:
            continue

        eligible.append((hour, features))

    distinct_days = len({
        hour.date() for hour, features in eligible
    })

    result = {
        'total_windows': len(hourly_data),
        'eligible_windows': len(eligible),
        'distinct_days': distinct_days,
        'min_samples': min_samples,
        'min_days': min_days,
        'trained': False
    }

    # Preview never changes the current model.
    if preview:
        return result

    # Keep existing model if data is insufficient.
    if (
        len(eligible) < min_samples
        or distinct_days < min_days
    ):
        return result

    X = np.array(
        [features for hour, features in eligible],
        dtype=float
    )

    model = IsolationForest(
        n_estimators=100,
        contamination=0.04,
        random_state=42
    )

    model.fit(X)

    MODEL_PATH.parent.mkdir(
        parents=True,
        exist_ok=True
    )

    # Replace the existing model only after training succeeds.
    temporary_path = MODEL_PATH.with_name(
        'activity_model.tmp'
    )

    joblib.dump(model, temporary_path, compress=3)
    temporary_path.replace(MODEL_PATH)

    # Store non-sensitive training information.
    model_info = {
        'source': 'real_activity',
        'samples': len(eligible),
        'distinct_days': distinct_days,
        'trained_at': timezone.now().isoformat(),
        'features': [
            'successful_logins',
            'failed_logins',
            'access_denied',
            'actions'
        ]
    }

    MODEL_INFO_PATH.write_text(
        json.dumps(model_info, indent=2),
        encoding='utf-8'
    )

    result['trained'] = True

    return result

