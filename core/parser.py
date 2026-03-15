import re
from typing import List
from core.engine import TaskItem

def parse_duration_to_seconds(time_str: str) -> int:
    """
    Parses strings like:
    '4h30min', '30min', '2h:30min', '2h'
    and converts to total seconds.
    """
    time_str = time_str.lower().replace(" ", "").replace(":", "")

    hours = 0
    minutes = 0

    # Extract hours
    h_match = re.search(r'(\d+)h', time_str)
    if h_match:
        hours = int(h_match.group(1))

    # Extract minutes
    m_match = re.search(r'(\d+)min', time_str)
    if m_match:
        minutes = int(m_match.group(1))

    return (hours * 3600) + (minutes * 60)

def parse_plan_text(text: str) -> List[TaskItem]:
    """
    Parses a full day's plan text into a list of TaskItem objects.
    Example lines:
    '4h30min: cc'
    '30min: break between tasks'
    '2h:30min: cybersecurity'
    '2h: Devops'
    """
    plan = []
    lines = text.strip().split('\n')

    for line in lines:
        line = line.strip()
        if not line:
            continue

        match = re.match(r'^([\d\sh:min]+):\s*(.+)$', line, re.IGNORECASE)
        if match:
            time_part = match.group(1).strip()
            name_part = match.group(2).strip()

            total_sec = parse_duration_to_seconds(time_part)

            is_break = 'break' in name_part.lower()
            plan.append(TaskItem(
                name=name_part,
                total_duration_sec=total_sec,
                remaining_duration_sec=total_sec,
                is_break=is_break
            ))

    return plan
