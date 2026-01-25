from app_backend.core.sabiox import SABIOX_STEPS

def get_step(step_id: str):
    for step in SABIOX_STEPS:
        if step["id"] == step_id:
            return step
    return None

def next_step(current_step_id: str):
    for i, step in enumerate(SABIOX_STEPS):
        if step["id"] == current_step_id:
            if i + 1 < len(SABIOX_STEPS):
                return SABIOX_STEPS[i + 1]["id"]
    return None


def can_execute_step(current_step: str, expected_step: str) -> bool:
    return current_step == expected_step
