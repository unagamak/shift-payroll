"""Ядро учёта смен: модели, разбор значений и расчёт зарплаты.

Tkinter сюда не тянем, поэтому всё в этом файле проверяется тестами без окна.
"""

import json
import math
import os
from dataclasses import dataclass, field
from typing import Dict


@dataclass
class Worker:
    name: str
    position: str
    rate: float


@dataclass
class Shift:
    date: str
    attendance: Dict[str, float] = field(default_factory=dict)


def _as_number(value, message):
    try:
        number = float(value)
    except (TypeError, ValueError):
        raise ValueError(message) from None
    if not math.isfinite(number):
        raise ValueError(message)
    return number


def parse_hours(value):
    hours = _as_number(value, "некорректное число часов")
    if hours < 0:
        raise ValueError("часы не могут быть отрицательными")
    return hours


def parse_rate(value):
    rate = _as_number(value, "некорректная ставка")
    if rate <= 0:
        raise ValueError("ставка должна быть больше нуля")
    return rate


def parse_attendance(entries):
    """Текст из полей диалога -> часы по каждому сотруднику."""
    return {name: parse_hours(value) for name, value in entries.items()}


def pay_for(worker, hours):
    return round(worker.rate * hours, 2)


def payroll(workers, shifts):
    by_name = {w.name: w for w in workers}
    totals = {w.name: 0.0 for w in workers}
    for shift in shifts:
        for name, hours in shift.attendance.items():
            if name in by_name:
                totals[name] += by_name[name].rate * hours
    per_person = {name: round(value, 2) for name, value in totals.items()}
    grand = round(sum(per_person.values()), 2)
    return per_person, grand


def state_from_dict(data):
    """Словарь из JSON -> сотрудники и смены. Файл здесь не нужен."""
    workers = [Worker(w["name"], w["position"], w["rate"]) for w in data["workers"]]
    shifts = [Shift(s["date"], dict(s["attendance"])) for s in data["shifts"]]
    return workers, shifts


def state_to_dict(workers, shifts):
    return {
        "workers": [{"name": w.name, "position": w.position, "rate": w.rate} for w in workers],
        "shifts": [{"date": s.date, "attendance": s.attendance} for s in shifts],
    }


def save_state(path, workers, shifts):
    with open(path, "w", encoding="utf-8") as f:
        json.dump(state_to_dict(workers, shifts), f, ensure_ascii=False, indent=2)


def load_state(path):
    with open(path, "r", encoding="utf-8") as f:
        return state_from_dict(json.load(f))
