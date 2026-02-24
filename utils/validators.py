def check_positive(value, name="value"):
    if value < 0:
        raise ValueError(f"{name} must be non-negative, got {value}")
    return value


def check_range(value, low, high, name="value"):
    if not (low <= value <= high):
        raise ValueError(f"{name} must be in [{low}, {high}], got {value}")
    return value


def check_not_empty(collection, name="collection"):
    if not collection:
        raise ValueError(f"{name} cannot be empty")
    return collection


def check_id_unique(items, key="id"):
    seen = set()
    for item in items:
        val = item[key] if isinstance(item, dict) else getattr(item, key)
        if val in seen:
            raise ValueError(f"Duplicate {key}: {val}")
        seen.add(val)
