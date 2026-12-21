SECONDS_PER_DAY = 86_400
NUMBERS = ("daily_users", "writes_per_user", "reads_per_user", "peak_factor", "bytes_per_write", "bytes_per_read")
COUNTS = ("retention_days", "replication")
KEYS = NUMBERS + COUNTS


class InputError(ValueError):
    pass


def estimate(inputs: dict) -> dict:
    raise NotImplementedError
